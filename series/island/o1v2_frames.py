#!/usr/bin/env python3
"""Остров v2 «212 чёрточек на камне»: 9 ключевых кадров в манере референса -> out/v2_*.png"""
import math, os, random, subprocess
import ref_style as R
from ref_style import lin, rad, blur, caption, bignum, svg, hero, hand, phone, W, H

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
files = []


def save(name, body, defs=""):
    fn = os.path.join(OUT, f"v2_{name}.svg"); open(fn, "w").write(svg(body, defs)); files.append(fn)


def sunset_bg(hy=1050, sun=(760, 760), sea=True, sky=("#3e3a70", "#c87a6a", "#ffd9a0")):
    """Небо закатом (индиго → персик → светлая дымка у горизонта), солнце в дымке, море полосой, песок."""
    d = (lin("sk", [(0, sky[0]), (.6, sky[1]), (1, sky[2])]) + rad("sn", [(0, "#fff6dc", 1), (.2, "#ffe2a8", .8), (1, "#ffd090", 0)])
         + lin("se", [(0, "#f4c890"), (.25, "#a8708a"), (1, "#3a3468")]) + lin("sa", [(0, "#e8b07c"), (1, "#5a4070")]))
    b = f'<rect width="{W}" height="{hy}" fill="url(#sk)"/><circle cx="{sun[0]}" cy="{sun[1]}" r="420" fill="url(#sn)"/><circle cx="{sun[0]}" cy="{sun[1]}" r="70" fill="#fff8e6"/>'
    if sea:
        b += f'<rect y="{hy}" width="{W}" height="230" fill="url(#se)"/>'
        rnd = random.Random(2)
        for i in range(30):  # блики на воде дорожкой к солнцу
            y = hy + 8 + (i ** 1.4) * 1.6; w_ = 60 + i * 10
            b += f'<rect x="{sun[0] - w_ / 2 + rnd.uniform(-20, 20):.0f}" y="{y:.0f}" width="{w_ * rnd.uniform(.3, .9):.0f}" height="{2 + i * .15:.1f}" rx="2" fill="#fff0d0" opacity="{.75 - i * .02:.2f}"/>'
        b += f'<path d="M0 {hy + 230} Q540 {hy + 200} 1080 {hy + 236} L1080 1920 L0 1920 Z" fill="url(#sa)"/>'
    return b, d


def palm_sil(x, y, h, lean=60, col="#2a2850", sway=0.0):
    tx, ty = x + lean, y - h
    s = f'<path d="M{x - 10} {y} Q{x + lean * .2} {y - h * .5} {tx} {ty} L{tx + 8} {ty + 4} Q{x + lean * .25 + 12} {y - h * .5} {x + 12} {y} Z" fill="{col}"/>'
    for i in range(8):
        a = math.radians(-175 + i * 46 + sway * 6); L = h * 0.45
        ex, ey = tx + L * math.cos(a), ty + L * math.sin(a) * .5 + L * .35
        s += f'<path d="M{tx} {ty} Q{(tx + ex) / 2} {(ty + ey) / 2 - L * .25} {ex:.0f} {ey:.0f} Q{(tx + ex) / 2 + 10} {(ty + ey) / 2 - L * .12} {tx} {ty + 6} Z" fill="{col}"/>'
    return s


