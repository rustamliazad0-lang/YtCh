#!/usr/bin/env python3
"""Улица города под крылом в настоящей перспективе (одна камера): дома, окна, двери, балконы, фонари на верёвках,
брусчатка, дымка к точке схода, потолок из перьев на высоте; гигантское перо на земле или в падении."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero"))
from persp import Cam
from story_common import uid
from frames import feather

W = 6.5      # полуширина улицы, м
HC = 90.0    # высота свода из перьев, м


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[k] + (b[k] - a[k]) * max(0, min(1, t))) for k in range(3))


def sky(cam, t, night=False, glow=1.0, seam_w=1.0):
    """Свод из перьев над крышами (в перспективе) и шов со светом вдоль улицы."""
    top, bot = ("#3a1e3a", "#a8582e") if night else ("#b0521e", "#ffc070")
    o = (f'<defs><linearGradient id="skyg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
         f'<rect width="1080" height="{cam.vy + 10:.0f}" fill="url(#skyg)"/>')
    r = random.Random(4)
    for Z in (900, 620, 430, 300, 210, 150, 105, 75):   # дальние ряды первыми
        step = 34.0; X = -260 + (Z % 2) * step / 2
        while X < 260:
            x, y = cam.p(X, HC, Z); k = cam.k(Z)
            if -300 < x < 1380 and y > -400:
                side = -1 if X < 0 else 1
                o += feather(x, y, 44 * k, 26 * k, side * 72 + r.uniform(-6, 6), op=min(.95, .5 + 40 / Z), rim=Z < 200,
                             c1="#ffd596" if not night else "#c88a5a", c2="#e2812f" if not night else "#8a4a2a")
            X += step
    # шов: тонкая белая щель вдоль улицы на своде, свет расходится
    a, b_ = cam.p(-.6 * seam_w, HC, 70), cam.p(.6 * seam_w, HC, 70); c, d = cam.p(.6 * seam_w, HC, 2000), cam.p(-.6 * seam_w, HC, 2000)
    o += f'<path d="M{a[0] - 220:.0f} {a[1]:.0f} L{b_[0] + 220:.0f} {b_[1]:.0f} L{c[0] + 8:.0f} {c[1]:.0f} L{d[0] - 8:.0f} {d[1]:.0f} Z" fill="#fffbe8" opacity="{.25 * glow:.2f}" filter="url(#b14)"/>'
    o += f'<path d="M{a[0]:.0f} {a[1]:.0f} L{b_[0]:.0f} {b_[1]:.0f} L{c[0]:.0f} {c[1]:.0f} L{d[0]:.0f} {d[1]:.0f} Z" fill="#fffef6" opacity="{glow:.2f}"/>'
    return o


def houses(seed=5, Zmax=170):
    r = random.Random(seed); out = []
    for side in (-1, 1):
        Z = 3.0
        while Z < Zmax:
            w = r.uniform(7, 13); h = r.uniform(10, 22); setb = r.choice((0, 0, .6))
            col = r.choice(("#8a5444", "#7a4a3e", "#946052", "#6e4038", "#a06a52"))
            out.append(dict(side=side, z0=Z, z1=Z + w, h=h, x=side * (W + setb), col=col, seed=r.random()))
            Z += w + r.choice((0, 0, 1.5))
    return out


def facade(cam, hs, night=False, haze=(0.0, "#ffc070")):
    o = ""; r = random.Random(int(hs["seed"] * 1e6))
    X, z0, z1, h = hs["x"], hs["z0"], hs["z1"], hs["h"]
    zm = (z0 + z1) / 2; fog = min(.85, (zm / 160) ** 1.1)
    base = mix(hs["col"], haze[1], fog * .9) if not night else mix(mix(hs["col"], "#2a1828", .6), "#3a2440", fog)
    dark = mix(base, "#1a0a10", .35)
    o += cam.poly([(X, 0, z0), (X, h, z0), (X, h, z1), (X, 0, z1)], fill=base)
    # торцевая стена у отступа (видна к улице)
    o += cam.poly([(X, 0, z0), (X, h, z0), (hs["side"] * (W + 4), h, z0), (hs["side"] * (W + 4), 0, z0)], fill=dark)
    o += cam.poly([(X, 0, z0), (X, 1.0, z0), (X, 1.0, z1), (X, 0, z1)], fill=dark)                    # цоколь
    o += cam.poly([(X, h - .5, z0), (X, h, z0), (X, h, z1), (X, h - .5, z1)], fill=mix(dark, "#000000", .2))  # карниз
    if zm < 120:   # окна по этажам, ставни, балконы
        floors = int((h - 3) // 3)
        for fl in range(floors):
            y0 = 3.2 + fl * 3
            nz = int((z1 - z0 - 1) // 2.6)
            for k in range(nz):
                a = z0 + 1 + k * 2.6; b = a + 1.2
                lit = r.random() < (.45 if not night else .3)
                wc = mix("#ffcf7a" if lit else "#2e1a1e", haze[1], fog * .7)
                o += cam.poly([(X, y0, a), (X, y0 + 1.6, a), (X, y0 + 1.6, b), (X, y0, b)], fill=wc)
                if zm < 60:
                    o += cam.poly([(X, y0 - .15, a - .1), (X, y0, a - .1), (X, y0, b + .1), (X, y0 - .15, b + .1)], fill=dark)
                    if r.random() < .25:   # ставни
                        o += cam.poly([(X, y0, a - .5), (X, y0 + 1.6, a - .5), (X, y0 + 1.6, a), (X, y0, a)], fill=mix(r.choice(("#4a6a5a", "#6a3a2a", "#3a4a6a")), haze[1], fog))
            if zm < 50 and fl == 0 and r.random() < .6:   # балкон
                a = z0 + 1.5; b = min(z1 - 1, a + 4); xs = hs["side"] * (W - .8)
                o += cam.poly([(X, 3.0, a), (xs, 3.0, a), (xs, 3.0, b), (X, 3.0, b)], fill=dark)
                o += cam.poly([(xs, 3.0, a), (xs, 3.9, a), (xs, 3.9, b), (xs, 3.0, b)], fill="none", stroke=mix("#2a1418", haze[1], fog), stroke_width=f"{max(1, cam.k(zm) * .05):.1f}")
        a = z0 + (z1 - z0) * .6   # дверь
        o += cam.poly([(X, 0, a), (X, 2.3, a), (X, 2.3, a + 1.2), (X, 0, a + 1.2)], fill=mix("#3a2018", haze[1], fog))
    # светлая кромка угла дома
    p0, p1 = cam.p(X, 0, z0), cam.p(X, h, z0)
    o += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="#ffe0b0" stroke-width="{max(1, cam.k(z0) * .06):.1f}" opacity="{.5 * (1 - fog):.2f}"/>'
    return o


def ground(cam, night=False):
    g1, g2 = ("#4a2a2e", "#c08060") if not night else ("#24141e", "#4a3040")
    o = f'<defs><linearGradient id="grd" x1="0" y1="{cam.vy:.0f}" x2="0" y2="1920" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{g2}"/><stop offset=".25" stop-color="{g1}"/><stop offset="1" stop-color="{mix(g1, "#000000", .2)}"/></linearGradient></defs>'
    o += f'<rect y="{cam.vy - 1:.0f}" width="1080" height="{1921 - cam.vy:.0f}" fill="url(#grd)"/>'
    line = "#2a1418" if not night else "#140a10"
    Z = 1.2
    while Z < 90:   # поперечные швы брусчатки
        a, b = cam.p(-W, 0, Z), cam.p(W, 0, Z)
        o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{line}" stroke-width="{max(.6, cam.k(Z) * .03):.1f}" opacity="{.6 * min(1, 30 / Z):.2f}"/>'
        Z *= 1.12 if Z > 8 else 1.0; Z += .5 if Z <= 8 else 0
    for X in [x * .6 for x in range(-10, 11)]:
        a, b = cam.p(X, 0, 1.2), cam.p(X, 0, 90)
        o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{line}" stroke-width="2" opacity=".35"/>'
    r = random.Random(77)
    Z = 1.6
    while Z < 26:   # отдельные булыжники вблизи: видна фактура мостовой
        dz = .2 + Z * .015; X = -W + 1.6 + (r.random() * .3)
        while X < W - 1.6:
            dx = r.uniform(.22, .36)
            q = [(X + .04, 0, Z + .03), (X + dx - .04, 0, Z + .03), (X + dx - .04, 0, Z + dz - .03), (X + .04, 0, Z + dz - .03)]
            sh = r.uniform(-.12, .12)
            base = mix(g1, g2, .25 + sh) if not night else mix(g1, g2, .2 + sh)
            o += cam.poly(q, fill=base, opacity=f"{min(1, 14 / Z) * .85:.2f}")
            if Z < 9:   # блик на верхнем крае камня
                a, b = cam.p(X + .08, 0, Z + dz - .05), cam.p(X + dx - .08, 0, Z + dz - .05)
                o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{mix(g2, "#ffffff", .3)}" stroke-width="{cam.k(Z) * .015:.1f}" opacity=".35"/>'
            X += dx
        Z += dz
    for k in range(6):   # лужи с отражением света сверху
        X = r.uniform(-W + 2.5, W - 2.5); Z = r.uniform(4, 40); rw = r.uniform(.6, 1.6)
        x, y = cam.p(X, 0, Z); kk = cam.k(Z)
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rw * kk:.0f}" ry="{rw * kk * cam.h / Z * .9:.0f}" fill="{"#ffcf8a" if not night else "#7a5a7a"}" opacity=".35"/>'
        o += f'<ellipse cx="{x - rw * kk * .2:.0f}" cy="{y - 2:.0f}" rx="{rw * kk * .5:.0f}" ry="{max(1, rw * kk * cam.h / Z * .3):.0f}" fill="#fff4d8" opacity=".25"/>'
    for k in range(40):   # пух и мелкие перья на мостовой
        X = r.uniform(-W + 1, W - 1); Z = r.uniform(2, 30); x, y = cam.p(X, 0, Z); kk = cam.k(Z) * r.uniform(.08, .2)
        o += f'<path d="M{x - kk:.1f} {y:.1f} Q{x:.1f} {y - kk * .5:.1f} {x + kk:.1f} {y:.1f} Q{x:.1f} {y + kk * .25:.1f} {x - kk:.1f} {y:.1f}Z" fill="#f0c890" opacity=".55" transform="rotate({r.uniform(-40, 40):.0f} {x:.1f} {y:.1f})"/>'
    for sd in (-1, 1):   # бордюр тротуара
        o += cam.poly([(sd * (W - 1.6), 0, 1), (sd * (W - 1.6), .15, 1), (sd * (W - 1.6), .15, 200), (sd * (W - 1.6), 0, 200)], fill="#c89a78" if not night else "#4a3444", opacity=".8")
    return o


def ropes(cam, t, night=False, Zs=(9, 21, 36, 58, 90)):
    o = ""
    for Z in Zs:
        pts = []
        for k in range(21):
            u = k / 20; X = -W + 2 * W * u; Y = 7.5 - 1.2 * math.sin(math.pi * u) + .1 * math.sin(t * 1.5 + Z)
            pts.append(cam.p(X, Y, Z))
        o += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#2a1418" stroke-width="{max(1, cam.k(Z) * .03):.1f}" opacity=".8"/>'
        for k in (4, 10, 16):
            x, y = pts[k]; rr = cam.k(Z) * .22
            o += f'<circle cx="{x:.1f}" cy="{y + rr * 1.4:.1f}" r="{rr * 3:.1f}" fill="#ffcf7a" opacity="{.25 if not night else .4}" filter="url(#b6)"/><circle cx="{x:.1f}" cy="{y + rr * 1.4:.1f}" r="{rr:.1f}" fill="#ffe6a8"/>'
    return o


def haze(cam, col="#ffc878", a=.55):
    return (f'<defs><radialGradient id="hz" cx="{cam.vx / 1080:.2f}" cy="{cam.vy / 1920:.3f}" r=".45"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#hz)"/>')


def props(cam, seed=3, night=False):
    """Бочки, ящики, тележки и фонарные столбы у стен: подсказывают масштаб и глубину."""
    r = random.Random(seed); items = []
    lc0 = "#ffd88a" if not night else "#ffc070"
    defs = f'<defs><radialGradient id="lglow"><stop offset="0" stop-color="{lc0}" stop-opacity=".45"/><stop offset="1" stop-color="{lc0}" stop-opacity="0"/></radialGradient></defs>'
    for k in range(16):
        sd = r.choice((-1, 1)); Z = r.uniform(3, 70); X = sd * (W - r.uniform(.4, 1.3))
        items.append((Z, X, r.choice(("barrel", "crate", "crate", "barrel", "post")), r.random()))
    o = defs
    for Z, X, kind, v in sorted(items, key=lambda q: -q[0]):
        x, y = cam.p(X, 0, Z); kk = cam.k(Z); f = min(1, 18 / Z)
        dark = "#3a2228" if not night else "#1a1018"
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{.45 * kk:.0f}" ry="{.08 * kk:.0f}" fill="#000" opacity=".3"/>'
        if kind == "barrel":
            w, h = .55 * kk, .85 * kk; c = mix("#8a5030", "#c08a60", .3 + .3 * v) if not night else "#4a3040"
            o += f'<rect x="{x - w / 2:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{w * .25:.0f}" fill="{c}"/>'
            o += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w / 2:.0f}" height="{h:.0f}" rx="{w * .2:.0f}" fill="{dark}" opacity=".35"/>'
            for hh in (.2, .8):
                o += f'<rect x="{x - w / 2:.0f}" y="{y - h * hh - kk * .03:.0f}" width="{w:.0f}" height="{max(1, kk * .05):.0f}" fill="{dark}" opacity=".7"/>'
        elif kind == "crate":
            w, h = .7 * kk, .6 * kk; c = mix("#a87048", "#d8a878", .3 + .4 * v) if not night else "#503848"
            o += f'<rect x="{x - w / 2:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{c}"/>'
            o += f'<path d="M{x - w / 2:.0f} {y - h:.0f} L{x + w / 2:.0f} {y:.0f} M{x + w / 2:.0f} {y - h:.0f} L{x - w / 2:.0f} {y:.0f}" stroke="{dark}" stroke-width="{max(1, kk * .04):.1f}" opacity=".5"/>'
            o += f'<rect x="{x - w / 2:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="none" stroke="{dark}" stroke-width="{max(1, kk * .05):.1f}" opacity=".7"/>'
            if v > .5:   # второй ящик сверху
                o += f'<rect x="{x - w * .35:.0f}" y="{y - h * 1.8:.0f}" width="{w * .7:.0f}" height="{h * .8:.0f}" fill="{mix(c, "#000000", .1)}" stroke="{dark}" stroke-width="{max(1, kk * .04):.1f}"/>'
        else:
            ph = 4.2 * kk; lc = "#ffd88a" if not night else "#ffc070"
            o += f'<rect x="{x - .06 * kk:.0f}" y="{y - ph:.0f}" width="{max(2, .12 * kk):.0f}" height="{ph:.0f}" fill="{dark}"/>'
            ax = x - (X / abs(X)) * .7 * kk
            o += f'<path d="M{x:.0f} {y - ph:.0f} L{ax:.0f} {y - ph:.0f}" stroke="{dark}" stroke-width="{max(2, .08 * kk):.0f}"/>'
            o += f'<circle cx="{ax:.0f}" cy="{y - ph + .25 * kk:.0f}" r="{1.3 * kk:.0f}" fill="url(#lglow)"/>'
            o += f'<rect x="{ax - .15 * kk:.0f}" y="{y - ph + .05 * kk:.0f}" width="{.3 * kk:.0f}" height="{.4 * kk:.0f}" rx="{.05 * kk:.0f}" fill="{lc}"/>'
        if f < 1:
            pass
    return o


def street_scene(cam, t, night=False, seed=5, glow=1.0, seam_w=1.0):
    hz = "#ffc070" if not night else "#5a3a50"
    o = sky(cam, t, night, glow, seam_w) + ground(cam, night)
    hs = sorted(houses(seed), key=lambda q: -q["z0"])
    for q in hs:
        o += facade(cam, q, night, (0, hz))
    o += props(cam, seed, night)
    o += haze(cam, hz, .5 if not night else .35)
    return o


def big_feather(cam, X0, Z0, L, Wd, Y=0.0, pitch=0.0, yaw=0.0, col1="#ffd596", col2="#d8782a", roll=0.0):
    """Перо как плоскость в мире: центр (X0, Y, Z0), длина L вдоль Z (u=-.5 ближний конец с очином, u=+.5 острый кончик),
    ширина Wd. pitch: подъём кончика (рад), yaw: поворот в плане, roll: наклон вокруг стержня."""
    def wid(u, side):
        s_ = u + .5
        if s_ < .1:
            return 0.0
        q = (s_ - .1) / .9
        w = max(0.0, math.sin(math.pi * min(1, q * 1.15))) ** .55 * max(0.0, 1 - q) ** .25
        return Wd / 2 * w * (1.0 if side > 0 else .78)       # опахала разной ширины, как у настоящего пера

    def P(u, v):
        w = wid(u, v)
        lx = v * w; lz = u * L; ly = lx * math.sin(roll) + .25 * abs(v) * Wd / 10
        lx *= math.cos(roll)
        zz = lz * math.cos(pitch); yy = lz * math.sin(pitch) + ly
        X = X0 + lx * math.cos(yaw) + zz * math.sin(yaw); Z = Z0 + zz * math.cos(yaw) - lx * math.sin(yaw)
        return cam.p(X, Y + yy, max(.5, Z))
    N = 40; gid = uid("bf")
    def vane(side):
        pts = [P(-.5 + k / N, 0) for k in range(N + 1)] + [P(-.5 + k / N, side) for k in range(N, -1, -1)]
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a0, a1 = P(-.5, 0), P(.5, 0)
    o = (f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{a0[0]:.0f}" y1="{a0[1]:.0f}" x2="{a1[0]:.0f}" y2="{a1[1]:.0f}">'
         f'<stop offset="0" stop-color="{col1}"/><stop offset=".55" stop-color="{mix(col1, col2, .5)}"/><stop offset="1" stop-color="{col2}"/></linearGradient></defs>')
    o += f'<polygon points="{vane(1)}" fill="url(#{gid})"/>'
    o += f'<polygon points="{vane(-1)}" fill="url(#{gid})"/><polygon points="{vane(-1)}" fill="#7a3010" opacity=".18"/>'
    for k in range(4):   # тёмные поперечные полосы-узор
        u = -.3 + k * .2
        pts = [P(u + .02 * j / 6 + .05 * abs(j / 6), j / 6) for j in range(-6, 7)] + [P(u + .04 + .02 * j / 6 + .05 * abs(j / 6), j / 6) for j in range(6, -7, -1)]
        o += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#8a3a14" opacity=".22"/>'
    sw = max(.6, cam.k(max(1, Z0)) * .03)
    for k in range(1, 60):   # бородки: тонкие, наискось к кончику
        u = -.4 + .9 * k / 60
        for side in (-1, 1):
            a, b = P(u, 0), P(u + .06, side * .97)
            o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{"#a8501e" if k % 3 else "#fff0c8"}" stroke-width="{sw:.1f}" opacity="{.35 if k % 3 else .3}"/>'
    for j in range(5):   # разлохмаченные края
        u = -.25 + j * .15; a, b = P(u, 1), P(u + .03, 1.12)
        o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col1}" stroke-width="{sw * 4:.1f}" stroke-linecap="round"/>'
    q0 = P(-.62, 0)   # стержень и полый очин торчит из основания
    o += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{a1[0]:.1f}" y2="{a1[1]:.1f}" stroke="#7a3a14" stroke-width="{max(2, cam.k(max(1, Z0)) * .35):.1f}" stroke-linecap="round"/>'
    o += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{a1[0]:.1f}" y2="{a1[1]:.1f}" stroke="#ffe6b8" stroke-width="{max(1, cam.k(max(1, Z0)) * .1):.1f}" opacity=".6"/>'
    o += f'<polygon points="{vane(1)}" fill="none" stroke="#fff2d0" stroke-width="{sw * 2:.1f}" opacity=".55"/>'
    return o
