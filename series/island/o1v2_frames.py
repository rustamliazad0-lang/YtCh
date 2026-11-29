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

subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *files], check=True)
print(len(files))