# 1. Камень с чёрточками, большая цифра 212, за ним размытый пляж с шалашом
b, d = sunset_bg(980, (300, 700))
d += blur("b8", 9) + lin("st", [(0, "#c89a7a"), (.5, "#8a6a7a"), (1, "#2e2a50")], 1, 0, 0, 1) + blur("b2", 2)
bg = b + palm_sil(140, 1240, 520, 70) + palm_sil(930, 1260, 600, -90) + '<path d="M560 1210 L700 1080 L840 1210 Z" fill="#2a2850"/>'
s = f'<g filter="url(#b8)">{bg}</g>'
s += '<path d="M-40 1920 L-40 1180 C80 1080 360 1020 640 1060 C860 1090 1040 1180 1120 1280 L1120 1920 Z" fill="url(#st)"/>'
rnd = random.Random(1)
for g in range(10):  # группы по пять: 4 вертикальные и пятая наискось
    gx = 120 + (g % 5) * 175; gy = 1280 + (g // 5) * 210
    for j in range(4):
        x0 = gx + j * 26 + rnd.uniform(-3, 3)
        s += f'<path d="M{x0} {gy} l{rnd.uniform(-6, 6):.0f} 130" stroke="#f4e2c8" stroke-width="9" stroke-linecap="round" opacity=".85"/>'
    s += f'<path d="M{gx - 14} {gy + 110} L{gx + 96} {gy + 20}" stroke="#f4e2c8" stroke-width="9" stroke-linecap="round" opacity=".85"/>'
s += bignum("212", 540, 520, 340, "#fff2dc", .95, "ЧЁРТОЧЕК")
save("1_212", s + caption("ДВЕСТИ *ДВЕНАДЦАТЬ*", 1200), d)

# 2. Салон: иллюминатор, тряска, рука с телефоном (голосовое от мамы)
d = lin("cab", [(0, "#3e3a70"), (1, "#16142e")]) + lin("win", [(0, "#ffd9a0"), (.5, "#f2a878"), (1, "#c86a6a")]) + blur("b10", 12) + blur("b4", 4)
s = '<rect width="1080" height="1920" fill="url(#cab)"/>'
s += '<g filter="url(#b10)"><rect x="140" y="250" width="420" height="600" rx="200" fill="#5a5490"/><rect x="180" y="300" width="340" height="500" rx="170" fill="url(#win)"/>'
s += '<ellipse cx="300" cy="620" rx="160" ry="40" fill="#fff2dc" opacity=".7"/><ellipse cx="420" cy="700" rx="140" ry="34" fill="#fff2dc" opacity=".6"/></g>'
s += '<g filter="url(#b10)"><path d="M620 0 L1080 0 L1080 900 Q900 980 700 900 Z" fill="#2a2850"/><rect x="0" y="1500" width="1080" height="420" fill="#1e1c3a"/></g>'
scr = (f'<rect width="300" height="600" fill="#1c1e2a"/><circle cx="150" cy="150" r="56" fill="#c87a6a"/><text x="150" y="168" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="52" fill="#fff">М</text>'
       f'<text x="150" y="250" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="34" fill="#fff">Мама</text>'
       f'<rect x="24" y="300" width="252" height="76" rx="38" fill="#3a8a5a"/><path d="M52 318 L52 358 L84 338 Z" fill="#fff"/>'
       + "".join(f'<rect x="{100 + i * 9}" y="{338 - h}" width="5" height="{2 * h}" rx="2" fill="#fff"/>' for i, h in enumerate([6, 12, 18, 10, 22, 14, 8, 16, 20, 10, 6, 14, 8, 4, 10, 16]))
       + f'<text x="150" y="410" text-anchor="middle" font-family="{R.FONT}" font-weight="600" font-size="24" fill="#9aa0b0">0:40 · не прослушано</text>')
u, o = hand(560, 1250, 1.25, -12)
s += f'<g transform="rotate(-4 540 960)">{u}{phone(560, 1050, 1.0, -12, scr)}{o}</g>'
save("2_salon", s + caption("ГОЛОСОВОЕ *ОТ МАМЫ*", 1560), d)

# 3. Падение: силуэт самолёта в облаках на закате, дымный след
b, d = sunset_bg(1920, (640, 820), sea=False)
d += blur("b6", 6)
s = b
for i in range(9):
    y = 1100 + i * 110; s += f'<ellipse cx="{(i * 230) % 1300 - 100}" cy="{y}" rx="{360 + i * 30}" ry="{70 + i * 8}" fill="#fff0dc" opacity="{.25 + i * .05:.2f}"/>'
s += '<g transform="translate(420 700) rotate(28)"><path d="M-260 -10 L240 -26 Q290 -20 300 0 Q290 20 240 18 L-260 14 Z" fill="#2a2850"/>'
s += '<path d="M-20 -14 L-130 -160 L-80 -160 L60 -16 Z M-20 14 L-110 120 L-70 120 L60 16 Z M-230 -12 L-280 -90 L-250 -90 L-190 -12 Z" fill="#2a2850"/></g>'
for i in range(14):
    s += f'<circle cx="{300 - i * 34}" cy="{620 - i * 26}" r="{20 + i * 6}" fill="#3e3a70" opacity="{.5 - i * .03:.2f}" filter="url(#b6)"/>'
save("3_padenie", s + caption("СВЕТ *ПОГАС*", 1500), d)

# 4. Пробуждение: герой на мокром песке, силуэт против яркого моря, кровь на брови
b, d = sunset_bg(900, (540, 760), sky=("#5a5490", "#e8a874", "#fff2dc"))
d += blur("b14", 14)
s = b + f'<g filter="url(#b14)"><path d="M0 1700 Q540 1640 1080 1720 L1080 1920 L0 1920 Z" fill="#3a2e50"/></g>'
s += f'<g transform="translate(170 1600) rotate(76)">{hero(0, 0, 820, mowgli=False, wind=.5, blood=True, face="sad")}</g>'
s += '<path d="M0 1600 Q300 1560 700 1610 Q900 1630 1080 1600 L1080 1660 L0 1660 Z" fill="#f4e0c0" opacity=".35"/>'
save("4_ochnulsya", s + caption("Я ОЧНУЛСЯ *НА ПЕСКЕ*", 1700), d)

# 5. Ладонь с телефоном крупно: 3%, пляж в боке
b, d = sunset_bg(1000, (820, 720))
d += blur("b16", 16)
s = f'<g filter="url(#b16)">{b}{palm_sil(160, 1300, 700, 90)}</g>'
rnd = random.Random(5)
for i in range(18):
    s += f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(500, 1200):.0f}" r="{rnd.uniform(20, 60):.0f}" fill="#fff0d0" opacity="{rnd.uniform(.1, .3):.2f}"/>'
