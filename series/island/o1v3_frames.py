#!/usr/bin/env python3
"""Остров «212 чёрточек»: ключевые кадры, версия 3 (качественнее: несколько планов глубины, фактуры, анатомичная рука).
-> out/v3_*.png"""
import math, os, random, subprocess
import ref_style as R, ref_lib as L
from ref_style import lin, rad, blur, caption, bignum, svg, hero, head, W, H

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
files = []


def save(name, body, defs=""):
    fn = os.path.join(OUT, f"v3_{name}.svg"); open(fn, "w").write(svg(body, defs)); files.append(fn)


def sky(hy, sun, cols=("#2e2a5a", "#8a5a7a", "#e8a874", "#ffe2b0"), r_sun=70):
    g, sg = R.uid("sk"), R.uid("sn")
    d = lin(g, [(0, cols[0]), (.45, cols[1]), (.8, cols[2]), (1, cols[3])]) + rad(sg, [(0, "#fff8e6", 1), (.15, "#ffe6b0", .85), (.5, "#ffc888", .25), (1, "#ffc888", 0)])
    return (f'<defs>{d}</defs><rect width="1080" height="{hy + 2}" fill="url(#{g})"/><circle cx="{sun[0]}" cy="{sun[1]}" r="520" fill="url(#{sg})"/>'
            f'<circle cx="{sun[0]}" cy="{sun[1]}" r="{r_sun}" fill="#fffaf0"/>')


def beach_scene(hy=980, shore=1180, sun=(760, 760), palms=(), clouds=(), surf_y=None, t=0.0):
    s = sky(hy, sun)
    for (cx, cy, sc, sd) in clouds:
        s += L.cloud(cx, cy, sc, top="#ffe8d0", bot="#b07a8a", op=.9, seed=sd)
    s += L.sea(hy, shore, sun[0], t=t)
    s += L.sand(shore)
    s += L.surf(surf_y or shore, t)
    for (x, y, h_, lean, sd, sil) in palms:
        s += L.palm(x, y, h_, lean, seed=sd, sil=sil, light="#4e7a5a", dark="#1e3436")
    return s


def hut(x, y, s=1.0, col=("#7a5a44", "#3a2a34")):
    """Шалаш: каркас из жердей, крыша из пальмовых листьев."""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += f'<path d="M-160 0 L0 -200 L160 0 Z" fill="{col[1]}"/>'
    for i in range(9):
        o += f'<path d="M{-150 + i * 8} {-i * 22} q{90 - i * 6} {-20} {170 - i * 18} {6}" fill="none" stroke="#3e5a3a" stroke-width="22" stroke-linecap="round" opacity=".9"/>'
    o += f'<path d="M-170 6 L0 -214 L170 6" fill="none" stroke="{col[0]}" stroke-width="12"/><path d="M-40 0 L0 -90 L40 0 Z" fill="#14101e"/>'
    return o + '</g>'


