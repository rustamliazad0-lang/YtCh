#!/usr/bin/env python3
"""Герой: волосы в манере канала-референса (одна тёмная плоская масса по форме головы, край чёлки угловатыми
клиньями, тонкая светлая кромка), но по моей причёске: волнистые, средней длины, чёлка на лоб, прикрывают верх ушей.
Не объёмно, лоб невысокий, лицо неширокое, пропорции спокойные."""
import math, random, os, subprocess

SK, SKS, RIM = "#d9a882", "#c28e6e", "#fff2dc"
HR, HRF = "#241c1e", "#3a2e30"
TEE, TEE_D = "#8a9a84", "#6e7c67"
FW = 52          # полуширина лица в скулах
TOP = -92        # макушка черепа


def face_path(jw):
    return (f"M0 {TOP + 8} C{FW * .72:.0f} {TOP + 8} {FW:.0f} -58 {FW:.0f} -24 C{FW:.0f} 4 {FW * .94 * jw:.0f} 30 {FW * .8 * jw:.0f} 44 "
            f"C{FW * .62 * jw:.0f} 60 {FW * .34:.0f} 72 0 73 C{-FW * .34:.0f} 72 {-FW * .62 * jw:.0f} 60 {-FW * .8 * jw:.0f} 44 "
            f"C{-FW * .94 * jw:.0f} 30 {-FW:.0f} 4 {-FW:.0f} -24 C{-FW:.0f} -58 {-FW * .72:.0f} {TOP + 8} 0 {TOP + 8} Z")


