#!/usr/bin/env python3
"""Детальные фоны для пересказов Neverland: настоящая перспектива (одна камера Cam на план, мир в метрах),
объёмные дома и мебель (видимые грани по положению камеры), воздушная перспектива (дальнее светлее и голубее),
свет с одной стороны и падающие тени, трава, облака, туман, свет фонарей. Пастель, тонкие контуры."""
import math, random
from persp import Cam

SUN = (-1.0, .45)            # тени падают вправо и чуть назад


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def poly(Cm, pts, fill, extra=""):
    return '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in (Cm.p(*q) for q in pts)) + f'" fill="{fill}" {extra}/>'


def line(Cm, a, b, col, w, extra=""):
    p, q = Cm.p(*a), Cm.p(*b)
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w:.2f}" {extra}/>'


def haze(col, Z, P, k=1.0):
    """Воздушная перспектива: чем дальше, тем ближе к цвету неба у горизонта."""
    return mix(col, P["sky"][1], max(0.0, min(.75, (Z - 8) / 70 * k)))


# ---------------------------------------------------------------- небо, земля
def sky(P, hy, seed=1, clouds=True, stars=False, moon=None):
    o = (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["sky"][0]}"/>'
         f'<stop offset="1" stop-color="{P["sky"][1]}"/></linearGradient></defs>'
         f'<rect x="-500" y="-600" width="2080" height="{hy + 600}" fill="url(#sk)"/>')
    r = random.Random(seed)
    if stars:
        for _ in range(120):
            x = r.uniform(-200, 1280); y = r.uniform(-300, hy - 60); a = r.uniform(.25, .9)
            o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(.8, 2.2):.1f}" fill="#f4f0dc" opacity="{a:.2f}"/>'
    if moon:
        mx, my, mr = moon
        o += (f'<defs><radialGradient id="mg"><stop offset="0" stop-color="#f6f1da" stop-opacity=".45"/><stop offset="1" stop-color="#f6f1da" stop-opacity="0"/></radialGradient></defs>'
              f'<circle cx="{mx}" cy="{my}" r="{mr * 5}" fill="url(#mg)"/><circle cx="{mx}" cy="{my}" r="{mr}" fill="#f3eed6"/>'
              f'<circle cx="{mx - mr * .3:.0f}" cy="{my - mr * .2:.0f}" r="{mr * .18:.0f}" fill="#e2dcc2"/><circle cx="{mx + mr * .35:.0f}" cy="{my + mr * .3:.0f}" r="{mr * .12:.0f}" fill="#e2dcc2"/>')
    if clouds:
        cc = P.get("cloud", "#ffffff")
        for j in range(5):
            cx = r.uniform(-150, 1230); cy = r.uniform(80, hy - 260); w = r.uniform(160, 340)
            o += f'<g opacity="{r.uniform(.35, .7):.2f}">'
            for q in range(6):
                o += f'<ellipse cx="{cx + (q - 2.5) * w * .22 + r.uniform(-20, 20):.0f}" cy="{cy - abs(q - 2.5) * -6 - r.uniform(0, 30):.0f}" rx="{w * r.uniform(.18, .3):.0f}" ry="{w * r.uniform(.1, .17):.0f}" fill="{cc}"/>'
            o += f'<ellipse cx="{cx:.0f}" cy="{cy + w * .08:.0f}" rx="{w * .7:.0f}" ry="{w * .06:.0f}" fill="{mix(cc, P["sky"][1], .4)}"/></g>'
    return o


def ground(Cm, P, hy, seed=2, tufts=260, flowers=40, zmin=2.0, zmax=60.0, xr=30):
    o = (f'<defs><linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haze(P["g"][0], 60, P)}"/>'
         f'<stop offset=".25" stop-color="{P["g"][0]}"/><stop offset="1" stop-color="{P["g"][1]}"/></linearGradient></defs>'
         f'<rect x="-500" y="{hy - 1}" width="2080" height="{2600 - hy}" fill="url(#gr)"/>')
    r = random.Random(seed)
    # пятна света и тени на траве (большие, плоские, в перспективе)
    for _ in range(14):
        X = r.uniform(-xr, xr); Z = r.uniform(zmin + 2, zmax * .6); w = r.uniform(2, 6); d = r.uniform(1, 3)
        col = P["g"][0] if r.random() < .5 else P["g"][2]
        o += poly(Cm, [(X - w, 0, Z - d), (X + w, 0, Z - d), (X + w * 1.1, 0, Z + d), (X - w * 1.1, 0, Z + d)], col, 'opacity=".35"')
    pts = []
    for _ in range(tufts):
        Z = zmin + (zmax - zmin) * r.random() ** 2.2; X = r.uniform(-xr, xr) * (Z / zmax * .8 + .2)
        pts.append((Z, X))
    for Z, X in sorted(pts, reverse=True):
        x, y = Cm.p(X, 0, Z); k = Cm.k(Z); h = .14 * k
        if y < hy or h < 1.2 or (hasattr(Cm, "vis") and not Cm.vis(Z)):
            continue
        c = haze(P["g"][2] if r.random() < .6 else P["g"][3], Z, P)
        o += (f'<path d="M{x - h * .5:.1f} {y:.1f} Q{x - h * .45:.1f} {y - h * .6:.1f} {x - h * .8:.1f} {y - h:.1f} M{x:.1f} {y:.1f} Q{x + h * .1:.1f} {y - h * .8:.1f} {x + h * .05:.1f} {y - h * 1.3:.1f} '
              f'M{x + h * .45:.1f} {y:.1f} Q{x + h * .5:.1f} {y - h * .6:.1f} {x + h * .85:.1f} {y - h * .95:.1f}" stroke="{c}" stroke-width="{max(1, h * .14):.1f}" fill="none" stroke-linecap="round"/>')
    for _ in range(flowers):
        Z = zmin + (zmax * .5 - zmin) * r.random() ** 1.6; X = r.uniform(-xr, xr) * (Z / zmax + .3)
        x, y = Cm.p(X, 0, Z); k = Cm.k(Z)
        if y < hy or (hasattr(Cm, "vis") and not Cm.vis(Z)):
            continue
        col = r.choice(P.get("flowers", ["#fff8ec", "#f6dc7a", "#f2b8b0"]))
        o += f'<circle cx="{x:.1f}" cy="{y - .05 * k:.1f}" r="{max(.8, .045 * k):.1f}" fill="{col}"/>'
    return o


def path(Cm, P, X0, X1, Z0, Z1, w, col, seed=3):
    """Дорожка из гравия: края с камешками, сужается к горизонту."""
    r = random.Random(seed)
    o = poly(Cm, [(X0 - w, 0, Z0), (X0 + w, 0, Z0), (X1 + w, 0, Z1), (X1 - w, 0, Z1)], col)
    o += poly(Cm, [(X0 - w, 0, Z0), (X0 - w * .55, 0, Z0), (X1 - w * .55, 0, Z1), (X1 - w, 0, Z1)], mix(col, "#000000", .05), 'opacity=".6"')
    for j in range(140):
        tt = r.random() ** 1.5; Z = Z0 + (Z1 - Z0) * tt; X = X0 + (X1 - X0) * tt + r.uniform(-w, w)
        x, y = Cm.p(X, 0, Z); k = Cm.k(Z)
        o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{max(.6, .05 * k):.1f}" ry="{max(.4, .025 * k):.1f}" fill="{mix(col, "#6a5a48", r.uniform(.15, .35))}" opacity=".7"/>'
    for sg in (-1, 1):
        tt = 0.0
        while tt < 1:
            Z = Z0 + (Z1 - Z0) * tt; X = X0 + (X1 - X0) * tt + sg * w
            x, y = Cm.p(X, 0, Z); k = Cm.k(Z)
            o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{max(.8, .12 * k):.1f}" ry="{max(.5, .06 * k):.1f}" fill="{mix(col, "#8a7a64", .45)}"/>'
            tt += .25 / max(1, (Z1 - Z0)) * (1 + max(0, Z - getattr(Cm, "oz", 0)) / 6)
    return o


