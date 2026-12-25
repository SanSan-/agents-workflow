import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("math_html_checker", ROOT / "check_math_html.py")
checker = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checker
SPEC.loader.exec_module(checker)


class ArgumentsTest(unittest.TestCase):
    def test_requires_explicit_target(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            checker.arguments(["--fix"])
        self.assertEqual(2, result.exception.code)


@unittest.skipUnless(shutil.which("pandoc"), "These tests require Pandoc")
class MathHtmlTest(unittest.TestCase):
    def run_cli(self, directory, *options):
        output = io.StringIO()
        with redirect_stdout(output):
            code = checker.main([str(directory), "--json", "--jobs", "1", *options])
        return code, json.loads(output.getvalue())

    def test_fixes_only_dangerous_comparisons_inside_math(self):
        text = (r"Outside math A<B. $a<b<c<Z</q<!r<?s$; "
                r"$x< y$; $x<1$; $x<\alpha$; $x<α$." + "\n")
        findings = checker.findings_in_text(text)
        self.assertEqual(len(findings), 6)
        self.assertEqual(checker.fix_text(text, findings),
                         text.replace("$a<b<c<Z</q<!r<?s$", "$a< b< c< Z< /q< !r< ?s$"))
        self.assertEqual([item.offset for item in findings], sorted(item.offset for item in findings))
        self.assertTrue(all(item.formula == "a<b<c<Z</q<!r<?s" for item in findings))

    def test_fences_and_code_spans_are_preserved(self):
        cases = [
            "`$a<b$`",
            "``text `$a<b$` more``",
            "```text ``$a<b$`` more```",
            "````text\n$a<b$\n```\n$c<d$\n````\n",
            "~~~~text\n$a<b$\n~~~\n$c<d$\n~~~~\n",
            "- ```text\n  $a<b$\n  ```\n",
            "1. item\n\n   - ~~~~text\n     $a<b$\n     ~~~\n     $c<d$\n     ~~~~\n",
            "> ~~~text\n> $a<b$\n> ~~~\n",
            "    $a<b$\n",
        ]
        for text in cases:
            with self.subTest(text=text):
                findings = checker.findings_in_text(text)
                self.assertEqual(findings, [])
                self.assertEqual(checker.fix_text(text, findings), text)

    def test_unicode_and_tabs_map_to_exact_source_offsets(self):
        text = "😀\t$a<b$\t$c<d$\r\n"
        findings = checker.findings_in_text(text)
        offsets = [text.index("<b"), text.index("<d")]
        self.assertEqual([(item.offset, item.line, item.column) for item in findings],
                         [(offset, 1, offset + 1) for offset in offsets])
        self.assertEqual(checker.fix_text(text, findings), "😀\t$a< b$\t$c< d$\r\n")

    def test_non_lf_whitespace_keeps_pandoc_source_coordinates(self):
        for separator in ["\u2028", "\x0b", "\r\r"]:
            text = "Para" + separator + "$a<b$"
            with self.subTest(separator=separator):
                findings = checker.findings_in_text(text)
                offset = text.index("<")
                self.assertEqual([(item.offset, item.line, item.column) for item in findings],
                                 [(offset, 1, offset + 1)])
                self.assertEqual(checker.fix_text(text, findings), text.replace("a<b", "a< b"))

    def test_multiline_lists_quotes_tables_and_paragraphs(self):
        text = ("- example:\n  $$\n  a<b\n  c<d\n  $$\n\n"
                "> $$\n> x<y\n> z<w\n> $$\n\n"
                "| Formula | Code |\n| --- | --- |\n| $m<n$ | `$k<l$` |\n\n"
                "Before $p<q\n+r<s$.\n")
        expected = text
        for before, after in [("a<b", "a< b"), ("c<d", "c< d"), ("x<y", "x< y"),
                              ("z<w", "z< w"), ("m<n", "m< n"), ("p<q", "p< q"),
                              ("r<s", "r< s")]:
            expected = expected.replace(before, after)
        findings = checker.findings_in_text(text)
        self.assertEqual(len(findings), 7)
        self.assertEqual(checker.fix_text(text, findings), expected)
        self.assertEqual(checker.findings_in_text(expected), [])

    def test_literal_dollars_invalid_delimiters_and_raw_html_are_preserved(self):
        cases = [
            "Prices $5 and $10, A<B.",
            r"\$a<b$", r"$a<b\$", r"\$a<b\$",
            "$ a<b$", "$a<b $", "$a<b\n\nc$",
            "<!-- $a<b$ -->",
            "<div>\n$a<b$\n</div>\n",
            '<span title="$a<b$">text</span>',
            '[Link](https://example.org/ "$a<b$")',
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(checker.findings_in_text(text), [])

    def test_math_after_currency_escapes_and_unmatched_backticks(self):
        cases = [
            ("Prices $5 and $10. Formula $a<b$.", "Prices $5 and $10. Formula $a< b$."),
            (r"\\$a<b$", r"\\$a< b$"),
            (r"$a<b+\$5$", r"$a< b+\$5$"),
            ("$`a<b`$", "$`a< b`$"),
            ("$a<b$2", "$a< b$2"),
            ("`unclosed $a<b$", "`unclosed $a< b$"),
            ("<code>$a<b$</code>", "<code>$a< b$</code>"),
            ("[$a<b$](https://example.org/)", "[$a< b$](https://example.org/)"),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                findings = checker.findings_in_text(text)
                self.assertEqual(len(findings), 1)
                self.assertEqual(checker.fix_text(text, findings), expected)

    def test_cli_preserves_bytes_checks_fixes_and_is_idempotent(self):
        with tempfile.TemporaryDirectory(prefix="math_html_") as directory:
            base = Path(directory)
            article = base / "article-α.md"
            source = "😀\t$a<b$\r\n\r\n$$\r\nc<d\r\n$$".encode("utf-8")
            article.write_bytes(source)
            nested = base / "nested"
            nested.mkdir()
            code_article = nested / "code.md"
            code_source = b"~~~~text\r\n$a<b$\r\n~~~~\r\n"
            code_article.write_bytes(code_source)
            res = checker.check_file(article)
            self.assertIsNone(res.error)
            self.assertEqual(res.source, source)
            self.assertEqual(len(res.findings), 2)
            code, report = self.run_cli(base)
            self.assertEqual((code, report["files_scanned"], report["findings"]), (1, 2, 2))
            self.assertEqual(article.read_bytes(), source)
            self.assertEqual(report["errors"], [])
            code, report = self.run_cli(base, "--fix")
            self.assertEqual((code, report["fixed"], report["findings"]), (0, True, 2))
            expected = source.replace(b"a<b", b"a< b").replace(b"c<d", b"c< d")
            self.assertEqual(article.read_bytes(), expected)
            self.assertEqual(code_article.read_bytes(), code_source)
            code, report = self.run_cli(base)
            self.assertEqual((code, report["findings"]), (0, 0))
            code, report = self.run_cli(base, "--fix")
            self.assertEqual((code, report["findings"]), (0, 0))
            self.assertEqual(article.read_bytes(), expected)
            self.assertEqual(code_article.read_bytes(), code_source)

    def test_encoding_errors_abort_fix_without_writing_any_file(self):
        for invalid in [b"\xef\xbb\xbf$a<b$\r\n", b"\xff$a<b$\r\n"]:
            with self.subTest(source=invalid), tempfile.TemporaryDirectory(prefix="math_html_") as directory:
                base = Path(directory)
                valid = base / "valid.md"
                valid_source = "$a<b$\r\n".encode("utf-8")
                valid.write_bytes(valid_source)
                invalid_article = base / "invalid.md"
                invalid_article.write_bytes(invalid)
                self.assertIsNotNone(checker.check_file(invalid_article).error)
                code, report = self.run_cli(base, "--fix")
                self.assertEqual(code, 2)
                self.assertEqual(len(report["errors"]), 1)
                self.assertFalse(report["fixed"])
                self.assertEqual(valid.read_bytes(), valid_source)
                self.assertEqual(invalid_article.read_bytes(), invalid)

    def test_fix_rejects_a_changed_source(self):
        findings = checker.findings_in_text("$a<b$")
        with self.assertRaises(ValueError):
            checker.fix_text("$a>b$", findings)


if __name__ == "__main__":
    unittest.main()
