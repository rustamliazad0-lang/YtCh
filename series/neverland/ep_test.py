#!/usr/bin/env python3
"""«Обещанный Неверленд», глава 1: пробное видео. Герои из chars.py (лист владельца), рассказчик от третьего лица,
пастельные простые фоны на одной земле (одна камера на план), два ракурса на сцену, шаг без скольжения.
Голоса пока нет: тайминг по слогам, субтитры. Музыки нет (правило канала)."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "hero"))
import chars as C
from persp import Cam
from story_common import doc, FONT
from story_video import timeline, ss, cam, assemble, main

BEATS = [
    ("hook", "Конни *уехала* / в новую семью. / А через час / её нашли / *в кузове грузовика*.", {"hud": "12 ОКТЯБРЯ 2045"}),
    ("house", "*Грейс-Филд*. / Приют / в глубине леса. / *Тридцать восемь* детей / и одна *Мама*.", {}),
    ("mama", "Маму зовут / *Изабелла*. / Дети её / *обожают*.", {}),
    ("tests", "Каждый день / дети пишут *тесты*. / У троих / всегда *300 из 300*: / *Эмма*, / *Норман* / и *Рэй*.", {}),
    ("rules", "В приюте / всего *два правила*: / не ходить *к воротам* / и не заходить / *за ограду*.", {}),
    ("conny", "Сегодня / *Конни* / уезжает в семью. / Все провожают её / у дверей.", {"hud": "ВЕЧЕР"}),
    ("bunny", "Эмма замечает: / Конни *забыла* / своего *зайца*.", {}),
    ("run", "Эмма и Норман / бегут *к воротам*, / чтобы отдать игрушку. / Хотя туда / *нельзя*.", {"hud": "НОЧЬ"}),
    ("truck", "Ворота *открыты*. / У ворот / *грузовик*. / В кузове / лежит *Конни*. / В груди / *красный цветок*.", {}),
    ("demons", "За грузовиком / голоса. / *Чудовища*. / Дети из приюта / для них / *еда*.", {}),
    ("end", "Добрый приют / оказался *фермой*. / А его дети / *урожаем*.", {}),
]
TL, TOTAL = timeline(BEATS)
PPM = 344 / 1.35          # единиц рисунка на метр (рост ребёнка 1,35 м * k)

DAY = dict(sky=("#e6eee0", "#fbeed6"), g=("#c7dba8", "#a9c58b"), tree=("#86ab7c", "#6f9670", "#5f8462"), trunk="#9a7556", far="#b9cfb0")
NIGHT = dict(sky=("#141a30", "#2c3656"), g=("#26304a", "#1c2438"), tree=("#25314a", "#1e2840", "#18203a"), trunk="#2a2a38", far="#2a3450")
EVE = dict(sky=("#f2c9a6", "#f8e2c4"), g=("#b9c79a", "#9cb07e"), tree=("#7f9a74", "#6a8666", "#59755a"), trunk="#86664c", far="#c9b8a0")


def lt_(t, b):
    return t - b[1]


def shot(t, b, cuts):
    """Номер плана по долям длины сцены: cuts = [0.5] -> два плана."""
    u = (t - b[1]) / max(.01, b[2] - b[1]); k = 0
    for c in cuts:
        if u >= c:
            k += 1
    return k


def sky(P, hy=900):
    return (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["sky"][0]}"/><stop offset="1" stop-color="{P["sky"][1]}"/></linearGradient>'
            f'<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["g"][0]}"/><stop offset="1" stop-color="{P["g"][1]}"/></linearGradient></defs>'
            f'<rect x="-400" y="-400" width="1880" height="{hy + 400}" fill="url(#sk)"/><rect x="-400" y="{hy - 2}" width="1880" height="{2320 - hy}" fill="url(#gr)"/>')


def tree(Cm, X, Z, h, P, seed=0):
    x, y = Cm.p(X, 0, Z); k = Cm.k(Z); r = random.Random(seed)
    o = f'<rect x="{x - .12 * k:.1f}" y="{y - h * .45 * k:.1f}" width="{.24 * k:.1f}" height="{h * .45 * k:.1f}" fill="{P["trunk"]}" rx="{.05 * k:.1f}"/>'
    for j in range(4):
        cx = x + (r.random() - .5) * .9 * k; cy = y - h * (.62 + r.random() * .25) * k; rr = (.55 + r.random() * .35) * h * .32 * k
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="{P["tree"][j % 3]}"/>'
    o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{.6 * k:.1f}" ry="{.12 * k:.1f}" fill="#000" opacity=".12"/>'
    return o


def forest(Cm, Z, x0, x1, P, h=9, seed=1, step=2.2):
    r = random.Random(seed); o = ""
    X = x0
    while X < x1:
        o += tree(Cm, X + r.random(), Z + r.random() * 2, h * (.8 + r.random() * .4), P, seed=r.randint(0, 999)); X += step
    return o


def house(Cm, X, Z, W=22, H=9, night=False, lit=0.0):
    """Белый дом приюта фасадом к камере: два этажа, высокая крыша, окна, крыльцо."""
    x0, y0 = Cm.p(X - W / 2, 0, Z); x1, y1 = Cm.p(X + W / 2, H, Z); k = Cm.k(Z)
    wall = "#f3ece0" if not night else "#8a8ea6"; roof = "#5e6a80" if not night else "#2c3348"
    o = f'<rect x="{x0:.1f}" y="{y1:.1f}" width="{x1 - x0:.1f}" height="{y0 - y1:.1f}" fill="{wall}"/>'
    o += f'<rect x="{(x0 + x1) / 2:.1f}" y="{y1:.1f}" width="{(x1 - x0) / 2:.1f}" height="{y0 - y1:.1f}" fill="#000" opacity=".05"/>'
    rh = 4.2 * k
    o += f'<path d="M{x0 - .6 * k:.1f} {y1:.1f} L{x0 + 2.5 * k:.1f} {y1 - rh:.1f} L{x1 - 2.5 * k:.1f} {y1 - rh:.1f} L{x1 + .6 * k:.1f} {y1:.1f} Z" fill="{roof}"/>'
    cx = (x0 + x1) / 2
    o += f'<path d="M{cx - 3 * k:.1f} {y1:.1f} L{cx:.1f} {y1 - rh - 1.2 * k:.1f} L{cx + 3 * k:.1f} {y1:.1f} Z" fill="{roof}"/>'
    o += f'<rect x="{x1 - 5 * k:.1f}" y="{y1 - rh - 1.4 * k:.1f}" width="{.9 * k:.1f}" height="{2 * k:.1f}" fill="{roof}"/>'
    win = "#a9bdd0" if not night else "#f3d38a"
    for row in range(2):
        for c in range(9):
            if c == 4 and row == 0:
                continue
            wx = x0 + (1.3 + c * 2.3) * k; wy = y0 - (3.6 + row * 3.6) * k
            op = 1 if not night else (lit if (c + row) % 3 else 0.3)
            o += f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{1.1 * k:.1f}" height="{1.9 * k:.1f}" rx="{.5 * k:.1f}" fill="{win}" opacity="{op:.2f}" stroke="#d9cfc0" stroke-width="{max(1, .08 * k):.1f}"/>'
    o += f'<rect x="{cx - 1.2 * k:.1f}" y="{y0 - 3.4 * k:.1f}" width="{2.4 * k:.1f}" height="{3.4 * k:.1f}" rx="{1.2 * k:.1f}" fill="#8a5e40"/>'
    o += f'<rect x="{cx - 2 * k:.1f}" y="{y0 - .3 * k:.1f}" width="{4 * k:.1f}" height="{.3 * k:.1f}" fill="#d8ccbc"/>'
    return o


def path_strip(Cm, X0, X1, Z0, Z1, w, col):
    return Cm.poly([(X0 - w, 0, Z0), (X0 + w, 0, Z0), (X1 + w * .8, 0, Z1), (X1 - w * .8, 0, Z1)], fill=col)


def fence(Cm, Z, x0, x1, P, night=False):
    o = ""; col = "#c9b89c" if not night else "#3a4258"
    a = Cm.p(x0, 1.6, Z); b = Cm.p(x1, 1.6, Z); c_ = Cm.p(x0, 1.1, Z)
    o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{Cm.k(Z) * .1:.1f}"/>'
    o += f'<line x1="{c_[0]:.1f}" y1="{c_[1]:.1f}" x2="{b[0]:.1f}" y2="{c_[1]:.1f}" stroke="{col}" stroke-width="{Cm.k(Z) * .1:.1f}"/>'
    X = x0
    while X <= x1:
        p0 = Cm.p(X, 0, Z); p1 = Cm.p(X, 1.9, Z)
        o += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{col}" stroke-width="{Cm.k(Z) * .14:.1f}" stroke-linecap="round"/>'
        X += 1.6
    return o


def gate(Cm, X, Z, opn=0.0, night=False, lamp=0.0):
    """Ворота: два столба, кованые створки (open 0..1), фонарь."""
    k = Cm.k(Z); bx, by = Cm.p(X, 0, Z); o = ""
    col = "#7a7064" if not night else "#3b4157"; bar = "#4a443e" if not night else "#151a28"
    for sg in (-1, 1):
        px = bx + sg * 3.2 * k
        o += f'<rect x="{px - .35 * k:.1f}" y="{by - 4.2 * k:.1f}" width="{.7 * k:.1f}" height="{4.2 * k:.1f}" fill="{col}"/><rect x="{px - .5 * k:.1f}" y="{by - 4.5 * k:.1f}" width="{1 * k:.1f}" height="{.35 * k:.1f}" fill="{col}"/>'
        w = 2.85 * k * math.cos(opn * 1.2)
        x0 = px - sg * .35 * k
        for j in range(8):
            xx = x0 - sg * w * (j + .5) / 8
            o += f'<line x1="{xx:.1f}" y1="{by - .2 * k:.1f}" x2="{xx:.1f}" y2="{by - 3.4 * k:.1f}" stroke="{bar}" stroke-width="{.08 * k:.1f}"/>'
        o += f'<line x1="{x0:.1f}" y1="{by - 3.4 * k:.1f}" x2="{x0 - sg * w:.1f}" y2="{by - 3.4 * k:.1f}" stroke="{bar}" stroke-width="{.12 * k:.1f}"/>'
        o += f'<line x1="{x0:.1f}" y1="{by - 1.8 * k:.1f}" x2="{x0 - sg * w:.1f}" y2="{by - 1.8 * k:.1f}" stroke="{bar}" stroke-width="{.1 * k:.1f}"/>'
    o += f'<path d="M{bx - 3.2 * k:.1f} {by - 4.5 * k:.1f} Q{bx:.1f} {by - 6.2 * k:.1f} {bx + 3.2 * k:.1f} {by - 4.5 * k:.1f}" stroke="{col}" stroke-width="{.3 * k:.1f}" fill="none"/>'
    if lamp > 0:
        lx, ly = bx + 3.2 * k, by - 5 * k
        o += (f'<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffe6a8" stop-opacity=".75"/><stop offset="1" stop-color="#ffe6a8" stop-opacity="0"/></radialGradient></defs>'
              f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{4 * k * lamp:.1f}" fill="url(#lg)"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="{.25 * k:.1f}" fill="#fff2c8"/>')
    return o


def truck(Cm, X, Z, night=True, open_=1.0):
    """Грузовик боком, кабина справа, кузов слева с открытым бортом."""
    k = Cm.k(Z); x, y = Cm.p(X, 0, Z)
    body = "#5c6670" if night else "#8a9488"; dark = "#2e343c"
    o = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{3.6 * k:.1f}" ry="{.3 * k:.1f}" fill="#000" opacity=".35"/>'
    o += f'<rect x="{x - 3.4 * k:.1f}" y="{y - 2.6 * k:.1f}" width="{4.6 * k:.1f}" height="{1.9 * k:.1f}" rx="{.12 * k:.1f}" fill="{body}"/>'
    o += f'<rect x="{x - 3.2 * k:.1f}" y="{y - 2.45 * k:.1f}" width="{4.2 * k:.1f}" height="{1.5 * k:.1f}" fill="{dark}"/>'
    o += f'<path d="M{x + 1.3 * k:.1f} {y - .7 * k:.1f} L{x + 1.3 * k:.1f} {y - 2.4 * k:.1f} L{x + 2.6 * k:.1f} {y - 2.4 * k:.1f} L{x + 3.3 * k:.1f} {y - 1.4 * k:.1f} L{x + 3.3 * k:.1f} {y - .7 * k:.1f} Z" fill="{body}"/>'
    o += f'<path d="M{x + 1.55 * k:.1f} {y - 1.5 * k:.1f} L{x + 1.55 * k:.1f} {y - 2.2 * k:.1f} L{x + 2.45 * k:.1f} {y - 2.2 * k:.1f} L{x + 2.95 * k:.1f} {y - 1.5 * k:.1f} Z" fill="#9fb0c0" opacity=".6"/>'
    o += f'<rect x="{x - 3.4 * k:.1f}" y="{y - .8 * k:.1f}" width="{6.8 * k:.1f}" height="{.25 * k:.1f}" fill="{dark}"/>'
    for wx in (-2.4, -1.4, 2.3):
        o += f'<circle cx="{x + wx * k:.1f}" cy="{y - .42 * k:.1f}" r="{.42 * k:.1f}" fill="#1b1e24"/><circle cx="{x + wx * k:.1f}" cy="{y - .42 * k:.1f}" r="{.18 * k:.1f}" fill="#555c66"/>'
    return o


def bunny(x, y, s, rot=0):
    """Плюшевый заяц Конни: светлый, длинные уши, бантик."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<ellipse cx="-9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(-12 -9 -58)"/>'
            f'<ellipse cx="9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(14 9 -58)"/>'
            f'<ellipse cx="0" cy="0" rx="20" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<circle cx="0" cy="-32" r="17" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<circle cx="-6" cy="-34" r="2" fill="#5a4a42"/><circle cx="6" cy="-34" r="2" fill="#5a4a42"/>'
            f'<path d="M-9 -18 L0 -14 L9 -18 L9 -10 L0 -14 L-9 -10 Z" fill="#7fa0c8"/></g>')


