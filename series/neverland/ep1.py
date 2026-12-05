#!/usr/bin/env python3
"""«Обещанный Неверленд», серия 1 (глава 1), версия 2: подробные фоны (world.py), настоящая перспектива,
связный пересказ от третьего лица, 2–4 ракурса на сцену. Голоса пока нет: тайминг по слогам. Музыки нет."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "hero"))
import chars as C
import world as W
from persp import Cam
from story_common import doc, FONT
from story_video import timeline, ss, cam, assemble, main

BEATS = [
    ("hook", "Двенадцатого октября / Конни уезжала / в новую семью. / Через час / Эмма нашла её / *в кузове грузовика*. / *Мёртвой*.", {"hud": "12 ОКТЯБРЯ 2045"}),
    ("intro", "Приют *Грейс-Филд* / стоит посреди леса. / Здесь живут / *тридцать восемь* сирот, / от младенцев / до одиннадцатилетних. / Родителей у них нет. / Есть *Мама*: / так дети зовут Изабеллу, / свою воспитательницу.", {}),
    ("mama", "Она будит их по утрам, / кормит / и укладывает спать. / Дети её *обожают* / и верят ей / во всём.", {}),
    ("tests", "Каждое утро / начинается с *теста*, / длинного и трудного. / Лучше всех / пишут трое старших. / *Эмма*, / быстрая / и очень добрая. / *Норман*, / тихий гений. / *Рэй*, / книжный червь / и вечный скептик. / У всех троих / *300 баллов* / из трёхсот.", {}),
    ("rules", "После тестов / дети свободны. / Они носятся по лесу / и играют в догонялки. / Норман всегда побеждает: / он заранее / просчитывает ходы. / Правил всего два. / Не подходить *к воротам*. / И не заходить / *за ограду* в лесу.", {}),
    ("conny", "Иногда Мама объявляет, / что кому-то / нашли семью. / Сегодня это *Конни*. / Она сияет / и прижимает к себе / плюшевого *кролика*. / Вечером дети / прощаются с ней / у дверей, / и Мама уводит её / к воротам.", {"hud": "ВЕЧЕР"}),
    ("bunny", "А потом / Эмма замечает / на столе / *кролика* Конни. / Она не расставалась с ним / ни на минуту. / И забыла.", {}),
    ("decide", "Эмма и Норман / решают догнать её. / Для этого / придётся нарушить правило / и пойти / *к воротам*.", {"hud": "НОЧЬ"}),
    ("gate", "Ворота *открыты*. / За ними / стоит *грузовик*. / Вокруг / ни души. / Дети заглядывают / в кузов. / Там лежит *Конни*. / Неподвижная. / На груди / *красный цветок*.", {}),
    ("demons", "Сзади / *шаги*. / Эмма и Норман / прячутся / под грузовик. / К кузову подходят / *существа* / выше любого взрослого. / Они говорят / о вкусе. / И о том, / что лучшие / ещё *подрастают*.", {}),
    ("end", "Дети бегут назад, / не чувствуя ног. / Теперь они знают: / Грейс-Филд / не приют. / Это *ферма*. / И растят здесь / *их*. / А кролик Конни / так и остался лежать / *у грузовика*.", {}),
]
TL, TOTAL = timeline(BEATS, rate=.16)
PPM = 344 / 1.35

DAY = dict(sky=("#cfe0e6", "#f6ecd8"), g=("#c6d9a2", "#9fbd80", "#8aab6c", "#7a9c62"), tree=("#a3c28e", "#7ea474", "#5e8460"), trunk="#8a6a4e", cloud="#ffffff",
           flowers=["#fff8ec", "#f6dc7a", "#f2b8b0", "#c8b8e8"])
EVE = dict(sky=("#e9b89a", "#f9e0c0"), g=("#bfc994", "#94a874", "#829a64", "#728a58"), tree=("#a2ae80", "#7c8e68", "#5c7054"), trunk="#7a5c46", cloud="#fbe6d4",
           wall="#f6e4d0", shutter="#9a8a7a", fence="#c9a888")
NIGHT = dict(sky=("#0e1428", "#2a3456"), g=("#2a3450", "#1a2236", "#334060", "#2c3854"), tree=("#34425e", "#283450", "#1c2640"), trunk="#20242e", cloud="#3a4466")
BG = {}


def bgc(key, fn):
    if key not in BG:
        BG[key] = fn()
    return BG[key]


def shot(t, b, cuts):
    u = (t - b[1]) / max(.01, b[2] - b[1]); return sum(u >= c for c in cuts)


def since(t, b, c):
    """Секунды с начала плана, который начинается на доле c сцены."""
    return t - (b[1] + (b[2] - b[1]) * c)


def kid(Cm, name, X, Z, view="three", emo="спокойствие", pose=None, flip=False, lift=0.0, shadow=True, light=(1, 0)):
    x, y = Cm.p(X, lift, Z); s = Cm.k(Z) * 1.35 / 344; k = Cm.k(Z)
    o = ""
    if shadow:
        gx, gy = Cm.p(X, 0, Z)
        o += f'<ellipse cx="{gx + .3 * k * light[0]:.1f}" cy="{gy + .03 * k:.1f}" rx="{.5 * k:.1f}" ry="{.1 * k:.1f}" fill="#16201a" opacity=".22"/>'
    return o + C.char(name, view, emo, x=x, y=y, s=s, pose=pose, flip=flip)


def walker(Cm, name, t, t0, X0, Z, v, run=False, view="three", emo="спокойствие", vz=0.0):
    d = max(0.0, t - t0) * math.hypot(v, vz); X = X0 + max(0.0, t - t0) * v; Zz = Z + vz * max(0.0, t - t0)
    ph = 2 * math.pi * d * PPM / C.stride_units(run)
    return kid(Cm, name, X, Zz, view, emo, pose=dict(ph=ph, run=run), flip=v < 0)


def mid(name, x, y, s, view="three", emo="спокойствие", flip=False, arms=None, rot=0.0):
    """Средний/крупный план: фигура стоит, низ уходит за кадр; y — точка ступней на экране."""
    return C.char(name, view, emo, x=x, y=y, s=s, flip=flip, pose=dict(stand=True, arms=arms or [None, None]), head_rot=rot)


def bunny(x, y, s, rot=0):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<ellipse cx="-9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(-12 -9 -58)"/>'
            f'<ellipse cx="-9" cy="-58" rx="3" ry="15" fill="#f2c8c0" transform="rotate(-12 -9 -58)"/>'
            f'<ellipse cx="9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(14 9 -58)"/>'
            f'<ellipse cx="9" cy="-58" rx="3" ry="15" fill="#f2c8c0" transform="rotate(14 9 -58)"/>'
            f'<ellipse cx="0" cy="0" rx="20" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<path d="M-6 6 Q0 10 6 6" stroke="#cdbcaa" stroke-width="1.5" fill="none"/><path d="M-3 -8 L-3 14 M3 -8 L3 14" stroke="#ddd0c2" stroke-width="1" stroke-dasharray="2 2"/>'
            f'<circle cx="0" cy="-32" r="17" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<circle cx="-6" cy="-34" r="2" fill="#5a4a42"/><circle cx="6" cy="-34" r="2" fill="#5a4a42"/><path d="M-2 -28 L0 -26 L2 -28" stroke="#b08a80" stroke-width="1.2" fill="none"/>'
            f'<path d="M-9 -18 L0 -14 L9 -18 L9 -10 L0 -14 L-9 -10 Z" fill="#7fa0c8"/><circle cx="-14" cy="12" r="6" fill="#ece0d4" stroke="#cdbcaa" stroke-width="1.5"/><circle cx="14" cy="12" r="6" fill="#ece0d4" stroke="#cdbcaa" stroke-width="1.5"/></g>')


def flower(x, y, s, rot=0):
    o = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M0 10 Q-6 60 -20 100" stroke="#4d7a4a" stroke-width="6" fill="none"/>'
    o += '<path d="M-6 50 Q-30 40 -36 58 Q-18 62 -6 50 Z" fill="#5e8a56"/>'
    for a in range(0, 360, 40):
        o += f'<ellipse cx="0" cy="-20" rx="13" ry="24" fill="#c92f34" transform="rotate({a})"/>'
    for a in range(20, 380, 40):
        o += f'<ellipse cx="0" cy="-12" rx="8" ry="15" fill="#e0464a" transform="rotate({a})"/>'
    return o + '<circle r="9" fill="#6e1418"/></g>'


def monster(x, y, h, step=0.0, eye=1.0):
    """Свой дизайн существ: очень высокие, в тёмных плащах со складками, длинные пальцы, вместо лица гладкая маска с узкой светящейся щелью."""
    s = h / 600
    o = f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">'
    for sg, ph in ((-1, 0), (1, math.pi)):
        a = 12 * math.sin(step + ph)
        o += f'<path d="M{sg * 40} -240 L{sg * 40 + a * 6:.0f} -10 L{sg * 40 + a * 6 + 40:.0f} 0" stroke="#0b0d14" stroke-width="44" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += '<path d="M-120 -230 C-140 -420 -80 -540 0 -560 C80 -540 140 -420 120 -230 Q0 -200 -120 -230 Z" fill="#10131d"/>'
    for j in range(5):
        o += f'<path d="M{-80 + j * 40} -520 Q{-90 + j * 42} -380 {-100 + j * 50} -235" stroke="#1a1e2c" stroke-width="5" fill="none"/>'
    o += '<path d="M-110 -420 C-180 -360 -200 -260 -190 -170 L-170 -160 C-160 -250 -130 -330 -96 -380 Z" fill="#0b0e17"/>'
    for j in range(4):
        o += f'<path d="M{-186 + j * 6} -170 Q{-200 + j * 9} -140 {-196 + j * 10} -100" stroke="#0b0e17" stroke-width="7" stroke-linecap="round" fill="none"/>'
    o += '<ellipse cx="0" cy="-560" rx="58" ry="74" fill="#d8d0bc"/><ellipse cx="0" cy="-560" rx="58" ry="74" fill="#000" opacity=".55"/>'
    o += '<path d="M-58 -600 Q-90 -660 -60 -700 Q-40 -650 -30 -620 Z M58 -600 Q90 -660 60 -700 Q40 -650 30 -620 Z" fill="#c8c0aa" opacity=".5"/>'
    o += f'<path d="M-34 -570 Q0 -582 34 -570" stroke="#f0d070" stroke-width="9" stroke-linecap="round" opacity="{eye:.2f}"/>'
    o += f'<ellipse cx="0" cy="-574" rx="70" ry="20" fill="#f0d070" opacity="{.12 * eye:.2f}"/>'
    return o + '</g>'


def paper():
    return ('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/>'
            '<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .4  0 0 0 0 .32  0 0 0 .05 0"/></filter>'
            '<radialGradient id="vg" cx=".5" cy=".45" r=".78"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>'
            '<radialGradient id="vgd" cx=".5" cy=".45" r=".75"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>')


def fin(body, dark=False, warm=False):
    over = '<rect width="1080" height="1920" filter="url(#paper)"/>'
    over += f'<rect width="1080" height="1920" fill="url(#{"vgd" if dark else "vg"})"/>'
    if warm:
        over += '<rect width="1080" height="1920" fill="#ffb060" opacity=".06"/>'
    return doc(body + over, paper())


# ------------------------------------------------------------- фоны
def bg_estate(Cm, P, night=False, lit=0.0, seed=1, path_on=True, mz=30):
    hy = Cm.vy - Cm.f * Cm.h / 1000
    o = W.sky(P, Cm.vy, seed, clouds=not night, stars=night, moon=(830, 260, 46) if night else None)
    o += W.far_forest(Cm, P, 90, 16, seed + 1) + W.far_forest(Cm, P, 70, 13, seed + 2)
    o += W.ground(Cm, P, Cm.vy, seed + 3, tufts=220 if not night else 140, flowers=0 if night else 40)
    o += W.forest_band(Cm, P, mz + 12, 13, seed + 4, step=3.0)
    o += W.manor(Cm, P, 0, mz, night=night, lit=lit)
    if path_on:
        o += W.path(Cm, P, 0, 0, 3.5, mz - 1.9, 1.1, "#e6d8b6" if not night else "#3a4460", seed + 5)
    return o


def bg_class(Cm):
    o = '<rect x="-300" y="-400" width="1680" height="2800" fill="#e9dcc4"/>' + W.room(Cm, 10, 13, 3.4, "#efe2c8", "#c49a6c", "#f4ead6", win_left=3, light=1)
    o += W.blackboard(Cm, 0, 12.99) + W.shelf(Cm, 3.8, 12.3) + W.shelf(Cm, -3.8, 12.3, seed=9)
    return o


def bg_dining(Cm, P_light=1.0, tz=5.2):
    o = '<rect x="-300" y="-400" width="1680" height="2800" fill="#e9dcc4"/>' + W.room(Cm, 10, 12, 3.4, "#f1e4cc", "#b88c62", "#f6ecda", win_left=2, light=P_light, back_win=3)
    o += W.box(Cm, -3.5, 3.5, .72, .8, tz, tz + 1.2, "#a87e56", "#946c48", "#c49a70")
    for X in (-3.2, 3.1):
        for Zz in (tz + .1, tz + 1.0):
            o += W.box(Cm, X, X + .1, 0, .72, Zz, Zz + .1, "#86603e", "#7a5636", "#a87e56")
    o += W.poly(Cm, [(-3.4, .801, tz + .05), (3.4, .801, tz + .05), (3.4, .801, tz + 1.15), (-3.4, .801, tz + 1.15)], "#f8f2e6")
    o += W.poly(Cm, [(-3.4, .801, tz + .05), (3.4, .801, tz + .05), (3.4, .5, tz + .05), (-3.4, .5, tz + .05)], "#efe6d6", ' stroke="#d8ccb8" stroke-width="2"')
    for X in (-2.6, -1.3, 0, 1.3, 2.6):
        p = Cm.p(X, .81, tz + .4); k = Cm.k(tz + .4)
        o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{.2 * k:.1f}" ry="{.06 * k:.1f}" fill="#ffffff" stroke="#d8ccc0" stroke-width="1"/>'
        q = Cm.p(X + .35, .81, tz + .35)
        o += f'<rect x="{q[0]:.1f}" y="{q[1] - .14 * k:.1f}" width="{.07 * k:.1f}" height="{.14 * k:.1f}" fill="#dfeaf0" opacity=".8"/>'
    return o


def bg_gate(Cm, opn, night=True, truck_on=True, lamp=1.0, seed=11):
    P = NIGHT if night else DAY
    o = W.sky(P, Cm.vy, seed, clouds=not night, stars=night, moon=(840, 240, 42) if night else None)
    o += W.far_forest(Cm, P, 60, 14, seed + 1) + W.ground(Cm, P, Cm.vy, seed + 2, tufts=180, flowers=0 if night else 30)
    o += W.forest_band(Cm, P, 28, 12, seed + 3, step=2.4)
    if truck_on:
        o += W.path(Cm, P, 0, 0, 14, 26, 1.6, "#3a4460" if night else "#d8caa6", seed + 4) + W.truck(Cm, 1.2, 19, night=night)
    o += W.stone_wall(Cm, P, 14, -40, -3.8, 4.0, night) + W.stone_wall(Cm, P, 14, 3.8, 40, 4.0, night)
    o += W.gate(Cm, P, 0, 14, opn=opn, night=night, lamp=lamp)
    o += W.path(Cm, P, 0, 0, 2.5, 13.8, 1.4, "#3a4460" if night else "#e2d4b2", seed + 5)
    if night:
        o += W.fog(Cm.vy + 40, "#5a6688", .18)
    return o


# ------------------------------------------------------------- сцены
def s_hook(t, u, b):
    k = shot(t, b, [.45])
    if k == 0:   # ночь: открытые ворота, грузовик под фонарём; Эмма и Норман выглядывают из-за стены, у Эммы кролик
        l = since(t, b, 0); Cm = Cam(540, 1060, 1400, 1.1)
        o = bgc("hook0", lambda: bg_gate(Cm, 1.0))
        o += kid(Cm, "Норман", -.7, 4.6, "three", "испуг", pose=dict(stand=True))
        o += kid(Cm, "Эмма", .2, 4.1, "three", "испуг", pose=dict(stand=True, arms=[None, (55, 75)]))
        o += bunny(*Cm.p(.47, .72, 4.05), .5 * Cm.k(4.1) / 100)
        return fin(cam(o, 1.0 + .06 * ss(l / 3.5), -10 * ss(l / 3.5), 0), dark=True)
    l = since(t, b, .45)   # крупно: лицо Эммы, свет фонаря сбоку
    o = bgc("hook1", lambda: W.sky(NIGHT, 1900, 3, clouds=False, stars=True) + '<circle cx="900" cy="500" r="420" fill="#ffd98a" opacity=".10"/>')
    o += mid("Эмма", 520, 1880, 4.3, "three", "испуг", arms=[None, (60, 85)], rot=-3 + 2 * ss(l / 2))
    o += bunny(560, 1430, 2.4, -6)
    return fin(cam(o, 1.0 + .06 * ss(l / 3), 0, -30 * ss(l / 3)), dark=True)


def s_intro(t, u, b):
    k = shot(t, b, [.3, .62])
    if k == 0:   # высокий общий план: дом посреди леса
        l = since(t, b, 0); Cm = Cam(540, 520, 1150, 10.0)
        o = bgc("intro0", lambda: bg_estate(Cm, DAY, seed=21, mz=34) + W.fence(Cm, DAY, 16, -30, 30) + W.forest_band(Cm, DAY, 13, 10, 22, x0=-40, x1=-9, step=3) + W.forest_band(Cm, DAY, 13, 10, 24, x0=9, x1=40, step=3))
        return fin(cam(o, 1.08 - .08 * ss(l / 4), 0, 40 * ss(l / 4)))
    if k == 1:   # лужайка у дома: дети бегают, малыши играют
        l = since(t, b, .3); Cm = Cam(540, 860, 1300, 1.4)
        o = bgc("intro1", lambda: bg_estate(Cm, DAY, seed=23) + W.tree(Cm, DAY, -9, 15, 10, 5) + W.tree(Cm, DAY, 10, 17, 11, 6))
        t0 = b[1] + (b[2] - b[1]) * .3
        o += walker(Cm, "Джильда", t, t0, 3.0, 7, -.6)
        o += walker(Cm, "Дон", t, t0, -4.5, 5.2, 1.7, run=True, emo="радость")
        o += walker(Cm, "Фил", t, t0 + .3, -5.8, 4.6, 1.6, run=True, emo="радость")
        o += walker(Cm, "Эмма", t, t0, 3.2, 3.6, -1.5, run=True, emo="радость")
        return fin(cam(o, 1.0 + .04 * ss(l / 4), 40 * ss(l / 4), 0))
    l = since(t, b, .62); Cm = Cam(540, 880, 1400, 1.3)   # Мама идёт по дорожке к дому, за ней малыши
    o = bgc("intro2", lambda: bg_estate(Cm, DAY, seed=25, mz=24))
    t0 = b[1] + (b[2] - b[1]) * .62
    o += walker(Cm, "Изабелла", t, t0, -2.6, 4.6, .55)
    o += walker(Cm, "Конни", t, t0, -3.7, 5.1, .55)
    o += walker(Cm, "Фил", t, t0 + .2, -4.4, 4.2, .55)
    return fin(cam(o, 1.02, -20 * ss(l / 4), 0))


def s_mama(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # столовая: Мама разносит тарелки, дети за длинным столом
        l = since(t, b, 0); Cm = Cam(540, 760, 1500, 1.5); tz = 2.4
        o = bgc("mama0", lambda: bg_dining(Cm, 1.0, tz=20))
        names = (("Дон", -2.0), ("Джильда", -1.0), ("Эмма", 0), ("Норман", 1.0), ("Рэй", 2.0))
        o += "".join(kid(Cm, n, X, tz + 1.5, "front", "радость" if n in ("Эмма", "Дон") else "спокойствие", pose=dict(stand=True), lift=-.22, shadow=False) for n, X in names)
        o += W.box(Cm, -2.8, 2.8, .72, .8, tz, tz + 1.2, "#a87e56", "#946c48", "#c49a70") + W.poly(Cm, [(-2.7, .801, tz + .05), (2.7, .801, tz + .05), (2.7, .801, tz + 1.15), (-2.7, .801, tz + 1.15)], "#f8f2e6") + W.poly(Cm, [(-2.7, .801, tz), (2.7, .801, tz), (2.7, .45, tz), (-2.7, .45, tz)], "#efe6d6", ' stroke="#d8ccb8" stroke-width="2"')
        for n, X in names:
            p = Cm.p(X, .81, tz + .8); kk = Cm.k(tz + .8)
            o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{.2 * kk:.1f}" ry="{.06 * kk:.1f}" fill="#ffffff" stroke="#d8ccc0" stroke-width="1"/><ellipse cx="{p[0]:.1f}" cy="{p[1] - 2:.1f}" rx="{.11 * kk:.1f}" ry="{.03 * kk:.1f}" fill="#e8b860"/>'
        o += walker(Cm, "Изабелла", t, b[1], -2.6, 2.0, .5, emo="радость")
        return fin(cam(o, 1.0 + .05 * ss(l / 3), 30 * ss(l / 3), 0), warm=True)
    l = since(t, b, .5)   # крупно: Мама улыбается, к ней прижимаются малыши
    Cm = Cam(540, 980, 1500, 1.2)
    o = bgc("mama1", lambda: bg_estate(Cm, DAY, seed=27, path_on=False, mz=26))
    o += kid(Cm, "Изабелла", .2, 3.6, "three", "радость", pose=dict(stand=True, arms=[(30, 50), (35, 60)]))
    o += kid(Cm, "Фил", -.9, 3.1, "three", "радость", pose=dict(stand=True, arms=[None, (70, 40)]))
    o += kid(Cm, "Конни", 1.1, 3.2, "three", "радость", pose=dict(stand=True), flip=True)
    return fin(cam(o, 1.0 + .06 * ss(l / 3), 0, -40 * ss(l / 3)), warm=True)


def s_tests(t, u, b):
    k = shot(t, b, [.3, .74])
    if k == 0:   # класс со спины: дети за партами пишут тест, свет из окон
        l = since(t, b, 0); Cm = Cam(540, 700, 1400, 1.6)
        def bgt():
            o = bg_class(Cm)
            for n, X, Zz in sorted([("Джильда", -1.8, 10), ("Дон", 1.8, 10), ("Фил", -1.8, 7.7), ("Рэй", 1.8, 7.7), ("Эмма", -1.8, 5.4), ("Норман", 1.8, 5.4)], key=lambda q: -q[2]):
                o += W.desk(Cm, X, Zz)
                o += kid(Cm, n, X, Zz - .55, "back", pose=dict(stand=True, arms=[(25, 70), (25, 70)]), lift=-.38, shadow=False)
                o += W.box(Cm, X - .25, X + .25, 0, .95, Zz - .9, Zz - .86, "#a87e56", "#8a6644", "#b88e64")
            return o
        o = bgc("tests0", bgt)
        return fin(cam(o, 1.0 + .07 * ss(l / 3.5), 0, -30 * ss(l / 3.5)), warm=True)
    if k == 1:   # трое по очереди: имя и черта характера
        l = since(t, b, .3); cs = b[4]
        tn = {"Эмма": cs[5][0], "Норман": cs[7][0], "Рэй": cs[9][0]}
        cur = "Эмма" if t < tn["Норман"] else "Норман" if t < tn["Рэй"] else "Рэй"
        ll = t - tn[cur]
        Cm = Cam(540, 760, 1150, 1.6)
        o = bgc("tests1", lambda: bg_class(Cm))
        emo = {"Эмма": "радость", "Норман": "спокойствие", "Рэй": "недовольство"}[cur]
        flip = cur == "Норман"
        o += f'<rect width="1080" height="1920" fill="#f6ead2" opacity=".55"/>'
        o += mid(cur, 540 + (40 if not flip else -40) * (1 - ss(ll / .4)), 1700, 3.1, "three", emo, flip=flip, rot=2 * math.sin(ll * 2))
        a = ss(ll / .35)
        o += (f'<g opacity="{a:.2f}" transform="translate(540 260)"><rect x="-230" y="-56" width="460" height="96" rx="48" fill="#fffaf0" stroke="#d9a46a" stroke-width="5"/>'
              f'<text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="54" fill="#6a4a32">{cur.upper()}</text></g>')
        return fin(cam(o, 1.0 + .05 * ss(ll / 2)), warm=True)
    l = since(t, b, .74)   # трое у доски, над каждым загорается «300»
    Cm = Cam(540, 900, 1400, 1.4)
    o = bgc("tests2", lambda: bg_class(Cm))
    for j, (n, X) in enumerate((("Эмма", -1.2), ("Норман", 0), ("Рэй", 1.2))):
        o += kid(Cm, n, X, 4.2, "front", "радость" if n == "Эмма" else "спокойствие", pose=dict(stand=True))
        a = ss((l - .4 * j) / .35); p = Cm.p(X, 2.15, 4.2)
        if a > 0:
            o += (f'<g transform="translate({p[0]:.0f} {p[1]:.0f}) scale({.6 + .4 * a:.2f})" opacity="{a:.2f}"><rect x="-100" y="-58" width="200" height="100" rx="18" fill="#fffaf0" stroke="#d9482f" stroke-width="6"/>'
                  f'<text x="0" y="16" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="66" fill="#d9482f">300</text></g>')
    return fin(cam(o, 1.0 + .04 * ss(l / 3)), warm=True)


class CamX(Cam):
    def __init__(self, *a, ox=0.0):
        super().__init__(*a); self.ox = ox

    def p(self, X, Y, Z):
        return super().p(X - self.ox, Y, Z)


def s_rules(t, u, b):
    k = shot(t, b, [.26, .52, .76])
    if k == 0:   # догонялки в лесу: камера едет за бегущими, стволы переднего плана проносятся
        l = since(t, b, 0); v = 2.0; Cm = CamX(540, 1000, 1400, 1.1, ox=v * l)
        o = W.sky(DAY, 1000, 31) + W.far_forest(Cm, DAY, 60, 14, 32) + W.ground(Cm, DAY, 1000, 33, tufts=160)
        o += W.forest_band(Cm, DAY, 16, 12, 34, x0=-10, x1=60, step=2.6)
        t0 = b[1]
        o += walker(Cm, "Норман", t, t0, -1.6, 4.4, v * .97, run=True, view="side", emo="спокойствие")
        o += walker(Cm, "Эмма", t, t0, -.2, 3.9, v, run=True, view="side", emo="радость")
        o += walker(Cm, "Дон", t, t0, 1.2, 4.8, v * 1.03, run=True, view="side", emo="удивление")
        o += W.forest_band(Cm, dict(DAY, tree=("#7c9c6e", "#5f7e58", "#4a6646"), trunk="#5a4636"), 2.8, 7, 35, x0=-10, x1=60, step=5)
        return fin(o)
    if k == 1:   # Норман прикидывает ходы: крупно, задумчивость
        l = since(t, b, .26)
        Cm = Cam(540, 980, 1400, 1.1)
        o = bgc("rules1", lambda: W.sky(DAY, 980, 36) + W.far_forest(Cm, DAY, 50, 14, 37) + W.ground(Cm, DAY, 980, 38, tufts=120) + W.forest_band(Cm, DAY, 9, 11, 39, step=2.4))
        o += kid(Cm, "Норман", .2, 3.4, "three", "задумчивость", pose=dict(stand=True, arms=[None, (35, 115)]), flip=True)
        return fin(cam(o, 1.0 + .05 * ss(l / 3), -20 * ss(l / 3), 0))
    if k == 2:   # ограда на краю леса: дети стоят у жердей, за оградой темнее
        l = since(t, b, .52); Cm = Cam(540, 960, 1400, 1.3)
        def bgf():
            o = W.sky(DAY, 960, 40) + W.far_forest(Cm, DAY, 60, 15, 41) + W.ground(Cm, DAY, 960, 42, tufts=180)
            o += W.forest_band(Cm, dict(DAY, tree=("#6e8e66", "#55744f", "#41603e")), 12, 13, 43, step=2.0)
            o += W.fence(Cm, DAY, 8, -20, 20) + W.tree(Cm, DAY, -5, 6, 9, 44)
            return o
        o = bgc("rules2", bgf)
        o += kid(Cm, "Эмма", -.8, 4.6, "back", pose=dict(stand=True)) + kid(Cm, "Фил", .4, 4.9, "back", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .05 * ss(l / 3), 0, 0))
    l = since(t, b, .76); Cm = Cam(540, 1000, 1400, 1.3)   # закрытые ворота днём
    o = bgc("rules3", lambda: bg_gate(Cm, 0.0, night=False, truck_on=False, lamp=0))
    o += kid(Cm, "Норман", -1.5, 4.4, "back", pose=dict(stand=True)) + kid(Cm, "Эмма", -.3, 4.1, "back", pose=dict(stand=True))
    return fin(cam(o, 1.0 + .06 * ss(l / 3), 0, 0))


def s_conny(t, u, b):
    k = shot(t, b, [.34, .68])
    if k == 0:   # столовая: Конни сияет, прижимает кролика
        l = since(t, b, 0); Cm = Cam(540, 980, 1500, 1.3)
        o = bgc("conny0", lambda: bg_dining(Cm, .6))
        o += kid(Cm, "Изабелла", 1.2, 3.9, "three", "радость", pose=dict(stand=True), flip=True)
        o += kid(Cm, "Конни", -.2, 3.0, "three", "радость", pose=dict(stand=True, arms=[(60, 80), (60, 85)]))
        o += bunny(*Cm.p(-.05, .55, 2.95), .45 * Cm.k(3.0) / 100)
        o += kid(Cm, "Эмма", -1.2, 3.6, "three", "радость", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .05 * ss(l / 3), 0, 0), warm=True)
    if k == 1:   # вечер у дверей: дети машут
        l = since(t, b, .34); Cm = Cam(540, 960, 1400, 1.25)
        o = bgc("conny1", lambda: bg_estate(Cm, EVE, seed=51, lit=.6, mz=14, path_on=False))
        wv = 70 + 25 * math.sin(l * 9)
        o += kid(Cm, "Джильда", -2.4, 6.6, "three", "грусть", pose=dict(stand=True))
        o += kid(Cm, "Дон", 2.2, 6.8, "three", "радость", pose=dict(stand=True, arms=[None, (wv, 20)]), flip=True)
        o += kid(Cm, "Норман", 1.0, 5.6, "three", "спокойствие", pose=dict(stand=True), flip=True)
        o += kid(Cm, "Эмма", -1.3, 5.2, "three", "радость", pose=dict(stand=True, arms=[None, (wv, 20)]))
        o += kid(Cm, "Конни", .0, 4.2, "back", "радость", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .04 * ss(l / 3), 0, 0), warm=True)
    l = since(t, b, .68); Cm = Cam(540, 900, 1300, 1.5)   # Мама и Конни уходят по дорожке к воротам
    def bgw():
        o = W.sky(EVE, 900, 52) + W.far_forest(Cm, EVE, 60, 15, 53) + W.ground(Cm, EVE, 900, 54) + W.forest_band(Cm, EVE, 34, 12, 55, step=2.6)
        o += W.stone_wall(Cm, EVE, 26, -40, -3.8, 4) + W.stone_wall(Cm, EVE, 26, 3.8, 40, 4) + W.gate(Cm, EVE, 0, 26, 0)
        o += W.path(Cm, EVE, 0, 0, 2, 25.6, 1.2, "#e2cfac", 56) + W.tree(Cm, EVE, -6, 10, 9, 57) + W.tree(Cm, EVE, 7, 12, 10, 58)
        return o
    o = bgc("conny2", bgw)
    z = 3.4 + .6 * l; ph = 2 * math.pi * .6 * l * PPM / C.stride_units()
    o += kid(Cm, "Изабелла", .45, z, "back", pose=dict(ph=ph)) + kid(Cm, "Конни", -.4, z, "back", pose=dict(ph=ph + 1.3))
    return fin(cam(o, 1.0, 0, 0), warm=True)


def s_bunny(t, u, b):
    k = shot(t, b, [.45])
    Cm = Cam(540, 860, 1300, 1.3)
    if k == 0:   # кролик один на столе, вечерний свет
        l = since(t, b, 0); Cb = Cam(540, 560, 1400, 1.75)
        o = bgc("bunny0", lambda: bg_dining(Cb, .4, tz=2.2))
        p = Cb.p(-.1, .8, 2.6)
        o += bunny(p[0], p[1] - 6, .5 * Cb.k(2.6) / 100, -8)
        return fin(cam(o, 1.0 + .06 * ss(l / 3), -20 * ss(l / 3), 0), warm=True)
    l = since(t, b, .45)
    o = bgc("bunny1", lambda: bg_dining(Cm, .4))
    lift = ss(l / .9)
    o += kid(Cm, "Норман", .9, 4.0, "three", "задумчивость", pose=dict(stand=True), flip=True)
    o += kid(Cm, "Эмма", -.7, 3.7, "three", "удивление", pose=dict(stand=True, arms=[None, (25 + 55 * lift, 60)]))
    p = Cm.p(-.3 + .1 * lift, .8 + .35 * lift, 4.0)
    o += bunny(p[0], p[1], .5 * Cm.k(4.0) / 100, -8)
    return fin(cam(o, 1.0 + .04 * ss(l / 3)), warm=True)


def s_decide(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # ночь у дома: Эмма и Норман выбегают и бегут вдоль фасада, камера едет за ними
        l = since(t, b, 0); v = 1.9; Cm = CamX(540, 1000, 1500, 1.3, ox=-3 + v * l)
        o = bg_estate(Cm, NIGHT, night=True, lit=.8, seed=61, path_on=False, mz=16)
        o += walker(Cm, "Норман", t, b[1], -4.2, 4.2, v, run=True, view="side", emo="испуг")
        o += walker(Cm, "Эмма", t, b[1], -3.0, 3.8, v, run=True, view="side", emo="испуг")
        return fin(o, dark=True)
    l = since(t, b, .5); Cm = Cam(540, 940, 1300, 1.3)   # по тропе через лес на камеру
    def bgr():
        o = W.sky(NIGHT, 940, 62, clouds=False, stars=True, moon=(780, 300, 40)) + W.far_forest(Cm, NIGHT, 50, 13, 63) + W.ground(Cm, NIGHT, 940, 64, tufts=160, flowers=0)
        o += W.forest_band(Cm, NIGHT, 22, 12, 65, step=2.2) + W.path(Cm, NIGHT, 0, 0, 2, 30, 1.1, "#38425c", 66)
        o += W.forest_band(Cm, NIGHT, 8, 10, 67, x0=-16, x1=-2.4, step=2.2) + W.forest_band(Cm, NIGHT, 8, 10, 68, x0=2.4, x1=16, step=2.2) + W.fog(980, "#5a6688", .16)
        return o
    o = bgc("decide1", bgr)
    z = 10 - 1.8 * l; ph = 2 * math.pi * 1.8 * l * PPM / C.stride_units(True)
    o += kid(Cm, "Норман", .7, z + .4, "front", "испуг", pose=dict(ph=ph + 2, run=True)) + kid(Cm, "Эмма", -.6, z, "front", "испуг", pose=dict(ph=ph, run=True))
    p = Cm.p(-.25, .6, z); o += bunny(p[0], p[1], .45 * Cm.k(z) / 100, -10)
    return fin(o, dark=True)


def s_gate(t, u, b):
    k = shot(t, b, [.28, .55, .8])
    if k == 0:   # ворота медленно распахиваются, за ними грузовик
        l = since(t, b, 0); Cm = Cam(540, 1040, 1400, 1.2)
        o = bg_gate(Cm, .55 + .45 * ss(l / 2))
        o += kid(Cm, "Эмма", -.6, 4.2, "back", "испуг", pose=dict(stand=True)) + kid(Cm, "Норман", .6, 4.5, "back", "испуг", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .08 * ss(l / 3), 0, 0), dark=True)
    if k == 1:   # у борта: дети привстают на цыпочки и заглядывают
        l = since(t, b, .28); Cm = Cam(540, 1080, 1400, 1.0)
        o = bgc("gate1", lambda: W.sky(NIGHT, 1080, 71, clouds=False, stars=True) + W.ground(Cm, NIGHT, 1080, 72, tufts=90, flowers=0) + W.forest_band(Cm, NIGHT, 16, 11, 73) + W.truck(Cm, 2.6, 6.0))
        up = .06 * ss(l / .8)
        o += kid(Cm, "Норман", -1.2, 4.0, "three", "испуг", pose=dict(stand=True, arms=[(150, 10), None]), lift=up)
        o += kid(Cm, "Эмма", -.5, 3.7, "three", "испуг", pose=dict(stand=True, arms=[(150, 10), (60, 80)]), lift=up)
        return fin(cam(o, 1.0 + .05 * ss(l / 3), 30 * ss(l / 3), 0), dark=True)
    if k == 2:   # в кузове: Конни лежит неподвижно, на груди цветок (без крови)
        l = since(t, b, .55)
        o = '<rect width="1080" height="1920" fill="#171b25"/><path d="M-50 1120 L1130 1080 L1130 1980 L-50 1980 Z" fill="#262b36"/>'
        for j in range(9):
            o += f'<line x1="{-40 + j * 140}" y1="{1110 - j * 4}" x2="{-160 + j * 170}" y2="1960" stroke="#1d2129" stroke-width="5"/>'
        o += '<path d="M-50 0 L1130 0 L1130 380 Q540 300 -50 380 Z" fill="#4c4a3e"/><path d="M-50 380 Q540 300 1130 380" stroke="#2c2a22" stroke-width="10" fill="none"/>'
        o += '<circle cx="980" cy="420" r="300" fill="#ffd98a" opacity=".07"/>'
        o += f'<g transform="translate(150 1500) rotate(90)">{C.char("Конни", "side", "грусть", x=0, y=0, s=2.6, pose=dict(stand=True), flip=True)}</g>'
        o += flower(560, 1455, 1.1 + .03 * math.sin(l * 2), 10)
        return fin(cam(o, 1.0 + .08 * ss(l / 3), -40 * ss(l / 3), 0), dark=True)
    l = since(t, b, .8)   # лица крупно
    o = bgc("gate3", lambda: W.sky(NIGHT, 1900, 74, clouds=False, stars=True) + '<circle cx="980" cy="520" r="420" fill="#ffd98a" opacity=".08"/>')
    o += mid("Норман", 740, 1800, 3.4, "three", "испуг", flip=True) + mid("Эмма", 340, 1860, 3.6, "three", "испуг", rot=-2)
    return fin(cam(o, 1.0 + .04 * ss(l / 3)), dark=True)


def s_demons(t, u, b):
    k = shot(t, b, [.36, .7])
    if k == 0:   # из-под грузовика: снизу днище, проходят огромные ноги
        l = since(t, b, 0)
        o = '<rect width="1080" height="1920" fill="#151b2b"/><rect y="1150" width="1080" height="800" fill="#1d2334"/>'
        o += '<rect x="-20" y="0" width="1120" height="420" fill="#090b11"/><rect x="-20" y="380" width="1120" height="40" fill="#14161e"/>'
        o += '<circle cx="150" cy="430" r="110" fill="#08090e"/><circle cx="930" cy="430" r="110" fill="#08090e"/><circle cx="150" cy="430" r="46" fill="#1e222c"/><circle cx="930" cy="430" r="46" fill="#1e222c"/>'
        o += monster(1000 - 140 * l, 1250, 1300, l * 3.0, eye=.0) + monster(1350 - 140 * l, 1270, 1250, l * 3.0 + 1, eye=0)
        o += '<rect x="-20" y="0" width="1120" height="420" fill="#090b11"/>'
        o += C.char("Эмма", "three", "испуг", x=250, y=1640, s=1.6, pose=dict(stand=True, arms=[None, (60, 80)]))
        o += C.char("Норман", "three", "испуг", x=440, y=1680, s=1.65, pose=dict(stand=True, arms=[None, (75, 95)]))
        return fin(cam(o, 1.03, 0, 0), dark=True)
    if k == 1:   # существа над кузовом, одно тянется к цветку
        l = since(t, b, .36)
        o = W.sky(NIGHT, 1900, 81, clouds=False, stars=True)
        o += monster(330, 1750, 1500, 0, eye=ss(l / .6)) + monster(800, 1700, 1350, 1, eye=ss((l - .4) / .6) * .8)
        o += '<rect y="1480" width="1080" height="480" fill="#2a303c"/><rect y="1470" width="1080" height="24" fill="#3a4250"/>'
        o += flower(560, 1500 - 50 * ss(l / 2.5), .8, 0)
        return fin(cam(o, 1.0 + .05 * ss(l / 3)), dark=True)
    l = since(t, b, .7)   # Норман зажимает Эмме рот, оба замерли
    o = '<rect width="1080" height="1920" fill="#10141f"/><rect x="-20" y="0" width="1120" height="360" fill="#07080d"/>'
    o += mid("Эмма", 430, 1880, 3.6, "three", "испуг", rot=1)
    o += mid("Норман", 760, 1860, 3.4, "three", "испуг", flip=True, arms=[(140, 60), None])
    return fin(cam(o, 1.0 + .04 * ss(l / 3)), dark=True)


def s_end(t, u, b):
    k = shot(t, b, [.3, .6])
    if k == 0:   # бегут к дому через лужайку, окна горят
        l = since(t, b, 0); Cm = Cam(540, 900, 1400, 1.4)
        o = bgc("end0", lambda: bg_estate(Cm, NIGHT, night=True, lit=.9, seed=91, path_on=False, mz=24) + W.fog(940, "#5a6688", .14))
        z = 3.2 + 1.6 * l; ph = 2 * math.pi * 1.6 * l * PPM / C.stride_units(True)
        o += kid(Cm, "Норман", .7, z + .3, "back", "испуг", pose=dict(ph=ph + 2, run=True)) + kid(Cm, "Эмма", -.6, z, "back", "испуг", pose=dict(ph=ph, run=True))
        return fin(o, dark=True)
    if k == 1:   # вид сверху: ограда как загон, дом, вокруг лес
        l = since(t, b, .3); Cm = Cam(540, 330, 1200, 26)
        def bgtop():
            o = W.sky(NIGHT, 330, 92, clouds=False, stars=True) + W.ground(Cm, NIGHT, 330, 93, tufts=0, flowers=0)
            o += W.forest_band(Cm, NIGHT, 60, 14, 94, x0=-50, x1=50, step=2.6) + W.forest_band(Cm, NIGHT, 54, 13, 95, x0=-50, x1=50, step=2.8)
            for zz in range(44, 14, -4):
                o += W.forest_band(Cm, NIGHT, zz, 12, 96 + zz, x0=-50, x1=-18, step=3) + W.forest_band(Cm, NIGHT, zz, 12, 97 + zz, x0=18, x1=50, step=3)
            o += W.fence(Cm, NIGHT, 46, -16, 16, night=True, step=2.5) + W.manor(Cm, NIGHT, 0, 34, night=True, lit=.9)
            o += W.stone_wall(Cm, NIGHT, 14, -16, 16, 4, True)
            return o
        o = bgc("end1", bgtop)
        return fin(cam(o, 1.18 - .18 * ss(l / 4), 0, 0), dark=True)
    l = since(t, b, .6); Cm = Cam(540, 1000, 1500, .6)   # кролик лежит в пыли под грузовиком, в свете фонаря
    def bgb():
        o = W.sky(NIGHT, 1000, 98, clouds=False) + W.ground(Cm, NIGHT, 1000, 99, tufts=60, flowers=0) + W.truck(Cm, .4, 4.5)
        o += '<circle cx="760" cy="1240" r="380" fill="#ffd98a" opacity=".10"/>'
        return o
    o = bgc("end2", bgb)
    p = Cm.p(-.3, 0, 2.2)
    o += f'<g transform="translate({p[0]:.0f} {p[1] - 30:.0f}) rotate(78)">{bunny(0, 0, 3.2)}</g>'
    return fin(cam(o, 1.0 + .08 * ss(l / 4), 0, 0), dark=True)


SC = {"hook": s_hook, "intro": s_intro, "mama": s_mama, "tests": s_tests, "rules": s_rules, "conny": s_conny,
      "bunny": s_bunny, "decide": s_decide, "gate": s_gate, "demons": s_demons, "end": s_end}


def frame(t):
    return assemble(t, TL, SC, title="ОБЕЩАННЫЙ НЕВЕРЛЕНД")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "neverland-1.mp4"), os.path.join(HERE, "vframes"))