# 1. Камень с вырезанными чёрточками, 212; за ним размытый пляж с шалашом и дымком
s = f'<g filter="url(#bk1)">{beach_scene(940, 1120, (330, 690), palms=((120, 1260, 760, 90, 1, False), (980, 1240, 680, -110, 2, False)), clouds=((760, 300, 1.4, 3), (240, 420, .9, 5)))}'
s += hut(620, 1180, .9) + ''.join(f'<circle cx="{520 + i * 6}" cy="{1080 - i * 34}" r="{14 + i * 4}" fill="#e8d8d0" opacity="{.35 - i * .03:.2f}"/>' for i in range(9)) + '</g>'
d = blur("bk1", 7) + lin("rk", [(0, "#c8a088"), (.45, "#8a6a74"), (1, "#2e2848")], 1, 0, 0, 1) + L.tex("rkt", .55, 4, 9, .45, (.12, .08, .1))
s += '<path d="M-60 1920 L-60 1230 C40 1120 300 1060 600 1090 C840 1110 1020 1190 1140 1320 L1140 1920 Z" fill="url(#rk)" filter="url(#rkt)"/>'
s += '<path d="M-60 1230 C40 1120 300 1060 600 1090 C840 1110 1020 1190 1140 1320" fill="none" stroke="#ffe0b8" stroke-width="10" opacity=".5"/>'
rnd = random.Random(1)
for g in range(10):
    gx = 130 + (g % 5) * 170; gy = 1300 + (g // 5) * 230
    for j in range(5):
        if j < 4:
            x0 = gx + j * 28 + rnd.uniform(-3, 3); x1 = x0 + rnd.uniform(-8, 8); y0_, y1_ = gy + rnd.uniform(-6, 6), gy + 140 + rnd.uniform(-8, 8)
        else:
            x0, y0_, x1, y1_ = gx - 18, gy + 118, gx + 104, gy + 18
        s += (f'<path d="M{x0:.0f} {y0_:.0f} L{x1:.0f} {y1_:.0f}" stroke="#1e1a2e" stroke-width="12" stroke-linecap="round" opacity=".75"/>'
              f'<path d="M{x0 + 3:.0f} {y0_ + 4:.0f} L{x1 + 3:.0f} {y1_ + 4:.0f}" stroke="#f0d8c0" stroke-width="4" stroke-linecap="round" opacity=".55"/>')
s += '<g transform="translate(860 1760) rotate(-20)"><rect x="-70" y="-12" width="140" height="24" rx="12" fill="#1a1418"/><rect x="-70" y="-12" width="40" height="24" rx="10" fill="#3a2a2a"/></g>'
s += bignum("212", 540, 520, 340, "#fff4e2", .96, "ЧЁРТОЧЕК")
save("01_212", s + caption("ДВЕСТИ *ДВЕНАДЦАТЬ*", 1230), d)

# 2. Салон: спинки кресел в размытии, падающие кислородные маски, иллюминатор с крылом, рука с голосовым
d = lin("cab", [(0, "#3a3668"), (1, "#14122a")]) + lin("win", [(0, "#ffe0a8"), (.5, "#f2a070"), (1, "#a85a6a")]) + blur("b12", 12) + blur("b5", 5)
s = '<rect width="1080" height="1920" fill="url(#cab)"/>'
s += '<g filter="url(#b5)"><rect x="560" y="200" width="420" height="640" rx="210" fill="#4a4680"/><rect x="600" y="250" width="340" height="540" rx="170" fill="url(#win)"/>'
s += '<path d="M600 640 L940 560 L940 610 L620 700 Z" fill="#d8d8e0"/><path d="M640 690 L700 640 L720 650 L670 700 Z" fill="#b8b8c8"/>'
s += ''.join(L.cloud(700 + i * 120, 470 + i * 60, .5, top="#fff4e0", bot="#d08a8a", seed=i) for i in range(2)) + '</g>'
for i, (mx, my, sw) in enumerate(((220, 380, 10), (420, 330, -14), (330, 560, 18))):  # маски на трубках
    s += (f'<g transform="rotate({sw} {mx} 0)"><path d="M{mx} 0 L{mx} {my - 40}" stroke="#d8d8d8" stroke-width="5" opacity=".8"/>'
          f'<path d="M{mx - 40} {my - 40} L{mx + 40} {my - 40} L{mx + 30} {my + 20} Q{mx} {my + 40} {mx - 30} {my + 20} Z" fill="#f2c94c"/><path d="M{mx - 30} {my - 20} L{mx + 30} {my - 20}" stroke="#c8a030" stroke-width="5"/></g>')
s += '<g filter="url(#b12)"><path d="M-40 1100 C40 1000 260 990 330 1100 L330 1920 L-40 1920 Z" fill="#26244a"/><path d="M760 1120 C840 1020 1060 1010 1120 1120 L1120 1920 L760 1920 Z" fill="#26244a"/>'
s += '<rect x="-40" y="1060" width="380" height="60" rx="30" fill="#3a3870"/><rect x="760" y="1080" width="380" height="60" rx="30" fill="#3a3870"/></g>'
scr = (f'<rect width="300" height="600" fill="#1a1c2a"/><circle cx="150" cy="140" r="56" fill="#c87a6a"/><text x="150" y="158" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="52" fill="#fff">М</text>'
       f'<text x="150" y="240" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="36" fill="#fff">Мама</text>'
       f'<rect x="24" y="290" width="252" height="80" rx="40" fill="#3a8a5a"/><path d="M50 310 L50 350 L84 330 Z" fill="#fff"/>'
       + "".join(f'<rect x="{98 + i * 10}" y="{330 - h}" width="6" height="{2 * h}" rx="3" fill="#fff"/>' for i, h in enumerate([6, 12, 18, 10, 22, 14, 8, 16, 20, 10, 6, 14, 8, 4, 10, 16]))
       + f'<text x="150" y="410" text-anchor="middle" font-family="{R.FONT}" font-weight="600" font-size="26" fill="#9aa0b0">0:40 · не прослушано</text>')
s += f'<g transform="rotate(-5 540 960)">{L.hand_phone(500, 1060, 1.1, -10, scr)}</g>'
for i in range(10):
    y = 120 + i * 170; s += f'<line x1="0" y1="{y}" x2="1080" y2="{y + 40}" stroke="#fff" stroke-width="2" opacity=".05"/>'
save("02_salon", s + caption("ГОЛОСОВОЕ *ОТ МАМЫ*", 1640), d)

# 3. Падение: самолёт в облаках на закате, дымный след, слои облаков с кромкой света
d = blur("b6", 6) + blur("b16", 16)
s = sky(1920, (700, 760), cols=("#2a2656", "#7a4a74", "#e8906a", "#ffd8a0"))
for i, (cx, cy, sc) in enumerate(((180, 1200, 2.2), (860, 1320, 2.6), (420, 1540, 3.0), (980, 1700, 3.2), (120, 1800, 3.4))):
    s += L.cloud(cx, cy, sc, top="#ffe4c8", bot="#8a5a7a", op=.95, seed=10 + i)
s += '<g filter="url(#b6)">' + "".join(f'<circle cx="{560 - i * 30}" cy="{520 - i * 24}" r="{18 + i * 7}" fill="#2e2a50" opacity="{.6 - i * .035:.2f}"/>' for i in range(16)) + '</g>'
s += ('<g transform="translate(600 620) rotate(32)"><path d="M-300 -14 C-200 -22 100 -26 260 -18 C300 -16 320 -6 322 0 C320 8 300 16 260 18 C100 24 -200 20 -300 12 Z" fill="#1e1c3a"/>'
      '<path d="M-10 -16 L-140 -190 L-90 -192 L70 -18 Z M-10 16 L-120 150 L-76 150 L70 18 Z" fill="#1e1c3a"/>'
      '<path d="M-250 -14 L-300 -110 L-268 -112 L-200 -14 Z M-250 12 L-286 70 L-262 70 L-210 12 Z" fill="#1e1c3a"/>'
      '<ellipse cx="-60" cy="-74" rx="40" ry="14" transform="rotate(-50 -60 -74)" fill="#2a2850"/><ellipse cx="-50" cy="70" rx="36" ry="12" transform="rotate(50 -50 70)" fill="#2a2850"/>'
      + "".join(f'<circle cx="{-200 + i * 40}" cy="-4" r="4" fill="#ffd8a0" opacity=".7"/>' for i in range(10)) + '</g>')
s += '<path d="M620 560 C640 540 670 540 690 560" fill="none" stroke="#ff8a3a" stroke-width="6" opacity=".9"/>'
save("03_padenie", s + caption("СВЕТ *ПОГАС*. УДАР", 1240), d)

# 4. Лицо на песке крупно: щека на песке, кровь на брови, пена прибоя касается, море размыто
d = blur("b14", 14) + blur("b20", 22)
s = f'<g filter="url(#b14)">{beach_scene(760, 980, (820, 600), clouds=((300, 330, 1.2, 7),))}</g>'
s += L.sand(1180, cols=("#e2b088", "#b07a62", "#5a3a50"))
s += '<path d="M760 1200 C860 1150 1000 1150 1120 1180 L1120 1540 C980 1520 860 1500 760 1480 C690 1440 690 1240 760 1200 Z" fill="url(#rdf)"/><path d="M730 1220 C700 1260 700 1440 730 1470 C760 1440 780 1400 790 1340 C780 1280 760 1240 730 1220 Z" fill="#5a1e34"/><path d="M720 1280 C800 1300 860 1300 940 1290" fill="none" stroke="#5a1e34" stroke-width="8" opacity=".5"/>'
s += f'<g transform="translate(540 1330) rotate(-84) scale(3.2)">{head(0, {"sk": "skf", "rd": "rdf", "hr": "hrf"}, mowgli=False, wv=0.4, face="tired", blood=True)}</g>'
s = s.replace('<g transform="translate(540 1330)', '<defs>' + lin("skf", [(0, R.SKIN_L), (.5, R.SKIN), (1, R.SKIN_D)], 1, 0, 0, .3) + lin("rdf", [(0, R.RED_L), (1, R.RED_D)]) + lin("hrf", [(0, R.HAIR_L), (1, R.HAIR)]) + '</defs><g transform="translate(540 1330)', 1)
s += '<path d="M-20 1560 C200 1520 420 1580 640 1540 C820 1510 980 1560 1100 1540 L1100 1600 L-20 1600 Z" fill="#fff6ea" opacity=".55"/>'
rnd = random.Random(3)
s += '<g filter="url(#b20)">' + "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(1720, 1920):.0f}" r="{rnd.uniform(10, 30):.0f}" fill="#f0c8a0" opacity=".7"/>' for _ in range(40)) + '</g>'
save("04_ochnulsya", s + caption("Я ОЧНУЛСЯ *НА ПЕСКЕ*", 1820, 70), d)

# 5. Ладонь с телефоном: 3%, пляж и пальмы в боке
d = blur("b16", 16)
s = f'<g filter="url(#b16)">{beach_scene(980, 1200, (800, 700), palms=((140, 1400, 900, 110, 3, False), (980, 1380, 800, -90, 4, False)), clouds=((300, 360, 1.3, 2),))}</g>'
rnd = random.Random(5)
s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(400, 1300):.0f}" r="{rnd.uniform(16, 60):.0f}" fill="#fff0d0" opacity="{rnd.uniform(.08, .25):.2f}"/>' for _ in range(22))
scr = (f'<rect width="300" height="600" fill="#0e0f16"/><rect x="88" y="220" width="114" height="58" rx="12" fill="none" stroke="#fff" stroke-width="6"/><rect x="202" y="236" width="9" height="26" rx="3" fill="#fff"/>'
       f'<rect x="96" y="228" width="10" height="42" rx="3" fill="#ff3b30"/><text x="150" y="380" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="100" fill="#ff3b30">3%</text>')
