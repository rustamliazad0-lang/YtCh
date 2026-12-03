#!/usr/bin/env python3
"""«Город на спине Черепахи», серия 1: анимация. Голоса пока нет, тайминг по слогам.
python3 video.py --tl | --frames 0.5,3,10 | (без аргументов: полный рендер)"""
import math, os, random, sys
_H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _H); sys.path.insert(0, os.path.join(_H, "..", "hero"))
from frames import sky_ocean, hexes, palm_hand, lerp_col, LICH, BG
from story_common import *
from story_video import timeline, ss, cam, assemble, main
HERE = _H

BEATS = [
    ("hook", "Отец стучал / по крышке колодца. / *Я не открыл.*", {"hud": "ДВА ГОДА НАЗАД"}),
    ("miron", "Меня зовут *Мирон*, / мне пятнадцать. / Я живу на спине *Черепахи*.", {}),
    ("scale", "Она размером с город. / Нас на ней *девятьсот*.", {"hud": "СХЕМА СВЕРХУ"}),
    ("ocean", "Вокруг *красная вода*: / капля оставляет ожог. / Берегов нет.", {}),
    ("dive", "Раз в сорок дней / Черепаха *ныряет*. / Ровно на *шесть минут*.", {"hud": "НЫРОК"}),
    ("bell", "Звонарь бьёт в колокол / *одиннадцать раз*. / На последнем ударе / *закрывай крышку*.", {}),
    ("well", "Колодцев *девяносто*. / В каждом десять человек / и воздух на *шесть минут*.", {"hud": "РАЗРЕЗ"}),
    ("rules", "Три правила / знают даже дети. / Не ходи по швам: / между плитами / Черепаха живая. / Считай колокол. / И после нырка / открывай колодец / только по *второму* колоколу, / кто бы ни стучал.", {"hud": "ЗАКОНЫ ПАНЦИРЯ"}),
    ("father", "Два года назад / звонарём был *мой отец*. / Он бил в колокол / до последнего.", {"hud": "ДВА ГОДА НАЗАД"}),
    ("inside", "Я сидел внутри. / Он стучал. / Я досчитал *до конца*.", {"hud": "ДВА ГОДА НАЗАД"}),
    ("empty", "Когда мы вышли, / у колодца *никого не было*.", {}),
    ("early", "А вчера / Черепаха нырнула / на три дня *раньше*. / *Без колокола*.", {"hud": ("ВЧЕРА", "−3 ДНЯ", "#d8362b")}),
    ("fire", "И на её голове, / за запретным швом, / загорелся *чужой огонь*.", {"hud": ("ВЧЕРА", "ШОВ ЗАПРЕЩЁН", "#d8362b")}),
]
TL, TOTAL = timeline(BEATS)
C = {}


def cached(k, fn):
    if k not in C:
        C[k] = fn()
    return C[k]


def ap(t, t0, d=.35):
    return ss((t - t0) / d)


def ck(b, i):
    return b[4][min(i, len(b[4]) - 1)][0]


def waves(t, hy, n=18, seed=4):   # бегущие блики на воде
    r = random.Random(seed); o = ""
    for k in range(n):
        tt = (k / n) ** 2; y = hy + 8 + tt * 500; sp = 20 + 60 * tt
        x = (r.uniform(-200, 1100) + t * sp) % 1300 - 200
        o += f'<path d="M{x:.0f} {y:.0f} q{60 * (1 + tt):.0f} {-5 - 8 * tt:.0f} {160 * (1 + tt):.0f} 0" stroke="#ffc0a0" stroke-width="{1.5 + 3 * tt:.1f}" fill="none" opacity="{.5 - .2 * tt:.2f}"/>'
    return o


def lid(x, y, rr, lift=0.0):
    return (f'<ellipse cx="{x}" cy="{y + rr * .1:.0f}" rx="{rr * 1.02:.0f}" ry="{rr * .42:.0f}" fill="#1a1a22"/>'
            f'<g transform="translate(0 {-lift:.1f})"><ellipse cx="{x}" cy="{y:.0f}" rx="{rr:.0f}" ry="{rr * .4:.0f}" fill="#8a8a86"/><ellipse cx="{x}" cy="{y - rr * .04:.0f}" rx="{rr * .82:.0f}" ry="{rr * .32:.0f}" fill="#a4a49e"/>'
            f'<circle cx="{x}" cy="{y - rr * .05:.0f}" r="{max(3, rr * .07):.0f}" fill="#4a4a50"/></g>')


