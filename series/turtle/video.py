#!/usr/bin/env python3
"""«Город на спине Черепахи», серия 1: анимация v2. Черепаха сбоку (как Кит у референса), люди в полный рост,
лица в три четверти, на каждой фразе своё действие. Голоса пока нет, тайминг по слогам.
python3 video.py --tl | --frames 0.5,3,10 | (без аргументов: полный рендер)"""
import math, os, random, sys
_H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _H); sys.path.insert(0, os.path.join(_H, "..", "hero"))
from frames import hexes, palm_hand, BG
from persp import Cam, runner
from art import turtle, sea, waves, water_over, shell, dome_y, LICH
from person import person, sil, folk, HERO
from story_common import doc, hud, FONT, sleeve, grip, SK, SKS
from story_video import timeline, ss, cam, assemble, main
HERE = _H

BEATS = [
    ("hook", "Отец стучал / по крышке колодца. / *Я не открыл.*", {"hud": "ДВА ГОДА НАЗАД"}),
    ("miron", "Меня зовут *Мирон*, / мне пятнадцать. / Я живу на спине *Черепахи*.", {}),
    ("scale", "Она размером с город. / Нас на ней *девятьсот*.", {}),
    ("ocean", "Вокруг *красная вода*: / капля оставляет ожог. / Берегов нет.", {}),
    ("dive", "Раз в сорок дней / Черепаха *ныряет*. / Ровно на *шесть минут*.", {}),
    ("bell", "Звонарь бьёт в колокол / *одиннадцать раз*. / На последнем ударе / *закрывай крышку*.", {}),
    ("well", "Колодцев *девяносто*. / В каждом десять человек / и воздух на *шесть минут*.", {}),
    ("rules", "Три правила / знают даже дети. / Не ходи по швам: / между плитами / Черепаха живая. / Считай колокол. / И после нырка / открывай колодец / только по *второму* колоколу, / кто бы ни стучал.", {}),
    ("father", "Два года назад / звонарём был *мой отец*. / Он бил в колокол / до последнего.", {"hud": "ДВА ГОДА НАЗАД"}),
    ("inside", "Я сидел внутри. / Он стучал. / Я досчитал *до конца*.", {"hud": "ДВА ГОДА НАЗАД"}),
    ("empty", "Когда мы вышли, / у колодца *никого не было*.", {}),
    ("early", "А вчера / Черепаха нырнула / на три дня *раньше*. / *Без колокола*.", {"hud": "ВЧЕРА"}),
    ("fire", "И на её голове, / за запретным швом, / загорелся *чужой огонь*.", {"hud": "ВЧЕРА"}),
]
TL, TOTAL = timeline(BEATS)
C = {}
FATHER = dict(folk(1), jacket="#34506a", jacket_d="#263c50", hair="#2e2422", bun=False, skin="#c8926a", skin_d="#a87452")


def cached(k, fn):
    if k not in C:
        C[k] = fn()
    return C[k]


def ap(t, t0, d=.35):
    return ss((t - t0) / d)


def ck(b, i):
    return b[4][min(i, len(b[4]) - 1)][0]


def closeup(c, x, yhead, s, **pose):
    """Крупный план: голова в (x, yhead), фигура уходит за нижний край."""
    return person(x, yhead + 560 * s, s, pose, c)


def big(txt, y, size, col="#ffd596", a=1.0, sc=1.0, x=540):
    if a <= 0:
        return ""
    return (f'<g opacity="{a:.2f}" transform="translate({x} {y}) scale({sc:.2f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" '
            f'style="paint-order:stroke" stroke="#14101a" stroke-width="{size // 9}">{txt}</text></g>')


def dust(t, seed, n, x0, x1, y0, y1, k=1.0, col="#e8d4b8"):
    r = random.Random(seed); o = ""
    for _ in range(n):
        x = r.uniform(x0, x1); v = r.uniform(120, 320); y = y0 + (r.uniform(0, 1) * (y1 - y0) + t * v) % (y1 - y0)
        o += f'<rect x="{x:.0f}" y="{y:.0f}" width="3" height="{r.uniform(8, 18):.0f}" fill="{col}" opacity="{r.uniform(.3, .8) * k:.2f}"/>'
    return o


def well_inside(t, lift=0.0, knock=0.0, light=1.0):
    """Вид изнутри колодца вверх: каменный ствол, крышка, свет по щели."""
    s = '<defs><radialGradient id="wi" cx="50%" cy="22%" r="80%"><stop offset="0" stop-color="#5a4038"/><stop offset=".5" stop-color="#2a1a1a"/><stop offset="1" stop-color="#0a0608"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#wi)"/>'
    for r_ in range(9):   # кладка ствола в перспективе к крышке
        y = 560 + r_ ** 1.6 * 34; w = 380 + r_ ** 1.5 * 70
        s += f'<path d="M{540 - w:.0f} {y:.0f} Q540 {y + 40 + r_ * 8:.0f} {540 + w:.0f} {y:.0f}" stroke="#120a0a" stroke-width="{3 + r_}" fill="none" opacity=".7"/>'
    for k in range(10):
        a = -1 + k / 4.5
        s += f'<path d="M{540 + a * 330:.0f} 520 L{540 + a * 1100:.0f} 1920" stroke="#120a0a" stroke-width="5" opacity=".5"/>'
    jy = -10 * knock
    s += f'<ellipse cx="540" cy="{430 + jy:.0f}" rx="{400 + 40 * lift:.0f}" ry="{150 + 30 * lift:.0f}" fill="#fff0c8" opacity="{(.35 + .65 * min(1, knock * 2 + lift)) * light:.2f}" filter="url(#b14)"/>'
    s += f'<g transform="translate({600 * ss(lift):.0f} {jy - 120 * ss(lift):.0f})"><ellipse cx="540" cy="430" rx="390" ry="146" fill="#4a4a4e"/><ellipse cx="540" cy="424" rx="330" ry="120" fill="#5e5e62"/>'
    s += '<rect x="200" y="410" width="680" height="34" rx="10" fill="#3a3030"/><circle cx="540" cy="426" r="24" fill="#2a2a2e"/></g>'
    if lift > 0:
        s += f'<ellipse cx="540" cy="430" rx="{390 * ss(lift):.0f}" ry="{146 * ss(lift):.0f}" fill="#fff6e0" opacity="{ss(lift):.2f}"/>'
    return s


