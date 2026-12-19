#!/usr/bin/env python3
"""Остров: фон кадра (небо, облака, солнце, море и пляж попиксельно, джунгли, пальмы, гора, хвост самолёта, обломки).
Камера и сборка кадра те же, что в «Бункере» (illus.Pic, Cam), персонажи из char.py."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bunker"))
import illus as I  # noqa: E402
import island_ground as G  # noqa: E402

INK = I.INK
TAIL = (58.0, -78.0)          # хвост самолёта в море, ~100 м
_GC = {}


def jungle_x(Z):
    return G.shore_x(Z) - 13.0 - 3.0 * math.sin(Z / 13.0)


def palm(pic, X, Z, h=8.0, lean=1.6, seed=1, t=0.0):
    r = random.Random(seed); c = pic.cam
    pts = [(X + lean * (k / 8) ** 1.6, h * k / 8, Z) for k in range(9)]
    P = [c.p(*q) for q in pts]
    if min(p[2] for p in P) < 0.6:
        return
    d = max(p[2] for p in P); w = 0.32 * c.f / d
    path = "M" + " L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in P)
    s = (f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="{w + 3:.1f}" stroke-linecap="round"/>'
         f'<path d="{path}" fill="none" stroke="#8a6a44" stroke-width="{w:.1f}" stroke-linecap="round"/>')
    for k in range(1, 8):  # кольца на стволе
        x, y, _ = P[k]
        s += f'<line x1="{x - w * .5:.1f}" y1="{y:.1f}" x2="{x + w * .5:.1f}" y2="{y + w * .15:.1f}" stroke="#5e4630" stroke-width="{max(1, w * .12):.1f}"/>'
    tx, ty, td = P[-1]; L = 3.2 * c.f / td
    sway = 4 * math.sin(t * 1.3 + seed)
    for i in range(8):
        a = math.radians(-170 + i * 45 + r.uniform(-12, 12) + sway); droop = r.uniform(0.35, 0.6)
        ex, ey = tx + L * math.cos(a), ty + L * math.sin(a) * 0.45 + L * droop
        mx, my = tx + L * 0.5 * math.cos(a), ty + L * 0.5 * math.sin(a) * 0.45 - L * 0.12
        nx, ny = -(ey - ty), (ex - tx); nl = math.hypot(nx, ny) or 1; nx, ny = nx / nl * L * 0.09, ny / nl * L * 0.09
        col = r.choice(["#3e8a3a", "#4a9a40", "#357a32"])
        s += (f'<path d="M{tx:.1f} {ty:.1f} Q{mx + nx:.1f} {my + ny:.1f} {ex:.1f} {ey:.1f} Q{mx - nx:.1f} {my - ny:.1f} {tx:.1f} {ty:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="{max(1, 1.6 * 3 / td * 3):.1f}"/>'
              f'<path d="M{tx:.1f} {ty:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="#2a5a26" stroke-width="{max(1, L * .012):.1f}"/>')
    for i in range(3):
        s += f'<circle cx="{tx + (i - 1) * L * .06:.1f}" cy="{ty + L * .06:.1f}" r="{L * .045:.1f}" fill="#6a4a26" stroke="{INK}" stroke-width="1.5"/>'
    pic.raw(d, s)


def bush(pic, X, Z, h, seed, haze=0.0):
    r = random.Random(seed); c = pic.cam
    q = c.p(X, h * 0.5, Z)
    if q[2] < 0.8:
        return
    sc = c.f / q[2]; s = ""
    cols = ["#2e6a2c", "#3a7a34", "#255a26", "#447f3a"]
    for i in range(7):
        bx = q[0] + r.uniform(-1.6, 1.6) * sc; by = q[1] + r.uniform(-0.9, 0.9) * h * 0.4 * sc; rr = r.uniform(0.9, 1.7) * sc * h / 6
        col = I.mix(r.choice(cols), "#bfe0d8", haze)
        s += f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{rr * 1.2:.1f}" ry="{rr:.1f}" fill="{col}" stroke="{I.mix(INK, "#9ac0b8", haze)}" stroke-width="{max(0.8, 2.2 - haze * 2):.1f}"/>'
        s += f'<ellipse cx="{bx - rr * .3:.1f}" cy="{by - rr * .35:.1f}" rx="{rr * .5:.1f}" ry="{rr * .3:.1f}" fill="{I.mix("#6aa858", "#cfe8e0", haze)}" opacity=".55"/>'
    base = c.p(X, 0, Z)
    s = f'<rect x="{q[0] - 1.8 * sc:.1f}" y="{q[1]:.1f}" width="{3.6 * sc:.1f}" height="{base[1] - q[1]:.1f}" fill="{I.mix("#244a22", "#bfe0d8", haze)}"/>' + s
    pic.raw(q[2], s)


def tail(pic, t=0.0):
    """Хвост лайнера торчит из воды под углом: кусок фюзеляжа, киль с красной полосой, стабилизатор, пена вокруг."""
    X, Z = TAIL; c = pic.cam
    if c.p(X, 0, Z)[2] < 5:
        return
    def poly(pts, col, op=1.0):
        P = [c.p(*q) for q in pts]
        pic.raw(max(p[2] for p in P) - 0.5, f'<polygon points="{" ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in P)}" fill="{col}" stroke="{INK}" stroke-width="1.6" opacity="{op}"/>')
    poly([(X - 4, 0, Z), (X + 4, 0, Z - 1), (X + 9, 5.5, Z - 3), (X + 3, 7.5, Z - 2)], "#e8ecef")
    poly([(X + 3, 7.5, Z - 2), (X + 9, 5.5, Z - 3), (X + 12, 14, Z - 4), (X + 8.5, 15, Z - 3.5)], "#f2f4f6")
    poly([(X + 6, 9, Z - 2.6), (X + 10, 8.6, Z - 3.4), (X + 11.2, 11.6, Z - 3.8), (X + 7.6, 12.2, Z - 3.1)], "#c0281e")
    poly([(X + 2, 6.2, Z - 1.5), (X + 9, 6.0, Z - 2.8), (X + 14, 7.0, Z - 0.5), (X + 4, 7.2, Z + 0.5)], "#d8dde2")
    for i in range(5):
        a = c.p(X - 5 + i * 2.6, 0.02, Z + (i % 2) * 0.8); r = (1.4 + (i % 3) * 0.5) * c.f / a[2]
        pic.raw(a[2] - 0.6, f'<ellipse cx="{a[0]:.1f}" cy="{a[1]:.1f}" rx="{r * 1.6:.1f}" ry="{r * .35:.1f}" fill="#f6fbfb" opacity="{0.6 + 0.3 * math.sin(t * 2 + i):.2f}"/>')
    for i in range(4):  # ряд иллюминаторов
        a = c.p(X - 1 + i * 1.9, 2.3 + i * 1.1, Z - 0.6 - i * 0.4)
        pic.raw(a[2] - 0.7, f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{0.25 * c.f / a[2]:.1f}" fill="#2a3a4a"/>')


def debris(pic, items):
    c = pic.cam
    for kind, X, Z, rot in items:
        if kind == "suitcase":
            col = {0: "#2c5a8a", 1: "#b8322a", 2: "#3a3a3e"}[int(rot) % 3]
            pic.box(X, X + 0.55, 0, 0.22, Z, Z + 0.38, col, top=I.shade(col, 1.2))
        elif kind == "seat":
            pic.box(X, X + 0.5, 0, 0.45, Z, Z + 0.5, "#2c4a7a", top="#3a5c90")
            pic.box(X, X + 0.5, 0.45, 1.1, Z, Z + 0.12, "#2c4a7a", top="#3a5c90")
        elif kind == "panel":
            pic.poly([(X, 0.02, Z), (X + 1.6, 0.05, Z - 0.3), (X + 1.4, 0.03, Z - 1.2), (X - 0.2, 0.02, Z - 0.9)], "#d8dde2")
        elif kind == "bottle":
            pic.jar(X, 0, Z, 0.035, 0.22, "#bfe4f4", lid="#2c6aa0", label=None)


def sky_svg(hy, night=0.0, rain=0.0, sun_x=0.7, t=0.0, W=1080):
    top, hor = (("#4a9ed8", "#d6eef6") if night < 0.5 else ("#05070f", "#1c2a44"))
    if rain > 0:
        top, hor = I.mix(top, "#4a5560", rain), I.mix(hor, "#7a8590", rain)
    s = (f'<defs><linearGradient id="isky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{hor}"/></linearGradient>'
         f'<radialGradient id="isun"><stop offset="0" stop-color="#fffbe0" stop-opacity="1"/><stop offset=".25" stop-color="#fff2b0" stop-opacity=".6"/><stop offset="1" stop-color="#fff2b0" stop-opacity="0"/></radialGradient></defs>'
         f'<rect width="{W}" height="{hy + 4:.0f}" fill="url(#isky)"/>')
    if night < 0.5 and rain < 0.5:
        s += f'<circle cx="{W * sun_x:.0f}" cy="{hy * .3:.0f}" r="260" fill="url(#isun)"/><circle cx="{W * sun_x:.0f}" cy="{hy * .3:.0f}" r="46" fill="#fffdf0"/>'
    rnd = random.Random(4)
    for k in range(7):  # кучевые облака
        cx = (rnd.uniform(-100, W + 100) + t * 6 * (1 + k % 3)) % (W + 400) - 200; cy = hy * rnd.uniform(.12, .8); sc = rnd.uniform(.6, 1.4) * (0.5 + cy / hy)
        col = "#ffffff" if night < 0.5 else "#2a3450"
        if rain > 0:
            col = I.mix(col, "#5a646e", rain)
        for j in range(6):
            dx = (j - 2.5) * 46 * sc; dy = -abs(j - 2.5) * -8 * sc - (20 if j in (2, 3) else 0) * sc; r = (40 + 18 * (j in (2, 3))) * sc
            s += f'<circle cx="{cx + dx:.0f}" cy="{cy + dy:.0f}" r="{r:.0f}" fill="{col}" opacity=".95"/>'
        s += f'<ellipse cx="{cx:.0f}" cy="{cy + 26 * sc:.0f}" rx="{150 * sc:.0f}" ry="{18 * sc:.0f}" fill="{I.mix(col, "#8ab0c8", .45)}" opacity=".7"/>'
    if night >= 0.5:
        for k in range(80):
            s += f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, hy):.0f}" r="{rnd.uniform(.8, 2.2):.1f}" fill="#fff" opacity="{rnd.uniform(.3, .9):.2f}"/>'
    return s


def beach(cam, t=0.0, night=0.0, rain=0.0, items=(), clear=(), gres=0.5, sun_x=0.7):
    pic = I.Pic(cam, (), soft=False, base=1.0)
    hy = cam.p(cam.x, 0, cam.z - 1e6)[1]
    pic.raw(9000, sky_svg(hy, night, rain, sun_x, t))
    # гора острова за джунглями
    rnd = random.Random(3)
    pts = [(x, 0, -420) for x in (-900,)] + [(x, 60 + 70 * math.exp(-((x + 120) / 220) ** 2) + 12 * math.sin(x / 40), -420) for x in range(-900, 200, 30)] + [(200, 0, -420)]
    pic.poly(pts, I.mix("#3a6a44", "#bcdce4", 0.55 if night < .5 else 0.1), stroke=False, emissive=True, depth=8500)
    key = (round(cam.x, 3), round(cam.y, 3), round(cam.z, 3), round(cam.yaw, 4), round(cam.pitch, 4), round(cam.f, 1), round(cam.vy, 1), round(t * 4) / 4, night, rain, gres)
    if key not in _GC:
        if len(_GC) > 6:
            _GC.clear()
        _GC[key] = G.beach_ground(cam, t, res=gres, night=night, wet_all=rain * 0.6, sun_x=sun_x)
    pic.raw(7900, _GC[key])
    # джунгли вдоль берега: кусты стеной, пальмы на опушке
    Z = cam.z + 6
    k = 0
    while Z > cam.z - 380:
        jx = jungle_x(Z); haze = min(0.85, max(0.0, (cam.z - Z) / 300))
        for j in range(3):
            bush(pic, jx - j * 3.2 - rnd.uniform(0, 1.5), Z + rnd.uniform(-1, 1), rnd.uniform(5, 9), k * 7 + j, haze)
        if k % 2 == 0:
            palm(pic, jx + rnd.uniform(0.5, 2.5), Z + rnd.uniform(-1, 1), rnd.uniform(7, 10), rnd.uniform(1.2, 2.6), k, t)
        Z -= 4.0 + (cam.z - Z) * 0.08; k += 1
    tail(pic, t)
    debris(pic, items)
    return pic


def svg(pic, t, night=0.0, rain=0.0, overlay=""):
    ov = overlay
    if rain > 0:
        rnd = random.Random(9)
        ov = "".join(f'<line x1="{(x := rnd.uniform(0, 1200) - (t * 300 + i * 37) % 120):.0f}" y1="{(y := (rnd.uniform(0, 1920) + t * 1800) % 2000 - 60):.0f}" x2="{x - 10:.0f}" y2="{y + 60:.0f}" stroke="#c8d8e8" stroke-width="2" opacity=".5"/>' for i in range(int(180 * rain))) + ov
    return pic.svg(sky="#9ccbe6" if night < .5 else "#05070f", grade=("#204060", "#ffd890"), grain=0, vignette=0.35 + 0.35 * night, overlay=ov)
