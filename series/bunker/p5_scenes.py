#!/usr/bin/env python3
"""Бункер 5: сцены. Каждая f(t, b, u) -> (svg, крен, зум). Рисунки (велосипед, насыпь, пожарная часть) из p5_frames.py."""
import math, random
import illus as I, char as C
import a_illus as AI
import p5core as P
from p5core import look, hand, lerp, ss, chunk_i, inner_svg, esc, pop, K, M, FONT, BEAT, TL
import p4_scenes as S
import p5_frames as F

RIM = S.RIM_OUT
PILL, CARD = AI.pill, AI.card
NIGHT = '<rect width="1080" height="1920" fill="#06101e" opacity=".42"/>'


def eased(b, t, k0, k1=None):
    cs = b[4]; k1 = k0 if k1 is None else k1; t0 = cs[min(k0, len(cs) - 1)][0]; t1 = cs[min(k1, len(cs) - 1)][1]
    return max(0.0, min(1.0, (t - t0) / max(0.01, t1 - t0)))


def put(pic, svg, X, Z, Y=0.0, flip=False, dz=0.0):
    return AI.put(pic, svg, X, Z, Y, flip, dz)


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


SPEED = 4.17   # 15 км/ч, м/с
WHEEL_R = 194 * M


def pedal(x):
    return x / WHEEL_R          # колёса и педали крутятся по пройденному пути: не скользят


# ---------- 1. крючок: едет по насыпи, камера ведёт ----------
def s_hook(t, b, u):
    x = 10.0 + SPEED * 0.55 * (t - b[1])
    c = hand(I.Cam(x + 0.6 - 0.8 * u, 0.6, -6.6 + 0.5 * u, 0.0, 0.13, 1050, 540, 1050), t, 0.5)
    pic = I.wasteland(c, t, clear=((x, -12.0, 4.0),), gres=0.5)
    F.embankment(pic)
    put(pic, F.rider(pedal(x)), x, -14.0, Y=1.6)
    return S.out_svg(pic, t, 240), 0.0, 1.0


# ---------- 2. не спит: сидит на лавке в темноте, у стола рация ----------
def s_nosleep(t, b, u):
    c = hand(I.Cam(lerp(-0.6, -0.9, ss(u)), 1.2, lerp(0.6, -0.4, ss(u)), -0.25, -0.02, 820, 540, 960), t, 0.4)
    p = I.bunker(c, dim=True, lived=True)
    blink = AI.blink(t, 3)
    put(p, C.person("hero", view="front", sit=True, face="tired", blink=blink, rim="#6a90c0"), -1.5, -3.5)
    sv = p.svg(sky="#0a0a10", particles=("dust", 25), vignette=0.85, grain=0)
    return add(sv, NIGHT), 0.0, 1.0


# ---------- 3. Макс идёт к рации, шипение, «Рано» ----------
def s_max(t, b, u):
    k = chunk_i(t, b)
    w = eased(b, t, 1, 2)
    mx = lerp(0.2, 1.7, ss(w))
    walking = 0.02 < w < 0.98
    ph = (mx - 0.2) / (S.STRIDE) * math.tau   # фаза шага растёт с пройденным путём: ноги не скользят и не идут назад
    zoom_in = ss(eased(b, t, 4, 5))
    c = hand(I.Cam(lerp(1.4, 1.9, ss(u)), 1.35, lerp(4.0, 3.0, ss(u)) - 0.9 * zoom_in, 0.0, 0.04, 900 + 300 * zoom_in, 540, 960), t, 0.4)
    p = I.bunker(c, dim=True, lived=True)
    glow = 0.0 if k < 3 else 0.45 + 0.15 * math.sin(t * 9)
    if glow:
        p.glow(2.4, 0.95, 1.05, 0.9, "#6ad890", glow)
    if walking:
        put(p, C.person("friend", view="side", phase=ph, face="serious", rim="#7a9ac0"), mx, 1.0)
    else:
        put(p, C.person("friend", view="side", arms="hold", face="serious", talk=(0.6 if k == 5 else 0.0), rim="#7ad8a0" if k >= 3 else "#7a9ac0"), mx, 1.0)
    sv = p.svg(sky="#0a0a10", particles=("dust", 25), vignette=0.85, grain=0)
    return add(sv, NIGHT), 0.0, 1.0