# ---------- сцены ----------
def s_hook(t, u, b):
    lt = t - b[1]; per = .56; hit = lt % per; kn = math.exp(-hit * 14)
    s = well_inside(t, knock=kn)
    s += dust(t, 3, 50, 220, 860, 450, 1300, .4 + .6 * kn)
    flinch = 18 * kn
    blink = t > ck(b, 2) + .2
    s += closeup(HERO, 540, 1080 + flinch, 2.9, face="scared" if not blink else "worried", up=18, blink=blink)
    pz = .14 * ap(t, ck(b, 2), .8)
    return doc(cam(s, 1.04 + .04 * u + pz, 9 * kn * math.sin(hit * 80), 5 * kn), BG)


TX, TY, TS, HY = 330, 1080, .8, 950     # большая черепаха: камера у самой воды, панцирь выше горизонта


def sky_life(t, hy, seed=2, n_birds=9):
    """Облака в несколько слоёв и стаи птиц: глубина неба."""
    r = random.Random(seed); o = ""
    for k in range(9):
        y = r.uniform(120, hy - 140); sp = 6 + 20 * (y / hy); w = r.uniform(220, 520) * (.5 + y / hy)
        x = (r.uniform(0, 1600) - t * sp) % 1700 - 300
        a = .10 + .14 * (y / hy)
        o += f'<g opacity="{a:.2f}" fill="#ffd8c0">' + "".join(
            f'<ellipse cx="{x + j * w * .22:.0f}" cy="{y - 18 * math.sin(j * 1.3):.0f}" rx="{w * .22:.0f}" ry="{w * .07:.0f}"/>' for j in range(4)) + '</g>'
    for k in range(n_birds):
        bx = (r.uniform(0, 1200) + t * r.uniform(25, 60)) % 1300 - 100; by = r.uniform(250, hy - 250) + 10 * math.sin(t + k)
        sz = r.uniform(6, 14); fl = 6 * math.sin(t * 9 + k * 1.7)
        o += f'<path d="M{bx - sz:.0f} {by - fl:.0f} Q{bx - sz * .4:.0f} {by - 2:.0f} {bx:.0f} {by:.0f} Q{bx + sz * .4:.0f} {by - 2:.0f} {bx + sz:.0f} {by - fl:.0f}" stroke="#2a1a24" stroke-width="2.4" fill="none"/>'
    return o


def dome_folk(t, n=16, run=False, seed=7, dive=0.0):
    """Крошечные люди на куполе в координатах черепахи (рисуются внутри её группы, двигаются вместе с ней).
    При нырке бегут и уходят вниз в колодцы: их обрезает поверхность панциря."""
    r = random.Random(seed); o = ""
    clip = "M-900 -1200 L900 -1200 L900 " + " L".join(f"{x} {dome_y(x) - 2:.0f}" for x in range(700, -701, -20)) + " L-900 0 Z"
    o += f'<defs><clipPath id="dmc"><path d="{clip}"/></clipPath></defs><g clip-path="url(#dmc)">'
    for k in range(n):
        u = r.uniform(-560, 560); sp = r.choice((-1, 1)) * (110 if run else 25)
        thr = .04 + .3 * k / n; q = ss((dive - thr) / .12) if dive > 0 else 0
        if q >= 1:
            continue
        u = (u + t * sp + 600) % 1200 - 600
        o += sil(u, dome_y(u) - 4 + 40 * q, .04, ph=(t * (2.2 if run else 1.1) + k / n) % 1, run=run)
    return o + '</g>'


def foam(t, y, x0, x1):
    """Пена у ватерлинии вдоль корпуса черепахи."""
    o = ""
    for k in range(int((x1 - x0) / 26)):
        x = x0 + k * 26 + 8 * math.sin(t * 2 + k); a = .5 + .4 * math.sin(t * 3 + k * 1.3)
        o += f'<ellipse cx="{x:.0f}" cy="{y + 6 * math.sin(x / 90 + t * 2):.0f}" rx="{16 + 6 * math.sin(k):.0f}" ry="5" fill="#ffe0cc" opacity="{a:.2f}"/>'
    return o


def big_turtle(t, x=None, y=None, s=None, op=.62, people=True, run=False, dive=0.0, **kw):
    x = TX if x is None else x; y = TY if y is None else y; s = TS if s is None else s
    o = sea(HY, t) + sky_life(t, HY)
    o += turtle(t, x, y, s, dive=dive, extra=dome_folk(t, run=run, dive=dive) if people else "", **kw)
    o += water_over(y + 40 * s, t, op) + foam(t, y + 40 * s, x - 560 * s, x + 760 * s)
    return o


def side_scene(t, x, y, s, hy=820, **kw):
    o = cached(f"sea{hy}", lambda: sea(hy, 0)[:0]) + sea(hy, t)
    o += turtle(t, x, y, s, **kw) + water_over(y + 20 * s / .5, t)
    return o