s += L.hand_phone(520, 1080, 1.2, 7, scr, dirt=.7, torn=True)
save("05_tri", s + caption("ТРИ *ПРОЦЕНТА*", 1720), d)

# 6. Три правила: море слева (1), костёр на переднем плане (2), тёмные джунгли справа (3)
d = blur("b4", 4) + rad("fire", [(0, "#ffe080", 1), (.35, "#ff8a3a", .6), (1, "#ff6a2a", 0)])
s = beach_scene(900, 1120, (260, 700), clouds=((300, 360, 1.0, 9),))
s += '<path d="M600 1920 L600 1000 C680 900 760 860 840 840 C930 820 1020 850 1100 900 L1100 1920 Z" fill="#14122a"/>'
for i in range(6):
    s += L.palm(640 + i * 80, 1020 + (i % 2) * 50, 520 + i * 25, -50 + i * 16, seed=20 + i, sil=True, dark="#0c0a1e")
for i in range(3):
    s += L.big_leaf(680 + i * 150, 1500 + i * 60, 420, -30 + i * 20, col=("#141230", "#0a0918"))
s += '<circle cx="380" cy="1560" r="330" fill="url(#fire)"/>'
s += '<path d="M290 1660 L470 1660 L456 1620 L304 1620 Z" fill="#2a1e1e"/><path d="M300 1640 L460 1600 M300 1600 L460 1640" stroke="#4a2e24" stroke-width="18" stroke-linecap="round"/>'
s += '<path d="M318 1630 Q380 1380 442 1630 Z" fill="#ff7a2a"/><path d="M340 1630 Q380 1460 420 1630 Z" fill="#ffc040"/><path d="M360 1630 Q380 1530 400 1630 Z" fill="#fff0a0"/>'
s += L.sparks(380, 1440, 26, 0.0, 7)
for num, x, y, lab, col in (("1", 170, 1080, "НЕ ПИТЬ ИЗ МОРЯ", "#fff4e2"), ("2", 380, 1350, "ОГОНЬ НЕ ГАСНЕТ", "#fff4e2"), ("3", 880, 1180, "НОЧЬЮ НЕ ХОДИТЬ", "#c8c0f0")):
    s += bignum(num, x, y, 180, col, .95) + f'<text x="{x}" y="{y + 54}" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="30" fill="{col}">{lab}</text>'
