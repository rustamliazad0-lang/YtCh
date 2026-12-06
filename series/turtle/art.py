#!/usr/bin/env python3
"""Черепаха сбоку (как Кит у референса): огромный профиль, город на панцире, ласты гребут, вода по борту."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero"))
from person import person, sil, folk, HERO, RIM

LICH = "#6dff9a"
SH, SHD, SHL = "#5e6a5a", "#434c42", "#86947e"      # панцирь
SKN, SKND = "#6e7a66", "#4e5848"                    # кожа


def dome_y(x, W=700, H=380):
    k = max(0.0, 1 - (x / W) ** 2); return -H * k ** .62


def shell(t, W=700, H=380, seed=3, city=True, lights=0.0):
    o = ""
    pts = " ".join(f"{x:.0f},{dome_y(x, W, H):.0f}" for x in range(-W, W + 1, 20))
    o += f'<polygon points="{-W},30 {pts} {W},30" fill="{SH}"/>'
    o += f'<path d="M{-W} 10 Q0 70 {W} 10 L{W} 40 Q0 100 {-W} 40 Z" fill="{SHD}"/>'          # край панциря
    # щитки: ряды по поверхности купола, швы светятся лишайником
    seams = ""
    for row, (v0, v1, n) in enumerate(((0.0, .34, 11), (.34, .72, 7), (.72, 1.0, 4))):
        for k in range(n):
            u0 = -0.97 + 1.94 * k / n + (0.5 / n if row == 1 else 0); u1 = u0 + 1.94 / n
            if u1 > .99 or u0 < -.99:
                u0, u1 = max(u0, -.99), min(u1, .99)
            def P(u, v):
                x = u * W * (1 - .18 * v); return x, dome_y(x, W, H) * v + 20 * (1 - v)
            poly = [P(u0, v0), P(u1, v0), P(u1 - .02, v1), P(u0 + .02, v1)]
            cxp = sum(q[0] for q in poly) / 4; cyp = sum(q[1] for q in poly) / 4
            inner = " L".join(f"{cxp + (x - cxp) * .72:.0f} {cyp + (y - cyp) * .62:.0f}" for x, y in poly)
            o += f'<path d="M{inner} Z" fill="{SHL}" opacity="{.18 + .22 * (1 - abs((u0 + u1) / 2)) * (.6 + .4 * v1):.2f}"/>'
            seams += "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in poly) + " Z "
    o += f'<path d="{seams}" fill="none" stroke="{LICH}" stroke-width="10" opacity=".35" filter="url(#b6)"/>'
    o += f'<path d="{seams}" fill="none" stroke="{LICH}" stroke-width="3.5" opacity=".9"/>'
    o += f'<path d="M{-W} 20 ' + " ".join(f"L{x:.0f} {dome_y(x, W, H):.0f}" for x in range(-W, 1, 20)) + '" fill="none" stroke="#c8d8b8" stroke-width="5" opacity=".55"/>'   # кромка света слева
    g = f"shd{W}{seed}"
    o += (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="0"><stop offset=".35" stop-color="#1e2420" stop-opacity="0"/><stop offset="1" stop-color="#1e2420" stop-opacity=".45"/></linearGradient></defs>'
          f'<polygon points="{-W},30 {pts} {W},30" fill="url(#{g})"/>')
    if city:
        r = random.Random(seed)
        for k in range(46):   # дома на куполе по нормали
            x = r.uniform(-W * .82, W * .82); y = dome_y(x, W, H) + 2
            dy = (dome_y(x + 1, W, H) - dome_y(x - 1, W, H)) / 2; ang = math.degrees(math.atan(dy))
            w = r.uniform(18, 34); h = r.uniform(14, 34)
            col = r.choice(("#8a6a5a", "#7a5a4a", "#9a7a62", "#6a5048"))
            o += f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.1f})"><rect x="{-w / 2:.0f}" y="{-h:.0f}" width="{w:.0f}" height="{h + 6:.0f}" fill="{col}"/>'
            o += f'<path d="M{-w / 2 - 3:.0f} {-h:.0f} L0 {-h - 10:.0f} L{w / 2 + 3:.0f} {-h:.0f} Z" fill="#4a3430"/>'
            if lights > 0 and r.random() < .7:
                o += f'<rect x="-4" y="{-h + 5:.0f}" width="7" height="7" fill="#ffd27a" opacity="{lights:.2f}"/>'
            o += '</g>'
        # колокольня в центре
        o += f'<g transform="translate(-60 {dome_y(-60, W, H) + 4:.0f})"><rect x="-10" y="-120" width="20" height="124" fill="#4a3430"/><rect x="-26" y="-130" width="52" height="12" fill="#4a3430"/>'
        o += f'<path d="M-14 -116 C-14 -100 -8 -94 0 -94 C8 -94 14 -100 14 -116 Z" fill="#d8b050" transform="rotate({8 * math.sin(t * 3):.1f} 0 -128)"/></g>'
    return o


def flipper(x, y, ang, L=520, Wd=120, col=SKN):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.1f})"><path d="M0 -{Wd / 2:.0f} C{L * .4:.0f} -{Wd * .7:.0f} {L * .85:.0f} -{Wd * .2:.0f} {L:.0f} 10 '
            f'C{L * .7:.0f} {Wd * .25:.0f} {L * .3:.0f} {Wd * .55:.0f} 0 {Wd / 2:.0f} Z" fill="{col}"/>'
            f'<path d="M{L * .15:.0f} 0 L{L * .9:.0f} 6" stroke="{SKND}" stroke-width="6" opacity=".5"/></g>')


def head(x, y, t, s=1.0, blink=False, look=0.0):
    o = f'<g transform="translate({x:.0f} {y:.0f}) scale({s})">'
    o += f'<path d="M-260 60 C-160 10 -80 -40 0 -60 C80 -76 170 -60 210 -10 C236 22 220 64 180 76 C120 92 40 80 -40 92 C-120 104 -200 120 -260 130 Z" fill="{SKN}"/>'
    o += f'<path d="M-260 110 C-180 96 -100 88 -40 92 C40 80 120 92 180 76 C200 70 214 58 220 40 C212 80 160 104 80 110 C0 116 -140 124 -260 140 Z" fill="{SKND}"/>'
    for k in range(9):   # чешуйки на шее
        cx = -220 + k * 40; cy = 70 - k * 12
        o += f'<path d="M{cx} {cy} q20 -22 40 0" stroke="{SKND}" stroke-width="5" fill="none" opacity=".6"/>'
    o += f'<path d="M150 30 C176 40 206 40 222 34" stroke="#2a3026" stroke-width="7" fill="none"/>'           # рот-клюв
    o += f'<path d="M210 -8 C226 6 228 22 222 34 C214 20 206 8 196 0 Z" fill="#3e4636"/>'
    ey = -18
    o += f'<ellipse cx="110" cy="{ey}" rx="30" ry="{4 if blink else 22}" fill="#e8dc90"/>'
    if not blink:
        o += f'<circle cx="{116 + 6 * look:.0f}" cy="{ey}" r="12" fill="#1a1a12"/><circle cx="{120 + 6 * look:.0f}" cy="{ey - 5}" r="4" fill="#fff"/>'
    o += f'<path d="M76 {ey - 14} C100 {ey - 40} 130 {ey - 38} 146 {ey - 16}" fill="{SKN}" stroke="{SKND}" stroke-width="6"/>'
    o += f'<path d="M-250 66 C-160 14 -80 -36 0 -56 C70 -72 150 -62 196 -24" stroke="#c8d8b8" stroke-width="4" fill="none" opacity=".5"/>'
    return o + '</g>'


def turtle(t, x=540, y=900, s=1.0, dive=0.0, swim=1.0, city=True, lights=0.0, blink=False, extra=""):
    """Вся черепаха сбоку, ватерлиния по y (экранные координаты). dive 0..1: опускает и наклоняет носом вниз."""
    st = math.sin(t * 1.4 * swim)
    bob = 10 * math.sin(t * 1.4) * (1 - dive)
    rot = 8 * dive + 1.5 * math.sin(t * .7)
    o = f'<g transform="translate({x:.0f} {y + bob + 900 * dive * s:.0f}) scale({s}) rotate({rot:.1f})">'
    o += flipper(-560, 40, 160 + 18 * st, 420, 110, SKND)                 # задняя дальняя
    o += flipper(420, 60, 30 - 34 * st, 640, 150, SKND)                   # передняя дальняя
    o += head(820, -70 + 6 * math.sin(t * 1.4 + 1), t, 1.0, blink)
    o += f'<path d="M560 40 C640 30 700 0 740 -20 L780 60 C720 80 640 90 560 90 Z" fill="{SKN}"/>'
    o += shell(t, city=city, lights=lights) + extra
    o += flipper(-500, 60, 150 - 18 * st, 460, 120)                      # задняя ближняя
    o += flipper(360, 70, 40 + 34 * st, 700, 160)                        # передняя ближняя
    return o + '</g>'


def sea(hy, t, col1="#e0583a", col2="#3a0c18", sky=("#2e2438", "#8a5058", "#f09a6a")):
    o = (f'<defs><linearGradient id="sk{hy}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset=".6" stop-color="{sky[1]}"/><stop offset="1" stop-color="{sky[2]}"/></linearGradient>'
         f'<linearGradient id="oc{hy}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col1}"/><stop offset=".25" stop-color="#a62a2a"/><stop offset="1" stop-color="{col2}"/></linearGradient></defs>'
         f'<rect x="-1080" width="3240" height="{hy}" fill="url(#sk{hy})"/><rect x="-1080" y="{hy}" width="3240" height="{1920 - hy}" fill="url(#oc{hy})"/>')
    return o + waves(hy, t)


def waves(hy, t, n=30, seed=4):
    r = random.Random(seed); o = ""
    for k in range(n):
        tt = (k / n) ** 2; y = hy + 6 + tt * (1920 - hy) * .8; sp = 15 + 70 * tt
        x = (r.uniform(-300, 1200) - t * sp) % 1500 - 300
        o += f'<path d="M{x:.0f} {y:.0f} q{60 * (1 + 2 * tt):.0f} {-4 - 10 * tt:.0f} {150 * (1 + 2 * tt):.0f} 0" stroke="#ffc0a0" stroke-width="{1.5 + 4 * tt:.1f}" fill="none" opacity="{.5 - .2 * tt:.2f}"/>'
    return o


def water_over(y, t, op=.62, col="#a62a2a"):
    """Полупрозрачная вода поверх подводной части (рисовать после черепахи)."""
    pts = " ".join(f"{x},{y + 8 * math.sin(x / 90 + t * 2):.0f}" for x in range(-40, 1141, 40))
    return (f'<polygon points="-1080,1960 -1080,{y} {pts} 2160,{y} 2160,1960" fill="{col}" opacity="{op}"/>'
            f'<polyline points="{pts}" fill="none" stroke="#ffd0b0" stroke-width="5" opacity=".7"/>')