scr = (f'<rect width="300" height="600" fill="#0e0f16"/><rect x="90" y="220" width="110" height="56" rx="10" fill="none" stroke="#fff" stroke-width="6"/><rect x="200" y="236" width="8" height="24" fill="#fff"/>'
       f'<rect x="98" y="228" width="8" height="40" rx="3" fill="#ff3b30"/><text x="150" y="360" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="92" fill="#ff3b30">3%</text>')
u, o = hand(600, 1320, 1.35, 8, dirt=.6, sleeve=R.RED, torn=True)
s += u + phone(600, 1110, 1.05, 8, scr) + o
save("5_tri", s + caption("ТРИ *ПРОЦЕНТА*", 1650), d)

# 6. Три правила: море, костёр, тёмные джунгли
b, d = sunset_bg(900, (300, 700), sky=("#3e3a70", "#c87a6a", "#f4c890"))
d += blur("b5", 5) + rad("fire", [(0, "#ffe080", 1), (.4, "#ff8a3a", .7), (1, "#ff6a2a", 0)])
s = b
s += '<path d="M640 1920 L640 900 C700 820 760 780 820 760 C900 740 1000 760 1080 800 L1080 1920 Z" fill="#16142e"/>'
for i in range(6):
    s += palm_sil(700 + i * 70, 950 + (i % 2) * 40, 420 + i * 30, -40 + i * 10, "#0e0c22")
s += '<circle cx="420" cy="1420" r="260" fill="url(#fire)"/>'
s += '<path d="M360 1500 L480 1500 L470 1470 L370 1470 Z" fill="#3a2a2a"/><path d="M380 1480 Q420 1300 460 1480 Z" fill="#ff8a3a"/><path d="M400 1480 Q420 1380 440 1480 Z" fill="#ffe080"/>'
s += bignum("1", 170, 1090, 200, "#fff2dc", .9) + bignum("2", 420, 1260, 200, "#fff2dc", .9) + bignum("3", 900, 1250, 200, "#c8c0e8", .7)
s += f'<text x="170" y="1150" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="34" fill="#fff2dc">НЕ ПИТЬ</text>'
s += f'<text x="420" y="1580" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="34" fill="#fff2dc">ОГОНЬ</text>'
s += f'<text x="900" y="1310" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="34" fill="#c8c0e8">НЕ ХОДИТЬ</text>'
save("6_pravila", s + caption("У МЕНЯ *ТРИ ПРАВИЛА*", 1760), d)