save("06_pravila", s + caption("У МЕНЯ *ТРИ ПРАВИЛА*", 1820, 70), d)

# 6а. Ночь: стена джунглей, десятки глаз, у костра спина героя в рваной толстовке
d = lin("nj", [(0, "#08071a"), (1, "#1a1838")]) + blur("bj1", 10) + blur("bj2", 4) + rad("fj", [(0, "#ffb050", .9), (.5, "#ff7a2a", .3), (1, "#ff7a2a", 0)]) + rad("eg", [(0, "#fff6a0", 1), (.4, "#ffd040", .7), (1, "#ffd040", 0)])
s = '<rect width="1080" height="1920" fill="url(#nj)"/>'
rnd = random.Random(21)
for layer, (col, y0, n, sc_, bl) in enumerate((("#15132c", 640, 8, 1.4, "bj1"), ("#100e24", 780, 7, 1.0, "bj2"), ("#0b0a1a", 930, 6, 0.8, None))):
    g = ""
    for k in range(n):
        g += L.palm(rnd.uniform(-80, 1160), y0 + 700, rnd.uniform(600, 950) * sc_, rnd.uniform(-90, 90), seed=layer * 10 + k, sil=True, dark=col)
    for k in range(5):
        g += L.big_leaf(rnd.uniform(0, 1080), y0 + rnd.uniform(500, 700), rnd.uniform(300, 520) * sc_, rnd.uniform(-50, 50), col=(col, col), split=False)
    g += f'<rect y="{y0 + 560}" width="1080" height="1200" fill="{col}"/>'
    s += f'<g filter="url(#{bl})">{g}</g>' if bl else g
    for e in range(8 + layer * 5):
        ex, ey = rnd.uniform(60, 1020), rnd.uniform(y0 + 40, y0 + 480); r = (3 + layer * 3) * rnd.uniform(.8, 1.3); gap = r * rnd.uniform(3.2, 4.2)
        if abs(ex - 540) < 260 and ey > 1300:
            continue
        col_e = rnd.choice(["#ffe060", "#c8ff70", "#ffb040"])
        for sx in (-gap / 2, gap / 2):
            s += f'<circle cx="{ex + sx:.0f}" cy="{ey:.0f}" r="{r * 4:.0f}" fill="url(#eg)" opacity="{.22 + layer * .1:.2f}"/><ellipse cx="{ex + sx:.0f}" cy="{ey:.0f}" rx="{r:.1f}" ry="{r * .7:.1f}" fill="{col_e}"/>'
