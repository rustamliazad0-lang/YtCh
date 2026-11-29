#!/usr/bin/env python3
"""Элементы высокого качества для острова в манере референса: рука, телефон, пальма, тропические листья,
облака, море с волнами в перспективе, песок и камень с текстурой, частицы. Без чёрного контура: форма
строится градиентом, светлой кромкой со стороны света и мягкой тенью."""
import math, random
from ref_style import uid, lin, rad, blur, SKIN_L, SKIN, SKIN_D, RED, RED_L, RED_D, FONT


def tex(id_, base_freq=0.9, octaves=3, seed=3, op=0.35, col=(0, 0, 0)):
    """Текстура (зерно/пористость) внутри формы: накладывается фильтром на саму фигуру."""
    r, g, b = col
    return (f'<filter id="{id_}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{base_freq}" numOctaves="{octaves}" seed="{seed}" result="n"/>'
            f'<feColorMatrix in="n" values="0 0 0 0 {r}  0 0 0 0 {g}  0 0 0 0 {b}  0 0 0 {op * 3:.2f} {-op:.2f}" result="t"/>'
            f'<feComposite in="t" in2="SourceAlpha" operator="in" result="tc"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="tc"/></feMerge></filter>')


# ---------- рука, держащая телефон (вид спереди, ладонь за телефоном) ----------
def hand_phone(x, y, s=1.0, rot=0.0, screen="", dirt=0.0, sleeve=RED, torn=False, nails=True, tremble=0.0):
    """Телефон в правой руке: четыре пальца обхватывают правый край, большой палец лежит на левом крае экрана,
    ладонь видна снизу, запястье уходит в рукав. Возвращает svg (в нём сам телефон)."""
    gs, gd, gr = uid("hs"), uid("hd"), uid("sl")
    defs = (lin(gs, [(0, SKIN_L), (.55, SKIN), (1, SKIN_D)], 1, 0, 0, 1) + lin(gd, [(0, SKIN), (1, SKIN_D)], 0, 0, 1, 0)
            + lin(gr, [(0, RED_L), (.5, sleeve), (1, RED_D)], 1, 0, 0, 1))
    cid = uid("pc")
    t = f'translate({x} {y}) rotate({rot}) scale({s})'
    out = f'<defs>{defs}</defs><g transform="{t}">'
    # рукав и запястье
    out += (f'<path d="M-40 640 C-30 520 -10 430 10 380 L200 400 C190 470 186 560 200 660 Z" fill="url(#{gr})"/>'
            + (f'<path d="M10 380 l20 16 l18 -12 l22 18 l16 -10 l26 14 l20 -8 l26 12 l22 -6 L200 400" fill="{RED_D}"/>' if torn else
               f'<path d="M6 384 C70 398 130 404 202 402 L200 430 C130 432 70 426 4 410 Z" fill="{RED_D}" opacity=".8"/>'))
    out += f'<path d="M30 400 C26 340 40 290 70 250 L210 250 C220 300 214 350 200 400 Z" fill="url(#{gs})"/>'
    # ладонь за телефоном (видна снизу и справа)
    out += f'<path d="M20 300 C-10 250 -20 180 0 120 L230 110 C260 170 250 260 210 320 Z" fill="url(#{gd})"/>'
    out += f'<path d="M150 -200 C200 -210 250 -170 258 -100 C268 0 262 140 240 300 L150 320 Z" fill="url(#{gd})"/>'
    # телефон
    out += (f'<rect x="-150" y="-310" width="320" height="640" rx="44" fill="#14141c"/><rect x="-150" y="-310" width="320" height="640" rx="44" fill="none" stroke="#6a6a7a" stroke-width="4"/>'
            f'<clipPath id="{cid}"><rect x="-132" y="-284" width="284" height="588" rx="30"/></clipPath><g clip-path="url(#{cid})"><g transform="translate(-132 -284) scale({284 / 300:.4f} {588 / 600:.4f})">{screen}</g></g>'
            f'<rect x="-36" y="-298" width="72" height="12" rx="6" fill="#262634"/>'
            f'<path d="M-120 -270 L-60 -270 L-150 120 Z" fill="#ffffff" opacity=".06"/>')
    # четыре пальца обхватывают правый край телефона: видны кончики на экране сбоку и фаланги снаружи
    for i in range(4):
        fy = -150 + i * 92 + (tremble * math.sin(i * 2.1))
        ln = 46 - abs(i - 1.2) * 6
        out += (f'<path d="M168 {fy - 34} C220 {fy - 40} 262 {fy - 14} 258 {fy + 20} C254 {fy + 50} 214 {fy + 56} 168 {fy + 48} Z" fill="url(#{gs})"/>'
                f'<path d="M232 {fy - 30} q18 6 22 30" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".4"/>'
                f'<path d="M168 {fy - 26} C150 {fy - 24} {170 - ln} {fy - 18} {176 - ln} {fy} C{172 - ln} {fy + 20} 150 {fy + 34} 168 {fy + 40} Z" fill="url(#{gd})"/>'
                f'<path d="M206 {fy - 26} q14 22 0 54" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".45"/>')
        if nails:
            out += f'<ellipse cx="{180 - ln}" cy="{fy + 4}" rx="10" ry="13" fill="#f2d4c0" opacity=".85"/>'
    # большой палец: от основания ладони снизу слева, лежит на нижнем левом крае экрана
    out += (f'<path d="M60 250 C10 240 -60 200 -110 150 C-140 120 -138 86 -110 80 C-84 76 -60 104 -30 130 C0 156 30 180 70 200 Z" fill="url(#{gs})"/>'
            f'<path d="M-118 96 C-120 84 -104 78 -94 86 C-90 96 -100 108 -112 106 Z" fill="#f2d4c0" opacity=".9"/>'
            f'<path d="M-70 120 q14 6 20 20" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".5"/>'
            f'<path d="M-40 168 q40 26 100 34" fill="none" stroke="{SKIN_L}" stroke-width="5" opacity=".5" stroke-linecap="round"/>')
    if dirt:
        rnd = random.Random(4)
        out += "".join(f'<ellipse cx="{rnd.uniform(-80, 220):.0f}" cy="{rnd.uniform(60, 380):.0f}" rx="{rnd.uniform(6, 22):.0f}" ry="{rnd.uniform(3, 9):.0f}" fill="#5a3e2e" opacity="{dirt * rnd.uniform(.2, .45):.2f}"/>' for _ in range(16))
        out += f'<path d="M180 -60 l6 30 M190 40 l4 26" stroke="#4a2e24" stroke-width="5" opacity="{dirt * .6:.2f}" stroke-linecap="round"/>'
    return out + '</g>'