# 7. Ночь: воронка из листа, капля падает в бутылку (макро)
d = lin("nt", [(0, "#0e0c22"), (1, "#2a2850")]) + blur("b12", 12) + lin("lf", [(0, "#5aa86a"), (1, "#1e4a3a")], 0, 0, 1, 1) + lin("bt", [(0, "#c8d8f0", .35), (1, "#8aa0d0", .55)], 0, 0, 1, 0)
s = '<rect width="1080" height="1920" fill="url(#nt)"/>'
rnd = random.Random(9)
s += '<g filter="url(#b12)">' + "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 1920):.0f}" r="{rnd.uniform(10, 40):.0f}" fill="#8a88d0" opacity="{rnd.uniform(.05, .25):.2f}"/>' for _ in range(40)) + '</g>'
s += '<path d="M140 380 C320 300 700 300 940 420 C820 560 640 640 560 760 C480 640 300 520 140 380 Z" fill="url(#lf)"/>'
s += '<path d="M180 400 Q560 470 556 750 M300 360 Q520 500 556 740 M820 410 Q600 500 560 740" fill="none" stroke="#9ad0a0" stroke-width="5" opacity=".6"/>'
s += '<path d="M556 760 C540 800 540 840 556 860 C572 840 572 800 556 760 Z" fill="#cfe0ff" opacity=".95"/><circle cx="550" cy="830" r="6" fill="#fff"/>'
s += '<path d="M420 1060 L700 1060 L730 1140 L730 1800 Q730 1860 670 1860 L450 1860 Q390 1860 390 1800 L390 1140 Z" fill="url(#bt)"/>'
s += '<rect x="470" y="980" width="180" height="90" rx="10" fill="#2a5aa0" opacity=".85"/><path d="M396 1640 L724 1640 L724 1800 Q724 1856 670 1856 L450 1856 Q396 1856 396 1800 Z" fill="#6a9ae0" opacity=".55"/>'
s += '<path d="M430 1160 L430 1780" stroke="#fff" stroke-width="10" opacity=".25" stroke-linecap="round"/>'
save("7_voda", s + caption("КАПЛИ СТЕКАЮТ *В БУТЫЛКУ*", 1340), d)

# 8. День 212: герой-«Маугли» в полный рост на закате, ветер
b, d = sunset_bg(1080, (300, 820))
s = b + palm_sil(980, 1500, 900, -120, "#1e1c3a") + palm_sil(90, 1480, 700, 80, "#1e1c3a")
s += f'<ellipse cx="560" cy="1790" rx="420" ry="40" fill="#16142e" opacity=".4"/>'
s += hero(560, 1790, 1300, mowgli=True, wind=1.2, t=0.8, light="left", face="tired")
s += bignum("212", 540, 250, 190, "#fff2dc", .9, "ДЕНЬ")
save("8_maugli", s + caption("ПОВЯЗКУ *НЕ СНИМАЮ*", 1860, 64), d)

# 9. Экран: 1% и одна полоска сети, рука дрожит, вокруг темнота
d = rad("glow", [(0, "#5a5490", .6), (1, "#0e0c22", 0)]) + blur("b3", 3)
s = '<rect width="1080" height="1920" fill="#0b0a18"/><circle cx="560" cy="980" r="700" fill="url(#glow)"/>'
scr = (f'<rect width="300" height="600" fill="#101220"/><g transform="translate(40 40)">'
       f'<rect x="0" y="24" width="10" height="12" fill="#fff"/><rect x="16" y="16" width="10" height="20" fill="#3a3a4a"/><rect x="32" y="8" width="10" height="28" fill="#3a3a4a"/><rect x="48" y="0" width="10" height="36" fill="#3a3a4a"/></g>'
       f'<text x="150" y="300" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="110" fill="#ff3b30">1%</text>'
       f'<text x="150" y="380" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="30" fill="#c8ccd8">1 полоска сети</text>'
       f'<rect x="30" y="460" width="110" height="110" rx="55" fill="#3a8a5a"/><rect x="160" y="460" width="110" height="110" rx="55" fill="#2c6aa0"/>'
       f'<text x="85" y="526" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="26" fill="#fff">ЗВОНОК</text><text x="215" y="526" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="22" fill="#fff">ГОЛОСОВОЕ</text>')
u, o = hand(560, 1340, 1.3, -3, dirt=.8, torn=True)
s += u + phone(560, 960, 1.05, -3, scr) + o
save("9_odin", s + caption("ПОЗВОНИТЬ ИЛИ *ПОСЛУШАТЬ*?", 1620), d)

