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
    """Телефон в правой руке, вид спереди. Анатомия: ладонь за телефоном, снизу видна её пятка и запястье в рукаве;
    справа тыльная часть пальцев, четыре пальца загибаются через правый край, на экране только кончики;
    большой палец растёт из основания ладони снизу слева и лежит вдоль левого края. Все части одной кистью."""
    gs, gd, gr = uid("hs"), uid("hd"), uid("sl")
    defs = (lin(gs, [(0, SKIN), (.6, SKIN), (.6, "#c08a70"), (1, "#c08a70")], 1, 0, 0, 1) + lin(gd, [(0, "#c08a70"), (1, "#c08a70")], 0, 0, 1, 0)
            + lin(gr, [(0, sleeve), (.6, sleeve), (.6, "#8e2430"), (1, "#8e2430")], 1, 0, 0, 1))
    cid = uid("pc")
    out = f'<defs>{defs}</defs><g transform="translate({x} {y}) rotate({rot}) scale({s})">'
    # рукав и запястье
    out += f'<path d="M-10 700 C0 600 20 520 30 470 L230 470 C236 540 240 610 250 700 Z" fill="url(#{gr})"/>'
    out += (f'<path d="M30 470 l20 14 l18 -12 l22 16 l16 -10 l26 14 l20 -8 l26 12 l22 -6 L230 470" fill="{RED_D}"/>' if torn else
            f'<path d="M28 470 C90 486 160 488 232 474 L236 500 C160 514 90 512 26 496 Z" fill="{RED_D}" opacity=".8"/>')
    # кисть за телефоном: толстое основание ладони (возвышение большого пальца) выступает слева, внизу ладонь уходит под телефон к пальцам справа
    hand = ("M40 480 C-10 450 -120 420 -200 340 C-240 300 -236 220 -200 170 L-150 150 L-150 330 L170 330 "
            "L176 380 C190 420 196 450 200 480 Z")
    out += f'<path d="{hand}" fill="url(#{gd})"/>'
    out += f'<path d="M-150 160 C-200 180 -224 240 -210 300 C-196 350 -150 390 -90 410" fill="none" stroke="{SKIN_L}" stroke-width="10" opacity=".45" stroke-linecap="round"/>'
    # телефон
    out += (f'<rect x="-150" y="-310" width="320" height="640" rx="44" fill="#14141c"/><rect x="-150" y="-310" width="320" height="640" rx="44" fill="none" stroke="#6a6a7a" stroke-width="4"/>'
            f'<clipPath id="{cid}"><rect x="-132" y="-284" width="284" height="588" rx="30"/></clipPath><g clip-path="url(#{cid})"><g transform="translate(-132 -284) scale({284 / 300:.4f} {588 / 600:.4f})">{screen}</g></g>'
            f'<rect x="-36" y="-298" width="72" height="12" rx="6" fill="#262634"/><path d="M-120 -270 L-60 -270 L-150 120 Z" fill="#ffffff" opacity=".06"/>')
    # четыре пальца: каждый одной капсулой от тыльной стороны (справа) через край телефона, кончик на экране
    for i, (fy, tip) in enumerate(((-170, 128), (-80, 122), (10, 126), (100, 136))):
        fy += tremble * math.sin(i * 2.1)
        w_ = 62 - i * 4; kn = 232 - i * 4   # согнутый палец: кончик на экране, средняя фаланга выпирает за край телефона, костяшка справа
        out += (f'<path d="M{tip + w_ / 2} {fy - w_ / 2 + 4} L{kn - w_ * .4} {fy - w_ / 2} C{kn + w_ * .1} {fy - w_ / 2} {kn + w_ * .25} {fy - w_ * .1} {kn + w_ * .2} {fy + w_ * .15} '
                f'C{kn + w_ * .1} {fy + w_ / 2} {kn - w_ * .3} {fy + w_ / 2} {kn - w_ * .5} {fy + w_ / 2} L{tip + w_ / 2} {fy + w_ / 2 - 4} A{w_ / 2} {w_ / 2} 0 0 1 {tip + w_ / 2} {fy - w_ / 2 + 4} Z" '
                f'fill="{SKIN}" stroke="#a87060" stroke-width="2"/>'
                f'<path d="M172 {fy - w_ / 2 + 6} q-5 {w_ / 2 - 6} 0 {w_ - 12}" fill="none" stroke="#a87060" stroke-width="2.5" opacity=".6"/>'
                f'<path d="M{kn - w_ * .15} {fy - w_ * .3} q{w_ * .14} {w_ * .25} 0 {w_ * .55}" fill="none" stroke="#a87060" stroke-width="2.5" opacity=".5"/>')
        if nails:  # ноготь лежит на последней фаланге, внутри контура пальца
            out += f'<rect x="{tip + w_ * .22:.1f}" y="{fy - w_ * .26:.1f}" width="{w_ * .42:.1f}" height="{w_ * .52:.1f}" rx="{w_ * .2:.1f}" fill="#f2d2c0" opacity=".9"/>'
            out += f'<path d="M{tip + w_ * .7:.1f} {fy - w_ * .3:.1f} q4 {w_ * .3:.1f} 0 {w_ * .6:.1f}" fill="none" stroke="{SKIN_D}" stroke-width="2.5" opacity=".4"/>'
    # большой палец: растёт из толстого основания ладони слева и лежит поперёк экрана слева направо, кончик смотрит вправо-вверх
    thumb = ("M-196 300 C-180 250 -150 220 -110 200 C-70 180 -20 160 20 140 C44 128 66 136 66 158 C66 178 46 190 20 200 "
             "C-20 216 -70 240 -110 270 C-140 292 -160 320 -170 350 Z")
    out += f'<path d="{thumb}" fill="{SKIN}" stroke="#a87060" stroke-width="2"/>'
    out += f'<path d="M24 148 C36 144 50 148 52 158 C52 168 40 174 28 172 C22 166 20 154 24 148 Z" fill="#f2d2c0" opacity=".9"/>'
    out += f'<path d="M-60 196 q8 14 4 30" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".5"/><path d="M-170 300 q40 -50 120 -86" fill="none" stroke="{SKIN_L}" stroke-width="5" opacity=".5" stroke-linecap="round"/>'
    if dirt:
        rnd = random.Random(4)
        out += "".join(f'<ellipse cx="{rnd.uniform(-60, 250):.0f}" cy="{rnd.uniform(340, 460):.0f}" rx="{rnd.uniform(6, 20):.0f}" ry="{rnd.uniform(3, 8):.0f}" fill="#5a3e2e" opacity="{dirt * rnd.uniform(.2, .45):.2f}"/>' for _ in range(12))
        out += "".join(f'<ellipse cx="{rnd.uniform(180, 260):.0f}" cy="{rnd.uniform(-180, 140):.0f}" rx="{rnd.uniform(5, 14):.0f}" ry="{rnd.uniform(3, 7):.0f}" fill="#5a3e2e" opacity="{dirt * rnd.uniform(.2, .4):.2f}"/>' for _ in range(8))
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



