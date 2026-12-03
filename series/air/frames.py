#!/usr/bin/env python3
"""«Подписка на воздух»: первые ключевые кадры в манере референса."""
import math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "island"))
import ref_style as R, ref_lib as L
from ref_style import lin, rad, blur, caption, bignum, svg

OUT = os.path.join(HERE, "out"); files = []
def save(n, b, d=""):
    fn = os.path.join(OUT, f"a_{n}.svg"); open(fn, "w").write(svg(b, d)); files.append(fn)

def city(blur_sd=0, hy=820):
    """Улица города под куполом в одной точке схода: фасады слева и справа (видны внутренние грани с окнами),
    дорога с разметкой, воздуховоды поперёк улицы, рекламные экраны, люди в масках, рёбра купола над крышами, дымка."""
    rnd = random.Random(3); vx, vy = 540, hy
    d = lin("csk", [(0, "#10142a"), (.7, "#2e3a5a"), (1, "#7a8a98")]) + lin("rd", [(0, "#5a6478"), (1, "#1e2436")]) + rad("hz", [(0, "#a8c0c8", .55), (1, "#a8c0c8", 0)])
    s = f'<rect width="1080" height="1920" fill="url(#csk)"/>'
    for i in range(16):  # рёбра купола
        a = i / 15 * math.pi; s += f'<path d="M{vx - 1400 * math.cos(a):.0f} {vy} Q{vx - 300 * math.cos(a):.0f} -500 {vx + 600 * math.cos(a):.0f} -200" fill="none" stroke="#9ac0d8" stroke-width="2" opacity=".15"/>'
    for i in range(5):
        s += f'<ellipse cx="{vx}" cy="{vy + 100}" rx="{1300 - i * 180}" ry="{1000 - i * 160}" fill="none" stroke="#9ac0d8" stroke-width="2" opacity=".12"/>'
    s += f'<circle cx="{vx}" cy="{vy}" r="420" fill="url(#hz)"/>'
    s += f'<polygon points="{vx - 6},{vy} {vx + 6},{vy} 1300,1920 -220,1920" fill="url(#rd)"/>'
    for k in range(14):  # разметка
        z1, z2 = 1 + k * .9, 1 + k * .9 + .45
        y1, y2 = vy + 900 / z1, vy + 900 / z2
        s += f'<polygon points="{vx - 14 / z1:.1f},{y1:.1f} {vx + 14 / z1:.1f},{y1:.1f} {vx + 14 / z2:.1f},{y2:.1f} {vx - 14 / z2:.1f},{y2:.1f}" fill="#e8e0c8" opacity=".7"/>'
    for side in (-1, 1):
        z = 1.0
        while z < 16:
            z2 = z + rnd.uniform(.7, 1.6); Hh = rnd.uniform(1500, 2600)
            xa, xb = vx + side * 760 / z, vx + side * 760 / z2
            ta, tb = vy - Hh / z, vy - Hh / z2; ba, bb = vy + 900 / z, vy + 900 / z2
            f_ = min(.7, z / 22); col = "#%02x%02x%02x" % tuple(int(a + (b - a) * f_) for a, b in ((0x2e, 0x8a), (0x3a, 0x98), (0x58, 0xa8)))
            s += f'<polygon points="{xa:.1f},{ta:.1f} {xb:.1f},{tb:.1f} {xb:.1f},{bb:.1f} {xa:.1f},{ba:.1f}" fill="{col}"/>'
            for row in range(1, 22):  # окна по фасаду в перспективе
                u = row / 22
                for c in range(1, 5):
                    v = c / 5; zz = z + (z2 - z) * v; xx = vx + side * 760 / zz; yt = vy - Hh / zz; yb = vy + 900 / zz
                    yy = yt + (yb - yt) * u
                    if yy > vy + 860 / zz or rnd.random() > .55:
                        continue
                    ww = 18 / zz; hh_ = 34 / zz
                    s += f'<rect x="{xx - (ww if side > 0 else 0):.1f}" y="{yy:.1f}" width="{ww:.1f}" height="{hh_:.1f}" fill="#ffd890" opacity="{.75 - min(.5, z / 30):.2f}"/>'
            if rnd.random() < .35:  # рекламный экран на фасаде
                zz = z + (z2 - z) * .4; xx = vx + side * 760 / zz; yy = vy - Hh / zz * .5; ww = 260 / zz; hh_ = 150 / zz
                s += (f'<rect x="{xx - (ww if side > 0 else 0):.1f}" y="{yy:.1f}" width="{ww:.1f}" height="{hh_:.1f}" fill="#1aa8b8"/>'
                      f'<text x="{xx - side * ww / 2 * -1 - (ww / 2 if side > 0 else -ww / 2) + (0):.1f}" y="{yy + hh_ * .45:.1f}" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="{38 / zz:.1f}" fill="#fff">МОРСКОЙ БРИЗ</text>'
                      f'<text x="{xx - (ww / 2 if side > 0 else -ww / 2):.1f}" y="{yy + hh_ * .8:.1f}" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="{44 / zz:.1f}" fill="#fff">21%</text>')
            z = z2
    for i in range(4):  # воздуховоды поперёк улицы
        zz = 2 + i * 2.2; y = vy - 900 / zz; s += f'<rect x="{vx - 760 / zz:.0f}" y="{y:.0f}" width="{1520 / zz:.0f}" height="{70 / zz:.0f}" rx="{30 / zz:.0f}" fill="#4a5a7a"/><rect x="{vx - 760 / zz:.0f}" y="{y + 20 / zz:.0f}" width="{1520 / zz:.0f}" height="{10 / zz:.0f}" fill="#7a8aa8" opacity=".6"/>'
    for i in range(14):  # люди в масках на тротуарах
        zz = rnd.uniform(1.5, 10); side = rnd.choice([-1, 1]); x = vx + side * rnd.uniform(380, 640) / zz; y = vy + 900 / zz; h = 300 / zz
        s += f'<path d="M{x - h * .12:.1f} {y:.1f} L{x - h * .14:.1f} {y - h * .55:.1f} Q{x:.1f} {y - h * .7:.1f} {x + h * .14:.1f} {y - h * .55:.1f} L{x + h * .12:.1f} {y:.1f} Z" fill="#141828"/><circle cx="{x:.1f}" cy="{y - h * .8:.1f}" r="{h * .11:.1f}" fill="#141828"/><rect x="{x - h * .08:.1f}" y="{y - h * .78:.1f}" width="{h * .16:.1f}" height="{h * .06:.1f}" fill="#7ad0d8"/>'
    s += f'<rect y="{vy - 300}" width="1080" height="500" fill="#8a9aa8" opacity=".18"/>'
    return (f'<g filter="url(#cbl)">{s}</g>' if blur_sd else s), d + (blur("cbl", blur_sd) if blur_sd else "")


