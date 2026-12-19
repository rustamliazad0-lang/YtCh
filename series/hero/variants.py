#!/usr/bin/env python3
"""10 вариантов героя (бюст) на выбор: разные причёски из волнистых прядей, форма лица, глаза. Без родинки."""
import math, random, os, subprocess
from hero2 import SKIN, SKIN_D, SKIN_L, HAIR, HAIR_D, HAIR_L, TEE, TEE_D, LIP, LIP_D, EYE, uid


def wavy(pts, amp, freq, seed):
    """Замкнутый контур с волнистым краем: точки (x, y) -> сглаженный путь, край волнится."""
    r = random.Random(seed); n = len(pts); out = []
    for i, (x, y) in enumerate(pts):
        a = amp * math.sin(i * freq + r.uniform(0, .6)) * r.uniform(.6, 1.0)
        out.append((x + a * .6, y + a))
    d = f"M{out[0][0]:.0f} {out[0][1]:.0f}"
    for i in range(n):
        p0, p1 = out[i], out[(i + 1) % n]
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        d += f" Q{p0[0]:.0f} {p0[1]:.0f} {mx:.0f} {my:.0f}"
    return d + " Z"


def ellipse_pts(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / (n - 1)), cy + ry * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def hair(v, seed):
    """v: vol (высота объёма), width, side (длина по бокам), part (пробор -1..1), fringe (насколько чёлка закрывает лоб 0..1),
    wave (волнистость края), lean (куда зачёсана чёлка -1 влево, 1 вправо)."""
    o = ""
    vol, wd, side, part, fr, wave, lean = v["vol"], v["w"], v["side"], v["part"], v["fringe"], v["wave"], v["lean"]
    # масса: верх по дуге, бока вниз до side
    top = ellipse_pts(0, -100, 108 * wd, 60 + vol, math.pi * 1.0, math.pi * 2.0, 22)
    sides = [(112 * wd, -100 + side * .5), (104 * wd, -60 + side), (88 * wd, -60 + side * .7), (90 * wd, -110)]
    left = [(-90 * wd, -110), (-88 * wd, -60 + side * .7), (-104 * wd, -60 + side), (-112 * wd, -100 + side * .5)]
    o += f'<path d="{wavy(left[::-1][:1] + top + sides + left, 7 + 10 * wave, 1.7, seed)}" fill="{HAIR}"/>'
    # чёлка: от пробора к противоположному краю, нижний край волной на уровне fr
    fy = -150 + 95 * fr
    px = part * 60
    fpts = [(px, -170 - vol * .6), (px + lean * 60, -150), (lean * 95, fy - 10), (lean * 70, fy + 8), (lean * 20, fy - 2), (-lean * 30, fy + 6), (-lean * 80, fy - 20), (-lean * 98, -120), (-lean * 70, -160)]
    o += f'<path d="{wavy(fpts, 5 + 8 * wave, 2.3, seed + 1)}" fill="{HAIR}"/>'
    # пряди: длинные плавные линии от пробора по форме головы, светлые на свету (слева) и тёмные в глубине
    r = random.Random(seed)
    for k in range(9):
        side_ = -1 if k % 2 else 1
        a = .15 + k * .09
        x0 = px + side_ * 6; y0 = -168 - vol * .5
        x1 = side_ * (40 + 70 * a) * wd; y1 = -150 + 60 * a + 40 * fr
        x2 = side_ * (70 + 40 * a) * wd; y2 = -110 + 70 * a
        col, w_, op = (HAIR_L, 4.5, .8) if side_ < 0 or k < 2 else (HAIR_D, 5, .9)
        o += f'<path d="M{x0:.0f} {y0:.0f} C{x1:.0f} {y1 - 40 * wave:.0f} {x2 - side_ * 20:.0f} {y2 - 20:.0f} {x2:.0f} {y2:.0f}" stroke="{col}" stroke-width="{w_}" fill="none" stroke-linecap="round" opacity="{op}"/>'
    # завиток-волна на кончике чёлки
    o += f'<path d="M{lean * 70:.0f} {fy - 20:.0f} q{lean * 16:.0f} 18 {lean * 4:.0f} 34" stroke="{HAIR_L}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
    return o


