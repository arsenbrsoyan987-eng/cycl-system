"""Генератор арт-постеров (SVG) для сайта «ЦИКЛ СИСТЕМА».

Постеры — процедурные атмосферные пейзажи под каждое направление.
Это художественные заглушки: их можно заменить реальными AI-фотографиями,
не меняя вёрстку (см. photos/PROMPTS.md и README.md).

    hero.svg       — зимний рассвет в горах, лыжня уходит вдаль
    ski.svg        — заснеженный лес, лыжня, морозная дымка
    tri.svg        — открытая вода на рассвете, солнечная дорожка
    bike.svg       — серпантин дороги в холмах на закате
    longevity.svg  — рассвет над полем, дорога к солнцу
    me.svg         — зимний лес с тёплым светом (портретная карточка)

Запуск:  python3 tools/gen_assets.py
"""

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════ базовые элементы

def defs(w, h, sky_from, sky_mid, sky_to, glow, glow_soft="#ffffff"):
    return f"""  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{sky_from}"/>
      <stop offset="0.5" stop-color="{sky_mid}"/>
      <stop offset="1" stop-color="{sky_to}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{glow}" stop-opacity="0.9"/>
      <stop offset="0.35" stop-color="{glow}" stop-opacity="0.30"/>
      <stop offset="1" stop-color="{glow}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{glow_soft}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{glow_soft}" stop-opacity="0.26"/>
      <stop offset="1" stop-color="{glow_soft}" stop-opacity="0"/>
    </linearGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="26"/></filter>
    <filter id="blur8"><feGaussianBlur stdDeviation="8"/></filter>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <radialGradient id="vignette" cx="0.5" cy="0.45" r="0.78">
      <stop offset="0.5" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.58"/>
    </radialGradient>
  </defs>"""


def grain_layer(w, h, opacity=0.10):
    return (
        f'  <rect width="{w}" height="{h}" filter="url(#grain)" '
        f'opacity="{opacity}" style="mix-blend-mode:overlay"/>\n'
        f'  <rect width="{w}" height="{h}" fill="url(#vignette)"/>'
    )


