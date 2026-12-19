#!/usr/bin/env python3
"""«Под крылом Дракона», серия 1: анимация v2. Люди в полный рост, лица в три четверти, улица в перспективе,
Дракон сбоку, на каждой фразе своё действие. Голоса пока нет, тайминг по слогам."""
import math, os, random, sys
_H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _H); sys.path.insert(0, os.path.join(_H, "..", "hero"))
from frames import feather, skyline, BG
from art import ceiling, street, dragon_side
from scene3d import street_scene, ropes, big_feather, W as SW, HC
from persp import Cam, runner
from person import person, sil, folk, HERO
from story_common import doc, FONT, ruler, SK, grip
from story_video import timeline, ss, cam, assemble, main
HERE = _H

BEATS = [
    ("hook", "Упало перо. / *Третье* за шестьсот лет.", {"hud": "СЕГОДНЯ НОЧЬЮ"}),
    ("emil", "Меня зовут *Эмиль*, / мне пятнадцать. / Я живу под крылом *Дракона*.", {}),
    ("wing", "Оно закрывает небо / *шестьсот лет*. / Размах / *тридцать шесть километров*.", {}),
    ("scheme", "Свет идёт к нам / только по *шву*, / где крылья смыкаются.", {}),
    ("street", "Каждый полдень / по долине идёт *Белая Полоса* / шириной триста метров. / Три минуты на ней, / и *ожог*.", {"hud": ("ПОЛДЕНЬ", "БЕЛАЯ ПОЛОСА", "#e8a838")}),
    ("cellar", "Полоса идёт *двадцать пять минут*. / Мы сидим в подвалах / и ждём.", {"hud": "ПОДВАЛ"}),
    ("amber", "Всё остальное время / у нас *янтарный сумрак*. / Перья просвечивают, / как мёд.", {}),
    ("room", "Нас три тысячи. / В каждом доме есть / *комната без окон*, / на случай, / если над крышей / откроется щель.", {}),
    ("rules", "Три правила / знают даже дети. / Белая Полоса: / *в подвал*. / Не смотри вверх: / *щели слепят*. / И упавшее перо / *не трогай*. / Оно принадлежит Дракону.", {}),
    ("mama", "Моя мама, *Рада*, / мерщица. / *Девять лет* / она каждое утро / измеряет шов линейкой / и записывает в тетрадь.", {"hud": ("УТРО", "МАМА РАДА", "#e8a838")}),
    ("nobody", "Тетрадь никто не читает: / что может измениться / *за ночь*?", {}),
    ("fall", "Сегодня ночью / упало перо / *размером с улицу*.", {"hud": "НОЧЬ"}),
    ("end", "Мама вышла на крышу / с линейкой. / И вернулась, / *не записав* / *ни одной цифры*.", {"hud": "УТРО"}),
]
TL, TOTAL = timeline(BEATS)
C = {}
RADA = dict(folk(5), jacket="#8a3a3a", jacket_d="#6a2828", hair="#2a1c1a", bun=True, skin="#d9a882", skin_d="#b98466", scarf="#d8c8a8", patch="#c8963e")


def cached(k, fn):
    if k not in C:
        C[k] = fn()
    return C[k]


def ap(t, t0, d=.35):
    return ss((t - t0) / d)


def ck(b, i):
    return b[4][min(i, len(b[4]) - 1)][0]


def closeup(c, x, yhead, s, **pose):
    return person(x, yhead + 560 * s, s, pose, c)


def big(txt, y, size, col="#ffd596", a=1.0, sc=1.0, x=540):
    if a <= 0:
        return ""
    return (f'<g opacity="{a:.2f}" transform="translate({x} {y}) scale({sc:.2f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" '
            f'style="paint-order:stroke" stroke="#2a1020" stroke-width="{size // 9}">{txt}</text></g>')


def motes(t, n, seed, y0=0, y1=1500, col="#fff4d0", sp=30):
    r = random.Random(seed); o = ""
    for k in range(n):
        x = r.uniform(0, 1080) + 30 * math.sin(t * .7 + k); y = (r.uniform(y0, y1) - t * sp * r.uniform(.4, 1.2)) % (y1 - y0) + y0
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2, 5):.1f}" fill="{col}" opacity="{r.uniform(.3, .8):.2f}"/>'
    return o


CAM = Cam(540, 1040, 1000, 1.7)
CAMN = Cam(540, 420, 900, 22.0)     # высокая камера (второй этаж) для гигантского пера


def city_street(night=False, t=0.0, cam=None):
    cam = cam or CAM
    return cached(f"street{night}{cam.vy}{cam.h}", lambda: street_scene(cam, 0, night)) + ropes(cam, t, night)