# ---------- подробная листва джунглей ----------
def fern(x, y, L, rot=0.0, col=("#5a9a5a", "#2e5a3a"), n=18, droop=0.35):
    """Папоротник: изогнутый стебель, по обе стороны перья, каждое перо из мелких долек."""
    out = f'<g transform="translate({x} {y}) rotate({rot})">'
    P = [(L * u * 0.15 * math.sin(u * 2.4), -L * u + L * droop * u * u) for u in [k / 20 for k in range(21)]]
    out += f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in P)}" fill="none" stroke="{col[1]}" stroke-width="{L * .012:.1f}"/>'
    for k in range(2, 20):
        px, py = P[k]; qx, qy = P[k + 1]; dx, dy = qx - px, qy - py; nn = math.hypot(dx, dy) or 1; nx, ny = -dy / nn, dx / nn
        ln = L * 0.22 * math.sin(math.pi * k / 20) ** .8
        for sd in (-1, 1):
            ex, ey = px + nx * ln * sd + dx * 1.5, py + ny * ln * sd + ln * .25
            out += f'<path d="M{px:.1f} {py:.1f} L{ex:.1f} {ey:.1f}" stroke="{col[1]}" stroke-width="{max(1, L * .004):.1f}"/>'
            for j in range(1, 7):  # дольки пера
                u = j / 7; cx, cy = px + (ex - px) * u, py + (ey - py) * u; w_ = ln * .11 * (1 - u * .6)
                out += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w_:.1f}" ry="{w_ * .5:.1f}" transform="rotate({math.degrees(math.atan2(ey - py, ex - px)) + 70 * sd:.0f} {cx:.1f} {cy:.1f})" fill="{col[0] if (j + k) % 3 else col[1]}"/>'
    return out + '</g>'


