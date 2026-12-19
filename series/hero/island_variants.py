#!/usr/bin/env python3
"""10 вариантов героя с волосами как у героя «Острова» (силуэт крупными прядями, блики, пряди на ветру, чёлка набок
заострёнными прядями), лицо как на твоих фото, без родинки. Вариации: объём, волнистость, длина и сторона чёлки."""
import math, random, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "island"))
import ref_style as R
from ref_style import lin, uid, SKIN, SKIN_D, SKIN_L, HAIR, HAIR_L

TEE, TEE_D = "#8a9a84", "#66745f"


def head(hy, v, face="calm"):
    ids = {n: uid(n) for n in ("sk", "hr")}
    s = f'<defs>{lin(ids["sk"], [(0, SKIN), (.74, SKIN), (.74, "#c08c70"), (1, "#c08c70")], 0, 0, 1, 0)}{lin(ids["hr"], [(0, HAIR), (1, HAIR)])}</defs>'
    # шея и футболка
    s += f'<path d="M-130 {hy + 210} C-124 {hy + 150} -86 {hy + 124} -36 {hy + 118} L36 {hy + 118} C86 {hy + 124} 124 {hy + 150} 130 {hy + 210} Z" fill="{TEE}"/>'
    s += f'<path d="M40 {hy + 120} C86 {hy + 128} 124 {hy + 152} 130 {hy + 210} L72 {hy + 210} C72 {hy + 176} 60 {hy + 140} 40 {hy + 120} Z" fill="{TEE_D}"/>'
    s += f'<path d="M-28 {hy + 120} Q0 {hy + 138} 28 {hy + 120}" stroke="{TEE_D}" stroke-width="7" fill="none"/>'
    s += f'<path d="M-24 {hy + 70} L24 {hy + 70} L28 {hy + 122} L-28 {hy + 122} Z" fill="url(#{ids["sk"]})"/>'
    s += f'<path d="M-24 {hy + 96} Q0 {hy + 112} 24 {hy + 96} L24 {hy + 110} Q0 {hy + 124} -24 {hy + 110} Z" fill="{SKIN_D}" opacity=".35"/>'
    for sg in (-1, 1):
        s += f'<path d="M{56 * sg} {hy + 2} C{70 * sg} {hy - 6} {74 * sg} {hy + 26} {58 * sg} {hy + 34} Z" fill="#d9a882"/>'
    w = v.get("fw", 1.0)
    face_d = (f"M0 {hy - 84} C{38 * w:.0f} {hy - 84} {60 * w:.0f} {hy - 58} {60 * w:.0f} {hy - 16} C{60 * w:.0f} {hy + 14} {54 * w:.0f} {hy + 40} 40 {hy + 60} "
              f"C28 {hy + 76} 14 {hy + 84} 0 {hy + 84} C-14 {hy + 84} -28 {hy + 76} -40 {hy + 60} C{-54 * w:.0f} {hy + 40} {-60 * w:.0f} {hy + 14} {-60 * w:.0f} {hy - 16} C{-60 * w:.0f} {hy - 58} {-38 * w:.0f} {hy - 84} 0 {hy - 84} Z")
    # лицо в манере канала-референса: плоская кожа одним тоном, мягкая тень сбоку, тонкая светлая кромка; простые черты
    SKF, SKS = "#d9a882", "#c49170"
    s += f'<path d="{face_d}" fill="{SKF}"/>'
    s += (f'<path d="M{60 * w:.0f} {hy - 16} C{60 * w:.0f} {hy + 14} {54 * w:.0f} {hy + 40} 40 {hy + 60} C28 {hy + 76} 14 {hy + 84} 0 {hy + 84} '
          f'C22 {hy + 70} {38 * w:.0f} {hy + 40} {44 * w:.0f} {hy} C{48 * w:.0f} {hy - 30} {46 * w:.0f} {hy - 60} {40 * w:.0f} {hy - 76} C{54 * w:.0f} {hy - 64} {60 * w:.0f} {hy - 44} {60 * w:.0f} {hy - 16} Z" fill="{SKS}" opacity=".8"/>')
    s += f'<path d="M{-60 * w:.0f} {hy - 16} C{-60 * w:.0f} {hy + 14} {-54 * w:.0f} {hy + 40} -40 {hy + 60} C-28 {hy + 76} -14 {hy + 84} 0 {hy + 84}" fill="none" stroke="#fff2dc" stroke-width="2.2" opacity=".75"/>'
    ey = hy + 6; lid = v.get("lid", 0.5)
    tilt = {"calm": 0, "worried": -4, "determined": 3}[face]
    for sg in (-1, 1):
        ex = 22 * sg; h = 7 - 3 * lid; ec = uid("ec")
        eye = f"M{ex - 11} {ey} Q{ex} {ey - h:.1f} {ex + 11} {ey} Q{ex} {ey + 4} {ex - 11} {ey} Z"
        s += (f'<clipPath id="{ec}"><path d="{eye}"/></clipPath><path d="{eye}" fill="#efe4d6"/>'
              f'<circle cx="{ex + sg}" cy="{ey - .5}" r="4.6" fill="#3a2418" clip-path="url(#{ec})"/>'
              f'<path d="M{ex - 12} {ey + .5} Q{ex} {ey - h - 1.5:.1f} {ex + 12} {ey}" fill="none" stroke="#2a1a16" stroke-width="2.6" stroke-linecap="round"/>'
              f'<path d="M{ex - 9 * sg} {ey - 14 + tilt * (1 if sg < 0 else 0):.1f} Q{ex + 2 * sg} {ey - 17} {ex + 12 * sg} {ey - 15 + tilt * (1 if sg > 0 else 0) * .4:.1f}" fill="none" stroke="{HAIR}" stroke-width="4" stroke-linecap="round"/>')
    s += f'<path d="M2 {ey + 6} L6 {ey + 26} L-2 {ey + 28}" fill="none" stroke="{SKS}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    my = ey + 44
    s += f'<path d="M-9 {my} Q0 {my + {"calm": 1.5, "worried": -2, "determined": 0.5}[face]} 9 {my}" fill="none" stroke="#9a5a50" stroke-width="3" stroke-linecap="round"/>'
    s += f'<path d="M-6 {my + 5} Q0 {my + 8} 6 {my + 5}" fill="none" stroke="#c8806e" stroke-width="3" stroke-linecap="round" opacity=".6"/>'
    # шевелюра: силуэт крупными прядями (как у героя «Острова»)
    hs = ''
    rnd = random.Random(v["seed"]); vol = v["vol"]; lob = v["lob"]; ws = v["wind"]
    pts = []
    for i in range(15):
        a_ = math.radians(168 + i * (204 / 14))
        r_ = 84 + (lob if i % 2 else -2) + rnd.uniform(-4, 6) + (vol if 4 < i < 10 else vol * .4)
        sway = ws * 10 * (1 - abs(i - 7) / 7)
        pts.append((r_ * math.cos(a_) * 0.95 * w + sway, hy - 20 + r_ * math.sin(a_) * 0.98))
    hair_d = f"M{-62 * w:.0f} {hy + v['side']} "
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        hair_d += f"Q{(x1 + x2) / 2 * 1.12:.1f} {(y1 + y2) / 2 - 12:.1f} {x2:.1f} {y2:.1f} "
    hair_d += f"L{62 * w:.0f} {hy + v['side']} L{58 * w:.0f} {hy - 18} "
    fl = v["fl"]; sd = 1; SD = v["dir"]   # длина чёлки и сторона зачёса
    base = [(52, -40), (38, -22), (34, -50), (16, -26), (12, -54), (-8, -30), (-12, -56), (-32, -32), (-36, -54), (-56, -30), (-58, -16)]
    for (fx, fy) in base:
        tip = fy > -45   # кончики прядей
        yy = fy + (fl if tip else 0) * (0.6 + 0.4 * ((fx * sd + 60) / 120))
        hair_d += f"L{fx * sd * w + (ws * 6 if not tip else sd * 6):.1f} {hy + yy:.1f} "
    hair_d += "Z"
    hs += f'<path d="{hair_d}" fill="url(#{ids["hr"]})"/>'
    for i in range(7):
        x0 = (-44 + i * 15) * w; y0 = hy - 92 - vol * .6 + abs(i - 3) * 6
        hs += f'<path d="M{x0:.0f} {y0:.0f} Q{x0 + 8 * sd + ws * 6:.1f} {y0 + 22:.0f} {x0 - 4 * sd:.0f} {y0 + 44:.0f}" fill="none" stroke="{HAIR_L}" stroke-width="{5 if i % 2 else 3}" stroke-linecap="round" opacity=".7"/>'
    hs += f'<path d="M{-30 * w:.0f} {hy - 92 - vol * .6:.0f} Q0 {hy - 104 - vol * .6:.0f} {34 * w:.0f} {hy - 90 - vol * .6:.0f}" fill="none" stroke="{HAIR_L}" stroke-width="5" stroke-linecap="round" opacity=".35"/>'
    for (bx, by, L) in ((-34, hy - 96, 30), (4, hy - 104, 36), (38, hy - 92, 26)):
        by -= vol * .6; bx *= w
        ex_ = bx + L * 0.8 * sd + ws * 18; ey_ = by - L * 0.1 + 6
        hs += f'<path d="M{bx - 10:.0f} {by + 10:.0f} Q{(bx + ex_) / 2:.1f} {by - L * .32:.1f} {ex_:.1f} {ey_:.1f} Q{(bx + ex_) / 2 + 2:.1f} {by - L * .05:.1f} {bx + 10:.0f} {by + 12:.0f} Z" fill="url(#{ids["hr"]})"/>'
    s += f'<g transform="scale({SD} 1)">{hs}</g>'
    return s


