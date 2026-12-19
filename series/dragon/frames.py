#!/usr/bin/env python3
"""«Под крылом Дракона», серия 1: 8 ключевых кадров на утверждение -> out/*.png"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero"))
from story_common import *

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); files = []
AMB1, AMB2, AMB3 = "#ffd596", "#f0a04a", "#c8602a"
BG = blur("b6", 6) + blur("b14", 14) + blur("b3", 3)


def feather(x, y, L, W, rot, op=.6, c1=AMB1, c2="#e2812f", rim=True, quill="#a8501e"):
    g = uid("f")
    d = f"M0 0 C{W * .55:.0f} {L * .18:.0f} {W * .6:.0f} {L * .7:.0f} 0 {L:.0f} C{-W * .6:.0f} {L * .7:.0f} {-W * .55:.0f} {L * .18:.0f} 0 0 Z"
    o = (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f})" opacity="{op}"><defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
         f'<path d="{d}" fill="url(#{g})"/>')
    for k in range(1, 8):   # бородки
        t = k / 8; yy = L * t; ww = W * .5 * math.sin(math.pi * (.15 + .8 * t)) 
        o += f'<path d="M0 {yy:.0f} L{ww:.0f} {yy + L * .07:.0f} M0 {yy:.0f} L{-ww:.0f} {yy + L * .07:.0f}" stroke="{quill}" stroke-width="{max(1, W * .012):.1f}" opacity=".35"/>'
    o += f'<line x1="0" y1="0" x2="0" y2="{L:.0f}" stroke="{quill}" stroke-width="{max(2, W * .03):.1f}" opacity=".6"/>'
    if rim:
        o += f'<path d="{d}" fill="none" stroke="#fff2d0" stroke-width="{max(1.5, W * .012):.1f}" opacity=".7"/>'
    return o + '</g>'


def roof(h=760, seed=3, seam=True):
    r = random.Random(seed); g = uid("rg"); o = ""
    d = f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a8501e"/><stop offset=".55" stop-color="#e48a3a"/><stop offset="1" stop-color="#ffc878"/></linearGradient>'
    o += f'<defs>{d}</defs><rect width="1080" height="{h}" fill="url(#{g})"/>'
    rows = 7
    for j in range(rows):
        y = -60 + j * (h / rows) * 1.0; sc = .5 + .1 * j; step = 150 * sc; off = (j % 2) * step / 2; x = -step + off
        while x < 1220:
            rot = (x - 540) / 540 * 16 + r.uniform(-3, 3)
            o += feather(x, y, 330 * sc, 190 * sc, rot, op=.5 + .03 * j, rim=False)
            x += step
    if seam:   # шов: яркая линия посередине, свет сквозь щель
        s = uid("sm")
        o += (f'<defs><linearGradient id="{s}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
              f'<rect x="500" y="0" width="80" height="{h}" fill="url(#{s})"/><rect x="535" y="0" width="10" height="{h}" fill="#fff"/>')
    o += f'<rect width="1080" height="{h}" fill="#2a1020" opacity=".12"/>'
    return o


def skyline(y, seed, n=14, col="#4a2a2a", hmin=80, hmax=240, win=True, op=1.0):
    r = random.Random(seed); o = f'<g opacity="{op}">'; x = -20
    while x < 1100:
        w = r.uniform(70, 150); h = r.uniform(hmin, hmax)
        o += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h + 400:.0f}" fill="{col}"/>'
        if win:
            for k in range(int(h // 40)):
                for m in range(int(w // 36)):
                    if r.random() < .4:
                        o += f'<rect x="{x + 10 + m * 34:.0f}" y="{y - h + 14 + k * 38:.0f}" width="14" height="20" fill="#ffd27a" opacity=".85"/>'
        x += w + r.uniform(0, 14)
    return o + '</g>'


def sil(x, y, s=1.0, col="#1e0f18", look=0, run=0):
    """Силуэт человека: голова, плечи, ноги; ступни в (x, y). run: наклон бега."""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += f'<path d="M{-14 + run * 4} -150 L{14 + run * 4} -150 L{20 + run * 4} -70 L{-20 + run * 4} -70 Z" fill="{col}"/>'
    o += f'<path d="M{-18 + run * 3} -70 L{-6 - run * 6} 0 L{4 - run * 6} 0 L{4} -70 Z M{4} -70 L{14 + run * 8} 0 L{4 + run * 8} 0 L{-2} -70 Z" fill="{col}"/>'
    o += f'<circle cx="{run * 6}" cy="-168" r="17" fill="{col}"/>'
    o += f'<path d="M{-14 + run * 4} -148 L{-34 + run * 8} -110 M{14 + run * 4} -148 L{34 + run * 6} -108" stroke="{col}" stroke-width="9" stroke-linecap="round"/>'
    return o + '</g>'


def f1():
    s = roof(900, 3)
    s += '<rect y="880" width="1080" height="1040" fill="#2a1522"/>'
    s += skyline(1010, 5, col="#6a3a34", hmin=90, hmax=170, op=.8) + skyline(1130, 6, col="#3e2028", hmin=110, hmax=230) + skyline(1260, 7, col="#22101a", hmin=60, hmax=140, win=False)
    s += f'<g filter="url(#b14)">{feather(430, 220, 980, 330, 34, op=.5, rim=False)}</g>'
    s += feather(560, 200, 980, 330, 30, op=.82)
    s += ''.join(f'<circle cx="{random.Random(k).uniform(100, 980):.0f}" cy="{random.Random(k + 40).uniform(120, 940):.0f}" r="{random.Random(k + 7).uniform(2, 5):.1f}" fill="#fff4d0" opacity=".7"/>' for k in range(30))
    for k, x in enumerate((180, 300, 780, 880)):
        s += sil(x, 1420 + (k % 2) * 30, 1.5 + (k % 2) * .2, look=1)
    s += hud("СЕГОДНЯ НОЧЬЮ") + cap("Упало перо. *Третье* за шестьсот лет.", 1520, 78)
    save(files, OUT, "d1_01_hook", doc(s, BG))


def f2():
    s = roof(820, 4)
    s += skyline(1020, 8, col="#6a3a34", hmin=110, hmax=200, op=.75) + skyline(1170, 9, col="#4a2630", hmin=80, hmax=180)
    s += '<rect y="1060" width="1080" height="860" fill="#2a1522"/><path d="M-20 1280 L1100 1280 L1100 1920 L-20 1920 Z" fill="#3a1e26"/>'
    s += '<path d="M-20 1280 L1100 1280" stroke="#ffcf8a" stroke-width="3" opacity=".7"/>'
    s += hero_back(330, 1010, 1.6)
    s += '<path d="M540 820 L520 1000 L560 1000 Z" fill="#fff6d8" opacity=".7"/>'
    s += hud("ДЕНЬ 0") + cap("Меня зовут *Эмиль*. Мне пятнадцать.", 1520, 78)
    save(files, OUT, "d1_02_emil", doc(s, BG))


def f3():
    s = '<rect width="1080" height="1920" fill="#1a1626"/>' + stars(60, 3, 0, 300, .5)
    s += f'<text x="540" y="210" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">КАК УСТРОЕН ГОРОД</text>'
    lw = "M540 330 C330 320 150 420 40 700 L120 700 C220 520 380 440 520 420 Z"
    rw = "M540 330 C750 320 930 420 1040 700 L960 700 C860 520 700 440 560 420 Z"
    for d in (lw, rw):
        s += f'<path d="{d}" fill="#e48a3a" stroke="#ffd596" stroke-width="4"/>'
    for k in range(10):
        t = k / 9
        s += f'<path d="M{540 - 480 * t:.0f} {330 + 340 * t * t:.0f} l{-26} 36 M{540 + 480 * t:.0f} {330 + 340 * t * t:.0f} l26 36" stroke="#a8501e" stroke-width="4" opacity=".7"/>'
    s += '<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe8" stop-opacity=".98"/><stop offset="1" stop-color="#fff0c0" stop-opacity=".55"/></linearGradient></defs>'
    s += '<path d="M522 424 L558 424 L690 1110 L390 1110 Z" fill="url(#bm)"/>'
    s += '<path d="M40 1110 L1040 1110 L1040 1330 L40 1330 Z" fill="#4a2a2a"/>'
    r = random.Random(11)
    for k in range(16):
        x = 70 + k * 60; h = r.uniform(40, 90)
        s += f'<rect x="{x}" y="{1110 - h:.0f}" width="44" height="{h:.0f}" fill="#7a4a3e"/>'
    for k in range(7):
        x = 90 + k * 140
        s += f'<rect x="{x}" y="1190" width="100" height="100" rx="10" fill="#2a1522"/><circle cx="{x + 30}" cy="1250" r="10" fill="#ffcf8a"/><circle cx="{x + 56}" cy="1250" r="10" fill="#ffcf8a"/><circle cx="{x + 80}" cy="1250" r="10" fill="#ffcf8a"/>'
    def lab(x, y, t, x2, y2, anchor="start", col="#ffcf4a", size=46):
        return (f'<path d="M{x2} {y2} L{x} {y}" stroke="{col}" stroke-width="4" fill="none"/><circle cx="{x2}" cy="{y2}" r="9" fill="{col}"/>'
                f'<text x="{x}" y="{y - 12}" text-anchor="{anchor}" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" style="paint-order:stroke" stroke="#1a1626" stroke-width="8">{t}</text>')
    s += lab(70, 360, "КРЫЛО · 36 км", 200, 500, "start", "#ffcf4a")
    s += lab(790, 360, "ШОВ", 546, 424, "start", "#ffffff", 52)
    s += lab(610, 800, "БЕЛАЯ ПОЛОСА", 600, 860, "start", "#ffffff", 40)
    s += f'<text x="610" y="905" font-family="{FONT}" font-weight="900" font-size="38" fill="#ffffff" style="paint-order:stroke" stroke="#1a1626" stroke-width="8">300 м · 25 МИН</text>'
    s += lab(330, 1400, "ПОДВАЛЫ", 400, 1290, "start", "#ffcf4a")
    s += hud("РАЗРЕЗ") + cap("Свет идёт только по *шву*.", 1560, 74)
    save(files, OUT, "d1_03_scheme", doc(s))


def f4():
    s = roof(560, 5)
    s += '<rect y="540" width="1080" height="1380" fill="#2a1522"/>'
    # стены улицы в перспективе
    s += '<path d="M-200 200 L420 600 L420 830 L-200 1260 Z" fill="#6a3a34"/><path d="M1280 200 L660 600 L660 830 L1280 1260 Z" fill="#552e30"/>'
    s += '<path d="M-200 1260 L420 830 L660 830 L1280 1260 L1280 1920 L-200 1920 Z" fill="#3a1e26"/><path d="M420 600 L660 600 L660 830 L420 830 Z" fill="#8a4a38"/>'
    for k in range(6):
        t = k / 6; y1 = 260 + k * 85
        s += f'<path d="M{-200 + 620 * (1 - t) * .0:.0f} {y1}" />'
    for side in (-1, 1):
        for k in range(5):
            xa = 420 - 560 * (1 - k / 5) * .0
            t0 = k / 5; t1 = (k + .55) / 5
            def pt(t, y):
                xe = (-200 if side < 0 else 1280); xv = (420 if side < 0 else 660)
                return xe + (xv - xe) * t
            ya = 420 + (700 - 420) * 0 
        for k in range(5):
            t0 = .1 + k * .17; t1 = t0 + .09
            xe = -200 if side < 0 else 1280; xv = 420 if side < 0 else 660
            x0 = xe + (xv - xe) * t0; x1 = xe + (xv - xe) * t1
            y0t = 200 + (600 - 200) * t0; y0b = 1260 + (830 - 1260) * t0
            y1t = 200 + (600 - 200) * t1; y1b = 1260 + (830 - 1260) * t1
            wy0 = y0t + (y0b - y0t) * .22; wy0b = y0t + (y0b - y0t) * .42; wy1 = y1t + (y1b - y1t) * .22; wy1b = y1t + (y1b - y1t) * .42
            s += f'<path d="M{x0:.0f} {wy0:.0f} L{x1:.0f} {wy1:.0f} L{x1:.0f} {wy1b:.0f} L{x0:.0f} {wy0b:.0f} Z" fill="#ffcf7a" opacity=".85"/>'
    # Белая Полоса поперёк улицы
    s += f'<g filter="url(#b14)"><path d="M247 940 L833 940 L1064 1100 L16 1100 Z" fill="#fff8e0" opacity=".9"/></g><path d="M247 940 L833 940 L1064 1100 L16 1100 Z" fill="#fffbe8"/>'
    s += '<path d="M247 940 L16 1100 M833 940 L1064 1100" stroke="#fff" stroke-width="6" opacity=".9"/>'
    # люди бегут к подвалам: двери в стенах
    for sg in (-1, 1):   # спуски в подвал у стен: тёмный проём и ступени
        bx = 150 if sg < 0 else 930
        s += f'<path d="M{bx - 110} 1330 L{bx + 110} 1330 L{bx + 80} 1250 L{bx - 80} 1250 Z" fill="#12080e"/>'
        s += ''.join(f'<path d="M{bx - 100 + k * 8} {1330 - k * 16} L{bx + 100 - k * 8} {1330 - k * 16}" stroke="#4a2a30" stroke-width="5"/>' for k in range(5))
    for k, (x, y, sc, rn) in enumerate(((220, 1010, .9, 1), (420, 880, .5, 1), (700, 870, .5, -1), (840, 1010, .9, -1), (330, 1240, 1.4, 1), (560, 810, .32, 1))):
        s += sil(x, y, sc, run=rn)
    s += hud("ПОЛДЕНЬ", "БЕЛАЯ ПОЛОСА", "#e8a838") + cap("Двадцать пять минут. *Все в подвалах.*", 1560, 74)
    save(files, OUT, "d1_04_street", doc(s, BG))


def f5():
    s = '<defs><radialGradient id="lg5" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#ffcf7a"/><stop offset=".45" stop-color="#b8602e"/><stop offset="1" stop-color="#2a1218"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#lg5)"/>'
    for r_ in range(10):
        for c in range(7):
            s += f'<rect x="{c * 170 - (r_ % 2) * 85}" y="{r_ * 110}" width="166" height="106" fill="#7a4838" opacity=".35" stroke="#2a1218" stroke-width="3"/>'
    # тяжёлая дверь-заслонка
    s += '<rect x="130" y="380" width="360" height="680" rx="14" fill="#3a3a44"/><rect x="150" y="400" width="320" height="640" rx="8" fill="#52525e"/>'
    for k in range(4):
        s += f'<line x1="150" y1="{480 + k * 140}" x2="470" y2="{480 + k * 140}" stroke="#2a2a34" stroke-width="6"/>'
    for k in range(5):
        for m in range(2):
            s += f'<circle cx="{180 + k * 70}" cy="{420 + m * 600}" r="9" fill="#8a8a96"/>'
    s += '<rect x="260" y="720" width="100" height="26" rx="8" fill="#ffcf4a"/>'
    s += f'<text x="310" y="340" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#ffe0a8" style="paint-order:stroke" stroke="#2a1218" stroke-width="8">НА СЛУЧАЙ ЩЕЛИ</text>'
    # лампа
    s += '<line x1="760" y1="0" x2="760" y2="260" stroke="#2a1218" stroke-width="5"/><circle cx="760" cy="300" r="46" fill="#fff0c0"/><circle cx="760" cy="300" r="170" fill="#ffd27a" opacity=".3" filter="url(#b14)"/>'
    # стопка одинаковых тетрадей и линейка на полке
    s += '<rect x="640" y="780" width="380" height="16" fill="#5a3226"/>'
    for k in range(9):
        s += f'<rect x="{660 + k * 40}" y="{660 - (k % 3) * 6}" width="30" height="120" rx="3" fill="{"#e8d8a8" if k % 2 else "#d8c898"}" stroke="#7a5a3a" stroke-width="2"/>'
    s += f'<text x="830" y="640" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="#ffe0a8">ТЕТРАДИ МАМЫ</text>'
    # пол, матрасы со спящими
    s += '<path d="M-20 1160 L1100 1160 L1100 1920 L-20 1920 Z" fill="#3a1e22"/><path d="M-20 1160 L1100 1160" stroke="#ffcf8a" stroke-width="3" opacity=".5"/>'
    for k, (x, y, sc) in enumerate(((190, 1430, .75), (540, 1450, .8), (890, 1430, .72))):
        s += f'<ellipse cx="{x}" cy="{y + 70}" rx="{210 * sc:.0f}" ry="{34 * sc:.0f}" fill="#1a0a10" opacity=".6"/>'
        s += f'<rect x="{x - 190 * sc:.0f}" y="{y - 20:.0f}" width="{380 * sc:.0f}" height="{70 * sc:.0f}" rx="30" fill="#6a4a5a"/>'
        s += f'<path d="M{x - 130 * sc:.0f} {y - 14:.0f} C{x - 100 * sc:.0f} {y - 110 * sc:.0f} {x + 90 * sc:.0f} {y - 110 * sc:.0f} {x + 150 * sc:.0f} {y - 10:.0f} Z" fill="#c8704a"/>'
        s += f'<circle cx="{x - 160 * sc:.0f}" cy="{y - 22 * sc:.0f}" r="{34 * sc:.0f}" fill="{SK}"/><path d="M{x - 190 * sc:.0f} {y - 36 * sc:.0f} C{x - 180 * sc:.0f} {y - 74 * sc:.0f} {x - 130 * sc:.0f} {y - 66 * sc:.0f} {x - 126 * sc:.0f} {y - 30 * sc:.0f} Z" fill="{HR}"/>'
    s += hud("КОМНАТА БЕЗ ОКОН") + cap("В каждом доме есть *комната без окон*.", 1580, 70)
    save(files, OUT, "d1_05_room", doc(s, BG))


def f6():
    s = '<rect width="1080" height="1920" fill="#4a3a38"/>'
    for r_ in range(14):
        for c in range(6):
            s += f'<rect x="{c * 190 - (r_ % 2) * 95}" y="{r_ * 140 - 40}" width="186" height="136" fill="#5e4a46" stroke="#2a1c1c" stroke-width="4"/>'
    s += f'<text x="540" y="240" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="104" fill="#ffd596" style="paint-order:stroke" stroke="#1c1010" stroke-width="12">ТРИ ПРАВИЛА</text>'
    items = (("1", "БЕЛАЯ ПОЛОСА", "В ПОДВАЛ"), ("2", "НЕ СМОТРИ", "ВВЕРХ"), ("3", "ПЕРО", "НЕ ТРОГАЙ"))
    for i, (n, a, b) in enumerate(items):
        y = 360 + i * 330
        s += f'<rect x="60" y="{y}" width="960" height="270" rx="26" fill="#2a1c1c" stroke="#ffd596" stroke-width="5"/>'
        s += f'<text x="140" y="{y + 190}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="190" fill="#ffcf4a">{n}</text>'
        s += f'<text x="700" y="{y + 120}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="74" fill="#fff">{a}</text>'
        s += f'<text x="700" y="{y + 212}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="78" fill="#ffcf4a">{b}</text>'
    # значки
    s += '<path d="M290 400 L340 400 L370 560 L260 560 Z" fill="#fffbe8"/><path d="M270 580 L360 580 L360 600 L270 600 Z M290 600 L360 600 L360 620 L290 620 Z" fill="#ffcf8a"/>'
    s += '<path d="M240 740 Q320 670 400 740 Q320 810 240 740 Z" fill="#fff"/><circle cx="320" cy="740" r="24" fill="#2a1c1c"/><line x1="236" y1="690" x2="404" y2="800" stroke="#e8443a" stroke-width="14"/>'
    s += feather(330, 1000, 190, 70, 20, op=1, rim=False)
    s += '<circle cx="330" cy="1090" r="88" fill="none" stroke="#e8443a" stroke-width="14"/><line x1="270" y1="1030" x2="392" y2="1150" stroke="#e8443a" stroke-width="14"/>'
    s += hud("ЗАКОНЫ ГОРОДА")
    save(files, OUT, "d1_06_rules", doc(s))


def f7():
    s = '<defs><linearGradient id="bg7" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6b05a"/><stop offset="1" stop-color="#8a3a2a"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg7)"/>'
    r = random.Random(2)
    for side in (-1, 1):   # две стопки перьев по краям щели, размыто
        for k in range(9):
            y = 20 + k * 150
            s += f'<g filter="url(#b14)">{feather(540 + side * 190 + r.uniform(-40, 40), y, 520, 260, side * 8 + r.uniform(-6, 6), op=.9, c1="#ffbe6a", c2="#a8501e", rim=False)}</g>'
    # щель-шов: узкий яркий просвет
    s += '<defs><linearGradient id="sl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
    s += '<rect x="470" y="0" width="140" height="1400" fill="url(#sl)"/><rect x="528" y="0" width="24" height="1400" fill="#fff"/>'
    # линейка поперёк щели, кисть слева обхватывает её
    s += f'<g transform="translate(540 700) rotate(90)">{ruler(0, -310, 620)}</g>'
    s += sleeve(930, 700, 150, 360, -90)
    s += grip(870, 700, .95, -90)
    # тетрадь внизу: столбик одинаковых записей и пустая клетка, карандаш над ней
    s += '<g transform="translate(540 1230) rotate(-4)"><rect x="-300" y="-140" width="600" height="260" rx="10" fill="#efe0b0" stroke="#7a5a3a" stroke-width="4"/>'
    for k in range(6):
        s += f'<text x="-250" y="{-96 + k * 34}" font-family="{FONT}" font-weight="700" font-size="28" fill="#4a3220">{"1 мм"}</text><line x1="-170" y1="{-104 + k * 34}" x2="260" y2="{-104 + k * 34}" stroke="#c8b888" stroke-width="2"/>'
    s += '<rect x="-250" y="76" width="200" height="30" fill="none" stroke="#b8402a" stroke-width="4" stroke-dasharray="10 8"/><path d="M-70 20 L-20 90 L-6 80 L-56 10 Z" fill="#c8a040"/></g>'
    s += hud("УТРО", "МАМА РАДА", "#e8a838") + cap("Мама Рада, мерщица. *Девять лет.*", 1560, 72)
    save(files, OUT, "d1_07_hands", doc(s, BG))


def f8():
    s = roof(640, 6)
    s += '<rect y="620" width="1080" height="1300" fill="#2a1522"/>' + skyline(900, 12, col="#6a3a34", hmin=120, hmax=220, op=.8) + skyline(1040, 13, col="#3e2028", hmin=100, hmax=190)
    s += '<ellipse cx="540" cy="1290" rx="520" ry="130" fill="#3a2028"/><ellipse cx="540" cy="1280" rx="470" ry="104" fill="#4a2a30"/>'
    s += f'<g filter="url(#b3)">{feather(180, 1220, 760, 230, -78, op=.75, rim=False)}</g>' + feather(170, 1205, 760, 230, -78, op=.9)
    r = random.Random(3)
    for k in range(14):
        a = math.pi * (0.04 + .92 * k / 13); x = 540 + 480 * math.cos(a) * (1 if k % 2 else -1) * 0.98; y = 1290 + 120 * math.sin(a) + (0 if k % 2 else 40)
        s += sil(x, y + 90, 1.0 + (y - 1200) / 600, col="#1a0d14")
    # мама на крыше вдали с линейкой
    s += '<rect x="780" y="720" width="190" height="260" fill="#2a1420"/>' + sil(870, 724, .9, col="#12080e") + '<line x1="900" y1="580" x2="900" y2="650" stroke="#e8d8a8" stroke-width="5"/>'
    s += hud("УТРО") + cap("Мама вышла на крышу с линейкой.", 1560, 70)
    save(files, OUT, "d1_08_square", doc(s, BG))


if __name__ == "__main__":
    for f in (f1, f2, f3, f4, f5, f6, f7, f8):
        f()
    render(files)
    print("ok", len(files))
