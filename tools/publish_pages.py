"""Публикация сайта на GitHub Pages (user-site в подпапке cycl-system).

    python3 tools/publish_pages.py            # опубликовать изменения
    python3 tools/publish_pages.py --dry-run  # только показать, что изменится

Токен берётся из Keychain (github.com), в файлы и в вывод не попадает.
Сайт живёт по адресу https://arsenbrsoyan987-eng.github.io/cycl-system/
"""

import argparse
import filecmp
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "arsenbrsoyan987-eng"
SITE_REPO = f"{OWNER}/{OWNER}.github.io"
TARGET = "cycl-system"
URL = f"https://{OWNER}.github.io/{TARGET}/"

FILES = ["index.html", "privacy.html", "offer.html"]
DIRS = ["css", "js", "assets"]


def token():
    res = subprocess.run(
        ["security", "find-internet-password", "-s", "github.com", "-w"],
        capture_output=True,
        text=True,
    )
    value = res.stdout.strip()
    if not value:
        sys.exit("не нашёл токен github.com в Keychain")
    return value


def run(cmd, cwd, secret=""):
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    out = (res.stdout + res.stderr).replace(secret, "***")
    return res.returncode, out.strip()


def sync(src_root: Path, dst_root: Path, dry: bool):
    changed = []
    for name in FILES:
        src, dst = src_root / name, dst_root / name
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            continue
        changed.append(name)
        if not dry:
            shutil.copy2(src, dst)
    for name in DIRS:
        for src in sorted((src_root / name).rglob("*")):
            if not src.is_file():
                continue
            rel = src.relative_to(src_root)
            dst = dst_root / rel
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                continue
            changed.append(str(rel))
            if not dry:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
    return changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--message", default="Обновление сайта ЦИКЛ СИСТЕМА")
    args = parser.parse_args()

    secret = token()
    auth = f"https://x-access-token:{secret}@github.com/{SITE_REPO}.git"

    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "site"
        code, out = run(["git", "clone", "--depth", "1", auth, str(clone)], tmp, secret)
        if code != 0:
            sys.exit(f"клонирование не удалось:\n{out}")

        dst_root = clone / TARGET
        dst_root.mkdir(exist_ok=True)

        changed = sync(ROOT, dst_root, args.dry_run)
        if not changed:
            print("изменений нет — сайт уже актуален")
            print(URL)
            return

        print(f"изменится файлов: {len(changed)}")
        for rel in changed:
            print("  ", rel)
        if args.dry_run:
            return

        run(["git", "add", "-A"], clone)
        code, out = run(
            [
                "git",
                "-c",
                f"user.name={OWNER}",
                "-c",
                f"user.email={OWNER}@users.noreply.github.com",
                "commit",
                "-m",
                args.message,
            ],
            clone,
        )
        print(out)
        code, out = run(["git", "push", auth, "main:main"], clone, secret)
        print(out)
        if code != 0:
            sys.exit("пуш не удался")

    print(f"\nопубликовано: {URL}")
    print("Pages пересобирается 30–90 секунд.")


if __name__ == "__main__":
    main()