def kid(Cm, name, X, Z, view="three", emo="спокойствие", pose=None, flip=False, shadow=True):
    x, y = Cm.p(X, 0, Z); s = Cm.k(Z) * 1.35 / 344
    o = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{.42 * Cm.k(Z):.1f}" ry="{.08 * Cm.k(Z):.1f}" fill="#000" opacity=".14"/>' if shadow else ""
    return o + C.char(name, view, emo, x=x, y=y, s=s, pose=pose, flip=flip)


def walker(Cm, name, t, t0, X0, Z, v, run=False, view="three", emo="спокойствие", dz=0.0):
    """Идёт/бежит по X со скоростью v м/с; фаза шага по пройденному пути, ступни не скользят."""
    d = max(0.0, t - t0) * abs(v); X = X0 + d * (1 if v > 0 else -1); Zz = Z + dz * max(0.0, t - t0)
    ph = 2 * math.pi * d * PPM / C.stride_units(run)
    return kid(Cm, name, X, Zz, view, emo, pose=dict(ph=ph, run=run), flip=v < 0), X


def big_head(name, x, y, s, view="three", emo="спокойствие", flip=False):
    """Крупный план: фигура по пояс (низ уходит за кадр)."""
    return C.char(name, view, emo, x=x, y=y, s=s, flip=flip, pose=dict(stand=True))


