#!/usr/bin/env python3
"""«Город на спине Черепахи», серия 1: 8 ключевых кадров на утверждение -> out/*.png"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero"))
from story_common import *

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); files = []
BG = blur("b6", 6) + blur("b14", 14) + blur("b3", 3) + blur("b30", 30)
LICH = "#6dff9a"


def lerp_col(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[k] + (b[k] - a[k]) * max(0, min(1, t))) for k in range(3))


def sky_ocean(hy=700, bottom=1920):
    g1, g2 = uid("sk"), uid("oc")
    s = (f'<defs><linearGradient id="{g1}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e2438"/><stop offset=".6" stop-color="#8a5058"/><stop offset="1" stop-color="#f09a6a"/></linearGradient>'
         f'<linearGradient id="{g2}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0583a"/><stop offset=".25" stop-color="#a62a2a"/><stop offset="1" stop-color="#3a0c18"/></linearGradient></defs>'
         f'<rect width="1080" height="{hy}" fill="url(#{g1})"/><rect y="{hy}" width="1080" height="{bottom - hy}" fill="url(#{g2})"/>')
    r = random.Random(4)
    for k in range(26):   # волны к горизонту гуще
        t = (k / 26) ** 2; y = hy + 6 + t * 520
        s += f'<path d="M{r.uniform(-100, 900):.0f} {y:.0f} q{r.uniform(40, 120) * (1 + t):.0f} {-4 - 8 * t:.0f} {r.uniform(120, 300) * (1 + t):.0f} 0" stroke="#ffb090" stroke-width="{1 + 3 * t:.1f}" fill="none" opacity="{.55 - .25 * t:.2f}"/>'
    return s


def hexes(hy=700, hcam=6.0, f=900, zmin=2.6, zmax=34, R=2.3, seam_scale=1.0, wells=False, seed=1, wl=None):
    """Плиты панциря в перспективе: шестиугольники, швы со светящимся лишайником; колодцы-крышки на части плит."""
    r = random.Random(seed); out = ""; seams = ""; lids = ""
    def P(X, Z):
        return (540 + X * f / Z, hy + hcam * f / Z)
    dx, dz = math.sqrt(3) * R, 1.5 * R; tiles = []
    row = 0; z = zmax
    while z > zmin - R:
        x = -30 + (row % 2) * dx / 2
        while x < 30:
            tiles.append((x, z)); x += dx
        z -= dz; row += 1
    tiles.sort(key=lambda t: -t[1])
    for (cx, cz) in tiles:
        pts = [(cx + R * 0.97 * math.cos(math.radians(30 + 60 * k)), cz + R * 0.97 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        if min(p[1] for p in pts) < 1.3:
            continue
        pp = [P(*p) for p in pts]
        if max(p[0] for p in pp) < -50 or min(p[0] for p in pp) > 1130:
            continue
        t = (cz - zmin) / (zmax - zmin)
        base = lerp_col("#6e7a6c", "#5a4650", t ** .7) if r.random() > .3 else lerp_col("#667264", "#52424c", t ** .7)
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pp) + " Z"
        out += f'<path d="{d}" fill="{base}"/>'
        # светлая грань сверху и тёмная справа
        out += f'<path d="M{pp[4][0]:.0f} {pp[4][1]:.0f} L{pp[5][0]:.0f} {pp[5][1]:.0f} L{pp[0][0]:.0f} {pp[0][1]:.0f}" stroke="#a8b8a4" stroke-width="{max(1, 5 / cz * 2):.1f}" fill="none" opacity="{.45 * (1 - t):.2f}"/>'
        sw = max(1.2, 22 / cz * seam_scale)
        seams += f'<path d="{d}" stroke="{LICH}" stroke-width="{sw:.1f}" fill="none" opacity="{.85 * (1 - t * .6):.2f}"/>'
        if wells and r.random() < .22 and cz > zmin + 3:
            X, Y = P(cx, cz); rr = 0.95 * f / cz
            if wl is not None:
                wl.append((cx, cz))
            lids += (f'<ellipse cx="{X:.0f}" cy="{Y + rr * .1:.0f}" rx="{rr * 1.02:.0f}" ry="{rr * .42:.0f}" fill="#2a2a30"/>'
                     f'<ellipse cx="{X:.0f}" cy="{Y:.0f}" rx="{rr:.0f}" ry="{rr * .4:.0f}" fill="#8a8a86"/><ellipse cx="{X:.0f}" cy="{Y - rr * .04:.0f}" rx="{rr * .7:.0f}" ry="{rr * .27:.0f}" fill="#a2a29c"/>'
                     f'<circle cx="{X:.0f}" cy="{Y - rr * .05:.0f}" r="{max(2, rr * .08):.0f}" fill="#4a4a50"/>')
    return out + f'<g filter="url(#b6)" opacity=".8">{seams}</g>' + seams + lids


def palm_hand(x, y, s=1.0, rot=0.0, blur_=False):
    """Раскрытая ладонь (отец бьёт в крышку): плоская форма, длинные сужающиеся пальцы, светлая кромка."""
    o = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
    o += f'<path d="M-46 420 L46 420 L58 150 L-62 150 Z" fill="{SK}"/><path d="M6 420 L46 420 L58 150 L6 150 Z" fill="{SKS}" opacity=".7"/>'
    o += f'<path d="M-70 156 C-76 100 -72 50 -64 20 L66 20 C74 60 76 110 66 156 Z" fill="{SK}"/>'
    for i, (fx, fl, w) in enumerate(((-52, 150, 30), (-18, 178, 32), (16, 172, 32), (50, 140, 28))):
        o += f'<path d="M{fx - w / 2} 40 L{fx - w / 2 + 3} {-fl} Q{fx} {-fl - 22} {fx + w / 2 - 3} {-fl} L{fx + w / 2} 40 Z" fill="{SK}"/>'
        o += f'<path d="M{fx + w * .1} 40 L{fx + w * .1 + 2} {-fl + 20}" stroke="{SKS}" stroke-width="5" opacity=".6"/>'
    o += f'<path d="M-72 120 C-120 80 -140 30 -128 -20 C-122 -44 -98 -40 -96 -16 C-92 20 -80 50 -66 80 Z" fill="{SK}"/>'
    o += f'<path d="M-70 156 C-76 100 -72 50 -64 20" stroke="{RIM}" stroke-width="3" fill="none" opacity=".8"/>'
    return o + '</g>'


def f1():
    s = sky_ocean(560)
    # красная стена воды на горизонте (поднимается)
    s += '<path d="M-20 560 C120 400 260 430 360 520 C480 380 640 380 760 500 C860 420 980 430 1100 520 L1100 600 L-20 600 Z" fill="#b82a2a" opacity=".8"/>'
    s += '<path d="M-20 560 C120 400 260 430 360 520 C480 380 640 380 760 500 C860 420 980 430 1100 520" stroke="#ffd0b0" stroke-width="5" fill="none" opacity=".6"/>'
    s += hexes(hy=560, hcam=7.5, zmin=2.0, zmax=26, R=2.6, seed=2)
    # крышка колодца на переднем плане, на ней вмятины и трещина
    s += '<ellipse cx="540" cy="1190" rx="500" ry="206" fill="#1a1a22"/><ellipse cx="540" cy="1170" rx="470" ry="192" fill="#8a8a86"/><ellipse cx="540" cy="1158" rx="400" ry="160" fill="#a4a49e"/>'
    s += '<path d="M200 1160 Q540 1010 880 1160" stroke="#5a5a56" stroke-width="8" fill="none" opacity=".6"/><circle cx="540" cy="1150" r="30" fill="#4a4a50"/><circle cx="540" cy="1146" r="14" fill="#8a8a90"/>'
    s += '<path d="M310 1120 L420 1190 L400 1250" stroke="#46463f" stroke-width="5" fill="none"/>'
    # отец: рука из-за правого края бьёт ладонью по крышке (пальцы влево), следы движения вверху
    for dy, dxx, op, bl in ((-120, 60, .25, "b6"), (-60, 30, .45, "b3")):
        s += f'<g opacity="{op}" filter="url(#{bl})">{palm_hand(600 + dxx, 1090 + dy, 1.25, -90)}</g>'
    s += palm_hand(600, 1110, 1.25, -90)
    s += sleeve(1100, 1110, 300, 420, -90, "#4a6a8a", "#2a4258")
    s += '<ellipse cx="500" cy="1120" rx="200" ry="70" fill="none" stroke="#fff6e0" stroke-width="5" opacity=".7"/>'
    # пыль и волны удара
    r = random.Random(5)
    s += ''.join(f'<circle cx="{r.uniform(260, 820):.0f}" cy="{r.uniform(960, 1180):.0f}" r="{r.uniform(3, 9):.1f}" fill="#f0e0c8" opacity="{r.uniform(.35, .8):.2f}"/>' for _ in range(40))
    s += '<ellipse cx="540" cy="1180" rx="420" ry="150" fill="none" stroke="#fff6e0" stroke-width="5" opacity=".55"/><ellipse cx="540" cy="1180" rx="500" ry="190" fill="none" stroke="#fff6e0" stroke-width="3" opacity=".3"/>'
    s += hud("ДЕНЬ 0") + cap("Отец стучал по крышке колодца.", 1560, 74) + cap("*Я не открыл.*", 1650, 84)
    save(files, OUT, "t1_01_hook", doc(s, BG))


def f2():
    s = sky_ocean(780)
    s += hexes(hy=780, hcam=7.0, zmin=2.4, zmax=30, R=2.4, seed=3)
    s += hero_back(330, 1060, 1.65)
    s += hud("ДЕНЬ 0") + cap("Меня зовут *Мирон*. Мне пятнадцать.", 1560, 74)
    save(files, OUT, "t1_02_miron", doc(s, BG))


def f3():
    s = '<rect width="1080" height="1920" fill="#1a1626"/>' + stars(50, 7, 0, 200, .4)
    s += f'<text x="540" y="190" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">СПИНА ЧЕРЕПАХИ</text>'
    cx, cy, rx, ry = 540, 900, 400, 500
    # ласты и голова
    for (ax, ay, w, h, rot) in ((130, 540, 150, 220, -40), (950, 540, 150, 220, 40), (150, 1250, 160, 240, 40), (930, 1250, 160, 240, -40)):
        s += f'<ellipse cx="{ax}" cy="{ay}" rx="{w}" ry="{h / 2:.0f}" transform="rotate({rot} {ax} {ay})" fill="#3a4a44"/>'
    s += f'<ellipse cx="540" cy="340" rx="100" ry="120" fill="#3a4a44"/><circle cx="500" cy="330" r="12" fill="#e0d890"/><circle cx="580" cy="330" r="12" fill="#e0d890"/>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#52625a"/>'
    R = 62; dxh = math.sqrt(3) * R; dzh = 1.5 * R; seams = ""; wells = []
    row = 0; y = cy - ry
    while y < cy + ry:
        x = cx - rx - 40 + (row % 2) * dxh / 2
        while x < cx + rx + 40:
            if ((x - cx) / (rx - 14)) ** 2 + ((y - cy) / (ry - 14)) ** 2 < 1:
                pts = " ".join(f"{x + R * .96 * math.cos(math.radians(30 + 60 * k)):.0f},{y + R * .96 * math.sin(math.radians(30 + 60 * k)):.0f}" for k in range(6))
                seams += f'<polygon points="{pts}" fill="none" stroke="{LICH}" stroke-width="5" opacity=".9"/>'
                wells.append((x, y))
            x += dxh
        y += dzh; row += 1
    s += f'<g filter="url(#b6)" opacity=".8">{seams}</g>' + seams
    r = random.Random(8); r.shuffle(wells)
    for (x, y) in wells[:90]:
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="#ffcf4a" stroke="#2a1a10" stroke-width="3"/>'
    def lab(x, y, t, x2, y2, anchor="start", col="#ffcf4a", size=44):
        return (f'<path d="M{x2} {y2} L{x if anchor == "start" else x} {y}" stroke="{col}" stroke-width="4" fill="none"/><circle cx="{x2}" cy="{y2}" r="9" fill="{col}"/>'
                f'<text x="{x}" y="{y - 12}" text-anchor="{anchor}" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" style="paint-order:stroke" stroke="#1a1626" stroke-width="8">{t}</text>')
    s += lab(70, 430, "ШВЫ: ОНА ЖИВАЯ", 480, 610, "start", LICH, 40)
    s += lab(70, 1440, "90 КОЛОДЦЕВ", 410, 1170, "start", "#ffcf4a", 44)
    s += lab(1010, 1520, "900 ЧЕЛОВЕК", 700, 1230, "end", "#ffffff", 44)
    s += hud("СХЕМА СВЕРХУ") + cap("Девятьсот человек. *Девяносто колодцев.*", 1680, 70)
    save(files, OUT, "t1_03_scheme", doc(s, BG))


def f4():
    s = '<rect width="1080" height="1920" fill="#1a1626"/>'
    s += f'<text x="540" y="190" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">КОЛОДЕЦ В РАЗРЕЗЕ</text>'
    s += '<rect x="130" y="300" width="820" height="960" fill="#2a2a34"/>'
    for r_ in range(8):
        for c in range(4):
            s += f'<rect x="{130 + c * 205 - (r_ % 2) * 100}" y="{300 + r_ * 120}" width="200" height="116" fill="#5a5a60" stroke="#2a2a30" stroke-width="3" opacity=".55"/>'
    s += '<rect x="230" y="380" width="620" height="820" rx="26" fill="#3a2a34"/><rect x="230" y="380" width="620" height="820" rx="26" fill="none" stroke="#c8b898" stroke-width="5" opacity=".5"/>'
    s += '<rect x="170" y="290" width="740" height="94" rx="14" fill="#a4a49e"/><rect x="170" y="290" width="740" height="94" rx="14" fill="none" stroke="#e0e0da" stroke-width="4"/>'
    s += f'<text x="540" y="352" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="48" fill="#2a2a30">КРЫШКА</text>'
    cols = ["#b8322a", "#2f8a8a", "#c8962e", "#6a6aaa", "#5aa86a", "#c8607a", "#8a6a4a", "#3c6a98", "#9a4a8a", "#6a8a4a"]
    for k in range(10):
        x = 290 + (k % 5) * 125; y = 760 + (k // 5) * 230 + (k % 2) * 6
        s += (f'<circle cx="{x}" cy="{y}" r="44" fill="{SK}"/><path d="M{x - 44} {y - 6} C{x - 40} {y - 52} {x + 40} {y - 52} {x + 44} {y - 6} C{x + 20} {y - 24} {x - 20} {y - 24} {x - 44} {y - 6} Z" fill="{HR}"/>'
              f'<path d="M{x - 66} {y + 150} C{x - 66} {y + 56} {x - 30} {y + 44} {x} {y + 44} C{x + 30} {y + 44} {x + 66} {y + 56} {x + 66} {y + 150} Z" fill="{cols[k]}"/>')
        s += f'<circle cx="{x - 14}" cy="{y + 4}" r="4" fill="#2a1a14"/><circle cx="{x + 14}" cy="{y + 4}" r="4" fill="#2a1a14"/>'
    s += '<rect x="960" y="320" width="60" height="880" rx="12" fill="#2a2a34" stroke="#c8b898" stroke-width="4"/>'
    for k in range(6):
        s += f'<rect x="968" y="{1190 - (k + 1) * 140}" width="44" height="128" rx="6" fill="{["#5aa86a", "#6aa860", "#a8b850", "#d8b840", "#e08a38", "#d8362b"][k]}"/>'
    s += f'<text x="990" y="290" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="38" fill="#ffcf4a">6 МИН</text>'
    s += f'<text x="540" y="1290" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#ffffff">10 ЧЕЛОВЕК · ВОЗДУХ НА 6 МИНУТ</text>'
    s += hud("РАЗРЕЗ") + cap("Воздуха хватает на *шесть минут*.", 1560, 72)
    save(files, OUT, "t1_04_well", doc(s))


def f5():
    s = sky_ocean(640)
    s += f'<g filter="url(#b14)">{hexes(hy=640, hcam=7.0, zmin=2.4, zmax=26, R=2.4, seed=4)}</g>'
    s += '<g filter="url(#b14)"><path d="M820 700 L860 520 L900 700 Z" fill="#12080e" opacity=".8"/><circle cx="860" cy="500" r="26" fill="#12080e" opacity=".8"/><path d="M900 640 C960 620 1010 560 1060 520" stroke="#12080e" stroke-width="5" fill="none" opacity=".8"/></g>'   # рыбак с верёвкой вдали
    s += '<ellipse cx="540" cy="1180" rx="380" ry="150" fill="#1a1a22"/><ellipse cx="540" cy="1150" rx="360" ry="134" fill="#8a8a86"/><ellipse cx="540" cy="1140" rx="310" ry="110" fill="#4a5a64"/>'
    s += '<ellipse cx="540" cy="1136" rx="290" ry="96" fill="#2e3e54"/><ellipse cx="540" cy="1140" rx="250" ry="76" fill="#4a6a8a" opacity=".9"/>'
    s += '<path d="M310 1090 Q540 1050 770 1090" stroke="#bfe0ff" stroke-width="5" fill="none" opacity=".6"/>'
    s += '<g><path d="M540 740 C512 790 508 836 540 860 C572 836 568 790 540 740 Z" fill="#cfe8ff"/><path d="M526 800 C524 820 530 840 540 848" stroke="#fff" stroke-width="6" fill="none" opacity=".8"/></g>'
    s += '<ellipse cx="540" cy="1100" rx="140" ry="30" fill="none" stroke="#fff" stroke-width="4" opacity=".75"/><ellipse cx="540" cy="1100" rx="220" ry="50" fill="none" stroke="#fff" stroke-width="3" opacity=".4"/>'
    r = random.Random(6)
    s += ''.join(f'<circle cx="{r.uniform(300, 780):.0f}" cy="{r.uniform(1000, 1100):.0f}" r="{r.uniform(2, 6):.1f}" fill="#ffffff" opacity=".7"/>' for _ in range(16))
    s += hud("РОСА", "30 ГЛОТКОВ", "#2f8a8a") + cap("Вода — это *роса* в каменных чашах.", 1520, 72)
    save(files, OUT, "t1_05_dew", doc(s, BG))


def f6():
    s = '<rect width="1080" height="1920" fill="#3a3a44"/>'
    for r_ in range(14):
        for c in range(6):
            s += f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 140 - 40}" width="186" height="136" fill="#4e4e5a" stroke="#22222c" stroke-width="4"/>'
    s += f'<text x="540" y="240" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="104" fill="#ffd596" style="paint-order:stroke" stroke="#14141c" stroke-width="12">ТРИ ПРАВИЛА</text>'
    items = (("1", "НЕ ХОДИ", "ПО ШВАМ"), ("2", "СЧИТАЙ", "КОЛОКОЛ"), ("3", "ОТКРЫВАЙ ПО", "ВТОРОМУ"))
    for i, (n, a, b) in enumerate(items):
        y = 360 + i * 330
        s += f'<rect x="60" y="{y}" width="960" height="270" rx="26" fill="#22222c" stroke="#ffd596" stroke-width="5"/>'
        s += f'<text x="140" y="{y + 190}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="190" fill="#ffcf4a">{n}</text>'
        s += f'<text x="700" y="{y + 120}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="74" fill="#fff">{a}</text>'
        s += f'<text x="700" y="{y + 212}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="78" fill="#ffcf4a">{b}</text>'
    # значки: шов с перечёркнутой ступнёй, колокол с 11, крышка с перечёркнутой рукой
    s += f'<path d="M230 440 L330 420 L350 560 L250 580 Z" fill="#52625a"/><path d="M240 500 L344 480" stroke="{LICH}" stroke-width="8"/><circle cx="300" cy="500" r="82" fill="none" stroke="#e8443a" stroke-width="12"/><line x1="244" y1="444" x2="356" y2="556" stroke="#e8443a" stroke-width="12"/>'
    s += '<path d="M240 880 C240 800 260 760 300 760 C340 760 360 800 360 880 L380 900 L220 900 Z" fill="#d8b050"/><circle cx="300" cy="920" r="16" fill="#8a6a2a"/>'
    s += f'<text x="300" y="860" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#2a1a10">11</text>'
    s += '<ellipse cx="300" cy="1190" rx="96" ry="38" fill="#8a8a86"/><ellipse cx="300" cy="1180" rx="80" ry="30" fill="#a4a49e"/>'
    s += '<circle cx="300" cy="1170" r="90" fill="none" stroke="#e8443a" stroke-width="12"/><line x1="236" y1="1106" x2="364" y2="1234" stroke="#e8443a" stroke-width="12"/>'
    s += hud("ЗАКОНЫ ПАНЦИРЯ")
    save(files, OUT, "t1_06_rules", doc(s))


def f7():
    s = '<defs><radialGradient id="wl" cx="50%" cy="30%" r="70%"><stop offset="0" stop-color="#6a4a3a"/><stop offset="1" stop-color="#120a10"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#wl)"/>'
    for r_ in range(9):
        for c in range(6):
            s += f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 150 + 500}" width="186" height="146" fill="#4a3a3a" opacity=".35" stroke="#120a10" stroke-width="4"/>'
    # крышка сверху, щель света по краю, удары по ней
    s += '<ellipse cx="540" cy="360" rx="420" ry="170" fill="#0a060a"/><ellipse cx="540" cy="350" rx="390" ry="154" fill="#7a7a76"/><ellipse cx="540" cy="340" rx="330" ry="126" fill="#908f8a"/>'
    s += '<ellipse cx="540" cy="350" rx="390" ry="154" fill="none" stroke="#ffb070" stroke-width="7" opacity=".9"/><circle cx="540" cy="336" r="26" fill="#4a4a50"/>'
    s += '<ellipse cx="540" cy="340" rx="330" ry="126" fill="none" stroke="#fff0d0" stroke-width="4" opacity=".4"/>'
    r = random.Random(7)
    for k in range(60):   # пыль сыплется
        x = r.uniform(180, 900); y = r.uniform(400, 1300)
        s += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + r.uniform(-4, 4):.0f}" y2="{y + r.uniform(10, 30):.0f}" stroke="#e0c8a8" stroke-width="{r.uniform(2, 4):.1f}" opacity="{r.uniform(.3, .8):.2f}"/>'
    s += '<path d="M540 520 L420 1100 M540 520 L660 1100" stroke="#ffb070" stroke-width="40" opacity=".08"/>'
    # силуэты соседей по краям, Мирон по центру
    for x in (100, 230, 850, 980):
        s += f'<circle cx="{x}" cy="1080" r="52" fill="#120a10"/><path d="M{x - 90} 1400 C{x - 90} 1190 {x + 90} 1190 {x + 90} 1400 Z" fill="#120a10"/>'
    s += emil_bust(540, 1040, 1.45, "worried")
    s += hud("ДВА ГОДА НАЗАД") + cap("Я сидел внутри. *Он стучал.*", 1590, 76)
    save(files, OUT, "t1_07_inside", doc(s, BG))


def f8():
    s = sky_ocean(700)
    # голова Черепахи вдали на горизонте и огонь за швом
    s += '<path d="M520 700 C560 640 640 600 740 590 C860 570 960 580 1080 640 L1080 700 Z" fill="#3a4a44"/>'
    s += '<path d="M700 650 q30 -30 60 0 M760 640 q30 -34 64 0 M820 630 q30 -34 64 0" stroke="#2a3630" stroke-width="5" fill="none" opacity=".8"/>'
    s += '<path d="M870 560 C900 520 980 510 1040 540 C1090 560 1100 600 1080 624 C1020 640 940 640 880 610 Z" fill="#46564e"/><path d="M1000 612 Q1060 626 1084 612" stroke="#1e2a24" stroke-width="5" fill="none"/>'
    s += '<circle cx="990" cy="566" r="12" fill="#e0d890"/><circle cx="992" cy="566" r="5" fill="#1a1a14"/><path d="M960 548 Q990 534 1020 548" stroke="#2a3630" stroke-width="7" fill="none"/>'
    s += '<path d="M600 700 L1080 700" stroke="#6dff9a" stroke-width="8" opacity=".9"/>'
    s += '<defs><radialGradient id="fg8"><stop offset="0" stop-color="#ffd27a" stop-opacity=".95"/><stop offset=".4" stop-color="#ff8a2a" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient></defs><circle cx="800" cy="650" r="170" fill="url(#fg8)"/><path d="M786 690 C776 650 796 636 800 612 C810 636 830 650 818 690 Z" fill="#ffe08a"/>'
    s += hexes(hy=700, hcam=6.0, zmin=2.4, zmax=30, R=2.4, seed=5)
    s += hero_back(310, 1130, 1.5)
    s += hud("ВЧЕРА", "ШОВ ЗАПРЕЩЁН", "#d8362b") + cap("За швом, на голове, *горел чужой огонь*.", 1620, 68)
    save(files, OUT, "t1_08_fire", doc(s, BG))


if __name__ == "__main__":
    for f in (f1, f2, f3, f4, f5, f6, f7, f8):
        f()
    render(files)
    print("ok", len(files))
