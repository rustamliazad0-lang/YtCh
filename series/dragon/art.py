#!/usr/bin/env python3
"""Дракон сбоку, потолок из перьев в перспективе, улица города в перспективе."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero"))
from frames import feather

AM1, AM2, AM3 = "#ffd596", "#f0a04a", "#c8602a"


def ceiling(t, vy=700, seam_x=540, seed=2, glow=1.0, gap=10):
    """Свод из перьев над улицей: ряды перьев сходятся к точке схода, по центру шов со светом."""
    r = random.Random(seed); o = ""
    g = f"cg{vy}"
    o += (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b85a24"/><stop offset="1" stop-color="#ffc878"/></linearGradient></defs>'
          f'<rect width="1080" height="{vy + 40}" fill="url(#{g})"/>')
    for j in range(8, -1, -1):   # от дальних к ближним
        z = 1.0 / (1 + j * .55); y = vy - (vy + 160) * z; sc = z * 1.3
        step = 170 * sc; x = -step + (j % 2) * step / 2
        while x < 1080 + step:
            side = -1 if x < seam_x else 1
            rot = side * (70 - 30 * z) + r.uniform(-4, 4)
            o += feather(x, y, 360 * sc, 200 * sc, rot, op=min(.95, .45 + .5 * z), rim=False)
            x += step
    sg = f"sg{vy}"
    o += (f'<defs><linearGradient id="{sg}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity="{.95 * glow:.2f}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
          f'<path d="M{seam_x - 160} -20 L{seam_x + 160} -20 L{seam_x + 30} {vy} L{seam_x - 30} {vy} Z" fill="url(#{sg})"/>'
          f'<path d="M{seam_x - gap} -20 L{seam_x + gap} -20 L{seam_x + 2} {vy} L{seam_x - 2} {vy} Z" fill="#fff" opacity="{glow:.2f}"/>')
    o += f'<rect width="1080" height="{vy + 40}" fill="#ffd27a" opacity="{.08 + .06 * math.sin(t * 1.3):.2f}"/>'
    return o


def street(vx=540, vy=820, seed=5, night=False, depth=7):
    """Улица в перспективе: фасады слева и справа уходят к точке схода, мостовая."""
    r = random.Random(seed); o = ""
    ground = "#3a1e26" if not night else "#1e1018"
    o += f'<rect y="{vy - 2}" width="1080" height="{1962 - vy}" fill="{ground}"/>'
    for k in range(14):   # швы мостовой
        z = (k + 1) / 14; y = vy + (1960 - vy) * z ** 2.2
        xl = vx - 40 + (-200 - vx + 40) * z ** 2.2; xr = vx + 40 + (1280 - vx - 40) * z ** 2.2
        o += f'<line x1="{xl:.0f}" y1="{y:.0f}" x2="{xr:.0f}" y2="{y:.0f}" stroke="#2a121a" stroke-width="{1 + 4 * z:.1f}" opacity=".7"/>'
    for side in (-1, 1):
        for k in range(depth, -1, -1):
            z0 = (k + 1) / (depth + 1); z1 = k / (depth + 1)
            def X(z):
                return vx + side * (40 + 700 * z ** 1.6)
            def Y(z, h):
                return vy - h * z ** 1.6
            x0, x1 = X(z0), X(z1)
            h = r.uniform(900, 1500); base0 = vy + (1960 - vy) * z0 ** 2.2 * .9; base1 = vy + (1960 - vy) * z1 ** 2.2 * .9
            top0 = Y(z0, h); top1 = Y(z1, h)
            col = r.choice(("#7a4a3e", "#6a3a34", "#8a5444", "#5e3430")) if not night else r.choice(("#3a2030", "#2e1a28", "#44263a"))
            o += f'<path d="M{x0:.0f} {base0:.0f} L{x0:.0f} {top0:.0f} L{x1:.0f} {top1:.0f} L{x1:.0f} {base1:.0f} Z" fill="{col}"/>'
            o += f'<line x1="{x0:.0f}" y1="{base0:.0f}" x2="{x0:.0f}" y2="{top0:.0f}" stroke="#2a121a" stroke-width="{2 + 4 * z0:.1f}" opacity=".6"/>'
            for m in range(3):   # окна
                for n in range(2):
                    fa, fb = .2 + n * .4, .4 + n * .4
                    wy0 = .35 + m * .18; wy1 = wy0 + .1
                    pts = []
                    for fx, fy in ((fa, wy0), (fb, wy0), (fb, wy1), (fa, wy1)):
                        xx = x0 + (x1 - x0) * fx; yb = base0 + (base1 - base0) * fx; yt = top0 + (top1 - top0) * fx
                        pts.append(f"{xx:.0f},{yb + (yt - yb) * (1 - fy) * .0 + (yt - yb) * fy:.0f}")
                    lit = r.random() < (.6 if not night else .4)
                    o += f'<polygon points="{" ".join(pts)}" fill="{"#ffcf7a" if lit else "#2a121a"}" opacity="{.9 if lit else .6}"/>'
    return o


def dragon_side(t, x=540, y=1100, s=1.0, wing=1.0, eye=1.0, breathe=True):
    """Дракон лежит вдоль долины, крыло куполом над городом. (x, y) — земля под грудью."""
    b = 6 * math.sin(t * .5) if breathe else 0
    o = f'<g transform="translate({x:.0f} {y:.0f}) scale({s})">'
    # дальнее крыло (тень)
    # тело-гора
    o += f'<path d="M-1400 40 C-1300 -300 -900 -520 -500 -560 C-200 -580 60 -460 140 -260 C200 -120 220 -20 240 40 Z" fill="#6a2e22"/>'
    o += f'<path d="M-1400 40 C-1300 -300 -900 -520 -500 -560 C-260 -576 -60 -500 40 -380" stroke="#ffb070" stroke-width="10" fill="none" opacity=".6"/>'
    for k in range(10):   # гребень
        xx = -1150 + k * 120; yy = -330 - 230 * math.sin(math.pi * (k + 1) / 11)
        o += f'<path d="M{xx - 34} {yy + 20:.0f} L{xx} {yy - 70:.0f} L{xx + 34} {yy + 20:.0f} Z" fill="#4a1e18"/>'
    # шея и голова лежат на земле справа
    o += '<g transform="translate(180 50) scale(1.8) translate(-180 -50)">'
    o += f'<path d="M80 -300 C260 -260 380 -120 520 -60 C620 -20 760 -30 860 -10 L870 50 L180 50 Z" fill="#7a3424"/>'
    o += f'<path d="M820 -70 C900 -110 1040 -100 1120 -40 C1160 -10 1150 40 1100 50 L820 50 Z" fill="#7a3424"/>'
    o += f'<path d="M1000 -96 L1060 -160 L1050 -90 Z" fill="#4a1e18"/><path d="M1060 20 L1140 26" stroke="#3a140e" stroke-width="8"/>'
    o += f'<ellipse cx="1010" cy="-50" rx="26" ry="{max(2, 16 * eye):.0f}" fill="#ffcf4a"/><ellipse cx="1014" cy="-50" rx="6" ry="{max(1, 14 * eye):.0f}" fill="#1a0a06"/></g>'
    # ближнее крыло: высокий купол из перьев над долиной
    lift = 40 * wing + b
    def A(u, off=0.0):   # точка на дуге крыла, u 0..1 от плеча к концу
        x_ = -200 + 2900 * u; y_ = -420 - (1500 + lift) * max(0.0, math.sin(math.pi * u)) ** .75 + off
        return x_, y_
    top = " ".join(f"{A(k / 40)[0]:.0f},{A(k / 40)[1]:.0f}" for k in range(41))
    bot = " ".join(f"{A(k / 40, 260 + 420 * math.sin(math.pi * k / 40))[0]:.0f},{A(k / 40, 260 + 420 * math.sin(math.pi * k / 40))[1]:.0f}" for k in range(40, -1, -1))
    o += f'<polygon points="{top} 2700,60 -200,60" fill="#5a2418" opacity=".45"/>'   # сумрак под крылом
    o += f'<polygon points="{top} {bot}" fill="#c8602a"/>'
    for row in range(5):
        for k in range(26):
            u = (k + .5 * (row % 2)) / 26
            px, py = A(u, 40 + row * 110 * (.4 + .6 * math.sin(math.pi * u)))
            ang = math.degrees(math.atan2(A(u + .01)[1] - A(u - .01)[1], A(u + .01)[0] - A(u - .01)[0]))
            o += feather(px, py, 300, 150, ang - 90 + 18, op=.92 - row * .06, c1=AM1 if row < 2 else "#ffbe6a", rim=row == 0)
    o += f'<polyline points="{top}" fill="none" stroke="#7a3424" stroke-width="26"/>'
    o += f'<polyline points="{top}" fill="none" stroke="#ffd596" stroke-width="6" opacity=".7"/>'
    return o + '</g>'
