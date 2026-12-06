#!/usr/bin/env python3
"""Герой: объёмный middle part (пробор посередине), волнистые пряди шторками расходятся на обе стороны лба,
объём сверху и по бокам, прикрывают верх ушей. Лицо меньше и мужественнее: квадратнее челюсть, уже глаза, прямые брови.
Лицо в стиле канала-референса (плоская кожа, тонкая кромка, простые черты), волосы прядями с бликами как у «Острова»."""
import math, random, os, subprocess

SK, SKS, RIM = "#d9a882", "#c08c6c", "#fff2dc"
HR, HRL, HRD = "#221a1c", "#5a443e", "#120c0e"
TEE, TEE_D = "#8a9a84", "#66745f"


def lock(x0, y0, x1, y1, w, bend, sw=0.0):
    """Волнистая прядь-лента от корня (x0,y0) к кончику (x1,y1), ширина w у корня, S-изгиб bend."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) or 1; nx, ny = nx / L, ny / L
    a = (x0 + nx * w, y0 + ny * w); b = (x0 - nx * w, y0 - ny * w)
    c1 = (mx + nx * (w * .6 + bend), my + ny * (w * .6 + bend)); c2 = (mx - nx * (w * .6 - bend), my - ny * (w * .6 - bend))
    tip = (x1 + sw, y1)
    return f"M{a[0]:.1f} {a[1]:.1f} Q{c1[0]:.1f} {c1[1]:.1f} {tip[0]:.1f} {tip[1]:.1f} Q{c2[0]:.1f} {c2[1]:.1f} {b[0]:.1f} {b[1]:.1f} Z"


def hair(v, seed):
    r = random.Random(seed); vol, wave, ln, wd = v["vol"], v["wave"], v["len"], v["w"]
    o = ""
    # общий объём (за прядями): широкая шапка, по бокам до верха ушей
    o += (f'<path d="M{-74 * wd:.0f} {-2 + ln * .3:.0f} C{-88 * wd:.0f} -40 {-86 * wd:.0f} {-96 - vol:.0f} {-40 * wd:.0f} {-112 - vol:.0f} '
          f'C-14 {-120 - vol:.0f} 14 {-120 - vol:.0f} {40 * wd:.0f} {-112 - vol:.0f} C{86 * wd:.0f} {-96 - vol:.0f} {88 * wd:.0f} -40 {74 * wd:.0f} {-2 + ln * .3:.0f} '
          f'C{64 * wd:.0f} -40 {40 * wd:.0f} -70 0 -86 C{-40 * wd:.0f} -70 {-64 * wd:.0f} -40 {-74 * wd:.0f} {-2 + ln * .3:.0f} Z" fill="{HR}"/>')
    # пряди от пробора (0, верх) шторками на обе стороны: каждая волной вниз к виску; кончики у бровей и ушей
    for sg in (-1, 1):
        for k in range(6):
            u = k / 5
            x0 = sg * (2 + 6 * u); y0 = -112 - vol + 4 * u
            x1 = sg * (24 + 56 * u) * wd; y1 = -80 + 58 * u + ln * u * .4
            o += f'<path d="{lock(x0, y0, x1, y1, 13 - 4 * u, sg * (10 + 10 * wave) * (1 - u * .4), sg * 4 * wave)}" fill="{HR}"/>'
        for k in range(3):   # внешние пряди над ушами, волной назад
            y = -60 + k * 16
            o += f'<path d="{lock(sg * 58 * wd, y - 30, sg * (80 + k * 4) * wd, y + 20 + ln * .3, 11, -sg * 8 * wave)}" fill="{HR}"/>'
    # блики и тени вдоль прядей
    for sg in (-1, 1):
        for k in range(5):
            u = .1 + k * .2
            x0 = sg * (6 + 8 * u); y0 = -108 - vol
            x1 = sg * (22 + 56 * u) * wd; y1 = -60 + 30 * u
            cx_, cy_ = (x0 + x1) / 2 + sg * (12 + 8 * wave), (y0 + y1) / 2 - 6
            col = HRL if sg < 0 else HRD
            o += f'<path d="M{x0:.0f} {y0:.0f} Q{cx_:.0f} {cy_:.0f} {x1:.0f} {y1:.0f}" stroke="{col}" stroke-width="{3 if k % 2 else 2.2}" fill="none" stroke-linecap="round" opacity=".8"/>'
    o += f'<path d="M-2 {-116 - vol:.0f} L-1 {-90 - vol * .5:.0f}" stroke="{HRD}" stroke-width="3" opacity=".9"/>'   # линия пробора
    o += f'<path d="M{-44 * wd:.0f} {-110 - vol:.0f} C{-70 * wd:.0f} {-98 - vol:.0f} {-84 * wd:.0f} -60 {-76 * wd:.0f} -20" stroke="{RIM}" stroke-width="2" fill="none" opacity=".6"/>'
    return o


def bust(v, face="calm"):
    jw, fs = v["jaw"], v["fs"]
    o = ""
    o += f'<path d="M-150 220 C-142 156 -96 128 -40 122 L40 122 C96 128 142 156 150 220 Z" fill="{TEE}"/>'
    o += f'<path d="M44 124 C96 132 142 158 150 220 L84 220 C84 182 70 144 44 124 Z" fill="{TEE_D}"/>'
    o += f'<path d="M-30 124 Q0 144 30 124" stroke="{TEE_D}" stroke-width="7" fill="none"/>'
    o += f'<path d="M-24 56 L24 56 L30 128 L-30 128 Z" fill="{SK}"/><path d="M-26 76 Q0 98 26 76 L26 92 Q0 112 -26 92 Z" fill="{SKS}"/>'
    o += f'<path d="M-30 128 L-24 56" stroke="{RIM}" stroke-width="2" opacity=".6"/>'
    o += f'<g transform="scale({fs})">'
    for sg in (-1, 1):
        o += f'<ellipse cx="{sg * 58}" cy="2" rx="9" ry="16" fill="{SK if sg < 0 else SKS}"/>'
    # лицо: прямые скулы, чётче челюсть с углами, подбородок шире (мужское)
    fd = (f"M0 -84 C36 -84 58 -62 58 -24 C58 4 {56 * jw:.0f} 30 {50 * jw:.0f} 48 C{44 * jw:.0f} 64 {24 * jw:.0f} 80 0 82 "
          f"C{-24 * jw:.0f} 80 {-44 * jw:.0f} 64 {-50 * jw:.0f} 48 C{-56 * jw:.0f} 30 -58 4 -58 -24 C-58 -62 -36 -84 0 -84 Z")
    o += f'<path d="{fd}" fill="{SK}"/>'
    o += f'<path d="M58 -24 C58 4 {56 * jw:.0f} 30 {50 * jw:.0f} 48 C{44 * jw:.0f} 64 {24 * jw:.0f} 80 0 82 C20 72 {36 * jw:.0f} 52 42 20 C46 -10 46 -46 40 -70 C52 -60 58 -44 58 -24 Z" fill="{SKS}" opacity=".85"/>'
    o += f'<path d="M-58 -24 C-58 4 {-56 * jw:.0f} 30 {-50 * jw:.0f} 48 C{-44 * jw:.0f} 64 {-24 * jw:.0f} 80 0 82" stroke="{RIM}" stroke-width="2" fill="none" opacity=".75"/>'
    ey = 2; lid = v["lid"]; tilt = {"calm": 0, "worried": -4, "determined": 3}[face]
    for sg in (-1, 1):
        ex = 21 * sg; h = 5.5 - 2.6 * lid
        eye = f"M{ex - 10} {ey} Q{ex} {ey - h:.1f} {ex + 10} {ey} Q{ex} {ey + 3} {ex - 10} {ey} Z"
        o += f'<path d="{eye}" fill="#efe4d6"/><circle cx="{ex + sg * .5}" cy="{ey - .4}" r="{min(3.8, h):.1f}" fill="#2e1c14"/>'
        o += f'<path d="M{ex - 11} {ey + .4} Q{ex} {ey - h - 1.4:.1f} {ex + 11} {ey}" fill="none" stroke="#24160f" stroke-width="2.6" stroke-linecap="round"/>'
        o += f'<path d="M{ex - 12 * sg} {ey - 13 + (tilt if sg < 0 else 0):.1f} L{ex + 12 * sg} {ey - 14 + (tilt * .4 if sg > 0 else 0):.1f}" stroke="{HR}" stroke-width="4.6" stroke-linecap="round"/>'
    o += f'<path d="M2 6 L6 26 L-3 28" fill="none" stroke="{SKS}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    my = 46
    o += f'<path d="M-10 {my} Q0 {my + {"calm": 1, "worried": -2, "determined": 0}[face]} 10 {my}" fill="none" stroke="#8e5048" stroke-width="3" stroke-linecap="round"/>'
    o += f'<path d="M-7 {my + 5} Q0 {my + 8} 7 {my + 5}" fill="none" stroke="#c07c6a" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
    o += hair(v, v["seed"])
    return o + '</g>'


V = [
    dict(seed=1, vol=14, wave=1.0, len=10, w=1.05, jaw=1.0, fs=.9, lid=.55),
    dict(seed=2, vol=22, wave=1.3, len=18, w=1.12, jaw=1.04, fs=.88, lid=.6),
    dict(seed=3, vol=8, wave=.8, len=6, w=1.0, jaw=.98, fs=.92, lid=.5),
    dict(seed=4, vol=28, wave=1.5, len=24, w=1.16, jaw=1.06, fs=.86, lid=.6),
    dict(seed=5, vol=18, wave=1.1, len=30, w=1.08, jaw=1.0, fs=.9, lid=.62),
    dict(seed=6, vol=12, wave=.6, len=12, w=1.04, jaw=1.08, fs=.9, lid=.45),
    dict(seed=7, vol=26, wave=1.2, len=14, w=1.14, jaw=1.02, fs=.87, lid=.55),
    dict(seed=8, vol=16, wave=1.4, len=22, w=1.1, jaw=.98, fs=.9, lid=.58),
    dict(seed=9, vol=20, wave=.9, len=34, w=1.1, jaw=1.04, fs=.88, lid=.65),
    dict(seed=10, vol=24, wave=1.6, len=16, w=1.18, jaw=1.0, fs=.86, lid=.52),
]

if __name__ == "__main__":
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#f2dcb8"/><stop offset=".6" stop-color="#d8b48c"/><stop offset="1" stop-color="#6a5a78"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>')
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 220 + (i // 2) * 372; cl = f"cl{i}"
        s += (f'<clipPath id="{cl}"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" rx="20"/></clipPath><g clip-path="url(#{cl})">'
              f'<rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" fill="#000" opacity=".05"/><g transform="translate({cx} {cy + 6}) scale(1.6)">{bust(v, ("calm", "worried", "determined")[i % 3])}</g></g>')
        s += f'<circle cx="{cx - 215}" cy="{cy - 160}" r="30" fill="#2a2226"/><text x="{cx - 215}" y="{cy - 149}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#ffcf4a">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_mp_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