s += '<rect y="1520" width="1080" height="400" fill="#0a0916"/><circle cx="560" cy="1720" r="440" fill="url(#fj)"/>'
s += '<path d="M500 1780 L620 1780 L608 1750 L512 1750 Z" fill="#2a1e1e"/><path d="M515 1760 Q560 1610 605 1760 Z" fill="#ff8a3a"/><path d="M532 1760 Q560 1670 588 1760 Z" fill="#ffe080"/>'
s += L.sparks(560, 1640, 18, 0.3, 8)
# спина героя силуэтом: плечи в рваной толстовке, растрёпанная голова, тёплая кромка от костра
back = ('M300 1920 C300 1780 330 1700 400 1680 C430 1672 450 1660 456 1640 L504 1640 C510 1660 530 1672 560 1680 C630 1700 660 1780 660 1920 Z')
s += f'<path d="{back}" fill="#120e1c"/><path d="{back}" fill="none" stroke="#ff9a4a" stroke-width="5" opacity=".7"/>'
s += '<path d="M330 1900 l20 -14 l16 14 l18 -12 l14 12" stroke="#ff9a4a" stroke-width="3" fill="none" opacity=".5"/>'
s += '<ellipse cx="480" cy="1590" rx="62" ry="70" fill="#120e1c"/>'
s += ''.join(f'<ellipse cx="{480 + 66 * math.cos(math.radians(a_)):.0f}" cy="{1580 + 66 * math.sin(math.radians(a_)):.0f}" rx="26" ry="17" transform="rotate({a_ + 90} {480 + 66 * math.cos(math.radians(a_)):.0f} {1580 + 66 * math.sin(math.radians(a_)):.0f})" fill="#120e1c"/>' for a_ in range(160, 381, 18))
s += '<path d="M430 1600 C450 1588 510 1588 530 1600" fill="none" stroke="#8a2420" stroke-width="12"/><path d="M478 1596 l-14 40 l12 -4 l4 16 l10 -50 Z" fill="#8a2420"/>'
s += '<path d="M546 1560 C556 1600 552 1640 540 1660" fill="none" stroke="#ff9a4a" stroke-width="4" opacity=".7"/>'
save("06a_glaza", s + caption("ДЕСЯТКИ *ГЛАЗ*", 1240), d)