V = [
    dict(seed=11, vol=4, lob=8, wind=.3, side=21, fl=0, dir=1, lid=.5),
    dict(seed=12, vol=12, lob=10, wind=.6, side=22, fl=6, dir=1, lid=.6),
    dict(seed=13, vol=2, lob=6, wind=0, side=19, fl=4, dir=-1, lid=.5),
    dict(seed=14, vol=16, lob=12, wind=.8, side=22, fl=10, dir=1, lid=.55, fw=1.04),
    dict(seed=15, vol=8, lob=8, wind=.4, side=21, fl=14, dir=1, lid=.65),
    dict(seed=16, vol=0, lob=6, wind=.2, side=16, fl=-4, dir=-1, lid=.45),
    dict(seed=17, vol=20, lob=14, wind=1.0, side=22, fl=8, dir=1, lid=.55, fw=1.05),
    dict(seed=18, vol=10, lob=10, wind=.5, side=22, fl=16, dir=-1, lid=.5),
    dict(seed=19, vol=6, lob=6, wind=.3, side=22, fl=6, dir=1, lid=.68, fw=.97),
    dict(seed=20, vol=14, lob=12, wind=.7, side=22, fl=10, dir=-1, lid=.52),
]

if __name__ == "__main__":
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#2e2a5a"/><stop offset=".55" stop-color="#8a5a7a"/><stop offset="1" stop-color="#e8a874"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>')
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 220 + (i // 2) * 372; cl = f"cl{i}"
        s += (f'<clipPath id="{cl}"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" rx="20"/></clipPath><g clip-path="url(#{cl})">'
              f'<rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" fill="#fff" opacity=".07"/><g transform="translate({cx} {cy + 30}) scale(1.45)">{head(0, v, ("calm", "worried", "determined")[i % 3])}</g></g>')
        s += f'<circle cx="{cx - 215}" cy="{cy - 160}" r="30" fill="#ffcf4a"/><text x="{cx - 215}" y="{cy - 149}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#1a1620">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_island_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