def bell(x, y, s=1.0, a=0.0, crossed=False):
    o = (f'<g transform="translate({x} {y}) rotate({a:.1f}) scale({s})"><line x1="0" y1="-60" x2="0" y2="0" stroke="#2a1a10" stroke-width="10"/>'
         f'<path d="M-90 170 C-90 60 -60 10 0 10 C60 10 90 60 90 170 L118 196 L-118 196 Z" fill="#d8b050"/><path d="M30 20 C70 40 90 100 90 170 L118 196 L60 196 C60 120 50 60 30 20 Z" fill="#a8822e"/>'
         f'<path d="M-90 170 C-90 60 -60 10 0 10" stroke="#fff0b0" stroke-width="5" fill="none" opacity=".7"/><circle cx="0" cy="214" r="22" fill="#8a6a2a"/></g>')
    if crossed:
        o += f'<circle cx="{x}" cy="{y + 110 * s:.0f}" r="{170 * s:.0f}" fill="none" stroke="#e8443a" stroke-width="16"/><line x1="{x - 120 * s:.0f}" y1="{y - 10 * s:.0f}" x2="{x + 120 * s:.0f}" y2="{y + 230 * s:.0f}" stroke="#e8443a" stroke-width="16"/>'
    return o


def bigtext(txt, y, size, col="#ffd596", a=1.0, sc=1.0):
    return (f'<g opacity="{a:.2f}" transform="translate(540 {y}) scale({sc:.2f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" '
            f'style="paint-order:stroke" stroke="#14101a" stroke-width="{size // 10}">{txt}</text></g>')


# ---------- сцены ----------
def s_hook(t, u, b):
    lt = t - b[1]
    s = cached("h_sky", lambda: sky_ocean(560))
    rise = 60 * ss(u)   # красная стена воды растёт
    s += f'<g transform="translate(0 {-rise:.0f})"><path d="M-20 600 C120 400 260 430 360 520 C480 380 640 380 760 500 C860 420 980 430 1100 520 L1100 700 L-20 700 Z" fill="#b82a2a" opacity=".85"/>'
    s += '<path d="M-20 560 C120 400 260 430 360 520 C480 380 640 380 760 500 C860 420 980 430 1100 520" stroke="#ffd0b0" stroke-width="5" fill="none" opacity=".6"/></g>'
    s += cached("h_hex", lambda: hexes(hy=560, hcam=7.5, zmin=2.0, zmax=26, R=2.6, seed=2))
    per = .62; ph = (lt % per) / per; hit = lt % per
    s += '<ellipse cx="540" cy="1190" rx="500" ry="206" fill="#1a1a22"/>'
    jy = 6 * math.exp(-hit * 18)
    s += f'<g transform="translate(0 {jy:.1f})"><ellipse cx="540" cy="1170" rx="470" ry="192" fill="#8a8a86"/><ellipse cx="540" cy="1158" rx="400" ry="160" fill="#a4a49e"/>'
    s += '<path d="M200 1160 Q540 1010 880 1160" stroke="#5a5a56" stroke-width="8" fill="none" opacity=".6"/><circle cx="540" cy="1150" r="30" fill="#4a4a50"/><path d="M310 1120 L420 1190 L400 1250" stroke="#46463f" stroke-width="5" fill="none"/></g>'
    # ладонь: замах вверх и удар вниз
    hy = 1110 - 170 * (math.sin(math.pi * ph) ** 2 if ph > .15 else 0)
    if ph > .15:
        s += f'<g opacity=".3" filter="url(#b6)">{palm_hand(620, hy - 60, 1.25, -90)}</g>'
    s += palm_hand(600, hy, 1.25, -90) + sleeve(1100, hy, 300, 420, -90, "#4a6a8a", "#2a4258")
    k = min(1, hit / .45)   # волна удара и пыль
    s += f'<ellipse cx="540" cy="1170" rx="{300 + 260 * k:.0f}" ry="{110 + 100 * k:.0f}" fill="none" stroke="#fff6e0" stroke-width="{8 * (1 - k) + 1:.0f}" opacity="{.75 * (1 - k):.2f}"/>'
    r = random.Random(int(lt / per))
    for _ in range(26):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95); d = r.uniform(80, 380) * k
        s += f'<circle cx="{500 + math.cos(a) * d:.0f}" cy="{1130 + math.sin(a) * d * .5:.0f}" r="{r.uniform(3, 8):.1f}" fill="#f0e0c8" opacity="{.8 * (1 - k):.2f}"/>'
    return doc(cam(s, 1.04 + .04 * u, 8 * math.exp(-hit * 14) * math.sin(hit * 70), 0), BG)


