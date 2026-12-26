"""Update shared workflow files from a working copy of the en branch."""
import argparse
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ("AGENTS.md", "instructions", "skills", "tools")


def package_files(root):
    """Get paths from the index and read file contents, including local edits, from disk."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root)

    if not (root / ".git").exists() or git("branch", "--show-current").strip() != b"en":
        raise ValueError("Run the update from a working copy of the en branch.")
    if git("ls-files", "--unmerged", "-z", "--", *PACKAGE):
        raise ValueError("Resolve conflicts in the workflow files before updating.")
    records = git("ls-files", "--eol", "-z", "--", *PACKAGE)
    for record in records.split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        path = Path(name.decode("utf-8"))
        if path.anchor or ".." in path.parts or path.parts[0] not in PACKAGE:
            raise ValueError(f"Unexpected workflow path {path}")
        content = checked_path(root, path).read_bytes()
        if b"i/lf" in meta.split() and b"w/crlf" in meta.split():
            content = content.replace(b"\r\n", b"\n")
        yield path, content


def checked_path(base, relative):
    """Reject symbolic links and Windows junctions."""
    path = base
    for part in ("", *relative.parts):
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f"Path contains a link or junction at {path}")
    return path


def current(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def replace_file(path, expected, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
        if current(path) != expected:
            raise ValueError(f"File changed during the update at {path}")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def backup_files(home, plan):
    backup = None
    for target, relative, before, _ in plan:
        if before is None:
            continue
        if backup is None:
            backups = checked_path(home / ".agents-workflow", Path("backups"))
            backups.mkdir(parents=True, exist_ok=True)
            backup = Path(tempfile.mkdtemp(prefix="sync-", dir=backups))
            print(f"Backup directory {backup}")
        saved = backup / target / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(before)
        if saved.read_bytes() != before:
            raise OSError(f"Could not verify the backup at {saved}")


def sync(root, home, targets, apply):
    plan = []
    total = 0
    for relative, data in package_files(root):
        total += 1
        for target in targets:
            path = checked_path(home / target, relative)
            before = current(path)
            if before != data:
                plan.append((target, relative, before, data))
                print(f"{'+' if before is None else '*'} {target}/{relative.as_posix()}")
    if not total:
        raise ValueError("No workflow files found.")
    print(f"Workflow files {total}, installations {len(targets)}, changes {len(plan)}.")
    if not apply or not plan:
        return

    backup_files(home, plan)
    for target, relative, before, data in plan:
        path = checked_path(home / target, relative)
        replace_file(path, before, data)
        if path.read_bytes() != data:
            raise OSError(f"Could not verify the updated file at {path}")
    print(f"Updated {len(plan)} files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", choices=(".codex", ".agents"), nargs="+",
                        help="installation directories under your home directory")
    parser.add_argument("--apply", action="store_true",
                        help="back up files before replacing them and apply the changes")
    args = parser.parse_args()
    try:
        sync(ROOT, Path.home(), tuple(dict.fromkeys(args.targets)), args.apply)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Update stopped. {error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
