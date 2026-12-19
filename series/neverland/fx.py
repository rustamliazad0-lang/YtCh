#!/usr/bin/env python3
"""Красота и пространство для пересказов Neverland: подвижная камера (наезд, отъезд, кран, проезд вбок),
свет (солнце с ореолом, лучи сквозь деревья и окна), воздух (пылинки, пыльца, светлячки, мотыльки, падающие листья),
размытый передний план и глубина резкости. Всё в экранных координатах 1080x1920, кроме CamM."""
import math, random, hashlib
from persp import Cam


class CamM(Cam):
    """Камера, которая едет по миру: ox вбок, oz вперёд (наезд), h высота (кран). Ближе near ничего не рисуется."""
    def __init__(self, vx, vy, f, h, ox=0.0, oz=0.0, near=.45):
        super().__init__(vx, vy, f, h); self.ox, self.oz, self.near = ox, oz, near

    def p(self, X, Y, Z):
        return super().p(X - self.ox, Y, max(Z - self.oz, .05))

    def k(self, Z):
        return self.f / max(Z - self.oz, .05)

    def vis(self, Z):
        return Z - self.oz > self.near


def lerp(a, b, u):
    return a + (b - a) * u


def _id(*a):
    return "f" + hashlib.md5(repr(a).encode()).hexdigest()[:8]


def blur(svg, sd):
    i = _id("bl", sd)
    return f'<defs><filter id="{i}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{sd:.1f}"/></filter></defs><g filter="url(#{i})">{svg}</g>'


# ---------------------------------------------------------------- свет
def sun(x, y, r, col="#fff3cf", a=.8):
    """Солнце или фонарь: ядро и широкий ореол."""
    i = _id("sun", col, a)
    return (f'<defs><radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{a:.2f}"/><stop offset=".18" stop-color="{col}" stop-opacity="{a * .45:.2f}"/>'
            f'<stop offset=".5" stop-color="{col}" stop-opacity="{a * .12:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#{i})"/>')


def rays(x, y, a0, a1, n, L, col="#fff2c8", a=.22, seed=1, t=0.0, w=(.02, .07)):
    """Лучи из точки (x, y) в секторе углов a0..a1 (градусы, 90 = вниз), длиной L; медленно дышат."""
    r = random.Random(seed); i = _id("ray", col, x, y, L)
    o = (f'<defs><radialGradient id="{i}" cx="{x:.0f}" cy="{y:.0f}" r="{L:.0f}" gradientUnits="userSpaceOnUse">'
         f'<stop offset="0" stop-color="{col}" stop-opacity="1"/><stop offset=".55" stop-color="{col}" stop-opacity=".45"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs><g style="mix-blend-mode:screen">')
    for j in range(n):
        ang = math.radians(lerp(a0, a1, (j + r.uniform(.2, .8)) / n)); hw = r.uniform(*w)
        op = a * (.55 + .45 * math.sin(t * r.uniform(.5, 1.1) + r.uniform(0, 6.3)))
        p1 = (x + L * math.cos(ang - hw), y + L * math.sin(ang - hw)); p2 = (x + L * math.cos(ang + hw), y + L * math.sin(ang + hw))
        o += f'<polygon points="{x:.0f},{y:.0f} {p1[0]:.0f},{p1[1]:.0f} {p2[0]:.0f},{p2[1]:.0f}" fill="url(#{i})" opacity="{max(0, op):.3f}"/>'
    return o + "</g>"


def beam(pts, col="#fff2c8", a=.18, t=0.0):
    """Столб света из окна: многоугольник (экранные точки), сверху ярче."""
    ys = [p[1] for p in pts]; i = _id("beam", col, min(ys), max(ys))
    op = a * (.85 + .15 * math.sin(t * .8))
    return (f'<defs><linearGradient id="{i}" x1="0" y1="{min(ys):.0f}" x2="0" y2="{max(ys):.0f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{col}" stop-opacity="1"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity=".25"/></linearGradient></defs>'
            f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="url(#{i})" opacity="{op:.3f}" style="mix-blend-mode:screen"/>')


def wash(col, a=.25, x=0, y=0, r=1500):
    """Тёплая (или лунная) заливка светом из угла кадра."""
    i = _id("wash", col, a, x, y)
    return (f'<defs><radialGradient id="{i}" cx="{x}" cy="{y}" r="{r}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{col}" stop-opacity="{a:.2f}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs><rect x="-300" y="-300" width="1680" height="2520" fill="url(#{i})"/>')


def dapple(Cm, X0, X1, Z0, Z1, seed=1, col="#fff6d0", a=.22, n=30):
    """Солнечные пятна на земле под кронами (плоские эллипсы в перспективе)."""
    r = random.Random(seed); o = ""
    for _ in range(n):
        X = r.uniform(X0, X1); Z = r.uniform(Z0, Z1)
        if hasattr(Cm, "vis") and not Cm.vis(Z):
            continue
        x, y = Cm.p(X, 0, Z); k = Cm.k(Z); w = r.uniform(.25, .9) * k
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w * Cm.h / max(Z - getattr(Cm, "oz", 0), .5) * .9:.0f}" fill="{col}" opacity="{a * r.uniform(.5, 1):.2f}"/>'
    return o