def s_miron(t, u, b):
    lt = t - b[1]
    s = cached("m_sky", lambda: sky_ocean(780)) + waves(t, 780)
    s += cached("m_hex", lambda: hexes(hy=780, hcam=7.0, zmin=2.4, zmax=30, R=2.4, seed=3))
    s += f'<g transform="translate({50 * u:.0f} {-5 * math.sin(lt * 1.7):.1f})">{hero_back(330, 1060, 1.65)}</g>'
    return doc(cam(s, 1.0 + .1 * u, -30 * u, 30 * u), BG)


def scheme_static():
    s = '<rect width="1080" height="1920" fill="#1a1626"/>' + stars(50, 7, 0, 200, .4)
    s += f'<text x="540" y="190" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">СПИНА ЧЕРЕПАХИ</text>'
    cx, cy, rx, ry = 540, 900, 400, 500
    for (ax, ay, w, h, rot) in ((130, 540, 150, 220, -40), (950, 540, 150, 220, 40), (150, 1250, 160, 240, 40), (930, 1250, 160, 240, -40)):
        s += f'<ellipse cx="{ax}" cy="{ay}" rx="{w}" ry="{h / 2:.0f}" transform="rotate({rot} {ax} {ay})" fill="#3a4a44"/>'
    s += '<ellipse cx="540" cy="340" rx="100" ry="120" fill="#3a4a44"/><circle cx="500" cy="330" r="12" fill="#e0d890"/><circle cx="580" cy="330" r="12" fill="#e0d890"/>'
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
    return s, wells[:90]


def s_scale(t, u, b):
    lt = t - b[1]
    s, wells = cached("sc", scheme_static)
    n = int(90 * ss(lt / 1.6))
    s += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="#ffcf4a" stroke="#2a1a10" stroke-width="3"/>' for (x, y) in wells[:n])
    a = ap(t, ck(b, 1))
    if a > 0:
        s += f'<rect x="240" y="740" width="600" height="300" rx="30" fill="#14101a" opacity="{.8 * a:.2f}"/>' + bigtext("900", 930, 200, "#ffffff", a, .6 + .4 * a)
        s += bigtext("ЧЕЛОВЕК", 1010, 60, "#ffcf4a", a)
    return doc(cam(s, 1.5 - .5 * ss(lt / 2.2), 0, 120 * (1 - ss(lt / 2.2))), BG)


def s_ocean(t, u, b):
    lt = t - b[1]
    s = cached("o_sky", lambda: sky_ocean(520)) + waves(t, 520, 26, 7)
    s += cached("o_hex", lambda: hexes(hy=1020, hcam=4.0, zmin=2.0, zmax=14, R=2.2, seed=9))
    # всплеск у края панциря, капля летит на плиту
    t1 = ck(b, 1) - b[1]
    p = min(1, max(0, (lt - t1 + .9) / .9))
    dx = 860 - 320 * p; dy = 980 - 260 * math.sin(math.pi * p) + 210 * p
    if p < 1:
        s += f'<path d="M{dx:.0f} {dy - 40:.0f} C{dx - 28:.0f} {dy + 10:.0f} {dx - 30:.0f} {dy + 40:.0f} {dx:.0f} {dy + 50:.0f} C{dx + 30:.0f} {dy + 40:.0f} {dx + 28:.0f} {dy + 10:.0f} {dx:.0f} {dy - 40:.0f} Z" fill="#e0402a"/>'
    else:
        k = lt - (t1); 
        s += f'<ellipse cx="540" cy="1240" rx="{50 + 30 * min(1, k):.0f}" ry="{18 + 8 * min(1, k):.0f}" fill="#3a0c10"/><ellipse cx="540" cy="1238" rx="{36:.0f}" ry="12" fill="#e0402a" opacity="{max(0, 1 - k / 2):.2f}"/>'
        for j in range(6):   # пар
            tt = (k * .8 + j / 6) % 1
            s += f'<circle cx="{540 + 40 * math.sin(j * 2 + k * 2):.0f}" cy="{1220 - 360 * tt:.0f}" r="{20 + 50 * tt:.0f}" fill="#f0e8e0" opacity="{.5 * (1 - tt):.2f}" filter="url(#b14)"/>'
    a = ap(t, ck(b, 2))
    s += bigtext("БЕРЕГОВ НЕТ", 420, 90, "#ffffff", a)
    return doc(cam(s, 1.0 + .08 * u, 0, -20 * u), BG)