# 6а. Ночь: стена джунглей, десятки глаз, внизу костёр и спина героя
d = lin("nj", [(0, "#0a0918"), (1, "#1e1c3a")]) + blur("bj1", 10) + blur("bj2", 4) + rad("fj", [(0, "#ffb050", .9), (.5, "#ff7a2a", .35), (1, "#ff7a2a", 0)]) + rad("eg", [(0, "#fff6a0", 1), (.4, "#ffd040", .8), (1, "#ffd040", 0)])
s = '<rect width="1080" height="1920" fill="url(#nj)"/>'
rnd = random.Random(21)
for layer, (col, y0, n, sc_, bl) in enumerate((("#14122a", 700, 9, 1.4, "bj1"), ("#100e22", 820, 8, 1.0, "bj2"), ("#0b0a18", 980, 7, 0.8, None))):
    g = ""
    for k in range(n):
        x = rnd.uniform(-80, 1160); h_ = rnd.uniform(500, 900) * sc_
        g += palm_sil(x, y0 + 600, h_, rnd.uniform(-80, 80), col)
        g += f'<ellipse cx="{x + rnd.uniform(-60, 60):.0f}" cy="{y0 + rnd.uniform(200, 450):.0f}" rx="{rnd.uniform(140, 240) * sc_:.0f}" ry="{rnd.uniform(90, 160) * sc_:.0f}" fill="{col}"/>'
    g += f'<rect y="{y0 + 400}" width="1080" height="1200" fill="{col}"/>'
    s += f'<g filter="url(#{bl})">{g}</g>' if bl else g
    for e in range(9 + layer * 5):  # пары глаз: чем ближе слой, тем крупнее и ярче
        ex, ey = rnd.uniform(60, 1020), rnd.uniform(y0 - 150, y0 + 330); r = (3 + layer * 3) * rnd.uniform(.8, 1.3); gap = r * rnd.uniform(3.2, 4.2)
        col_e = rnd.choice(["#ffe060", "#c8ff70", "#ffb040"])
        for sx in (-gap / 2, gap / 2):
            s += f'<circle cx="{ex + sx:.0f}" cy="{ey:.0f}" r="{r * 4:.0f}" fill="url(#eg)" opacity="{.25 + layer * .1:.2f}"/><ellipse cx="{ex + sx:.0f}" cy="{ey:.0f}" rx="{r:.1f}" ry="{r * .7:.1f}" fill="{col_e}"/>'
s += '<rect y="1500" width="1080" height="420" fill="#0a0916"/><circle cx="540" cy="1700" r="420" fill="url(#fj)"/>'
s += '<path d="M490 1760 L590 1760 L580 1730 L500 1730 Z" fill="#2a1e1e"/><path d="M505 1740 Q540 1600 575 1740 Z" fill="#ff8a3a"/><path d="M520 1740 Q540 1660 560 1740 Z" fill="#ffe080"/>'
s += '<path d="M380 1920 C380 1800 420 1740 470 1730 C520 1720 560 1760 560 1800 L560 1920 Z" fill="#1a1020"/><circle cx="470" cy="1690" r="52" fill="#1a1020"/>'
s += ''.join(f'<ellipse cx="{470 + 58 * math.cos(math.radians(a_)):.0f}" cy="{1680 + 52 * math.sin(math.radians(a_)):.0f}" rx="22" ry="15" transform="rotate({a_ + 90} {470 + 58 * math.cos(math.radians(a_)):.0f} {1680 + 52 * math.sin(math.radians(a_)):.0f})" fill="#1a1020"/>' for a_ in range(190, 350, 20))
save("6a_glaza", s + caption("ДЕСЯТКИ *ГЛАЗ*", 1280), d)

# 6б. День в джунглях: лучи сквозь листву, ящерица на бревне, змея на ветке, попугай, краб, герой за листом
d = lin("dj", [(0, "#2e5a4a"), (.6, "#5a8a5a"), (1, "#c8a874")]) + blur("bd1", 14) + blur("bd2", 5) + lin("ray", [(0, "#fff2c0", .55), (1, "#fff2c0", 0)])
s = '<rect width="1080" height="1920" fill="url(#dj)"/>'
for i in range(6):
    x = 120 + i * 170
    s += f'<polygon points="{x},0 {x + 70},0 {x + 260},1920 {x + 120},1920" fill="url(#ray)" opacity=".5"/>'
rnd = random.Random(31)
g = ""
for k in range(14):
    x, y = rnd.uniform(-100, 1180), rnd.uniform(100, 1500); r = rnd.uniform(120, 260)
    g += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.0f}" ry="{r * .7:.0f}" fill="{rnd.choice(["#2a5a3a", "#3a6a44", "#244e34"])}"/>'
