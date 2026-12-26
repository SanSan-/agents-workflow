import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import sync_workflow as workflow


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.profile = self.home / ".agents-workflow"
        self.targets = (".codex", ".agents")

    def sync(self, apply=True):
        files = [(Path("AGENTS.md"), b"common\n"), (Path("skills/a/SKILL.md"), b"skill\n")]
        with patch.object(workflow, "package_files", return_value=files), redirect_stdout(io.StringIO()):
            workflow.sync(workflow.ROOT, self.home, self.targets, apply)

    def test_git_paths_use_working_contents_and_index_line_endings(self):
        (self.home / ".git").mkdir()
        (self.home / "AGENTS.md").write_bytes(b"edit\r\n")
        (self.home / "skills").mkdir()
        (self.home / "skills/notes.md").write_bytes(b"original\r\n")
        (self.home / "skills/local.md").write_bytes(b"untracked")
        records = (b"i/lf    w/crlf  attr/ \tAGENTS.md\0"
                   b"i/crlf  w/crlf  attr/ \tskills/notes.md\0")
        with patch.object(subprocess, "check_output", side_effect=[b"develop\n", b"", records]):
            self.assertEqual(list(workflow.package_files(self.home)), [
                (Path("AGENTS.md"), b"edit\n"), (Path("skills/notes.md"), b"original\r\n")])

    def test_rejects_other_branches_conflicts_and_unsafe_paths(self):
        (self.home / ".git").mkdir()
        for output in ([b"en\n"], [b"develop\n", b"conflict\0"],
                       [b"develop\n", b"", b"i/lf w/lf attr/ \tskills/../config.toml\0"]):
            with self.subTest(output=output), patch.object(subprocess, "check_output", side_effect=output):
                with self.assertRaises(ValueError):
                    list(workflow.package_files(self.home))

    def test_preview_and_clean_install_without_preferences(self):
        self.sync(apply=False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.sync()
        self.assertFalse(self.profile.exists())
        for name in self.targets:
            self.assertEqual((self.home / name / "AGENTS.md").read_bytes(), b"common\n")
            self.assertEqual((self.home / name / "skills/a/SKILL.md").read_bytes(), b"skill\n")

    def test_update_backs_up_only_replaced_files_and_skips_repeat(self):
        extras = [self.profile / "preferences.md", self.profile / "search.ini",
                  self.home / ".codex/config.toml", self.home / ".agents/skills/extra/SKILL.md"]
        for item in extras:
            item.parent.mkdir(parents=True, exist_ok=True)
            item.write_bytes(b"local\n")
        for name in self.targets:
            (self.home / name / "AGENTS.md").write_bytes(name.encode("utf-8"))
        self.sync()
        with patch.object(workflow, "replace_file") as replace:
            self.sync()
            replace.assert_not_called()
        backup, = (self.profile / "backups").iterdir()
        for name in self.targets:
            self.assertEqual((backup / name / "AGENTS.md").read_bytes(), name.encode("utf-8"))
            self.assertFalse((backup / name / "skills").exists())
            self.assertEqual((self.home / name / "AGENTS.md").read_bytes(), b"common\n")
        for item in extras:
            self.assertEqual(item.read_bytes(), b"local\n")

    def test_failed_backup_leaves_originals_in_place(self):
        path = self.home / ".agents/AGENTS.md"
        path.parent.mkdir()
        path.write_bytes(b"original")
        with patch.object(Path, "write_bytes", side_effect=OSError), self.assertRaises(OSError):
            self.sync()
        self.assertEqual(path.read_bytes(), b"original")
        self.assertFalse((self.home / ".codex").exists())

    def test_changed_destination_is_not_overwritten(self):
        path = self.home / "AGENTS.md"
        path.write_bytes(b"edited")
        with self.assertRaises(ValueError):
            workflow.replace_file(path, b"old", b"common")
        self.assertEqual(path.read_bytes(), b"edited")
        self.assertEqual(list(self.home.iterdir()), [path])

    def test_link_in_destination_rejected_before_writing(self):
        target = self.home / "other"
        target.mkdir()
        try:
            (self.home / ".agents").symlink_to(target, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with self.assertRaises(ValueError):
            self.sync()
        self.assertFalse((self.home / ".codex").exists())
        self.assertEqual(list(target.iterdir()), [])

    def run_cli(self, script, *args, check=True):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(workflow.ROOT / "skills" / script), *args],
            check=check, capture_output=True, encoding="utf-8", env=env)

    def test_aliases_are_optional_and_scoped_to_each_catalog(self):
        scripts = {"check-design-patterns/scripts/design.py": "retry-effects",
                   "optimization-guidance/scripts/guidance.py": "stream-io"}
        for script in scripts:
            self.assertEqual(json.loads(self.run_cli(script, "search", "islandwide").stdout), [])
        self.profile.mkdir()
        (self.profile / "search.ini").write_text(
            "[check-design-patterns]\nretry-effects = islandwide\nunknown = islandwide\n"
            "[optimization-guidance]\nstream-io = firstphrase, islandwide\n", encoding="utf-8")
        for script, guide in scripts.items():
            results = json.loads(self.run_cli(script, "search", "islandwide").stdout)
            self.assertEqual([result["id"] for result in results], [guide])
            self.assertNotIn("islandwide", self.run_cli(script, "list").stdout)
            self.assertNotIn("islandwide", self.run_cli(script, "retrieve", guide).stdout)

    def test_invalid_search_file_does_not_disclose_contents_or_block_retrieval(self):
        self.profile.mkdir()
        (self.profile / "search.ini").write_text("private-example\n", encoding="utf-8")
        for script in ("check-design-patterns/scripts/design.py", "optimization-guidance/scripts/guidance.py"):
            result = self.run_cli(script, "search", "test", check=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn("search.ini", result.stderr)
            self.assertNotIn("private-example", result.stderr)
            self.run_cli(script, "list")


if __name__ == "__main__":
    unittest.main()
