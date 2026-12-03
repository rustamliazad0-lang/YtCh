#!/usr/bin/env python3
"""Сцены части 3 «День 540». f(t, beat, u) -> (svg, крен, зум). План переключается по куску речи."""
import math, random
import illus as I, char as C
import a_illus as AI
import p3core as P
import p4_scenes as S4
from p3core import look, hand, lerp, ss, chunk_i, u_of, inner_svg, esc, pop, K, M, FONT, BEAT

PILL, CARD = P.PILL, P.CARD
put, person, eased, card_svg = S4.put, S4.person, S4.eased, S4.card_svg
RIM = "#ffb060"
HX, HZ, HC = 1.0, -3.0, 2.8          # люк в потолке бункера и высота потолка
KW_IN = dict(sky="#101014", vignette=0.7, grain=0)


def bunker(c, fill=0.2, marks=35, **kw):
    I.FILL, I.CAL_MARKS = fill, marks
    p = I.bunker(c, dim=True, lived=True, **kw)
    I.FILL, I.CAL_MARKS = 1.0, 22
    return p


def svg_in(p, t, dust=50, overlay=""):
    return p.svg(particles=("dust", dust), ptime=t, overlay=overlay, **KW_IN)


FAM = (("grandpa", -2.5), ("mom", -2.0), ("girl", -1.55), ("kid", -1.15))


def family_bench(p, t, face="tired"):
    for k, (n, x) in enumerate(FAM):
        put(p, person(n, view="side", face=face, sit=1.0, rim=RIM, blink=AI.blink(t, k)), x, -3.25)


def blurred(svg, sd=10, dark=0.35):
    return inner_svg(f'<g filter="url(#bb)">{svg}</g><rect width="1080" height="1920" fill="#000" opacity="{dark}"/>',
                     f'<filter id="bb"><feGaussianBlur stdDeviation="{sd}" edgeMode="duplicate"/></filter>')


# ---------- 1. день 540: полки почти пустые ----------
def s_hook(t, b, u):
    c = hand(I.Cam(lerp(0.5, -0.3, ss(u)), 1.25, lerp(1.8, 1.0, ss(u)), 0.0, 0.06, lerp(760, 820, ss(u))), t)
    p = bunker(c, fill=0.16)
    put(p, person("hero", view="side", face="tired", rim=RIM, blink=AI.blink(t, 1)), -1.6, -1.5, flip=True)
    return svg_in(p, t), 0.0, 1.0


# ---------- 2. соседи стучали три дня ----------
def s_knock(t, b, u):
    k = chunk_i(t, b)
    if k <= 3:
        e = 0.0
        if k >= 2:  # удары только пока «стучали»
            ph = (t - b[4][2][0]) % 0.7
            e = max(0.0, 1 - ph / 0.25) ** 2 if ph < 0.25 else 0.0
        c = look(0.3, 1.15, -0.9, HX, HC, HZ, 820)
        c.vx += math.sin(t * 31) * 14 * e; c.vy += math.cos(t * 23) * 9 * e
        p = bunker(c, fill=1.0, marks=0)
        x, y, d = c.p(HX, HC - 0.02, HZ)
        dust = ""
        if e > 0.05:
            rnd = random.Random(int(t * 3))
            dust = "".join(f'<circle cx="{x + rnd.uniform(-120, 120):.0f}" cy="{y + rnd.uniform(0, 500) * (1 - e):.0f}" r="{rnd.uniform(2, 5):.1f}" fill="#d8cdb8" opacity="{e:.2f}"/>' for _ in range(24))
        return svg_in(p, t, 40, dust), 0.0, 1.0
    # тишина: все смотрят вверх на люк
    w = eased(b, t, 4, 5)
    c = hand(I.Cam(-0.3, 1.25, lerp(1.6, 1.1, ss(w)), 0, .1, 760), t)
    p = bunker(c, fill=1.0, marks=0)
    for n, x, f in (("grandpa", -2.2, "sad"), ("mom", -1.55, "worried"), ("girl", -1.0, "scared"), ("kid", -0.55, "scared"), ("friend", 0.15, "serious"), ("hero", 0.75, "sad")):
        put(p, person(n, view="front", face=f, rim=RIM, blink=AI.blink(t, x)), x, -2.0)
    return svg_in(p, t), 0.0, 1.0


# ---------- 3. шестеро ----------
def s_six(t, b, u):
    c = hand(I.Cam(lerp(-0.7, -0.9, u), 1.15, lerp(1.6, 1.2, ss(u)), 0, .05, 820), t)
    p = bunker(c)
    family_bench(p, t)
    for n, x, z, f in (("hero", -1.5, -2.2, "serious"), ("friend", -0.4, -2.3, "tired")):
        put(p, person(n, view="front", face=f, rim=RIM, blink=AI.blink(t, x)), x, z)
    return svg_in(p, t), 0.0, 1.0