def bust(cx, cy, v, face, seed, s=1.0):
    cid = uid("bc")
    jaw = v.get("jaw", 1.0); lid = v.get("lid", .5); brow = v.get("brow", 10)
    o = f'<g transform="translate({cx} {cy}) scale({s})"><defs><clipPath id="{cid}"><rect x="20" y="-400" width="400" height="900"/></clipPath></defs>'
    # плечи и футболка
    tee = "M-190 330 C-180 230 -120 196 -50 186 L50 186 C120 196 180 230 190 330 Z"
    o += f'<path d="{tee}" fill="{TEE}"/><path d="{tee}" fill="{TEE_D}" clip-path="url(#{cid})"/>'
    o += f'<path d="M-40 188 Q0 214 40 188" stroke="{TEE_D}" stroke-width="10" fill="none"/>'
    o += f'<path d="M-34 100 L34 100 L40 196 L-40 196 Z" fill="{SKIN}"/><path d="M8 100 L34 100 L40 196 L14 196 Z" fill="{SKIN_D}"/>'
    o += f'<path d="M-36 118 Q0 140 36 118 L36 132 Q0 154 -36 132 Z" fill="#9a6a52" opacity=".35"/>'
    for sg in (-1, 1):
        o += f'<path d="M{sg * 92} -8 C{sg * 118} -20 {sg * 122} 30 {sg * 98} 44 Z" fill="{SKIN if sg < 0 else SKIN_D}"/>'
    face_d = (f"M-94 -60 C-98 -130 -60 -160 0 -160 C60 -160 98 -130 94 -60 C96 0 {90 * jaw:.0f} 50 {70 * jaw:.0f} 84 "
              f"C{48 * jaw:.0f} 116 22 128 0 128 C-22 128 {-48 * jaw:.0f} 116 {-70 * jaw:.0f} 84 C{-90 * jaw:.0f} 50 -96 0 -94 -60 Z")
    o += f'<path d="{face_d}" fill="{SKIN}"/>'
    o += f'<path d="M94 -60 C96 0 {90 * jaw:.0f} 50 {70 * jaw:.0f} 84 C{48 * jaw:.0f} 116 22 128 0 128 C30 112 52 80 62 40 C70 0 66 -60 60 -110 C80 -100 92 -82 94 -60 Z" fill="{SKIN_D}"/>'
    F = dict(calm=(0, 0), worried=(-7, -3), determined=(6, 1))[face]
    for sg in (-1, 1):
        o += f'<path d="M{sg * 18} {-46 + F[0] * .6:.0f} C{sg * 40} {-54 - F[0] * .2:.0f} {sg * 62} {-54 + F[0] * .3:.0f} {sg * 80} {-46 - F[0] * .5:.0f}" stroke="{HAIR}" stroke-width="{brow}" fill="none" stroke-linecap="round"/>'
        ex, ey = sg * 48, -12; op = 14 * (1 - lid) + 3; g = uid("e")
        eye = f"M{ex - 24} {ey} Q{ex} {ey - op - 4:.0f} {ex + 24} {ey} Q{ex} {ey + 8} {ex - 24} {ey} Z"
        o += f'<clipPath id="{g}"><path d="{eye}"/></clipPath><path d="{eye}" fill="#f4ece4"/><circle cx="{ex}" cy="{ey - 1}" r="9" fill="{EYE}" clip-path="url(#{g})"/>'
        o += f'<circle cx="{ex - 3}" cy="{ey - 4}" r="2.4" fill="#fff" clip-path="url(#{g})"/>'
        o += f'<path d="M{ex - 26} {ey + 1} Q{ex} {ey - op - 6:.0f} {ex + 26} {ey - 1}" stroke="#2a1a14" stroke-width="5" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M{ex - 20} {ey - op - 10:.0f} Q{ex} {ey - op - 18:.0f} {ex + 22} {ey - op - 10:.0f}" stroke="#a87458" stroke-width="3" fill="none" opacity=".6"/>'
    o += '<path d="M4 -8 C8 20 14 36 20 50 C14 58 -4 60 -16 54" stroke="#a87458" stroke-width="4" fill="none" stroke-linecap="round"/>'
    m = F[1]
    o += f'<path d="M-26 84 Q-10 {76 - m} 0 79 Q10 {76 - m} 26 84 Q12 90 0 89 Q-12 90 -26 84 Z" fill="{LIP_D}"/><path d="M-24 85 Q0 {104 + m} 24 85 Q0 92 -24 85 Z" fill="{LIP}"/>'
    o += hair(v, seed)
    return o + '</g>'


V = [
    dict(vol=40, w=1.05, side=70, part=-.5, fringe=.55, wave=.6, lean=1, lid=.5),
    dict(vol=55, w=1.12, side=80, part=-.3, fringe=.45, wave=.9, lean=1, lid=.55),
    dict(vol=30, w=1.0, side=60, part=.4, fringe=.6, wave=.5, lean=-1, lid=.5),
    dict(vol=60, w=1.15, side=90, part=0, fringe=.35, wave=1.0, lean=1, lid=.45, jaw=.95),
    dict(vol=45, w=1.08, side=100, part=-.6, fringe=.7, wave=.7, lean=1, lid=.6),
    dict(vol=35, w=1.02, side=50, part=-.2, fringe=.3, wave=.4, lean=1, lid=.4, brow=12),
    dict(vol=65, w=1.18, side=75, part=.2, fringe=.5, wave=1.1, lean=-1, lid=.55, jaw=1.05),
    dict(vol=50, w=1.1, side=85, part=-.4, fringe=.8, wave=.8, lean=1, lid=.5, brow=9),
    dict(vol=42, w=1.06, side=95, part=.5, fringe=.55, wave=.6, lean=-1, lid=.62, jaw=.95),
    dict(vol=58, w=1.14, side=65, part=-.1, fringe=.4, wave=1.2, lean=1, lid=.48),
]

if __name__ == "__main__":
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><rect width="1080" height="1920" fill="#3a3448"/>'
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 230 + (i // 2) * 370
        s += f'<rect x="{cx - 255}" y="{cy - 215}" width="510" height="355" rx="24" fill="#c8a08a" opacity=".22"/>'
        s += bust(cx, cy, v, ("calm", "worried", "determined")[i % 3], 10 + i, 0.92)
        s += f'<circle cx="{cx - 215}" cy="{cy - 175}" r="30" fill="#ffcf4a"/><text x="{cx - 215}" y="{cy - 164}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#1a1620">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