# 1. Запястье с браслетом-счётчиком: «ПОДПИСКА ИСТЕКЛА 14:00», город в боке за окном
b, d = city(10)
s = b
d += lin("arm", [(0, R.SKIN), (.6, R.SKIN), (.6, "#b88068"), (1, "#b88068")], 0, 0, 0, 1) + lin("slv", [(0, "#3a4a6a"), (.6, "#3a4a6a"), (.6, "#24304a"), (1, "#24304a")], 0, 0, 0, 1)
s += '<path d="M-40 1120 C300 1060 700 1040 1120 1060 L1120 1320 C700 1300 300 1310 -40 1380 Z" fill="url(#arm)"/>'
s += '<path d="M-40 1120 C120 1090 220 1080 300 1076 L300 1350 C200 1356 100 1366 -40 1380 Z" fill="url(#slv)"/>'
s += '<rect x="440" y="1020" width="300" height="340" rx="40" fill="#1a1e2a"/><rect x="460" y="1040" width="260" height="300" rx="28" fill="#0c1018"/>'
s += f'<text x="590" y="1110" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="30" fill="#ff4a3a">ПОДПИСКА</text><text x="590" y="1148" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="30" fill="#ff4a3a">ИСТЕКЛА</text>'
s += f'<text x="590" y="1250" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="92" fill="#fff">14:00</text><text x="590" y="1300" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="24" fill="#8a9ab0">ОСТАЛОСЬ В БАЛЛОНЕ</text>'
s += '<path d="M600 1060 m-14 0 a14 14 0 1 0 28 0 a14 14 0 1 0 -28 0" fill="none" stroke="#ff4a3a" stroke-width="4"/>'
save("1_braslet", s + caption("ЗАКОНЧИЛАСЬ ПОДПИСКА *НА ВОЗДУХ*", 1560), d)

# 2. Город под куполом, общий план
b, d = city(0)
s = b + caption("ВОЗДУХ *ПО ТАРИФАМ*", 1600)
save("2_gorod", s, d)

# 5. Бабушкин папоротник в банке на подоконнике (ценная вещь), свет из окна, пылинки
b, d = city(14)
s = b
d += lin("sill", [(0, "#c8b8a8"), (1, "#7a6a64")]) + lin("jar", [(0, "#d8f0f0", .35), (1, "#a8c8d0", .5)], 0, 0, 1, 0) + rad("lt", [(0, "#ffe8c0", .5), (1, "#ffe8c0", 0)])
s += '<rect x="0" y="1300" width="1080" height="620" fill="url(#sill)"/><rect x="0" y="1300" width="1080" height="20" fill="#e8d8c8"/>'
s += '<circle cx="540" cy="1000" r="700" fill="url(#lt)"/>'
s += '<path d="M380 1300 L380 900 Q380 860 420 860 L660 860 Q700 860 700 900 L700 1300 Z" fill="url(#jar)"/><rect x="400" y="830" width="280" height="40" rx="10" fill="#8a7a6a"/>'
s += '<path d="M390 1300 L690 1300 L690 1180 Q540 1160 390 1180 Z" fill="#5a4030"/>'
d += '<clipPath id="jc"><path d="M384 1296 L384 900 Q384 864 420 864 L660 864 Q696 864 696 900 L696 1296 Z"/></clipPath>'
s += '<g clip-path="url(#jc)">' + "".join(L.fern(540 + (k - 3) * 26, 1190, 220 + 30 * math.sin(k), (k - 3) * 14, col=("#6aa86a", "#2e6a3e")) for k in range(7)) + '</g>'
s += '<path d="M400 900 L400 1280" stroke="#fff" stroke-width="10" opacity=".25" stroke-linecap="round"/>'
rnd = random.Random(4)
s += "".join(f'<circle cx="{rnd.uniform(200, 900):.0f}" cy="{rnd.uniform(500, 1300):.0f}" r="{rnd.uniform(1.5, 3.5):.1f}" fill="#fff0d0" opacity="{rnd.uniform(.3, .8):.2f}"/>' for _ in range(50))
save("5_paporotnik", s + caption("БАБУШКА ГОВОРИЛА: *ОН ДЫШИТ ЗА НАС*", 1560, 66), d)

subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *files], check=True)