s += f'<g filter="url(#bd1)">{g}</g>'
for i in range(5):  # лианы
    x = 100 + i * 220
    s += f'<path d="M{x} 0 C{x + 40} 400 {x - 40} 800 {x + 20} 1300" fill="none" stroke="#2e4a2a" stroke-width="10"/>'
# бревно и ящерица (варан) на нём
s += '<path d="M60 1420 L1020 1360 L1030 1450 L70 1510 Z" fill="#5a4030"/><path d="M60 1420 L1020 1360" stroke="#8a6a4a" stroke-width="8"/>'
s += ('<g transform="translate(560 1370) rotate(-4)"><path d="M-260 0 C-180 -40 -60 -44 40 -30 C120 -20 180 -40 230 -24 C200 -6 140 4 60 8 C-40 14 -160 20 -260 0 Z" fill="#6a6a3a"/>'
      '<path d="M230 -24 C260 -30 284 -24 300 -14 C284 -6 260 -4 232 -10 Z" fill="#6a6a3a"/><circle cx="276" cy="-20" r="4" fill="#1a1a10"/>'
      '<path d="M-180 2 l-20 34 M-60 6 l-16 34 M60 4 l14 32 M140 -2 l18 30" stroke="#5a5a2e" stroke-width="12" stroke-linecap="round"/>'
      + "".join(f'<circle cx="{-200 + i * 40}" cy="-14" r="5" fill="#8a8a4a"/>' for i in range(10)) + '</g>')
# змея на ветке
s += '<path d="M0 520 C200 500 420 560 700 520" stroke="#4a3424" stroke-width="30" fill="none"/>'
s += '<path d="M120 508 C180 470 240 540 300 500 C360 460 420 540 480 500 C520 474 560 480 590 470" stroke="#3a7a3a" stroke-width="20" fill="none" stroke-linecap="round"/><circle cx="596" cy="466" r="16" fill="#3a7a3a"/><circle cx="602" cy="460" r="4" fill="#ffe060"/><path d="M610 470 l20 4 l-8 4 l10 4" stroke="#c82a2a" stroke-width="3" fill="none"/>'
# попугай
s += ('<g transform="translate(880 700)"><ellipse cx="0" cy="0" rx="44" ry="70" fill="#d83a2a"/><circle cx="0" cy="-80" r="34" fill="#d83a2a"/><path d="M22 -86 Q50 -76 30 -56 Z" fill="#f2d24a"/>'
      '<circle cx="8" cy="-88" r="6" fill="#fff"/><circle cx="9" cy="-88" r="3" fill="#111"/><path d="M-40 -10 Q-80 60 -50 130 L-20 40 Z" fill="#2a6ad8"/><path d="M-10 60 L-30 190 L10 70 Z" fill="#f2d24a"/></g>')
s += '<path d="M780 760 L1000 740" stroke="#4a3424" stroke-width="20"/>'
s += '<path d="M0 1560 Q540 1520 1080 1580 L1080 1920 L0 1920 Z" fill="#6a5034"/>'
# краб на земле
s += ('<g transform="translate(300 1700)"><ellipse cx="0" cy="0" rx="60" ry="36" fill="#c8502a"/>' + "".join(f'<path d="M{sg * 40} 10 l{sg * 40} 20 l{sg * 10} 20" stroke="#a8401e" stroke-width="8" fill="none"/>' for sg in (-1, 1) for _ in range(1))
      + '<path d="M-50 -10 q-40 -30 -30 -60 q20 10 10 30 Z M50 -10 q40 -30 30 -60 q-20 10 -10 30 Z" fill="#c8502a"/><circle cx="-14" cy="-34" r="6" fill="#111"/><circle cx="14" cy="-34" r="6" fill="#111"/></g>')
# герой выглядывает из-за огромного листа на переднем плане (размытый лист, лицо в фокусе)
s += f'<g transform="translate(980 1180)">{hero(0, 0, 0, mowgli=True) if False else ""}</g>'
s += f'<g filter="url(#bd2)"><path d="M1080 900 C860 980 760 1200 820 1500 C900 1440 1000 1300 1080 1280 Z" fill="#2a6a3a"/><path d="M1080 1100 C900 1150 820 1300 830 1480" stroke="#4a9a5a" stroke-width="10" fill="none"/></g>'
save("6b_dzhungli", s + caption("ТАМ ЖИВЁТ *ВСЁ*", 1260), d)

subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *files], check=True)
print(len(files))