def paper(defs=True):
    return ('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/>'
            '<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .4  0 0 0 0 .32  0 0 0 .06 0"/></filter>')


def fin(body, P=None, dark=False):
    over = '<rect width="1080" height="1920" filter="url(#paper)"/>'
    if dark:
        over += ('<radialGradient id="vg" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
                 '<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient><rect width="1080" height="1920" fill="url(#vg)"/>')
    return doc(body + over, paper())


# ------------------------------- сцены -------------------------------
def s_hook(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.5])
    if k == 0:   # ночь, ворота, грузовик; Эмма и Норман выглядывают из-за столба
        Cm = Cam(540, 1080, 1400, 1.1)
        o = sky(NIGHT, 1080) + forest(Cm, 26, -24, 24, NIGHT, 11, seed=4) + fence(Cm, 14, -20, -4, NIGHT, True) + fence(Cm, 14, 4, 20, NIGHT, True)
        o += gate(Cm, 0, 14, opn=1, night=True, lamp=1) + truck(Cm, 1.0, 17)
        o += kid(Cm, "Эмма", -.3, 4.6, "three", "испуг", pose=dict(stand=True, arms=[None, (55, 70)])) + bunny(*Cm.p(-.02, .74, 4.6), .5 * Cm.k(4.6) / 100)
        o += kid(Cm, "Норман", -1.3, 5.2, "three", "испуг", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .06 * ss(lt / 3), -30 * ss(lt / 3), 0), dark=True)
    # крупно: лицо Эммы в три четверти, заяц прижат
    l2 = lt - (b[2] - b[1]) * .5
    o = sky(NIGHT, 1900) + f'<circle cx="860" cy="420" r="260" fill="#ffe6a8" opacity=".08"/>'
    o += big_head("Эмма", 500, 1880, 4.3, "three", "испуг")
    o += bunny(330, 1500, 2.2, -8)
    return fin(cam(o, 1.0 + .05 * ss(l2 / 3), 0, 20 * ss(l2 / 3)), dark=True)


