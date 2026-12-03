#!/usr/bin/env python3
"""Общий план: остров посередине океана — горы, джунгли из прорисованных кустов, пляж, прибой, лагуна, дым костра."""
import math, os, random, subprocess
import ref_style as R, ref_lib as L
from ref_style import lin, rad, blur, caption, bignum, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
HY = 520            # горизонт высоко: вид сверху под углом
CX, CY = 540, 1120  # центр острова на экране
RW, RH = 430, 230   # полуоси острова (перспектива: сплюснут по вертикали)


def coast(t, k=1.0, seed=3):
    """Неровный берег: радиус с гармониками."""
    r = random.Random(seed); ph = [r.uniform(0, 6.3) for _ in range(5)]
    def f(a):
        return k * (1 + .12 * math.sin(3 * a + ph[0]) + .07 * math.sin(5 * a + ph[1]) + .05 * math.sin(9 * a + ph[2]))
    return [(CX + RW * f(a) * math.cos(a), CY + RH * f(a) * math.sin(a)) for a in [i / 120 * math.tau for i in range(120)]]


def poly(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


rnd = random.Random(7)
d = (lin("sky", [(0, "#2a2656"), (.55, "#9a6a84"), (1, "#ffd8a8")]) + rad("sun", [(0, "#fff8e6", 1), (.2, "#ffe6b0", .8), (1, "#ffc888", 0)])
     + lin("oc", [(0, "#c89090"), (.12, "#6a5a8a"), (1, "#1e2a58")]) + rad("lag", [(0, "#7ad0c8", .9), (.7, "#4aa0a8", .6), (1, "#3a7a98", 0)])
     + blur("bc", 3) + blur("bs", 8) + lin("mt", [(0, "#6a5a7a"), (1, "#2e3a4a")]))
s = f'<rect width="1080" height="{HY + 2}" fill="url(#sky)"/><circle cx="820" cy="{HY - 60}" r="420" fill="url(#sun)"/><circle cx="820" cy="{HY - 60}" r="54" fill="#fffaf0"/>'
for k in range(4):
    s += L.cloud(rnd.uniform(60, 1020), rnd.uniform(140, HY - 120), rnd.uniform(.6, 1.1), top="#ffe0cc", bot="#a8708a", op=.75, seed=k)
s += f'<rect y="{HY}" width="1080" height="{1920 - HY}" fill="url(#oc)"/>'
for k in range(60):  # волны океана в перспективе: к горизонту мельче и чаще
    u = (k / 60) ** 1.8; y = HY + 6 + (1920 - HY) * u
    for j in range(int(3 + 8 * (1 - u))):
        x = rnd.uniform(-60, 1100); w = rnd.uniform(40, 160) * (.3 + u)
        s += f'<path d="M{x:.0f} {y:.1f} q{w / 2:.0f} {-2 - 4 * u:.1f} {w:.0f} 0" fill="none" stroke="#e8d8e8" stroke-width="{1 + 2.5 * u:.1f}" opacity="{.15 + .15 * u:.2f}"/>'
for k in range(30):  # дорожка бликов к солнцу
    u = (k / 30) ** 1.5; y = HY + 4 + 600 * u; w = 20 + 160 * u
    s += f'<rect x="{820 - w / 2 + rnd.uniform(-20, 20):.0f}" y="{y:.0f}" width="{w * rnd.uniform(.2, .8):.0f}" height="{1 + 3 * u:.1f}" fill="#fff2d8" opacity="{.8 - .5 * u:.2f}"/>'
# лагуна, прибой, пляж
s += f'<ellipse cx="{CX}" cy="{CY + 10}" rx="{RW * 1.5}" ry="{RH * 1.55}" fill="url(#lag)"/>'
s += f'<g filter="url(#bc)"><polygon points="{poly(coast(0, 1.13))}" fill="none" stroke="#f4f0ec" stroke-width="5" opacity=".55"/><polygon points="{poly(coast(0, 1.18))}" fill="none" stroke="#f4f0ec" stroke-width="3" opacity=".3"/></g>'
s += f'<polygon points="{poly(coast(0, 1.06))}" fill="#f4ece0" opacity=".8"/>'
s += f'<polygon points="{poly(coast(0, 1.03))}" fill="#e8c09a"/><polygon points="{poly(coast(0, .9))}" fill="#2e5a3e"/>'
# джунгли: сотни прорисованных кустов, дальние выше и мельче, ближние крупнее; рисуем от дальних к ближним
inner = coast(0, .88)
def inside(x, y):
    c = False
    for i in range(len(inner)):
        x1, y1 = inner[i]; x2, y2 = inner[(i + 1) % len(inner)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c
pts = []
for _ in range(1500):
    x = rnd.uniform(CX - RW, CX + RW); y = rnd.uniform(CY - RH, CY + RH)
    if inside(x, y):
        pts.append((y, x))
pts.sort()
# горы в центре (за ближними деревьями): два пика с гребнями, освещённый склон, облако на вершине
s += '<path d="M330 1120 C380 980 430 860 500 760 C530 720 560 730 580 770 C610 830 640 880 690 900 C720 850 740 830 770 860 C810 920 840 1020 870 1120 Z" fill="url(#mt)"/>'
s += '<path d="M500 760 C530 720 560 730 580 770 C610 830 640 880 690 900 C720 850 740 830 770 860 C810 920 840 1020 870 1120 L700 1120 C680 1000 640 920 580 800 Z" fill="#c88a7a" opacity=".45"/>'
for i in range(7):
    x0 = 420 + i * 60; s += f'<path d="M{x0 + 60} {860 + abs(i - 3) * 30} Q{x0 + 40} {980} {x0 + 20} 1110" fill="none" stroke="#2a2a44" stroke-width="3" opacity=".5"/>'
s += '<path d="M640 900 C636 960 642 1020 636 1080" fill="none" stroke="#dfe8f4" stroke-width="5" opacity=".8"/>'  # водопад
s += L.cloud(560, 760, .55, top="#fff0e4", bot="#c89aa4", op=.85, seed=11)
for y, x in pts:
    sc = .5 + (y - (CY - RH)) / (2 * RH) * .8
    if 820 < y < 1040 and 470 < x < 800 and rnd.random() < .7:   # верх горы голый, склоны в лесу
        continue
    w = 54 * sc; h = 40 * sc
    light = rnd.uniform(-.1, .1)
    s += L.bush(x, y, w, h, cols=("#7ab86a", "#4e8a54", "#2a5a3e"), seed=int(x * 7 + y), n=int(16 + 12 * sc))
for k in range(12):  # пальмы по берегу
    a = rnd.uniform(0, math.tau); px, py = CX + RW * .95 * math.cos(a), CY + RH * .95 * math.sin(a)
    if py < CY - RH * .5:
        continue
    s += L.palm(px, py, 70 + 30 * (py - CY + RH) / (2 * RH), rnd.uniform(-20, 20), seed=60 + k)
# дым костра на пляже внизу справа
fx, fy = CX + RW * .55, CY + RH * .92
s += f'<g filter="url(#bs)">' + "".join(f'<circle cx="{fx + i * i * .8:.0f}" cy="{fy - i * 28:.0f}" r="{6 + i * 3}" fill="#e8dcd8" opacity="{.6 - i * .03:.2f}"/>' for i in range(18)) + '</g>'
s += f'<circle cx="{fx}" cy="{fy}" r="5" fill="#ffb050"/>'
for k in range(8):  # птицы
    bx, by = rnd.uniform(100, 980), rnd.uniform(560, 900); w_ = rnd.uniform(8, 14)
    s += f'<path d="M{bx - w_:.0f} {by:.0f} q{w_ / 2:.0f} {-w_ / 2:.0f} {w_:.0f} 0 q{w_ / 2:.0f} {-w_ / 2:.0f} {w_:.0f} 0" fill="none" stroke="#2a2440" stroke-width="2.4" opacity=".7"/>'
s += bignum("1", 540, 330, 60, "#fff4e2", .0)
fn = os.path.join(OUT, "v3_00_ostrov.svg"); open(fn, "w").write(svg(s + caption("НИ ОДНОГО *КОРАБЛЯ*", 1660), d))
subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