# ---------- пальма с перьями листьев ----------
def palm(x, y, h, lean=60, light="#4a7a54", dark="#1e3a34", trunk=("#8a6a54", "#3e2e34"), sway=0.0, fronds=9, seed=1, sil=False):
    r = random.Random(seed); g = uid("pt")
    tx, ty = x + lean, y - h
    out = f'<defs>{lin(g, [(0, trunk[0]), (1, trunk[1])], 1, 0, 0, 0)}</defs>'
    if sil:
        light = dark; trunk = (dark, dark)
    # ствол сужается, кольца
    pts = [(x + lean * (k / 10) ** 1.7, y - h * k / 10) for k in range(11)]
    wb, wt = h * 0.06, h * 0.035
    L_ = [(px - (wb + (wt - wb) * k / 10) / 2, py) for k, (px, py) in enumerate(pts)]
    R_ = [(px + (wb + (wt - wb) * k / 10) / 2, py) for k, (px, py) in enumerate(pts)]
    out += f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in L_ + R_[::-1])} Z" fill="{trunk[1] if sil else "url(#" + g + ")"}"/>'
    if not sil:
        for k in range(1, 10):
            px, py = pts[k]; w_ = (wb + (wt - wb) * k / 10)
            out += f'<path d="M{px - w_ / 2:.1f} {py:.1f} q{w_ / 2:.1f} {w_ * .25:.1f} {w_:.1f} 0" fill="none" stroke="{trunk[1]}" stroke-width="{max(1, h * .006):.1f}" opacity=".6"/>'
    # листья: центральная жилка дугой, перья по обе стороны
    for i in range(fronds):
        a = math.radians(-180 + i * (180 / (fronds - 1)) + r.uniform(-10, 10) + sway * 8 * math.sin(i))
        L = h * r.uniform(0.38, 0.5); droop = r.uniform(.45, .8)
        P = []
        for k in range(13):
            u = k / 12
            P.append((tx + L * u * math.cos(a), ty + L * u * math.sin(a) * 0.6 + L * droop * u * u))
        col = dark if sil else (light if i % 3 else dark)
        out += f'<path d="M{" L".join(f"{a_:.1f} {b_:.1f}" for a_, b_ in P)}" fill="none" stroke="{dark}" stroke-width="{max(1.5, h * .008):.1f}"/>'
        for k in [x_ / 2 for x_ in range(3, 24)]:
            k0 = int(k); fr_ = k - k0
            px = P[k0][0] + (P[min(k0 + 1, 12)][0] - P[k0][0]) * fr_; py = P[k0][1] + (P[min(k0 + 1, 12)][1] - P[k0][1]) * fr_
            qx, qy = P[min(k0 + 1, 12)]
            dx, dy = qx - px, qy - py; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n, dx / n
            ln = L * 0.2 * math.sin(math.pi * k / 12) + L * 0.03
            for sd in (-1, 1):
                ex, ey = px + nx * ln * sd + dx * 0.6, py + ny * ln * sd + ln * 0.55
                out += f'<path d="M{px:.1f} {py:.1f} Q{(px + ex) / 2 + nx * sd * ln * .1:.1f} {(py + ey) / 2 - ln * .15:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{col}" stroke-width="{max(2, ln * .17):.1f}" stroke-linecap="round"/>'
    if not sil:
        for i in range(3):
            out += f'<circle cx="{tx + (i - 1) * h * .03:.1f}" cy="{ty + h * .03:.1f}" r="{h * .022:.1f}" fill="#5a4030"/>'
    return out