def s_house(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.45])
    Cm = Cam(540, 860, 1300, 1.3)
    o = sky(DAY, 860) + forest(Cm, 40, -40, 40, DAY, 13, seed=2, step=3) + house(Cm, 0, 30) + path_strip(Cm, 0, 0, 2, 30, 1.6, "#e6d9b8")
    if k == 0:   # общий план: дом, лужайка, дети бегают
        o += tree(Cm, -9, 18, 8, DAY, 3) + tree(Cm, 10, 20, 9, DAY, 5)
        o += walker(Cm, "Дон", t, b[1], -4.5, 7, 1.6, run=True)[0]
        o += walker(Cm, "Фил", t, b[1] + .2, -6, 6.4, 1.5, run=True)[0]
        o += walker(Cm, "Джильда", t, b[1], 3.5, 9, -.6)[0]
        o += walker(Cm, "Эмма", t, b[1], 3.5, 4.6, -1.6, run=True)[0]
        return fin(cam(o, 1.08 - .08 * ss(lt / 4), 0, 30))
    l2 = lt - (b[2] - b[1]) * .45   # Мама идёт по дорожке, за ней дети
    o += walker(Cm, "Изабелла", t, b[1] + (b[2] - b[1]) * .45, -1.6, 4.2, .55, view="three")[0]
    o += walker(Cm, "Конни", t, b[1] + (b[2] - b[1]) * .45, -2.6, 4.8, .55)[0]
    o += walker(Cm, "Фил", t, b[1] + (b[2] - b[1]) * .45, -3.4, 3.9, .55)[0]
    return fin(cam(o, 1.0 + .04 * ss(l2 / 4), 60 - 60 * ss(l2 / 4), 0))


def s_mama(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.5])
    if k == 0:   # Мама в три четверти, улыбается
        o = sky(DAY, 1500) + f'<rect y="1100" width="1080" height="900" fill="#e9dcc6"/>'
        o += big_head("Изабелла", 560, 1780, 3.3, "three", "радость")
        return fin(cam(o, 1.0 + .05 * ss(lt / 3), -20 * ss(lt / 3)))
    l2 = lt - (b[2] - b[1]) * .5   # дети подбегают и обнимают
    Cm = Cam(540, 1050, 1500, 1.0)
    o = sky(DAY, 1050) + forest(Cm, 26, -24, 24, DAY, 10, seed=7)
    o += kid(Cm, "Изабелла", .3, 5.2, "front", "радость", pose=dict(stand=True, arms=[(25, 40), (25, 40)]))
    o += walker(Cm, "Эмма", t, b[1] + (b[2] - b[1]) * .5, -4.5, 6.2, 1.5, run=True, emo="радость")[0] if l2 < 2.2 else kid(Cm, "Эмма", -1.2, 6.2, "three", "радость", pose=dict(stand=True, arms=[(30, 50), (40, 60)]))
    o += walker(Cm, "Фил", t, b[1] + (b[2] - b[1]) * .5 + .3, 5.5, 6.0, -1.5, run=True, emo="радость")[0] if l2 < 2.4 else kid(Cm, "Фил", 2.2, 6.0, "three", "радость", pose=dict(stand=True), flip=True)
    return fin(cam(o, 1.0, 0, 0))


