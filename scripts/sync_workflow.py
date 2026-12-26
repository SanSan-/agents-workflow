"""Обновить общую часть установок из рабочего каталога develop."""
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
    """Пути берём из индекса, содержимое — с диска вместе с текущими изменениями."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root)

    if not (root / ".git").exists() or git("branch", "--show-current").strip() != b"develop":
        raise ValueError("Запустите обновление из рабочей копии ветки develop.")
    if git("ls-files", "--unmerged", "-z", "--", *PACKAGE):
        raise ValueError("Сначала разрешите конфликты в файлах комплекта.")
    records = git("ls-files", "--eol", "-z", "--", *PACKAGE)
    for record in records.split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        path = Path(name.decode("utf-8"))
        if path.anchor or ".." in path.parts or path.parts[0] not in PACKAGE:
            raise ValueError(f"Неожиданный путь в комплекте {path}")
        content = checked_path(root, path).read_bytes()
        if b"i/lf" in meta.split() and b"w/crlf" in meta.split():
            content = content.replace(b"\r\n", b"\n")
        yield path, content


def checked_path(base, relative):
    """Не переходить по ссылкам и точкам соединения Windows."""
    path = base
    for part in ("", *relative.parts):
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f"Путь содержит ссылку или точку соединения {path}")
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
            raise ValueError(f"Во время обновления изменился файл {path}")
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
            print(f"Резервная копия — {backup}")
        saved = backup / target / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(before)
        if saved.read_bytes() != before:
            raise OSError(f"Ошибка резервного копирования {saved}")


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
        raise ValueError("Не найдены файлы комплекта.")
    print(f"Файлов в комплекте {total}, установок {len(targets)}, изменений {len(plan)}.")
    if not apply or not plan:
        return

    backup_files(home, plan)
    for target, relative, before, data in plan:
        path = checked_path(home / target, relative)
        replace_file(path, before, data)
        if path.read_bytes() != data:
            raise OSError(f"Ошибка записи {path}")
    print(f"Обновлено файлов {len(plan)}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", choices=(".codex", ".agents"), nargs="+",
                        help="каталоги в домашней папке пользователя")
    parser.add_argument("--apply", action="store_true",
                        help="сохранить заменяемые файлы и применить изменения")
    args = parser.parse_args()
    try:
        sync(ROOT, Path.home(), tuple(dict.fromkeys(args.targets)), args.apply)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Обновление остановлено. {error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