# ---------------------------------------------------------------- деревья и лес
def tree(Cm, P, X, Z, h=8.0, seed=0, shadow=True):
    """Дерево: ствол с ветвями, крона-купол из множества кластеров. Свет в два тона: сторона к солнцу (слева сверху)
    светлая, низ и правый край в тени, тёмные просветы внутри, тонкий светлый край. Без контура."""
    if hasattr(Cm, "vis") and not Cm.vis(Z):
        return ""
    r = random.Random(seed); k = Cm.k(Z); x, y = Cm.p(X, 0, Z)
    if x < -700 or x > 1800:
        return ""
    tc = haze(P["trunk"], Z, P); d0, d1, d2 = (haze(c, Z, P) for c in P["tree"])
    dd = mix(d2, "#0a140e", .35); hi = mix(d0, "#fffbe0", .35)
    S = k * h / 8; o = ""
    if shadow:
        o += f'<ellipse cx="{x + .9 * k:.1f}" cy="{y + .15 * k:.1f}" rx="{1.9 * S:.1f}" ry="{.38 * k:.1f}" fill="#1c2a1c" opacity=".18"/>'
    tw = .22 * S
    o += (f'<path d="M{x - tw * 1.5:.1f} {y:.1f} Q{x - tw:.1f} {y - .1 * k:.1f} {x - tw * .8:.1f} {y - h * .2 * k:.1f} L{x - tw * .45:.1f} {y - h * .6 * k:.1f} '
          f'L{x + tw * .45:.1f} {y - h * .6 * k:.1f} L{x + tw * .8:.1f} {y - h * .2 * k:.1f} Q{x + tw:.1f} {y - .1 * k:.1f} {x + tw * 1.5:.1f} {y:.1f} Z" fill="{tc}"/>')
    for (bx, by0, by1) in ((-1.2, .36, .62), (1.1, .42, .68), (-.5, .5, .74)):
        o += f'<path d="M{x:.1f} {y - h * by0 * k:.1f} Q{x + bx * .3 * S:.1f} {y - h * (by0 + .1) * k:.1f} {x + bx * S:.1f} {y - h * by1 * k:.1f}" stroke="{tc}" stroke-width="{tw * .5:.1f}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{x + tw * .15:.1f} {y:.1f} L{x + tw * .2:.1f} {y - h * .6 * k:.1f} L{x + tw * .45:.1f} {y - h * .6 * k:.1f} L{x + tw * 1.5:.1f} {y:.1f} Z" fill="#000" opacity=".18"/>'
    # купол кроны: кластеры по эллипсу
    cx0 = x; cy0 = y - h * .74 * k; RX = 1.75 * S; RY = 1.45 * S
    cl = []
    for j in range(26):
        a = r.uniform(0, 2 * math.pi); d = r.random() ** .6
        u, v = math.cos(a) * d, math.sin(a) * d
        cl.append((cx0 + u * RX, cy0 + v * RY * (1.0 if v < 0 else .8), r.uniform(.42, .7) * S, u, v))
    cl.sort(key=lambda q: q[4])
    base = "".join(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}"/>' for cx, cy, R, u, v in cl)
    o += f'<g fill="{dd}">{base}</g>'
    for cx, cy, R, u, v in cl:     # средний тон, сдвинут к свету
        L = -.55 * u - .65 * v
        if L > -.55:
            o += f'<circle cx="{cx - R * .12:.1f}" cy="{cy - R * .14:.1f}" r="{R * .86:.1f}" fill="{d2 if L < 0 else d1}"/>'
    for cx, cy, R, u, v in cl:     # светлая сторона
        L = -.55 * u - .65 * v
        if L > .1:
            o += f'<circle cx="{cx - R * .25:.1f}" cy="{cy - R * .28:.1f}" r="{R * .55:.1f}" fill="{d0}"/>'
        if L > .5:
            o += f'<circle cx="{cx - R * .38:.1f}" cy="{cy - R * .42:.1f}" r="{R * .22:.1f}" fill="{hi}" opacity=".8"/>'
    for _ in range(4):             # тёмные просветы
        a = r.uniform(.2, 2.6); d = r.uniform(.2, .55)
        o += f'<ellipse cx="{cx0 + math.cos(a) * RX * d:.1f}" cy="{cy0 + math.sin(a) * RY * d * .7:.1f}" rx="{.18 * S:.1f}" ry="{.1 * S:.1f}" fill="{dd}" opacity=".7"/>'
    for _ in range(9):             # листья по краю (зубчатый силуэт)
        a = r.uniform(math.pi * .9, math.pi * 2.1)
        o += f'<circle cx="{cx0 + math.cos(a) * RX * 1.02:.1f}" cy="{cy0 + math.sin(a) * RY * 1.02:.1f}" r="{.16 * S:.1f}" fill="{d1 if math.cos(a) < .2 else d2}"/>'
    return o


def meadow_hills(Cm, P, seed=7, z0=11.0, z1=70.0, xr=60, night=False, hmin=.5, hmax=1.4):
    """Холмистая поляна: невысокие бугры травы, вдали сливаются в волнистую линию. Каждый бугор — силуэт в своей
    глубине со светлой макушкой и тенью у подножия; дальние в дымке."""
    r = random.Random(seed); hs = []
    Z = z0
    while Z < z1:
        X = r.uniform(-xr, xr) * (.35 + Z / z1)
        hs.append((Z, X, r.uniform(5, 11) * (1 + Z / 40), r.uniform(hmin, hmax) * (1 + Z / 50)))
        Z += r.uniform(1.5, 4.0)
    g0, g1 = P["g"][0], P["g"][2]
    o = ""
    for Z, X, w, hh in sorted(hs, reverse=True):
        if hasattr(Cm, "vis") and not Cm.vis(Z):
            continue
        top = []
        for j in range(17):
            u = -1 + j / 8; top.append((X + u * w, hh * (.5 + .5 * math.cos(math.pi * u)), Z))
        base = haze(mix(g0, g1, .7), Z, P) if not night else mix("#1a2232", "#000000", .1)
        o += poly(Cm, top + [(X + w, 0, Z + .6), (X - w, 0, Z + .6)], base)
        hi = [(x, y, Z) for x, y, _ in top[4:13]]
        o += poly(Cm, hi + [(x, y * .55, Z) for x, y, _ in reversed(top[4:13])], haze(mix(g0, "#fff6d8", .22), Z, P) if not night else "#212b3e", 'opacity=".8"')
    return o


def conifer(Cm, P, X, Z, h=14.0, seed=0):
    """Одинокая высокая ель у дома (как в кадре владельца): ярусы хвои, светлая сторона к солнцу."""
    if hasattr(Cm, "vis") and not Cm.vis(Z):
        return ""
    r = random.Random(seed); c1, c2 = haze("#3e5a3c", Z, P), haze("#2c4430", Z, P)
    o = poly(Cm, [(X - .15, 0, Z), (X + .15, 0, Z), (X + .1, h * .3, Z), (X - .1, h * .3, Z)], haze("#4a3a2c", Z, P))
    n = 9
    for j in range(n):
        y0 = h * (.12 + .86 * j / n); w = 2.6 * (1 - j / n) + .3; y1 = y0 + h * .22
        jt = r.uniform(-.15, .15)
        o += poly(Cm, [(X - w, y0, Z), (X + w, y0, Z), (X + jt, y1, Z)], c2)
        o += poly(Cm, [(X - w, y0, Z), (X - w * .1, y0, Z), (X + jt, y1, Z)], c1)
    return o


def forest_band(Cm, P, Z, h, seed, x0=-60, x1=60, step=2.6, jitter=1.5):
    r = random.Random(seed); o = []
    X = x0
    while X < x1:
        o.append((Z + r.uniform(0, jitter), X + r.uniform(-.8, .8), h * r.uniform(.8, 1.25), r.randint(0, 9999)))
        X += step * r.uniform(.7, 1.2)
    return "".join(tree(Cm, P, X_, Z_, h_, s_, shadow=Z_ < 25) for Z_, X_, h_, s_ in sorted(o, reverse=True))


def far_forest(Cm, P, Z, h, seed, col=None):
    """Силуэт дальнего леса бугристой лентой (воздушная перспектива)."""
    r = random.Random(seed); c = haze(col or P["tree"][1], Z, P, 1.3)
    pts = []
    X = -90
    while X < 90:
        hh = h * r.uniform(.7, 1.2); pts.append(Cm.p(X, hh, Z)); X += r.uniform(1.5, 3.5)
    y0 = Cm.p(0, 0, Z)[1]
    d = f"M-500 {y0:.0f} L{pts[0][0]:.0f} {pts[0][1]:.0f} "
    for a, b in zip(pts, pts[1:]):
        d += f"Q{(a[0] + b[0]) / 2:.0f} {min(a[1], b[1]) - abs(b[0] - a[0]) * .35:.0f} {b[0]:.0f} {b[1]:.0f} "
    d += f"L1580 {y0:.0f} Z"
    return f'<path d="{d}" fill="{c}"/>'


# ---------------------------------------------------------------- объёмы
def box(Cm, x0, x1, y0, y1, z0, z1, front, side, top, ol=None):
    o = ""; st = f'stroke="{ol}" stroke-width="1" stroke-linejoin="round"' if ol else ""
    if x0 > 0:
        o += poly(Cm, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side, st)
    if x1 < 0:
        o += poly(Cm, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], side, st)
    if y1 < Cm.h:
        o += poly(Cm, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top, st)
    elif y0 > Cm.h:
        o += poly(Cm, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], top, st)
    o += poly(Cm, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], front, st)
    return o


def window_front(Cm, x0, x1, y0, y1, z, P, lit=0.0, shutters=True, night=False, frame=None):
    """Окно на фасаде: глубина откоса, рама с переплётом, подоконник, ставни, отражение неба или свет внутри."""
    k = Cm.k(z); o = ""
    glass = mix("#9db4c8", "#f3d28a", lit) if not night else mix("#2a3550", "#f6cf7c", lit)
    frame = (frame or "#fbf7ef") if not night else "#8f93a8"
    o += poly(Cm, [(x0 - .06, y0 - .06, z), (x1 + .06, y0 - .06, z), (x1 + .06, y1 + .06, z), (x0 - .06, y1 + .06, z)], mix(frame, "#000000", .08))
    o += poly(Cm, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], glass)
    if lit > .05:
        a, b = Cm.p(x0, y1, z), Cm.p(x1, y0, z)
        o += f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0] - a[0]:.1f}" height="{b[1] - a[1]:.1f}" fill="#ffe2a0" opacity="{.35 * lit:.2f}" filter="url(#soft)"/>'
    else:   # блик неба
        o += poly(Cm, [(x0 + .05, y1 - .05, z), (x0 + (x1 - x0) * .55, y1 - .05, z), (x0 + .05, y1 - (y1 - y0) * .55, z)], "#ffffff", 'opacity=".28"')
    xm = (x0 + x1) / 2; ym = y0 + (y1 - y0) * .55
    o += line(Cm, (xm, y0, z), (xm, y1, z), frame, max(1, .05 * k)) + line(Cm, (x0, ym, z), (x1, ym, z), frame, max(1, .05 * k))
    o += poly(Cm, [(x0, y0, z), (x1, y0, z), (x1, y0 + .05, z), (x0, y0 + .05, z)], frame)
    o += poly(Cm, [(x0, y1 - .05, z), (x1, y1 - .05, z), (x1, y1, z), (x0, y1, z)], frame)
    o += poly(Cm, [(x0, y0, z), (x0, y1, z), (x0 + .05, y1, z), (x0 + .05, y0, z)], frame) + poly(Cm, [(x1 - .05, y0, z), (x1 - .05, y1, z), (x1, y1, z), (x1, y0, z)], frame)
    o += poly(Cm, [(x0 - .12, y0 - .1, z - .08), (x1 + .12, y0 - .1, z - .08), (x1 + .12, y0, z - .08), (x0 - .12, y0, z - .08)], frame)
    if shutters:
        sc = P.get("shutter", "#8aa09a") if not night else "#3c465c"
        w = (x1 - x0) * .42
        for sx0, sx1 in ((x0 - w - .08, x0 - .08), (x1 + .08, x1 + w + .08)):
            o += poly(Cm, [(sx0, y0, z - .02), (sx1, y0, z - .02), (sx1, y1, z - .02), (sx0, y1, z - .02)], sc)
            for j in range(1, 6):
                yy = y0 + (y1 - y0) * j / 6
                o += line(Cm, (sx0 + .03, yy, z - .03), (sx1 - .03, yy, z - .03), mix(sc, "#000000", .2), max(.6, .02 * k))
    return o