# ---------- 4. счёт порций ----------
def s_count(t, b, u):
    k = chunk_i(t, b); cs = b[4]
    c = I.Cam(0.1, 1.25, 1.2, 0, .06, 800)
    bg = svg_in(bunker(c, fill=0.16), 0.0)
    s = ""
    # полоса запаса: 11 000 порций, съеденное серым, остаток красным
    X0, X1, Y = 120, 960, 980
    eaten = 0.0
    if k >= 4:
        eaten = ss(min(1.0, (t - cs[4][0]) / 1.2)) * 9720 / 11000
    s += f'<rect x="{X0}" y="{Y}" width="{X1 - X0}" height="90" rx="18" fill="#d8362b" stroke="{K}" stroke-width="7"/>'
    if eaten > 0:
        s += f'<rect x="{X0}" y="{Y}" width="{(X1 - X0) * eaten:.0f}" height="90" rx="18" fill="#5a5650" stroke="{K}" stroke-width="7"/>'
    s += f'<text x="{X0}" y="{Y - 30}" font-family="{FONT}" font-weight="900" font-size="54" fill="#f6f1e6">11 000 ПОРЦИЙ</text>'
    if k >= 1:  # шестеро по три раза: человечки и тарелки
        a = min(1.0, (t - cs[1][0]) * 3)
        for i in range(6):
            x = 200 + i * 136
            s += f'<g opacity="{a:.2f}">' + C.place(person(["grandpa", "mom", "girl", "kid", "hero", "friend"][i], view="front", face="tired", rim=RIM), x, 760, 0.17) + '</g>'
    if k >= 3:
        s += f'<text x="540" y="{Y + 240}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f2c94c">6 × 3 = 18 В ДЕНЬ</text>'
    if k >= 4:
        n_e = int(eaten * 11000)
        ne = f"{n_e:,}".replace(",", " ")
        s += f'<text x="{X0}" y="{Y + 340}" font-family="{FONT}" font-weight="900" font-size="58" fill="#c8c0b0">СЪЕДЕНО: {ne}</text>'
        s += f'<text x="{X0}" y="{Y + 400}" font-family="{FONT}" font-weight="700" font-size="38" fill="#9a948a">540 × 18 = 9 720</text>'
    if k >= 6:
        s += f'<text x="{X1}" y="{Y + 150}" text-anchor="end" font-family="{FONT}" font-weight="900" font-size="58" fill="#ff3b30">ОСТАЛОСЬ 1 280</text>'
    return inner_svg(f'<g filter="url(#bb)">{bg}</g><rect width="1080" height="1920" fill="#000" opacity=".5"/>{s}',
                     '<filter id="bb"><feGaussianBlur stdDeviation="9" edgeMode="duplicate"/></filter>'), 0.0, 1.0 + 0.04 * ss(u)


# ---------- 5. правило трёх ----------
def s_three(t, b, u):
    k = chunk_i(t, b)
    if k <= 3:
        c = I.Cam(0.1, 1.25, 1.2, 0, .06, 800)
        return blurred(svg_in(bunker(c, fill=0.16), t), 9, 0.45), 0.0, 1.0 + 0.04 * u
    if k == 4:  # скважина в техкомнате: вода идёт
        w = eased(b, t, 4)
        c = hand(I.Cam(lerp(-0.2, -0.4, w), 1.2, lerp(1.0, 0.5, w), -0.05, .03, 760), t)
        p = I.techroom(c, t=t, fx={"water": 1.0, "light": 1.0}, gauge=(780, 7260))
        return p.svg(sky="#101014", particles=("dust", 40), vignette=0.7, grain=0, ptime=t), 0.0, 1.0
    w = eased(b, t, 5)
    c = hand(I.Cam(-0.6, 1.0, lerp(0.4, -0.4, ss(w)), -0.35, 0.0, 900), t)
    p = bunker(c, fill=0.12)
    return svg_in(p, t), 0.0, 1.0


# ---------- 6. воздух руками, по очереди ----------
def s_air(t, b, u):
    k = chunk_i(t, b)
    if k <= 1:  # первые недели спорили
        c = hand(I.Cam(-0.6, 1.2, 1.0, 0.0, 0.05, 820), t)
        p = bunker(c, fill=0.7, marks=6)
        family_bench(p, t, "worried")
        tk = 0.5 + 0.5 * math.sin(t * 19)
        put(p, person("hero", view="side", face="angry", talk=tk if (t * 1.3) % 2 < 1 else 0, rim=RIM, arms="money"), -1.6, -2.0)
        put(p, person("friend", view="side", face="angry", talk=tk if (t * 1.3) % 2 >= 1 else 0, rim=RIM), -0.5, -2.0, flip=True)
        return svg_in(p, t), 1.0 * math.sin(t * 2), 1.0
    if k <= 6:  # техкомната, крутят по очереди: Макс, ты, дед
        who = "friend"
        if k == 5:
            who = "hero" if eased(b, t, 5) < 0.5 else "friend"
        if k == 6:
            who = "grandpa"
        c = hand(I.Cam(0.45, 1.15, lerp(1.0, 0.6, eased(b, t, 2, 6)), 0, .05, 780), t)
        p = I.techroom(c, t=t * 1.4, manual=True)
        put(p, person(who, view="front", face="tired", arms="crank", t=t * 1.4, rim="#ffc890"), -0.1 + 0.4575, -2.65, dz=-0.5)
        for n, x in (("hero", -0.75), ("friend", -1.25), ("grandpa", -1.7)):
            if n != who:
                put(p, person(n, view="front", face="tired", rim="#ffc890", blink=AI.blink(t, x)), x, -1.5 - 0.15 * (x + 1))
                break
        return p.svg(sky="#101014", particles=("dust", 40), vignette=0.7, grain=0, ptime=t), 0.0, 1.0
    # у фильтра думаешь о соседях: память о заборе (сепия)
    w = eased(b, t, 7, len(b[4]) - 1)
    c = AI.cam(*AI.kv([(0, (-2.2, 1.5, 4.2, 0.55, 0.03, 820)), (1, (-2.0, 1.45, 3.4, 0.6, 0.03, 820))], w))
    p = I.village(c); rim = "#fff0c0"
    put(p, person("hero", view="front", face="happy", arms="wave", t=t, rim=rim, blink=AI.blink(t, 0)), -1.5, 1.4)
    for n, x, z, off in (("n1", 3.3, -1.9, 0.3), ("n2", 4.3, -2.3, 0.8), ("n3", 2.4, -2.1, 1.4)):
        put(p, person(n, view="front", face="happy", arms="wave", t=t + off, blink=AI.blink(t, off), rim=rim), x, z)
    body = p.svg(sky="#9cc4e0", particles=None, vignette=0.5, grain=0)
    sep = '<filter id="sep"><feColorMatrix values=".39 .77 .19 0 0  .35 .69 .17 0 0  .27 .53 .13 0 0  0 0 0 1 0"/></filter>'
    fl = 0.92 + 0.08 * math.sin(t * 47)
    return inner_svg(f'<g filter="url(#sep)" opacity="{fl:.2f}">{body}</g><rect width="1080" height="1920" fill="#3a2a1a" opacity=".16"/>', sep), 1.0 * math.sin(t * 1.5), 1.02