# 6б. День в джунглях: лучи, лианы, большие листья в несколько планов, ящерица, змея, попугай, краб, герой выглядывает
d = lin("dj", [(0, "#24483e"), (.6, "#4e7a54"), (1, "#a8946a")]) + blur("bd1", 14) + blur("bd2", 6) + lin("ray", [(0, "#fff2c0", .6), (1, "#fff2c0", 0)])
s = '<rect width="1080" height="1920" fill="url(#dj)"/>'
for i in range(6):
    x = 80 + i * 180; s += f'<polygon points="{x},0 {x + 80},0 {x + 300},1920 {x + 140},1920" fill="url(#ray)" opacity=".45"/>'
rnd = random.Random(31)
g = "".join(L.big_leaf(rnd.uniform(-100, 1180), rnd.uniform(500, 1500), rnd.uniform(400, 700), rnd.uniform(-60, 60), col=("#3a6a4a", "#1e3e32"), kind=rnd.choice(["banana", "monstera"])) for _ in range(12))
s += f'<g filter="url(#bd1)">{g}</g>'
for i in range(5):
    x = 100 + i * 220; s += f'<path d="M{x} 0 C{x + 50} 380 {x - 50} 820 {x + 20} 1320" fill="none" stroke="#2a4428" stroke-width="12"/>' + "".join(f'<ellipse cx="{x + 10 * math.sin(j):.0f}" cy="{200 + j * 220}" rx="18" ry="9" fill="#3a6a3a" transform="rotate(30 {x} {200 + j * 220})"/>' for j in range(5))
s += '<path d="M40 1420 L1040 1350 L1050 1450 L50 1520 Z" fill="#5a4030"/><path d="M40 1420 L1040 1350" stroke="#8a6a4a" stroke-width="8"/>'
s += ('<g transform="translate(560 1372) rotate(-4)"><path d="M-300 6 C-200 -30 -70 -40 40 -30 C130 -22 190 -40 240 -26 C210 -6 140 6 60 10 C-40 16 -180 24 -300 6 Z" fill="#6e6c3e"/>'
      '<path d="M240 -26 C272 -34 298 -26 316 -14 C298 -4 272 -2 244 -10 Z" fill="#6e6c3e"/><circle cx="292" cy="-20" r="4" fill="#1a1a10"/><path d="M316 -14 l18 2" stroke="#c82a2a" stroke-width="3"/>'
      '<path d="M-200 6 l-22 36 M-70 8 l-18 36 M60 6 l16 34 M150 0 l20 32" stroke="#5a5a2e" stroke-width="12" stroke-linecap="round"/>'
      + "".join(f'<circle cx="{-240 + i * 44}" cy="-14" r="5" fill="#8a8a4e"/>' for i in range(11)) + '<path d="M-300 6 C-380 10 -440 30 -480 60" stroke="#6e6c3e" stroke-width="16" fill="none" stroke-linecap="round"/></g>')
s += '<path d="M0 520 C200 500 420 560 700 520" stroke="#4a3424" stroke-width="30" fill="none"/>'
s += '<path d="M120 508 C180 470 240 540 300 500 C360 460 420 540 480 500 C520 474 560 480 590 470" stroke="#3a7a3a" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M120 508 C180 470 240 540 300 500 C360 460 420 540 480 500" stroke="#6aa85a" stroke-width="6" fill="none" stroke-dasharray="6 14"/><ellipse cx="600" cy="466" rx="20" ry="14" fill="#3a7a3a"/><circle cx="606" cy="460" r="4" fill="#ffe060"/><path d="M618 470 l20 4 l-8 4 l10 4" stroke="#c82a2a" stroke-width="3" fill="none"/>'
s += ('<g transform="translate(880 700)"><ellipse cx="0" cy="0" rx="44" ry="70" fill="#d83a2a"/><circle cx="0" cy="-80" r="34" fill="#d83a2a"/><path d="M22 -86 Q50 -76 30 -56 Z" fill="#f2d24a"/>'
      '<circle cx="8" cy="-88" r="7" fill="#fff"/><circle cx="9" cy="-88" r="3.5" fill="#111"/><path d="M-40 -10 Q-80 60 -50 130 L-20 40 Z" fill="#2a6ad8"/><path d="M-30 20 Q-60 70 -40 110" stroke="#5a9af0" stroke-width="5" fill="none"/><path d="M-10 60 L-30 200 L10 70 Z" fill="#f2d24a"/></g>')