# ---------- 4. люк снизу: они знают ----------
def s_know(t, b, u):
    c = hand(look(-0.2, 1.1, 0.2, 1.0, 2.8, -3.0, lerp(700, 880, ss(u)), 540, 1000), t, 0.3)
    p = I.bunker(c, dim=True, lived=True)
    sv = p.svg(sky="#0a0a10", particles=("dust", 30), vignette=0.9, grain=0)
    return add(sv, NIGHT), 0.0, 1.0


# ---------- карты и расчёты ----------
def paper(s=""):
    o = '<rect width="1080" height="1920" fill="#1a1816"/><g transform="translate(0 -90)">'
    o += '<rect x="60" y="240" width="960" height="1000" rx="30" fill="#e8dcc0" stroke="#111" stroke-width="10"/>'
    for i in range(12):
        o += f'<line x1="{60 + i * 80}" y1="240" x2="{60 + i * 80}" y2="1240" stroke="#c8b898" stroke-width="2"/><line x1="60" y1="{240 + i * 84}" x2="1020" y2="{240 + i * 84}" stroke="#c8b898" stroke-width="2"/>'
    o += f'<rect x="130" y="1040" width="90" height="90" fill="#6a6058" stroke="#111" stroke-width="6"/><text x="175" y="1170" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="34" fill="#2a2420">БУНКЕР</text>'
    o += f'<rect x="820" y="340" width="130" height="100" fill="#c0392b" stroke="#111" stroke-width="6"/><text x="885" y="480" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="#2a2420">ПОЖАРНАЯ</text>'
    return o + s + '</g>'


ROUTE = [(220, 1080), (420, 980), (520, 800), (640, 700), (800, 500), (860, 440)]


def route(frac, col, w=18, dash="6 18"):
    pts = ROUTE; n = len(pts) - 1; seg = frac * n; out = [pts[0]]
    for i in range(n):
        if seg <= i:
            break
        a, b_ = pts[i], pts[i + 1]; f = min(1.0, seg - i)
        out.append((a[0] + (b_[0] - a[0]) * f, a[1] + (b_[1] - a[1]) * f))
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in out)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round" stroke-linejoin="round"/>', out[-1]


def row(i, a, b_, col, mark, op=1.0):
    y = 1170 + i * 0  # строки показываются по очереди на одном месте над подписью
    return (f'<g opacity="{op:.2f}"><rect x="60" y="{y}" width="960" height="110" rx="20" fill="#24211e" stroke="{col}" stroke-width="5"/>'
            f'<text x="100" y="{y + 70}" font-family="{FONT}" font-weight="900" font-size="44" fill="{col}">{a}</text>'
            f'<text x="980" y="{y + 70}" text-anchor="end" font-family="{FONT}" font-weight="800" font-size="46" fill="#f0e8d8">{b_} {mark}</text></g>')


def s_need(t, b, u):
    k = chunk_i(t, b)
    s = ""
    r = 300 * ss(min(1, (t - b[1]) / 0.8))
    s += f'<circle cx="175" cy="1085" r="{r:.0f}" fill="#d8362b" fill-opacity=".08" stroke="#d8362b" stroke-width="6" stroke-dasharray="20 14"/>'
    s += f'<text x="330" y="1215" font-family="{FONT}" font-weight="800" font-size="34" fill="#d8362b">800 м</text>'
    if k >= 3:
        pulse = 1 + 0.08 * math.sin(t * 8)
        s += f'<g transform="translate(885 390) scale({pulse:.3f})"><circle r="110" fill="none" stroke="#ffcf4a" stroke-width="10"/></g>'
        s += f'<g transform="translate(700 380)"><rect x="-26" y="-60" width="52" height="120" rx="24" fill="#ffd84a" stroke="#111" stroke-width="6"/><ellipse cx="0" cy="88" rx="38" ry="30" fill="#2a2a2c" stroke="#111" stroke-width="6"/></g>'
    return inner_svg(paper(s)), 0.0, 1.0 + 0.04 * u