def s_dive(t, u, b):
    lt = t - b[1]
    s = '<defs><linearGradient id="dv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0583a"/><stop offset="1" stop-color="#200610"/></linearGradient></defs>'
    s += '<rect width="1080" height="600" fill="#3a2a3c"/><rect y="600" width="1080" height="1320" fill="url(#dv)"/>'
    d = 520 * ss((lt - 1.0) / 2.6)   # черепаха уходит под воду
    s += f'<g transform="translate(0 {d:.0f})"><path d="M160 640 C200 430 420 360 560 360 C720 360 900 440 940 640 Z" fill="#3a4a44"/>'
    s += "".join(f'<path d="M{240 + k * 100} {600 - 90 * math.sin(math.pi * (k + .5) / 7):.0f} l40 -30 l40 30 l-20 40 l-40 0 Z" fill="none" stroke="{LICH}" stroke-width="4" opacity=".7"/>' for k in range(7))
    s += '<path d="M930 600 C990 560 1040 570 1060 610 C1040 640 990 650 930 640 Z" fill="#46564e"/><circle cx="1010" cy="600" r="7" fill="#e0d890"/>'
    s += '<ellipse cx="240" cy="660" rx="110" ry="30" fill="#3a4a44"/><ellipse cx="840" cy="660" rx="110" ry="30" fill="#3a4a44"/></g>'
    s += f'<rect y="600" width="1080" height="1320" fill="#a62a2a" opacity=".55"/>'   # вода поверх ушедшей части
    s += f'<path d="M0 600 Q270 {590 + 6 * math.sin(lt * 3):.0f} 540 600 T1080 600" stroke="#ffd0b0" stroke-width="5" fill="none"/>'
    r = random.Random(3)
    for k in range(18):
        tt = (lt * .5 + r.random()) % 1
        s += f'<circle cx="{r.uniform(250, 850):.0f}" cy="{1300 - 700 * tt:.0f}" r="{r.uniform(4, 10):.0f}" fill="none" stroke="#ffc0a0" stroke-width="3" opacity="{.6 * (1 - tt):.2f}"/>'
    a = ap(t, ck(b, 2))
    sec = 360 - int(360 * max(0, min(1, (t - ck(b, 2)) / 3))) if a > 0 else 360
    s += bigtext(f"{sec // 60:02d}:{sec % 60:02d}", 1120, 190, "#ffd596", a)
    s += bigtext("РАЗ В 40 ДНЕЙ", 300, 70, "#ffffff", ap(t, b[1] + .3))
    return doc(cam(s, 1.05 - .05 * u), BG)


def s_bell(t, u, b):
    lt = t - b[1]
    s = cached("b_sky", lambda: sky_ocean(900))
    s += '<rect x="420" y="380" width="30" height="1000" fill="#2a1a20"/><rect x="630" y="380" width="30" height="1000" fill="#2a1a20"/><rect x="380" y="360" width="320" height="40" fill="#2a1a20"/>'
    tend = ck(b, 2) + .6 - b[1]
    n = min(11, int(lt / (tend / 11)) + 1)
    ph = (lt / (tend / 11)) % 1 if n < 11 else 1
    a = 26 * math.sin(math.pi * 2 * ph) * (1 if n < 11 else math.exp(-(lt - tend) * 3))
    s += bell(540, 420, 1.2, a)
    if n < 11 or lt < tend + .4:
        k = ph
        s += f'<circle cx="540" cy="700" r="{120 + 300 * k:.0f}" fill="none" stroke="#fff0b0" stroke-width="{6 * (1 - k) + 1:.0f}" opacity="{.6 * (1 - k):.2f}"/>'
    s += bigtext(str(n), 1150, 260, "#ffcf4a" if n < 11 else "#ff5a3a", 1, 1 + .15 * (1 - min(1, ph * 4)))
    if lt > tend:
        s += bigtext("ЗАКРЫВАЙ", 1268, 100, "#ffffff", ap(t, b[1] + tend, .2))
    return doc(cam(s, 1.0 + .06 * u), BG)