def walkers(lt, n, seed, zr=(6, 70), cam=None, up=0.0, face="calm", stand=False):
    """Прохожие идут вдоль улицы со скоростью шага от начала сцены (lt — время внутри сцены): за сцену проходят
    5-10 м, никто не появляется и не исчезает. Идущие к камере стартуют дальше, чтобы не упереться в неё."""
    cam = cam or CAM; r = random.Random(seed); ppl = []
    for k in range(n):
        X = r.uniform(-SW + 1.8, SW - 1.8); Z0 = r.uniform(*zr); dz = r.choice((-1, 1))
        if dz < 0:
            Z0 = max(Z0, zr[0] + 12)
        if stand:
            Z, ph = Z0, None
        else:
            _, Z, ph = runner(lt, 0, 0, Z0, 0, dz, run=False)
        ppl.append((Z, X, k, dz, ph))
    o = ""
    for Z, X, k, dz, ph in sorted(ppl, key=lambda q: -q[0]):
        o += cam.man(X, Z, dict(walk=ph, up=up, face=face), folk(k + seed), d=1 if (X < 0) else -1)
    return o


def flee(t, t0, n, seed, cam=None, zr=(5, 40)):
    """Бегут к открытым дверям в стенах улицы со скоростью бега и входят в проём: тело обрезается плоскостью фасада."""
    cam = cam or CAM; r = random.Random(seed); ppl = []; doors = ""
    for k in range(n):
        X0 = r.uniform(-SW + 2, SW - 2); Z0 = r.uniform(*zr); side = -1 if X0 < 0 else 1
        Zd = max(3.0, Z0 - r.uniform(1, 6)); Xw = side * SW
        Xd = side * (SW + 1.2)                                  # точка за порогом
        dist = math.hypot(Xd - X0, Zd - Z0)
        dq = [(Xw, 0, Zd - .6), (Xw, 2.2, Zd - .6), (Xw, 2.2, Zd + .6), (Xw, 0, Zd + .6)]
        doors += cam.poly(dq, fill="#140a0c") + cam.poly([(Xw, 0, Zd - .6), (Xw, 2.2, Zd - .6), (Xw + side * .02, 2.2, Zd - 1.5), (Xw + side * .02, 0, Zd - 1.5)], fill="#6a4030")
        X, Z, ph = runner(t, t0 + k * .05, X0, Z0, Xd - X0, Zd - Z0, run=True)
        if math.hypot(X - X0, Z - Z0) >= dist:
            continue                                            # уже внутри дома
        ppl.append((Z, X, k, side, ph, Zd))
    o = doors
    for Z, X, k, side, ph, Zd in sorted(ppl, key=lambda q: -q[0]):
        xw, _ = cam.p(side * SW, 0, Z)
        cid = f"fl{seed}_{k}"
        clip = (f'<rect x="-2000" y="-2000" width="{xw + 2000:.0f}" height="6000"/>' if side > 0 else f'<rect x="{xw:.0f}" y="-2000" width="4000" height="6000"/>')
        o += f'<defs><clipPath id="{cid}">{clip}</clipPath></defs><g clip-path="url(#{cid})">'
        o += cam.man(X, Z, dict(walk=ph, run=True, face="scared"), folk(k + seed), d=side) + '</g>'
    return o


def valley(t, wing=1.0, lights=0.0):
    s = '<defs><linearGradient id="vsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6c890"/><stop offset="1" stop-color="#e88a4a"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#vsky)"/>'
    s += dragon_side(t, 220, 1450, .5, wing=wing)
    s += cached("vcity", lambda: skyline(1460, 3, n=14, col="#5a2a2a", hmin=30, hmax=90, win=False))
    if lights:
        r = random.Random(1)
        s += "".join(f'<rect x="{r.uniform(0, 1060):.0f}" y="{r.uniform(1390, 1440):.0f}" width="6" height="6" fill="#ffd27a" opacity="{lights * r.uniform(.5, 1):.2f}"/>' for _ in range(70))
    s += '<rect y="1450" width="1080" height="500" fill="#3a1e26"/>'
    return s


def crowd(t, n, seed, y0, y1, up=25, walk=False, run_to=None, lt=0.0):
    o = ""; r = random.Random(seed); items = []
    for k in range(n):
        x = r.uniform(80, 1000); y = r.uniform(y0, y1); items.append((y, x, k))
    for y, x, k in sorted(items):
        sc = .35 + (y - 820) / 1100 * 1.0
        if run_to is not None:
            tx = run_to(x); p = ss(lt / 2.2 - k * .03)
            x = x + (tx - x) * p
            o += person(x, y, sc, dict(walk=(lt * 1.6 + k / n) % 1, run=True, face="scared"), folk(k + seed), d=1 if tx > x else -1)
        else:
            o += person(x, y, sc, dict(walk=((lt * .8 + k / n) % 1) if walk else None, up=up, face="worried"), folk(k + seed), d=1 if k % 2 else -1)
    return o