def s_walk(t, b, u):
    k = chunk_i(t, b)
    f = ss(eased(b, t, 0, 2))
    line, end = route(f * 0.8, "#5a4a3a")
    extra = f'<g transform="translate({end[0]:.0f} {end[1]:.0f})"><circle r="16" fill="#b8322a" stroke="#111" stroke-width="5"/></g>'
    extra += f'<text x="600" y="830" font-family="{FONT}" font-weight="900" font-size="60" fill="#2a2420" transform="rotate(-36 600 830)">24 мин</text>' if k >= 1 else ""
    s = paper(line + extra)
    if k >= 3:
        sc, op = pop(t, b[4][3][0])
        s += f'<g transform="translate(540 670) scale({sc * 1.4:.3f}) rotate(-12)" opacity="{op:.2f}"><rect x="-260" y="-80" width="520" height="160" rx="20" fill="none" stroke="#d8362b" stroke-width="14"/><text x="0" y="40" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="104" fill="#d8362b">НЕ УСПЕТЬ</text></g>'
    return inner_svg(s), 0.0, 1.0


def s_calc(t, b, u):
    cs = b[4]; k = chunk_i(t, b)
    f = ss(eased(b, t, 0, 3))
    line, end = route(f, "#2f9a5a", 14, "1 0")
    extra = f'<g transform="translate({end[0]:.0f} {end[1]:.0f})"><circle r="18" fill="#2f9a5a" stroke="#111" stroke-width="5"/></g>'
    if k >= 2:
        extra += f'<text x="600" y="830" font-family="{FONT}" font-weight="900" font-size="64" fill="#2f6a3a" transform="rotate(-36 600 830)">8 мин</text>'
    s = paper(line + extra)
    if k <= 3:
        s += row(0, "ВЕЛОСИПЕД", "2000 ÷ 250 = 8 мин", "#2f9a5a", "✓")
    else:
        parts = ["8", " + 8", " + 4", " = 20"]; txt = "".join(parts[:min(4, k - 3)])
        s += row(0, "ИТОГО", txt, "#ffcf4a", "")
    return inner_svg(s), 0.0, 1.0


# ---------- 5. гараж соседа: велосипед за листом железа ----------
def s_bike(t, b, u):
    push = ss(u)
    c = hand(look(lerp(-8.4, -8.8, push), 1.4, lerp(-5.9, -6.6, push), -11.0, 0.7, -9.0, lerp(720, 840, push), 540, 960), t, 0.5)
    pic = I.wasteland(c, t, clear=((-12.0, -10.2, 2.8),), gres=0.5)
    S.garage_set(pic, t, canister=False)
    bk, *_ = F.bike_svg(0.0, col="#5a6448")
    rnd = random.Random(8)
    bk += "".join(f'<circle cx="{rnd.uniform(-300, 300):.0f}" cy="{rnd.uniform(-600, -200):.0f}" r="{rnd.uniform(6, 16):.0f}" fill="#8a5a3a" opacity=".55"/>' for _ in range(14))
    put(pic, bk, -10.95, -9.0, dz=-0.05)
    # лист железа прислонён к велосипеду и падает плашмя на пол к камере: велосипед открывается
    th = ss(eased(b, t, 2, 3)) * math.radians(86)
    yt, zt = 0.03 + 1.2 * math.cos(th), -8.86 + 1.2 * math.sin(th)
    x0_, x1_ = -11.85, -10.05
    pic.poly([(x0_, yt, zt), (x1_, yt, zt), (x1_, 0.03, -8.86), (x0_, 0.03, -8.86)], "#6e4a36", emissive=True,
             depth=c.p(-10.95, (yt + 0.03) / 2, (zt - 8.86) / 2)[2] - 0.08)
    for k_ in range(6):  # рифление профнастила
        xx = x0_ + 0.15 + k_ * 0.3
        A, B_ = c.p(xx, yt - 0.02, zt), c.p(xx, 0.04, -8.86)
        pic.raw(min(A[2], B_[2]) - 0.1, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B_[0]:.1f}" y2="{B_[1]:.1f}" stroke="#4e3426" stroke-width="{0.03 * c.f / min(A[2], B_[2]):.1f}"/>')
    # герой стоит справа от листа, тянет его за край на себя; потом отходит, лист лежит
    pull = eased(b, t, 1, 3) > 0 and th < math.radians(80)
    put(pic, C.person("hero_out", view="side", arms="push" if pull else "down", rim=RIM, t=t), -9.75, -8.55, flip=True)
    ov = ""
    return S.out_svg(pic, t, 120, overlay=ov), 0.0, 1.0