# ---------- 7. туалет: разрез угла бункера ----------
def s_toilet(t, b, u):
    k = chunk_i(t, b)
    s = ('<defs><linearGradient id="tw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3e46"/><stop offset="1" stop-color="#22252b"/></linearGradient>'
         '<linearGradient id="ts" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3c30"/><stop offset="1" stop-color="#241c16"/></linearGradient></defs>')
    FY = 1080; GY = 260
    s += f'<rect width="1080" height="{GY}" fill="#5a524a"/><rect y="{GY}" width="1080" height="{FY - GY}" fill="url(#ts)"/>'
    s += f'<rect x="60" y="{GY + 160}" width="960" height="{FY - GY - 160}" fill="url(#tw)" stroke="{K}" stroke-width="8"/>'
    s += f'<rect y="{FY}" width="1080" height="70" fill="#7a7670" stroke="{K}" stroke-width="6"/><rect y="{FY + 70}" width="1080" height="{1920 - FY - 70}" fill="url(#ts)"/>'
    for i in range(14):  # бетонные плиты
        s += f'<line x1="{60 + i * 72}" y1="{FY}" x2="{60 + i * 72}" y2="{FY + 70}" stroke="#5a5650" stroke-width="3"/>'
    # туалет: ящик-сиденье, ведро с опилками, мешок опилок
    tx = 380
    s += (f'<rect x="{tx - 110}" y="{FY - 190}" width="220" height="190" fill="#8a6a44" stroke="{K}" stroke-width="7"/><rect x="{tx - 120}" y="{FY - 210}" width="240" height="26" rx="8" fill="#9a7a54" stroke="{K}" stroke-width="6"/>'
          f'<ellipse cx="{tx}" cy="{FY - 197}" rx="70" ry="10" fill="#2a2420"/>')
    s += (f'<path d="M{tx + 200} {FY} L{tx + 190} {FY - 170} Q{tx + 260} {FY - 220} {tx + 330} {FY - 170} L{tx + 320} {FY} Z" fill="#c8b890" stroke="{K}" stroke-width="7"/>'
          f'<text x="{tx + 260}" y="{FY - 80}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="30" fill="#5a4630">ОПИЛКИ</text>')
    a1 = min(1.0, max(0.0, (t - b[4][1][0]) * 3)) if len(b[4]) > 1 else 1
    rnd = random.Random(2)
    for i in range(int(18 * a1)):
        s += f'<ellipse cx="{tx + 200 + rnd.uniform(0, 120):.0f}" cy="{FY - 172 + rnd.uniform(-8, 8):.0f}" rx="9" ry="4" fill="#d8c8a0"/>'
    # бак стоков под полом и труба вверх наружу
    a2 = min(1.0, max(0.0, (t - b[4][2][0]) * 2.5)) if len(b[4]) > 2 else 1
    s += f'<g opacity="{a2:.2f}"><rect x="{tx - 160}" y="{FY + 150}" width="420" height="230" rx="40" fill="#5a4630" stroke="{K}" stroke-width="8"/>'
    s += f'<text x="{tx + 50}" y="{FY + 280}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#e8dcc0">БАК СТОКОВ</text>'
    s += f'<rect x="{tx - 20}" y="{FY - 10}" width="40" height="170" fill="#6a6e72" stroke="{K}" stroke-width="5"/></g>'
    a3 = min(1.0, max(0.0, (t - b[4][4][0]) * 2.0)) if len(b[4]) > 4 else 0
    if a3 > 0:  # вентиляционная труба от бака вверх через потолок и грунт
        top = FY + 160 - (FY + 160 - (GY - 120)) * ss(a3)
        s += f'<rect x="{tx + 220}" y="{top:.0f}" width="36" height="{FY + 160 - top:.0f}" fill="#7a7e82" stroke="{K}" stroke-width="5"/>'
        if a3 > 0.9:
            s += f'<path d="M{tx + 206} {GY - 120} h64 v-20 h-64 Z" fill="#7a7e82" stroke="{K}" stroke-width="5"/>'
            for j in range(3):
                ph = (t * 0.8 + j / 3) % 1
                s += f'<path d="M{tx + 238 + 20 * math.sin(ph * 6):.0f} {GY - 150 - ph * 110:.0f} q12 -14 0 -28" fill="none" stroke="#c8c0b0" stroke-width="5" opacity="{1 - ph:.2f}"/>'
            s += f'<text x="{tx + 300}" y="{GY - 100}" font-family="{FONT}" font-weight="900" font-size="40" fill="#f2c94c">НАРУЖУ</text>'
    s += f'<text x="80" y="{GY + 130}" font-family="{FONT}" font-weight="800" font-size="34" fill="#c8c0b0">БУНКЕР</text>'
    return inner_svg(s), 0.0, 1.0 + 0.05 * ss(u)