# ---------------------------------------------------------------- воздух
def motes(t, n=40, seed=1, col="#fff6dc", a=.7, area=(0, 0, 1080, 1920), size=(1.5, 4.5), drift=(8, -14), par=(0, 0), glow=False, blink=False):
    """Пылинки, пыльца, светлячки: висят в воздухе, медленно плывут; par — сдвиг от движения камеры (ближние сильнее)."""
    r = random.Random(seed); x0, y0, x1, y1 = area; W, H = x1 - x0, y1 - y0; o = ""
    for _ in range(n):
        d = r.uniform(.3, 1.0); s = lerp(*size, d)
        x = x0 + (r.uniform(0, W) + drift[0] * t * d + 20 * math.sin(t * r.uniform(.3, .9) + r.uniform(0, 6)) + par[0] * d) % W
        y = y0 + (r.uniform(0, H) + drift[1] * t * d + 14 * math.cos(t * r.uniform(.3, .8) + r.uniform(0, 6)) + par[1] * d) % H
        op = a * d
        if blink:
            op *= max(0, math.sin(t * r.uniform(1.2, 2.4) + r.uniform(0, 6.3))) ** 2
        if op < .02:
            continue
        if glow:
            o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s * 5:.1f}" fill="{col}" opacity="{op * .18:.2f}"/>'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.1f}" fill="{col}" opacity="{op:.2f}"/>'
    return o


def leaves(t, n=10, seed=2, cols=("#d9a24a", "#c4793a", "#9fb46a", "#e6c25a"), area=(-60, -200, 1140, 1920), fall=120, size=(10, 22), par=(0, 0)):
    """Падающие листья: кружатся, раскачиваются, ближние крупнее и быстрее."""
    r = random.Random(seed); x0, y0, x1, y1 = area; W, H = x1 - x0, y1 - y0; o = ""
    for _ in range(n):
        d = r.uniform(.4, 1.0); s = lerp(*size, d); ph = r.uniform(0, 6.3)
        y = y0 + (r.uniform(0, H) + fall * d * t) % H
        x = x0 + (r.uniform(0, W) + 60 * math.sin(t * .9 + ph) * d + par[0] * d) % W
        rot = 40 * math.sin(t * 1.6 + ph) + r.uniform(0, 360); sq = .35 + .65 * abs(math.cos(t * 2.1 + ph))
        c = r.choice(cols)
        o += (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale(1 {sq:.2f})"><path d="M{-s:.1f} 0 Q0 {-s * .55:.1f} {s:.1f} 0 Q0 {s * .55:.1f} {-s:.1f} 0 Z" fill="{c}" opacity="{.6 + .4 * d:.2f}"/>'
              f'<line x1="{-s:.1f}" y1="0" x2="{s * .8:.1f}" y2="0" stroke="#00000022" stroke-width="1.2"/></g>')
    return o


def moths(t, x, y, n=6, seed=3, R=90, col="#fff4d8"):
    """Мотыльки вокруг фонаря."""
    r = random.Random(seed); o = ""
    for _ in range(n):
        w = r.uniform(1.5, 3.2); ph = r.uniform(0, 6.3); rr = R * r.uniform(.4, 1.1)
        mx = x + rr * math.cos(t * w + ph); my = y + rr * .6 * math.sin(t * w * 1.3 + ph)
        fl = abs(math.sin(t * 30 + ph))
        o += f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{2 + 3 * fl:.1f}" ry="2" fill="{col}" opacity=".75"/>'
    return o