def manor(Cm, P, X, Z, W=34.0, D=11.0, H=6.4, night=False, lit=0.0, seed=4):
    """Дом Грейс-Филда по кадру владельца: длинный двухэтажный дом, светлые оштукатуренные стены в тёмном
    деревянном каркасе (балки по этажам, стойки, раскосы), очень крутая серая крыша из сланца рядами,
    посередине выступ с высоким фронтоном и крыльцом, рядом башенка со шпилем, на коньке маленькая звонница
    со шпилем, по краям торцы-фронтоны. Окна узкие и высокие."""
    x0, x1, z0, z1 = X - W / 2, X + W / 2, Z, Z + D
    wall = "#ebe2cd" if not night else "#5a5a6e"; wall_s = mix(wall, "#6a6050", .25)
    tim = "#6a5544" if not night else "#2a2632"
    roof = "#5c6168" if not night else "#20232e"; roof_d = mix(roof, "#000000", .3); roof_l = mix(roof, "#ffffff", .14)
    k = Cm.k(Z); lw = max(.8, .07 * k); r = random.Random(seed)
    o = f'<defs><filter id="soft"><feGaussianBlur stdDeviation="3"/></filter></defs>'
    o += poly(Cm, [(x1, 0, z0), (x1 + 7, 0, z0 + 3), (x1 + 7, 0, z1 + 3), (x1, 0, z1)], "#1c2a1c", 'opacity=".14"')
    rh = 7.5; zm = (z0 + z1) / 2; ov = .5

    def frame(xa, xb, za, ya, yb, step=2.1, braces=True):   # фахверк на плоской стене фасада
        f_ = ""
        for yy in (ya + .35, ya + (yb - ya) * .5, yb - .1):
            f_ += line(Cm, (xa, yy, za - .01), (xb, yy, za - .01), tim, lw)
        n_ = max(1, int((xb - xa) / step)); 
        for j in range(n_ + 1):
            xx = xa + j * (xb - xa) / n_
            f_ += line(Cm, (xx, ya + .35, za - .01), (xx, yb - .1, za - .01), tim, lw)
            if braces and j < n_ and j % 2 == 0:
                xn = xa + (j + 1) * (xb - xa) / n_; ymid = ya + (yb - ya) * .5
                f_ += line(Cm, (xx, ya + .35, za - .01), (xn, ymid, za - .01), tim, lw * .8)
        return f_

    def win(cx, yy, za, h=1.5, w=.32):
        lv = lit * (1 if r.random() < .7 else .15)
        return window_front(Cm, cx - w, cx + w, yy, yy + h, za, P, lit=lv, shutters=False, night=night, frame=mix(tim, wall, .3))

    # торцы (виден тот, что к камере)
    for side, sx in ((x0 > 0, x0), (x1 < 0, x1)):
        if side:
            o += poly(Cm, [(sx, 0, z0), (sx, 0, z1), (sx, H, z1), (sx, H, z0)], wall_s)
            o += poly(Cm, [(sx, H, z0), (sx, H, z1), (sx, H + rh, zm)], mix(wall_s, "#000000", .05))
    # главный фасад
    o += poly(Cm, [(x0, 0, z0), (x1, 0, z0), (x1, H, z0), (x0, H, z0)], wall)
    o += frame(x0, x1, z0, 0, H)
    o += poly(Cm, [(x0, 0, z0 - .01), (x1, 0, z0 - .01), (x1, .35, z0 - .01), (x0, .35, z0 - .01)], mix(wall, "#7a7060", .35))   # цоколь
    n = 14
    for row in range(2):
        for c in range(n):
            cx = x0 + 1.4 + c * (W - 2.8) / (n - 1)
            if abs(cx - X) < 4.6 or abs(cx - (X + 6.2)) < 1.4:
                continue
            o += win(cx, .9 + row * 3.0, z0 - .02)
    # крыша: очень крутой передний скат, сланец рядами, торцевые фронтоны-вальмы
    o += poly(Cm, [(x0 - ov, H, z0 - ov), (x1 + ov, H, z0 - ov), (x1 + ov * .2, H + rh, zm), (x0 - ov * .2, H + rh, zm)], roof)
    for j in range(1, 22):
        tt = j / 22; yy = H + rh * tt; zz = z0 - ov + (zm - z0 + ov) * tt
        o += line(Cm, (x0 - ov + ov * .8 * tt, yy, zz), (x1 + ov - ov * .8 * tt, yy, zz), roof_d, max(.5, .025 * k), 'opacity=".45"')
    o += poly(Cm, [(x0 - ov, H, z0 - ov), (x1 + ov, H, z0 - ov), (x1 + ov, H - .18, z0 - ov), (x0 - ov, H - .18, z0 - ov)], roof_d)
    for c in (-12, -8, 8, 12):   # маленькие слуховые окна в крыше
        cx = X + c; zb = z0 + 1.2; yb = H + rh * (zb - z0 + ov) / (zm - z0 + ov)
        o += box(Cm, cx - .45, cx + .45, yb - .1, yb + .9, zb - .01, zb + .8, wall, wall_s, roof)
        o += poly(Cm, [(cx - .6, yb + .9, zb - .05), (cx + .6, yb + .9, zb - .05), (cx, yb + 1.6, zb - .05)], roof_l)
        o += window_front(Cm, cx - .22, cx + .22, yb + .05, yb + .75, zb - .02, P, lit=lit * .5, shutters=False, night=night, frame=tim)
    # звонница на коньке справа: белая коробочка и шпиль
    bx = X + 11; by = H + rh
    o += box(Cm, bx - .7, bx + .7, by - .6, by + 1.4, zm - .7, zm + .7, wall, wall_s, roof)
    o += poly(Cm, [(bx - .85, by + 1.4, zm - .8), (bx + .85, by + 1.4, zm - .8), (bx, by + 4.2, zm)], roof_l)
    o += line(Cm, (bx, by + 4.2, zm), (bx, by + 4.8, zm), "#8a8a80", max(.6, .03 * k))
    # центральный выступ с высоким фронтоном
    cw = 4.2; zf = z0 - 3.0
    if X - cw > 0:
        o += poly(Cm, [(X - cw, 0, zf), (X - cw, 0, z0), (X - cw, H, z0), (X - cw, H, zf)], wall_s)
    if X + cw < 0:
        o += poly(Cm, [(X + cw, 0, zf), (X + cw, 0, z0), (X + cw, H, z0), (X + cw, H, zf)], wall_s)
    o += poly(Cm, [(X - cw, 0, zf), (X + cw, 0, zf), (X + cw, H, zf), (X - cw, H, zf)], wall)
    gh = 6.2
    o += poly(Cm, [(X - cw, H, zf), (X + cw, H, zf), (X, H + gh, zf)], mix(wall, "#ffffff", .1))
    o += frame(X - cw, X + cw, zf, 0, H, step=1.4)
    o += line(Cm, (X - cw, H, zf - .01), (X, H + gh, zf - .01), tim, lw) + line(Cm, (X + cw, H, zf - .01), (X, H + gh, zf - .01), tim, lw)
    o += line(Cm, (X, H, zf - .01), (X, H + gh, zf - .01), tim, lw) + line(Cm, (X - cw * .55, H + gh * .45, zf - .01), (X + cw * .55, H + gh * .45, zf - .01), tim, lw)
    for (ra, rb), zr in (((X - cw - .5, X), zf - .5), ((X + cw + .5, X), zf - .5)):   # скаты фронтона
        o += poly(Cm, [(ra, H - .2, zr), (rb, H + gh + .3, zr), (rb, H + gh, zr + .2), ((ra + rb) / 2 * 0 + ra + (.4 if ra < X else -.4), H - .2, zr + .2)], roof_d)
    o += poly(Cm, [(X - cw - .5, H - .2, zf - .5), (X, H + gh + .3, zf - .5), (X, H + gh + .05, zf - .45), (X - cw - .2, H - .2, zf - .45)], roof)
    o += poly(Cm, [(X + cw + .5, H - .2, zf - .5), (X, H + gh + .3, zf - .5), (X, H + gh + .05, zf - .45), (X + cw + .2, H - .2, zf - .45)], roof)
    for cx in (X - 2.4, X + 2.4):
        o += win(cx, 3.9, zf - .02)
    o += win(X, H + 1.2, zf - .02, h=1.6, w=.4)
    door = "#5a4030" if not night else "#2a2026"   # двустворчатая дверь и козырёк
    o += poly(Cm, [(X - .8, 0, zf - .02), (X + .8, 0, zf - .02), (X + .8, 2.4, zf - .02), (X - .8, 2.4, zf - .02)], door)
    o += line(Cm, (X, 0, zf - .03), (X, 2.4, zf - .03), mix(door, "#000000", .4), max(1, .04 * k))
    o += poly(Cm, [(X - 1.4, 2.7, zf - 1.2), (X + 1.4, 2.7, zf - 1.2), (X + 1.4, 3.1, zf), (X - 1.4, 3.1, zf)], roof)
    for cx in (X - 1.25, X + 1.25):
        o += box(Cm, cx - .07, cx + .07, 0, 2.7, zf - 1.15, zf - 1.0, tim, tim, tim)
    o += box(Cm, X - 1.6, X + 1.6, 0, .18, zf - 1.4, zf, mix(wall, "#7a7060", .3), mix(wall, "#5a5040", .4), mix(wall, "#7a7060", .15))
    if night and lit > 0:
        lx, ly = Cm.p(X, 2.6, zf - .3)
        o += f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{1.5 * k:.1f}" fill="#ffd98a" opacity=".22" filter="url(#soft)"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="{.12 * k:.1f}" fill="#fff0c0"/>'
    # башенка рядом с выступом: высокий шпиль
    tx, tz = X + 6.2, z0 - 1.0
    o += box(Cm, tx - 1.1, tx + 1.1, 0, H + 3.2, tz - 1.1, tz + 1.1, wall, wall_s, roof)
    o += frame(tx - 1.1, tx + 1.1, tz - 1.1, 0, H + 3.2, step=1.1, braces=False)
    o += win(tx, H + 1.0, tz - 1.12, h=1.3, w=.25)
    o += poly(Cm, [(tx - 1.4, H + 3.2, tz - 1.4), (tx + 1.4, H + 3.2, tz - 1.4), (tx, H + 9.5, tz)], roof)
    o += poly(Cm, [(tx, H + 3.2, tz - 1.4), (tx + 1.4, H + 3.2, tz - 1.4), (tx, H + 9.5, tz)], roof_d, 'opacity=".6"')
    o += line(Cm, (tx, H + 9.5, tz), (tx, H + 10.3, tz), "#8a8a80", max(.6, .03 * k))
    # кусты вдоль фасада
    for j in range(18):
        xx = x0 + .8 + j * (W - 1.6) / 17
        if abs(xx - X) < 5 or abs(xx - tx) < 1.6:
            continue
        p_ = Cm.p(xx, .4, z0 - .6); rr = .6 * k
        o += f'<ellipse cx="{p_[0]:.1f}" cy="{p_[1]:.1f}" rx="{rr:.1f}" ry="{rr * .7:.1f}" fill="{P["tree"][2] if not night else "#1a2434"}"/><ellipse cx="{p_[0] - rr * .2:.1f}" cy="{p_[1] - rr * .2:.1f}" rx="{rr * .6:.1f}" ry="{rr * .4:.1f}" fill="{P["tree"][1] if not night else "#212c3e"}"/>'
    return o