s += '<path d="M780 760 L1000 740" stroke="#4a3424" stroke-width="20"/>'
s += '<path d="M0 1560 Q540 1520 1080 1580 L1080 1920 L0 1920 Z" fill="#6a5034"/>'
s += ('<g transform="translate(300 1700)"><ellipse cx="0" cy="0" rx="60" ry="36" fill="#c8502a"/>' + "".join(f'<path d="M{sg * 40} {6 + k * 8} l{sg * 40} {16 + k * 4} l{sg * 8} {18}" stroke="#a8401e" stroke-width="7" fill="none"/>' for sg in (-1, 1) for k in range(3))
      + '<path d="M-50 -10 q-40 -30 -30 -60 q20 10 10 30 Z M50 -10 q40 -30 30 -60 q-20 10 -10 30 Z" fill="#c8502a"/><circle cx="-14" cy="-34" r="6" fill="#111"/><circle cx="14" cy="-34" r="6" fill="#111"/></g>')
hid = {"sk": "skj", "rd": "rdj", "hr": "hrj"}
s += '<defs>' + lin("skj", [(0, R.SKIN_L), (.5, R.SKIN), (1, R.SKIN_D)], 0, 0, 1, .3) + lin("rdj", [(0, R.RED_L), (1, R.RED_D)]) + lin("hrj", [(0, R.HAIR_L), (1, R.HAIR)]) + '</defs>'
s += '<path d="M560 1700 C560 1520 620 1420 700 1390 C730 1380 750 1360 752 1340 L800 1340 C804 1360 822 1380 852 1390 C930 1420 980 1520 980 1700 Z" fill="url(#rdj)"/><path d="M700 1388 C730 1410 820 1410 852 1388 C830 1360 720 1360 700 1388 Z" fill="#5a1e34"/>'
s += f'<g transform="translate(776 1150) scale(1.7)">{head(0, hid, mowgli=True, wv=.2, face="calm")}</g>'
s += f'<g filter="url(#bd2)">{L.big_leaf(1140, 1760, 900, -12, col=("#2e6a3e", "#143a24"), kind="monstera")}</g>'
save("06b_dzhungli", s + caption("ТАМ ЖИВЁТ *ВСЁ*", 1640), d)

# 7. Ночь: лист свёрнут воронкой, капля падает в обрезанную бутылку, звёзды в боке
d = lin("nt", [(0, "#0c0a22"), (1, "#26245a")]) + blur("b12", 12) + lin("bt", [(0, "#d0e0f8", .35), (1, "#90a8e0", .6)], 0, 0, 1, 0) + lin("lf", [(0, "#5aa86a"), (1, "#1e4a3a")], 0, 0, 1, 1)
s = '<rect width="1080" height="1920" fill="url(#nt)"/>'
rnd = random.Random(9)
s += '<g filter="url(#b12)">' + "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 1920):.0f}" r="{rnd.uniform(10, 46):.0f}" fill="#9a98e0" opacity="{rnd.uniform(.05, .25):.2f}"/>' for _ in range(44)) + '</g>'
s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 700):.0f}" r="{rnd.uniform(1, 2.6):.1f}" fill="#fff" opacity="{rnd.uniform(.4, 1):.2f}"/>' for _ in range(70))
s += '<path d="M120 360 C320 260 760 260 980 400 C860 520 660 620 566 780 C470 620 280 500 120 360 Z" fill="url(#lf)"/>'
s += '<path d="M120 360 C320 260 760 260 980 400" fill="none" stroke="#8ad09a" stroke-width="6" opacity=".6"/>'
s += "".join(f'<path d="M{200 + i * 90} {340 - abs(i - 4) * 8} Q{400 + i * 20} {500} 562 {770}" fill="none" stroke="#9ad0a0" stroke-width="4" opacity=".5"/>' for i in range(9))
s += '<path d="M566 790 C548 830 548 870 566 892 C584 870 584 830 566 790 Z" fill="#d8e8ff"/><circle cx="560" cy="860" r="7" fill="#fff"/>'
s += '<path d="M410 1080 L720 1080 L740 1160 L740 1800 Q740 1866 676 1866 L454 1866 Q390 1866 390 1800 L390 1160 Z" fill="url(#bt)"/><path d="M410 1080 L720 1080" stroke="#e8f0ff" stroke-width="6" opacity=".7"/>'
s += '<path d="M396 1600 L734 1600 L734 1800 Q734 1860 676 1860 L454 1860 Q396 1860 396 1800 Z" fill="#6a9ae0" opacity=".55"/><ellipse cx="565" cy="1600" rx="169" ry="12" fill="#a8c8ff" opacity=".6"/>'
s += '<path d="M430 1180 L430 1780" stroke="#fff" stroke-width="12" opacity=".22" stroke-linecap="round"/>'
for i in range(3):
    s += f'<ellipse cx="565" cy="1600" rx="{40 + i * 40}" ry="{4 + i * 3}" fill="none" stroke="#e0ecff" stroke-width="3" opacity="{.6 - i * .18:.2f}"/>'