def s_miron(t, u, b):
    lt = t - b[1]; t2 = ck(b, 2)
    if t < t2:   # Мирон идёт по плитам панциря к нам
        C = Cam(540, 700, 900, 6.5)
        s = cached("mh_sky", lambda: sea(700, 0)) + sky_life(t, 700) + waves(700, t)
        s += cached("mh_town", lambda: town(C, 700, seed=6)[0])
        r = random.Random(4); ppl = []
        for q in range(9):   # прохожие идут по улице со скоростью шага
            X = r.uniform(-TW + 1, TW - 1); Z0 = r.uniform(10, 45); dz = r.choice((-1, 1))
            _, Z, ph = runner(lt, 0, 0, Z0, 0, dz, run=False)
            ppl.append((Z, X, q, ph))
        for Z, X, q, ph in sorted(ppl, key=lambda w: -w[0]):
            s += C.man(X, Z, dict(walk=ph), folk(q + 3), d=1 if X < 0 else -1)
        k = (t - b[1]) / (t2 - b[1])
        X, Z, ph = runner(lt, 0, -2.6, 6.0, .55, -1, run=False)
        s += C.man(X, Z, dict(walk=ph, face="calm"), HERO)
        return doc(cam(s, 1.0 + .06 * k, -30 * k, 0), BG)
    # отъезд камеры: от города на макушке до всей черепахи сбоку
    k = ss((t - t2) / max(.5, b[2] - t2 - .2))
    s = big_turtle(t)
    tx, ty = TX - 20, TY - 380 * TS   # макушка купола
    z = 4.2 - 3.2 * k
    return doc(f'<g transform="translate(540 {960 - 200 * (1 - k):.0f}) scale({z:.3f}) translate({-(tx + (540 - tx) * k):.0f} {-(ty + (960 - ty) * k):.0f})">{s}</g>', BG)


def s_scale(t, u, b):
    lt = t - b[1]
    lights = ap(t, ck(b, 1), .8)
    s = big_turtle(t, TX - 40 * u, lights=lights)
    # круг-лупа: улица на панцире крупно, люди идут
    a = ap(t, b[1] + .4, .4)
    if a > 0:
        s += f'<path d="M430 790 L380 700" stroke="#fff" stroke-width="4" opacity="{a:.2f}"/><circle cx="430" cy="792" r="12" fill="none" stroke="#fff" stroke-width="4" opacity="{a:.2f}"/>'
        inner = cached("lupa_bg", lambda: '<rect x="80" y="160" width="560" height="560" fill="#c87a5a"/>' + "".join(
            f'<rect x="{90 + k * 110}" y="{330 - (k % 3) * 30}" width="90" height="{140 + (k % 3) * 30}" fill="{("#8a6a5a", "#7a5a4a", "#9a7a62")[k % 3]}"/><path d="M{84 + k * 110} {330 - (k % 3) * 30} L{135 + k * 110} {290 - (k % 3) * 30} L{186 + k * 110} {330 - (k % 3) * 30} Z" fill="#4a3430"/>' for k in range(5))
            + f'<rect x="80" y="470" width="560" height="250" fill="#5e6a5a"/><path d="M80 520 L640 500 M80 620 L640 600" stroke="{LICH}" stroke-width="4"/>')
        for k in range(6):
            ph = (lt * .9 + k / 6) % 1; xx = 80 + ((k * 97 + lt * (60 if k % 2 else -50)) % 600)
            inner += person(xx, 600 + (k % 3) * 40, .2 + (k % 3) * .03, dict(walk=ph), folk(k + 10), d=1 if k % 2 else -1)
        s += (f'<g opacity="{a:.2f}" transform="translate(360 440) scale({.6 + .4 * a:.2f}) translate(-360 -440)"><defs><clipPath id="lp"><circle cx="360" cy="440" r="270"/></clipPath></defs>'
              f'<g clip-path="url(#lp)">{inner}</g><circle cx="360" cy="440" r="270" fill="none" stroke="#fff" stroke-width="10"/></g>')
    s += big("900", 1180, 220, "#ffffff", ap(t, ck(b, 1)), .7 + .3 * ap(t, ck(b, 1)))
    s += big("ЧЕЛОВЕК", 1260, 64, "#ffcf4a", ap(t, ck(b, 1) + .15))
    return doc(cam(s, 1.0 + .05 * u), BG)


def s_ocean(t, u, b):
    lt = t - b[1]; t1, t2 = ck(b, 1), ck(b, 2)
    if t < t1:   # у самой воды: край панциря, волна бьёт и брызжет
        s = cached("oc_sky", lambda: sea(900, 0)[:0]) + sea(900, t)
        s += f'<path d="M-40 1120 C300 1000 700 960 1120 980 L1120 1960 L-40 1960 Z" fill="#5e6a5a"/><path d="M-40 1120 C300 1000 700 960 1120 980" stroke="{LICH}" stroke-width="6" opacity=".8"/>'
        ph = (lt % 1.6) / 1.6
        s += water_over(1180 - 120 * math.sin(math.pi * ph), t, .85, "#c03028")
        for k in range(14):
            a = math.pi * (1.1 + .8 * k / 13); d = 300 * math.sin(math.pi * ph)
            s += f'<circle cx="{540 + math.cos(a) * d * 1.4:.0f}" cy="{1080 + math.sin(a) * d:.0f}" r="{8 + k % 4 * 4}" fill="#e0402a" opacity="{.9 * math.sin(math.pi * ph):.2f}"/>'
        return doc(cam(s, 1.06 - .06 * ss((t - b[1]) / (t1 - b[1]))), BG)
    if t < t2:   # капля падает на руку: ожог и пар
        k = t - t1
        s = '<defs><radialGradient id="hb" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#f09a6a"/><stop offset="1" stop-color="#5a1a20"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#hb)"/>'
        jerk = -40 * math.exp(-(k - .55) * 6) if k > .55 else 0
        s += f'<g transform="translate(0 {jerk:.0f})">{sleeve(1080, 1380, 300, 700, 120, "#6f8f64", "#55704d")}{palm_hand(640, 1050, 1.6, -60)}'
        if k > .55:
            s += f'<ellipse cx="560" cy="1030" rx="{20 + 14 * min(1, (k - .55) * 2):.0f}" ry="{14 + 8 * min(1, (k - .55) * 2):.0f}" fill="#b8302a"/>'
        s += '</g>'
        if k < .55:
            dy = 300 + 730 * (k / .55) ** 2
            s += f'<path d="M560 {dy - 50:.0f} C536 {dy:.0f} 534 {dy + 30:.0f} 560 {dy + 40:.0f} C586 {dy + 30:.0f} 584 {dy:.0f} 560 {dy - 50:.0f} Z" fill="#e0402a"/>'
        else:
            for j in range(7):
                tt = ((k - .55) * .9 + j / 7) % 1
                s += f'<circle cx="{560 + 40 * math.sin(j * 2 + k * 3):.0f}" cy="{1000 - 420 * tt:.0f}" r="{18 + 50 * tt:.0f}" fill="#f4ece4" opacity="{.55 * (1 - tt):.2f}" filter="url(#b14)"/>'
        return doc(cam(s, 1.1 - .06 * k, 0, 0), BG)
    # берегов нет: камера поднимается, черепаха — точка в красном море
    k = ss((t - t2) / (b[2] - t2))
    s = sea(560, t) + turtle(t, 540, 960, .2 - .12 * k, city=True) + water_over(968, t, .55)
    s += big("БЕРЕГОВ НЕТ", 380, 92, "#ffffff", ap(t, t2 + .2))
    return doc(cam(s, 1.0 + .2 * (1 - k)), BG)