def fence(Cm, P, Z, x0, x1, night=False, step=1.4):
    """Низкая чёрная кованая ограда: две перекладины, частые прутья с пиками, столбики с шаром."""
    col = "#1a1a1e" if not night else "#0c0d12"; hi = "#4a4a52" if not night else "#20222c"
    k = Cm.k(Z); o = ""
    for y in (.15, .78):
        o += poly(Cm, [(x0, y, Z), (x1, y, Z), (x1, y + .05, Z), (x0, y + .05, Z)], col)
    X = x0; sp = .16
    while X <= x1 + .01:
        o += line(Cm, (X, 0, Z), (X, .9, Z), col, max(.5, .022 * k))
        a_, b_ = Cm.p(X, .9, Z), Cm.p(X, 1.0, Z); w_ = max(.6, .03 * k)
        o += f'<path d="M{a_[0] - w_:.1f} {a_[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f} L{a_[0] + w_:.1f} {a_[1]:.1f} Z" fill="{col}"/>'
        X += sp
    X = x0
    while X <= x1 + .01:
        o += box(Cm, X - .05, X + .05, 0, 1.05, Z - .05, Z + .05, col, col, hi)
        c_ = Cm.p(X, 1.1, Z)
        o += f'<circle cx="{c_[0]:.1f}" cy="{c_[1]:.1f}" r="{max(.8, .06 * k):.1f}" fill="{col}"/>'
        X += step * 2.2
    return o


def brick_wall(Cm, P, Z, x0, x1, H=8.0, night=False, seed=5):
    """Огромная кирпичная стена вокруг Грейс-Филда: кладка рядами, раствор, пилястры, карниз; снизу темнее (сырость)."""
    col = "#a4583e" if not night else "#3c3442"; mort = "#cdb8a0" if not night else "#4a4654"
    o = poly(Cm, [(x0, 0, Z), (x1, 0, Z), (x1, H, Z), (x0, H, Z)], mort)
    r = random.Random(seed); bh = .25; bw = .55
    k = Cm.k(Z); fine = k * bh > 5          # издалека кладка сливается в полосы
    for row in range(int(H / bh)):
        y = row * bh; X = x0 - (bw / 2 if row % 2 else 0)
        if fine:
            while X < x1:
                xa, xb = max(x0, X), min(x1, X + bw)
                if xb > xa:
                    c = mix(col, "#ffffff" if r.random() < .4 else "#000000", r.uniform(0, .14))
                    o += poly(Cm, [(xa + .02, y + .02, Z - .005), (xb - .02, y + .02, Z - .005), (xb - .02, y + bh - .02, Z - .005), (xa + .02, y + bh - .02, Z - .005)], c)
                X += bw
        else:
            o += poly(Cm, [(x0, y + .02, Z - .005), (x1, y + .02, Z - .005), (x1, y + bh - .02, Z - .005), (x0, y + bh - .02, Z - .005)], mix(col, "#000000", r.uniform(0, .08)))
    sh = "#000000"
    i = f"bw{seed}{int(Z)}"
    p0, p1 = Cm.p(0, H, Z), Cm.p(0, 0, Z)
    o += (f'<defs><linearGradient id="{i}" x1="0" y1="{p0[1]:.0f}" x2="0" y2="{p1[1]:.0f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{sh}" stop-opacity="0"/>'
          f'<stop offset=".7" stop-color="{sh}" stop-opacity=".05"/><stop offset="1" stop-color="{sh}" stop-opacity=".28"/></linearGradient></defs>')
    o += poly(Cm, [(x0, 0, Z - .01), (x1, 0, Z - .01), (x1, H, Z - .01), (x0, H, Z - .01)], f"url(#{i})")
    X = x0 + 3.0
    while X < x1 - 1:                       # пилястры
        o += box(Cm, X - .35, X + .35, 0, H + .2, Z - .3, Z, mix(col, "#000000", .05), mix(col, "#000000", .3), mix(col, "#ffffff", .1))
        X += 6.0
    o += box(Cm, x0, x1, H, H + .35, Z - .35, Z + .1, mix(mort, "#000000", .1), mix(mort, "#000000", .3), mix(mort, "#ffffff", .15))   # карниз
    return o


def stone_wall(Cm, P, Z, x0, x1, H=4.0, night=False, seed=5):
    return brick_wall(Cm, P, Z, x0, x1, max(H, 8.0), night, seed)