def monstera(x, y, L, rot=0.0, col=("#3e7a4e", "#1e4a34"), seed=1):
    """Лист монстеры: сердцевидная пластина, глубокие разрезы до середины, дырочки вдоль жилки, жилки, черешок."""
    r = random.Random(seed); g = uid("ms")
    out = f'<defs>{lin(g, [(0, col[0]), (.62, col[0]), (.62, col[1]), (1, col[1])], 0, 0, 1, 1)}</defs><g transform="translate({x} {y}) rotate({rot})">'
    out += f'<path d="M0 0 C{L * .02} {L * .3} {L * .04} {L * .45} 0 {L * .55}" fill="none" stroke="{col[1]}" stroke-width="{L * .03:.1f}" transform="scale(1 -1)"/>'
    w = L * .55; top = -L * 1.0; base = -L * .45
    pts = []
    for i in range(41):
        a = math.pi * i / 40; px = w * math.sin(a) * (1 if i <= 20 else 1); py = base + (top - base) * (1 - math.cos(a)) / 2
        pts.append((px, py))
    right = [(px, py) for px, py in pts]; left = [(-px, py) for px, py in reversed(pts)]
    out += f'<path d="M0 {base} ' + " ".join(f"L{a:.1f} {b:.1f}" for a, b in right) + " " + " ".join(f"L{a:.1f} {b:.1f}" for a, b in left) + f' Z" fill="url(#{g})"/>'
    for k in range(1, 7):  # разрезы с обеих сторон
        u = k / 7; py = base + (top - base) * u
        for sd in (-1, 1):
            ex = sd * w * math.sin(math.pi * u) * 1.05
            out += f'<path d="M{ex:.1f} {py - L * .02:.1f} L{sd * w * .32:.1f} {py + L * .01:.1f} L{ex:.1f} {py + L * .04:.1f} Z" fill="{BGCOL[0]}"/>'
    for k in range(1, 6):  # дырочки
        u = k / 6; py = base + (top - base) * u
        for sd in (-1, 1):
            out += f'<ellipse cx="{sd * w * .2:.1f}" cy="{py:.1f}" rx="{L * .025:.1f}" ry="{L * .045:.1f}" fill="{BGCOL[0]}"/>'
    out += f'<path d="M0 {base} L0 {top * .98}" stroke="{col[0]}" stroke-width="{L * .012:.1f}" opacity=".8"/>'
    for k in range(1, 8):
        u = k / 8; py = base + (top - base) * u
        for sd in (-1, 1):
            out += f'<path d="M0 {py:.1f} Q{sd * w * .3:.1f} {py - L * .03:.1f} {sd * w * .7 * math.sin(math.pi * u):.1f} {py + L * .02:.1f}" fill="none" stroke="{col[0]}" stroke-width="{L * .006:.1f}" opacity=".7"/>'
    return out + '</g>'


BGCOL = ["#4e7a54"]  # цвет фона за разрезами монстеры (задаётся сценой)


def heart_vine(x0, y0, x1, y1, n=10, col=("#5a9a4a", "#2e5a2e"), seed=2):
    """Лиана с листьями-сердечками: изогнутый стебель, листья поочерёдно, каждый с жилкой."""
    r = random.Random(seed)
    mx = (x0 + x1) / 2 + r.uniform(-80, 80)
    out = f'<path d="M{x0} {y0} Q{mx:.0f} {(y0 + y1) / 2:.0f} {x1} {y1}" fill="none" stroke="#3a4a2a" stroke-width="7"/>'
    for k in range(1, n):
        u = k / n; px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1; py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * (y0 + y1) / 2 + u * u * y1
        sd = 1 if k % 2 else -1; sz = r.uniform(18, 30); ang = sd * r.uniform(30, 60)
        out += (f'<g transform="translate({px:.0f} {py:.0f}) rotate({ang:.0f})"><path d="M0 0 C{sz * .9:.0f} {-sz * .2:.0f} {sz * .8:.0f} {sz * 1.1:.0f} 0 {sz * 1.4:.0f} C{-sz * .8:.0f} {sz * 1.1:.0f} {-sz * .9:.0f} {-sz * .2:.0f} 0 0 Z" fill="{col[0] if k % 3 else col[1]}"/>'
                f'<path d="M0 2 L0 {sz * 1.3:.0f}" stroke="{col[1]}" stroke-width="2"/></g>')
    return out