def s_dive(t, u, b):
    lt = t - b[1]; t1, t2 = ck(b, 1), ck(b, 2)
    if t < t2:
        dv = ss((t - t1 - .2) / 2.2) if t > t1 else 0
        s = big_turtle(t, dive=dv * .7, op=.62 + .3 * dv, run=dv > 0)
        r = random.Random(4)
        for k in range(int(30 * dv)):
            tt = (lt * .7 + r.random()) % 1
            s += f'<circle cx="{r.uniform(150, 900):.0f}" cy="{1000 - 80 * tt:.0f}" r="{r.uniform(5, 14):.0f}" fill="none" stroke="#ffd0b0" stroke-width="3" opacity="{.8 * (1 - tt):.2f}"/>'
        day = min(40, 1 + int(39 * ss((t - b[1]) / (t1 - b[1] + .3)))) if t < t1 + .5 else 40
        s += big(f"ДЕНЬ {day}", 300, 110, "#ffffff" if day < 40 else "#ffcf4a")
        return doc(cam(s, 1.0 + .08 * u, 0, 30 * dv), BG)
    # под водой: таймер шесть минут, пузыри, тень черепахи
    s = '<defs><linearGradient id="uw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8402a"/><stop offset=".4" stop-color="#6a1420"/><stop offset="1" stop-color="#1a0408"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#uw)"/>'
    s += f'<g opacity=".55">{turtle(t, 540, 760 + 40 * (t - t2), .55, city=False)}</g>'
    r = random.Random(5)
    for k in range(40):
        tt = (lt * .5 + r.random()) % 1
        s += f'<circle cx="{r.uniform(100, 980) + 20 * math.sin(lt * 2 + k):.0f}" cy="{1900 - 1800 * tt:.0f}" r="{r.uniform(4, 12):.0f}" fill="none" stroke="#ffc0a0" stroke-width="3" opacity="{.6 * (1 - tt):.2f}"/>'
    sec = max(0, 360 - int(360 * (t - t2) / 2.4))
    s += big(f"{sec // 60:02d}:{sec % 60:02d}", 1180, 210, "#ffd596")
    return doc(cam(s, 1.02), BG)


def bell_svg(x, y, s, a):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s}) rotate({a:.1f})"><line x1="0" y1="-40" x2="0" y2="10" stroke="#2a1a10" stroke-width="10"/>'
            f'<path d="M-90 170 C-90 60 -60 10 0 10 C60 10 90 60 90 170 L118 196 L-118 196 Z" fill="#d8b050"/><path d="M30 20 C70 40 90 100 90 170 L118 196 L60 196 C60 120 50 60 30 20 Z" fill="#a8822e"/>'
            f'<path d="M-90 170 C-90 60 -60 10 0 10" stroke="#fff0b0" stroke-width="5" fill="none" opacity=".7"/><circle cx="{20 * math.sin(math.radians(a)):.0f}" cy="214" r="22" fill="#8a6a2a"/></g>')


def tower(t, x, ground, s, ring_ph, ringer=None, shade="#3a2a28", rs=1.0):
    """Колокольня на панцире; звонарь тянет верёвку. ring_ph — фаза удара 0..1."""
    a = 28 * math.sin(2 * math.pi * ring_ph)
    o = f'<g transform="translate({x} {ground}) scale({s})">'
    o += f'<rect x="-150" y="-760" width="26" height="760" fill="{shade}"/><rect x="124" y="-760" width="26" height="760" fill="{shade}"/><rect x="-180" y="-790" width="360" height="40" fill="{shade}"/>'
    o += f'<path d="M-200 -790 L0 -900 L200 -790 Z" fill="#4a3430"/>' + bell_svg(0, -740, .9, a)
    pull = 60 * max(0, math.sin(2 * math.pi * ring_ph))
    o += f'<line x1="{20 * math.sin(math.radians(a)):.0f}" y1="-560" x2="-60" y2="{(-300 + pull) * rs:.0f}" stroke="#c8b898" stroke-width="5"/>'
    if ringer is not None:
        o += person(-60, 0, rs, dict(arms=((-170 + pull * .5, 10), (-160 + pull * .5, 0)), up=20, face="determined"), ringer)
    return o + '</g>'


TW = 6.0          # полуширина улицы на панцире