def gate(Cm, P, X, Z, opn=0.0, night=False, lamp=0.0):
    """Главные ворота в кирпичной стене: высокие кирпичные столбы, кованые створки с пиками (почти до верха стены),
    арка с фонарём над проездом."""
    k = Cm.k(Z); o = ""
    st = "#9a5038" if not night else "#3a3240"; st_s = mix(st, "#000000", .3); cap = "#c8b49a" if not night else "#4a4656"
    iron = "#2e2a26" if not night else "#0c0f18"
    GH = 6.6                                  # высота створок
    for sg in (-1, 1):
        px = X + sg * 3.5
        o += box(Cm, px - .6, px + .6, 0, 8.6, Z - .6, Z + .6, st, st_s, mix(st, "#ffffff", .15))
        for yy in range(1, 34):               # швы кладки на столбе
            o += line(Cm, (px - .6, yy * .25, Z - .61), (px + .6, yy * .25, Z - .61), mix(st, "#000000", .25), max(.6, .012 * k))
        o += box(Cm, px - .75, px + .75, 8.6, 8.95, Z - .75, Z + .75, cap, mix(cap, "#000000", .3), mix(cap, "#ffffff", .2))
        c = Cm.p(px, 9.35, Z)
        o += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{.4 * k:.1f}" fill="{cap}"/><circle cx="{c[0] - .12 * k:.1f}" cy="{c[1] - .12 * k:.1f}" r="{.16 * k:.1f}" fill="{mix(cap, "#ffffff", .35)}"/>'
        ang = opn * 1.25; hx = px - sg * .6; W_ = 2.9
        for j in range(13):
            tt = (j + .5) / 13; L = W_ * tt
            bx = hx - sg * L * math.cos(ang); bz = Z - L * math.sin(ang)
            top = GH + .35 * math.sin(tt * math.pi)
            o += line(Cm, (bx, .15, bz), (bx, top, bz), iron, max(1, .06 * k))
            p = Cm.p(bx, top + .25, bz); q = Cm.p(bx, top, bz)
            o += f'<path d="M{q[0] - .07 * k:.1f} {q[1]:.1f} L{p[0]:.1f} {p[1]:.1f} L{q[0] + .07 * k:.1f} {q[1]:.1f} Z" fill="{iron}"/>'
        for yy in (.4, 2.4, 4.6, 6.2):
            ex = hx - sg * W_ * math.cos(ang); ez = Z - W_ * math.sin(ang)
            o += line(Cm, (hx, yy, Z), (ex, yy, ez), iron, max(1, .09 * k))
        for j in range(4):
            tt = (j + .5) / 4; L = W_ * tt; bx = hx - sg * L * math.cos(ang); bz = Z - L * math.sin(ang)
            c = Cm.p(bx, 5.4, bz); R = .24 * k * max(.3, math.cos(ang))
            o += f'<path d="M{c[0] - R:.1f} {c[1]:.1f} a{R:.1f} {R:.1f} 0 1 1 {R:.1f} {R:.1f}" stroke="{iron}" stroke-width="{max(1, .04 * k):.1f}" fill="none"/>'
    a, b = Cm.p(X - 3.5, 8.6, Z), Cm.p(X + 3.5, 8.6, Z); top = Cm.p(X, 10.0, Z)
    o += f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{top[0]:.1f} {top[1] - (a[1] - top[1]) * .6:.1f} {b[0]:.1f} {b[1]:.1f}" stroke="{iron}" stroke-width="{.14 * k:.1f}" fill="none"/>'
    o += f'<path d="M{a[0]:.1f} {a[1] + .3 * k:.1f} Q{top[0]:.1f} {top[1] - (a[1] - top[1]) * .3:.1f} {b[0]:.1f} {b[1] + .3 * k:.1f}" stroke="{iron}" stroke-width="{.06 * k:.1f}" fill="none"/>'
    lx, ly = top[0], top[1] + .2 * k
    o += f'<rect x="{lx - .18 * k:.1f}" y="{ly:.1f}" width="{.36 * k:.1f}" height="{.5 * k:.1f}" rx="{.05 * k:.1f}" fill="{iron}"/>'
    if lamp > 0:
        o += (f'<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffe2a0" stop-opacity=".7"/><stop offset=".4" stop-color="#ffd27a" stop-opacity=".25"/>'
              f'<stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient></defs>'
              f'<rect x="{lx - .12 * k:.1f}" y="{ly + .08 * k:.1f}" width="{.24 * k:.1f}" height="{.34 * k:.1f}" fill="#fff0c0"/>'
              f'<circle cx="{lx:.1f}" cy="{ly + .25 * k:.1f}" r="{5 * k * lamp:.1f}" fill="url(#lg)"/>')
        g = Cm.p(X, 0, Z - 1)
        o += f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="{4 * k * lamp:.1f}" ry="{.9 * k * lamp:.1f}" fill="#ffd98a" opacity=".16"/>'
    return o


LAMP_Y = 9.6     # высота фонаря над старыми воротами


def truck(Cm, X, Z, night=True, lights=1.0, flap=0.0):
    """Армейский грузовик боком (кабина справа): кузов закрыт тентом полукругом, тент зелёный, натянут на дуги,
    сзади полукруглый торец с пологом (flap: насколько откинут)."""
    k = Cm.k(Z); x, y = Cm.p(X, 0, Z)
    body = "#3e4a32" if night else "#5a6844"; dark = "#1a1e18"; lt = mix(body, "#ffffff", .2)
    cv = "#46553a" if night else "#6e7f4e"; cv_d = mix(cv, "#000000", .3); cv_l = mix(cv, "#e8f0d0", .22)
    o = f'<ellipse cx="{x:.1f}" cy="{y + .05 * k:.1f}" rx="{3.9 * k:.1f}" ry="{.32 * k:.1f}" fill="#000" opacity=".4"/>'
    o += f'<rect x="{x - 3.5 * k:.1f}" y="{y - 1.05 * k:.1f}" width="{4.8 * k:.1f}" height="{.4 * k:.1f}" fill="{body}"/>'
    # тент: длинный, сверху скруглён (полукруглое сечение)
    L, R_ = x - 3.5 * k, x + 1.3 * k; yb, yt = y - 1.05 * k, y - 3.25 * k; rr = .75 * k
    o += (f'<path d="M{L:.1f} {yb:.1f} L{L:.1f} {yt + rr:.1f} Q{L:.1f} {yt:.1f} {L + rr:.1f} {yt:.1f} L{R_ - rr:.1f} {yt:.1f} Q{R_:.1f} {yt:.1f} {R_:.1f} {yt + rr:.1f} L{R_:.1f} {yb:.1f} Z" fill="{cv}"/>')
    o += f'<path d="M{L + rr * .6:.1f} {yt + .12 * k:.1f} L{R_ - rr * .6:.1f} {yt + .12 * k:.1f} L{R_ - rr * .3:.1f} {yt + .45 * k:.1f} L{L + rr * .3:.1f} {yt + .45 * k:.1f} Z" fill="{cv_l}" opacity=".55"/>'   # блик на верхнем скате
    o += f'<rect x="{L:.1f}" y="{yb - .55 * k:.1f}" width="{R_ - L:.1f}" height="{.55 * k:.1f}" fill="{cv_d}" opacity=".35"/>'
    for j in range(6):   # дуги каркаса под тентом и провисы между ними
        xx = L + (j + .5) * (R_ - L) / 6
        o += f'<path d="M{xx:.1f} {yb:.1f} L{xx:.1f} {yt + .1 * k:.1f}" stroke="{cv_d}" stroke-width="{max(1, .07 * k):.1f}" opacity=".6"/>'
    for j in range(7):
        xx = L + j * (R_ - L) / 6
        o += f'<path d="M{xx + .1 * k:.1f} {yb - .1 * k:.1f} l{.06 * k:.1f} {.06 * k:.1f}" stroke="{dark}" stroke-width="{max(1, .04 * k):.1f}"/>'   # петли верёвки
    o += f'<line x1="{L:.1f}" y1="{yb - .08 * k:.1f}" x2="{R_:.1f}" y2="{yb - .08 * k:.1f}" stroke="{dark}" stroke-width="{max(1, .025 * k):.1f}" opacity=".7"/>'
    # задний торец: полукруг с пологом, чуть повёрнут к камере
    ex = L - .35 * k
    o += (f'<path d="M{L:.1f} {yb:.1f} L{ex:.1f} {yb + .05 * k:.1f} L{ex:.1f} {yt + rr + .1 * k:.1f} Q{ex:.1f} {yt + .05 * k:.1f} {L + rr * .4:.1f} {yt:.1f} L{L:.1f} {yt + rr:.1f} Z" fill="{cv_d}"/>')
    if flap > 0:   # приоткрытый полог: тёмная щель
        o += f'<path d="M{ex + .05 * k:.1f} {yb:.1f} L{ex + .05 * k:.1f} {yb - 1.6 * k * flap:.1f} Q{L - .05 * k:.1f} {yb - 1.2 * k * flap:.1f} {L - .05 * k:.1f} {yb:.1f} Z" fill="#07080a"/>'
    # кабина
    o += (f'<path d="M{x + 1.4 * k:.1f} {y - .65 * k:.1f} L{x + 1.4 * k:.1f} {y - 2.45 * k:.1f} Q{x + 1.4 * k:.1f} {y - 2.55 * k:.1f} {x + 1.55 * k:.1f} {y - 2.55 * k:.1f} '
          f'L{x + 2.55 * k:.1f} {y - 2.55 * k:.1f} L{x + 3.35 * k:.1f} {y - 1.45 * k:.1f} L{x + 3.45 * k:.1f} {y - .65 * k:.1f} Z" fill="{body}"/>')
    o += f'<path d="M{x + 1.6 * k:.1f} {y - 1.5 * k:.1f} L{x + 1.6 * k:.1f} {y - 2.35 * k:.1f} L{x + 2.45 * k:.1f} {y - 2.35 * k:.1f} L{x + 3.0 * k:.1f} {y - 1.5 * k:.1f} Z" fill="#8ea2b6" opacity=".55"/>'
    o += f'<path d="M{x + 1.7 * k:.1f} {y - 2.25 * k:.1f} L{x + 2.1 * k:.1f} {y - 2.25 * k:.1f} L{x + 1.7 * k:.1f} {y - 1.7 * k:.1f} Z" fill="#ffffff" opacity=".25"/>'
    o += f'<line x1="{x + 2.4 * k:.1f}" y1="{y - 1.45 * k:.1f}" x2="{x + 2.4 * k:.1f}" y2="{y - .75 * k:.1f}" stroke="{dark}" stroke-width="{max(1, .04 * k):.1f}"/>'
    o += f'<rect x="{x + 2.5 * k:.1f}" y="{y - 1.3 * k:.1f}" width="{.25 * k:.1f}" height="{.06 * k:.1f}" fill="{dark}"/>'
    o += f'<rect x="{x - 3.6 * k:.1f}" y="{y - .72 * k:.1f}" width="{7.15 * k:.1f}" height="{.2 * k:.1f}" fill="{dark}"/>'
    o += f'<rect x="{x - 3.6 * k:.1f}" y="{y - 1.0 * k:.1f}" width="{.12 * k:.1f}" height="{.25 * k:.1f}" fill="#c83a32"/>'
    if lights > 0:
        hx_, hy_ = x + 3.42 * k, y - .95 * k
        o += (f'<defs><linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff2c4" stop-opacity=".5"/><stop offset="1" stop-color="#fff2c4" stop-opacity="0"/></linearGradient></defs>'
              f'<path d="M{hx_:.1f} {hy_ - .08 * k:.1f} L{hx_ + 7 * k:.1f} {hy_ - .9 * k:.1f} L{hx_ + 7 * k:.1f} {hy_ + 1.2 * k:.1f} L{hx_:.1f} {hy_ + .08 * k:.1f} Z" fill="url(#hl)" opacity="{lights:.2f}"/>'
              f'<circle cx="{hx_:.1f}" cy="{hy_:.1f}" r="{.12 * k:.1f}" fill="#fff6d8"/>')
    for wx in (-2.6, -1.6, 2.4):
        o += f'<path d="M{x + (wx - .55) * k:.1f} {y - .55 * k:.1f} A{.55 * k:.1f} {.55 * k:.1f} 0 0 1 {x + (wx + .55) * k:.1f} {y - .55 * k:.1f} Z" fill="{dark}"/>'
        o += f'<circle cx="{x + wx * k:.1f}" cy="{y - .44 * k:.1f}" r="{.44 * k:.1f}" fill="#16191e"/><circle cx="{x + wx * k:.1f}" cy="{y - .44 * k:.1f}" r="{.22 * k:.1f}" fill="#4e5560"/><circle cx="{x + wx * k:.1f}" cy="{y - .44 * k:.1f}" r="{.07 * k:.1f}" fill="#8a929c"/>'
    o += f'<line x1="{x - 3.5 * k:.1f}" y1="{y - 1.07 * k:.1f}" x2="{x + 1.3 * k:.1f}" y2="{y - 1.07 * k:.1f}" stroke="{lt}" stroke-width="{max(1, .03 * k):.1f}"/>'
    return o