def desk(Cm, X, Z, score=None, a=0.0):
    k = Cm.k(Z); x, y = Cm.p(X, .75, Z); o = ""
    o += f'<rect x="{x - .6 * k:.1f}" y="{y:.1f}" width="{1.2 * k:.1f}" height="{.08 * k:.1f}" fill="#b08a62"/>'
    o += f'<rect x="{x - .55 * k:.1f}" y="{y:.1f}" width="{.06 * k:.1f}" height="{.75 * k:.1f}" fill="#9a7552"/><rect x="{x + .49 * k:.1f}" y="{y:.1f}" width="{.06 * k:.1f}" height="{.75 * k:.1f}" fill="#9a7552"/>'
    o += f'<rect x="{x - .25 * k:.1f}" y="{y - .03 * k:.1f}" width="{.5 * k:.1f}" height="{.04 * k:.1f}" fill="#fbf8f0"/>'
    return o


def s_tests(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.38])
    if k == 0:   # класс: ряды парт уходят вглубь, дети пишут
        Cm = Cam(540, 640, 1300, 1.6)
        o = f'<rect x="-300" y="-400" width="1680" height="2700" fill="#efe3cf"/>' + Cm.poly([(-6, 0, 3), (6, 0, 3), (6, 0, 30), (-6, 0, 30)], fill="#d9c2a0")
        for zz in range(4, 30, 3):
            o += Cm.poly([(-6, 0, zz), (6, 0, zz), (6, 0, zz + .05), (-6, 0, zz + .05)], fill="#c8ae8a")
        o += f'<rect x="{Cm.p(-6, 3, 30)[0]:.0f}" y="{Cm.p(0, 3.2, 30)[1]:.0f}" width="{Cm.p(6, 3, 30)[0] - Cm.p(-6, 3, 30)[0]:.0f}" height="{Cm.p(0, 0, 30)[1] - Cm.p(0, 3.2, 30)[1]:.0f}" fill="#e6d6bc"/>'
        o += f'<rect x="{Cm.p(-2, 3, 30)[0]:.0f}" y="{Cm.p(0, 2.6, 30)[1]:.0f}" width="{Cm.p(2, 3, 30)[0] - Cm.p(-2, 3, 30)[0]:.0f}" height="{Cm.p(0, 1.4, 30)[1] - Cm.p(0, 2.6, 30)[1]:.0f}" fill="#5b6e5c"/>'
        names = [("Джильда", -1.3, 9), ("Дон", 1.3, 9), ("Фил", -1.3, 6.5), ("Эмма", -1.3, 4.2), ("Норман", 1.3, 4.2), ("Рэй", 1.3, 6.5)]
        for n, X, Z in sorted(names, key=lambda q: -q[2]):
            o += kid(Cm, n, X, Z + .5, "back", pose=dict(stand=True, arms=[(20, 60), (20, 60)])) + desk(Cm, X, Z)
        return fin(cam(o, 1.0 + .06 * ss(lt / 3), 30 * ss(lt / 3), 0))
    # трое в ряд, над каждым загорается «300»
    l2 = lt - (b[2] - b[1]) * .38
    o = f'<rect width="1080" height="1920" fill="#f4e9d6"/><rect y="1240" width="1080" height="700" fill="#e4d2b4"/>'
    cs = b[4]; tn = [c[0] for c in cs[-3:]]   # моменты имён
    for j, (n, x) in enumerate((("Эмма", 230), ("Норман", 540), ("Рэй", 850))):
        a = ss((t - tn[j]) / .3)
        emo = "радость" if n == "Эмма" else "спокойствие"
        o += C.char(n, "front", emo, x=x, y=1250, s=1.55, pose=dict(stand=True))
        if a > 0:
            o += (f'<g transform="translate({x} 560) scale({.6 + .4 * a:.2f})" opacity="{a:.2f}"><rect x="-120" y="-70" width="240" height="120" rx="20" fill="#fffaf0" stroke="#d9482f" stroke-width="7"/>'
                  f'<text x="0" y="20" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#d9482f">300</text></g>')
    return fin(cam(o, 1.0 + .04 * ss(l2 / 4)))