def mixc(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def lid(C, X, Z):
    x, y = C.p(X, 0, Z); rr = .95 * C.k(Z)
    return (f'<ellipse cx="{x:.0f}" cy="{y + rr * .1:.0f}" rx="{rr * 1.02:.0f}" ry="{rr * .42:.0f}" fill="#2a2a30"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rr:.0f}" ry="{rr * .4:.0f}" fill="#8a8a86"/><ellipse cx="{x:.0f}" cy="{y - rr * .04:.0f}" rx="{rr * .7:.0f}" ry="{rr * .27:.0f}" fill="#a2a29c"/>'
            f'<circle cx="{x:.0f}" cy="{y - rr * .05:.0f}" r="{max(2, rr * .08):.0f}" fill="#4a4a50"/>')


def town(C, hy, seed=8, zmax=60):
    """Улица города на панцире в перспективе: плиты, дома по обе стороны, у двери каждого дома свой колодец."""
    r = random.Random(seed); hs = []; wells = []
    for side in (-1, 1):
        Z = 3.0
        while Z < zmax:
            w = r.uniform(6, 10); h = r.uniform(6, 10)
            hs.append((side, Z, Z + w, h, r.choice(("#8a6a5a", "#7a5a4a", "#9a7a62", "#86625a", "#a08068")), r.random()))
            wells.append((side * (TW - 1.4), Z + w / 2))
            Z += w + r.choice((0, 0, 1.2))
    o = hexes(hy=hy, hcam=C.h, zmin=2.2, zmax=zmax, R=2.4, seed=seed)
    for X, Z in sorted(wells, key=lambda q: -q[1]):
        o += lid(C, X, Z)
    for side, z0, z1, h, col, v in sorted(hs, key=lambda q: -q[1]):
        X = side * TW; fog = min(.75, (z0 / zmax) ** 1.2 * .75)
        base = mixc(col, "#c8907a", fog); dark = mixc(base, "#1a0a10", .38); rr = random.Random(int(v * 1e6))
        o += C.poly([(X, 0, z0), (X, h, z0), (X + side * 5, h, z0), (X + side * 5, 0, z0)], fill=dark)        # торец
        o += C.poly([(X, 0, z0), (X, h, z0), (X, h, z1), (X, 0, z1)], fill=base)                           # фасад
        o += C.poly([(X, h, z0 - .3), (X + side * 2.6, h + 2.4, z0 - .3), (X + side * 2.6, h + 2.4, z1 + .3), (X, h, z1 + .3)], fill=mixc("#4a3430", "#c8907a", fog))
        o += C.poly([(X, 0, z0), (X, .6, z0), (X, .6, z1), (X, 0, z1)], fill=dark)                         # цоколь
        zm = (z0 + z1) / 2
        for fl in range(int((h - 1.2) // 2.6)):
            y0 = 1.0 + fl * 2.6 + (.0 if fl else 1.4)
            if y0 + 1.3 > h - .3:
                break
            zz = z0 + 1.0
            while zz < z1 - 1.6:
                if fl or abs(zz + .45 - zm) > 1.3:
                    lit = rr.random() < .35
                    o += C.poly([(X, y0, zz), (X, y0 + 1.3, zz), (X, y0 + 1.3, zz + .9), (X, y0, zz + .9)], fill="#ffd27a" if lit else mixc("#2a1a20", base, fog * .6))
                    o += C.poly([(X, y0 - .12, zz - .1), (X, y0, zz - .1), (X, y0, zz + 1.0), (X, y0 - .12, zz + 1.0)], fill=mixc(base, "#ffffff", .2))
                zz += 2.0
        o += C.poly([(X, 0, zm - .6), (X, 2.1, zm - .6), (X, 2.1, zm + .6), (X, 0, zm + .6)], fill="#2a1a18")       # дверь
    return o, wells


BWELLS = []


def s_bell(t, u, b):
    lt = t - b[1]; t3 = ck(b, 3)
    tend = ck(b, 2) + .5 - b[1]
    n = min(11, int(lt / (tend / 11)) + 1); ph = (lt / (tend / 11)) % 1 if n < 11 else 0
    if t < t3:   # площадь в перспективе: люди бегут к колодцам со скоростью бега и прыгают внутрь
        C = Cam(540, 640, 900, 6.5)
        s = cached("bl_sky", lambda: sea(640, 0)) + sky_life(t, 640) + waves(640, t)
        if not BWELLS:
            BWELLS.extend(town(C, 640, seed=8)[1])
        s += cached("bl_town", lambda: town(C, 640, seed=8)[0])
        tz = 40.0; tgx, tgy = C.p(0, 0, tz)
        items = [(tz, "tower")]
        r = random.Random(3); t0 = b[1] + .2
        for k in range(28):   # каждый бежит к колодцу у своего дома
            X0 = r.uniform(-TW + .8, TW - .8); Z0 = r.uniform(3.5, 34)
            wx, wz = min(BWELLS, key=lambda w: (w[0] - X0) ** 2 + (w[1] - Z0) ** 2 * .5)
            dist = math.hypot(wx - X0, wz - Z0); st = t0 + r.uniform(0, 2.6)
            X, Z, rph = runner(t, st, X0, Z0, wx - X0, wz - Z0, run=True)
            run_t = dist / 5.0; drop = (t - st - run_t) / .35     # прыжок в колодец
            if drop > 1:
                continue
            if drop > 0:
                X, Z = wx, wz
            items.append((Z, ("man", X, Z, rph, max(0.0, drop), k, wx > X0)))
        for Z, it in sorted(items, key=lambda q: -q[0]):
            if it == "tower":
                s += tower(t, tgx, tgy, C.k(tz) * 1.65 / 600 * 2.6, ph, folk(21), rs=1 / 2.6)
                continue
            _, X, Zm, phm, drop, k, right = it
            x, y = C.p(X, 0, Zm); kk = C.k(Zm)
            if drop > 0:   # уходит вниз под край крышки
                cid = f"wc{k}"
                s += f'<defs><clipPath id="{cid}"><rect x="{x - 2 * kk:.0f}" y="0" width="{4 * kk:.0f}" height="{y:.0f}"/></clipPath></defs>'
                s += f'<g clip-path="url(#{cid})"><g transform="translate(0 {drop * 1.9 * kk:.0f})">{C.man(X, Zm, dict(arms=((-160, 10), (-150, 0)), face="scared"), folk(k + 30), shadow=False)}</g></g>'
            else:
                s += C.man(X, Zm, dict(walk=phm, run=True, face="scared"), folk(k + 30), d=1 if right else -1)
        s += big(str(n), 330, 230, "#ffcf4a" if n < 11 else "#ff5a3a", 1, 1 + .2 * (1 - min(1, ph * 5)))
        k = ph
        s += f'<circle cx="{tgx:.0f}" cy="{tgy - 650 * C.k(tz) * 1.65 / 600 * 2.6:.0f}" r="{60 + 380 * k:.0f}" fill="none" stroke="#fff0b0" stroke-width="{7 * (1 - k) + 1:.0f}" opacity="{.6 * (1 - k):.2f}"/>'
        return doc(cam(s, 1.0 + .05 * u, 6 * math.exp(-ph * 10) * math.sin(ph * 60), 0), BG)
    # крышка захлопывается над головой
    k = min(1, (t - t3) / .7)
    s = well_inside(t, knock=0, light=1 - ss(k))
    s += f'<rect width="1080" height="1920" fill="#000" opacity="{.6 * ss(k):.2f}"/>'
    s += big("ЗАКРЫВАЙ", 900, 120, "#ffffff", ap(t, t3, .15))
    jolt = 30 * math.exp(-(t - t3 - .5) * 8) if t - t3 > .5 else 0
    return doc(cam(s, 1.0, 0, jolt), BG)


def s_well(t, u, b):
    lt = t - b[1]; t1 = ck(b, 1)
    if t < t1:   # разрез панциря сбоку: стволы колодцев с людьми
        s = sea(700, t)
        g = "M-700 30 " + " ".join(f"L{x} {dome_y(x):.0f}" for x in range(-700, 701, 20)) + " L700 30 Z"
        body = f'<path d="{g}" fill="#5e6a5a"/><g transform="scale(.94)"><path d="{g}" fill="#3a2a2a"/></g>'
        for k in range(11):
            x = -600 + k * 120; top = dome_y(x) + 6; p = ap(t, b[1] + .1 * k, .3)
            body += f'<rect x="{x - 34}" y="{top:.0f}" width="68" height="{(-top + 10) * p:.0f}" fill="#160c10"/><rect x="{x - 42}" y="{top - 10:.0f}" width="84" height="14" rx="6" fill="#9a9a94"/>'
            for j in range(3):
                if p > .9:
                    body += f'<circle cx="{x - 16 + j * 16}" cy="{-30 - j * 26:.0f}" r="9" fill="{SK}" opacity=".85"/>'
        s += f'<g transform="translate(540 1050) scale(.72)">{body}</g>' + water_over(1072, t, .7)
        s += big("90 КОЛОДЦЕВ", 420, 96, "#ffcf4a", ap(t, b[1] + .3))
        return doc(cam(s, 1.0 + .06 * ss((t - b[1]) / (t1 - b[1]))), BG)
    # один колодец изнутри: десятеро, воздух убывает
    s = '<rect width="1080" height="1920" fill="#120a0e"/><rect x="110" y="300" width="860" height="1040" rx="40" fill="#2e2226"/>'
    s += "".join(f'<rect x="{110 + c * 215 - (r_ % 2) * 107}" y="{300 + r_ * 130}" width="210" height="126" fill="#3a2c30" opacity=".6"/>' for r_ in range(8) for c in range(5))
    s += '<rect x="80" y="250" width="920" height="70" rx="16" fill="#8a8a86"/>'
    for k in range(10):
        x = 230 + (k % 5) * 155; y = 1000 + (k // 5) * 300
        s += person(x, y, .48, dict(arms=((-30, -90), (-20, -100)), face="worried" if k % 3 else "calm", up=10 * math.sin(lt + k), blink=(k == 4 and lt % 2 < .15)), folk(k + 40) if k != 2 else HERO, d=1 if k % 2 else -1)
    lvl = 6 - 6 * max(0, min(1, (t - ck(b, 2)) / 2.4))
    s += '<rect x="1000" y="360" width="50" height="840" rx="10" fill="#2a2a34" stroke="#c8b898" stroke-width="3"/>'
    for k in range(6):
        if k < lvl:
            s += f'<rect x="1006" y="{1190 - (k + 1) * 136}" width="38" height="126" rx="6" fill="{("#5aa86a", "#6aa860", "#a8b850", "#d8b840", "#e08a38", "#d8362b")[k]}" opacity="{min(1, lvl - k):.2f}"/>'
    s += big("10 ЧЕЛОВЕК", 200, 80, "#ffffff", ap(t, t1))
    return doc(cam(s, 1.06 - .06 * ss((t - t1) / 3)), BG)


def s_rules(t, u, b):
    lt = t - b[1]; c2, c5, c6 = ck(b, 2), ck(b, 5), ck(b, 6)
    if t < c2:   # дети хором: «три правила»
        s = cached("ru_sky", lambda: sea(760, 0)) + waves(760, t)
        s += cached("ru_hex", lambda: hexes(hy=760, hcam=6.5, zmin=2.2, zmax=26, R=2.4, seed=11))
        for k in range(5):
            hop = 30 * max(0, math.sin(lt * 6 + k))
            s += person(170 + k * 185, 1460 - hop, .78, dict(arms=((-150, -20), (-160, 10)) if (int(lt * 3) + k) % 2 else None, face="calm"), folk(k + 50), d=1 if k < 3 else -1)
        s += big("ТРИ ПРАВИЛА", 420, 120, "#ffd596", ap(t, b[1] + .1))
        return doc(cam(s, 1.04 - .04 * u), BG)
    if t < c5:   # 1: шов между плитами живой, нога замирает над ним
        k = t - c2
        s = '<rect width="1080" height="1920" fill="#2a2a2e"/>'
        s += '<path d="M-40 760 L1120 700 L1120 1960 L-40 1960 Z" fill="#5e6a5a"/><path d="M-40 760 L400 1960" stroke="#3a4238" stroke-width="10"/>'
        pulse = .5 + .5 * math.sin(k * 5)
        s += f'<path d="M-40 1180 C300 1150 700 1240 1120 1190" stroke="#c85a5a" stroke-width="{60 + 30 * pulse:.0f}" fill="none" opacity=".9"/>'
        s += f'<path d="M-40 1180 C300 1150 700 1240 1120 1190" stroke="{LICH}" stroke-width="18" fill="none" opacity="{.6 + .4 * pulse:.2f}" filter="url(#b6)"/>'
        s += f'<path d="M-40 1180 C300 1150 700 1240 1120 1190" stroke="#ff8a7a" stroke-width="10" fill="none"/>'
        stop = k > 1.0
        s += person(220 + 200 * ss(min(1, k / 1.0)), 1150, 1.0, dict(walk=None if stop else (k * 1.2) % 1, face="scared" if stop else "calm", up=-20 if stop else 0, lean=-6 if stop else 0), HERO)
        s += big("1 · НЕ ХОДИ ПО ШВАМ", 250, 78, "#ffd596")
        s += big("ЧЕРЕПАХА ЖИВАЯ", 1640, 60, "#ff8a7a", ap(t, ck(b, 3) + .2))
        return doc(cam(s, 1.02 + .03 * pulse), BG)
    if t < c6:   # 2: считай колокол
        k = t - c5; ph = (k * 1.6) % 1
        s = '<rect width="1080" height="1920" fill="#3a2e38"/>' + bell_svg(540, 520, 1.6, 30 * math.sin(2 * math.pi * ph))
        s += big(str(1 + int(k * 1.6) % 11), 1260, 260, "#ffcf4a", 1, 1 + .2 * (1 - min(1, ph * 5)))
        s += big("2 · СЧИТАЙ КОЛОКОЛ", 320, 78, "#ffd596")
        return doc(cam(s, 1.0), BG)
    # 3: стучат в крышку, рука не открывает
    k = t - c6; hit = k % .6; kn = math.exp(-hit * 14)
    s = well_inside(t, knock=kn)
    s += big("3 · ОТКРЫВАЙ", 900, 90, "#ffd596") + big("ТОЛЬКО ПО ВТОРОМУ", 1010, 70, "#ffd596")
    s += closeup(HERO, 540, 1330, 2.2, face="scared", up=20, blink=hit < .12)
    s += big("ТУК", 300 - 30 * kn, 140, "#ffffff", kn)
    return doc(cam(s, 1.0, 8 * kn * math.sin(hit * 80), 0), BG)


def s_father(t, u, b):
    lt = t - b[1]; ph = (lt * 1.3) % 1
    s = cached("fa_sky", lambda: sea(1100, 0)[:0]) + sea(1100, t)
    s += '<path d="M-40 1400 C300 1330 760 1330 1120 1400 L1120 1960 L-40 1960 Z" fill="#5e6a5a"/><path d="M-40 1400 C300 1330 760 1330 1120 1400" stroke="#6dff9a" stroke-width="6" opacity=".8"/>'
    s += tower(t, 640, 1380, 1.25, ph, FATHER)
    rise = 520 * ss(u)   # нырок: красная вода поднимается вокруг
    s += water_over(1700 - rise, t, .8, "#c03028")
    return doc(cam(s, 1.0 + .1 * u, -20 * u, 120 * u, rot=-2 + 2 * u), BG)


def s_inside(t, u, b):
    lt = t - b[1]; c1 = ck(b, 1); weak = max(0.0, 1 - (t - c1) / 3.2) if t > c1 else 1
    hit = lt % .8; kn = math.exp(-hit * 12) * weak
    s = well_inside(t, knock=kn, light=.6)
    s += dust(t, 9, 40, 200, 880, 450, 1300, .3 + .7 * kn)
    s += closeup(HERO, 520, 1060, 3.0, face="worried", up=10, blink=True)
    n = 9 + min(2, int((t - ck(b, 2)) / .6)) if t > ck(b, 2) else None
    if n:
        s += big(str(n), 680, 160, "#ffffff", .8)
    return doc(cam(s, 1.0 + .08 * u, 6 * kn * math.sin(hit * 80), 0), BG)


def s_empty(t, u, b):
    lt = t - b[1]; c1 = ck(b, 1)
    if t < c1:
        k = (t - b[1]) / (c1 - b[1])
        return doc(cam(well_inside(t, lift=k), 1.0 + .2 * k), BG)
    k = t - c1
    s = cached("em_sky", lambda: sea(700, 0)) + waves(700, t)
    s += cached("em_hex", lambda: hexes(hy=700, hcam=6.5, zmin=2.2, zmax=28, R=2.4, seed=12))
    s += tower(t, 860, 1150, .55, .15 * math.sin(k * 2.2), None)   # верёвка качается, звонаря нет
    s += '<ellipse cx="420" cy="1560" rx="300" ry="96" fill="#0a060a"/><ellipse cx="760" cy="1520" rx="260" ry="90" fill="#8a8a86"/><ellipse cx="760" cy="1510" rx="210" ry="70" fill="#a4a49e"/>'
    s += person(420, 1640 - 220 * ss(k / 1.2), 1.15, dict(arms=((-150, 20), (-140, 10)) if k < 1.2 else None, face="worried", up=-5), HERO, d=1 if k < 2 else -1)
    s += '<path d="M-40 1640 L1120 1640 L1120 1960 L-40 1960 Z" fill="#0a060a" opacity="0"/>'
    return doc(cam(s, 1.08 - .08 * ss(k / 3), 40 * math.sin(k * .6), 0), BG)


def s_early(t, u, b):
    lt = t - b[1]; c1, c2, c3 = ck(b, 1), ck(b, 2), ck(b, 3)
    dv = ss((t - c1) / 1.4) if t > c1 else 0
    s = big_turtle(t, dive=dv * .45, lights=1.0, run=dv > 0, people=True)
    s += f'<rect width="1080" height="1920" fill="#ff2a1a" opacity="{.16 * (1 + math.sin(lt * 9)) * dv:.2f}"/>'
    if t > c2:
        s += f'<rect x="240" y="200" width="600" height="300" rx="30" fill="#14101a" opacity="{.8 * ap(t, c2):.2f}"/>'
        s += big("ДЕНЬ 37 / 40", 330, 80, "#ffffff", ap(t, c2)) + big("−3 ДНЯ", 450, 100, "#ff5a3a", ap(t, c2 + .3))
    if t > c3:
        a = ap(t, c3)
        s += f'<g opacity="{a:.2f}">{bell_svg(540, 1150, .9, 0)}<circle cx="540" cy="1250" r="170" fill="none" stroke="#e8443a" stroke-width="16"/><line x1="420" y1="1130" x2="660" y2="1370" stroke="#e8443a" stroke-width="16"/></g>'
    return doc(cam(s, 1.0 + .05 * u, 5 * math.sin(lt * 23) * dv, 0), BG)


def s_fire(t, u, b):
    lt = t - b[1]; c1, c2 = ck(b, 1), ck(b, 2)
    if t < c2 + 1.2:
        k = ss((t - b[1]) / (c1 - b[1] + .6))
        s = big_turtle(t, lights=1.0)
        R = lambda X, Y: (TX + X * TS, TY + Y * TS)
        if t > c1:   # запретный шов вокруг шеи
            p = .5 + .5 * math.sin((t - c1) * 6)
            nx, ny = R(760, -40)
            s += f'<ellipse cx="{nx:.0f}" cy="{ny:.0f}" rx="{44 * TS:.0f}" ry="{88 * TS:.0f}" fill="none" stroke="{LICH}" stroke-width="{6 + 6 * p:.0f}" opacity=".9" filter="url(#b6)"/>'
            s += f'<ellipse cx="{nx:.0f}" cy="{ny:.0f}" rx="{44 * TS:.0f}" ry="{88 * TS:.0f}" fill="none" stroke="#e8fff0" stroke-width="3"/>'
        if t > c2 - .2:
            f = ap(t, c2 - .2, .5); fl = 1 + .2 * math.sin(lt * 13) + .1 * math.sin(lt * 7.3)
            fx, fy = R(870, -128); fx, fy = round(fx), round(fy)
            s += (f'<circle cx="{fx}" cy="{fy}" r="{70 * fl * f:.0f}" fill="#ff9a3a" opacity=".55" filter="url(#b14)"/>'
                  f'<path d="M{fx - 14} {fy + 6} C{fx - 20} {fy - 10} {fx - 4 + 4 * math.sin(lt * 11):.0f} {fy - 22} {fx:.0f} {fy - 44 * fl * f:.0f} C{fx + 6} {fy - 20} {fx + 20} {fy - 8} {fx + 14} {fy + 6} Z" fill="#ff8a2a"/>'
                  f'<path d="M{fx - 7} {fy + 6} C{fx - 10} {fy - 4} {fx - 2} {fy - 12} {fx:.0f} {fy - 26 * fl * f:.0f} C{fx + 3} {fy - 12} {fx + 10} {fy - 4} {fx + 7} {fy + 6} Z" fill="#ffe08a"/>')
        tx, ty = R(800, -140)
        z = 1 + 2.2 * k
        return doc(f'<g transform="translate(540 960) scale({z:.3f}) translate({-(540 + (tx - 540) * k):.0f} {-(960 + (ty - 960) * k):.0f})">{s}</g>', BG)
    # Мирон на краю панциря смотрит на огонь, свет на лице
    k = t - c2 - 1.2; fl = 1 + .15 * math.sin(lt * 13)
    s = '<defs><linearGradient id="nt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1828"/><stop offset="1" stop-color="#6a3040"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#nt)"/>'
    s += f'<circle cx="980" cy="640" r="{220 * fl:.0f}" fill="#ff8a2a" opacity=".35" filter="url(#b14)"/><circle cx="980" cy="640" r="18" fill="#ffe08a"/>'
    s += closeup(HERO, 420, 900, 2.6, face="worried", up=4)
    s += f'<defs><linearGradient id="fg" x1="0" y1="0" x2="1" y2="0"><stop offset=".3" stop-color="#ff8a2a" stop-opacity="0"/><stop offset="1" stop-color="#ff8a2a" stop-opacity="{.3 * fl:.2f}"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#fg)"/>'
    return doc(cam(s, 1.0 + .06 * ss(k / 2), 0, 0), BG)


SC = {"hook": s_hook, "miron": s_miron, "scale": s_scale, "ocean": s_ocean, "dive": s_dive, "bell": s_bell, "well": s_well,
      "rules": s_rules, "father": s_father, "inside": s_inside, "empty": s_empty, "early": s_early, "fire": s_fire}


def frame(t):
    return assemble(t, TL, SC, title="ГОРОД НА СПИНЕ ЧЕРЕПАХИ")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "cherepaha-1.mp4"), os.path.join(HERE, "vframes"))