# ---------- 8. кража тушёнки и замок ----------
def s_theft(t, b, u):
    k = chunk_i(t, b)
    if k <= 2:  # дыра на полке: контур пропавшей коробки
        w = eased(b, t, 0, 2)
        c = hand(I.Cam(lerp(-1.4, -1.6, w), 1.3, lerp(0.4, -0.3, ss(w)), 0, .05, 900), t)
        p = bunker(c, fill=0.55, marks=14)
        q0, q1 = c.p(-2.05, 0.86, -3.93), c.p(-1.45, 1.26, -3.93)
        dash = f'<rect x="{q0[0]:.0f}" y="{q1[1]:.0f}" width="{q1[0] - q0[0]:.0f}" height="{q0[1] - q1[1]:.0f}" fill="#000" fill-opacity=".35" stroke="#ff3b30" stroke-width="6" stroke-dasharray="20 12"/>'
        p.raw(q0[2] - 0.05, dash)
        return svg_in(p, t), 0.0, 1.0
    if k <= 4:  # никто не признался: все смотрят друг на друга
        c = hand(I.Cam(-0.9, 1.15, lerp(1.2, 0.9, eased(b, t, 3, 4)), 0, .05, 820), t)
        p = bunker(c, fill=0.55, marks=14)
        for kk, (n, x) in enumerate(FAM):
            put(p, person(n, view="side", face="serious", sit=1.0, rim=RIM, blink=AI.blink(t, kk)), x, -3.25)
        put(p, person("hero", view="front", face="angry", rim=RIM, gaze=4), -1.5, -2.2)
        put(p, person("friend", view="front", face="serious", rim=RIM, gaze=-5, blink=AI.blink(t, 3)), -0.4, -2.3)
        return svg_in(p, t), 0.0, 1.0
    # замок на стеллаже, ключ у тебя
    S4_frame = S4.__dict__  # noqa
    w = eased(b, t, 5, len(b[4]) - 1)
    c = hand(I.Cam(lerp(-1.6, -1.6, w), 1.3, lerp(-0.3, -1.0, ss(w)), 0, .05, lerp(900, 1100, ss(w))), t)
    p = bunker(c, fill=0.2)
    for yy in (0.85, 1.4):
        I.sag(p, (-3.0, yy, -3.93), (-0.3, yy, -3.93), col="#8a9198", w=7, drop=0.07)
    q = c.p(-1.65, 1.12, -3.92); rr = 0.1 * c.f / q[2]
    p.raw(q[2] - 0.2, f'<path d="M{q[0] - rr * .6:.1f} {q[1] - rr * .2:.1f} v{-rr * .8:.1f} a{rr * .6:.1f} {rr * .6:.1f} 0 0 1 {rr * 1.2:.1f} 0 v{rr * .8:.1f}" fill="none" stroke="#c8ccd0" stroke-width="{rr * .22:.1f}"/>'
                      f'<rect x="{q[0] - rr:.1f}" y="{q[1] - rr * .3:.1f}" width="{rr * 2:.1f}" height="{rr * 1.5:.1f}" rx="{rr * .2:.1f}" fill="#b8962e" stroke="{I.INK}" stroke-width="2.5"/>'
                      f'<circle cx="{q[0]:.1f}" cy="{q[1] + rr * .35:.1f}" r="{rr * .22:.1f}" fill="#1a1a1a"/>')
    if k >= 7:
        put(p, person("hero", view="front", face="serious", arms="count", prop="key", rim=RIM), -1.25, -2.7)
    return svg_in(p, t), 0.0, 1.0


# ---------- 9. Макс предложил выйти ----------
def s_max(t, b, u):
    k = chunk_i(t, b)
    c = hand(I.Cam(0.45, 1.2, lerp(0.7, 0.2, ss(u)), 0.03, .06, 900), t)
    p = bunker(c, fill=0.4, marks=24)
    tk = 0.5 + 0.5 * math.sin(t * 19)
    max_talk = tk if k <= 2 else 0
    hero_talk = tk if k in (3, 4) else 0
    put(p, person("hero", view="side", face="serious", talk=hero_talk, rim=RIM, blink=AI.blink(t, 1)), 0.0, -2.3)
    if k <= 4:
        put(p, person("friend", view="side", face="determined" if k <= 2 else "sad", talk=max_talk, rim=RIM, arms="money" if k <= 2 else "down"), 1.0, -2.6, flip=True)
    else:  # отвернулся и больше не спрашивал
        put(p, person("friend", view="back", face="sad", rim=RIM), lerp(1.1, 1.6, eased(b, t, 5, 6)), -2.9)
    return svg_in(p, t), 0.0, 1.0