def s_rules(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.42])
    if k == 0:   # вид сверху вниз: лужайка, ограда, за ней тёмный лес; дети играют в догонялки внутри
        Cm = Cam(540, 560, 1300, 6)
        o = sky(DAY, 600) + forest(Cm, 46, -40, 40, DAY, 14, seed=11, step=2.5) + Cm.poly([(-40, 0, 30), (40, 0, 30), (40, 0, 60), (-40, 0, 60)], fill="#7f9c74")
        o += fence(Cm, 30, -40, 40, DAY) + forest(Cm, 33, -40, 40, DAY, 12, seed=12, step=3.5)
        for n, X0, Z, v in (("Эмма", -5, 9, 2.2), ("Дон", -7, 10, 2.0), ("Фил", 5, 8.5, -1.8), ("Джильда", 6, 11, -1.6), ("Рэй", -2, 13, .6)):
            o += walker(Cm, n, t, b[1], X0, Z, v, run=abs(v) > 1)[0]
        return fin(cam(o, 1.0 + .05 * ss(lt / 3), 0, 60 - 60 * ss(lt / 3)))
    l2 = lt - (b[2] - b[1]) * .42   # ворота крупно, к ним ведёт дорожка; табличка-запрет
    Cm = Cam(540, 1000, 1400, 1.3)
    o = sky(DAY, 1000) + forest(Cm, 22, -24, 24, DAY, 11, seed=13) + fence(Cm, 12, -20, -3.6, DAY) + fence(Cm, 12, 3.6, 20, DAY)
    o += gate(Cm, 0, 12, opn=0, lamp=0) + path_strip(Cm, 0, 0, 2, 12, 1.4, "#e6d9b8")
    o += kid(Cm, "Норман", -1.5, 4.0, "back", pose=dict(stand=True)) + kid(Cm, "Эмма", -.4, 3.8, "back", pose=dict(stand=True))
    return fin(cam(o, 1.0 + .06 * ss(l2 / 3), 0, 0))


def s_conny(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.5])
    if k == 0:   # у дверей: Конни в три четверти машет, дети вокруг
        Cm = Cam(540, 1000, 1500, 1.2)
        o = sky(EVE, 1000) + house(Cm, 0, 16)
        wave = 70 + 25 * math.sin(lt * 9)
        o += kid(Cm, "Джильда", -2.2, 7.4, "three", "грусть", pose=dict(stand=True)) + kid(Cm, "Дон", 1.9, 7.6, "three", "радость", pose=dict(stand=True, arms=[None, (wave, 20)]), flip=True)
        o += kid(Cm, "Эмма", -1.6, 6.0, "three", "радость", pose=dict(stand=True, arms=[None, (wave, 20)]))
        o += kid(Cm, "Конни", .6, 5.2, "three", "радость", pose=dict(stand=True, arms=[None, (wave, 20)]), flip=True)
        return fin(cam(o, 1.0 + .05 * ss(lt / 3), 0, 0))
    l2 = lt - (b[2] - b[1]) * .5   # Мама и Конни уходят по дорожке к воротам (со спины)
    Cm = Cam(540, 900, 1300, 1.5)
    o = sky(EVE, 900) + forest(Cm, 34, -30, 30, EVE, 12, seed=21) + fence(Cm, 24, -26, -3.6, EVE) + fence(Cm, 24, 3.6, 26, EVE) + gate(Cm, 0, 24, 0)
    o += path_strip(Cm, 0, 0, 2, 24, 1.3, "#e2cfac")
    z = 3.6 + .6 * l2; ph = 2 * math.pi * .6 * l2 * PPM / C.stride_units()
    o += kid(Cm, "Изабелла", .5, z, "back", pose=dict(ph=ph)) + kid(Cm, "Конни", -.4, z, "back", pose=dict(ph=ph + 1.2))
    return fin(cam(o, 1.0, 0, 0))


def s_bunny(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.45])
    if k == 0:   # стол в столовой, на нём забытый заяц
        o = f'<rect width="1080" height="1920" fill="#e9dcc4"/><rect y="1120" width="1080" height="800" fill="#c49a70"/><rect y="1120" width="1080" height="18" fill="#a77d58"/>'
        o += f'<rect x="120" y="380" width="300" height="420" rx="140" fill="#f6c992" opacity=".55"/><rect x="660" y="380" width="300" height="420" rx="140" fill="#f6c992" opacity=".55"/>'
        o += bunny(540, 1180, 4.2, -6)
        return fin(cam(o, 1.0 + .08 * ss(lt / 3), 0, -40 * ss(lt / 3)))
    l2 = lt - (b[2] - b[1]) * .45   # Эмма берёт зайца, Норман рядом
    o = f'<rect width="1080" height="1920" fill="#e9dcc4"/>'
    lift = ss(l2 / .8)
    o += C.char("Норман", "three", "задумчивость", x=760, y=1560, s=2.4, pose=dict(stand=True))
    o += C.char("Эмма", "three", "удивление", x=380, y=1560, s=2.5, pose=dict(stand=True, arms=[None, (30 + 60 * lift, 50)]))
    o += f'<rect y="1300" width="1080" height="640" fill="#c49a70"/><rect y="1300" width="1080" height="16" fill="#a77d58"/>'
    o += bunny(430 + 60 * lift, 1320 - 200 * lift, 1.6, -10)
    return fin(cam(o, 1.0 + .04 * ss(l2 / 3)))


class CamX(Cam):
    """Камера едет вбок вместе с героями (ox метров): ближние предметы проезжают быстрее дальних."""
    def __init__(self, *a, ox=0.0):
        super().__init__(*a); self.ox = ox

    def p(self, X, Y, Z):
        return super().p(X - self.ox, Y, Z)