# ---------- сцены ----------
def s_hook(t, u, b):
    lt = t - b[1]
    s = city_street(t=t)
    e = min(1, lt / 3.2)
    Y = 26 - 25 * e; Z0 = 34 - 4 * e
    sx, sy = CAM.p(0, 0, Z0); kk = CAM.k(Z0)       # тень пера растёт на мостовой
    s += f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="{7 * kk * (.4 + .6 * e):.0f}" ry="{1.2 * kk * (.4 + .6 * e):.0f}" fill="#1a0a10" opacity="{.15 + .35 * e:.2f}"/>'
    s += walkers(t - b[1], 14, 3, (6, 60), up=22, face="worried", stand=True)
    s += big_feather(CAM, 1.5 * math.sin(lt * 1.4) * (1 - e), Z0, 42, 11.5, Y=Y, pitch=.12 * math.sin(lt * 2.2) * (1 - e), yaw=.25 * math.sin(lt * .9) * (1 - e), roll=.25 * math.sin(lt * 1.7) * (1 - e))
    s += motes(t, 30, 1, sp=-40)
    s = cam(s, 1.06 - .04 * u, 0, -40 + 80 * ss(u))
    if lt < .35:
        s += f'<rect width="1080" height="1920" fill="#fffbe8" opacity="{.7 * (1 - lt / .35):.2f}"/>'
    return doc(s, BG)


def s_emil(t, u, b):
    lt = t - b[1]; t2 = ck(b, 2)
    if t < t2:
        s = city_street(t=t) + motes(t, 30, 2, sp=-25)
        s += walkers(t - b[1], 10, 9, (8, 70))
        s += closeup(HERO, 540, 1020, 2.4, face="calm", up=14 + 6 * math.sin(lt * 1.2), blink=(lt % 2.6) < .12)
        return doc(cam(s, 1.0 + .05 * u, 0, 0), BG)
    k = ss((t - t2) / max(.6, b[2] - t2 - .2))   # отъезд: город под крылом Дракона
    s = valley(t, lights=.6)
    z = 5.5 - 4.5 * k; tx, ty = 600, 1420
    return doc(f'<g transform="translate(540 {960 + 300 * (1 - k):.0f}) scale({z:.3f}) translate({-(tx + (540 - tx) * k):.0f} {-(ty + (960 - ty) * k):.0f})">{s}</g>', BG)


def s_wing(t, u, b):
    lt = t - b[1]
    s = valley(t, wing=1 + .3 * math.sin(lt * .8))
    a1 = ap(t, ck(b, 1)); a3 = ap(t, ck(b, 3))
    s += big("600", 380, 220, "#fff4dc", a1, .7 + .3 * a1) + big("ЛЕТ БЕЗ НЕБА", 460, 64, "#ffffff", a1)
    if a3 > 0:   # размах: линия вдоль крыла
        w = 520 * a3
        s += (f'<g opacity="{a3:.2f}"><path d="M{540 - w:.0f} 620 L{540 + w:.0f} 620 M{540 - w:.0f} 590 L{540 - w:.0f} 650 M{540 + w:.0f} 590 L{540 + w:.0f} 650" stroke="#ffffff" stroke-width="8"/></g>')
        s += big("36 КМ", 590, 80, "#ffffff", a3)
    return doc(cam(s, 1.06 - .06 * u, 30 - 60 * u, 0), BG)


def s_scheme(t, u, b):
    lt = t - b[1]
    s = '<rect width="1080" height="1920" fill="#1a1626"/>'
    s += big("КАК УСТРОЕН ГОРОД", 210, 64, "#f0e8d8", ap(t, b[1], .3))
    w = ss(lt / .7)
    lw = "M540 330 C330 320 150 420 40 700 L120 700 C220 520 380 440 520 420 Z"; rw = "M540 330 C750 320 930 420 1040 700 L960 700 C860 520 700 440 560 420 Z"
    for d, sg in ((lw, -1), (rw, 1)):
        s += f'<g transform="translate({sg * 500 * (1 - w):.0f} 0)"><path d="{d}" fill="#e48a3a" stroke="#ffd596" stroke-width="4"/></g>'
    g = ss((t - ck(b, 1)) / .8)
    if g > 0:
        yb = 424 + 686 * g; xh = 18 + 132 * g
        s += '<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe8" stop-opacity=".98"/><stop offset="1" stop-color="#fff0c0" stop-opacity=".5"/></linearGradient></defs>'
        s += f'<path d="M522 424 L558 424 L{540 + xh:.0f} {yb:.0f} L{540 - xh:.0f} {yb:.0f} Z" fill="url(#bm)"/>'
    s += cached("sch_city", lambda: skyline(1110, 11, n=16, col="#7a4a3e", hmin=40, hmax=110, win=True)) + '<rect y="1110" width="1080" height="300" fill="#4a2a2a"/>'
    for k in range(7):   # человечки в долине: те, кто в луче, бегут прочь
        x = 120 + k * 140; inb = abs(x - 540) < 150 * g
        s += person(x + (80 if x > 540 else -80) * (1 if inb else 0) * ss((t - ck(b, 2)) / .8), 1300, .22, dict(walk=(lt * 2 + k / 7) % 1 if inb else None, run=inb), folk(k), d=1 if x > 540 else -1)
    s += big("ШОВ", 360, 54, "#ffffff", ap(t, ck(b, 1)), x=760)
    return doc(cam(s, 1.0 + .05 * u), BG)


