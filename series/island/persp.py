#!/usr/bin/env python3
"""Фон острова в настоящей перспективе (как пустошь в части 4): камера в мире, пляж и море попиксельно,
пальмы и джунгли стоят в мировых точках и уменьшаются к горизонту, дымка по расстоянию. Палитра заката референса."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "bunker"))
import illus as I  # noqa: E402
import island_ground as G  # noqa: E402
import ref_style as R, ref_lib as L  # noqa: E402

Cam = I.Cam
HAZE = "#f0c4a0"


def mix(a, b, u):
    return I.mix(a, b, max(0.0, min(1.0, u)))


def sun_screen(cam, az=0.35, el=0.09):
    """Солнце как точка на бесконечности: азимут от оси -Z вправо, высота над горизонтом (радианы)."""
    d = 1e6
    X = cam.x + d * math.sin(az); Z = cam.z - d * math.cos(az); Y = cam.y + d * math.tan(el)
    x, y, _ = cam.p(X, Y, Z); return x, y


def jungle_x(Z):
    return float(G.shore_x(Z)) - 12.0 - 3.0 * math.sin(Z / 13.0)


def scene(cam, t=0.0, sun_az=0.35, sun_el=0.09, palms=None, jungle=True, extra=None, gres=0.5, night=0.0, details=True, trail=None):
    """Возвращает (svg_body, defs) фона: небо, солнце, гора, море/пляж, джунгли и пальмы по глубине."""
    hy = cam.p(cam.x, 0, cam.z - 1e6)[1]
    sx, sy = sun_screen(cam, sun_az, sun_el)
    items = []  # (глубина, svg)
    sk, sg = R.uid("sk"), R.uid("sn")
    defs = (R.lin(sk, [(0, "#2a2656"), (.5, "#8a5a7a"), (.85, "#e8a070"), (1, "#ffd8a8")], 0, 0, 0, 1)
            + R.rad(sg, [(0, "#fff8e6", 1), (.15, "#ffe6b0", .85), (.5, "#ffc888", .25), (1, "#ffc888", 0)]))
    body = f'<rect width="1080" height="{max(0, hy) + 2:.0f}" fill="url(#{sk})"/>'
    body += f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="560" fill="url(#{sg})"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="64" fill="#fffaf0"/>'
    rnd = random.Random(2)
    for k in range(5):  # облака на небе (экранные, но за горой)
        body += f'<g transform="translate(0 0) scale(1 .7)">' + L.cloud(rnd.uniform(0, 1080), hy * rnd.uniform(.2, .9) / .7, rnd.uniform(.7, 1.4), top="#ffd8c4", bot="#b07a8a", op=.6, seed=k) + '</g>'
    # гора острова вдали: силуэт с гребнями, освещённый склон к солнцу, теневой склон, лес пятнами, дымка у подножия
    def prof(x):
        return 40 + 120 * math.exp(-((x + 180) / 200) ** 2) + 50 * math.exp(-((x - 40) / 120) ** 2) + 10 * math.sin(x / 23) + 6 * math.sin(x / 9)
    xs = list(range(-900, 320, 12))
    P = [cam.p(-900, 0, -480)] + [cam.p(x, prof(x), -480) for x in xs] + [cam.p(320, 0, -480)]
    gm = R.uid("mt")
    defs += R.lin(gm, [(0, mix("#4a4a7a", HAZE, .35)), (1, mix("#2e2c58", HAZE, .55))])
    body += f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b, _ in P)}" fill="url(#{gm})"/>'
    lit = [cam.p(x, prof(x), -479) for x in xs if x > -180] + [cam.p(x, prof(x) * 0.35, -479) for x in reversed(xs) if x > -180]
    body += f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b, _ in lit)}" fill="{mix("#c88a7a", HAZE, .4)}" opacity=".55"/>'
    for i in range(6):  # гребни-кулуары
        x0 = -500 + i * 110; A, B = cam.p(x0, prof(x0) - 4, -479), cam.p(x0 + 50, 8, -479)
        body += f'<path d="M{A[0]:.1f} {A[1]:.1f} Q{(A[0] + B[0]) / 2 - 6:.1f} {(A[1] + B[1]) / 2:.1f} {B[0]:.1f} {B[1]:.1f}" fill="none" stroke="{mix("#2a2850", HAZE, .5)}" stroke-width="2" opacity=".6"/>'
    for i in range(70):
        x0 = rnd.uniform(-850, 300); y0 = rnd.uniform(4, prof(x0) * .7); q = cam.p(x0, y0, -479)
        body += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{rnd.uniform(1.5, 3.5):.1f}" fill="{mix("#2e4a44", HAZE, .55)}" opacity=".8"/>'
    A, B = cam.p(-900, 0, -479), cam.p(320, 12, -479)
    body += f'<rect x="0" y="{B[1]:.1f}" width="1080" height="{A[1] - B[1] + 2:.1f}" fill="{HAZE}" opacity=".35"/>'
    for (ix, iw, ih) in ((260, 60, 9), (420, 26, 5), (-60, 40, 6)):  # скалистые островки у горизонта
        A, B, C_ = cam.p(ix - iw, 0, -900), cam.p(ix, ih, -900), cam.p(ix + iw, 0, -900)
        body += f'<path d="M{A[0]:.1f} {A[1]:.1f} Q{B[0] - (C_[0] - A[0]) * .2:.1f} {B[1]:.1f} {B[0]:.1f} {B[1]:.1f} Q{B[0] + (C_[0] - A[0]) * .25:.1f} {B[1] + 2:.1f} {C_[0]:.1f} {C_[1]:.1f} Z" fill="{mix("#3a3460", HAZE, .6)}"/>'
    for k in range(7):  # птицы
        bx, by = rnd.uniform(100, 980), hy * rnd.uniform(.25, .7); w_ = rnd.uniform(8, 16)
        body += f'<path d="M{bx - w_:.0f} {by:.0f} q{w_ / 2:.0f} {-w_ / 2:.0f} {w_:.0f} 0 q{w_ / 2:.0f} {-w_ / 2:.0f} {w_:.0f} 0" fill="none" stroke="#2a2440" stroke-width="2.4" opacity=".7"/>'
    body += G.beach_ground(cam, t, res=gres, sun_x=sx / 1080, pal=G.SUNSET, night=night)
    if trail:
        items += footprint_trail(cam, trail)
    # джунгли: стена силуэтов и пальмы по линии джунглей, от дальних к ближним
    if jungle:
        Z = cam.z - 3; k = 0
        while Z > cam.z - 360:
            jx = jungle_x(Z)
            for j in range(2):
                X = jx - j * 3.5 - rnd.uniform(0, 2); hh = rnd.uniform(6, 10)
                x0, y0, d = cam.p(X, 0, Z)
                if d > 7.0:
                    hp = hh * cam.f / d; haze = min(.85, d / 260)
                    c1, c2 = mix("#3e6a4e", HAZE, haze), mix("#18302e", HAZE, haze)
                    sv = f'<path d="M{x0 - hp * .5:.1f} {y0:.1f} C{x0 - hp * .55:.1f} {y0 - hp * .35:.1f} {x0 + hp * .55:.1f} {y0 - hp * .35:.1f} {x0 + hp * .5:.1f} {y0:.1f} Z" fill="{c2}"/>'
                    for q in range(9):
                        sv += L.big_leaf(x0 + rnd.uniform(-.6, .6) * hp, y0 - hp * rnd.uniform(.05, .35), hp * rnd.uniform(.18, .32), rnd.uniform(-70, 70), col=(c1, c2), kind=rnd.choice(["banana", "monstera"]), split=False)
                    items.append((d, sv))
            if k % 2 == 0:
                X = jx + rnd.uniform(1, 3); hh = rnd.uniform(8, 11)
                x0, y0, d = cam.p(X, 0, Z)
                if d > 1.0:
                    hp = hh * cam.f / d; haze = min(.85, d / 260)
                    items.append((d, L.palm(x0, y0, hp, hp * rnd.uniform(.12, .25), light=mix("#4e7a5a", HAZE, haze), dark=mix("#1e3436", HAZE, haze),
                                            trunk=(mix("#8a6a54", HAZE, haze), mix("#3e2e34", HAZE, haze)), seed=k, sway=math.sin(t + k))))
            Z -= 4.5 + (cam.z - Z) * 0.08; k += 1
    if details:
        items += beach_details(cam, t, rnd)
    for (X, Z, hh, lean, sd) in (palms or []):
        x0, y0, d = cam.p(X, 0, Z)
        if d > 0.8:
            hp = hh * cam.f / d; haze = min(.85, d / 260)
            items.append((d, L.palm(x0, y0, hp, lean * cam.f / d, light=mix("#4e7a5a", HAZE, haze), dark=mix("#1e3436", HAZE, haze), seed=sd, sway=math.sin(t + sd))))
    for d, sv in (extra or []):
        items.append((d, sv))
    for d, sv in sorted(items, key=lambda q: -q[0]):
        body += sv
    return body, defs


def project(cam, X, Z, Y=0.0):
    """Экранная точка, масштаб (пикселей на метр) и глубина для мировой точки."""
    x, y, d = cam.p(X, Y, Z); return x, y, cam.f / d, d


def _cap(cam, a, b, w, col, d_off=0.0):
    A, B = cam.p(*a), cam.p(*b)
    if min(A[2], B[2]) < 0.8:
        return None
    px = w * cam.f / min(A[2], B[2])
    return (max(A[2], B[2]) + d_off, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{col}" stroke-width="{px:.1f}" stroke-linecap="round"/>')


def beach_details(cam, t, rnd):
    """Мелочи пляжа в мировых точках: коряги, кокосы, ракушки, камни у кромки и в море, водоросли по линии прибоя,
    трава на опушке, тени пальм. Всё уменьшается и уходит в дымку по расстоянию."""
    out = []
    Z = cam.z - 1.5
    while Z > cam.z - 160:
        d = cam.z - Z; haze = min(.85, d / 260); sx = float(G.shore_x(Z)); jx = jungle_x(Z)
        # водоросли и плавник вдоль линии прибоя
        a = (sx - 1.2 + rnd.uniform(-.3, .3), 0.01, Z); b = (sx - 1.0 + rnd.uniform(-.3, .3), 0.01, Z - rnd.uniform(1.0, 2.5))
        r = _cap(cam, a, b, .06, mix("#3a2a3a", HAZE, haze))
        if r: out.append(r)
        if rnd.random() < .35:  # коряга
            X = rnd.uniform(jx + 3, sx - 2.5); L_ = rnd.uniform(1.2, 3.0); ang = rnd.uniform(0, math.pi)
            r = _cap(cam, (X, .12, Z), (X + L_ * math.cos(ang), .12, Z + L_ * math.sin(ang) * .5), .2, mix("#7a5a50", HAZE, haze))
            if r:
                out.append(r)
                r2 = _cap(cam, (X + .1, .2, Z), (X + L_ * .8 * math.cos(ang), .2, Z + L_ * .4 * math.sin(ang)), .05, mix("#c8a890", HAZE, haze), -0.01)
                if r2: out.append(r2)
        for k in range(rnd.randint(1, 3)):  # ракушки и мелкие камни у мокрой полосы
            X = sx - rnd.uniform(.5, 4); x0, y0, dd = cam.p(X, 0, Z + rnd.uniform(-1, 1))
            if dd > .8:
                rr = rnd.uniform(.04, .1) * cam.f / dd; c = mix(rnd.choice(["#fff0e6", "#f2c8c0", "#5a4a58"]), HAZE, haze)
                out.append((dd, f'<ellipse cx="{x0:.1f}" cy="{y0:.1f}" rx="{rr:.1f}" ry="{rr * .55:.1f}" fill="{c}"/>'))
        if rnd.random() < .25:  # камни в воде с пеной
            X = sx + rnd.uniform(1.5, 12); x0, y0, dd = cam.p(X, 0, Z)
            if dd > .8:
                rr = rnd.uniform(.3, 1.0) * cam.f / dd; c = mix("#2e2a48", HAZE, haze)
                out.append((dd, f'<path d="M{x0 - rr:.1f} {y0:.1f} L{x0 - rr * .7:.1f} {y0 - rr * .7:.1f} L{x0 - rr * .1:.1f} {y0 - rr:.1f} L{x0 + rr * .6:.1f} {y0 - rr * .75:.1f} L{x0 + rr:.1f} {y0:.1f} Z" fill="{c}"/>'
                                f'<path d="M{x0 - rr * .1:.1f} {y0 - rr:.1f} L{x0 + rr * .6:.1f} {y0 - rr * .75:.1f} L{x0 + rr:.1f} {y0:.1f} L{x0 + rr * .2:.1f} {y0:.1f} Z" fill="{mix("#c88a7a", HAZE, haze)}" opacity=".6"/>'
                                f'<path d="M{x0 - rr * 1.3:.1f} {y0 + 1:.1f} q{rr * 1.3:.1f} {-rr * .2:.1f} {rr * 2.6:.1f} 0" fill="none" stroke="#fff0e0" stroke-width="{max(1, rr * .12):.1f}" opacity=".8"/>'))
        if rnd.random() < .5:  # кокосы и трава на опушке
            X = jx + rnd.uniform(1, 3); x0, y0, dd = cam.p(X, 0, Z)
            if dd > .8:
                sc = cam.f / dd; c = mix("#5a4030", HAZE, haze); g = mix("#5a7a4a", HAZE, haze)
                out.append((dd, f'<circle cx="{x0:.1f}" cy="{y0 - .1 * sc:.1f}" r="{.11 * sc:.1f}" fill="{c}"/>'
                                + "".join(f'<path d="M{x0 + .5 * sc + j * 3:.1f} {y0:.1f} q{(j - 3) * .04 * sc:.1f} {-.25 * sc:.1f} {(j - 3) * .1 * sc:.1f} {-.45 * sc:.1f}" fill="none" stroke="{g}" stroke-width="{max(1, .02 * sc):.1f}"/>' for j in range(7))))
        Z -= 1.6 + d * 0.06
    return out


def footprint_trail(cam, pts):
    """Следы босых ног по мировым точкам [(X, Z), ...], сплюснутые по перспективе."""
    out = []
    for i, (X, Z) in enumerate(pts):
        x0, y0, d = cam.p(X + (.12 if i % 2 else -.12), 0.01, Z)
        if d < .8:
            continue
        sc = cam.f / d; rx = .09 * sc; ry = max(rx * .3, rx * cam.y / d * 1.6)
        out.append((d, f'<ellipse cx="{x0:.1f}" cy="{y0:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#8a5a5a" opacity=".55"/>'
                       f'<ellipse cx="{x0:.1f}" cy="{y0 - ry * 1.8:.1f}" rx="{rx * .8:.1f}" ry="{ry * .7:.1f}" fill="#8a5a5a" opacity=".5"/>'))
    return out