def s_run(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.5])
    if k == 0:   # ночной лес сбоку: камера едет с бегущими, стволы переднего плана проносятся
        v = 1.7; Cm = CamX(540, 1060, 1500, 1.0, ox=v * lt - 1)
        o = sky(NIGHT, 1060) + f'<circle cx="820" cy="380" r="60" fill="#e9e6d6" opacity=".85"/>'
        o += forest(Cm, 18, -20, 30, NIGHT, 10, seed=31)
        o += walker(Cm, "Норман", t, b[1], -1.6, 5.0, v, run=True, view="side", emo="испуг")[0]
        o += walker(Cm, "Эмма", t, b[1], -.2, 4.5, v, run=True, view="side", emo="испуг")[0]
        o += forest(Cm, 2.6, -8, 30, dict(NIGHT, tree=("#121828", "#0f1422", "#0c111d"), trunk="#0f1320"), 7, seed=36, step=4)
        return fin(o, dark=True)
    l2 = lt - (b[2] - b[1]) * .5   # навстречу камере по тропе
    Cm = Cam(540, 940, 1300, 1.3)
    o = sky(NIGHT, 940) + forest(Cm, 30, -24, 24, NIGHT, 12, seed=33) + path_strip(Cm, 0, 0, 1, 30, 1.2, "#323c56")
    o += forest(Cm, 10, -16, -3, NIGHT, 9, seed=34, step=2.5) + forest(Cm, 10, 3, 16, NIGHT, 9, seed=35, step=2.5)
    z = 9 - 1.7 * l2; ph = 2 * math.pi * 1.7 * l2 * PPM / C.stride_units(True)
    o += kid(Cm, "Норман", .7, z + .4, "front", "испуг", pose=dict(ph=ph + 2, run=True)) + kid(Cm, "Эмма", -.6, z, "front", "испуг", pose=dict(ph=ph, run=True))
    return fin(o, dark=True)


def s_truck(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.34, .68])
    if k == 0:   # ворота открыты, свет фонаря, грузовик
        Cm = Cam(540, 1000, 1400, 1.2)
        o = sky(NIGHT, 1000) + forest(Cm, 28, -24, 24, NIGHT, 11, seed=4) + fence(Cm, 14, -20, -3.6, NIGHT, True) + fence(Cm, 14, 3.6, 20, NIGHT, True)
        o += gate(Cm, 0, 14, opn=ss(lt / 1.5), night=True, lamp=1) + truck(Cm, .8, 18)
        o += kid(Cm, "Эмма", -1.0, 4.4, "back", "испуг", pose=dict(stand=True)) + kid(Cm, "Норман", .1, 4.7, "back", "испуг", pose=dict(stand=True))
        return fin(cam(o, 1.0 + .08 * ss(lt / 3), 0, 0), dark=True)
    if k == 1:   # кузов изнутри: рука Конни и красный цветок (без крови)
        l2 = lt - (b[2] - b[1]) * .34
        o = '<rect width="1080" height="1920" fill="#1a1f2a"/><rect y="1100" width="1080" height="820" fill="#2a303c"/>'
        o += '<path d="M0 1100 L1080 1060 L1080 1100 Z" fill="#363e4c"/>'
        o += '<path d="M160 1260 Q300 1230 470 1250 L470 1290 Q300 1290 160 1300 Z" fill="#f8f3ec" opacity=".9"/>'
        o += f'<circle cx="490" cy="1270" r="26" fill="{C.SKIN}" stroke="{C.SKIN_OL}" stroke-width="3"/>'
        fx, fy = 640, 1180
        o += f'<g transform="translate({fx} {fy}) scale({1 + .05 * math.sin(l2 * 2):.3f})">'
        o += '<path d="M0 60 Q-20 140 -60 200" stroke="#4d7a4a" stroke-width="10" fill="none"/>'
        for a in range(0, 360, 45):
            o += f'<ellipse cx="0" cy="-32" rx="22" ry="38" fill="#d63a3a" transform="rotate({a})"/>'
        o += '<circle r="18" fill="#7a1a1a"/></g>'
        o += bunny(260, 1700, 1.3, -20)
        return fin(cam(o, 1.0 + .1 * ss(l2 / 3), 0, -40 * ss(l2 / 3)), dark=True)
    l2 = lt - (b[2] - b[1]) * .68   # лица Эммы и Нормана крупно
    o = sky(NIGHT, 1900)
    o += big_head("Норман", 730, 1780, 3.4, "three", "испуг", flip=True) + big_head("Эмма", 350, 1840, 3.6, "three", "испуг")
    return fin(cam(o, 1.0 + .04 * ss(l2 / 3)), dark=True)