def big_leaf(x, y, L, rot=0.0, col=("#4a8a5a", "#1e4a3a"), kind="banana", split=True):
    """Банановый/монстеровый лист: изогнутая пластина, средняя жилка, боковые жилки, рваные надрезы."""
    g = uid("lf")
    out = f'<defs>{lin(g, [(0, col[0]), (1, col[1])], 0, 0, 1, 1)}</defs><g transform="translate({x} {y}) rotate({rot})">'
    w = L * (0.32 if kind == "banana" else 0.5)
    d = f"M0 0 C{w} {-L * .1} {w * 1.1} {-L * .6} {w * .2} {-L} C{-w * .9} {-L * .6} {-w} {-L * .1} 0 0 Z"
    out += f'<path d="{d}" fill="url(#{g})"/>'
    out += f'<path d="M0 0 C{w * .1} {-L * .4} {w * .1} {-L * .7} {w * .2} {-L}" fill="none" stroke="{col[0]}" stroke-width="{L * .012:.1f}" opacity=".8"/>'
    for k in range(1, 9):
        u = k / 9; cx, cy = w * .12 * u, -L * u
        for sd in (-1, 1):
            out += f'<path d="M{cx:.1f} {cy:.1f} Q{cx + sd * w * .5:.1f} {cy + L * .02:.1f} {cx + sd * w * .85 * math.sin(math.pi * u) ** .7:.1f} {cy + L * .08:.1f}" fill="none" stroke="{col[0]}" stroke-width="{L * .005:.1f}" opacity=".55"/>'
    if split:
        rnd = random.Random(int(L))
        for k in range(3):
            u = rnd.uniform(.25, .8); sd = rnd.choice([-1, 1]); cy = -L * u; ex = sd * w * .9 * math.sin(math.pi * u) ** .7
            out += f'<path d="M{ex:.1f} {cy + L * .06:.1f} L{ex * .4:.1f} {cy:.1f} L{ex:.1f} {cy + L * .03:.1f} Z" fill="#000" opacity=".0"/>'
            out += f'<path d="M{ex * 1.02:.1f} {cy + L * .07:.1f} L{ex * .35:.1f} {cy + L * .005:.1f}" stroke="{col[1]}" stroke-width="{L * .01:.1f}" opacity=".7"/>'
    return out + '</g>'


def cloud(x, y, s=1.0, top="#fff4e0", bot="#c88a8a", op=1.0, seed=1):
    """Кучевое облако: шапка из кругов светлая сверху, плоское дно темнее, светлая кромка."""
    g = uid("cl"); r = random.Random(seed)
    out = f'<defs>{lin(g, [(0, top), (1, bot)])}</defs><g opacity="{op}">'
    blobs = [(r.uniform(-1.6, 1.6), r.uniform(-.5, .2), r.uniform(.5, 1.0)) for _ in range(9)] + [(0, -.6, 1.1)]
    path = ""
    for bx, by, br in blobs:
        out += f'<circle cx="{x + bx * 100 * s:.0f}" cy="{y + by * 100 * s:.0f}" r="{br * 70 * s:.0f}" fill="url(#{g})"/>'
    out += f'<ellipse cx="{x:.0f}" cy="{y + 30 * s:.0f}" rx="{190 * s:.0f}" ry="{26 * s:.0f}" fill="{bot}" opacity=".85"/>'
    return out + '</g>'