# ---------- 10. дети перестали спрашивать про солнце ----------
def drawing(t):
    K_ = K
    s = (f'<rect x="-330" y="-240" width="660" height="480" fill="#f4efe2" stroke="{K_}" stroke-width="8" transform="rotate(-4)"/>'
         f'<g transform="rotate(-4)"><circle cx="-170" cy="-110" r="70" fill="none" stroke="#f2b01e" stroke-width="16"/>'
         + "".join(f'<line x1="{-170 + 90 * math.cos(a):.0f}" y1="{-110 + 90 * math.sin(a):.0f}" x2="{-170 + 130 * math.cos(a):.0f}" y2="{-110 + 130 * math.sin(a):.0f}" stroke="#f2b01e" stroke-width="12" stroke-linecap="round"/>' for a in [i / 10 * math.tau for i in range(10)])
         + f'<path d="M-280 170 Q0 120 280 170" fill="none" stroke="#5aa83a" stroke-width="14"/>'
         f'<path d="M40 160 L40 40 L120 -30 L200 40 L200 160 Z" fill="none" stroke="#c0392b" stroke-width="12" stroke-linejoin="round"/>'
         + "".join(f'<g transform="translate({x} 140)"><circle cy="-70" r="16" fill="none" stroke="#2c6aa0" stroke-width="8"/><path d="M0 -54 L0 -10 M-22 -36 L22 -36 M0 -10 L-16 20 M0 -10 L16 20" stroke="#2c6aa0" stroke-width="8" stroke-linecap="round"/></g>' for x in (-120, -60, 0))
         + '</g>')
    return s


def s_kids(t, b, u):
    k = chunk_i(t, b)
    if k <= 2:  # рисунок солнца на одеяле, мелок
        w = eased(b, t, 0, 2)
        s = ('<defs><radialGradient id="kb" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#5a4a62"/><stop offset="1" stop-color="#15101a"/></radialGradient></defs>'
             '<rect width="1080" height="1920" fill="url(#kb)"/>')
        for i in range(12):
            s += f'<path d="M0 {i * 170} Q540 {i * 170 + 40} 1080 {i * 170}" fill="none" stroke="#3a2e44" stroke-width="10" opacity=".6"/>'
        s += f'<g transform="translate(540 900) scale({1.1 + 0.15 * ss(w):.3f})">{drawing(t)}</g>'
        s += f'<g transform="translate(760 1300) rotate(-30)"><rect x="-80" y="-16" width="160" height="32" rx="10" fill="#f2b01e" stroke="{K}" stroke-width="6"/><path d="M80 -16 L120 0 L80 16 Z" fill="#f2b01e" stroke="{K}" stroke-width="6"/></g>'
        return inner_svg(s), lerp(-1.5, 0.5, w), 1.0
    c = hand(I.Cam(-1.6, 0.9, lerp(0.2, -0.4, eased(b, t, 3, 4)), -0.2, 0.0, 900), t)
    p = bunker(c, fill=0.3, marks=30)
    for kk, (n, x) in enumerate(FAM[2:]):
        put(p, person(n, view="side", face="sad", sit=1.0, rim=RIM, blink=AI.blink(t, kk)), x, -3.25)
    return svg_in(p, t), 0.0, 1.0


# ---------- 11. солярка: счёт ----------
def s_fuel(t, b, u):
    k = chunk_i(t, b); cs = b[4]
    w = eased(b, t, 0, len(cs) - 1)
    c = hand(look(lerp(0.2, -0.2, ss(w)), 1.6, lerp(0.4, -0.9, ss(w)), -0.5, 1.75, -2.99, lerp(760, 1200, ss(w))), t, 0.6)
    level = 7260 - 6480 * ss(min(1.0, max(0.0, (t - cs[5][0]) / 1.6))) if k >= 5 else 7260
    p = I.techroom(c, t=t, fx={"light": 1.0}, gauge=(int(level), 7260))
    return p.svg(sky="#101014", particles=("dust", 40), vignette=0.72, grain=0, ptime=t), 0.0, 1.0


# ---------- 13. рация ночью ----------
def s_radio(t, b, u):
    c = hand(I.Cam(lerp(1.4, 1.5, u), 1.2, lerp(3.4, 2.6, ss(u)), 0.28, .04, 800), t)
    p = bunker(c, fill=0.2)
    put(p, person("hero", view="side", face="tired", arms="hold", rim="#9ad0ff", blink=AI.blink(t, 2)), 1.6, 1.0)
    rx, ry, _ = c.p(2.45, 1.0, 1.0); p.glow(2.45, 1.0, 1.1, 0.7, "#5aff9a", 0.35 + 0.1 * math.sin(t * 9))
    a = min(1.0, max(0.0, (t - b[4][-1][0]) * 3)) if chunk_i(t, b) >= 4 else 0.0
    bub = ""
    if chunk_i(t, b) >= 2:
        sc, op = pop(t, b[4][2][0])
        waves = "".join(f'<rect x="{30 + i * 22}" y="{60 - h:.0f}" width="12" height="{2 * h:.0f}" rx="6" fill="#3a8a5a"/>' for i, h in enumerate([6 + 26 * abs(math.sin(t * 23 + i * 1.7)) for i in range(13)]))
        bub = (f'<g opacity="{op:.2f}" transform="translate({rx - 40:.0f} {ry - 300:.0f}) scale({sc:.3f})"><path d="M0 0 L320 0 Q340 0 340 20 L340 100 Q340 120 320 120 L90 120 L40 160 L56 120 L20 120 Q0 120 0 100 Z" fill="#f6f1e6" stroke="#14110f" stroke-width="5"/>'
               f'{waves}</g>')
    return p.svg(sky="#05060a", particles=("dust", 30), ptime=t, vignette=0.8, grain=0, overlay='<rect width="1080" height="1920" fill="#06102a" opacity=".45"/>' + bub), 0.0, 1.0