def s_street(t, u, b):
    lt = t - b[1]; c3 = ck(b, 3)
    if t < c3:   # Белая Полоса идёт по улице к нам стеной света, люди бегут в двери
        s = city_street(t=t)
        q = ss((t - b[1]) / (c3 - b[1]))
        Zb = 160 * (1 - q) + 7 * q
        a0, b0 = CAM.p(-SW - 6, 0, Zb), CAM.p(SW + 6, 0, Zb); c0, d0 = CAM.p(SW + 6, HC, Zb), CAM.p(-SW - 6, HC, Zb)
        s += f'<polygon points="{a0[0]:.0f},{a0[1]:.0f} {b0[0]:.0f},{b0[1]:.0f} {c0[0]:.0f},{c0[1]:.0f} {d0[0]:.0f},{d0[1]:.0f}" fill="#fffbe8" opacity=".97"/>'
        s += f'<polygon points="{a0[0]:.0f},{a0[1]:.0f} {b0[0]:.0f},{b0[1]:.0f} {c0[0]:.0f},{c0[1]:.0f} {d0[0]:.0f},{d0[1]:.0f}" fill="#fffbe8" opacity=".6" filter="url(#b14)" transform="translate(0 {30 * (1 - q):.0f})"/>'
        g1, g2 = CAM.p(-SW, 0, Zb - 25), CAM.p(SW, 0, Zb - 25)
        s += f'<polygon points="{g1[0]:.0f},{g1[1]:.0f} {g2[0]:.0f},{g2[1]:.0f} {b0[0]:.0f},{b0[1]:.0f} {a0[0]:.0f},{a0[1]:.0f}" fill="#fff4d0" opacity=".25"/>'
        s += flee(t, b[1] + .3, 14, 4, zr=(5, min(60, Zb - 2)))
        return doc(cam(s, 1.04 + .04 * u, 4 * math.sin(lt * 21) * ss(u), 0), BG)
    # три минуты на свету: рука краснеет
    k = t - c3
    s = '<rect width="1080" height="1920" fill="#fffaf0"/>'
    red = min(1, k / 2.4)
    col = f"rgb({int(217 + 30 * red)},{int(168 - 90 * red)},{int(130 - 80 * red)})"
    s += (f'<g transform="translate(560 1150) rotate(-20) scale(1.7)"><path d="M-60 700 L60 700 L70 120 L-74 120 Z" fill="#6f8f64"/><path d="M-70 130 C-76 70 -72 20 -64 -10 L66 -10 C74 30 76 80 66 130 Z" fill="{col}"/>'
          + "".join(f'<path d="M{fx - w / 2} 0 L{fx - w / 2 + 3} {-fl} Q{fx} {-fl - 22} {fx + w / 2 - 3} {-fl} L{fx + w / 2} 0 Z" fill="{col}"/>' for fx, fl, w in ((-52, 150, 30), (-18, 178, 32), (16, 172, 32), (50, 140, 28))) + '</g>')
    sec = max(0, 180 - int(180 * k / 2.4))
    s += big(f"{sec // 60}:{sec % 60:02d}", 520, 200, "#e8443a")
    for j in range(6):
        tt = (k * .7 + j / 6) % 1
        s += f'<circle cx="{560 + 60 * math.sin(j * 2):.0f}" cy="{900 - 400 * tt:.0f}" r="{20 + 40 * tt:.0f}" fill="#f0e0d0" opacity="{.4 * red * (1 - tt):.2f}" filter="url(#b14)"/>'
    return doc(cam(s, 1.0 + .06 * k / 3), BG)