def hair(v):
    r = random.Random(v["seed"]); vol, sd, fy, n, side = v["vol"], v["dir"], v["fringe_y"], v["n"], v["side"]
    o = ""
    # масса по форме головы: чуть шире черепа (не объёмно), бока до верха ушей
    W = FW + 13; Ht = TOP - 14 - vol
    mass = (f"M{-W:.0f} {side:.0f} C{-W - 4:.0f} -40 {-W - 2:.0f} {Ht + 30:.0f} {-W * .55:.0f} {Ht + 6:.0f} C{-W * .25:.0f} {Ht - 4:.0f} {W * .25:.0f} {Ht - 4:.0f} {W * .55:.0f} {Ht + 6:.0f} "
            f"C{W + 2:.0f} {Ht + 30:.0f} {W + 4:.0f} -40 {W:.0f} {side:.0f} L{W - 10:.0f} {side - 8:.0f} L{W - 12:.0f} -40 L{-W + 12:.0f} -40 L{-W + 10:.0f} {side - 8:.0f} Z")
    o += f'<path d="{mass}" fill="{HR}"/>'
    # чёлка: от макушки на лоб, нижний край угловатыми клиньями, клинья чуть наклонены в сторону зачёса (волна)
    edge = []
    for k in range(n + 1):
        u = k / n; x = -FW - 4 + u * (2 * FW + 8)
        dip = fy + 6 * math.sin(u * math.pi) + sd * (u - .5) * 8 + r.uniform(-3, 3)
        edge.append((x, dip))
    d = f"M{-W:.0f} -40 "
    for k in range(n):
        (x1, y1), (x2, y2) = edge[k], edge[k + 1]
        tipx = x1 + (x2 - x1) * (0.5 + 0.28 * sd); tipy = min(-22, max(y1, y2) + v["chunk"] + r.uniform(-2, 3))
        d += f"L{x1:.1f} {y1:.1f} L{tipx:.1f} {tipy:.1f} "
    d += f"L{edge[-1][0]:.1f} {edge[-1][1]:.1f} L{W:.0f} -40 L{W * .55:.0f} {Ht + 10:.0f} L{-W * .55:.0f} {Ht + 10:.0f} Z"
    o += f'<path d="{d}" fill="{HR}"/>'
    # виски: один клин прикрывает верх уха
    for sg in (-1, 1):
        o += f'<path d="M{sg * (W - 1):.0f} -30 L{sg * (W + 3):.0f} {side + 2:.0f} L{sg * (W - 12):.0f} {side - 10:.0f} L{sg * (W - 10):.0f} -28 Z" fill="{HR}"/>'
    # лёгкая волна внутри массы: две плоские грани чуть светлее (как фасеты у референса)
    o += (f'<path d="M{-W * .7 * sd:.0f} {Ht + 18:.0f} C{-W * .2 * sd:.0f} {Ht + 2:.0f} {W * .3 * sd:.0f} {Ht + 14:.0f} {W * .5 * sd:.0f} {fy - 18:.0f} '
          f'L{W * .3 * sd:.0f} {fy - 14:.0f} C0 {Ht + 26:.0f} {-W * .4 * sd:.0f} {Ht + 24:.0f} {-W * .7 * sd:.0f} {Ht + 30:.0f} Z" fill="{HRF}"/>')
    # отдельные локоны: скруглённые волны по контуру шапки и на висках — объём и текстура (без торчащих шипов)
    for k in range(9):
        t_ = k / 8; a_ = math.pi * (1.06 + .88 * t_)
        cx_ = (W - 4) * math.cos(a_); cy_ = -40 + (-40 - Ht - 6) * math.sin(a_)
        rx_ = 14 + r.uniform(0, 4); ang = math.degrees(a_) + 90 + 20 * sd
        o += f'<ellipse cx="{cx_:.0f}" cy="{cy_:.0f}" rx="{rx_:.0f}" ry="{rx_ * .62:.0f}" transform="rotate({ang:.0f} {cx_:.0f} {cy_:.0f})" fill="{HR}"/>'
    for sg in (-1, 1):   # волна на висках поверх уха
        o += f'<path d="M{sg * (W - 6):.0f} -46 C{sg * (W + 8):.0f} -34 {sg * (W + 6):.0f} -16 {sg * (W - 2):.0f} {side + 2:.0f} C{sg * (W - 10):.0f} -12 {sg * (W - 12):.0f} -30 {sg * (W - 14):.0f} -42 Z" fill="{HR}"/>'
    # волны внутри массы: две плоские грани чуть светлее по зачёсу (без червячков)
    for k in range(2):
        x0 = -W * .55 * sd + k * W * .5 * sd; y0 = Ht + 18 + k * 6
        o += f'<path d="M{x0:.0f} {y0:.0f} C{x0 + 18 * sd:.0f} {y0 + 2:.0f} {x0 + 30 * sd:.0f} {y0 + 16:.0f} {x0 + 24 * sd:.0f} {y0 + 34:.0f} C{x0 + 18 * sd:.0f} {y0 + 20:.0f} {x0 + 8 * sd:.0f} {y0 + 12:.0f} {x0 - 6 * sd:.0f} {y0 + 10:.0f} Z" fill="{HRF}"/>'
    # светлая кромка слева по силуэту
    o += f'<path d="M{-W:.0f} {side - 2:.0f} C{-W - 4:.0f} -40 {-W - 2:.0f} {Ht + 30:.0f} {-W * .55:.0f} {Ht + 6:.0f}" stroke="{RIM}" stroke-width="2" fill="none" opacity=".7"/>'
    return o