def smooth_path(pts):
    """Catmull-Rom → кубические Безье: плавная линия без «пилы»."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[0]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[-1]
        d += (
            f" C{p1[0] + (p2[0] - p0[0]) / 6.0:.1f},{p1[1] + (p2[1] - p0[1]) / 6.0:.1f}"
            f" {p2[0] - (p3[0] - p1[0]) / 6.0:.1f},{p2[1] - (p3[1] - p1[1]) / 6.0:.1f}"
            f" {p2[0]:.1f},{p2[1]:.1f}"
        )
    return d


def ridge(w, h, base, amp, step, rnd, fill, opacity=1.0,
          stroke=None, sw=2.0, snow=None, snow_h=26):
    """Плавный горный хребет. snow — цвет снежной кромки вдоль линии."""
    pts = []
    x = -step * 0.6
    while x <= w + step:
        pts.append((x, base + rnd.uniform(-amp, amp)))
        x += step

    line = smooth_path(pts)
    out = f'  <path d="{line} L{w:.0f},{h} L0,{h} Z" fill="{fill}" opacity="{opacity}"/>'

    if snow:
        out += (
            f'\n  <path d="{line} L{pts[-1][0]:.1f},{pts[-1][1] + snow_h:.1f} '
            + " ".join(f"L{px:.1f},{py + snow_h:.1f}" for px, py in reversed(pts))
            + f' L{pts[0][0]:.1f},{pts[0][1] + snow_h:.1f} Z" fill="{snow}" opacity="0.42"/>'
        )

    if stroke:
        out += (
            f'\n  <path d="{line}" fill="none" stroke="{stroke}" '
            f'stroke-opacity="0.45" stroke-width="{sw}" stroke-linejoin="round"/>'
        )
    return out


def waves(w, h, top, bottom, colors, rnd, amp=9, step=26):
    """Горизонтальные волнистые полосы — вода / поле."""
    out = []
    n = len(colors)
    for i, col in enumerate(colors):
        y0 = top + (bottom - top) * i / max(n - 1, 1)
        local_amp = amp * (0.4 + i / max(n - 1, 1))
        pts = []
        x = 0
        while x <= w + step:
            pts.append((x, y0 + math.sin(x / 210.0 + i * 0.9) * local_amp + rnd.uniform(-1.5, 1.5)))
            x += step
        d = f"M0,{h} L0,{pts[0][1]:.1f} " + " ".join(f"L{px:.1f},{py:.1f}" for px, py in pts)
        d += f" L{w},{h} Z"
        out.append(f'  <path d="{d}" fill="{col}" opacity="{0.55 + 0.45 * i / max(n - 1, 1):.2f}"/>')
    return "\n".join(out)


def firs(w, h, horizon, rnd, count=42, color="#0b1a20", opacity=0.9, hmin=90, hmax=300):
    """Ёлки: три яруса треугольников."""
    out = []
    for _ in range(count):
        cx = rnd.uniform(-40, w + 40)
        depth = rnd.random()
        hh = hmin + (hmax - hmin) * depth
        base_y = horizon + rnd.uniform(-30, 70)
        wdt = hh * 0.34
        op = opacity * (0.45 + 0.55 * depth)
        for tier in range(3):
            t_top = base_y - hh + tier * hh * 0.22
            t_bot = t_top + hh * 0.46
            t_w = wdt * (0.55 + 0.22 * tier)
            out.append(
                f'  <path d="M{cx:.1f},{t_top:.1f} L{cx - t_w:.1f},{t_bot:.1f} '
                f'L{cx + t_w:.1f},{t_bot:.1f} Z" fill="{color}" opacity="{op:.2f}"/>'
            )
    return "\n".join(out)


def clouds(w, h, rnd, count=7, color="#ffffff", opacity=0.10, y_from=0.1, y_to=0.55, rmin=90, rmax=300):
    """Мягкие облачные пятна (размытые эллипсы)."""
    out = []
    for _ in range(count):
        cx = rnd.uniform(-0.1 * w, 1.1 * w)
        cy = rnd.uniform(y_from * h, y_to * h)
        rx = rnd.uniform(rmin, rmax)
        ry = rx * rnd.uniform(0.16, 0.34)
        out.append(
            f'  <ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
            f'fill="{color}" opacity="{opacity * rnd.uniform(0.5, 1.4):.2f}" filter="url(#soft)"/>'
        )
    return "\n".join(out)


def snow(w, h, rnd, count=260, color="#ffffff", opacity=0.55):
    """Снежинки: точки разного размера и прозрачности (боке)."""
    out = []
    for _ in range(count):
        x = rnd.uniform(0, w)
        y = rnd.uniform(0, h)
        r = rnd.choice([0.7, 0.9, 1.2, 1.6, 2.1, 2.8, 3.6])
        op = opacity * rnd.uniform(0.18, 1.0) * (1.0 - r / 5.0)
        out.append(
            f'  <circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{color}" opacity="{op:.2f}"/>'
        )
    return "\n".join(out)


def road(w, h, rnd, color="#d8dee2", opacity=0.5):
    """Серпантин, уходящий к горизонту."""
    y0 = h * 0.80
    d = f"M{w * 0.18:.0f},{h:.0f} C{w * 0.34:.0f},{h * 0.90:.0f} {w * 0.78:.0f},{h * 0.92:.0f} {w * 0.66:.0f},{y0:.0f}"
    d += f" C{w * 0.56:.0f},{h * 0.70:.0f} {w * 0.30:.0f},{h * 0.72:.0f} {w * 0.44:.0f},{h * 0.60:.0f}"
    d += f" C{w * 0.55:.0f},{h * 0.50:.0f} {w * 0.62:.0f},{h * 0.50:.0f} {w * 0.55:.0f},{h * 0.44:.0f}"
    return "\n".join([
        f'  <path d="{d}" fill="none" stroke="#000000" stroke-opacity="0.35" stroke-width="{w * 0.055:.0f}" stroke-linecap="round"/>',
        f'  <path d="{d}" fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="{w * 0.030:.0f}" stroke-linecap="round"/>',
        f'  <path d="{d}" fill="none" stroke="#ffffff" stroke-opacity="0.18" stroke-width="{w * 0.004:.0f}" '
        f'stroke-dasharray="{w * 0.03:.0f} {w * 0.03:.0f}" stroke-linecap="round"/>',
    ])


def sun_path(w, h, cx, top, bottom, rnd, color="#ffffff", opacity=0.16):
    """Солнечная дорожка на воде: расширяющийся книзу столб света + блики."""
    out = [
        f'  <path d="M{cx - w * 0.02:.0f},{top:.0f} L{cx + w * 0.02:.0f},{top:.0f} '
        f'L{cx + w * 0.26:.0f},{bottom:.0f} L{cx - w * 0.26:.0f},{bottom:.0f} Z" '
        f'fill="{color}" opacity="{opacity * 0.45:.2f}" filter="url(#soft)"/>'
    ]
    for _ in range(70):
        t = rnd.random()
        y = top + (bottom - top) * t
        spread = w * (0.02 + 0.22 * t)
        x = cx + rnd.uniform(-spread, spread)
        ln = rnd.uniform(8, 26 + 70 * t)
        out.append(
            f'  <path d="M{x:.0f},{y:.0f} h{ln:.0f}" stroke="{color}" '
            f'stroke-opacity="{rnd.uniform(0.05, 0.30) * (1 - 0.4 * t):.2f}" '
            f'stroke-width="{rnd.uniform(1.2, 3.4):.1f}" stroke-linecap="round"/>'
        )
    return "\n".join(out)


def svg(w, h, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice">\n'
        + body
        + "\n</svg>\n"
    )


# ═══════════════════════════════════════════════════ сцены

def make_hero():
    w, h = 1800, 1100
    rnd = random.Random(11)
    sun_x, sun_y = w * 0.735, h * 0.40

    p = [defs(w, h, "#04070a", "#0d1e28", "#2e6270", "#ffe3b0", "#e9f6ff")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(clouds(w, h, rnd, count=8, color="#cfe3ef", opacity=0.10, y_from=0.06, y_to=0.42, rmin=140, rmax=420))
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="470" fill="url(#glow)"/>')
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="44" fill="#fff6e2" opacity="0.95"/>')

    # дальний хребет
    p.append(ridge(w, h, 520, 62, 320, rnd, "#1d3d4c", 0.92, stroke="#d5e7f2", sw=2.2, snow="#e6f1f8", snow_h=30))
    p.append(f'  <rect x="0" y="{h * 0.44:.0f}" width="{w}" height="{h * 0.18:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.75"/>')
    # средний хребет
    p.append(ridge(w, h, 660, 50, 260, rnd, "#132833", 1.0, stroke="#b7d2e1", sw=1.8, snow="#c9dce8", snow_h=22))
    p.append(f'  <rect x="0" y="{h * 0.57:.0f}" width="{w}" height="{h * 0.16:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.55"/>')
    # ближний хребет
    p.append(ridge(w, h, 800, 38, 210, rnd, "#09161d", 1.0))
    # снежное поле
    p.append(
        f'  <path d="M0,{h * 0.875:.0f} C{w * 0.20:.0f},{h * 0.835:.0f} {w * 0.42:.0f},{h * 0.895:.0f} '
        f'{w * 0.63:.0f},{h * 0.862:.0f} C{w * 0.81:.0f},{h * 0.838:.0f} {w * 0.93:.0f},{h * 0.872:.0f} '
        f'{w},{h * 0.852:.0f} L{w},{h} L0,{h} Z" fill="#0a1a22"/>'
    )
    # тёплый отсвет солнца на снегу
    p.append(
        f'  <ellipse cx="{sun_x:.0f}" cy="{h * 0.90:.0f}" rx="{w * 0.30:.0f}" ry="{h * 0.10:.0f}" '
        f'fill="#ffcf92" opacity="0.13" filter="url(#soft)"/>'
    )
    # лыжня
    for dx in (-24, 24):
        p.append(
            f'  <path d="M{w * 0.44 + dx:.0f},{h} C{w * 0.55 + dx:.0f},{h * 0.95:.0f} '
            f'{w * 0.68 + dx:.0f},{h * 0.905:.0f} {w * 0.82 + dx:.0f},{h * 0.868:.0f}" '
            f'fill="none" stroke="#dceaf3" stroke-opacity="0.26" stroke-width="5" stroke-linecap="round"/>'
        )
    # мелкие штрихи снега на поле
    for _ in range(90):
        x = rnd.uniform(0, w)
        y = rnd.uniform(h * 0.88, h)
        p.append(
            f'  <path d="M{x:.0f},{y:.0f} h{rnd.uniform(20, 90):.0f}" stroke="#cfe6f2" '
            f'stroke-opacity="{rnd.uniform(0.02, 0.09):.2f}" stroke-width="2" stroke-linecap="round"/>'
        )
    p.append(snow(w, h, rnd, count=150, opacity=0.35))
    p.append(grain_layer(w, h, 0.10))
    return svg(w, h, "\n".join(p))


def make_ski():
    w, h = 1200, 1500
    rnd = random.Random(7)

    p = [defs(w, h, "#071119", "#18313f", "#4e7789", "#e8f4ff", "#eaf6ff")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(clouds(w, h, rnd, count=6, color="#d7e8f3", opacity=0.11, y_from=0.04, y_to=0.28, rmin=120, rmax=340))
    p.append(f'  <circle cx="{w * 0.33:.0f}" cy="{h * 0.20:.0f}" r="390" fill="url(#glow)" opacity="0.6"/>')
    p.append(ridge(w, h, h * 0.335, 32, 260, rnd, "#2c4e5e", 0.72, stroke="#dcebf5", sw=1.8, snow="#e8f3fa", snow_h=18))
    p.append(f'  <rect x="0" y="{h * 0.29:.0f}" width="{w}" height="{h * 0.30:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.6"/>')
    p.append(firs(w, h, h * 0.555, rnd, count=36, color="#16303c", opacity=0.5, hmin=110, hmax=300))
    p.append(f'  <rect x="0" y="{h * 0.545:.0f}" width="{w}" height="{h * 0.25:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.5"/>')
    p.append(firs(w, h, h * 0.80, rnd, count=18, color="#06121a", opacity=0.96, hmin=200, hmax=470))
    # снег
    p.append(
        f'  <path d="M0,{h * 0.878:.0f} C{w * 0.30:.0f},{h * 0.848:.0f} {w * 0.62:.0f},{h * 0.912:.0f} '
        f'{w},{h * 0.868:.0f} L{w},{h} L0,{h} Z" fill="#0a1c25"/>'
    )
    p.append(
        f'  <path d="M0,{h * 0.900:.0f} C{w * 0.32:.0f},{h * 0.872:.0f} {w * 0.64:.0f},{h * 0.932:.0f} '
        f'{w},{h * 0.892:.0f} L{w},{h} L0,{h} Z" fill="#cfe3ee" opacity="0.11"/>'
    )
    # следы лыжни
    for dx in (-30, 30):
        p.append(
            f'  <path d="M{w * 0.48 + dx:.0f},{h} C{w * 0.53 + dx:.0f},{h * 0.955:.0f} '
            f'{w * 0.50 + dx:.0f},{h * 0.925:.0f} {w * 0.44 + dx:.0f},{h * 0.898:.0f}" '
            f'fill="none" stroke="#e6f2fa" stroke-opacity="0.24" stroke-width="6" stroke-linecap="round"/>'
        )
    # блики на снегу
    for _ in range(70):
        x = rnd.uniform(0, w)
        y = rnd.uniform(h * 0.885, h)
        p.append(
            f'  <path d="M{x:.0f},{y:.0f} h{rnd.uniform(18, 80):.0f}" stroke="#e8f5fc" '
            f'stroke-opacity="{rnd.uniform(0.02, 0.10):.2f}" stroke-width="2.5" stroke-linecap="round"/>'
        )
    p.append(snow(w, h, rnd, count=240, opacity=0.5))
    p.append(grain_layer(w, h, 0.10))
    return svg(w, h, "\n".join(p))


def make_tri():
    w, h = 1200, 1500
    rnd = random.Random(23)
    sun_x, water_top = w * 0.62, h * 0.455

    p = [defs(w, h, "#030f16", "#0b3543", "#20808a", "#c8f6ff", "#d9f8ff")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(clouds(w, h, rnd, count=6, color="#cbeef5", opacity=0.10, y_from=0.05, y_to=0.30, rmin=140, rmax=380))
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{h * 0.245:.0f}" r="360" fill="url(#glow)" opacity="0.6"/>')
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{h * 0.245:.0f}" r="34" fill="#f2ffff" opacity="0.9"/>')
    # дальний берег
    p.append(ridge(w, h, h * 0.40, 26, 250, rnd, "#123642", 0.88, stroke="#9fd6dd", sw=1.5, snow="#a9d7de", snow_h=14))
    p.append(f'  <rect x="0" y="{h * 0.385:.0f}" width="{w}" height="{h * 0.10:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.5"/>')
    # вода
    p.append(waves(w, h, water_top, h * 1.02,
                   ["#10505f", "#0d4451", "#0b3945", "#092e38", "#07242c", "#061c23"],
                   rnd, amp=11, step=22))
    # солнечная дорожка
    p.append(sun_path(w, h, sun_x, water_top, h, rnd, "#d8fbff", 0.34))
    # линия горизонта светится
    p.append(
        f'  <path d="M0,{water_top:.0f} L{w},{water_top:.0f}" stroke="#bff0f8" stroke-opacity="0.20" stroke-width="3"/>'
    )
    # буй
    p.append(f'  <circle cx="{w * 0.20:.0f}" cy="{h * 0.63:.0f}" r="9" fill="#ffb26b" opacity="0.5"/>')
    p.append(f'  <ellipse cx="{w * 0.20:.0f}" cy="{h * 0.634:.0f}" rx="34" ry="5" fill="#ffb26b" opacity="0.10"/>')
    p.append(grain_layer(w, h, 0.10))
    return svg(w, h, "\n".join(p))


def make_bike():
    w, h = 1200, 1500
    rnd = random.Random(41)
    sun_x, sun_y = w * 0.54, h * 0.375

    p = [defs(w, h, "#170d07", "#54290f", "#c47c3c", "#ffd9a0", "#ffe9cd")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(clouds(w, h, rnd, count=8, color="#ffd7a8", opacity=0.13, y_from=0.08, y_to=0.40, rmin=150, rmax=430))
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="430" fill="url(#glow)"/>')
    p.append(f'  <circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="56" fill="#fff0d2" opacity="0.92"/>')
    p.append(ridge(w, h, h * 0.47, 34, 300, rnd, "#5f3319", 0.82, stroke="#f0c79a", sw=1.5))
    p.append(f'  <rect x="0" y="{h * 0.455:.0f}" width="{w}" height="{h * 0.13:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.4"/>')
    p.append(ridge(w, h, h * 0.655, 28, 240, rnd, "#32190c", 0.96))
    p.append(
        f'  <path d="M0,{h * 0.815:.0f} C{w * 0.28:.0f},{h * 0.775:.0f} {w * 0.64:.0f},{h * 0.858:.0f} '
        f'{w},{h * 0.795:.0f} L{w},{h} L0,{h} Z" fill="#190b05"/>'
    )
    p.append(road(w, h, rnd, color="#f3d9b6", opacity=0.42))
    # тёплые блики на склонах
    for _ in range(50):
        x = rnd.uniform(0, w)
        y = rnd.uniform(h * 0.70, h * 0.99)
        p.append(
            f'  <path d="M{x:.0f},{y:.0f} h{rnd.uniform(20, 90):.0f}" stroke="#ffd2a0" '
            f'stroke-opacity="{rnd.uniform(0.02, 0.09):.2f}" stroke-width="2.5" stroke-linecap="round"/>'
        )
    p.append(grain_layer(w, h, 0.11))
    return svg(w, h, "\n".join(p))


def make_longevity():
    w, h = 1200, 1500
    rnd = random.Random(5)
    sun_y = h * 0.505

    p = [defs(w, h, "#080d13", "#1d3546", "#8fa398", "#ffe7c2", "#fff1d8")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(clouds(w, h, rnd, count=8, color="#e8dcc6", opacity=0.13, y_from=0.10, y_to=0.44, rmin=160, rmax=420))
    p.append(f'  <circle cx="{w * 0.5:.0f}" cy="{sun_y:.0f}" r="450" fill="url(#glow)" opacity="0.75"/>')
    p.append(f'  <circle cx="{w * 0.5:.0f}" cy="{sun_y:.0f}" r="52" fill="#fff6e0" opacity="0.92"/>')
    # дальние поля
    p.append(waves(w, h, h * 0.545, h * 0.80, ["#33474c", "#2a3d41", "#223134", "#1a2628"], rnd, amp=7, step=40))
    # блики солнца на поле
    p.append(
        f'  <ellipse cx="{w * 0.5:.0f}" cy="{h * 0.60:.0f}" rx="{w * 0.34:.0f}" ry="{h * 0.08:.0f}" '
        f'fill="#ffe3b4" opacity="0.16" filter="url(#soft)"/>'
    )
    # трава
    for _ in range(320):
        x = rnd.uniform(-20, w + 20)
        top = rnd.uniform(h * 0.60, h * 0.94)
        ln = rnd.uniform(40, 230) * (0.6 + 0.6 * (top - h * 0.6) / (h * 0.34))
        p.append(
            f'  <path d="M{x:.0f},{top:.0f} q{rnd.uniform(-9, 9):.0f},{-ln / 2:.0f} {rnd.uniform(-16, 16):.0f},{-ln:.0f}" '
            f'fill="none" stroke="#0c1517" stroke-opacity="{rnd.uniform(0.10, 0.36):.2f}" stroke-width="{rnd.uniform(1, 3):.1f}"/>'
        )
    # дорога к солнцу
    p.append(
        f'  <path d="M{w * 0.34:.0f},{h} L{w * 0.476:.0f},{h * 0.545:.0f} L{w * 0.524:.0f},{h * 0.545:.0f} '
        f'L{w * 0.72:.0f},{h} Z" fill="#f0e4cc" opacity="0.14"/>'
    )
    # птицы
    for _ in range(5):
        bx = rnd.uniform(w * 0.15, w * 0.85)
        by = rnd.uniform(h * 0.18, h * 0.38)
        s = rnd.uniform(6, 13)
        p.append(
            f'  <path d="M{bx:.0f},{by:.0f} q{s * 0.6:.0f},{-s * 0.55:.0f} {s:.0f},0 '
            f'q{s * 0.4:.0f},{-s * 0.55:.0f} {s:.0f},0" fill="none" stroke="#0d1518" '
            f'stroke-opacity="0.35" stroke-width="1.8" stroke-linecap="round"/>'
        )
    p.append(grain_layer(w, h, 0.10))
    return svg(w, h, "\n".join(p))


def make_me():
    """Портретная карточка тренера: зимний лес с тёплым светом между стволами."""
    w, h = 1200, 1400
    rnd = random.Random(97)

    p = [defs(w, h, "#050a0e", "#13262f", "#4a6f79", "#ffd9a4", "#e6f3fa")]
    p.append(f'  <rect width="{w}" height="{h}" fill="url(#sky)"/>')
    p.append(f'  <circle cx="{w * 0.55:.0f}" cy="{h * 0.34:.0f}" r="400" fill="url(#glow)" opacity="0.65"/>')
    p.append(ridge(w, h, h * 0.36, 34, 280, rnd, "#1c3a47", 0.85, stroke="#cfe3ee", sw=1.7, snow="#dbeaf3", snow_h=20))
    p.append(f'  <rect x="0" y="{h * 0.33:.0f}" width="{w}" height="{h * 0.22:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.55"/>')

    # три плана леса — от светлого к тёмному
    p.append(firs(w, h, h * 0.60, rnd, count=26, color="#1b3540", opacity=0.55, hmin=180, hmax=380))
    p.append(f'  <rect x="0" y="{h * 0.55:.0f}" width="{w}" height="{h * 0.22:.0f}" fill="url(#mist)" filter="url(#soft)" opacity="0.4"/>')
    p.append(firs(w, h, h * 0.80, rnd, count=14, color="#0b1a20", opacity=0.9, hmin=320, hmax=640))
    p.append(firs(w, h, h * 0.99, rnd, count=7, color="#040c11", opacity=1.0, hmin=520, hmax=900))

    # снег
    p.append(
        f'  <path d="M0,{h * 0.885:.0f} C{w * 0.28:.0f},{h * 0.855:.0f} {w * 0.62:.0f},{h * 0.915:.0f} '
        f'{w},{h * 0.875:.0f} L{w},{h} L0,{h} Z" fill="#081319"/>'
    )
    # тёплый свет из глубины леса
    p.append(
        f'  <ellipse cx="{w * 0.55:.0f}" cy="{h * 0.86:.0f}" rx="{w * 0.26:.0f}" ry="{h * 0.10:.0f}" '
        f'fill="#ffcb8e" opacity="0.12" filter="url(#soft)"/>'
    )
    # лыжня
    for dx in (-26, 26):
        p.append(
            f'  <path d="M{w * 0.42 + dx:.0f},{h} C{w * 0.49 + dx:.0f},{h * 0.955:.0f} '
            f'{w * 0.53 + dx:.0f},{h * 0.925:.0f} {w * 0.56 + dx:.0f},{h * 0.888:.0f}" '
            f'fill="none" stroke="#e6f2fa" stroke-opacity="0.22" stroke-width="6" stroke-linecap="round"/>'
        )
    p.append(snow(w, h, rnd, count=170, opacity=0.4))
    p.append(grain_layer(w, h, 0.11))
    return svg(w, h, "\n".join(p))


SCENES = {
    "hero.svg": make_hero,
    "ski.svg": make_ski,
    "tri.svg": make_tri,
    "bike.svg": make_bike,
    "longevity.svg": make_longevity,
    "me.svg": make_me,
}


if __name__ == "__main__":
    for name, fn in SCENES.items():
        (OUT / name).write_text(fn(), encoding="utf-8")
        print("ok", name)