def fog(hy, col, a=.25, n=4, seed=6):
    r = random.Random(seed); o = ""
    for j in range(n):
        y = hy + j * 70 + r.uniform(-20, 20)
        o += f'<ellipse cx="{r.uniform(200, 900):.0f}" cy="{y:.0f}" rx="{r.uniform(500, 900):.0f}" ry="{r.uniform(30, 60):.0f}" fill="{col}" opacity="{a:.2f}" filter="url(#soft)"/>'
    return f'<defs><filter id="soft"><feGaussianBlur stdDeviation="14"/></filter></defs>' + o


# ---------------------------------------------------------------- интерьеры
def room(Cm, W, D, H, wall, floor, ceil, win_left=0, light=0.0, seed=7, back_win=0):
    """Комната: задняя стена, боковые стены, пол из досок (сходятся в точку), потолок с балками, окна на левой стене
    и солнечные пятна от них на полу."""
    x0, x1, z0, z1 = -W / 2, W / 2, 1.0, D
    wl = mix(wall, "#000000", .06); wr = mix(wall, "#000000", .12)
    o = poly(Cm, [(x0, 0, z1), (x1, 0, z1), (x1, H, z1), (x0, H, z1)], wall)
    o += poly(Cm, [(x0, 0, z0), (x0, 0, z1), (x0, H, z1), (x0, H, z0)], wl)
    o += poly(Cm, [(x1, 0, z0), (x1, 0, z1), (x1, H, z1), (x1, H, z0)], wr)
    o += poly(Cm, [(x0, H, z0), (x1, H, z0), (x1, H, z1), (x0, H, z1)], ceil)
    for j in range(1, 6):
        zz = z0 + (z1 - z0) * j / 6
        o += poly(Cm, [(x0, H, zz), (x1, H, zz), (x1, H - .18, zz), (x0, H - .18, zz)], mix(ceil, "#6a5040", .35))
    o += poly(Cm, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], floor)
    r = random.Random(seed)
    nb = int(W / .25)
    for j in range(nb + 1):
        xx = x0 + j * W / nb
        o += line(Cm, (xx, 0, z0), (xx, 0, z1), mix(floor, "#000000", .14), 1.2)
    for j in range(int(D)):
        for q in range(nb):
            if r.random() < .25:
                xx = x0 + q * W / nb; zz = z0 + j + r.random()
                o += line(Cm, (xx, 0, zz), (xx + W / nb, 0, zz), mix(floor, "#000000", .12), 1)
    # плинтусы
    for a, b in (((x0, 0, z1), (x1, 0, z1)), ((x0, 0, z0), (x0, 0, z1)), ((x1, 0, z0), (x1, 0, z1))):
        o += line(Cm, a, b, mix(wall, "#6a5040", .45), 4)
    o += poly(Cm, [(x0, 0, z1), (x1, 0, z1), (x1, 1.0, z1), (x0, 1.0, z1)], mix(wall, "#c8b090", .35))   # панель
    o += poly(Cm, [(x0, 0, z0), (x0, 0, z1), (x0, 1.0, z1), (x0, 1.0, z0)], mix(wl, "#c8b090", .35))
    o += poly(Cm, [(x1, 0, z0), (x1, 0, z1), (x1, 1.0, z1), (x1, 1.0, z0)], mix(wr, "#c8b090", .35))
    for j in range(win_left):
        za = z0 + 1.5 + j * (D - 3) / max(1, win_left - .5); zb = za + 1.3
        o += poly(Cm, [(x0, 1.2, za), (x0, 1.2, zb), (x0, 3.0, zb), (x0, 3.0, za)], "#fbf3dc")
        o += poly(Cm, [(x0, 1.25, za + .08), (x0, 1.25, zb - .08), (x0, 2.95, zb - .08), (x0, 2.95, za + .08)], mix("#cfe2ee", "#fff4d0", .5))
        o += line(Cm, (x0, 2.1, za), (x0, 2.1, zb), "#fbf3dc", 3) + line(Cm, (x0, 1.2, (za + zb) / 2), (x0, 3.0, (za + zb) / 2), "#fbf3dc", 3)
        if light > 0:   # луч и пятно света на полу
            o += poly(Cm, [(x0, 3.0, za), (x0, 3.0, zb), (x0 + 3.2, 0, zb + 1.2), (x0 + 3.2, 0, za + 1.2), (x0, 1.2, za)], "#fff2c8", f'opacity="{.16 * light:.2f}"')
            o += poly(Cm, [(x0 + 1.0, 0, za + .4), (x0 + 1.0, 0, zb + .4), (x0 + 3.2, 0, zb + 1.2), (x0 + 3.2, 0, za + 1.2)], "#fff2c8", f'opacity="{.3 * light:.2f}"')
    for j in range(back_win):
        xx = x0 + (j + 1) * W / (back_win + 1)
        o += window_front(Cm, xx - .6, xx + .6, 1.3, 3.0, z1 - .01, {"shutter": "#8aa09a"}, lit=.0, shutters=False)
    return o


def desk(Cm, X, Z, wood="#b48c62", paper=True, h=.76):
    o = box(Cm, X - .6, X + .6, h - .06, h, Z - .35, Z + .35, mix(wood, "#000000", .1), mix(wood, "#000000", .2), wood)
    for dx in (-.55, .5):
        for dz in (-.3, .25):
            o += box(Cm, X + dx, X + dx + .05, 0, h - .06, Z + dz, Z + dz + .05, mix(wood, "#000000", .25), mix(wood, "#000000", .3), wood)
    if paper:
        o += poly(Cm, [(X - .2, h + .001, Z - .2), (X + .15, h + .001, Z - .22), (X + .18, h + .001, Z + .12), (X - .17, h + .001, Z + .14)], "#fbf8f0")
        for j in range(4):
            zz = Z - .15 + j * .07
            o += line(Cm, (X - .14, h + .002, zz), (X + .1, h + .002, zz), "#9a9aa8", .8)
    return o


def chair(Cm, X, Z, wood="#a87e56", back_far=True, seat=.46, back=1.0):
    o = ""
    for dx in (-.2, .16):
        for dz in (-.2, .16):
            o += box(Cm, X + dx, X + dx + .04, 0, seat - .04, Z + dz, Z + dz + .04, mix(wood, "#000000", .25), mix(wood, "#000000", .3), wood)
    o += box(Cm, X - .22, X + .22, seat - .04, seat, Z - .22, Z + .22, mix(wood, "#000000", .1), mix(wood, "#000000", .2), wood)
    zb = Z + .2 if back_far else Z - .22
    o += box(Cm, X - .22, X + .22, seat, back, zb, zb + .04, wood, mix(wood, "#000000", .2), wood)
    return o


def blackboard(Cm, X, Z, W=3.0, Y=1.2, H=1.3, text=""):
    o = poly(Cm, [(X - W / 2 - .08, Y - .08, Z), (X + W / 2 + .08, Y - .08, Z), (X + W / 2 + .08, Y + H + .08, Z), (X - W / 2 - .08, Y + H + .08, Z)], "#a07850")
    o += poly(Cm, [(X - W / 2, Y, Z), (X + W / 2, Y, Z), (X + W / 2, Y + H, Z), (X - W / 2, Y + H, Z)], "#4e6656")
    for j in range(3):
        y = Y + H * (.75 - j * .22)
        o += line(Cm, (X - W / 2 + .3, y, Z - .01), (X - W / 2 + .3 + W * (.6 - j * .12), y, Z - .01), "#dfe8dc", 1.6, 'opacity=".55"')
    return o


def shelf(Cm, X, Z, W=1.6, H=2.0, seed=8):
    r = random.Random(seed); wood = "#a07a52"
    o = box(Cm, X - W / 2, X + W / 2, 0, H, Z, Z + .35, mix(wood, "#000000", .3), mix(wood, "#000000", .2), wood)
    for j in range(4):
        y = .2 + j * H / 4.2
        o += poly(Cm, [(X - W / 2 + .05, y, Z - .01), (X + W / 2 - .05, y, Z - .01), (X + W / 2 - .05, y + .04, Z - .01), (X - W / 2 + .05, y + .04, Z - .01)], wood)
        xx = X - W / 2 + .1
        while xx < X + W / 2 - .15:
            w = r.uniform(.05, .1); h = r.uniform(.25, .38)
            o += poly(Cm, [(xx, y + .04, Z - .02), (xx + w, y + .04, Z - .02), (xx + w, y + .04 + h, Z - .02), (xx, y + .04 + h, Z - .02)], r.choice(["#b5534a", "#5a7a9a", "#d8b060", "#6a8a5a", "#8a6a9a", "#e6dcc8"]))
            xx += w + .01
    return o


