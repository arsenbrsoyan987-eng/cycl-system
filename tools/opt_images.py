"""Добавляет loading="lazy" и decoding="async" к декоративным постерам.

Hero-фон и CTA-фон остаются без lazy: они видны в первом экране.
Идемпотентно: повторный запуск ничего не меняет.

    python3 tools/opt_images.py
"""

import re
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "index.html"
EAGER = ("assets/hero.svg",)

text = HTML.read_text(encoding="utf-8")
changed = 0


def patch(match):
    global changed
    tag = match.group(0)
    if any(src in tag for src in EAGER):
        return tag
    if 'loading=' in tag:
        return tag
    changed += 1
    return tag[:-1].rstrip() + ' loading="lazy" decoding="async">'


text = re.sub(r"<img\b[^>]*>", patch, text)
HTML.write_text(text, encoding="utf-8")
print(f"обновлено тегов img: {changed}")
