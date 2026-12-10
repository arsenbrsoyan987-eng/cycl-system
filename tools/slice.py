"""Нарезка длинного скриншота на части для просмотра."""
import sys
from pathlib import Path
from PIL import Image

src = Path(sys.argv[1] if len(sys.argv) > 1 else ".shots/full.png")
parts = int(sys.argv[2]) if len(sys.argv) > 2 else 6

im = Image.open(src)
w, h = im.size
step = h // parts
for i in range(parts):
    top = i * step
    bottom = min((i + 1) * step, h)
    crop = im.crop((0, top, w, bottom))
    scale = 900 / w
    crop.resize((900, int((bottom - top) * scale))).save(src.with_name(f"{src.stem}-{i}.png"))
print(f"{src.name}: {w}x{h} -> {parts} частей")
