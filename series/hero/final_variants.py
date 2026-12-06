#!/usr/bin/env python3
"""Герой: волосы как у героя «Острова» (силуэт крупными прядями, кончики заострены, блики только внутри волос),
но с пробором посередине — чёлка двумя шторками волной до бровей; объём сверху и по бокам.
Лицо в стиле канала-референса: меньше, мужская челюсть, простые черты, плоская кожа, тонкая кромка."""
import math, random, os, subprocess

SK, SKS, RIM = "#d9a882", "#c08c6c", "#fff2dc"
HR, HRL = "#221a1c", "#4e3a36"
TEE, TEE_D = "#8a9a84", "#66745f"


def hair(v):
    r = random.Random(v["seed"]); vol, lob, w, br = v["vol"], v["lob"], v["w"], v["brow_y"]
    # силуэт шапки крупными прядями (как в «Острове»): 15 точек по дуге, через одну выступают
    pts = []
    for i in range(15):
        a = math.radians(170 + i * (200 / 14))
        rr = 70 + (lob * .5 if i % 2 else 0) + r.uniform(-3, 4) + (vol if 4 < i < 10 else vol * .45)
        pts.append((rr * math.cos(a) * w, -26 + rr * math.sin(a) * 1.05))
    d = f"M{-62 * w:.0f} {v['side'] - 14} "
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        d += f"Q{(x1 + x2) / 2 * 1.1:.1f} {(y1 + y2) / 2 - 10:.1f} {x2:.1f} {y2:.1f} "
    d += f"L{62 * w:.0f} {v['side'] - 14} L{58 * w:.0f} -18 "
    # шторки: справа от пробора к правому виску, кончики-зубцы; у пробора выше, к вискам до бровей
    n = v["n"]
    right = []
    for k in range(n + 1):
        u = k / n; x = (6 + 52 * u) * w
        tip = br + 6 - (1 - u) ** 1.6 * v["gap"]       # у пробора выше (виден лоб), к краю у бровей
        root = tip - 16 - 6 * u
        right.append((x, root)); right.append((x + 5 * w, tip))
    left = [(-x, y) for x, y in right]
    for x, y in right[::-1]:
        d += f"L{x:.1f} {y:.1f} "
    d += f"L0 {br - v['gap'] - 20:.0f} "    # пробор
    for x, y in left:
        d += f"L{x:.1f} {y:.1f} "
    d += "Z"
    o = f'<path d="{d}" fill="{HR}"/>'
    # блики: только по шапке, внутри силуэта, вдоль пробора наружу
    for sg in (-1, 1):
        for k in range(4):
            x0 = sg * 4; y0 = -100 - vol * .7 + k * 3
            x1 = sg * (22 + 10 * k) * w; y1 = br - v["gap"] - 14 + k * 4
            o += f'<path d="M{x0:.0f} {y0:.0f} Q{(x0 + x1) / 2 + sg * 16:.0f} {(y0 + y1) / 2 - 10:.0f} {x1:.0f} {y1:.0f}" stroke="{HRL}" stroke-width="{4 if k % 2 else 3}" fill="none" stroke-linecap="round" opacity="{.8 if sg < 0 else .45}"/>'
    o += f'<path d="M{-40 * w:.0f} {-104 - vol * .8:.0f} Q0 {-118 - vol:.0f} {40 * w:.0f} {-104 - vol * .8:.0f}" stroke="{HRL}" stroke-width="4" fill="none" opacity=".4"/>'
    return o