def s_well(t, u, b):
    lt = t - b[1]
    s = cached("w_static", lambda: (lambda: (
        '<rect width="1080" height="1920" fill="#1a1626"/>'
        + f'<text x="540" y="190" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">КОЛОДЕЦ В РАЗРЕЗЕ</text>'
        + '<rect x="130" y="300" width="820" height="960" fill="#2a2a34"/>'
        + "".join(f'<rect x="{130 + c * 205 - (r_ % 2) * 100}" y="{300 + r_ * 120}" width="200" height="116" fill="#5a5a60" stroke="#2a2a30" stroke-width="3" opacity=".55"/>' for r_ in range(8) for c in range(4))
        + '<rect x="230" y="380" width="620" height="820" rx="26" fill="#3a2a34"/><rect x="230" y="380" width="620" height="820" rx="26" fill="none" stroke="#c8b898" stroke-width="5" opacity=".5"/>'
        + '<rect x="170" y="290" width="740" height="94" rx="14" fill="#a4a49e"/>'
        + f'<text x="540" y="352" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="48" fill="#2a2a30">КРЫШКА</text>'
        + '<rect x="960" y="320" width="60" height="880" rx="12" fill="#2a2a34" stroke="#c8b898" stroke-width="4"/>'
        + f'<text x="990" y="290" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="38" fill="#ffcf4a">6 МИН</text>'))())
    cols = ["#b8322a", "#2f8a8a", "#c8962e", "#6a6aaa", "#5aa86a", "#c8607a", "#8a6a4a", "#3c6a98", "#9a4a8a", "#6a8a4a"]
    n = int(10 * ss((t - ck(b, 1)) / 1.4))
    for k in range(n):
        x = 290 + (k % 5) * 125; y = 760 + (k // 5) * 230 + (k % 2) * 6 + 2 * math.sin(lt * 2 + k)
        s += (f'<circle cx="{x}" cy="{y:.0f}" r="44" fill="{SK}"/><path d="M{x - 44} {y - 6:.0f} C{x - 40} {y - 52:.0f} {x + 40} {y - 52:.0f} {x + 44} {y - 6:.0f} C{x + 20} {y - 24:.0f} {x - 20} {y - 24:.0f} {x - 44} {y - 6:.0f} Z" fill="{HR}"/>'
              f'<path d="M{x - 66} {y + 150:.0f} C{x - 66} {y + 56:.0f} {x - 30} {y + 44:.0f} {x} {y + 44:.0f} C{x + 30} {y + 44:.0f} {x + 66} {y + 56:.0f} {x + 66} {y + 150:.0f} Z" fill="{cols[k]}"/>'
              f'<circle cx="{x - 14}" cy="{y + 4:.0f}" r="4" fill="#2a1a14"/><circle cx="{x + 14}" cy="{y + 4:.0f}" r="4" fill="#2a1a14"/>')
    lvl = 6 - 6 * max(0, min(1, (t - ck(b, 2)) / 2.5))   # воздух убывает
    for k in range(6):
        if k < lvl:
            s += f'<rect x="968" y="{1190 - (k + 1) * 140}" width="44" height="128" rx="6" fill="{["#5aa86a", "#6aa860", "#a8b850", "#d8b840", "#e08a38", "#d8362b"][k]}" opacity="{min(1, lvl - k):.2f}"/>'
    s += bigtext("90 КОЛОДЦЕВ", 1300, 56, "#ffcf4a", ap(t, b[1] + .2))
    return doc(cam(s, 1.04 - .04 * u), BG)


def s_rules(t, u, b):
    s = cached("r_bg", lambda: '<rect width="1080" height="1920" fill="#3a3a44"/>' + "".join(
        f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 140 - 40}" width="186" height="136" fill="#4e4e5a" stroke="#22222c" stroke-width="4"/>' for r_ in range(15) for c in range(7)))
    s += f'<text x="540" y="240" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="104" fill="#ffd596" style="paint-order:stroke" stroke="#14141c" stroke-width="12">ТРИ ПРАВИЛА</text>'
    items = (("1", "НЕ ХОДИ", "ПО ШВАМ"), ("2", "СЧИТАЙ", "КОЛОКОЛ"), ("3", "ОТКРЫВАЙ ПО", "ВТОРОМУ"))
    icons = (f'<path d="M230 440 L330 420 L350 560 L250 580 Z" fill="#52625a"/><path d="M240 500 L344 480" stroke="{LICH}" stroke-width="8"/><circle cx="300" cy="500" r="82" fill="none" stroke="#e8443a" stroke-width="12"/><line x1="244" y1="444" x2="356" y2="556" stroke="#e8443a" stroke-width="12"/>',
             '<path d="M240 880 C240 800 260 760 300 760 C340 760 360 800 360 880 L380 900 L220 900 Z" fill="#d8b050"/><circle cx="300" cy="920" r="16" fill="#8a6a2a"/>' + f'<text x="300" y="860" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#2a1a10">11</text>',
             '<ellipse cx="300" cy="1190" rx="96" ry="38" fill="#8a8a86"/><ellipse cx="300" cy="1180" rx="80" ry="30" fill="#a4a49e"/><circle cx="300" cy="1170" r="90" fill="none" stroke="#e8443a" stroke-width="12"/><line x1="236" y1="1106" x2="364" y2="1234" stroke="#e8443a" stroke-width="12"/>')
    for i, (n, a, bb) in enumerate(items):
        p = ss((t - ck(b, (2, 5, 6)[i])) / .4)
        if p <= 0:
            continue
        y = 360 + i * 330
        s += f'<g transform="translate({-900 * (1 - p):.0f} 0)" opacity="{p:.2f}"><rect x="60" y="{y}" width="960" height="270" rx="26" fill="#22222c" stroke="#ffd596" stroke-width="5"/>'
        s += f'<text x="140" y="{y + 190}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="190" fill="#ffcf4a">{n}</text>'
        s += f'<text x="700" y="{y + 120}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="74" fill="#fff">{a}</text>'
        s += f'<text x="700" y="{y + 212}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="78" fill="#ffcf4a">{bb}</text>{icons[i]}</g>'
    return doc(cam(s, 1.0 + .03 * u), BG)


def s_father(t, u, b):
    lt = t - b[1]
    s = cached("f_sky", lambda: sky_ocean(1000))
    rise = 380 * ss(u)   # красная волна поднимается за отцом
    s += f'<path d="M-20 {1000 - rise:.0f} C200 {900 - rise:.0f} 400 {960 - rise:.0f} 560 {880 - rise:.0f} C760 {800 - rise:.0f} 900 {900 - rise:.0f} 1100 {860 - rise:.0f} L1100 1100 L-20 1100 Z" fill="#b82a2a" opacity=".9"/>'
    s += f'<path d="M-20 {1000 - rise:.0f} C200 {900 - rise:.0f} 400 {960 - rise:.0f} 560 {880 - rise:.0f} C760 {800 - rise:.0f} 900 {900 - rise:.0f} 1100 {860 - rise:.0f}" stroke="#ffd0b0" stroke-width="6" fill="none" opacity=".7"/>'
    s += '<path d="M-20 1100 L1100 1100 L1100 1920 L-20 1920 Z" fill="#2a2a30"/><path d="M-20 1100 L1100 1100" stroke="#6dff9a" stroke-width="5" opacity=".7"/>'
    s += '<rect x="560" y="560" width="26" height="560" fill="#12080e"/><rect x="760" y="560" width="26" height="560" fill="#12080e"/><rect x="530" y="540" width="290" height="34" fill="#12080e"/>'
    a = 24 * math.sin(lt * 5.5)
    s += f'<g opacity=".95">{bell(673, 580, .8, a)}</g>'
    arm = 30 * math.sin(lt * 5.5)
    s += f'<g transform="translate(420 1100)"><path d="M-40 -260 L40 -260 L50 -120 L-50 -120 Z" fill="#12080e"/><path d="M-46 -120 L-30 0 L-8 0 L0 -120 Z M0 -120 L14 0 L36 0 L46 -120 Z" fill="#12080e"/><circle cx="0" cy="-290" r="30" fill="#12080e"/>'
    s += f'<line x1="30" y1="-250" x2="{150 + arm:.0f}" y2="{-370 - arm:.0f}" stroke="#12080e" stroke-width="18" stroke-linecap="round"/><line x1="{150 + arm:.0f}" y1="{-370 - arm:.0f}" x2="{253 + a * 3:.0f}" y2="-290" stroke="#12080e" stroke-width="5"/></g>'
    return doc(cam(s, 1.0 + .12 * u, 30 * u, 40 * u), BG)


def s_inside(t, u, b):
    lt = t - b[1]
    s = cached("i_bg", lambda: '<defs><radialGradient id="wl" cx="50%" cy="30%" r="70%"><stop offset="0" stop-color="#6a4a3a"/><stop offset="1" stop-color="#120a10"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#wl)"/>'
               + "".join(f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 150 + 500}" width="186" height="146" fill="#4a3a3a" opacity=".35" stroke="#120a10" stroke-width="4"/>' for r_ in range(10) for c in range(7)))
    per = .8; hit = lt % per; j = 7 * math.exp(-hit * 16) * math.sin(hit * 80)
    s += f'<g transform="translate({j:.1f} {abs(j) * .6:.1f})"><ellipse cx="540" cy="360" rx="420" ry="170" fill="#0a060a"/><ellipse cx="540" cy="350" rx="390" ry="154" fill="#7a7a76"/><ellipse cx="540" cy="340" rx="330" ry="126" fill="#908f8a"/>'
    s += f'<ellipse cx="540" cy="350" rx="390" ry="154" fill="none" stroke="#ffb070" stroke-width="7" opacity="{.6 + .4 * math.exp(-hit * 8):.2f}"/><circle cx="540" cy="336" r="26" fill="#4a4a50"/></g>'
    r = random.Random(7)
    for k in range(50):
        x = r.uniform(180, 900); y0 = r.uniform(400, 1300); y = 420 + (y0 - 420 + lt * r.uniform(80, 200)) % 900
        s += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x:.0f}" y2="{y + 18:.0f}" stroke="#e0c8a8" stroke-width="{r.uniform(2, 4):.1f}" opacity="{r.uniform(.3, .8):.2f}"/>'
    for x in (100, 230, 850, 980):
        s += f'<circle cx="{x}" cy="1080" r="52" fill="#120a10"/><path d="M{x - 90} 1400 C{x - 90} 1190 {x + 90} 1190 {x + 90} 1400 Z" fill="#120a10"/>'
    s += f'<g transform="translate(0 {3 * math.sin(lt * 2):.1f})">' + cached("emil_w", lambda: emil_bust(540, 1040, 1.45, "worried")) + '</g>'
    return doc(cam(s, 1.0 + .1 * ss(u), 0, 40 * ss(u)), BG)


def s_empty(t, u, b):
    lt = t - b[1]
    s = cached("e_sky", lambda: sky_ocean(700)) + waves(t, 700)
    s += cached("e_hex", lambda: hexes(hy=700, hcam=6.5, zmin=2.2, zmax=28, R=2.4, seed=12))
    lift = 60 * ss(lt / 1.2)
    s += lid(540, 1280, 330, 0)
    s += f'<ellipse cx="540" cy="1290" rx="300" ry="118" fill="#0a060a"/>'
    s += f'<g transform="translate({420 * ss(lt / 1.2):.0f} {-lift:.0f}) rotate({-20 * ss(lt / 1.2):.1f} 540 1280)"><ellipse cx="540" cy="1280" rx="330" ry="132" fill="#8a8a86"/><ellipse cx="540" cy="1268" rx="270" ry="104" fill="#a4a49e"/></g>'
    s += bell(220, 1000, .45, 80)   # колокол лежит на плитах
    s += f'<path d="M{150} 1080 L300 1090" stroke="#2a1a10" stroke-width="6"/>'
    return doc(cam(s, 1.12 - .12 * u, 0, -30 * u), BG)


def s_early(t, u, b):
    lt = t - b[1]
    s = cached("ea_sky", lambda: sky_ocean(640))
    tilt = 4 * ss(u)   # панцирь наклоняется: нырок начался
    s += f'<g transform="rotate({tilt:.1f} 540 900)">' + cached("ea_hex", lambda: hexes(hy=640, hcam=7.0, zmin=2.4, zmax=26, R=2.4, wells=True, seed=4)) + '</g>'
    rr = random.Random(5)
    for k in range(9):
        x0 = rr.uniform(80, 1000); y0 = rr.uniform(760, 1150); sc = .4 + (y0 - 700) / 700
        x = x0 + (1 if k % 2 else -1) * 120 * ss((lt - k * .1) / 2)
        rn = (1 if k % 2 else -1) * (.6 + .5 * math.sin(lt * 14 + k))
        s += f'<g transform="translate({x:.0f} {y0:.0f}) scale({sc:.2f})"><path d="M{-14 + rn * 4:.0f} -150 L{14 + rn * 4:.0f} -150 L{20 + rn * 4:.0f} -70 L{-20 + rn * 4:.0f} -70 Z" fill="#12080e"/><path d="M-18 -70 L{-6 - rn * 6:.0f} 0 L{4 - rn * 6:.0f} 0 L4 -70 Z M4 -70 L{14 + rn * 8:.0f} 0 L{4 + rn * 8:.0f} 0 L-2 -70 Z" fill="#12080e"/><circle cx="{rn * 6:.0f}" cy="-168" r="17" fill="#12080e"/></g>'
    edge = 200 * ss(u)   # красная вода заливает края
    s += f'<path d="M-20 {1920 - edge:.0f} Q540 {1860 - edge * 1.4:.0f} 1100 {1920 - edge:.0f} L1100 1920 L-20 1920 Z" fill="#c8302a" opacity=".85"/>'
    a = ap(t, ck(b, 3))
    if a > 0:
        s += f'<rect x="300" y="300" width="480" height="460" rx="40" fill="#14101a" opacity="{.75 * a:.2f}"/><g opacity="{a:.2f}">{bell(540, 360, .9, 0, True)}</g>'
    s += bigtext("−3 ДНЯ", 1180, 120, "#ff5a3a", ap(t, ck(b, 2)))
    al = .18 * (1 + math.sin(lt * 9)) * ss(u * 3)
    s += f'<rect width="1080" height="1920" fill="#ff2a1a" opacity="{al:.2f}"/>'
    return doc(cam(s, 1.04, 5 * math.sin(lt * 23) * ss(u), 0), BG)


def fire_static():
    s = sky_ocean(700)
    s += '<path d="M520 700 C560 640 640 600 740 590 C860 570 960 580 1080 640 L1080 700 Z" fill="#3a4a44"/>'
    s += '<path d="M700 650 q30 -30 60 0 M760 640 q30 -34 64 0 M820 630 q30 -34 64 0" stroke="#2a3630" stroke-width="5" fill="none" opacity=".8"/>'
    s += '<path d="M870 560 C900 520 980 510 1040 540 C1090 560 1100 600 1080 624 C1020 640 940 640 880 610 Z" fill="#46564e"/><path d="M1000 612 Q1060 626 1084 612" stroke="#1e2a24" stroke-width="5" fill="none"/>'
    s += '<circle cx="990" cy="566" r="12" fill="#e0d890"/><circle cx="992" cy="566" r="5" fill="#1a1a14"/><path d="M960 548 Q990 534 1020 548" stroke="#2a3630" stroke-width="7" fill="none"/>'
    s += '<path d="M600 700 L1080 700" stroke="#6dff9a" stroke-width="8" opacity=".9"/>'
    return s


def s_fire(t, u, b):
    lt = t - b[1]
    s = cached("fi", fire_static)
    fl = 1 + .15 * math.sin(lt * 13) + .1 * math.sin(lt * 7.3)
    a = ap(t, ck(b, 2) - .3, .6)
    s += f'<defs><radialGradient id="fg8"><stop offset="0" stop-color="#ffd27a" stop-opacity=".95"/><stop offset=".4" stop-color="#ff8a2a" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient></defs>'
    s += f'<g opacity="{.15 + .85 * a:.2f}"><circle cx="800" cy="650" r="{170 * fl:.0f}" fill="url(#fg8)"/><path d="M786 690 C776 650 {796 + 6 * math.sin(lt * 11):.0f} 636 {800 + 4 * math.sin(lt * 9):.0f} {612 - 14 * (fl - 1) * 4:.0f} C810 636 830 650 818 690 Z" fill="#ffe08a"/></g>'
    s += cached("fi_hex", lambda: hexes(hy=700, hcam=6.0, zmin=2.4, zmax=30, R=2.4, seed=5))
    s += f'<g transform="translate({-40 * u:.0f} 0)">{hero_back(310, 1130, 1.5)}</g>'
    return doc(cam(s, 1.0 + .35 * ss(u), -160 * ss(u), 200 * ss(u)), BG)


SC = {"hook": s_hook, "miron": s_miron, "scale": s_scale, "ocean": s_ocean, "dive": s_dive, "bell": s_bell, "well": s_well,
      "rules": s_rules, "father": s_father, "inside": s_inside, "empty": s_empty, "early": s_early, "fire": s_fire}


def frame(t):
    return assemble(t, TL, SC, title="ГОРОД НА СПИНЕ ЧЕРЕПАХИ")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "cherepaha-1.mp4"), os.path.join(HERE, "vframes"))
