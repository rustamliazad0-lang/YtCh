#!/usr/bin/env python3
"""Общие кисти для кадров новых историй (герой-вариант 9, руки по референсам, типографика)."""
import math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from style_variants import bust as _bust, V as _V, SK, SKS, RIM, HR, HRF, TEE, TEE_D
FONT = "Bahnschrift, 'DIN Condensed', 'Arial Narrow', Arial, sans-serif"
RENDER = os.path.join(HERE, "..", "bunker", "render_frames.js")
_u = [0]


def uid(p="u"):
    _u[0] += 1; return f"{p}{_u[0]}"


def doc(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{defs}</defs>{body}</svg>'


def save(files, outdir, name, svg):
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, name + ".svg"); open(fn, "w").write(svg); files.append(fn)


def render(files):
    subprocess.run(["node", RENDER, "--png"] + files, check=True)


def cap(text, y=1380, size=84, w=1400):
    parts = text.split("*")
    sp = "".join(f'<tspan fill="{"#ffcf4a" if k % 2 else "#ffffff"}">{p}</tspan>' for k, p in enumerate(parts) if p)
    n = len(text.replace("*", "")); size = min(size, int(w / max(1, n)))
    return (f'<text x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'style="paint-order:stroke" stroke="#111" stroke-width="14" stroke-linejoin="round">{sp}</text>')


def hud(txt, tag=None, tagcol="#d8362b"):
    w = len(txt) * 15 + 40
    s = (f'<g transform="translate(40 60)"><rect width="{w}" height="46" rx="10" fill="#0e0f14" opacity=".72"/>'
         f'<text x="{w / 2}" y="31" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#c8ccd8">{txt}</text></g>')
    if tag:
        tw = len(tag) * 17 + 36
        s += (f'<g transform="translate({40 + w + 14} 60)"><rect width="{tw}" height="46" rx="10" fill="{tagcol}"/>'
              f'<text x="{tw / 2}" y="32" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="26" fill="#fff">{tag}</text></g>')
    return s


def emil_bust(x, y, s=1.0, face="calm"):
    """Герой (вариант 9) по грудь, лицо фронтально."""
    return f'<g transform="translate({x} {y}) scale({s})">{_bust(_V[8], face)}</g>'


def hero_back(x, y, s=1.0):
    """Герой со спины, по пояс: волосы, шея, плечи в футболке, светлая кромка слева."""
    r = random.Random(9)
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += f'<path d="M-104 330 C-100 214 -66 166 -30 156 L30 156 C66 166 100 214 104 330 L104 700 L-104 700 Z" fill="{TEE}"/>'
    o += f'<path d="M32 158 C68 170 100 216 104 330 L104 700 L60 700 L60 330 C58 262 48 200 32 158 Z" fill="{TEE_D}"/>'
    o += f'<path d="M-104 330 C-100 214 -66 166 -30 156" stroke="{RIM}" stroke-width="3" fill="none" opacity=".7"/>'
    o += f'<rect x="-24" y="70" width="48" height="96" fill="{SK}"/><rect x="6" y="70" width="18" height="96" fill="{SKS}"/>'
    for sg in (-1, 1):
        o += f'<ellipse cx="{sg * 62}" cy="30" rx="8" ry="15" fill="{SK if sg < 0 else SKS}"/>'
    # затылок: форма головы, волнистый нижний край на шее
    o += f'<path d="M-68 40 C-82 -30 -60 -96 0 -98 C60 -96 82 -30 68 40 C60 64 44 84 20 94 C8 84 -8 84 -20 94 C-44 84 -60 64 -68 40 Z" fill="{HR}"/>'
    for k in range(9):   # скруглённые локоны по контуру
        a = math.pi * (1.02 + .96 * k / 8); cx = 74 * math.cos(a); cy = -4 + 90 * math.sin(a)
        o += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{14 + r.uniform(0, 4):.0f}" ry="10" transform="rotate({math.degrees(a) + 90:.0f} {cx:.0f} {cy:.0f})" fill="{HR}"/>'
    o += f'<path d="M-18 -78 C-4 -92 22 -90 40 -74 C24 -76 8 -70 -6 -56 C-12 -64 -16 -70 -18 -78 Z" fill="{HRF}"/>'
    o += f'<path d="M-62 -30 C-64 -66 -42 -92 -10 -96" stroke="{RIM}" stroke-width="2.4" fill="none" opacity=".75"/>'
    return o + '</g>'


def grip(x, y, s=1.0, rot=0.0, shade=True):
    """Кисть, обхватывающая вертикальный предмет (рисуется поверх него). Плоский силуэт, длинные пальцы без суставов,
    большой палец сбоку, светлая кромка (как в референсах)."""
    o = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
    o += f'<path d="M-52 320 L52 320 L60 120 L-58 120 Z" fill="{SK}"/><path d="M8 320 L52 320 L60 120 L8 120 Z" fill="{SKS}" opacity=".7"/>'   # запястье и тыльная сторона
    o += f'<path d="M-68 -30 C-72 40 -66 100 -58 124 L62 124 C70 90 76 30 70 -30 Z" fill="{SK}"/>'                                              # ладонь
    for i in range(4):   # пальцы
        yy = -52 + i * 38; ln = 92 - i * 4
        o += f'<rect x="{-ln + 28}" y="{yy}" width="{ln + 44}" height="36" rx="18" fill="{SK}"/>'
        o += f'<path d="M{-ln + 40} {yy + 30} L{ln - 34} {yy + 30}" stroke="{SKS}" stroke-width="5" opacity=".6"/>'
    o += f'<path d="M-72 40 C-96 0 -92 -60 -66 -86 C-50 -100 -34 -86 -38 -66 C-44 -34 -50 0 -52 30 Z" fill="{SK}"/>'                              # большой палец
    o += f'<path d="M72 -30 C78 40 74 100 66 124" stroke="{SKS}" stroke-width="10" fill="none" opacity=".8"/>'
    o += f'<path d="M-68 -30 C-72 40 -66 100 -58 124" stroke="{RIM}" stroke-width="3" fill="none" opacity=".8"/>'
    return o + '</g>'


def sleeve(x, y, w=190, h=520, rot=0, col="#b8322a", dark="#7e2230"):
    return (f'<g transform="translate({x} {y}) rotate({rot})"><path d="M{-w / 2} 0 L{w / 2} 0 L{w * .62} {h} L{-w * .62} {h} Z" fill="{col}"/>'
            f'<path d="M{w * .1} 0 L{w / 2} 0 L{w * .62} {h} L{w * .16} {h} Z" fill="{dark}" opacity=".7"/>'
            + "".join(f'<path d="M{-w * .3 + k * w * .22} {h * .15} q{8 - k * 3} {h * .3} {k * 4 - 6} {h * .55}" stroke="{dark}" stroke-width="5" fill="none" opacity=".6"/>' for k in range(3)) + '</g>')


def ruler(x, y, L=620, vertical=True, nums=True):
    """Линейка с делениями: вертикальная, верхний край в точке (x, y)."""
    o = f'<g transform="translate({x} {y})">'
    o += f'<rect x="-34" y="0" width="68" height="{L}" rx="6" fill="#e8d8a8"/><rect x="10" y="0" width="24" height="{L}" fill="#c8b888" opacity=".7"/>'
    for k in range(0, L // 8):
        ln = 26 if k % 5 == 0 else 14
        o += f'<line x1="-34" y1="{k * 8 + 6}" x2="{-34 + ln}" y2="{k * 8 + 6}" stroke="#2a1a10" stroke-width="2"/>'
        if nums and k % 10 == 0 and k:
            o += f'<text x="-8" y="{k * 8 + 4}" font-family="{FONT}" font-weight="800" font-size="18" fill="#2a1a10">{k // 10}</text>'
    return o + '</g>'


def blur(id_, sd):
    return f'<filter id="{id_}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{sd}" edgeMode="duplicate"/></filter>'


def stars(n, seed, y0=0, y1=900, op=1.0):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(0, 1080):.0f}" cy="{r.uniform(y0, y1):.0f}" r="{r.uniform(.8, 2.4):.1f}" fill="#fff" opacity="{r.uniform(.3, 1) * op:.2f}"/>' for _ in range(n))
