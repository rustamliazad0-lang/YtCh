#!/usr/bin/env python3
"""«Под крылом Дракона», серия 1: анимация. Голоса пока нет, тайминг по слогам.
python3 video.py --tl | --frames 0.5,3,10 | (без аргументов: полный рендер)"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "hero"))
from frames import feather, roof, skyline, sil, BG
from story_common import *
from story_video import timeline, chunk_i, ss, cam, assemble, main
HERE = os.path.dirname(os.path.abspath(__file__))

BEATS = [
    ("hook", "Упало перо. / *Третье* за шестьсот лет.", {"hud": "СЕГОДНЯ НОЧЬЮ"}),
    ("emil", "Меня зовут *Эмиль*, / мне пятнадцать. / Я живу под крылом *Дракона*.", {}),
    ("wing", "Оно закрывает небо / *шестьсот лет*. / Размах / *тридцать шесть километров*.", {}),
    ("scheme", "Свет идёт к нам / только по *шву*, / где крылья смыкаются.", {"hud": "РАЗРЕЗ"}),
    ("street", "Каждый полдень / по долине идёт *Белая Полоса* / шириной триста метров. / Три минуты на ней, / и *ожог*.", {"hud": ("ПОЛДЕНЬ", "БЕЛАЯ ПОЛОСА", "#e8a838")}),
    ("cellar", "Полоса идёт *двадцать пять минут*. / Мы сидим в подвалах / и ждём.", {"hud": "ПОДВАЛ"}),
    ("amber", "Всё остальное время / у нас *янтарный сумрак*. / Перья просвечивают, / как мёд.", {}),
    ("room", "Нас три тысячи. / В каждом доме есть / *комната без окон*, / на случай, / если над крышей / откроется щель.", {"hud": "КОМНАТА БЕЗ ОКОН"}),
    ("rules", "Три правила / знают даже дети. / Белая Полоса: / *в подвал*. / Не смотри вверх: / *щели слепят*. / И упавшее перо / *не трогай*. / Оно принадлежит Дракону.", {"hud": "ЗАКОНЫ ГОРОДА"}),
    ("mama", "Моя мама, *Рада*, / мерщица. / *Девять лет* / она каждое утро / измеряет шов линейкой / и записывает в тетрадь.", {"hud": ("УТРО", "МАМА РАДА", "#e8a838")}),
    ("nobody", "Тетрадь никто не читает: / что может измениться / *за ночь*?", {}),
    ("fall", "Сегодня ночью / упало перо / *размером с улицу*.", {"hud": "НОЧЬ"}),
    ("end", "Мама вышла на крышу / с линейкой. / И вернулась, / *не записав* / *ни одной цифры*.", {"hud": "УТРО"}),
]
TL, TOTAL = timeline(BEATS)
C = {}


def cached(k, fn):
    if k not in C:
        C[k] = fn()
    return C[k]


def ap(t, t0, d=.35):
    return ss((t - t0) / d)


def ck(b, i):   # время начала куска i
    return b[4][min(i, len(b[4]) - 1)][0]


def motes(t, n, seed, x0=0, x1=1080, y0=0, y1=1500, col="#fff4d0", sp=30):
    r = random.Random(seed); o = ""
    for k in range(n):
        x = r.uniform(x0, x1) + 30 * math.sin(t * .7 + k); y = (r.uniform(y0, y1) - t * sp * r.uniform(.4, 1.2)) % (y1 - y0) + y0
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2, 5):.1f}" fill="{col}" opacity="{r.uniform(.3, .8) * (.6 + .4 * math.sin(t * 2 + k)):.2f}"/>'
    return o


def city_bg():
    return (roof(900, 3) + '<rect y="880" width="1080" height="1040" fill="#2a1522"/>'
            + skyline(1010, 5, col="#6a3a34", hmin=90, hmax=170, op=.8) + skyline(1130, 6, col="#3e2028", hmin=110, hmax=230)
            + skyline(1260, 7, col="#22101a", hmin=60, hmax=140, win=False))


# ---------- сцены ----------
def s_hook(t, u, b):
    lt = t - b[1]
    s = cached("city", city_bg)
    for k, x in enumerate((180, 300, 780, 880)):
        s += sil(x, 1420 + (k % 2) * 30, 1.5 + (k % 2) * .2, look=1)
    e = 1 - (1 - min(1, lt / 2.2)) ** 3
    fy = -620 + 820 * e; fx = 560 + 70 * math.sin(lt * 2.4) * (1 - e * .7); rot = 18 + 12 * e + 6 * math.sin(lt * 2.4)
    s += f'<g filter="url(#b14)" opacity=".6">{feather(fx - 60, fy - 140, 980, 330, rot + 4, op=.5, rim=False)}</g>'
    s += feather(fx, fy, 980, 330, rot, op=.86)
    s += motes(t, 34, 1, y0=100, y1=1300, sp=-40)
    s = cam(s, 1.06 - .04 * u, 0, 10 * math.sin(lt * 1.3))
    if lt < .35:   # вспышка в шве на 0.0 с
        s += f'<rect width="1080" height="1920" fill="#fffbe8" opacity="{.8 * (1 - lt / .35):.2f}"/>'
    return doc(s, BG)


def s_emil(t, u, b):
    lt = t - b[1]
    s = cached("emil_roof", lambda: roof(820, 4))
    s += f'<g transform="translate({-25 * u:.1f} 0)">' + cached("emil_sky", lambda: skyline(1020, 8, col="#6a3a34", hmin=110, hmax=200, op=.75) + skyline(1170, 9, col="#4a2630", hmin=80, hmax=180)) + '</g>'
    s += '<rect y="1060" width="1080" height="860" fill="#2a1522"/><path d="M-20 1280 L1100 1280 L1100 1920 L-20 1920 Z" fill="#3a1e26"/><path d="M-20 1280 L1100 1280" stroke="#ffcf8a" stroke-width="3" opacity=".7"/>'
    s += f'<path d="M540 820 L{500 + 10 * math.sin(lt * 3):.0f} 1000 L{580 + 10 * math.sin(lt * 3):.0f} 1000 Z" fill="#fff6d8" opacity="{.55 + .2 * math.sin(lt * 5):.2f}"/>'
    s += motes(t, 24, 2, y0=200, y1=1200)
    s += f'<g transform="translate({60 * u:.1f} {-6 * math.sin(lt * 1.8):.1f})">{hero_back(330, 1010, 1.6)}</g>'
    return doc(cam(s, 1.0 + .1 * u, -40 * u, 30 * u), BG)


def s_wing(t, u, b):
    lt = t - b[1]
    s = cached("wing", lambda: roof(1920, 7))
    s += motes(t, 40, 3, y1=1920, sp=20)
    s = cam(s, 1.22 - .12 * u, 0, 160 - 320 * ss(u))
    a1 = ap(t, ck(b, 1)); a2 = ap(t, ck(b, 3))
    s += f'<rect y="560" width="1080" height="560" fill="#1a0a10" opacity="{.45 * max(a1, a2):.2f}"/>'
    s += (f'<g opacity="{a1:.2f}" transform="translate(540 760) scale({.7 + .3 * a1:.2f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="200" fill="#ffd596" style="paint-order:stroke" stroke="#2a1020" stroke-width="16">600</text>'
          f'<text x="0" y="80" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="70" fill="#fff" letter-spacing="10">ЛЕТ БЕЗ НЕБА</text></g>')
    if a2 > 0:
        w = 460 * a2
        s += (f'<g opacity="{a2:.2f}"><path d="M{540 - w:.0f} 1000 L{540 + w:.0f} 1000 M{540 - w:.0f} 970 L{540 - w:.0f} 1030 M{540 + w:.0f} 970 L{540 + w:.0f} 1030" stroke="#ffcf4a" stroke-width="8"/>'
              f'<text x="540" y="975" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="72" fill="#ffcf4a" style="paint-order:stroke" stroke="#2a1020" stroke-width="10">36 КМ РАЗМАХ</text></g>')
    return doc(s, BG)


def s_scheme(t, u, b):
    lt = t - b[1]
    s = '<rect width="1080" height="1920" fill="#1a1626"/>' + stars(60, 3, 0, 300, .5)
    s += f'<text x="540" y="210" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8" opacity="{ap(t, b[1], .3):.2f}">КАК УСТРОЕН ГОРОД</text>'
    w = ss(lt / .7)
    lw = "M540 330 C330 320 150 420 40 700 L120 700 C220 520 380 440 520 420 Z"
    rw = "M540 330 C750 320 930 420 1040 700 L960 700 C860 520 700 440 560 420 Z"
    for d, sg in ((lw, -1), (rw, 1)):
        s += f'<g transform="translate({sg * 500 * (1 - w):.0f} 0)"><path d="{d}" fill="#e48a3a" stroke="#ffd596" stroke-width="4"/>'
        for k in range(10):
            tt = k / 9
            s += f'<path d="M{540 + sg * 480 * tt:.0f} {330 + 340 * tt * tt:.0f} l{sg * 26} 36" stroke="#a8501e" stroke-width="4" opacity=".7"/>'
        s += '</g>'
    s += '<path d="M40 1110 L1040 1110 L1040 1330 L40 1330 Z" fill="#4a2a2a"/>'
    r = random.Random(11)
    for k in range(16):
        x = 70 + k * 60; h = r.uniform(40, 90)
        s += f'<rect x="{x}" y="{1110 - h:.0f}" width="44" height="{h:.0f}" fill="#7a4a3e"/>'
    for k in range(7):
        x = 90 + k * 140
        s += f'<rect x="{x}" y="1190" width="100" height="100" rx="10" fill="#2a1522"/>' + "".join(f'<circle cx="{x + c}" cy="1250" r="10" fill="#ffcf8a"/>' for c in (30, 56, 80))
    g = ss((t - ck(b, 1)) / .8)   # луч растёт вниз
    if g > 0:
        yb = 424 + 686 * g; xh = 18 + 132 * g
        s += '<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe8" stop-opacity=".98"/><stop offset="1" stop-color="#fff0c0" stop-opacity=".55"/></linearGradient></defs>'
        s += f'<path d="M522 424 L558 424 L{540 + xh:.0f} {yb:.0f} L{540 - xh:.0f} {yb:.0f} Z" fill="url(#bm)" opacity="{.85 + .15 * math.sin(lt * 6):.2f}"/>'
    def lab(x, y, tx, x2, y2, a, col="#ffcf4a", size=46):
        return (f'<g opacity="{a:.2f}"><path d="M{x2} {y2} L{x} {y}" stroke="{col}" stroke-width="4" fill="none"/><circle cx="{x2}" cy="{y2}" r="9" fill="{col}"/>'
                f'<text x="{x}" y="{y - 12}" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" style="paint-order:stroke" stroke="#1a1626" stroke-width="8">{tx}</text></g>')
    s += lab(70, 360, "КРЫЛО · 36 км", 200, 500, ap(t, b[1] + .6))
    s += lab(790, 360, "ШОВ", 546, 424, ap(t, ck(b, 1)), "#ffffff", 52)
    a3 = ap(t, ck(b, 1) + .9)
    s += lab(610, 800, "БЕЛАЯ ПОЛОСА", 600, 860, a3, "#ffffff", 40)
    s += f'<text x="610" y="905" font-family="{FONT}" font-weight="900" font-size="38" fill="#ffffff" opacity="{a3:.2f}" style="paint-order:stroke" stroke="#1a1626" stroke-width="8">300 м · 25 МИН</text>'
    s += f'<text x="540" y="1176" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#ffcf4a" opacity="{ap(t, ck(b, 2)):.2f}">ПОДВАЛЫ</text>'
    return doc(cam(s, 1.0 + .05 * u, 0, -20 * u), BG)


def street_static():
    s = roof(560, 5) + '<rect y="540" width="1080" height="1380" fill="#2a1522"/>'
    s += '<path d="M-200 200 L420 600 L420 830 L-200 1260 Z" fill="#6a3a34"/><path d="M1280 200 L660 600 L660 830 L1280 1260 Z" fill="#552e30"/>'
    s += '<path d="M-200 1260 L420 830 L660 830 L1280 1260 L1280 1920 L-200 1920 Z" fill="#3a1e26"/><path d="M420 600 L660 600 L660 830 L420 830 Z" fill="#8a4a38"/>'
    for side in (-1, 1):
        for k in range(5):
            t0 = .1 + k * .17; t1 = t0 + .09
            xe = -200 if side < 0 else 1280; xv = 420 if side < 0 else 660
            x0 = xe + (xv - xe) * t0; x1 = xe + (xv - xe) * t1
            y0t = 200 + 400 * t0; y0b = 1260 - 430 * t0; y1t = 200 + 400 * t1; y1b = 1260 - 430 * t1
            s += f'<path d="M{x0:.0f} {y0t + (y0b - y0t) * .22:.0f} L{x1:.0f} {y1t + (y1b - y1t) * .22:.0f} L{x1:.0f} {y1t + (y1b - y1t) * .42:.0f} L{x0:.0f} {y0t + (y0b - y0t) * .42:.0f} Z" fill="#ffcf7a" opacity=".85"/>'
    for sg in (-1, 1):
        bx = 150 if sg < 0 else 930
        s += f'<path d="M{bx - 110} 1330 L{bx + 110} 1330 L{bx + 80} 1250 L{bx - 80} 1250 Z" fill="#12080e"/>'
        s += ''.join(f'<path d="M{bx - 100 + k * 8} {1330 - k * 16} L{bx + 100 - k * 8} {1330 - k * 16}" stroke="#4a2a30" stroke-width="5"/>' for k in range(5))
    return s


def s_street(t, u, b):
    lt = t - b[1]
    s = cached("street", street_static)
    q = .15 + 1.05 * ss(u * 1.1)   # полоса идёт к камере
    def X(y):
        k = (y - 830) / 430; return 420 - 620 * k, 660 + 620 * k
    y1 = 830 + 430 * q; y0 = 830 + 430 * q * .72
    (a0, b0), (a1, b1) = X(y0), X(y1)
    band = f"M{a0:.0f} {y0:.0f} L{b0:.0f} {y0:.0f} L{b1:.0f} {y1:.0f} L{a1:.0f} {y1:.0f} Z"
    s += f'<g filter="url(#b14)"><path d="{band}" fill="#fff8e0" opacity=".9"/></g><path d="{band}" fill="#fffbe8"/>'
    s += f'<path d="M{a0:.0f} {y0:.0f} L{a1:.0f} {y1:.0f} M{b0:.0f} {y0:.0f} L{b1:.0f} {y1:.0f}" stroke="#fff" stroke-width="6" opacity=".9"/>'
    # люди бегут к спускам в подвал
    for k, (x0_, y0_, sc0, tx, ty, d0) in enumerate(((220, 1010, .9, 150, 1300, 0), (420, 880, .5, 150, 1300, .3), (700, 870, .5, 930, 1300, .1),
                                                    (840, 1010, .9, 930, 1300, .5), (560, 820, .35, 930, 1300, .2), (500, 1180, 1.25, 150, 1320, .0))):
        p = ss((u - d0) / .7)
        if p >= .98:
            continue
        x = x0_ + (tx - x0_) * p; y = y0_ + (ty - y0_) * p; sc = sc0 + (1.3 - sc0) * p * .6
        rn = (1 if tx > x0_ else -1) * (.7 + .5 * math.sin(lt * 14 + k))
        s += sil(x, y, sc, run=rn)
    s = cam(s, 1.04 + .06 * u, 4 * math.sin(lt * 21) * ss(u), 0)
    return doc(s, BG)


def s_cellar(t, u, b):
    lt = t - b[1]
    s = cached("cellar", lambda: '<rect width="1080" height="1920" fill="#1a0c12"/>' + "".join(
        f'<rect x="{c * 170 - (r_ % 2) * 85}" y="{r_ * 110}" width="166" height="106" fill="#4a2a2a" opacity=".45" stroke="#120608" stroke-width="3"/>' for r_ in range(18) for c in range(8)))
    gx = -300 + 1700 * u   # свет проходит над решёткой
    s += f'<rect x="240" y="120" width="600" height="110" fill="#0a0408"/>'
    s += f'<defs><clipPath id="gc"><rect x="250" y="130" width="580" height="90"/></clipPath></defs><g clip-path="url(#gc)"><rect x="{gx - 160:.0f}" y="130" width="320" height="90" fill="#fffbe8"/></g>'
    for k in range(13):
        s += f'<rect x="{250 + k * 46}" y="130" width="12" height="90" fill="#2a2a30"/>'
    if 250 < gx < 830:
        s += f'<path d="M{gx - 120:.0f} 220 L{gx + 120:.0f} 220 L{gx + 330:.0f} 1300 L{gx - 330:.0f} 1300 Z" fill="#fff0c0" opacity=".16"/>'
    s += motes(t, 30, 5, 200, 900, 220, 1300, "#ffe8b0", 12)
    s += '<path d="M-20 1300 L1100 1300 L1100 1920 L-20 1920 Z" fill="#120608"/>'
    for k, (x, sc) in enumerate(((200, 1.3), (360, 1.0), (720, 1.15), (880, .9))):   # семья сидит
        s += f'<g transform="translate({x} 1300) scale({sc})"><circle cx="0" cy="-200" r="36" fill="#06020a"/><path d="M-70 0 C-70 -130 -40 -160 0 -160 C40 -160 70 -130 70 0 Z" fill="#06020a"/></g>'
    rem = max(0, 25 * 60 * (1 - u)); m, sec = int(rem // 60), int(rem % 60)
    s += f'<text x="540" y="760" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="210" fill="#ffd596" style="paint-order:stroke" stroke="#0a0408" stroke-width="16">{m:02d}:{sec:02d}</text>'
    return doc(cam(s, 1.0 + .06 * u), BG)


def s_amber(t, u, b):
    lt = t - b[1]
    s = cached("amber_roof", lambda: roof(900, 8))
    s += f'<g opacity="{.25 + .15 * math.sin(lt * 1.5):.2f}"><rect width="1080" height="900" fill="#ffd27a"/></g>'
    s += '<rect y="880" width="1080" height="1040" fill="#2a1522"/>'
    for lay, (y, sd, col, h0, h1, sp, win) in enumerate(((1010, 21, "#6a3a34", 90, 170, 30, True), (1130, 23, "#3e2028", 110, 230, 80, True), (1260, 25, "#22101a", 60, 140, 150, False))):
        dx = -sp * u
        s += f'<g transform="translate({dx:.1f} 0)">' + cached(f"am{lay}", lambda: skyline(y, sd, col=col, hmin=h0, hmax=h1, win=win) + f'<g transform="translate(1080 0)">{skyline(y, sd + 1, col=col, hmin=h0, hmax=h1, win=win)}</g>') + '</g>'
    s += motes(t, 50, 6, y0=100, y1=1300, col="#ffe4a0", sp=15)
    return doc(cam(s, 1.08, 30 - 60 * u, 0), BG)


def s_room(t, u, b):
    lt = t - b[1]
    s = cached("room", lambda: '<defs><radialGradient id="lg5" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#ffcf7a"/><stop offset=".45" stop-color="#b8602e"/><stop offset="1" stop-color="#2a1218"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#lg5)"/>' + "".join(
        f'<rect x="{c * 170 - (r_ % 2) * 85}" y="{r_ * 110}" width="166" height="106" fill="#7a4838" opacity=".35" stroke="#2a1218" stroke-width="3"/>' for r_ in range(11) for c in range(8)))
    # заслонка
    s += '<rect x="130" y="380" width="360" height="680" rx="14" fill="#3a3a44"/><rect x="150" y="400" width="320" height="640" rx="8" fill="#52525e"/>'
    s += "".join(f'<line x1="150" y1="{480 + k * 140}" x2="470" y2="{480 + k * 140}" stroke="#2a2a34" stroke-width="6"/>' for k in range(4))
    s += "".join(f'<circle cx="{180 + k * 70}" cy="{420 + m * 600}" r="9" fill="#8a8a96"/>' for k in range(5) for m in range(2))
    s += '<rect x="260" y="720" width="100" height="26" rx="8" fill="#ffcf4a"/>'
    s += f'<text x="310" y="340" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#ffe0a8" opacity="{ap(t, ck(b, 3)):.2f}" style="paint-order:stroke" stroke="#2a1218" stroke-width="8">НА СЛУЧАЙ ЩЕЛИ</text>'
    # полка с тетрадями
    s += '<rect x="640" y="780" width="380" height="16" fill="#5a3226"/>'
    s += "".join(f'<rect x="{660 + k * 40}" y="{660 - (k % 3) * 6}" width="30" height="120" rx="3" fill="{"#e8d8a8" if k % 2 else "#d8c898"}" stroke="#7a5a3a" stroke-width="2"/>' for k in range(9))
    # лампа качается
    a = math.radians(10 * math.sin(lt * 1.7)); lx = 760 + 260 * math.sin(a); ly = 300 * math.cos(a) + 0
    s += f'<line x1="760" y1="0" x2="{lx:.0f}" y2="{ly - 40:.0f}" stroke="#2a1218" stroke-width="5"/><circle cx="{lx:.0f}" cy="{ly:.0f}" r="210" fill="#ffd27a" opacity=".28" filter="url(#b14)"/><circle cx="{lx:.0f}" cy="{ly:.0f}" r="46" fill="#fff0c0"/>'
    s += f'<rect width="1080" height="1920" fill="#2a1218" opacity="{.12 + .1 * math.sin(lt * 1.7 + 1):.2f}"/>'
    s += '<path d="M-20 1160 L1100 1160 L1100 1920 L-20 1920 Z" fill="#3a1e22"/><path d="M-20 1160 L1100 1160" stroke="#ffcf8a" stroke-width="3" opacity=".5"/>'
    for k, (x, y, sc) in enumerate(((190, 1430, .75), (540, 1450, .8), (890, 1430, .72))):
        br = 1 + .05 * math.sin(lt * 1.3 + k * 2)
        s += f'<ellipse cx="{x}" cy="{y + 70}" rx="{210 * sc:.0f}" ry="{34 * sc:.0f}" fill="#1a0a10" opacity=".6"/><rect x="{x - 190 * sc:.0f}" y="{y - 20:.0f}" width="{380 * sc:.0f}" height="{70 * sc:.0f}" rx="30" fill="#6a4a5a"/>'
        s += f'<g transform="translate({x} {y - 14}) scale(1 {br:.3f}) translate({-x} {-(y - 14)})"><path d="M{x - 130 * sc:.0f} {y - 14:.0f} C{x - 100 * sc:.0f} {y - 110 * sc:.0f} {x + 90 * sc:.0f} {y - 110 * sc:.0f} {x + 150 * sc:.0f} {y - 10:.0f} Z" fill="#c8704a"/></g>'
        s += f'<circle cx="{x - 160 * sc:.0f}" cy="{y - 22 * sc:.0f}" r="{34 * sc:.0f}" fill="{SK}"/><path d="M{x - 190 * sc:.0f} {y - 36 * sc:.0f} C{x - 180 * sc:.0f} {y - 74 * sc:.0f} {x - 130 * sc:.0f} {y - 66 * sc:.0f} {x - 126 * sc:.0f} {y - 30 * sc:.0f} Z" fill="{HR}"/>'
    return doc(cam(s, 1.12 - .1 * u, 40 - 80 * u, 0), BG)


def s_rules(t, u, b):
    s = cached("rules_bg", lambda: '<rect width="1080" height="1920" fill="#4a3a38"/>' + "".join(
        f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 140 - 40}" width="186" height="136" fill="#5e4a46" stroke="#2a1c1c" stroke-width="4"/>' for r_ in range(15) for c in range(7)))
    s += f'<text x="540" y="240" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="104" fill="#ffd596" style="paint-order:stroke" stroke="#1c1010" stroke-width="12">ТРИ ПРАВИЛА</text>'
    items = (("1", "БЕЛАЯ ПОЛОСА", "В ПОДВАЛ"), ("2", "НЕ СМОТРИ", "ВВЕРХ"), ("3", "ПЕРО", "НЕ ТРОГАЙ"))
    icons = ('<path d="M290 400 L340 400 L370 560 L260 560 Z" fill="#fffbe8"/><path d="M270 580 L360 580 L360 600 L270 600 Z M290 600 L360 600 L360 620 L290 620 Z" fill="#ffcf8a"/>',
             '<path d="M240 740 Q320 670 400 740 Q320 810 240 740 Z" fill="#fff"/><circle cx="320" cy="740" r="24" fill="#2a1c1c"/><line x1="236" y1="690" x2="404" y2="800" stroke="#e8443a" stroke-width="14"/>',
             cached("rfe", lambda: feather(330, 1000, 190, 70, 20, op=1, rim=False)) + '<circle cx="330" cy="1090" r="88" fill="none" stroke="#e8443a" stroke-width="14"/><line x1="270" y1="1030" x2="392" y2="1150" stroke="#e8443a" stroke-width="14"/>')
    for i, (n, a, bb) in enumerate(items):
        p = ss((t - ck(b, 2 + 2 * i)) / .4)
        if p <= 0:
            continue
        y = 360 + i * 330
        s += f'<g transform="translate({900 * (1 - p):.0f} 0)" opacity="{p:.2f}"><rect x="60" y="{y}" width="960" height="270" rx="26" fill="#2a1c1c" stroke="#ffd596" stroke-width="5"/>'
        s += f'<text x="140" y="{y + 190}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="190" fill="#ffcf4a">{n}</text>'
        s += f'<text x="700" y="{y + 120}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="74" fill="#fff">{a}</text>'
        s += f'<text x="700" y="{y + 212}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="78" fill="#ffcf4a">{bb}</text>{icons[i]}</g>'
    return doc(cam(s, 1.0 + .03 * u), BG)


def s_mama(t, u, b):
    lt = t - b[1]
    s = cached("mama_bg", lambda: '<defs><linearGradient id="bg7" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6b05a"/><stop offset="1" stop-color="#8a3a2a"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg7)"/>'
               + "".join(f'<g filter="url(#b14)">{feather(540 + sd * 190 + random.Random(k * 3 + sd).uniform(-40, 40), 20 + k * 150, 520, 260, sd * 8, op=.9, c1="#ffbe6a", c2="#a8501e", rim=False)}</g>' for sd in (-1, 1) for k in range(9))
               + '<defs><linearGradient id="sl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
               + '<rect x="470" y="0" width="140" height="1400" fill="url(#sl)"/><rect x="528" y="0" width="24" height="1400" fill="#fff"/>')
    p = 1 - (1 - min(1, lt / .9)) ** 3; dx = 700 * (1 - p)
    s += f'<g transform="translate({dx:.0f} {4 * math.sin(lt * 2):.1f})"><g transform="translate(540 700) rotate(90)">{ruler(0, -310, 620)}</g>{sleeve(930, 700, 150, 360, -90)}{grip(870, 700, .95, -90)}</g>'
    n = min(6, int(max(0, lt - 1.0) / max(.3, (b[2] - b[1] - 1.2) / 6)) + 1) if lt > 1.0 else 0
    s += '<g transform="translate(540 1180) rotate(-4)"><rect x="-300" y="-140" width="600" height="260" rx="10" fill="#efe0b0" stroke="#7a5a3a" stroke-width="4"/>'
    for k in range(6):
        s += f'<line x1="-170" y1="{-104 + k * 34}" x2="260" y2="{-104 + k * 34}" stroke="#c8b888" stroke-width="2"/>'
        if k < n:
            s += f'<text x="-250" y="{-96 + k * 34}" font-family="{FONT}" font-weight="700" font-size="28" fill="#4a3220">1 мм</text>'
    py = -104 + max(0, n - 1) * 34
    s += f'<path d="M{-180 + 30 * math.sin(lt * 9):.0f} {py - 60} L{-130 + 30 * math.sin(lt * 9):.0f} {py + 10} L{-116 + 30 * math.sin(lt * 9):.0f} {py} L{-166 + 30 * math.sin(lt * 9):.0f} {py - 70} Z" fill="#c8a040"/></g>'
    return doc(cam(s, 1.04 - .04 * u, 0, 0), BG)


def s_nobody(t, u, b):
    lt = t - b[1]
    s = '<defs><radialGradient id="nb" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#8a5038"/><stop offset="1" stop-color="#1a0a10"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#nb)"/>'
    r = random.Random(4)
    for k in range(9):   # стопка тетрадей, сверху вниз годы
        y = 1180 - k * 70; w = 560 + r.uniform(-20, 20); x = 540 - w / 2 + r.uniform(-24, 24)
        s += f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="62" rx="6" fill="{"#e8d8a8" if k % 2 else "#d8c898"}" stroke="#7a5a3a" stroke-width="3"/>'
        s += f'<text x="{x + 30:.0f}" y="{y + 42}" font-family="{FONT}" font-weight="800" font-size="30" fill="#5a3a22">ГОД {9 - k}</text>'
    s += '<rect x="220" y="1242" width="640" height="20" fill="#3a1e14"/>'
    s += '<rect x="260" y="560" width="560" height="60" rx="10" fill="#c8b888" opacity=".25"/>'   # пыль на верхней
    s += motes(t, 40, 9, 200, 880, 300, 1250, "#e8d0a8", 10)
    s += f'<path d="M780 400 Q840 300 900 380" stroke="#d8c8b8" stroke-width="2" fill="none" opacity=".5"/>'
    return doc(cam(s, 1.0 + .18 * ss(u), 0, -60 * ss(u)), BG)


def square_bg():
    return (roof(640, 6) + '<rect y="620" width="1080" height="1300" fill="#2a1522"/>' + skyline(900, 12, col="#6a3a34", hmin=120, hmax=220, op=.8) + skyline(1040, 13, col="#3e2028", hmin=100, hmax=190)
            + '<ellipse cx="540" cy="1290" rx="520" ry="130" fill="#3a2028"/><ellipse cx="540" cy="1280" rx="470" ry="104" fill="#4a2a30"/>'
            + '<rect x="780" y="720" width="190" height="260" fill="#2a1420"/>')


def s_fall(t, u, b):
    lt = t - b[1]; land = ck(b, 1) - b[1] + .6
    s = cached("square", square_bg)
    p = min(1, lt / land); e = p * p
    fx = 170 + 300 * (1 - e); fy = -900 + 2105 * e; rot = -78 + 50 * (1 - e) + 8 * math.sin(lt * 3) * (1 - p)
    s += f'<g filter="url(#b3)">{feather(fx + 10, fy + 15, 760, 230, rot, op=.75, rim=False)}</g>' + feather(fx, fy, 760, 230, rot, op=.92)
    dt = lt - land; shake = 0
    if dt > 0:
        k = min(1, dt / 1.2); shake = 18 * math.exp(-dt * 5) * math.sin(dt * 60)
        s += f'<ellipse cx="540" cy="1290" rx="{300 + 500 * k:.0f}" ry="{90 + 150 * k:.0f}" fill="none" stroke="#f0d8b0" stroke-width="{14 * (1 - k) + 2:.0f}" opacity="{.8 * (1 - k):.2f}"/>'
        rr = random.Random(2)
        for j in range(40):
            a = rr.uniform(math.pi, 2 * math.pi); d = rr.uniform(100, 600) * k
            s += f'<circle cx="{300 + math.cos(a) * d:.0f}" cy="{1260 + math.sin(a) * d * .4 - 120 * k:.0f}" r="{rr.uniform(4, 12):.0f}" fill="#d8b890" opacity="{.7 * (1 - k):.2f}"/>'
    r = random.Random(3)
    for k in range(14):
        a = math.pi * (0.04 + .92 * k / 13); x = 540 + 480 * math.cos(a) * (1 if k % 2 else -1) * .98; y = 1290 + 120 * math.sin(a) + (0 if k % 2 else 40)
        back = 40 * ss(dt / .6) if dt > 0 else 0
        s += sil(x + (back if x > 540 else -back), y + 90, 1.0 + (y - 1200) / 600, col="#1a0d14", run=(1 if x > 540 else -1) * (.3 if dt > 0 else 0))
    return doc(cam(s, 1.0 + .05 * u, shake, shake * .5), BG)


def s_end(t, u, b):
    lt = t - b[1]; t2 = ck(b, 2)
    if t < t2:   # мама на крыше вдали
        s = cached("square2", square_bg) + cached("endfe", lambda: feather(170, 1205, 760, 230, -78, op=.9))
        s += sil(870, 724, .9, col="#12080e") + f'<line x1="900" y1="{580 + 6 * math.sin(lt * 2):.0f}" x2="900" y2="650" stroke="#e8d8a8" stroke-width="5"/>'
        k = (t - b[1]) / (t2 - b[1])
        return doc(cam(s, 1.0 + 1.1 * ss(k), -330 * ss(k), 260 * ss(k), cx=540, cy=960), BG)
    s = '<rect width="1080" height="1920" fill="#2a1218"/>'
    s += '<g transform="translate(540 900) rotate(-3)"><rect x="-420" y="-360" width="840" height="720" rx="14" fill="#efe0b0" stroke="#7a5a3a" stroke-width="5"/>'
    for k in range(8):
        s += f'<line x1="-360" y1="{-280 + k * 70}" x2="380" y2="{-280 + k * 70}" stroke="#c8b888" stroke-width="3"/>'
        if k < 6:
            s += f'<text x="-350" y="{-292 + k * 70}" font-family="{FONT}" font-weight="700" font-size="48" fill="#4a3220">1 мм</text>'
    s += '<rect x="-360" y="150" width="280" height="56" fill="none" stroke="#b8402a" stroke-width="6" stroke-dasharray="16 12"/>'
    j = 3 * math.sin(lt * 37) + 2 * math.sin(lt * 23)
    s += f'<g transform="translate({-120 + j:.1f} {80 + j * .6:.1f}) rotate(35)"><rect x="-16" y="-300" width="32" height="300" fill="#c8a040"/><path d="M-16 0 L16 0 L0 40 Z" fill="#e8c890"/><path d="M-5 28 L5 28 L0 40 Z" fill="#2a2a2a"/></g></g>'
    return doc(cam(s, 1.0 + .12 * ss((t - t2) / 3), 40 * ss((t - t2) / 3), -60 * ss((t - t2) / 3)), BG)


SC = {"hook": s_hook, "emil": s_emil, "wing": s_wing, "scheme": s_scheme, "street": s_street, "cellar": s_cellar, "amber": s_amber,
      "room": s_room, "rules": s_rules, "mama": s_mama, "nobody": s_nobody, "fall": s_fall, "end": s_end}


def frame(t):
    return assemble(t, TL, SC, title="ПОД КРЫЛОМ ДРАКОНА")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "drakon-1.mp4"), os.path.join(HERE, "vframes"))