# ---------------------------------------------------------------- стена без верха и ворота-тоннель
GATE = dict(R=2.5, Hs=4.0, D=4.5)          # полуширина арки, высота пят арки, глубина проёма (толщина стены)
GATE_LAMP = (0.0, 5.9, 0.0)                 # фонарь под сводом у дальнего конца (Z добавляется: Z + D)


def _arch_pts(R, Hs, n=14):
    pts = [(-R, 0.0), (-R, Hs)]
    for q in range(1, n):
        a = math.pi - math.pi * q / n
        pts.append((R * math.cos(a), Hs + R * math.sin(a)))
    return pts + [(R, Hs), (R, 0.0)]


def wall_gate(Cm, P, Z, night=False, opn=1.0, lamp=0.0, x0=-60, x1=60, H=80.0, seed=5, tunnel_dark=.85, wicket=0.0):
    """Кирпичная стена такой высоты, что верха не видно, и в ней ворота: глубокий арочный проём (тоннель сквозь
    толщу стены), внутри темно. В глубине проёма глухие чёрные ворота, в правой створке калитка (wicket 0..1:
    насколько открыта, открывается внутрь двора). Всё, что за стеной (двор, грузовик), рисуется ДО этой функции
    и видно только сквозь открытую калитку. opn не используется (ворота не открываются)."""
    R, Hs, D = GATE["R"], GATE["Hs"], GATE["D"]; k = Cm.k(Z)
    col = "#9e5640" if not night else "#3a3140"; mort = "#c9b39a" if not night else "#4a4452"
    inner = "#5a3428" if not night else "#191520"; dark = "#0b0a0e"
    ap = _arch_pts(R, Hs)
    near = [Cm.p(x, y, Z) for x, y in ap]; far = [Cm.p(x, y, Z + D) for x, y in ap]
    o = ""
    Zg = Z + D; wx0, wx1, wh = .3, 1.5, 2.15                # калитка в правой створке
    # внутренние стены и свод тоннеля: полосы между ближней и дальней аркой, вглубь темнее
    nseg = 6
    for j in range(nseg - 1, -1, -1):
        za, zb = Z + D * j / nseg, Z + D * (j + 1) / nseg
        A = [Cm.p(x, y, za) for x, y in ap]; B = [Cm.p(x, y, zb) for x, y in ap]
        dk = tunnel_dark * (.35 + .65 * (j + 1) / nseg)
        for q in range(len(ap) - 1):
            mx = (ap[q][0] + ap[q + 1][0]) / 2; side = abs(mx) / R
            c = mix(mix(inner, "#000000", .15 * side), dark, dk)
            o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in (A[q], A[q + 1], B[q + 1], B[q])) + f'" fill="{c}"/>'
        o += '<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in A) + f'" fill="none" stroke="{mix(inner, dark, dk + .1)}" stroke-width="{max(1, .03 * Cm.k(za)):.1f}" opacity=".7"/>'
    fl = [Cm.p(-R, 0, Z), Cm.p(R, 0, Z), Cm.p(R, 0, Z + D), Cm.p(-R, 0, Z + D)]   # пол проёма: брусчатка в тени
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in fl) + f'" fill="{mix("#3a3a40" if night else "#8a8070", dark, tunnel_dark * .7)}"/>'
    for j in range(1, 9):
        o += line(Cm, (-R, 0, Z + D * j / 9), (R, 0, Z + D * j / 9), mix("#000000", dark, .3), max(.6, .02 * Cm.k(Z + D * j / 9)), 'opacity=".4"')
    # темнота в глубине: всё, что видно в дальнем конце, тонет в тени
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in far) + f'" fill="{dark}" opacity="{.12 * tunnel_dark:.2f}"/>'
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in near) + f'" fill="{dark}" opacity="{.18 * tunnel_dark:.2f}"/>'
    if lamp > 0:   # фонарь под сводом у дальнего конца: тёплое пятно на своде и на полу
        lx, ly = Cm.p(GATE_LAMP[0], GATE_LAMP[1], Z + D - .3); kk = Cm.k(Z + D - .3)
        g = Cm.p(0, 0, Z + D - .6)
        o += (f'<line x1="{lx:.1f}" y1="{ly - .35 * kk:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#0a0a0a" stroke-width="{max(1, .03 * kk):.1f}"/>'
              f'<rect x="{lx - .13 * kk:.1f}" y="{ly:.1f}" width="{.26 * kk:.1f}" height="{.36 * kk:.1f}" rx="{.04 * kk:.1f}" fill="#141210"/>'
              f'<rect x="{lx - .08 * kk:.1f}" y="{ly + .06 * kk:.1f}" width="{.16 * kk:.1f}" height="{.24 * kk:.1f}" fill="#fff0c0" opacity="{lamp:.2f}"/>'
              f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="{1.8 * kk:.1f}" ry="{.35 * kk:.1f}" fill="#ffd98a" opacity="{.18 * lamp:.2f}"/>'
              f'<defs><radialGradient id="glamp"><stop offset="0" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient></defs>'
              f'<circle cx="{lx:.1f}" cy="{ly + .2 * kk:.1f}" r="{2.0 * kk:.1f}" fill="url(#glamp)" opacity="{lamp:.2f}"/>')
    # решётчатые ворота в глубине проёма: тонкие прутья, как арматура, сеткой по форме арки; сквозь них в тени
    # виден двор и грузовик. В правой створке калитка-решётка, открывается внутрь двора.
    iron = "#151517" if night else "#2a2826"; kg = Cm.k(Zg); wv = max(.8, .028 * kg); wh_ = max(1, .045 * kg)
    def top(x):
        return Hs + math.sqrt(max(0.0, R * R - x * x)) - .02
    def in_hole(x, y):
        return wicket > 0 and wx0 - .01 <= x <= wx1 + .01 and y <= wh + .01
    x = -R + .09
    while x < R - .05:   # вертикальные прутья
        yt = top(x)
        if wicket > 0 and wx0 <= x <= wx1:
            o += line(Cm, (x, wh, Zg), (x, yt, Zg), iron, wv)
        else:
            o += line(Cm, (x, 0, Zg), (x, yt, Zg), iron, wv)
        x += .18
    y = .45
    while y < Hs + R - .1:   # поперечины сеткой
        xr = R if y <= Hs else math.sqrt(max(0.0, R * R - (y - Hs) ** 2))
        if wicket > 0 and y <= wh:
            o += line(Cm, (-xr, y, Zg), (wx0, y, Zg), iron, wv) + line(Cm, (wx1, y, Zg), (xr, y, Zg), iron, wv)
        else:
            o += line(Cm, (-xr, y, Zg), (xr, y, Zg), iron, wv)
        y += .45
    o += '<polyline points="' + " ".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in far) + f'" fill="none" stroke="{iron}" stroke-width="{wh_ * 1.6:.1f}"/>'   # рама по арке
    o += line(Cm, (0, 0, Zg), (0, Hs + R, Zg), iron, wh_)   # стык створок
    for yy in (.15, 2.2):
        o += line(Cm, (-R, yy, Zg), (R, yy, Zg), iron, wh_)
    if wicket > 0:   # открытая калитка-решётка повёрнута внутрь двора
        ang = wicket * 1.25; L = wx1 - wx0
        P_ = lambda u, yy: (wx1 - L * u * math.cos(ang), yy, Zg + L * u * math.sin(ang))
        for j in range(7):
            u = j / 6; o += line(Cm, P_(u, 0.05), P_(u, wh), iron, wv)
        for yy in (.05, .5, .95, 1.4, 1.85, wh):
            o += line(Cm, P_(0, yy), P_(1, yy), iron, wv if .05 < yy < wh else wh_)
        o += line(Cm, (wx0, wh, Zg), (wx1, wh, Zg), iron, wh_) + line(Cm, (wx0, 0, Zg), (wx0, wh, Zg), iron, wh_)
    else:
        o += '<polygon points="' + " ".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in (Cm.p(wx0, .05, Zg), Cm.p(wx1, .05, Zg), Cm.p(wx1, wh, Zg), Cm.p(wx0, wh, Zg))) + f'" fill="none" stroke="{iron}" stroke-width="{wh_:.1f}"/>'
    # лицевая стена с арочным вырезом (evenodd), кирпич узором в масштабе глубины Z
    top_y = Cm.p(0, H, Z)[1]; bot = Cm.p(0, 0, Z)[1]
    xa, xb = Cm.p(x0, 0, Z)[0], Cm.p(x1, 0, Z)[0]
    hole = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in near) + " Z"
    d = f"M{xa:.1f} {top_y:.1f} L{xb:.1f} {top_y:.1f} L{xb:.1f} {bot:.1f} L{xa:.1f} {bot:.1f} Z {hole}"
    bw, bh = .55 * k, .25 * k; ox, oy = Cm.p(0, 0, Z); i = f"brk{seed}{int(Z * 10)}{int(k)}"
    pat = (f'<defs><pattern id="{i}" patternUnits="userSpaceOnUse" x="{ox:.2f}" y="{oy:.2f}" width="{bw:.2f}" height="{2 * bh:.2f}">'
           f'<rect width="{bw:.2f}" height="{2 * bh:.2f}" fill="{mort}"/>'
           f'<rect x="{.03 * k:.2f}" y="{.025 * k:.2f}" width="{bw - .06 * k:.2f}" height="{bh - .05 * k:.2f}" fill="{col}"/>'
           f'<rect x="{-bw / 2 + .03 * k:.2f}" y="{bh + .025 * k:.2f}" width="{bw - .06 * k:.2f}" height="{bh - .05 * k:.2f}" fill="{mix(col, "#000000", .08)}"/>'
           f'<rect x="{bw / 2 + .03 * k:.2f}" y="{bh + .025 * k:.2f}" width="{bw - .06 * k:.2f}" height="{bh - .05 * k:.2f}" fill="{mix(col, "#ffffff", .05)}"/>'
           f'</pattern><linearGradient id="{i}g" x1="0" y1="{bot - 12 * k:.0f}" x2="0" y2="{bot:.0f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity="0"/>'
           f'<stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient></defs>')
    if bh > 2.2:
        o += pat + f'<path d="{d}" fill="url(#{i})" fill-rule="evenodd"/>'
    else:
        o += f'<path d="{d}" fill="{mix(col, mort, .25)}" fill-rule="evenodd"/>'
    r = random.Random(seed)   # пятна, потёки, кирпичи другого тона
    for _ in range(40):
        X = r.uniform(-14, 14); Y = r.uniform(0, 14)
        if abs(X) < R + .6 and Y < Hs + R + .6:
            continue
        p = Cm.p(X, Y, Z - .01)
        o += f'<rect x="{p[0]:.1f}" y="{p[1]:.1f}" width="{.52 * k:.1f}" height="{.22 * k:.1f}" fill="{mix(col, "#000000" if r.random() < .5 else "#ffffff", .18)}"/>'
    o += f'<path d="{d}" fill="url(#{i}g)" fill-rule="evenodd"/>'
    # обрамление арки: клинчатые камни и замок
    for q in range(1, len(ap) - 2):
        (xa_, ya_), (xb_, yb_) = ap[q], ap[q + 1]
        if ya_ < Hs - .01 and yb_ < Hs - .01:
            continue
        f1, f2 = 1 + .55 / R, 1 + .55 / R
        pa = Cm.p(xa_, ya_, Z - .02); pb = Cm.p(xb_, yb_, Z - .02)
        qa = Cm.p(xa_ * f1, Hs + (ya_ - Hs) * f1, Z - .02); qb = Cm.p(xb_ * f2, Hs + (yb_ - Hs) * f2, Z - .02)
        c = mix(mort, "#000000", .12 if q % 2 else .22)
        o += f'<polygon points="{pa[0]:.1f},{pa[1]:.1f} {pb[0]:.1f},{pb[1]:.1f} {qb[0]:.1f},{qb[1]:.1f} {qa[0]:.1f},{qa[1]:.1f}" fill="{c}" stroke="{mix(mort, "#000000", .4)}" stroke-width="{max(.6, .02 * k):.1f}"/>'
    o += '<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in near) + f'" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="{max(1, .06 * k):.1f}"/>'
    return o