# ---------- 14. решение: выходить, пока есть свет и еда ----------
def s_decide(t, b, u):
    c = hand(I.Cam(lerp(-0.2, -0.5, u), 1.25, lerp(1.2, 0.5, ss(u)), 0, .06, 820), t)
    p = bunker(c, fill=0.16)
    put(p, person("hero", view="front", face="thinking" if chunk_i(t, b) < 2 else "determined", arms="count", prop="notebook", rim=RIM, blink=AI.blink(t, 1)), -0.6, -2.2)
    return svg_in(p, t), 0.0, 1.0


# ---------- 15. утро: рюкзак, пятеро у лестницы ----------
def s_ladder(t, b, u):
    k = chunk_i(t, b)
    if k <= 1:  # рюкзак на полу, в него кладут фонарь, воду, тряпку
        w = eased(b, t, 0, 1)
        s = ('<defs><radialGradient id="lb" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="#5a4a3a"/><stop offset="1" stop-color="#120e0a"/></radialGradient></defs>'
             '<rect width="1080" height="1920" fill="url(#lb)"/>')
        s += (f'<path d="M300 1500 Q280 900 540 860 Q800 900 780 1500 Q540 1560 300 1500 Z" fill="#3e4a3a" stroke="{K}" stroke-width="9"/>'
              f'<path d="M330 1180 Q540 1140 750 1180 L760 1420 Q540 1460 320 1420 Z" fill="#344030" stroke="{K}" stroke-width="7"/>'
              f'<path d="M380 900 Q540 760 700 900" fill="#2a3428" stroke="{K}" stroke-width="9"/>')
        for i, (kind, x0) in enumerate((("bottle", 460), ("flash", 600), ("cloth", 520))):
            a = ss(min(1.0, max(0.0, w * 3 - i)))
            y = 600 + 300 * a
            if kind == "bottle":
                s += f'<g transform="translate({x0} {y:.0f}) scale(.8)"><path d="M-40 -60 L40 -60 L44 90 L-44 90 Z" fill="#bfe4f4" stroke="{K}" stroke-width="6"/><rect x="-16" y="-90" width="32" height="30" fill="#2c6aa0" stroke="{K}" stroke-width="5"/></g>'
            elif kind == "flash":
                s += f'<g transform="translate({x0} {y:.0f}) rotate(20)"><rect x="-22" y="-90" width="44" height="160" rx="10" fill="#3a3a3e" stroke="{K}" stroke-width="6"/><circle cy="-96" r="30" fill="#fffbe8" stroke="{K}" stroke-width="6"/></g>'
            else:
                s += f'<g transform="translate({x0} {y:.0f}) scale(.5) rotate(-10)">{S4.item("cloth")}</g>'
        return inner_svg(s), 0.0, 1.0
    c = hand(I.Cam(-0.3, 1.25, lerp(1.4, 1.0, eased(b, t, 2, 4)), 0, .1, 760), t)
    p = bunker(c)
    for n, x, f in (("grandpa", -2.2, "serious"), ("mom", -1.55, "worried"), ("girl", -1.0, "scared"), ("kid", -0.55, "scared"), ("friend", 0.15, "serious")):
        put(p, person(n, view="front", face=f, rim=RIM, blink=AI.blink(t, x)), x, -2.0)
    put(p, person("hero", view="back", arms="climb", step=1.0, t=t * 0.9, rim=RIM), 1.0, -3.2, lerp(0.3, 0.9, u))
    return svg_in(p, t), 0.0, 1.0