# ---------------------------------------------------------------- передний план (размыт, едет быстрее фона)
def fg_bush(x, y, s, col="#3e5a3a", hi="#58784e", seed=4, sd=10):
    """Куст или ветка на самом переднем плане, не в фокусе."""
    r = random.Random(seed); o = ""
    for _ in range(14):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95); d = r.uniform(.2, 1.0)
        cx = x + math.cos(a) * 160 * s * d; cy = y + math.sin(a) * 120 * s * d; R = r.uniform(40, 80) * s
        o += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{R:.0f}" ry="{R * .8:.0f}" fill="{col}"/>'
    for _ in range(6):
        a = r.uniform(math.pi * 1.2, math.pi * 1.6)
        o += f'<ellipse cx="{x + math.cos(a) * 110 * s:.0f}" cy="{y + math.sin(a) * 90 * s:.0f}" rx="{38 * s:.0f}" ry="{28 * s:.0f}" fill="{hi}" opacity=".8"/>'
    return blur(o, sd)


def fg_grass(y, col="#4a6a40", hi="#6a8a56", seed=5, dx=0.0, sd=6, n=70, hmax=260):
    """Высокая трава у нижнего края кадра, размыта."""
    r = random.Random(seed); o = ""
    for _ in range(n):
        x = (r.uniform(-100, 1180) + dx) % 1380 - 150; h = r.uniform(.35, 1.0) * hmax; bend = r.uniform(-60, 60); w = r.uniform(8, 18)
        c = col if r.random() < .7 else hi
        o += f'<path d="M{x - w:.0f} {y + 40} Q{x + bend * .4:.0f} {y - h * .55:.0f} {x + bend:.0f} {y - h:.0f} Q{x + bend * .3 + w * .3:.0f} {y - h * .5:.0f} {x + w:.0f} {y + 40} Z" fill="{c}"/>'
    return blur(o, sd)


def fg_trunk(x, col="#3a2e26", w=150, sd=8, lean=0):
    """Ствол во весь рост кадра у самой камеры."""
    o = (f'<path d="M{x - w / 2:.0f} -100 L{x + w / 2:.0f} -100 L{x + w / 2 + 20 + lean:.0f} 2050 L{x - w / 2 - 20 + lean:.0f} 2050 Z" fill="{col}"/>'
         f'<path d="M{x + w * .12:.0f} -100 L{x + w / 2:.0f} -100 L{x + w / 2 + 20 + lean:.0f} 2050 L{x + w * .2 + lean:.0f} 2050 Z" fill="#000" opacity=".25"/>'
         f'<path d="M{x - w * .38:.0f} -100 L{x - w * .22:.0f} -100 L{x - w * .2 + lean:.0f} 2050 L{x - w * .4 + lean:.0f} 2050 Z" fill="#fff" opacity=".08"/>')
    return blur(o, sd)


def fg_frame_top(col="#2c3e2a", hi="#4a6440", seed=6, dx=0.0, sd=9, y=0):
    """Листва, свисающая сверху (как будто снимаем из-под дерева)."""
    r = random.Random(seed); o = ""
    for _ in range(26):
        x = (r.uniform(-120, 1200) + dx) % 1440 - 180; yy = y + r.uniform(-60, 130); R = r.uniform(50, 120)
        o += f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{R:.0f}" ry="{R * .75:.0f}" fill="{col if r.random() < .75 else hi}"/>'
    return blur(o, sd)


def depth_haze(y0, y1, col, a=.35):
    """Дымка у горизонта: полоса, плотная в середине."""
    i = _id("dh", col, y0, y1, a)
    return (f'<defs><linearGradient id="{i}" x1="0" y1="{y0}" x2="0" y2="{y1}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{col}" stop-opacity="{a:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="-300" y="{y0}" width="1680" height="{y1 - y0}" fill="url(#{i})"/>')


def birds(t, x, y, n=5, seed=7, col="#5a5a60", sc=1.0):
    """Птицы вдалеке: стайка летит по диагонали, машет крыльями."""
    r = random.Random(seed); o = ""
    for j in range(n):
        bx = x + 70 * t + r.uniform(-90, 90) * sc; by = y - 12 * t + r.uniform(-50, 50) * sc; f = math.sin(t * 9 + j) * 7 * sc; s = r.uniform(7, 12) * sc
        o += f'<path d="M{bx - s:.0f} {by - f:.0f} Q{bx - s * .4:.0f} {by - 3:.0f} {bx:.0f} {by:.0f} Q{bx + s * .4:.0f} {by - 3:.0f} {bx + s:.0f} {by - f:.0f}" stroke="{col}" stroke-width="{2.2 * sc:.1f}" fill="none" stroke-linecap="round"/>'
    return o