def heliconia(x, y, h, col="#e04a2a"):
    """Геликония: стебель и зигзаг из красных «клювов» с жёлтыми кончиками."""
    out = f'<path d="M{x} {y} L{x + 6} {y - h}" stroke="#3a6a3a" stroke-width="8"/>'
    for k in range(6):
        yy = y - h + k * h * .1; sd = 1 if k % 2 else -1
        out += f'<path d="M{x + 3} {yy:.0f} L{x + sd * 60} {yy - 20:.0f} L{x + sd * 50} {yy + 10:.0f} Z" fill="{col}"/><path d="M{x + sd * 60} {yy - 20:.0f} l{-sd * 10} 6" stroke="#f2d24a" stroke-width="6"/>'
    return out


def grass(x, y, h, n=9, col=("#6a9a4a", "#3a6a3a"), seed=3):
    r = random.Random(seed); out = ""
    for i in range(n):
        a = r.uniform(-0.5, 0.5); hh = h * r.uniform(.6, 1); ex = x + math.sin(a) * hh; ey = y - math.cos(a) * hh
        out += f'<path d="M{x + r.uniform(-8, 8):.0f} {y} Q{x + math.sin(a) * hh * .3:.0f} {y - hh * .6:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="{col[i % 2]}" stroke-width="{r.uniform(3, 6):.1f}" stroke-linecap="round"/>'
    return out


def bush(x, y, w, h, cols=("#5a9a5a", "#3e7a4a", "#24503a"), seed=1, n=None, sun=1):
    """Большой куст из отдельных листочков: купол, каждый лист — заострённый овал с жилкой; сверху и со стороны
    солнца светлые, снизу и в глубине тёмные. Без контура."""
    r = random.Random(seed); n = n or int(w * h / 900) + 40
    out = f'<path d="M{x - w / 2:.0f} {y} C{x - w / 2:.0f} {y - h * .9:.0f} {x + w / 2:.0f} {y - h * .9:.0f} {x + w / 2:.0f} {y} Z" fill="{cols[2]}"/>'
    leaves = []
    for i in range(n):
        a = r.uniform(math.pi, 2 * math.pi); rr = math.sqrt(r.random())
        lx = x + math.cos(a) * w / 2 * rr; ly = y + math.sin(a) * h * rr * .95
        light = (-(ly - y) / h) * .6 + (sun * (lx - x) / w) * .4 + r.uniform(-.15, .15)
        leaves.append((ly, lx, light))
    leaves.sort(key=lambda q: -q[0] * 0 + q[2])  # тёмные (внутри) раньше, светлые поверх
    for ly, lx, light in leaves:
        c = cols[0] if light > .35 else cols[1] if light > .05 else cols[2]
        sz = r.uniform(.035, .06) * w; ang = r.uniform(0, 360)
        out += (f'<g transform="translate({lx:.1f} {ly:.1f}) rotate({ang:.0f})"><path d="M0 {-sz:.1f} C{sz * .55:.1f} {-sz * .4:.1f} {sz * .45:.1f} {sz * .5:.1f} 0 {sz:.1f} C{-sz * .45:.1f} {sz * .5:.1f} {-sz * .55:.1f} {-sz * .4:.1f} 0 {-sz:.1f} Z" fill="{c}"/>'
                f'<path d="M0 {-sz * .8:.1f} L0 {sz * .8:.1f}" stroke="{cols[2] if c != cols[2] else cols[1]}" stroke-width="{max(.6, sz * .06):.1f}" opacity=".6"/></g>')
    return out