def truck_rear(Cm, X, Z, night=True, flap=0.0, L=5.2):
    """Армейский грузовик задом к камере: кузов под зелёным тентом полукругом (видно, как тент уходит вглубь),
    задний борт, полог (flap: насколько приподнят, за ним темнота), фонари, сдвоенные колёса."""
    body = "#3a4430" if night else "#56643f"; cv = "#45543a" if night else "#6e7f4e"; cv_d = mix(cv, "#000000", .35)
    dark = "#16180f"; bed, Wd, Hs2, R2 = 1.15, 1.25, 2.15, 1.25
    pr = [(-Wd, bed), (-Wd, Hs2)] + [(Wd * math.cos(math.pi - math.pi * q / 12), Hs2 + R2 * math.sin(math.pi - math.pi * q / 12)) for q in range(1, 12)] + [(Wd, Hs2), (Wd, bed)]
    o = ""
    g = Cm.p(X, 0, Z + L / 2); kk = Cm.k(Z + L / 2)
    o += f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="{1.9 * kk:.1f}" ry="{.5 * kk:.1f}" fill="#000" opacity=".4"/>'
    for wx in (-.9, .9):   # дальние колёса
        a = Cm.p(X + wx - .3, .95, Z + L - 1.2); b = Cm.p(X + wx + .3, 0, Z + L - 1.2)
        o += f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0] - a[0]:.1f}" height="{b[1] - a[1]:.1f}" rx="{.1 * Cm.k(Z + L):.1f}" fill="#0e0f10"/>'
    cab = [Cm.p(X - 1.15, .7, Z + L), Cm.p(X + 1.15, .7, Z + L), Cm.p(X + 1.15, 2.5, Z + L), Cm.p(X - 1.15, 2.5, Z + L)]
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in cab) + f'" fill="{mix(body, "#000000", .3)}"/>'
    A = [Cm.p(X + x, y, Z) for x, y in pr]; B = [Cm.p(X + x, y, Z + L) for x, y in pr]
    for q in range(len(pr) - 1):    # боковины и верх тента, уходящие вглубь
        mx = (pr[q][0] + pr[q + 1][0]) / 2; my = (pr[q][1] + pr[q + 1][1]) / 2
        lit = .5 + .5 * ((my - Hs2) / R2 if my > Hs2 else 0) - .25 * (mx / Wd)
        c = mix(cv_d, mix(cv, "#e8f0d0", .15), max(0, min(1, lit)))
        o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in (A[q], A[q + 1], B[q + 1], B[q])) + f'" fill="{c}"/>'
    for j in range(1, 5):           # дуги каркаса проступают сквозь тент
        Cz = [Cm.p(X + x, y, Z + L * j / 5) for x, y in pr]
        o += '<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in Cz) + f'" fill="none" stroke="{cv_d}" stroke-width="{max(1, .05 * Cm.k(Z + L * j / 5)):.1f}" opacity=".55"/>'
    k = Cm.k(Z)
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in A) + f'" fill="{cv}"/>'   # задний торец тента
    o += '<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in A) + f'" fill="none" stroke="{cv_d}" stroke-width="{max(1, .06 * k):.1f}"/>'
    # задний полог из двух половин: расходятся от середины влево и вправо (flap 0..1), за ними темнота кузова
    top_in = [(x * .93, bed + (y - bed) * .97) for x, y in pr]
    hole = [Cm.p(X + x, y, Z - .005) for x, y in top_in]
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in hole) + '" fill="#050605"/>'
    gap = Wd * .8 * flap
    for sg in (-1, 1):
        inner_x = sg * gap; outer = sg * Wd * .93
        pts_ = [(x, y) for x, y in top_in if (x * sg >= gap - 1e-6)]
        if not pts_:
            continue
        ytop = Hs2 + R2 * .97 * math.sqrt(max(0, 1 - (gap / (Wd * .93)) ** 2)) if gap < Wd * .93 else bed
        curtain = [(inner_x, bed + .02), (inner_x + sg * .05, ytop)] + sorted(pts_, key=lambda q: -q[1] if sg > 0 else -q[1])
        curtain = [(inner_x, bed + .02), (inner_x, ytop)] + [q for q in (pts_ if sg > 0 else pts_[::-1]) if q[1] > bed + .01][::(1 if sg > 0 else 1)] + [(outer, bed + .02)]
        P_ = [Cm.p(X + x, y, Z - .01) for x, y in curtain]
        o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in P_) + f'" fill="{cv if sg < 0 else mix(cv, "#000000", .08)}" stroke="{cv_d}" stroke-width="{max(1, .03 * k):.1f}"/>'
        for f_ in range(1, 4):   # складки собранной ткани
            fx_ = inner_x + sg * (Wd * .93 - gap) * f_ / 4 * (1 - .5 * flap) if flap > 0 else sg * Wd * .93 * f_ / 4
            o += line(Cm, (X + fx_, bed + .05, Z - .015), (X + fx_ * .98, Hs2 + .2, Z - .015), cv_d, max(1, .02 * k), 'opacity=".6"')
    if flap < .05:
        o += line(Cm, (X, bed + .02, Z - .02), (X, Hs2 + R2 * .95, Z - .02), cv_d, max(1, .04 * k))
    for j in range(5):              # шнуровка полога
        p = Cm.p(X - Wd + .15, bed + .35 + j * .35, Z - .02); q_ = Cm.p(X + Wd - .15, bed + .35 + j * .35, Z - .02)
        o += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{max(1, .03 * k):.1f}" fill="{dark}"/><circle cx="{q_[0]:.1f}" cy="{q_[1]:.1f}" r="{max(1, .03 * k):.1f}" fill="{dark}"/>'
    tg = [Cm.p(X - Wd - .05, bed + .05, Z - .02), Cm.p(X + Wd + .05, bed + .05, Z - .02), Cm.p(X + Wd + .05, .62, Z - .02), Cm.p(X - Wd - .05, .62, Z - .02)]
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in tg) + f'" fill="{body}" stroke="{dark}" stroke-width="{max(1, .02 * k):.1f}"/>'   # задний борт
    for j in range(1, 4):
        o += line(Cm, (X - Wd, .62 + j * .13, Z - .03), (X + Wd, .62 + j * .13, Z - .03), mix(body, "#000000", .35), max(1, .015 * k))
    bp = [Cm.p(X - Wd - .1, .62, Z - .05), Cm.p(X + Wd + .1, .62, Z - .05), Cm.p(X + Wd + .1, .48, Z - .05), Cm.p(X - Wd - .1, .48, Z - .05)]
    o += '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in bp) + f'" fill="{dark}"/>'
    for sg in (-1, 1):
        lp = Cm.p(X + sg * (Wd - .12), .55, Z - .06)
        o += f'<rect x="{lp[0] - .09 * k:.1f}" y="{lp[1] - .05 * k:.1f}" width="{.18 * k:.1f}" height="{.1 * k:.1f}" fill="#b02a26"/>'
        a = Cm.p(X + sg * .9 - .32, .5, Z + .4); b = Cm.p(X + sg * .9 + .32, 0, Z + .4)
        o += f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0] - a[0]:.1f}" height="{b[1] - a[1]:.1f}" rx="{.08 * k:.1f}" fill="#0c0d0e"/>'
    return o