# ---------- 6. насыпь: проезжает мимо низкой камеры ----------
def s_rail(t, b, u):
    x = 12.0 + SPEED * (t - b[1])
    c = hand(I.Cam(15.5, 0.5, -6.0, 0.0, 0.14, 1000, 540, 1060), t, 0.4)
    pic = I.wasteland(c, t, clear=((15.0, -12.0, 6.0),), gres=0.5)
    F.embankment(pic)
    put(pic, F.rider(pedal(x)), x, -14.0, Y=1.6)
    return S.out_svg(pic, t, 260), 0.0, 1.0


def s_ride(t, b, u):
    x = 16.0 + SPEED * 0.6 * (t - b[1])
    c = hand(I.Cam(x + 3.6 - 0.6 * u, 2.3, -7.0, -0.3 + 0.06 * u, -0.04, 700, 540, 900), t, 0.4)   # камера едет за ним
    pic = I.wasteland(c, t, clear=((x, -12.0, 6.0),), gres=0.5)
    F.embankment(pic)
    put(pic, F.rider(pedal(x)), x, -14.0, Y=1.6)
    return S.out_svg(pic, t, 260), 0.0, 1.0


# ---------- 7. ворота: подъезжает, слезает, ставит велосипед к стене ----------
def s_gate(t, b, u):
    c = hand(I.Cam(16.0, 1.5, lerp(2.5, 0.6, ss(u)), 0.0, 0.06, 680, 540, 960), t, 0.4)
    pic = I.wasteland(c, t, clear=((16.0, -12.0, 7.0), (15.0, -5.0, 2.0)), gres=0.5)
    F.fire_station(pic, 12.0, 20.0, -9.0)
    w = eased(b, t, 0, 1)
    if w < 1.0:
        x = lerp(10.0, 14.6, ss(w))
        put(pic, F.rider(pedal(x)), x, -5.5)
    else:
        bk, *_ = F.bike_svg(0.0)
        put(pic, f'<g transform="rotate(-8 300 -200)">{bk}</g>', 12.9, -8.75)
        hz = lerp(-5.5, -7.2, ss(eased(b, t, 2, 3)))
        put(pic, C.person("hero_out", view="back", step=1.0 if hz > -7.15 else 0.0, t=t, rim=RIM), 15.2, hz)
    return S.out_svg(pic, t, 200), 0.0, 1.0