save("07_voda", s + caption("КАПЛИ СТЕКАЮТ *В БУТЫЛКУ*", 1360), d)

# 8. День 212: «Маугли» в полный рост на закате; шалаш, копьё, следы, пальмы, море
d = ""
s = beach_scene(1060, 1320, (300, 830), palms=((990, 1580, 980, -130, 5, False), (70, 1560, 760, 90, 6, False)), clouds=((800, 300, 1.2, 4),))
s += hut(860, 1430, .7)
s += L.footprints([(300 + i * 34, 1880 - i * 46, 1.4 - i * .07, -10 + (i % 2) * 16) for i in range(10)], 1.0, "#7a5a4a", .5)
s += f'<ellipse cx="560" cy="1800" rx="420" ry="40" fill="#16142e" opacity=".35"/>'
s += '<path d="M760 1810 L700 560" stroke="#5a4030" stroke-width="16" stroke-linecap="round"/><path d="M700 560 l-12 -60 l26 4 Z" fill="#c8c0b0"/>'
s += hero(560, 1800, 1240, mowgli=True, wind=1.2, t=0.8, light="left", face="tired")
s += bignum("212", 540, 250, 190, "#fff4e2", .92, "ДЕНЬ")
save("08_maugli", s + caption("ПОВЯЗКУ *НЕ СНИМАЮ*", 1880, 62), d)

# 9. Экран: 1% и одна полоска сети; темнота, слабый отсвет костра
d = rad("glow", [(0, "#5a5490", .55), (1, "#0e0c22", 0)]) + rad("fireg", [(0, "#ff8a3a", .35), (1, "#ff8a3a", 0)])
s = '<rect width="1080" height="1920" fill="#0b0a18"/><circle cx="560" cy="900" r="720" fill="url(#glow)"/><circle cx="1000" cy="1900" r="600" fill="url(#fireg)"/>'
scr = (f'<rect width="300" height="600" fill="#101220"/><g transform="translate(36 34)"><rect x="0" y="22" width="12" height="14" rx="2" fill="#fff"/><rect x="18" y="14" width="12" height="22" rx="2" fill="#3a3a4a"/><rect x="36" y="6" width="12" height="30" rx="2" fill="#3a3a4a"/><rect x="54" y="0" width="12" height="36" rx="2" fill="#3a3a4a"/></g>'
       f'<text x="150" y="190" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="110" fill="#ff3b30">1%</text>'
       f'<text x="150" y="240" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="30" fill="#c8ccd8">есть сеть</text>'
       f'<rect x="70" y="280" width="210" height="64" rx="32" fill="#3a8a5a"/><text x="175" y="322" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="26" fill="#fff">ПОЗВОНИТЬ</text>'
       f'<rect x="70" y="360" width="210" height="64" rx="32" fill="#2c6aa0"/><text x="175" y="402" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="26" fill="#fff">ГОЛОСОВОЕ</text>')
s += L.hand_phone(520, 980, 1.2, -4, scr, dirt=.9, torn=True, tremble=4)
save("09_odin", s + caption("ПОЗВОНИТЬ ИЛИ *ПОСЛУШАТЬ*?", 1700), d)

subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *files], check=True)
print(len(files))