def sea(y0, y1, sun_x, cols=("#f4c890", "#a8708a", "#3a3468"), glitter=True, t=0.0, seed=2):
    """Море от горизонта y0 до кромки y1: полосы волн сгущаются к горизонту (перспектива), дорожка бликов к солнцу."""
    g = uid("se"); r = random.Random(seed)
    out = f'<defs>{lin(g, [(0, cols[0]), (.25, cols[1]), (1, cols[2])])}</defs><rect y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{g})"/>'
    n = 26
    for k in range(n):
        u = (k / n) ** 2.2; y = y0 + (y1 - y0) * u
        th = 1 + 6 * u
        for j in range(int(4 + 10 * (1 - u))):
            x = r.uniform(-50, 1100); w = r.uniform(60, 220) * (0.3 + u)
            out += f'<path d="M{x:.0f} {y:.1f} q{w / 2:.0f} {-th:.1f} {w:.0f} 0" fill="none" stroke="#fff2dc" stroke-width="{max(1, th * .5):.1f}" opacity="{.12 + .15 * u:.2f}"/>'
    if glitter:
        for k in range(40):
            u = (k / 40) ** 1.6; y = y0 + 4 + (y1 - y0) * u; w = 20 + 200 * u
            out += f'<rect x="{sun_x - w / 2 + r.uniform(-30, 30) * (0.3 + u):.0f}" y="{y:.1f}" width="{w * r.uniform(.2, .8):.0f}" height="{1 + 4 * u:.1f}" rx="2" fill="#fff6e0" opacity="{.85 - .5 * u:.2f}"/>'
    return out


def surf(y, t=0.0, seed=3):
    """Пена прибоя: несколько волнистых белых линий у кромки."""
    r = random.Random(seed); out = ""
    for k in range(3):
        yy = y + k * 18 + 6 * math.sin(t + k)
        d = f"M-20 {yy:.0f} " + " ".join(f"Q{x + 45:.0f} {yy - 10 + r.uniform(-4, 4):.0f} {x + 90:.0f} {yy + r.uniform(-3, 3):.0f}" for x in range(-20, 1100, 90))
        out += f'<path d="{d}" fill="none" stroke="#fff6ea" stroke-width="{6 - k * 1.5}" opacity="{.8 - k * .25:.2f}" stroke-linecap="round"/>'
    return out


def sand(y0, y1=1920, cols=("#e8b88a", "#a0705a", "#4a3456"), ripples=True, seed=4):
    """Песок: градиент к переднему плану, рябь линиями в перспективе (чаще у горизонта), зерно фильтром."""
    g, f = uid("sa"), uid("st")
    out = f'<defs>{lin(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])])}{tex(f, 1.2, 2, seed, .25, (.25, .15, .1))}</defs>'
    out += f'<rect y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{g})" filter="url(#{f})"/>'
    if ripples:
        r = random.Random(seed)
        for k in range(30):
            u = (k / 30) ** 1.8; y = y0 + 10 + (y1 - y0) * u
            for j in range(3):
                x = r.uniform(-100, 900); w = r.uniform(200, 500) * (0.4 + u)
                out += f'<path d="M{x:.0f} {y:.0f} q{w / 2:.0f} {-3 - 6 * u:.1f} {w:.0f} 0" fill="none" stroke="#fff0dc" stroke-width="{1 + 2 * u:.1f}" opacity="{.12 + .1 * u:.2f}"/>'
    return out


def footprints(pts, s=1.0, col="#6a4a40", op=.55):
    """Отпечатки босых ступней: пятка и подушечка, пять пальцев."""
    out = ""
    for i, (x, y, sc, ang) in enumerate(pts):
        k = s * sc
        out += (f'<g transform="translate({x} {y}) rotate({ang}) scale({k:.3f} {k * .45:.3f})" opacity="{op}"><ellipse cx="0" cy="40" rx="20" ry="26" fill="{col}"/>'
                f'<path d="M-24 6 C-30 -30 -14 -60 6 -60 C24 -58 30 -30 22 6 Z" fill="{col}"/>'
                + "".join(f'<ellipse cx="{-18 + j * 9}" cy="{-74 + abs(j - 1) * 3}" rx="{6 - j * .6:.1f}" ry="{7 - j * .6:.1f}" fill="{col}"/>' for j in range(5)) + '</g>')
    return out


def sparks(cx, cy, n=30, t=0.0, seed=5, col="#ffd080"):
    r = random.Random(seed); out = ""
    for i in range(n):
        ph = (t * r.uniform(.3, .8) + r.random()) % 1
        x = cx + r.uniform(-60, 60) + 30 * math.sin(ph * 6 + i); y = cy - ph * r.uniform(200, 500)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(1.5, 4):.1f}" fill="{col}" opacity="{(1 - ph) * .9:.2f}"/>'
    return out