def monster(x, y, h, step=0.0, eye=1.0):
    """Свой дизайн: высокая тёмная фигура в плаще, длинные пальцы, одна светящаяся щель вместо лица. Ноги переставляются."""
    s = h / 600
    o = f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">'
    for sg, ph in ((-1, 0), (1, math.pi)):
        a = 12 * math.sin(step + ph)
        o += f'<path d="M{sg * 40} -240 L{sg * 40 + a * 6:.0f} -10 L{sg * 40 + a * 6 + 40:.0f} 0" stroke="#0b0d14" stroke-width="44" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += '<path d="M-120 -230 C-140 -420 -80 -560 0 -600 C80 -560 140 -420 120 -230 Q0 -200 -120 -230 Z" fill="#10131d"/>'
    o += '<path d="M-110 -420 C-180 -360 -200 -260 -190 -170 L-170 -160 C-160 -250 -130 -330 -96 -380 Z" fill="#0b0e17"/>'
    for j in range(4):
        o += f'<path d="M{-186 + j * 6} -170 L{-196 + j * 9} -110" stroke="#0b0e17" stroke-width="8" stroke-linecap="round"/>'
    o += f'<path d="M-40 -500 Q0 -515 40 -500" stroke="#f0d070" stroke-width="10" stroke-linecap="round" opacity="{eye:.2f}"/>'
    return o + '</g>'


def s_demons(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.45])
    if k == 0:   # низкий ракурс из-под грузовика: огромные фигуры проходят
        o = '<rect width="1080" height="1920" fill="#141a2a"/><rect y="1180" width="1080" height="740" fill="#1c2232"/>'
        o += '<rect x="-20" y="0" width="1120" height="380" fill="#090b11"/><circle cx="160" cy="380" r="90" fill="#08090e"/><circle cx="900" cy="380" r="90" fill="#08090e"/>'
        o += monster(900 - 120 * lt, 1220, 1050, lt * 3.0, eye=.9) + monster(1200 - 120 * lt, 1260, 980, lt * 3.0 + 1, eye=.7)
        o += C.char("Эмма", "three", "испуг", x=230, y=1600, s=1.5, pose=dict(stand=True, arms=[None, (60, 80)]))
        o += C.char("Норман", "three", "испуг", x=410, y=1640, s=1.55, pose=dict(stand=True, arms=[None, (75, 95)]))
        return fin(cam(o, 1.04, 0, 0), dark=True)
    l2 = lt - (b[2] - b[1]) * .45   # силуэты над кузовом: щели глаз, длинная рука тянется к цветку
    o = '<rect width="1080" height="1920" fill="#10141f"/>'
    o += monster(540, 1700, 1500, 0, eye=ss(l2 / .6))
    o += f'<rect y="1500" width="1080" height="420" fill="#2a303c"/>'
    o += f'<g transform="translate(560 {1520 - 60 * ss(l2 / 2):.0f})">' + "".join(f'<ellipse cx="0" cy="-22" rx="14" ry="24" fill="#d63a3a" transform="rotate({a})"/>' for a in range(0, 360, 45)) + '<circle r="12" fill="#7a1a1a"/></g>'
    return fin(cam(o, 1.0 + .06 * ss(l2 / 3)), dark=True)


def s_end(t, u, b):
    lt = lt_(t, b); k = shot(t, b, [.5])
    if k == 0:   # дом ночью вдали; двое бредут назад по лужайке (со спины)
        Cm = Cam(540, 900, 1400, 1.4)
        o = sky(NIGHT, 900) + forest(Cm, 40, -40, 40, NIGHT, 13, seed=2, step=3) + house(Cm, 0, 30, night=True, lit=.9)
        z = 3.6 + .55 * lt; ph = 2 * math.pi * .55 * lt * PPM / C.stride_units()
        o += kid(Cm, "Норман", .6, z, "back", "грусть", pose=dict(ph=ph + 2)) + kid(Cm, "Эмма", -.6, z, "back", "грусть", pose=dict(ph=ph))
        return fin(cam(o, 1.0, 0, 0), dark=True)
    l2 = lt - (b[2] - b[1]) * .5   # вид сверху: приют внутри ограды, со всех сторон лес; ограда как загон
    o = '<rect width="1080" height="1920" fill="#1a2236"/>'
    r = random.Random(9)
    for j in range(70):
        x = r.random() * 1080; y = r.random() * 1920
        if 250 < x < 830 and 640 < y < 1300:
            continue
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{40 + r.random() * 50:.0f}" fill="{["#22304a", "#1d2a42", "#273650"][j % 3]}"/>'
    o += '<rect x="270" y="660" width="540" height="620" rx="30" fill="#2c3a56" stroke="#5a6680" stroke-width="8" stroke-dasharray="4 18"/>'
    o += '<rect x="420" y="820" width="240" height="140" fill="#8a8ea6"/><rect x="420" y="820" width="240" height="40" fill="#2c3348"/>'
    o += '<rect x="512" y="1262" width="56" height="30" fill="#f3d38a" opacity=".8"/>'
    return fin(cam(o, 1.25 - .25 * ss(l2 / 3)), dark=True)


SC = {"hook": s_hook, "house": s_house, "mama": s_mama, "tests": s_tests, "rules": s_rules, "conny": s_conny,
      "bunny": s_bunny, "run": s_run, "truck": s_truck, "demons": s_demons, "end": s_end}


def frame(t):
    return assemble(t, TL, SC, title="ОБЕЩАННЫЙ НЕВЕРЛЕНД")


if __name__ == "__main__":
    main(__file__, TL, TOTAL, frame, os.path.join(HERE, "video", "neverland-test.mp4"), os.path.join(HERE, "vframes"))
