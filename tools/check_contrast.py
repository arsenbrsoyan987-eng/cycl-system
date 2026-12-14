"""Контраст ключевых пар цветов темы по WCAG.

    python3 tools/check_contrast.py
"""

BG = "#0a0d10"
BG_DARK = "#070a0c"
BG_DEEP = "#05080a"
PANEL = "#11161a"
TEXT = "#eef2f4"
MUTED = "#98a6ae"
MUTED_2 = "#74828a"
ICE = "#9fe8ff"
SUN = "#ffb26b"
DARK_ON_ICE = "#04181f"
DOC_TEXT = "#c6d1d6"


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(hex_color):
    r, g, b = (lin(c) for c in rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    a, b = lum(fg), lum(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


PAIRS = [
    ("основной текст / фон", TEXT, BG, 4.5),
    ("основной текст / панель", TEXT, PANEL, 4.5),
    ("muted / фон", MUTED, BG, 4.5),
    ("muted / тёмный фон (портрет клиента)", MUTED, BG_DARK, 4.5),
    ("muted / панель", MUTED, PANEL, 4.5),
    ("muted / глубокий фон (миссия)", MUTED, BG_DEEP, 4.5),
    ("muted-2 (eyebrow) / фон", MUTED_2, BG, 4.5),
    ("muted-2 / тёмный фон", MUTED_2, BG_DARK, 4.5),
    ("muted-2 / глубокий фон", MUTED_2, BG_DEEP, 4.5),
    ("muted-2 / панель", MUTED_2, PANEL, 4.5),
    ("ice / фон", ICE, BG, 4.5),
    ("ice / глубокий фон", ICE, BG_DEEP, 4.5),
    ("sun / панель", SUN, PANEL, 4.5),
    ("текст на ice (кнопка)", DARK_ON_ICE, ICE, 4.5),
    ("текст документа / фон документа", DOC_TEXT, BG_DARK, 4.5),
    ("текст документа / панель", DOC_TEXT, PANEL, 4.5),
]

print(f"{'пара':40} {'контраст':>9}  норма  статус")
bad = 0
for name, fg, bg, need in PAIRS:
    r = ratio(fg, bg)
    ok = r >= need
    if not ok:
        bad += 1
    print(f"{name:40} {r:8.2f}:1  {need:>5}  {'ok' if ok else 'ниже нормы'}")

print(f"--- ниже нормы: {bad}")