def s_cellar(t, u, b):
    lt = t - b[1]
    s = cached("cellar", lambda: '<rect width="1080" height="1920" fill="#1a0c12"/>' + "".join(
        f'<rect x="{c * 170 - (r_ % 2) * 85}" y="{r_ * 110}" width="166" height="106" fill="#4a2a2a" opacity=".45" stroke="#120608" stroke-width="3"/>' for r_ in range(18) for c in range(8)))
    gx = -300 + 1700 * u
    s += '<rect x="240" y="120" width="600" height="110" fill="#0a0408"/><defs><clipPath id="gc"><rect x="250" y="130" width="580" height="90"/></clipPath></defs>'
    s += f'<g clip-path="url(#gc)"><rect x="{gx - 160:.0f}" y="130" width="320" height="90" fill="#fffbe8"/></g>' + "".join(f'<rect x="{250 + k * 46}" y="130" width="12" height="90" fill="#2a2a30"/>' for k in range(13))
    if 250 < gx < 830:
        s += f'<path d="M{gx - 120:.0f} 220 L{gx + 120:.0f} 220 L{gx + 330:.0f} 1500 L{gx - 330:.0f} 1500 Z" fill="#fff0c0" opacity=".14"/>'
    s += motes(t, 30, 5, 220, 1300, "#ffe8b0", 12)
    s += '<path d="M-20 1500 L1100 1500 L1100 1920 L-20 1920 Z" fill="#120608"/>'
    # семья сидит на скамье, свет проходит по лицам
    for k, (x, c, sc, f) in enumerate(((220, RADA, 1.05, "worried"), (420, folk(7), 1.0, "calm"), (640, HERO, 1.0, "calm"), (840, dict(folk(8), bun=True), .8, "worried"))):
        lit = math.exp(-((x - gx) / 200) ** 2)
        s += person(x, 1560, sc, dict(arms=((-40, -70), (-30, -80)), up=8, face=f, blink=(lt + k) % 3 < .12), c, d=1 if k < 2 else -1)
    rem = max(0, 25 * 60 * (1 - u)); m, sec = int(rem // 60), int(rem % 60)
    s += big(f"{m:02d}:{sec:02d}", 560, 190, "#ffd596")
    return doc(cam(s, 1.0 + .06 * u), BG)


def s_amber(t, u, b):
    lt = t - b[1]
    s = city_street(t=t)
    s += f'<rect width="1080" height="{CAM.vy:.0f}" fill="#ffd27a" opacity="{.12 + .08 * math.sin(lt * 1.5):.2f}"/>'
    s += walkers(t - b[1], 22, 60, (5, 90), up=(18 if t > ck(b, 2) else 0))
    s += motes(t, 50, 6, col="#ffe4a0", sp=15)
    return doc(cam(s, 1.06, 40 - 80 * u, -20 * u), BG)


def s_room(t, u, b):
    lt = t - b[1]; c1, c4 = ck(b, 1), ck(b, 4)
    if t < c1:   # «нас три тысячи»: город под крылом, огни
        s = valley(t, lights=1.0)
        s += big("3 000", 640, 200, "#ffffff", ap(t, b[1] + .1), 1) + big("ЧЕЛОВЕК", 720, 64, "#ffcf4a", ap(t, b[1] + .3))
        return doc(cam(s, 1.3 - .2 * u, 0, -200), BG)
    if t < c4:   # комната без окон: заслонка, лампа, матрасы
        s = '<defs><radialGradient id="lg5" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#ffcf7a"/><stop offset=".45" stop-color="#b8602e"/><stop offset="1" stop-color="#2a1218"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#lg5)"/>'
        s += cached("rbricks", lambda: "".join(f'<rect x="{c * 170 - (r_ % 2) * 85}" y="{r_ * 110}" width="166" height="106" fill="#7a4838" opacity=".35" stroke="#2a1218" stroke-width="3"/>' for r_ in range(11) for c in range(8)))
        s += '<rect x="130" y="380" width="360" height="680" rx="14" fill="#3a3a44"/><rect x="150" y="400" width="320" height="640" rx="8" fill="#52525e"/><rect x="260" y="720" width="100" height="26" rx="8" fill="#ffcf4a"/>'
        a = math.radians(10 * math.sin(lt * 1.7)); lx = 760 + 260 * math.sin(a); ly = 300 * math.cos(a)
        s += f'<line x1="760" y1="0" x2="{lx:.0f}" y2="{ly - 40:.0f}" stroke="#2a1218" stroke-width="5"/><circle cx="{lx:.0f}" cy="{ly:.0f}" r="210" fill="#ffd27a" opacity=".28" filter="url(#b14)"/><circle cx="{lx:.0f}" cy="{ly:.0f}" r="46" fill="#fff0c0"/>'
        s += '<path d="M-20 1160 L1100 1160 L1100 1920 L-20 1920 Z" fill="#3a1e22"/>'
        s += person(780, 1500, 1.2, dict(face="calm", up=-5, arms=((20, -30), (10, -20))), RADA, d=-1)
        s += person(420, 1560, 1.25, dict(face="calm", up=0), HERO)
        return doc(cam(s, 1.08 - .08 * ss((t - c1) / (c4 - c1))), BG)
    # «откроется щель»: над крышами вспыхивает трещина, люди бегут в дом
    k = t - c4
    s = city_street(t=t)
    w = 6 + 60 * ss(k / .8)
    s += f'<path d="M{700 - w:.0f} 0 L{700 + w:.0f} 0 L{640 + w * 2:.0f} 800 L{640 - w * 2:.0f} 800 Z" fill="#fffbe8" opacity=".9"/><path d="M{700 - w * 3:.0f} 0 L{700 + w * 3:.0f} 0 L{640 + w * 8:.0f} 1900 L{640 - w * 8:.0f} 1900 Z" fill="#fffbe8" opacity=".25"/>'
    s += flee(t, c4 + .2, 12, 12)
    s += f'<rect width="1080" height="1920" fill="#fffbe8" opacity="{.5 * math.exp(-k * 4):.2f}"/>'
    return doc(cam(s, 1.04, 6 * math.sin(k * 30) * math.exp(-k * 2), 0), BG)


def s_rules(t, u, b):
    lt = t - b[1]; c2, c4, c6 = ck(b, 2), ck(b, 4), ck(b, 6)
    if t < c2:
        s = city_street(t=t)
        for k in range(5):
            hop = 30 * max(0, math.sin(lt * 6 + k))
            s += person(170 + k * 185, 1520 - hop, .75, dict(arms=((-150, -20), (-160, 10)) if (int(lt * 3) + k) % 2 else None), folk(k + 70), d=1 if k < 3 else -1)
        s += big("ТРИ ПРАВИЛА", 1080, 120, "#ffd596", ap(t, b[1] + .1))
        return doc(cam(s, 1.04 - .04 * u), BG)
    if t < c4:   # 1: Белая Полоса — прыгаем в подвал
        k = t - c2
        s = '<rect width="1080" height="1920" fill="#fffaf0"/><path d="M-40 1300 L1120 1300 L1120 1960 L-40 1960 Z" fill="#8a6a5a"/>'
        s += '<path d="M340 1300 L740 1300 L700 1500 L380 1500 Z" fill="#12080e"/>' + "".join(f'<path d="M{360 + j * 10} {1330 + j * 34} L{720 - j * 10} {1330 + j * 34}" stroke="#4a2a30" stroke-width="6"/>' for j in range(5))
        p = ss(k / 1.2)
        s += person(200 + 340 * p, 1300 + 260 * max(0, p - .7) / .3, 1.0, dict(walk=(k * 1.8) % 1, run=True, face="scared"), HERO)
        s += big("1 · БЕЛАЯ ПОЛОСА: В ПОДВАЛ", 300, 64, "#c8602a")
        return doc(cam(s, 1.0), BG)
    if t < c6:   # 2: не смотри вверх — вспышка, герой закрывает глаза
        k = t - c4
        s = city_street(t=t)
        fl = math.exp(-((k - .6) / .25) ** 2)
        cover = k > .7
        s += closeup(HERO, 540, 1000, 2.3, face="scared" if cover else "calm", up=30 if not cover else 5, blink=cover,
                     arms=((-150, -40), (-140, -40)) if cover else None)
        s += f'<rect width="1080" height="1920" fill="#ffffff" opacity="{.9 * fl:.2f}"/>'
        s += big("2 · НЕ СМОТРИ ВВЕРХ", 300, 70, "#ffffff")
        return doc(cam(s, 1.0 + .05 * k), BG)
    # 3: перо не трогай — рука тянется и замирает
    k = t - c6
    s = '<defs><radialGradient id="fr" cx="50%" cy="55%" r="60%"><stop offset="0" stop-color="#6a3a34"/><stop offset="1" stop-color="#1a0a10"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#fr)"/>'
    glow = .5 + .5 * math.sin(k * 4)
    s += f'<circle cx="540" cy="1150" r="{300 + 30 * glow:.0f}" fill="#ffd596" opacity=".18" filter="url(#b14)"/>' + feather(340, 1220, 520, 200, -78, op=.95)
    reach = 260 * ss(k / 1.0) - 120 * ss((k - 1.3) / .4)
    s += (f'<g transform="translate({1180 - reach:.0f} 1000) rotate(-100)"><path d="M-46 420 L46 420 L58 120 L-62 120 Z" fill="#6f8f64"/><path d="M-70 130 C-76 80 -72 40 -64 10 L66 10 C74 50 76 90 66 130 Z" fill="{SK}"/>'
          + "".join(f'<path d="M{fx - w / 2} 20 L{fx - w / 2 + 3} {-fl} Q{fx} {-fl - 22} {fx + w / 2 - 3} {-fl} L{fx + w / 2} 20 Z" fill="{SK}"/>' for fx, fl, w in ((-52, 130, 30), (-18, 160, 32), (16, 154, 32), (50, 120, 28))) + '</g>')
    s += big("3 · ПЕРО НЕ ТРОГАЙ", 300, 70, "#ffd596")
    return doc(cam(s, 1.02 + .03 * glow), BG)


def s_mama(t, u, b):
    lt = t - b[1]; c4 = ck(b, 4)
    if t < c4:   # Рада на крыше утром поднимает линейку к шву
        s = cached("mama_top", lambda: ceiling(0, 900, seam_x=600, gap=8))
        s += cached("mama_roofs", lambda: skyline(1150, 21, n=12, col="#6a3a34", hmin=60, hmax=180, win=True) + skyline(1350, 22, n=10, col="#4a2630", hmin=60, hmax=140))
        s += '<path d="M-40 1400 L1120 1360 L1120 1960 L-40 1960 Z" fill="#5e3430"/><path d="M-40 1400 L1120 1360" stroke="#ffcf8a" stroke-width="4" opacity=".7"/>'
        raise_ = ss((t - ck(b, 2)) / 1.2)
        s += person(470, 1640, 1.3, dict(up=10 + 25 * raise_, face="calm", arms=((-90 - 70 * raise_, -20), (-60 - 80 * raise_, -10))), RADA)
        rx, ry = 470 - 30, 1640 - 1.3 * 470 - 260 * raise_
        s += f'<g transform="translate({rx:.0f} {ry:.0f}) rotate({-10 + 10 * raise_:.1f})">{ruler(0, -420, 460)}</g>'
        return doc(cam(s, 1.06 - .06 * u, 0, 40 * u), BG)
    # тетрадь: строчки «1 мм» пишутся одна за другой
    k = t - c4
    s = '<rect width="1080" height="1920" fill="#3a1e1a"/><g transform="translate(540 980) rotate(-3)"><rect x="-420" y="-460" width="840" height="920" rx="14" fill="#efe0b0" stroke="#7a5a3a" stroke-width="5"/>'
    n = min(9, 1 + int(k / .3))
    for j in range(10):
        s += f'<line x1="-360" y1="{-380 + j * 80}" x2="380" y2="{-380 + j * 80}" stroke="#c8b888" stroke-width="3"/>'
        if j < n:
            s += f'<text x="-350" y="{-392 + j * 80}" font-family="{FONT}" font-weight="700" font-size="50" fill="#4a3220">ГОД {j + 1} · 1 мм</text>'
    py = -392 + (n - 1) * 80
    s += f'<g transform="translate({60 + 60 * math.sin(k * 9):.0f} {py - 20}) rotate(35)"><rect x="-16" y="-300" width="32" height="300" fill="#c8a040"/><path d="M-16 0 L16 0 L0 40 Z" fill="#e8c890"/></g></g>'
    return doc(cam(s, 1.0 + .05 * k), BG)


def s_nobody(t, u, b):
    lt = t - b[1]
    s = city_street(t=t)
    s += walkers(t - b[1], 16, 80, (5, 80))
    s += CAM.man(-2.0, 3.2, dict(face="worried", arms=((-90, -10), (-30, -60))), RADA)
    x, y = CAM.p(-1.75, 1.15, 3.2); kk = CAM.k(3.2)
    s += f'<rect x="{x:.0f}" y="{y:.0f}" width="{.32 * kk:.0f}" height="{.24 * kk:.0f}" rx="6" fill="#efe0b0" stroke="#7a5a3a" stroke-width="4" transform="rotate(-10 {x:.0f} {y:.0f})"/>' 
    return doc(cam(s, 1.05 + .05 * u, -40 * u, 0), BG)


def s_fall(t, u, b):
    lt = t - b[1]; land = ck(b, 1) - b[1] + 1.0
    s = city_street(night=True, t=t, cam=CAMN)
    p = min(1, lt / land); e = p * p
    Y = 85 * (1 - e); pitch = 1.1 * (1 - e)
    dt = lt - land; shake = 0
    s += big_feather(CAMN, .5, 52, 70, 13.5, Y=Y, pitch=pitch, yaw=.06 + .25 * (1 - e))
    if dt > 0:
        k = min(1, dt / 1.4); shake = 24 * math.exp(-dt * 5) * math.sin(dt * 60)
        rr = random.Random(2)
        for j in range(70):   # пыль по всей длине пера
            Zp = rr.uniform(12, 80); Xp = rr.choice((-1, 1)) * rr.uniform(5, 7 + 6 * k); x, y = CAMN.p(Xp, 3 * k * rr.random(), Zp)
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{CAMN.k(Zp) * rr.uniform(.3, .9):.0f}" fill="#d8b890" opacity="{.6 * (1 - k):.2f}"/>'
    r = random.Random(5); ppl = []
    for k in range(16):   # крошечные люди у краёв улицы, после удара бегут в двери и скрываются в проёмах
        side = r.choice((-1, 1)); X0 = side * r.uniform(1.5, 5.5); Z0 = r.uniform(12, 80)
        if dt > 0:
            X, Z, ph = runner(t, b[1] + land, X0, Z0, side, 0, run=True)
            if abs(X) > SW + 1.0:
                continue
        else:
            X, Z, ph = X0, Z0, None
        ppl.append((Z, X, k, ph, side))
    for Z, X, k, ph, side in sorted(ppl, key=lambda q: -q[0]):
        if dt > 0:
            s += CAMN.poly([(side * SW, 0, Z - .6), (side * SW, 2.2, Z - .6), (side * SW, 2.2, Z + .6), (side * SW, 0, Z + .6)], fill="#140a0c")
        xw, _ = CAMN.p(side * SW, 0, Z); cid = f"fa{k}"
        clip = (f'<rect x="-2000" y="-2000" width="{xw + 2000:.0f}" height="6000"/>' if side > 0 else f'<rect x="{xw:.0f}" y="-2000" width="4000" height="6000"/>')
        s += f'<defs><clipPath id="{cid}">{clip}</clipPath></defs><g clip-path="url(#{cid})">'
        s += CAMN.man(X, Z, dict(walk=ph, run=ph is not None, up=25, face="scared"), folk(k + 90), d=side) + '</g>'
    return doc(cam(s, 1.0 + .04 * u, shake, shake * .5), BG)


def s_end(t, u, b):
    lt = t - b[1]; c1, c2, c3 = ck(b, 1), ck(b, 2), ck(b, 3)
    if t < c3:   # крыша под самым сводом: люк, Рада вылезает, тянет линейку к шву, шов шире линейки, спускается обратно
        gap = 26 + 110 * ss((t - c1) / 1.0) if t > c1 else 26
        s = ceiling(t, 1000, seam_x=560, gap=gap, glow=1.0 + .6 * (gap - 26) / 110)
        s += cached("end_roofs", lambda: skyline(1250, 21, n=12, col="#6a3a34", hmin=60, hmax=180, win=True))
        s += '<path d="M-40 1420 L1120 1380 L1120 1960 L-40 1960 Z" fill="#5e3430"/><path d="M-40 1420 L1120 1380" stroke="#8a5a4a" stroke-width="6"/>'
        for j in range(9):   # черепица
            s += f'<path d="M-40 {1470 + j * 55} L1120 {1432 + j * 55}" stroke="#4a2824" stroke-width="4" opacity=".7"/>'
        hx, hy = 470, 1640
        s += f'<path d="M{hx - 150} {hy - 10} L{hx + 150} {hy - 20} L{hx + 170} {hy + 50} L{hx - 170} {hy + 60} Z" fill="#140a0c"/>'   # проём люка
        s += f'<path d="M{hx + 150} {hy - 20} L{hx + 210} {hy - 200} L{hx + 230} {hy - 190} L{hx + 170} {hy + 50} Z" fill="#7a4a36"/>'  # откинутая крышка
        if t < c1:
            rise = ss((t - b[1]) / (c1 - b[1] - .2)); arms = ((-60, 60), (-50, 50)); rl = 0
        elif t < c2:
            rise = 1; arms = ((-172, 6), (20, 20)); rl = ss((t - c1) / .6)
        else:
            q = ss((t - c2) / (c3 - c2 - .1)); rise = 1 - q; arms = ((-172 + 150 * min(1, q * 2), 6), (20, 20)); rl = 1 - min(1, q * 2)
        sc = 1.3; py = hy + 30 + 520 * (1 - rise)
        s += f'<defs><clipPath id="hatch"><rect x="-200" y="-2000" width="1500" height="{hy + 30 + 2000}"/></clipPath></defs>'
        body = person(hx, py, sc, dict(up=34 if t > c1 else 0, face="scared" if t > c1 + .5 else "determined", arms=arms), RADA)
        if rl > 0:   # линейка в поднятой руке; до шва ей далеко
            sx, sy = hx - 12 * sc, py - (270 + 186) * sc
            tx, ty = sx, sy - 230 * sc * rl
            body += ruler(tx, ty - 460 * .9, 460, nums=False)
        s += f'<g clip-path="url(#hatch)">{body}</g>'
        if t > c1 + .4:   # подпись ширины шва
            a = ap(t, c1 + .4)
            s += f'<text x="560" y="330" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="60" fill="#fff" opacity="{a:.2f}" style="paint-order:stroke" stroke="#111" stroke-width="10">НЕ ИЗМЕРИТЬ</text>'
        return doc(cam(s, 1.0 + .08 * u, 0, 40 * u), BG)
    # тетрадь: ряды «1 мм», сегодняшняя клетка пустая; рука с карандашом дрожит над ней и не пишет
    k = t - c3
    s = '<rect width="1080" height="1920" fill="#2a1218"/><g transform="translate(540 900) rotate(-3)"><rect x="-420" y="-360" width="840" height="720" rx="14" fill="#efe0b0" stroke="#7a5a3a" stroke-width="5"/>'
    for j in range(8):
        s += f'<line x1="-360" y1="{-280 + j * 70}" x2="380" y2="{-280 + j * 70}" stroke="#c8b888" stroke-width="3"/>'
        if j < 6:
            s += f'<text x="-350" y="{-292 + j * 70}" font-family="{FONT}" font-weight="700" font-size="46" fill="#4a3220">ГОД {595 + j} · 1 мм</text>'
    s += '<rect x="-360" y="150" width="400" height="56" fill="none" stroke="#b8402a" stroke-width="6" stroke-dasharray="16 12"/>'
    s += '<text x="-350" y="138" font-family="FONT" font-weight="700" font-size="46" fill="#4a3220"></text>'.replace("FONT", FONT)
    j_ = (3 * math.sin(lt * 37) + 2 * math.sin(lt * 23)) * (1 - ss((k - 2.5) / 1.0)); lift = 60 * ss((k - 2.5) / 1.0)
    s += f'<g transform="translate({60 + j_:.1f} {120 + j_ * .6 - lift:.1f}) rotate(30)"><rect x="-14" y="-330" width="28" height="330" fill="#c8a040"/><rect x="-14" y="-330" width="10" height="330" fill="#e0c060"/><path d="M-14 0 L14 0 L0 38 Z" fill="#e8c890"/><path d="M-4 26 L4 26 L0 38 Z" fill="#3a2a20"/>{grip(0, -150, .55, 0)}</g>'
    s += '</g>'
    return doc(cam(s, 1.0 + .1 * ss(k / 3)), BG)


SC = {"hook": s_hook, "emil": s_emil, "wing": s_wing, "scheme": s_scheme, "street": s_street, "cellar": s_cellar, "amber": s_amber,
      "room": s_room, "rules": s_rules, "mama": s_mama, "nobody": s_nobody, "fall": s_fall, "end": s_end}


def frame(t):
    return assemble(t, TL, SC, title="ПОД КРЫЛОМ ДРАКОНА")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "drakon-1.mp4"), os.path.join(HERE, "vframes"))
