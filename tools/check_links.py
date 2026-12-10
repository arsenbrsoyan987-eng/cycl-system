"""Проверка внутренних якорей и внешних ссылок на всех страницах сайта.

    python3 tools/check_links.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted(p.name for p in ROOT.glob("*.html"))
LINK_RE = re.compile(r'href="([^"]*)"')
ID_RE = re.compile(r'id="([^"]+)"')

total_broken = 0
total_empty = 0

for page in PAGES:
    text = (ROOT / page).read_text(encoding="utf-8")
    ids = set(ID_RE.findall(text))
    hrefs = LINK_RE.findall(text)

    local_pages = sorted(
        {h for h in hrefs if h.endswith(".html") and not h.startswith(("http", "//"))}
    )
    missing_pages = [p for p in local_pages if not (ROOT / p).exists()]

    anchors = [h for h in hrefs if h.startswith("#")]
    broken = sorted({a for a in anchors if a != "#" and a[1:] not in ids})
    empty = [h for h in hrefs if h == "#"]
    external = sorted({h for h in hrefs if h.startswith("http")})

    total_broken += len(broken) + len(missing_pages)
    total_empty += len(empty)

    print(f"\n{page}")
    print(f"  id на странице:      {len(ids)}")
    print(f"  внутренних якорей:   {len(anchors)}")
    print(f"  битые якоря:         {broken or 'нет'}")
    print(f"  ссылки на страницы:  {local_pages or 'нет'}")
    print(f"  отсутствующие файлы: {missing_pages or 'нет'}")
    print(f"  пустые href=\"#\":     {len(empty)}")
    print(f"  внешние ссылки:      {external or 'нет'}")

print(f"\nстраниц: {len(PAGES)} | битых ссылок: {total_broken} | пустых href=\"#\": {total_empty}")