def bust(v, face="calm"):
    jw, fs = v["jaw"], v["fs"]
    o = f'<path d="M-150 220 C-142 156 -96 128 -40 122 L40 122 C96 128 142 156 150 220 Z" fill="{TEE}"/>'
    o += f'<path d="M44 124 C96 132 142 158 150 220 L84 220 C84 182 70 144 44 124 Z" fill="{TEE_D}"/>'
    o += f'<path d="M-30 124 Q0 144 30 124" stroke="{TEE_D}" stroke-width="7" fill="none"/>'
    o += f'<path d="M-22 56 L22 56 L28 128 L-28 128 Z" fill="{SK}"/><path d="M-24 76 Q0 96 24 76 L24 92 Q0 110 -24 92 Z" fill="{SKS}"/>'
    o += f'<g transform="scale({fs})">'
    for sg in (-1, 1):
        o += f'<ellipse cx="{sg * 57}" cy="0" rx="9" ry="15" fill="{SK if sg < 0 else SKS}"/>'
    fd = (f"M0 -84 C36 -84 57 -62 57 -24 C57 4 {55 * jw:.0f} 30 {49 * jw:.0f} 48 C{43 * jw:.0f} 64 {24 * jw:.0f} 80 0 82 "
          f"C{-24 * jw:.0f} 80 {-43 * jw:.0f} 64 {-49 * jw:.0f} 48 C{-55 * jw:.0f} 30 -57 4 -57 -24 C-57 -62 -36 -84 0 -84 Z")
    o += f'<path d="{fd}" fill="{SK}"/>'
    o += f'<path d="M57 -24 C57 4 {55 * jw:.0f} 30 {49 * jw:.0f} 48 C{43 * jw:.0f} 64 {24 * jw:.0f} 80 0 82 C20 72 {35 * jw:.0f} 52 41 20 C45 -10 45 -46 39 -70 C51 -60 57 -44 57 -24 Z" fill="{SKS}" opacity=".85"/>'
    o += f'<path d="M-57 -24 C-57 4 {-55 * jw:.0f} 30 {-49 * jw:.0f} 48 C{-43 * jw:.0f} 64 {-24 * jw:.0f} 80 0 82" stroke="{RIM}" stroke-width="2" fill="none" opacity=".75"/>'
    ey = 4; lid = v["lid"]; tilt = {"calm": 0, "worried": -4, "determined": 3}[face]
    for sg in (-1, 1):
        ex = 21 * sg; h = 5.5 - 2.6 * lid
        eye = f"M{ex - 10} {ey} Q{ex} {ey - h:.1f} {ex + 10} {ey} Q{ex} {ey + 3} {ex - 10} {ey} Z"
        o += f'<path d="{eye}" fill="#efe4d6"/><circle cx="{ex + sg * .5}" cy="{ey - .4}" r="{min(3.8, h):.1f}" fill="#2e1c14"/>'
        o += f'<path d="M{ex - 11} {ey + .4} Q{ex} {ey - h - 1.4:.1f} {ex + 11} {ey}" fill="none" stroke="#24160f" stroke-width="2.6" stroke-linecap="round"/>'
        o += f'<path d="M{ex - 12 * sg} {ey - 13 + (tilt if sg < 0 else 0):.1f} L{ex + 12 * sg} {ey - 14 + (tilt * .4 if sg > 0 else 0):.1f}" stroke="{HR}" stroke-width="4.6" stroke-linecap="round"/>'
    o += f'<path d="M2 8 L6 28 L-3 30" fill="none" stroke="{SKS}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    my = 48
    o += f'<path d="M-10 {my} Q0 {my + {"calm": 1, "worried": -2, "determined": 0}[face]} 10 {my}" fill="none" stroke="#8e5048" stroke-width="3" stroke-linecap="round"/>'
    o += f'<path d="M-7 {my + 5} Q0 {my + 8} 7 {my + 5}" fill="none" stroke="#c07c6a" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
    o += hair(v)
    return o + '</g>'


B = dict(brow_y=-12, side=12, n=5, lid=.55, jaw=1.02, fs=.9)
V = [dict(B, seed=1, vol=10, lob=10, w=1.06, gap=30),
     dict(B, seed=2, vol=18, lob=12, w=1.12, gap=26, side=18),
     dict(B, seed=3, vol=6, lob=8, w=1.02, gap=36, n=4),
     dict(B, seed=4, vol=24, lob=14, w=1.16, gap=24, side=22),
     dict(B, seed=5, vol=14, lob=10, w=1.08, gap=18, n=6),
     dict(B, seed=6, vol=8, lob=8, w=1.04, gap=40, jaw=1.06),
     dict(B, seed=7, vol=22, lob=12, w=1.14, gap=30, side=16),
     dict(B, seed=8, vol=16, lob=14, w=1.1, gap=22, n=6, side=20),
     dict(B, seed=9, vol=12, lob=10, w=1.08, gap=34, side=26, lid=.62),
     dict(B, seed=10, vol=20, lob=12, w=1.14, gap=28, n=4)]

if __name__ == "__main__":
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#f2dcb8"/><stop offset=".6" stop-color="#d8b48c"/><stop offset="1" stop-color="#6a5a78"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>')
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 220 + (i // 2) * 372; cl = f"cl{i}"
        s += (f'<clipPath id="{cl}"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" rx="20"/></clipPath><g clip-path="url(#{cl})">'
              f'<rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" fill="#000" opacity=".05"/><g transform="translate({cx} {cy + 6}) scale(1.6)">{bust(v, ("calm", "worried", "determined")[i % 3])}</g></g>')
        s += f'<circle cx="{cx - 215}" cy="{cy - 160}" r="30" fill="#2a2226"/><text x="{cx - 215}" y="{cy - 149}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#ffcf4a">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_final_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