# ---------- 8. стена с аппаратами ----------
def scba_wall(t, hi=0.0):
    s = ('<defs><linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a524a"/><stop offset="1" stop-color="#2a2622"/></linearGradient>'
         '<linearGradient id="cyl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c89a1a"/><stop offset=".35" stop-color="#ffd84a"/><stop offset="1" stop-color="#8a6a10"/></linearGradient></defs>'
         '<rect width="1080" height="1920" fill="url(#wl)"/>')
    for r in range(14):
        s += f'<line x1="0" y1="{r * 90 + 200}" x2="1080" y2="{r * 90 + 200}" stroke="#4a443e" stroke-width="3"/>'
    s += '<g transform="translate(135 160) scale(.75)">'
    for i in range(6):
        x = 120 + (i % 3) * 300; y = 420 + (i // 3) * 620
        s += f'<rect x="{x + 70}" y="{y - 60}" width="40" height="30" fill="#7a7a76" stroke="#111" stroke-width="5"/>'
        if i in (1, 3):
            s += (f'<rect x="{x + 30}" y="{y - 20}" width="120" height="420" rx="56" fill="url(#cyl)" stroke="#111" stroke-width="8"/>'
                  f'<rect x="{x + 70}" y="{y - 50}" width="40" height="40" fill="#2a2a2a" stroke="#111" stroke-width="6"/>'
                  f'<path d="M{x - 10} {y + 20} L{x + 30} {y + 20} L{x + 30} {y + 380} L{x - 10} {y + 380} Z M{x + 150} {y + 20} L{x + 190} {y + 20} L{x + 190} {y + 380} L{x + 150} {y + 380} Z" fill="#1e1e20" stroke="#111" stroke-width="6"/>'
                  f'<ellipse cx="{x + 90}" cy="{y + 470}" rx="90" ry="70" fill="#2a2a2c" stroke="#111" stroke-width="8"/><ellipse cx="{x + 90}" cy="{y + 460}" rx="60" ry="42" fill="#6a8aa0" opacity=".7"/>'
                  f'<circle cx="{x + 90}" cy="{y + 545}" r="22" fill="#3a3a3c" stroke="#111" stroke-width="6"/>'
                  f'<rect x="{x + 50}" y="{y + 120}" width="80" height="34" rx="6" fill="#e8e0d0"/><text x="{x + 90}" y="{y + 146}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="24" fill="#2a2420">300</text>')
            if hi:
                s += f'<rect x="{x + 18}" y="{y - 70}" width="144" height="650" rx="60" fill="none" stroke="#ffcf4a" stroke-width="8" opacity="{hi:.2f}"/>'
        else:
            s += f'<rect x="{x + 30}" y="{y - 20}" width="120" height="420" rx="56" fill="#4e4842" opacity=".55"/><ellipse cx="{x + 90}" cy="{y + 470}" rx="90" ry="70" fill="#4e4842" opacity=".45"/>'
    return s + '</g>'


def s_scba(t, b, u):
    k = chunk_i(t, b)
    s = scba_wall(t, hi=(0.6 + 0.4 * math.sin(t * 6)) if k >= 1 else 0.0)
    if k >= 1:
        sc, op = pop(t, b[4][1][0])
        s += f'<g opacity="{op:.2f}" transform="translate(540 300) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="110" fill="#ffcf4a" style="paint-order:stroke" stroke="#111" stroke-width="14">2 из 6</text></g>'
    return inner_svg(s), 0.0, 1.0 + 0.06 * ss(u)


# ---------- часы ----------
def watch(minute, x=540, y=900, sc=1.0, red_from=0):
    o = (f'<g transform="translate({x} {y}) scale({sc})"><rect x="-90" y="-330" width="180" height="660" rx="40" fill="#2a2622" stroke="#111" stroke-width="10"/>'
         f'<circle r="190" fill="#1e1e20" stroke="#111" stroke-width="14"/><circle r="160" fill="#f0e8d8"/>')
    o += "".join(f'<line x1="{140 * math.sin(k * math.pi / 6):.0f}" y1="{-140 * math.cos(k * math.pi / 6):.0f}" x2="{156 * math.sin(k * math.pi / 6):.0f}" y2="{-156 * math.cos(k * math.pi / 6):.0f}" stroke="#111" stroke-width="6"/>' for k in range(12))
    a = minute / 60 * math.tau
    o += f'<path d="M0 0 L0 -160 A160 160 0 {1 if minute > 30 else 0} 1 {160 * math.sin(a):.1f} {-160 * math.cos(a):.1f} Z" fill="{"#d8362b" if minute >= 9 else "#f2c94c"}" opacity=".35"/>'
    o += f'<line x1="0" y1="0" x2="{125 * math.sin(a):.1f}" y2="{-125 * math.cos(a):.1f}" stroke="#d8362b" stroke-width="10" stroke-linecap="round"/><circle r="14" fill="#111"/></g>'
    return o


def s_nine(t, b, u):
    m = lerp(8.95, 9.3, u)
    s = '<rect width="1080" height="1920" fill="#2a2622"/>'
    s += '<path d="M-100 1500 Q300 1300 540 1250 Q800 1200 1180 1100 L1180 1920 L-100 1920 Z" fill="#26262a"/>'   # рукав и перчатка
    s += watch(m, 540, 820, 1.2)
    return inner_svg(s), 1.5 * math.sin(t * 1.3), 1.0 + 0.05 * u


# ---------- 9. доска дежурств: надпись мелом ----------
def board(lines_vis=0.0, write=0.0):
    s = '<rect width="1080" height="1920" fill="#2a2420"/><g transform="translate(0 -60)">'
    s += '<rect x="80" y="360" width="920" height="760" rx="14" fill="#8a6a4a" stroke="#111" stroke-width="10"/><rect x="110" y="390" width="860" height="700" fill="#24302a"/>'
    s += f'<text x="540" y="460" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="40" fill="#c8ccc0" opacity=".55">ГРАФИК ДЕЖУРСТВ</text>'
    for i in range(6):
        s += f'<line x1="130" y1="{500 + i * 60}" x2="950" y2="{500 + i * 60}" stroke="#c8ccc0" stroke-width="2" opacity=".18"/>'
    s += '<rect x="110" y="390" width="860" height="700" fill="#24302a" opacity=".55"/>'
    L_ = (("Бункер под гаражом.", 690), ("Шестеро.", 800), ("Ждать сигнала.", 910))
    for i, (line, y) in enumerate(L_):
        f = max(0.0, min(1.0, write * 3 - i))
        if f <= 0:
            continue
        cid = f"bc{i}"
        s += (f'<clipPath id="{cid}"><rect x="140" y="{y - 80}" width="{800 * f:.0f}" height="120"/></clipPath>'
              f'<text clip-path="url(#{cid})" x="540" y="{y}" text-anchor="middle" font-family="Comic Sans MS, {FONT}" font-weight="700" font-size="76" fill="#f4f4ee" transform="rotate(-2 540 {y})">{line}</text>')
    if write >= 1:
        s += '<path d="M220 980 q300 -14 640 10" stroke="#f4f4ee" stroke-width="6" fill="none" opacity=".8"/>'
    s += '<rect x="840" y="1060" width="60" height="18" rx="6" fill="#f4f4ee"/>'
    s += '<path d="M210 1095 q20 6 40 0 M600 1100 q14 4 30 0" stroke="#e8e8e0" stroke-width="5" opacity=".5"/>'   # свежая меловая пыль
    return s + '</g>'


def s_board(t, b, u):
    c_ = ss(u)
    return inner_svg(f'<g transform="translate({lerp(-160, 0, c_):.0f} {lerp(40, 0, c_):.0f}) scale({lerp(1.2, 1.0, c_):.3f})">{board(write=1.0)}</g>'), 0.0, 1.0


def s_chalk(t, b, u):
    k = chunk_i(t, b)
    ys = (690, 800, 910)
    hl = f'<rect x="150" y="{ys[min(k, 2)] - 60 - 60}" width="780" height="80" rx="14" fill="#ffcf4a" opacity=".16"/>'
    sv = board(write=1.0).replace("</g>", hl + "</g>", 1) if False else board(write=1.0) + f'<g transform="translate(0 -60)">{hl}</g>'
    return inner_svg(sv), 0.0, 1.0 + 0.06 * u


def s_eleven(t, b, u):
    m = lerp(10.7, 11.05, u)
    s = '<rect width="1080" height="1920" fill="#24302a"/><g opacity=".35">' + board(write=1.0) + '</g>'
    s += '<path d="M-100 1500 Q300 1300 540 1250 Q800 1200 1180 1100 L1180 1920 L-100 1920 Z" fill="#26262a"/>'
    s += watch(m, 540, 820, 1.25)
    return inner_svg(s), 1.2 * math.sin(t * 1.7), 1.0 + 0.04 * u


def s_end(t, b, u):
    return inner_svg(f'<g transform="translate(54 -60) scale(.9)">{board(write=1.0)}</g>'), 0.0, 1.0


SCENES = dict(hook=s_hook, nosleep=s_nosleep, max=s_max, know=s_know, need=s_need, walk=s_walk, bike=s_bike, calc=s_calc,
              rail=s_rail, ride=s_ride, gate=s_gate, scba=s_scba, nine=s_nine, board=s_board, chalk=s_chalk, eleven=s_eleven, end=s_end)


def overlays_for(t, b):
    name = b[0]; cs = b[4]; T1 = b[2]; ov = ""
    if name == "hook":
        ov += PILL(t, cs[2][0], T1, "20 МИН СНАРУЖИ", "r", 1)
    if name == "need":
        ov += PILL(t, cs[0][0], T1, "ПЕШКОМ МАКС. 800 М", "w", 1)
    if name == "rail":
        ov += PILL(t, cs[2][0], T1, "ВЕТЕР = МЕНЬШЕ ГАЗА", "y", 1)
    if name == "end" and len(cs) >= 2:
        if t > cs[-1][0]:
            sc2, op2 = pop(t, cs[-1][0]); pulse = 1 + 0.04 * math.sin(t * 6)
            ov += (f'<g opacity="{op2:.2f}" transform="translate(540 1080) scale({sc2 * pulse:.3f})"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57" stroke="{K}" stroke-width="6"/>'
                   f'<text x="-180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
                   f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a" stroke="{K}" stroke-width="6"/><text x="180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')
    return ov


WHIP_AT = [BEAT[n][1] for n in ("nosleep", "need", "bike", "calc", "rail", "gate", "scba", "board", "eleven")]
FLASH_AT = [BEAT["chalk"][4][-1][0]]
DIP = [(BEAT["max"][1], 0.35), (BEAT["end"][1], 0.3)]


def CUT_FX(svg, t):
    a, dirn = 0.0, 1
    for w in WHIP_AT:
        d = t - w
        if -0.12 < d < 0.12:
            a = 1 - abs(d) / 0.12; dirn = -1 if d < 0 else 1
    if a > 0:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><filter id="wb" x="-30%" y="-5%" width="160%" height="110%">'
               f'<feGaussianBlur stdDeviation="{60 * a:.0f} 0" edgeMode="duplicate"/></filter></defs><rect width="1080" height="1920" fill="#111"/><g filter="url(#wb)" transform="translate({540 - dirn * 220 * a:.0f} 960) scale({1 + 0.4 * a:.3f}) translate(-540 -960)">{svg}</g></svg>')
    over = ""
    for f in FLASH_AT:
        d = t - f
        if 0 <= d < 0.18:
            over += f'<rect width="1080" height="1920" fill="#fff" opacity="{0.7 * (1 - d / 0.18):.2f}"/>'
    for c0, dur in DIP:
        d = abs(t - c0)
        if d < dur:
            over += f'<rect width="1080" height="1920" fill="#000" opacity="{1 - d / dur:.2f}"/>'
    if over:
        i = svg.rfind("</svg>"); svg = svg[:i] + over + svg[i:]
    return svg


def SFX():
    T = P.TOTAL; B = BEAT; ev = []
    ev.append((B["hook"][1], "wind", 0.08, B["nosleep"][1] - B["hook"][1] + 0.3))
    ev.append((B["nosleep"][1], "hum", 0.04, B["need"][1] - B["nosleep"][1], 46))
    ev.append((B["bike"][1], "wind", 0.07, B["calc"][1] - B["bike"][1]))
    ev.append((B["rail"][1], "wind", 0.12, B["board"][1] - B["rail"][1]))
    ev.append((B["board"][1], "wind", 0.06, T - B["board"][1]))
    for nm in ("hook", "rail", "ride"):  # хруст пепла под колёсами и цепь
        b = B[nm]; ev.append((b[1], "hiss", 0.05, b[2] - b[1]))
        t_ = b[1] + 0.1
        while t_ < b[2]:
            ev.append((t_, "tick", 0.05)); t_ += 0.32
    b = B["max"]; cs = b[4]
    ev += [(cs[1][0] + 0.2 + i * 0.45, "step_metal", 0.08) for i in range(4)]
    ev.append((cs[3][0], "hiss", 0.12, b[2] - cs[3][0]))
    ev.append((cs[5][0], "boom", 0.2))
    ev.append((B["know"][4][-1][0], "boom", 0.18))
    cs = B["walk"][4]; ev.append((cs[3][0], "boom", 0.22))
    cs = B["bike"][4]; ev.append((cs[2][0], "creak", 0.14, 0.8))
    cs = B["calc"][4]; ev += [(c0 + 0.05, "tick", 0.16) for c0, c1, p_ in cs[4:]]
    cs = B["calc"][4]; ev.append((cs[-1][0], "ping", 0.2))
    cs = B["gate"][4]; ev += [(cs[2][0] + i * 0.5, "step_gravel", 0.12) for i in range(4)]
    cs = B["scba"][4]; ev.append((cs[1][0], "clank", 0.2))
    b = B["nine"]; t_ = b[1]
    while t_ < B["end"][1]:
        ev.append((t_, "tick", 0.12)); t_ += 1.0
    cs = B["chalk"][4]; ev.append((cs[-1][0], "boom", 0.3))
    b = B["eleven"]; t_ = b[1]
    while t_ < b[2]:
        ev.append((t_, "heart", 0.35)); t_ += 0.8
    ev.append((B["end"][4][-1][0], "boom", 0.22))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
