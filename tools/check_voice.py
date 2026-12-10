"""Проверка текстов на формы первого лица множественного числа и «команду»."""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = sorted(p.name for p in ROOT.glob("*.html"))

pattern = re.compile(
    r"(?<![а-яёА-ЯЁ])(мы|нас|нам|нами|наш\w*|команд(?:а|ы|е|у|ой|ам|ами|ах)|специалист\w*|тренер\w*)"
    r"(?![а-яёА-ЯЁ])",
    re.IGNORECASE,
)

found = 0
for page in PAGES:
    text = (ROOT / page).read_text(encoding="utf-8")
    for match in pattern.finditer(text):
        line = text[: match.start()].count("\n") + 1
        snippet = text[max(0, match.start() - 70) : match.end() + 70].replace("\n", " ")
        print(f"{page}:{line}: {snippet}")
        found += 1

print(f"--- найдено: {found}")