def bust(v, face="calm"):
    jw = v["jaw"]
    o = f'<path d="M-140 220 C-132 158 -90 130 -36 124 L36 124 C90 130 132 158 140 220 Z" fill="{TEE}"/>'
    o += f'<path d="M40 126 C90 134 132 160 140 220 L80 220 C80 184 66 146 40 126 Z" fill="{TEE_D}"/>'
    o += f'<path d="M-28 126 Q0 144 28 126" stroke="{TEE_D}" stroke-width="6" fill="none"/>'
    o += f'<path d="M-20 52 L20 52 L25 130 L-25 130 Z" fill="{SK}"/><path d="M-22 80 Q0 98 22 80 L22 94 Q0 110 -22 94 Z" fill="{SKS}"/>'
    o += f'<path d="M-140 220 C-132 158 -90 130 -36 124" stroke="{RIM}" stroke-width="2" fill="none" opacity=".55"/>'
    for sg in (-1, 1):
        o += f'<ellipse cx="{sg * (FW + 2)}" cy="-2" rx="8" ry="14" fill="{SK if sg < 0 else SKS}"/>'
    o += f'<path d="{face_path(jw)}" fill="{SK}"/>'
    o += (f'<path d="M{FW} -24 C{FW} 4 {FW * .94 * jw:.0f} 30 {FW * .78 * jw:.0f} 50 C{FW * .62 * jw:.0f} 60 {FW * .34:.0f} 72 0 73 '
          f'C18 64 {FW * .62:.0f} 50 {FW * .72:.0f} 16 C{FW * .8:.0f} -14 {FW * .8:.0f} -50 {FW * .66:.0f} -74 C{FW * .9:.0f} -62 {FW} -46 {FW} -24 Z" fill="{SKS}" opacity=".85"/>')
    o += f'<path d="M{-FW} -24 C{-FW} 4 {-FW * .94 * jw:.0f} 30 {-FW * .8 * jw:.0f} 44 C{-FW * .62 * jw:.0f} 60 {-FW * .34:.0f} 72 0 73" stroke="{RIM}" stroke-width="2" fill="none" opacity=".75"/>'
    ey = 0; lid = v["lid"]; tilt = {"calm": 0, "worried": -4, "determined": 3}[face]
    for sg in (-1, 1):
        ex = 19 * sg; h = 5.2 - 2.4 * lid
        eye = f"M{ex - 9} {ey} Q{ex} {ey - h:.1f} {ex + 9} {ey} Q{ex} {ey + 3} {ex - 9} {ey} Z"
        o += f'<path d="{eye}" fill="#efe4d6"/><circle cx="{ex + sg * .5}" cy="{ey - .4}" r="{min(3.5, h):.1f}" fill="#2e1c14"/>'
        o += f'<path d="M{ex - 10} {ey + .4} Q{ex} {ey - h - 1.2:.1f} {ex + 10} {ey}" fill="none" stroke="#24160f" stroke-width="2.4" stroke-linecap="round"/>'
        o += f'<path d="M{ex - 11 * sg} {ey - 12 + (tilt if sg < 0 else 0):.1f} L{ex + 11 * sg} {ey - 13 + (tilt * .4 if sg > 0 else 0):.1f}" stroke="{HR}" stroke-width="4" stroke-linecap="round"/>'
    o += f'<path d="M2 4 L5 22 L-3 24" fill="none" stroke="{SKS}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    my = 38
    o += f'<path d="M-9 {my} Q0 {my + {"calm": 1, "worried": -2, "determined": 0}[face]} 9 {my}" fill="none" stroke="#8e5048" stroke-width="2.8" stroke-linecap="round"/>'
    o += f'<path d="M-6 {my + 5} Q0 {my + 7} 6 {my + 5}" fill="none" stroke="#c07c6a" stroke-width="2.8" stroke-linecap="round" opacity=".55"/>'
    o += hair(v)
    return o


B = dict(jaw=1.0, lid=.55, chunk=9, side=-6)
V = [dict(B, seed=1, vol=4, dir=1, fringe_y=-36, n=6),
     dict(B, seed=2, vol=8, dir=1, fringe_y=-32, n=5, chunk=12),
     dict(B, seed=3, vol=2, dir=-1, fringe_y=-38, n=7),
     dict(B, seed=4, vol=10, dir=1, fringe_y=-30, n=6, side=2, chunk=11),
     dict(B, seed=5, vol=6, dir=-1, fringe_y=-28, n=5, chunk=13),
     dict(B, seed=6, vol=0, dir=1, fringe_y=-42, n=8, chunk=7, jaw=1.04),
     dict(B, seed=7, vol=8, dir=1, fringe_y=-34, n=4, chunk=14),
     dict(B, seed=8, vol=6, dir=-1, fringe_y=-32, n=6, side=4),
     dict(B, seed=9, vol=4, dir=1, fringe_y=-26, n=7, chunk=10, lid=.62),
     dict(B, seed=10, vol=9, dir=-1, fringe_y=-36, n=5, chunk=12, jaw=1.03)]

if __name__ == "__main__":
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#f2dcb8"/><stop offset=".6" stop-color="#d8b48c"/><stop offset="1" stop-color="#6a5a78"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>')
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 220 + (i // 2) * 372; cl = f"cl{i}"
        s += (f'<clipPath id="{cl}"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" rx="20"/></clipPath><g clip-path="url(#{cl})">'
              f'<rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" fill="#000" opacity=".05"/><g transform="translate({cx} {cy + 22}) scale(1.55)">{bust(v, ("calm", "worried", "determined")[i % 3])}</g></g>')
        s += f'<circle cx="{cx - 215}" cy="{cy - 160}" r="30" fill="#2a2226"/><text x="{cx - 215}" y="{cy - 149}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#ffcf4a">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_style_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