# ---------- 16. штурвал: три оборота, лязг ----------
def s_wheel(t, b, u):
    k = chunk_i(t, b); cs = b[4]
    e = 0.0
    if k >= 4:
        d = t - cs[4][0]; e = max(0.0, 1 - d / 0.5) ** 2
    c = I.Cam(HX, 1.6, HZ + 0.05, 0.0, 1.5, 820)
    c.vx += math.sin(t * 41) * 22 * e; c.vy += math.cos(t * 33) * 14 * e
    p = bunker(c, fill=1.0, marks=0)
    x, y, d = c.p(HX, HC - 0.03, HZ); R = 0.3 * c.f / (HC - 1.6)
    turns = 0.0
    if k >= 3:
        turns = min(3.0, (t - cs[3][0]) / max(0.3, cs[3][1] - cs[3][0]) * 3)
    ang = turns * 360
    wheel = (f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.0f})"><circle r="{R:.0f}" fill="none" stroke="{K}" stroke-width="34"/><circle r="{R:.0f}" fill="none" stroke="#c0392b" stroke-width="22"/>'
             + "".join(f'<line x1="0" y1="0" x2="{R * math.cos(a):.0f}" y2="{R * math.sin(a):.0f}" stroke="{K}" stroke-width="22"/><line x1="0" y1="0" x2="{R * math.cos(a):.0f}" y2="{R * math.sin(a):.0f}" stroke="#a8322a" stroke-width="12"/>' for a in (0, math.pi / 2, math.pi, 1.5 * math.pi))
             + f'<circle r="{R * .18:.0f}" fill="#5a5e62" stroke="{K}" stroke-width="8"/></g>')
    hands = ""
    if k >= 1:  # руки героя на штурвале снизу кадра
        for sg in (-1, 1):
            a = (math.pi * 0.9 if sg < 0 else math.pi * 0.1) + 0.12 * math.sin(math.radians(ang) * 4)   # руки держат обод слева и справа, перехватывают
            hx, hy = x + R * math.cos(a), y + R * math.sin(a)
            ex, ey = 540 + sg * 360, 2000
            hands += (f'<path d="M{ex} {ey} L{hx:.0f} {hy:.0f}" stroke="{K}" stroke-width="130" stroke-linecap="round"/><path d="M{ex} {ey} L{hx:.0f} {hy:.0f}" stroke="#b8322a" stroke-width="116" stroke-linecap="round"/>'
                      f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="56" fill="#e6d8c0" stroke="{K}" stroke-width="7"/>')
    dust = ""
    if e > 0.05:
        rnd = random.Random(int(t * 4))
        dust = "".join(f'<circle cx="{x + rnd.uniform(-300, 300):.0f}" cy="{y + rnd.uniform(-100, 700) * (1 - e):.0f}" r="{rnd.uniform(3, 7):.1f}" fill="#d8cdb8" opacity="{e:.2f}"/>' for _ in range(40))
        dust += f'<rect width="1080" height="1920" fill="#fff" opacity="{0.25 * e:.2f}"/>'
    p.top.append(wheel + hands + dust)
    return svg_in(p, t, 30), 0.0, 1.0


# ---------- 17-18. свет: но это не солнце ----------
def s_light(t, b, u):
    k = chunk_i(t, b)
    f = lerp(1000, 1150, ss(u))
    c = I.Cam(1.0, 1.4, -2.35, 0, 1.3, f)
    p = I.bunker_up(c, outside="ash")
    flash = max(0.0, 1 - (t - b[1]) / 1.4)
    ov = f'<rect width="1080" height="1920" fill="#fff" opacity="{0.9 * flash:.2f}"/>'
    return p.svg(sky="#0c0a0a", particles=("ash", 70), ptime=t, vignette=0.6, grain=0, overlay=ov), 0.0, 1.0


def s_end(t, b, u):
    c = I.Cam(1.0, 1.4, -2.35, 0, 1.3, 1150)
    p = I.bunker_up(c, outside="ash")
    return p.svg(sky="#0c0a0a", particles=("ash", 70), ptime=t, vignette=0.6, grain=0), 0.0, 1.0


SCENES = dict(hook=s_hook, knock=s_knock, six=s_six, count=s_count, three=s_three, air=s_air, toilet=s_toilet, theft=s_theft, max=s_max,
              kids=s_kids, fuel=s_fuel, gen=S4.s_gen, radio=s_radio, decide=s_decide, ladder=s_ladder, wheel=s_wheel, light=s_light, end=s_end)


def overlays_for(t, b):
    name = b[0]; cs = b[4]; T1 = b[2]; ov = ""
    if name == "hook":
        ov += PILL(t, cs[2][0], T1, "ЕДА: 1 280 ПОРЦИЙ", "w", 1) + PILL(t, cs[3][0], T1, "= 71 ДЕНЬ", "r", 2)
    if name == "knock" and len(cs) > 3:
        ov += PILL(t, cs[3][0], cs[4][0], "3 ДНЯ", "r", 1)
    if name == "six":
        ov += PILL(t, cs[0][0], T1, "6 ЧЕЛОВЕК", "w", 1)
    if name == "three":
        ov += CARD(t, cs[2][0], cs[4][0], "drop", 300, 820, 1.2, "3 ДНЯ") + CARD(t, cs[3][0], cs[4][0], "can", 780, 820, 1.2, "3 НЕД")
        ov += PILL(t, cs[4][0], cs[5][0], "ВОДА: СКВАЖИНА ✓", "w", 1) + PILL(t, cs[5][0], T1, "ЕДА: 71 ДЕНЬ", "r", 1)
    if name == "air" and len(cs) > 5:
        ov += PILL(t, cs[3][0], cs[7][0], "ФВУ ВРУЧНУЮ", "y", 1)
    if name == "theft":
        ov += PILL(t, cs[1][0], cs[3][0], "−12 БАНОК", "r", 1)
    if name == "max":
        ov += PILL(t, cs[0][0], cs[3][0], "«ДАВАЙ ВЫЙДЕМ»", "w", 1) + PILL(t, cs[4][0], cs[5][0], "«РАНО»", "r", 2)
    if name == "fuel" and len(cs) > 9:
        ov += PILL(t, cs[1][0], T1, "БАК: 7 260 Л", "w", 1) + PILL(t, cs[3][0], T1, "12 Л В СУТКИ", "w", 2)
        ov += PILL(t, cs[5][0], cs[7][0], "540 × 12 = 6 480", "y", 3) + PILL(t, cs[7][0], T1, "780 ÷ 12 = 65 ДНЕЙ", "r", 3)
    if name == "gen":
        ov += PILL(t, cs[2][0], T1, "МАСЛО ДЛЯ ЗАМЕНЫ: 0 Л", "r", 1)
    if name == "decide":
        ov += PILL(t, cs[2][0], T1, "СВЕТ: 65 ДНЕЙ", "w", 1) + PILL(t, cs[4][0], T1, "ЕДА: 71 ДЕНЬ", "w", 2)
        if len(cs) > 7:
            ov += PILL(t, cs[7][0], T1, "ВЫХОДИТЬ СЕЙЧАС", "r", 3)
    if name == "wheel" and len(cs) > 3:
        cnt = min(3, 1 + int((t - cs[3][0]) / max(0.3, cs[3][1] - cs[3][0]) * 3)) if t >= cs[3][0] else 0
        if cnt:
            ov += PILL(t, cs[3][0], T1, f"ОБОРОТ {cnt} ИЗ 3", "y", 1)
    if name == "end":
        sc, op = pop(t, cs[0][0])
        ov += f'<g opacity="{op:.2f}" transform="translate(540 420) scale({sc:.3f})"><rect x="-430" y="-110" width="860" height="220" rx="36" fill="#0e0f14" opacity=".85"/><text x="0" y="30" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="90" fill="#f2c94c">ВЫХОДИТЬ?</text></g>'
        if t > cs[-1][0]:
            sc2, op2 = pop(t, cs[-1][0]); pulse = 1 + 0.04 * math.sin(t * 6)
            ov += (f'<g opacity="{op2:.2f}" transform="translate(540 1540) scale({sc2 * pulse:.3f})"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57" stroke="{K}" stroke-width="6"/>'
                   f'<text x="-180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
                   f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a" stroke="{K}" stroke-width="6"/><text x="180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')
    return ov


WHIP_AT = [BEAT[n][1] for n in ("six", "count", "three", "toilet", "theft", "kids", "fuel", "radio", "decide")]
FLASH_AT = [BEAT["wheel"][4][-1][0] if len(BEAT["wheel"][4]) > 4 else BEAT["wheel"][2]]
DIP = [(BEAT["knock"][1], 0.35), (BEAT["ladder"][1], 0.4)]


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
            over += f'<rect width="1080" height="1920" fill="#fff" opacity="{0.6 * (1 - d / 0.18):.2f}"/>'
    for c0, dur in DIP:
        d = abs(t - c0)
        if d < dur:
            over += f'<rect width="1080" height="1920" fill="#000" opacity="{1 - d / dur:.2f}"/>'
    if over:
        i = svg.rfind("</svg>"); svg = svg[:i] + over + svg[i:]
    return svg


def SFX():
    T = P.TOTAL; B = BEAT; ev = []
    ev.append((0.0, "hum", 0.045, T, 50))  # вентиляция и бункер всё время, тихо
    cs = B["knock"][4]
    if len(cs) > 3:
        t_ = cs[2][0]
        while t_ < cs[4][0]:
            ev.append((t_, "thud", 0.7)); t_ += 0.7
    cs = B["three"][4]
    if len(cs) > 4:
        ev += [(cs[4][0] + 0.1 + i * 0.33, "drip", 0.12) for i in range(4)]
    cs = B["air"][4]
    if len(cs) > 6:
        ev.append((cs[2][0], "crank", 0.14, cs[7][0] - cs[2][0]))
        ev.append((cs[7][0] - 0.1, "whoosh", 0.12))
    b = B["toilet"]; ev.append((b[4][1][0], "drop", 0.2))
    cs = B["theft"][4]
    if len(cs) > 6:
        ev.append((cs[5][0] + 0.3, "clank", 0.18))
    cs = B["fuel"][4]; ev.append((B["fuel"][1], "hum", 0.06, B["fuel"][2] - B["fuel"][1], 38))
    b = B["gen"]; t_ = b[1]
    while t_ < b[2]:
        ev.append((t_, "knock_gen", 0.28)); t_ += 0.62
    ev.append((b[1], "hum", 0.08, b[2] - b[1], 38))
    b = B["radio"]; ev.append((b[1], "hiss", 0.1, b[2] - b[1]))
    cs = B["ladder"][4]
    ev += [(cs[0][0] + 0.2 + i * 0.5, "drop", 0.2) for i in range(3)]
    ev += [(cs[2][0] + 0.3 + i * 0.4, "step_metal", 0.12) for i in range(4)]
    cs = B["wheel"][4]
    if len(cs) > 4:
        ev += [(cs[3][0] + i * (cs[3][1] - cs[3][0]) / 3, "creak", 0.14, 0.5) for i in range(3)]
        ev.append((cs[4][0], "clank", 0.5)); ev.append((cs[4][0] + 0.05, "boom", 0.3))
    b = B["light"]; ev.append((b[1], "wind", 0.1, P.TOTAL - b[1]))
    ev.append((B["light"][4][2][0] if len(B["light"][4]) > 2 else b[1], "boom", 0.25))
    ev.append((B["end"][4][-1][0], "boom", 0.2))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
