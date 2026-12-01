#!/usr/bin/env python3
"""Сцены части 4. Каждая сцена: f(t, beat, u) -> (svg кадра, крен камеры, зум). Картинка всегда показывает то,
что звучит в эту секунду: сцены переключают план по номеру куска речи (chunk_i)."""
import math, random
import illus as I, char as C
import a_illus as AI
import p4core as P
from p4core import look, hand, lerp, ss, chunk_i, u_of, inner_svg, esc, pop, K, M, FONT, BEAT

# старые сцены a_illus используем только как картинку: их подписи и плашки выключены
AI.caption = lambda t: ""
AI.pill = lambda *a, **k: ""
AI.card = lambda *a, **k: ""
AI.label_place = lambda *a, **k: ""
AI.whip = lambda svg, t: svg
PILL, CARD = P.PILL, P.CARD

RIM_OUT = "#d8b090"
SKY_OUT = "#3a322e"
HATCH = (-3.4, 1.6)
_r = random.Random(40); NW, ND = _r.uniform(6, 8), _r.uniform(6, 7.5)   # фундамент соседского дома (-15, -24), как в illus.wasteland
RX, RY, RZ = -13.0, 0.35, -24.9                                       # ящик с рацией на краю фундамента
GAR = (-14.0, -10.0, -12.5, -8.0)                                     # гараж соседа: x0, x1, z0, z1, ворота на восток (x = -10)


def put(pic, svg, X, Z, Y=0.0, flip=False, dz=0.0):
    return AI.put(pic, svg, X, Z, Y, flip, dz)


def put_in_hatch(pic, svg, X, Z, Y, hx=1.0, hz=-3.0, Hc=2.8, r=0.42):
    """Герой на лестнице в люке, вид из бункера: ниже потолка виден весь, выше только через проём люка
    (дальше его закрывают стенки трубы). Так он уходит в трубу и пропадает, а на спуске появляется по частям."""
    c = pic.cam
    x, y, d = c.p(X, Y, Z)
    g = C.place(svg, x, y, c.f / d * M)
    ly = c.p(X, Hc, Z)[1]
    hole = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in (c.p(hx + math.cos(a) * r, Hc, hz + math.sin(a) * r) for a in [k_ / 48 * math.tau for k_ in range(48)]))
    cid = C.uid("hh")
    pic.raw(d, f'<clipPath id="{cid}"><rect x="-2000" y="{ly:.1f}" width="6000" height="8000"/><polygon points="{hole}"/></clipPath><g clip-path="url(#{cid})">{g}</g>')


def person(name, **kw):
    return C.person(name, **kw)


def eased(b, t, k0, k1=None):
    """Доля внутри куска речи k0..k1 (по времени)."""
    cs = b[4]; t0 = cs[k0][0]; t1 = cs[k1][1] if k1 is not None else cs[k0][1]
    return max(0.0, min(1.0, (t - t0) / max(0.01, t1 - t0)))


def out_svg(pic, t, n=220, dof=None, overlay=""):
    return pic.svg(sky=SKY_OUT, particles=("ash", n), ptime=t, vignette=0.6, grain=0, dof=dof, overlay=overlay)


# ---------- рация в руинах ----------
def radio_objs(pic, t, amp=0.0):
    c = pic.cam
    # ящик из досок
    dcen = lambda X, Y, Z: c.p(X, Y, Z)[2]
    d_crate = dcen(RX, RY + 0.22, RZ)
    pic.box(RX - 0.36, RX + 0.36, RY, RY + 0.44, RZ - 0.26, RZ + 0.26, "#6e5238", top="#80603e", depth=d_crate)
    for k in range(1, 3):
        y = RY + 0.44 * k / 3; A, B = c.p(RX - 0.36, y, RZ + 0.262), c.p(RX + 0.36, y, RZ + 0.262)
        pic.raw(A[2] - 0.02, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{K}" stroke-width="{max(1, 0.012 * c.f / A[2]):.1f}" opacity=".7"/>')
    # пепел на ящике
    pic.poly([(RX - 0.34, RY + 0.442, RZ - 0.24), (RX + 0.1, RY + 0.442, RZ - 0.25), (RX + 0.34, RY + 0.442, RZ + 0.1), (RX - 0.2, RY + 0.442, RZ + 0.24)], "#b4ab9c", stroke=False, emissive=True, op=.8)
    # корпус рации
    y0 = RY + 0.44; x0, x1 = RX - 0.24, RX + 0.24; zf = RZ + 0.13
    pic.box(x0, x1, y0, y0 + 0.26, RZ - 0.13, zf, "#3e4339", top="#4c5246", side="#30342c", depth=d_crate - 0.06)
    d0 = d_crate - 0.07

    def q(x, y):
        return c.p(RX + x, y0 + y, zf + 0.002)
    sc = c.f / d0
    s = ""
    # решётка динамика слева
    gx, gy, _ = q(-0.12, 0.13)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j <= 10:
                s += f'<circle cx="{gx + i * 0.016 * sc:.1f}" cy="{gy + j * 0.016 * sc:.1f}" r="{0.0052 * sc:.1f}" fill="#16181a"/>'
    s += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{0.068 * sc:.1f}" fill="none" stroke="{K}" stroke-width="{max(1, 0.006 * sc):.1f}"/>'
    # шкала частот: тёплое стекло, стрелка
    a, b2 = q(0.0, 0.2), q(0.2, 0.12)
    glow = 0.75 + 0.25 * math.sin(t * 9) * 0.3
    s += f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b2[0] - a[0]:.1f}" height="{b2[1] - a[1]:.1f}" rx="{0.01 * sc:.1f}" fill="#e8a63a" opacity="{glow:.2f}" stroke="{K}" stroke-width="{max(1, .006 * sc):.1f}"/>'
    for k in range(9):
        xx = a[0] + (b2[0] - a[0]) * (k + 0.5) / 9
        s += f'<line x1="{xx:.1f}" y1="{a[1] + 2:.1f}" x2="{xx:.1f}" y2="{a[1] + (b2[1] - a[1]) * (0.35 if k % 2 else 0.55):.1f}" stroke="#5a3a10" stroke-width="{max(1, .003 * sc):.1f}"/>'
    nx = a[0] + (b2[0] - a[0]) * (0.62 + 0.01 * math.sin(t * 2.3))
    s += f'<line x1="{nx:.1f}" y1="{a[1]:.1f}" x2="{nx:.1f}" y2="{b2[1]:.1f}" stroke="#c0281e" stroke-width="{max(1.2, .005 * sc):.1f}"/>'
    # ручки
    for xk in (0.04, 0.15):
        kq = q(xk, 0.06); s += (f'<circle cx="{kq[0]:.1f}" cy="{kq[1]:.1f}" r="{0.026 * sc:.1f}" fill="#202224" stroke="{K}" stroke-width="{max(1, .005 * sc):.1f}"/>'
                               f'<line x1="{kq[0]:.1f}" y1="{kq[1]:.1f}" x2="{kq[0] + 0.02 * sc * math.cos(t * 0.3 + xk * 20):.1f}" y2="{kq[1] - 0.02 * sc * math.sin(1 + xk * 20):.1f}" stroke="#c8c8c0" stroke-width="{max(1, .004 * sc):.1f}"/>')
    # светодиод: мигает, с голосом горит ровно и ярче
    lq = q(0.2, 0.22); on = amp > 0.05 or (t * 1.6) % 1 < 0.5
    s += f'<circle cx="{lq[0]:.1f}" cy="{lq[1]:.1f}" r="{0.011 * sc:.1f}" fill="{"#7dff8a" if on else "#1e4a24"}" stroke="{K}" stroke-width="{max(1, .003 * sc):.1f}"/>'
    pic.raw(d0, s)
    if on:
        pic.glow(RX + 0.2, y0 + 0.22, zf + 0.01, 0.12 + 0.12 * amp, "#7dff8a", 0.55 + 0.4 * amp)
    pic.glow(RX + 0.1, y0 + 0.16, zf + 0.01, 0.22, "#ffb040", 0.25)
    # антенна
    A, B = c.p(RX + 0.2, y0 + 0.26, RZ - 0.08), c.p(RX + 0.26, y0 + 1.25, RZ - 0.12)
    pic.raw(A[2] - 0.05, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{K}" stroke-width="{max(1.5, 0.014 * c.f / A[2]):.1f}" stroke-linecap="round"/>'
                        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="#8a9096" stroke-width="{max(1, 0.007 * c.f / A[2]):.1f}" stroke-linecap="round"/>')
    # автомобильный аккумулятор рядом на фундаменте: старый, в пепле
    bx0, bx1, bz0, bz1 = RX + 0.56, RX + 0.88, RZ - 0.1, RZ + 0.1
    pic.box(bx0, bx1, RY, RY + 0.2, bz0, bz1, "#26282a", top="#9c9486", side="#1c1e20", depth=dcen((bx0 + bx1) / 2, RY + 0.1, (bz0 + bz1) / 2))
    db = dcen((bx0 + bx1) / 2, RY + 0.1, (bz0 + bz1) / 2) - 0.01; sb = c.f / c.p((bx0 + bx1) / 2, RY + 0.1, bz1)[2]
    lab = c.p(bx0 + 0.03, RY + 0.15, bz1 + 0.002); lab2 = c.p(bx1 - 0.03, RY + 0.06, bz1 + 0.002)
    pic.raw(db, f'<rect x="{lab[0]:.1f}" y="{lab[1]:.1f}" width="{lab2[0] - lab[0]:.1f}" height="{lab2[1] - lab[1]:.1f}" fill="#c8a03a" opacity=".55"/>')
    term = {}
    for nm, xx, col in (("p", bx0 + 0.06, "#c0281e"), ("n", bx1 - 0.06, "#1a1a1a")):
        tq = c.p(xx, RY + 0.215, (bz0 + bz1) / 2); term[nm] = tq
        pic.raw(tq[2] - 0.03, f'<rect x="{tq[0] - 0.02 * sb:.1f}" y="{tq[1] - 0.02 * sb:.1f}" width="{0.04 * sb:.1f}" height="{0.03 * sb:.1f}" rx="{0.006 * sb:.1f}" fill="{col}" stroke="{K}" stroke-width="{max(1, .004 * sb):.1f}"/>')
    # провода: новые, блестящие, без пепла (их кто-то недавно подключил)
    end = {"p": c.p(x1 - 0.02, y0 + 0.05, RZ + 0.05), "n": c.p(x1 - 0.02, y0 + 0.09, RZ + 0.02)}
    for nm, col, hl in (("p", "#e3261a", "#ffb0a0"), ("n", "#141414", "#8a8a8a")):
        A, B = term[nm], end[nm]; w = max(2, 0.014 * c.f / A[2])
        mx, my = (A[0] + B[0]) / 2 + 0.05 * sb * (1 if nm == "p" else 0.6), max(A[1], B[1]) + 0.06 * sb
        d = f"M{A[0]:.1f} {A[1]:.1f} Q{mx:.1f} {my:.1f} {B[0]:.1f} {B[1]:.1f}"
        pic.raw(min(A[2], B[2]) - 0.06, f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w + 3:.1f}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.1f}" stroke-linecap="round"/>'
                                         f'<path d="{d}" fill="none" stroke="{hl}" stroke-width="{max(1, w * .25):.1f}" stroke-linecap="round" opacity=".8" transform="translate(0 {-w * .25:.1f})"/>')
        pic.raw(A[2] - 0.07, f'<path d="M{A[0] - 0.025 * sb:.1f} {A[1] - 0.02 * sb:.1f} l{0.05 * sb:.1f} 0 l{-0.01 * sb:.1f} {0.035 * sb:.1f} l{-0.03 * sb:.1f} 0 Z" fill="{col}" stroke="{K}" stroke-width="{max(1, .004 * sb):.1f}"/>')


def radio_shot(t, cam, amp=0.0, people=(), focus=None, k=1.1):
    clear = ((RX, RZ, 1.4),)
    pic = I.wasteland(cam, t, clear=clear, gres=0.5)
    radio_objs(pic, t, amp)
    for (svg, X, Z, Y, fl) in people:
        put(pic, svg, X, Z, Y, fl)
    f_ = focus if focus is not None else math.dist((cam.x, cam.y, cam.z), (RX, RY + 0.5, RZ))
    return out_svg(pic, t, 120, dof=(f_, k))


def radio_cam(ang, dist, h, tx=0.0, ty=0.55, f=900):
    return look(RX + tx + math.sin(ang) * dist, RY + h, RZ + math.cos(ang) * dist, RX + tx, RY + ty, RZ, f)


# ---------- 1. крючок ----------
def s_hook(t, b, u):
    k = chunk_i(t, b)
    if k <= 1:  # «Снаружи можно продержаться двадцать минут»: герой в снаряжении смотрит на город
        w = eased(b, t, 0, 1)
        c = hand(I.Cam(lerp(1.7, 1.45, ss(w)), 1.2, lerp(2.6, 1.6, ss(w)), -0.04, 0.0, 720, 540, 860), t)
        pic = I.wasteland(c, t, clear=((0.9, -2.0, 0.8),), gres=0.5)
        put(pic, person("hero_out", view="back", rim=RIM_OUT, t=t), 0.9, -2.0)
        return out_svg(pic, t, 240), 0.0, 1.0
    w = eased(b, t, 2, 5)
    return radio_shot(t, radio_cam(lerp(-0.45, 0.05, ss(w)), lerp(1.35, 1.0, ss(w)), 0.8)), -1.0 * (1 - w), 1.0


# ---------- 2. выход из люка ----------
def ring_clip(cam, hx, hz, y, r):
    pts = [cam.p(hx + math.cos(a) * r, y, hz + math.sin(a) * r) for a in [k_ / 48 * math.tau for k_ in range(48)]]
    cy = sum(p_[1] for p_ in pts) / 48
    cid = C.uid("hc")
    poly = " ".join(f"{p_[0]:.1f},{p_[1]:.1f}" for p_ in pts)
    return cid, f'<clipPath id="{cid}"><rect x="-2000" y="-4000" width="6000" height="{4000 + cy:.1f}"/><polygon points="{poly}"/></clipPath>'


def s_climb(t, b, u):
    k = chunk_i(t, b)
    if k == 0:  # снизу: открытый люк, серый свет, герой лезет, семья смотрит
        w = eased(b, t, 0)
        I.FILL, I.CAL_MARKS = 0.2, 35
        c = hand(I.Cam(-0.3, 1.1, 1.4, 0.04, 0.22 + 0.05 * w, 760), t)
        p = I.bunker(c, hatch_open=True, dim=True, lived=True)
        for n, x, f in (("grandpa", -2.2, "worried"), ("mom", -1.55, "worried"), ("girl", -1.0, "scared"), ("kid", -0.55, "scared"), ("friend", 0.15, "serious")):
            put(p, person(n, view="front", face=f, rim="#c8c0b0", blink=AI.blink(t, x)), x, -2.0)
        put_in_hatch(p, person("hero", view="back", arms="climb", step=1.0, t=t * 0.9, rim="#c8c0b0"), 1.0, -3.2, lerp(0.7, 2.6, ss(w)))
        p.glow(1.0, 2.6, -3.0, 1.4, "#d8d4c8", 0.5)
        I.FILL, I.CAL_MARKS = 1.0, 22
        return p.svg(sky="#101014", particles=("dust", 60), vignette=0.7, grain=0, ptime=t), 0.0, 1.0
    w = eased(b, t, 1, 2)
    hx, hz = HATCH
    c = hand(look(-2.0, 0.7, 4.0, -3.3, 0.95, 1.4, 820, 540, 1000), t, 0.6)
    pic = I.wasteland(c, t, clear=((hx, hz, 0.9),), gres=0.5)
    Y = lerp(-1.45, 0.17, ss(min(1, w * 1.4)))
    svg = person("hero", view="front", face="shocked" if w > 0.5 else "worried", arms="climb" if w < 0.7 else "down", t=t * 0.9, rim=RIM_OUT, blink=AI.blink(t, 2))
    x, y, d = c.p(hx, Y, hz)
    g = C.place(svg, x, y, c.f / d * M)
    cid, cp = ring_clip(c, hx, hz, 0.17, 0.42)
    pic.raw(d - 0.3, f'{cp}<g clip-path="url(#{cid})">{g}</g>')
    return out_svg(pic, t, 240), 0.0, 1.0 + 0.03 * w


# ---------- 3. общий план ----------
def s_wide(t, b, u):
    c = hand(I.Cam(lerp(-1.9, -1.3, ss(u)), lerp(1.35, 2.9, ss(u)), lerp(4.6, 3.4, ss(u)), 0.0, lerp(0.0, -0.07, ss(u)), 600, 540, 820), t, 0.5)
    pic = I.wasteland(c, t, clear=((0.9, -0.4, 0.7),), gres=0.5)
    put(pic, person("hero", view="back", rim=RIM_OUT, t=t), 0.9, -0.4)
    ov = ""
    k = chunk_i(t, b)
    if k >= 3:  # «падает пепел»: крупные хлопья у самой камеры
        rnd = random.Random(5)
        for i in range(26):
            x0 = rnd.uniform(0, 1080); sp = rnd.uniform(120, 260); y = (rnd.uniform(0, 1920) + sp * t) % 2000 - 40
            x = x0 + 30 * math.sin(t * 1.3 + i); r = rnd.uniform(6, 14)
            ov += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.1f}" ry="{r * .6:.1f}" transform="rotate({(t * 90 + i * 40) % 360:.0f} {x:.0f} {y:.0f})" fill="#d4ccbe" opacity=".75"/>'
    return out_svg(pic, t, 300, overlay=f'<g filter="url(#flk)">{ov}</g><defs><filter id="flk"><feGaussianBlur stdDeviation="2"/></filter></defs>' if ov else ""), 0.0, 1.0


# ---------- 4. дом деда ----------
def s_house(t, b, u):
    c = hand(look(2.4, 1.45, -1.2, lerp(6.6, 8.3, ss(u)), lerp(2.0, 3.0, ss(u)), -9.6, lerp(700, 780, ss(u)), 540, 900), t)
    pic = I.wasteland(c, t, clear=((3.2, -4.2, 0.6),), gres=0.5)
    put(pic, person("hero", view="back", rim=RIM_OUT, t=t), 3.2, -4.2)
    return out_svg(pic, t, 220), 0.0, 1.0


# ---------- 5. дома соседей и память о заборе ----------
def s_neigh(t, b, u):
    k = chunk_i(t, b)
    if k <= 1 or (k == 2 and eased(b, t, 2) < 0.5):
        w = eased(b, t, 0, 2)
        c = hand(look(0.4, 1.5, -2.6, lerp(-14.0, -19.0, ss(w)), 2.2, lerp(-24.0, -32.0, ss(w)), 760, 540, 900), t)
        pic = I.wasteland(c, t, gres=0.5)
        return out_svg(pic, t, 220), 0.0, 1.0
    # вспышка памяти: год назад соседи машут через забор (кадр из второй части), сепия и дрожь плёнки
    w = eased(b, t, 2, 3)
    c = AI.cam(*AI.kv([(0, (-2.2, 1.5, 4.2, 0.55, 0.03, 820)), (1, (-2.0, 1.45, 3.6, 0.6, 0.03, 820))], w))
    p = I.village(c); rim = "#fff0c0"
    for n, x, z, off in (("n1", 3.3, -1.9, 0.3), ("n2", 4.3, -2.3, 0.8), ("n3", 2.4, -2.1, 1.4)):
        put(p, person(n, view="front", face="happy", arms="wave", t=t + off, blink=AI.blink(t, off), rim=rim), x, z)
    fl = 0.9 + 0.1 * math.sin(t * 47)
    body = p.svg(sky="#9cc4e0", particles=None, vignette=0.5, grain=0)
    sep = ('<filter id="sep"><feColorMatrix values=".39 .77 .19 0 0  .35 .69 .17 0 0  .27 .53 .13 0 0  0 0 0 1 0"/></filter>')
    svg = inner_svg(f'<g filter="url(#sep)" opacity="{fl:.2f}">{body}</g><rect width="1080" height="1920" fill="#3a2a1a" opacity=".18"/>', sep)
    return svg, 1.5 * math.sin(t * 2), 1.02


# ---------- 6. город ----------
def s_city(t, b, u):
    c = hand(look(1.0, 1.7, 4.0, lerp(-30, 30, ss(u)), 22, -330, lerp(2300, 2900, ss(u)), 540, 1000), t, 0.4)
    pic = I.wasteland(c, t * 4, gres=0.5)
    return out_svg(pic, t, 160), 0.0, 1.0


# ---------- 7. плохо ----------
def s_dizzy(t, b, u):
    c = hand(I.Cam(1.0 + 0.15 * math.sin(t * 0.9), 1.4, 3.4, 0.03 * math.sin(t * 1.3), 0.0, 760, 540, 860), t, 2.0)
    pic = I.wasteland(c, t, clear=((1.0, 0.8, 0.7),), gres=0.5)
    put(pic, person("hero", view="front", face="anxious" if u < 0.5 else "tired", arms="head", rim=RIM_OUT, blink=AI.blink(t, 1)), 1.0, 0.8)
    base = out_svg(pic, t, 220)
    beat = max(0.0, math.sin(t * 2 * math.pi * 1.25)) ** 6  # стук в висках
    a = 0.25 + 0.2 * math.sin(t * 2.1); dx = 22 * math.sin(t * 1.7); bl = 1.5 + 4 * beat
    body = (f'<g id="dz" filter="url(#dzb)">{base}</g><use href="#dz" transform="translate({dx:.1f} {6 * math.sin(t * 1.3):.1f})" opacity="{a:.2f}"/>'
            f'<rect width="1080" height="1920" fill="url(#hb)" opacity="{0.35 + 0.5 * beat:.2f}"/>')
    defs = (f'<filter id="dzb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="{bl:.1f}" edgeMode="duplicate"/></filter>'
            '<radialGradient id="hb" cx="50%" cy="50%" r="70%"><stop offset=".45" stop-color="#3a0000" stop-opacity="0"/><stop offset="1" stop-color="#3a0606" stop-opacity=".9"/></radialGradient>')
    return inner_svg(body, defs), 3.0 * math.sin(t * 1.1), 1.04 + 0.02 * math.sin(t * 1.6)


# ---------- 8. почему: схема ----------
def s_explain(t, b, u):
    k = chunk_i(t, b); HY = 980
    s = ('<defs><linearGradient id="esky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1b19"/><stop offset="1" stop-color="#6a5e52"/></linearGradient>'
         '<linearGradient id="esoil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3e34"/><stop offset="1" stop-color="#2a221c"/></linearGradient>'
         '<filter id="eb"><feGaussianBlur stdDeviation="9"/></filter><filter id="eb2"><feGaussianBlur stdDeviation="3"/></filter></defs>')
    s += f'<rect width="1080" height="{HY}" fill="url(#esky)"/>'
    # город на горизонте: огрызки домов, пламя (кусок 0)
    rnd = random.Random(3); bx = 40
    while bx < 1040:
        w = rnd.uniform(40, 80); h = rnd.uniform(40, 170)
        s += f'<path d="M{bx:.0f} {HY} L{bx:.0f} {HY - h:.0f} L{bx + w * .3:.0f} {HY - h * rnd.uniform(.7, 1):.0f} L{bx + w * .6:.0f} {HY - h * rnd.uniform(.5, 1):.0f} L{bx + w:.0f} {HY - h * .8:.0f} L{bx + w:.0f} {HY} Z" fill="#2c2622" stroke="{K}" stroke-width="2"/>'
        bx += w + rnd.uniform(4, 20)
    fire = 1.0 if k == 0 else 0.35
    for i in range(9):
        x = 80 + i * 115 + 20 * math.sin(i * 3); hh = 70 + 30 * math.sin(t * 7 + i * 2)
        s += f'<path d="M{x - 26} {HY} Q{x - 30} {HY - hh * .5:.0f} {x} {HY - hh:.0f} Q{x + 30} {HY - hh * .5:.0f} {x + 26} {HY} Z" fill="#ff7a1a" opacity="{0.8 * fire:.2f}"/>'
        s += f'<path d="M{x - 12} {HY} Q{x - 12} {HY - hh * .35:.0f} {x} {HY - hh * .6:.0f} Q{x + 12} {HY - hh * .35:.0f} {x + 12} {HY} Z" fill="#ffd04a" opacity="{0.9 * fire:.2f}"/>'
    # дым от города вверх
    for i in range(6):
        x = 120 + i * 170
        for j in range(8):
            yy = HY - 120 - j * 90 - (t * 40 + i * 30) % 90; r = 50 + j * 16
            s += f'<circle cx="{x + j * 22 + 10 * math.sin(t + j):.0f}" cy="{yy:.0f}" r="{r}" fill="#1a1715" opacity="{0.22 * (1 - j / 9):.2f}" filter="url(#eb)"/>'
    # земля в разрезе: почва, слой торфа с тлеющими очагами (куски 1-2)
    s += f'<rect y="{HY}" width="1080" height="{1920 - HY}" fill="url(#esoil)"/>'
    s += f'<path d="M0 {HY} ' + " ".join(f"L{x} {HY + 6 * math.sin(x / 50):.0f}" for x in range(0, 1081, 40)) + f' L1080 {HY + 30} L0 {HY + 30} Z" fill="#5a4c40"/>'
    PY = HY + 170
    s += f'<rect y="{PY}" width="1080" height="190" fill="#2e2016"/>'
    s += f'<text x="40" y="{PY + 50}" font-family="{FONT}" font-weight="800" font-size="34" fill="#c8a070" opacity="{min(1, max(0, (t - b[4][1][0]) * 3)):.2f}">ТОРФ</text>'
    glow = 1.0 if 1 <= k <= 2 else (0.55 if k > 2 else 0.0)
    rnd = random.Random(8)
    for i in range(22):
        x = rnd.uniform(30, 1050); y = rnd.uniform(PY + 30, PY + 170); r = rnd.uniform(14, 34)
        fl = 0.6 + 0.4 * math.sin(t * rnd.uniform(3, 7) + i)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 1.6:.0f}" ry="{r:.0f}" fill="#ff6a1a" opacity="{0.55 * glow * fl:.2f}" filter="url(#eb2)"/>'
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * .6:.0f}" ry="{r * .35:.0f}" fill="#ffd060" opacity="{0.8 * glow * fl:.2f}"/>'
    # трещины, из них струйки дыма к поверхности
    for i, x in enumerate((180, 420, 650, 900)):
        s += f'<path d="M{x} {PY} l-10 -50 l14 -40 l-8 -40 l6 -40" fill="none" stroke="#1a140f" stroke-width="5"/>'
        if glow > 0:
            for j in range(6):
                ph = (t * 0.6 + j / 6 + i * 0.3) % 1
                s += f'<circle cx="{x + 12 * math.sin(ph * 6 + i):.0f}" cy="{HY - ph * 260:.0f}" r="{10 + ph * 34:.0f}" fill="#3a3430" opacity="{0.5 * glow * (1 - ph):.2f}" filter="url(#eb2)"/>'
    # дым и угарный газ у земли (куски 3-4): молекулы CO
    if k >= 3:
        a = min(1.0, (t - b[4][3][0]) * 2.5)
        s += f'<rect y="{HY - 300}" width="1080" height="300" fill="#5a524a" opacity="{0.35 * a:.2f}" filter="url(#eb)"/>'
        rnd = random.Random(12)
        for i in range(14):
            x = (rnd.uniform(0, 1080) + t * rnd.uniform(15, 40)) % 1120 - 20; y = HY - 40 - rnd.uniform(0, 260) + 10 * math.sin(t * 1.5 + i)
            s += (f'<g opacity="{a * (0.55 if k >= 5 else 1):.2f}" transform="translate({x:.0f} {y:.0f})"><circle cx="-16" r="22" fill="#3a3a3a" stroke="{K}" stroke-width="3"/>'
                  f'<circle cx="18" r="20" fill="#c8382a" stroke="{K}" stroke-width="3"/><text x="-16" y="8" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="22" fill="#fff">C</text>'
                  f'<text x="18" y="8" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="22" fill="#fff">O</text></g>')
    # человечек на поверхности
    hx = 760
    s += C.place(person("hero", view="front", face="anxious" if k >= 3 else "worried", arms="head" if k >= 4 else "down", rim="#d8a070"), hx, HY + 4, 0.2)
    zoom = 1.0 + 0.06 * ss(u)
    return inner_svg(s), 0.0, zoom


# ---------- 9. обратно вниз и смыть пепел ----------
def s_down(t, b, u):
    k = chunk_i(t, b)
    if k <= 1:
        w = eased(b, t, 0, 1)
        c = hand(I.Cam(0.2, 0.9, 0.6, 0.15, 0.32, 720), t)
        p = I.bunker(c, hatch_open=True, dim=True, lived=True)
        Y = lerp(2.7, 0.25, ss(w))
        put_in_hatch(p, person("hero", view="back", arms="climb", step=1.0, t=t * 0.9, rim="#c8c0b0"), 1.0, -3.2, Y)
        x, y, d = c.p(1.0, Y + 1.2, -3.15)
        rnd = random.Random(3); ash = ""
        for i in range(30):
            ph = (t * 0.9 + i / 30) % 1
            ash += f'<circle cx="{x + rnd.uniform(-90, 90):.0f}" cy="{y + ph * 900:.0f}" r="{rnd.uniform(2, 5):.1f}" fill="#bdb4a6" opacity="{0.8 * (1 - ph):.2f}"/>'
        p.top.append(ash)
        return p.svg(sky="#101014", particles=("dust", 50), vignette=0.7, grain=0, ptime=t), 0.0, 1.0
    # крупно: таз, вода, руки смывают серую пыль; толстовка брошена в мешок
    w = eased(b, t, 2, 3)
    s = '<defs><radialGradient id="lamp" cx="50%" cy="35%" r="70%"><stop offset="0" stop-color="#4a4036"/><stop offset="1" stop-color="#0e0c0a"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#lamp)"/>'
    # мешок с одеждой слева
    s += (f'<path d="M60 1180 Q40 900 160 860 L300 860 Q380 900 360 1180 Z" fill="#3a3f36" stroke="{K}" stroke-width="7"/>'
          f'<path d="M150 870 Q210 760 300 860" fill="#b8322a" stroke="{K}" stroke-width="7"/><path d="M180 860 q20 -40 60 -60" fill="none" stroke="#7a1e1a" stroke-width="6"/>')
    for i in range(8):
        s += f'<circle cx="{120 + i * 30}" cy="{900 + (i * 37) % 200}" r="6" fill="#bdb4a6" opacity=".6"/>'
    # таз
    s += (f'<ellipse cx="620" cy="1250" rx="380" ry="120" fill="#7a8088" stroke="{K}" stroke-width="8"/><path d="M240 1250 Q260 1520 620 1540 Q980 1520 1000 1250" fill="#5e646c" stroke="{K}" stroke-width="8"/>'
          f'<ellipse cx="620" cy="1262" rx="340" ry="96" fill="{I.mix("#5a8aa8", "#6a665e", min(1, w * 1.3))}" stroke="{K}" stroke-width="4"/>')
    for i in range(3):
        r = ((t * 120 + i * 90) % 270)
        s += f'<ellipse cx="620" cy="1262" rx="{r * 1.2:.0f}" ry="{r * .34:.0f}" fill="none" stroke="#c8d8e0" stroke-width="3" opacity="{0.6 * (1 - r / 270):.2f}"/>'
    # руки от первого лица: из-под кадра, рукава толстовки закатаны до локтя, трут друг друга над водой
    for sg in (-1, 1):
        dx = 34 * math.sin(t * 9) * sg; hx = 620 + sg * 80 + dx; hy = 1120 + 12 * math.cos(t * 9)
        ex, ey = 620 + sg * 330, 1960
        mx, my = (hx + ex) / 2, (hy + ey) / 2
        s += (f'<path d="M{ex} {ey} L{hx:.0f} {hy:.0f}" stroke="{K}" stroke-width="112" stroke-linecap="round"/><path d="M{ex} {ey} L{hx:.0f} {hy:.0f}" stroke="#e6d8c0" stroke-width="98" stroke-linecap="round"/>'
              f'<path d="M{ex + sg * 40} {ey + 60} L{mx + (ex - mx) * 0.1:.0f} {my + (ey - my) * 0.1:.0f}" stroke="{K}" stroke-width="150" stroke-linecap="round"/>'
              f'<path d="M{ex + sg * 40} {ey + 60} L{mx + (ex - mx) * 0.1:.0f} {my + (ey - my) * 0.1:.0f}" stroke="#b8322a" stroke-width="136" stroke-linecap="round"/>'
              f'<path d="M{mx - 50:.0f} {my + 10:.0f} q50 -20 100 0" fill="none" stroke="#7a1e1a" stroke-width="6"/>'
              f'<ellipse cx="{hx:.0f}" cy="{hy - 10:.0f}" rx="72" ry="60" fill="#e6d8c0" stroke="{K}" stroke-width="7" transform="rotate({sg * -25} {hx:.0f} {hy:.0f})"/>')
        for j in range(4):
            fx = hx - sg * 20 + (j - 1.5) * 26
            s += f'<path d="M{fx:.0f} {hy - 60:.0f} q{-sg * 6} -26 {-sg * 2} -48" fill="none" stroke="{K}" stroke-width="3" opacity=".55"/>'
    for i in range(14):
        ph = (t * 1.4 + i / 14) % 1; x = 560 + (i * 53) % 130
        s += f'<path d="M{x} {1090 + ph * 160:.0f} q6 12 0 18 q-6 -6 0 -18 Z" fill="#8a8478" opacity="{1 - ph:.2f}"/>'
    return inner_svg(s), 0.0, 1.0 + 0.04 * w


# ---------- 10. генератор стучит ----------
def knock_env(t, period=0.62):
    ph = (t % period) / period
    return max(0.0, 1 - ph * 5) ** 2


def s_gen(t, b, u):
    e = knock_env(t) * (1.0 if u > 0.15 else 0.4)
    c = I.Cam(lerp(0.9, 1.0, ss(u)), lerp(1.3, 1.15, ss(u)), lerp(0.9, -0.2, ss(u)), 0.02, lerp(0.05, -0.12, ss(u)), lerp(760, 820, ss(u)))
    c.vx += math.sin(t * 61) * 10 * e; c.vy += math.cos(t * 47) * 7 * e
    p = I.techroom(c, t=t, fx={"light": 0.8 + 0.2 * (1 - e)}, gauge=(780, 7260))
    # чёрный выхлоп на каждый стук
    ph = (t % 0.62) / 0.62; x, y, d = c.p(1.32, 1.18, -2.45)
    puff = "".join(f'<circle cx="{x + 30 * ph + i * 9:.0f}" cy="{y - 120 * ph - i * 16:.0f}" r="{(10 + 40 * ph + i * 6) * c.f / d / 330:.1f}" fill="#141210" opacity="{0.55 * (1 - ph):.2f}"/>' for i in range(3))
    p.top.append(f'<g filter="url(#pf)">{puff}</g>'); p.defs.append('<filter id="pf"><feGaussianBlur stdDeviation="5"/></filter>')
    return p.svg(sky="#101014", particles=("dust", 60), vignette=0.68, grain=0, ptime=t), 0.0, 1.0


# ---------- 11. без генератора ----------
def s_stakes(t, b, u):
    k = chunk_i(t, b)
    if k <= 1:  # свет мигает и гаснет
        w = eased(b, t, 0, 1)
        c = hand(I.Cam(0.4, 1.2, 1.0, 0.0, 0.05, 760), t)
        p = I.techroom(c, t=t, fx={"light": 1.0}, gauge=(780, 7260))
        fl = 1.0 if (t * 13) % 1 < 0.5 + 0.5 * (1 - w) else 0.0
        dark = min(0.92, w * 1.1) * (0.6 + 0.4 * fl) if w > 0.2 else 0.25 * (1 - fl)
        return p.svg(sky="#101014", particles=("dust", 40), vignette=0.7, grain=0, ptime=t, overlay=f'<rect width="1080" height="1920" fill="#000" opacity="{dark:.2f}"/>'), 0.0, 1.0
    # фильтр крутят руками в полумраке, сутки летят (свет из люка меняется день-ночь)
    w = eased(b, t, 2, 4)
    c = hand(I.Cam(lerp(0.5, 0.3, w), 1.15, lerp(0.9, 0.4, w), 0, .05, 760), t)
    p = I.techroom(c, t=t * 1.4, manual=True)
    put(p, person("friend", view="front", face="tired", arms="crank", t=t * 1.4, rim="#9ab0d0"), -0.1 + 0.4575, -2.65, dz=-0.5)
    put(p, person("hero", view="front", face="tired", rim="#9ab0d0", blink=AI.blink(t, 3)), -0.75, -1.5)
    return p.svg(sky="#101014", particles=("dust", 40), vignette=0.75, grain=0, ptime=t, overlay='<rect width="1080" height="1920" fill="#0a1020" opacity=".45"/>'), 0.0, 1.0


# ---------- 12. сборы: вещи на столе, вид сверху ----------
def item(kind):
    if kind == "jacket":  # сложенная плотная куртка
        return (f'<rect x="-210" y="-150" width="420" height="300" rx="34" fill="#4a5244" stroke="{K}" stroke-width="7"/><path d="M-210 -60 Q0 -20 210 -60" fill="none" stroke="#353b30" stroke-width="5"/>'
                f'<path d="M-120 -150 Q0 -230 120 -150" fill="#3e4538" stroke="{K}" stroke-width="7"/><line x1="0" y1="-150" x2="0" y2="150" stroke="#b8b8b0" stroke-width="7"/>'
                f'<rect x="-170" y="30" width="110" height="80" fill="none" stroke="{K}" stroke-width="4"/><rect x="60" y="30" width="110" height="80" fill="none" stroke="{K}" stroke-width="4"/>')
    if kind == "gloves":
        s = ""
        for sg in (-1, 1):
            s += (f'<g transform="translate({sg * 70} 0) rotate({sg * 12})"><path d="M-48 120 L-52 -10 Q-60 -40 -44 -60 L-40 -110 Q-30 -124 -20 -110 L-16 -70 L-12 -124 Q0 -136 10 -124 L12 -70 L18 -116 Q30 -128 40 -114 L40 -60 L52 -84 Q66 -88 66 -70 L50 10 L46 120 Z" fill="#26262a" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
                  f'<rect x="-50" y="80" width="98" height="40" fill="#3a3a40" stroke="{K}" stroke-width="5"/></g>')
        return s
    if kind == "goggles":
        return (f'<path d="M-200 0 Q0 -40 200 0" fill="none" stroke="{K}" stroke-width="22"/><path d="M-200 0 Q0 -40 200 0" fill="none" stroke="#3a3a36" stroke-width="14"/>'
                + "".join(f'<ellipse cx="{sg * 70}" cy="0" rx="62" ry="52" fill="#9ab0b4" fill-opacity=".5" stroke="{K}" stroke-width="9"/><ellipse cx="{sg * 70}" cy="0" rx="48" ry="38" fill="none" stroke="#5a5a52" stroke-width="5"/>'
                          f'<path d="M{sg * 70 - 24} -20 q14 -10 32 -8" fill="none" stroke="#fff" stroke-width="6" opacity=".8" stroke-linecap="round"/>' for sg in (-1, 1))
                + f'<rect x="-18" y="-10" width="36" height="18" rx="6" fill="#3a3a36" stroke="{K}" stroke-width="5"/>')
    if kind == "cloth":
        s = f'<path d="M-150 -130 L150 -140 L160 120 L-140 140 Z" fill="#8a7a62" stroke="{K}" stroke-width="7"/>'
        s += "".join(f'<line x1="{-150 + i * 50}" y1="-135" x2="{-140 + i * 50}" y2="138" stroke="#6e6250" stroke-width="5"/>' for i in range(1, 6))
        s += "".join(f'<line x1="-148" y1="{-130 + i * 45}" x2="158" y2="{-136 + i * 45}" stroke="#6e6250" stroke-width="5"/>' for i in range(1, 6))
        return s + '<path d="M-150 -130 L-60 -40 L-140 140" fill="#7a6c56" stroke="#14110f" stroke-width="5" opacity=".7"/>'
    if kind == "watch":
        return (f'<rect x="-46" y="-200" width="92" height="400" rx="20" fill="#3a3028" stroke="{K}" stroke-width="7"/>'
                + "".join(f'<circle cx="0" cy="{y}" r="7" fill="#1a1612"/>' for y in (110, 140, 170))
                + f'<circle r="96" fill="#c8c8c0" stroke="{K}" stroke-width="9"/><circle r="80" fill="#f4f2ea" stroke="{K}" stroke-width="4"/>'
                + "".join(f'<line x1="{70 * math.sin(a):.1f}" y1="{-70 * math.cos(a):.1f}" x2="{80 * math.sin(a):.1f}" y2="{-80 * math.cos(a):.1f}" stroke="{K}" stroke-width="5"/>' for a in [i / 12 * math.tau for i in range(12)])
                + f'<line x1="0" y1="0" x2="0" y2="-56" stroke="{K}" stroke-width="7" stroke-linecap="round"/><line x1="0" y1="0" x2="40" y2="0" stroke="{K}" stroke-width="9" stroke-linecap="round"/>')
    if kind == "list":
        return (f'<rect x="-120" y="-160" width="240" height="320" rx="6" fill="#f4efe2" stroke="{K}" stroke-width="6"/>'
                + "".join(f'<line x1="-100" y1="{-110 + j * 44}" x2="100" y2="{-110 + j * 44}" stroke="#9aa8c0" stroke-width="2"/>' for j in range(7))
                + "".join(f'<text x="-96" y="{-118 + j * 44}" font-family="{FONT}" font-weight="800" font-size="30" fill="#2a3a6a">{w}</text>' for j, w in enumerate(("СПИСОК:", "масло", "фильтры", "ремень"), 1)))
    return ""


GEAR = [("jacket", 290, 610, -6, 1), ("gloves", 800, 590, 10, 2), ("goggles", 790, 960, -6, 3), ("cloth", 290, 1010, 6, 4), ("watch", 440, 1300, 76, 5), ("list", 850, 1300, 8, 0)]


def s_gear(t, b, u):
    s = '<defs><radialGradient id="tl" cx="50%" cy="42%" r="75%"><stop offset="0" stop-color="#8a6a48"/><stop offset=".7" stop-color="#4a3826"/><stop offset="1" stop-color="#1a130c"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#tl)"/>'
    for i in range(9):  # доски стола
        y = i * 220 - 30
        s += f'<line x1="0" y1="{y}" x2="1080" y2="{y + 8}" stroke="#2a1e12" stroke-width="5" opacity=".7"/>'
        rnd = random.Random(i)
        for j in range(5):
            yy = y + 30 + j * 38 + rnd.uniform(-8, 8)
            s += f'<path d="M0 {yy:.0f} Q300 {yy + rnd.uniform(-14, 14):.0f} 600 {yy:.0f} T1080 {yy + rnd.uniform(-10, 10):.0f}" fill="none" stroke="#3a2a1a" stroke-width="2" opacity=".35"/>'
    cs = b[4]
    for kind, x, y, rot, ci in GEAR:
        t0 = cs[min(ci, len(cs) - 1)][0] if ci else b[1]
        if t < t0:
            continue
        a = min(1.0, (t - t0) / 0.18); drop = (1 - ss(a)) * 120; sc = 1.0 + 0.25 * (1 - ss(a))
        s += (f'<g transform="translate({x + 14} {y + 22 + drop * 0.3:.0f}) rotate({rot}) scale({sc:.3f})" opacity=".35"><g filter="url(#sh)">{item(kind)}</g></g>'
              f'<g transform="translate({x} {y - drop:.0f}) rotate({rot}) scale({sc:.3f})">{item(kind)}</g>')
    s = s.replace("</defs>", '<filter id="sh"><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/><feGaussianBlur stdDeviation="8"/></filter></defs>', 1)
    return inner_svg(s), lerp(-2.0, 1.0, u), 1.0 + 0.06 * ss(u)


# ---------- 13. правило: всё решает время ----------
def s_rule(t, b, u):
    k = chunk_i(t, b)
    s = '<defs><radialGradient id="rbg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#3a342e"/><stop offset="1" stop-color="#0c0a09"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#rbg)"/>'
    if k <= 1:  # тряпка: пепел оседает, газ проходит насквозь
        s += f'<g transform="translate(540 820) scale(1.6)">{item("cloth")}</g>'
        rnd = random.Random(2)
        for i in range(40):
            ph = (t * 0.7 + i / 40) % 1; x = rnd.uniform(320, 760)
            y = 300 + ph * 420 if ph < 0.98 else 720
            s += f'<circle cx="{x:.0f}" cy="{min(y, 640 + (i % 5) * 6):.0f}" r="{rnd.uniform(4, 8):.1f}" fill="#c8c0b0" opacity=".9"/>'
        if k == 1:
            for i in range(8):
                ph = (t * 0.6 + i / 8) % 1; x = 380 + i * 45
                s += (f'<g transform="translate({x} {300 + ph * 1000:.0f})" opacity="{0.9:.2f}"><circle cx="-14" r="18" fill="#3a3a3a" stroke="{K}" stroke-width="3"/>'
                      f'<circle cx="14" r="16" fill="#c8382a" stroke="{K}" stroke-width="3"/><text x="-14" y="7" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="18" fill="#fff">C</text>'
                      f'<text x="14" y="7" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="18" fill="#fff">O</text></g>')
        return inner_svg(s), 0.0, 1.0
    # часы на руке крупно, секундная стрелка бежит
    w = eased(b, t, 2, 3)
    s += (f'<path d="M-200 1700 L380 1060 L760 1300 L300 2100 Z" fill="#b8322a" stroke="{K}" stroke-width="10"/>'
          f'<path d="M360 1080 L520 900 L860 1100 L740 1310 Z" fill="#26262a" stroke="{K}" stroke-width="10"/>')
    s += f'<g transform="translate(600 980) rotate(-28) scale(2.6)">{item("watch").replace("<line x1=\"0\" y1=\"0\" x2=\"0\" y2=\"-56\"", "<line x1=\"0\" y1=\"0\" x2=\"0\" y2=\"-56\" transform=\"rotate(" + str(int(t * 40) % 360) + ")\"")}'
    a = (t * 6) % 360
    s += f'<line x1="0" y1="12" x2="0" y2="-74" stroke="#d8362b" stroke-width="3" transform="rotate({a:.0f})"/><circle r="6" fill="#d8362b"/></g>'
    return inner_svg(s), -2.0 * w, 1.0 + 0.12 * ss(w)


# ---------- 14. день 541: идёт к гаражу соседа (камера едет рядом) ----------
STRIDE = 0.42 * 2 * 412 * 2 * M * 0.98


def walk_x(t, b):
    return lerp(-3.2, -9.3, u_of(t, b))


def s_walk(t, b, u):
    x = walk_x(t, b); ph = (3.2 + x) / STRIDE * -math.tau
    c = hand(I.Cam(x + 0.4, 1.35, -4.6, 0.0, 0.0, 760, 540, 900), t, 0.6)
    clear = tuple((xx, -9.5, 0.8) for xx in range(-10, -1)) + ((-12.0, -10.2, 2.6),)
    pic = I.wasteland(c, t, clear=clear, gres=0.5)
    garage_set(pic, t)
    put(pic, person("hero_out", view="side", phase=ph, rim=RIM_OUT, blink=AI.blink(t, 1)), x, -9.5, flip=True)
    return out_svg(pic, t, 220), 0.0, 1.0


# ---------- 15. гараж соседа ----------
def garage_set(pic, t, canister=True):
    """Сгоревший соседский гараж: три стены обломаны, крыши нет, ворота на восток сорваны, внутри ржавый стеллаж."""
    x0, x1, z0, z1 = GAR; c = pic.cam
    conc = "#6e6862"
    rnd = random.Random(21)

    def wall_x(xa, xb, z, h, seed):  # стена вдоль X с рваным верхом
        r = random.Random(seed); n = 10; pts = [(xa, 0, z), (xb, 0, z)]; top = []; y = h
        for k_ in range(n + 1):
            y = max(0.6, min(h, y + r.uniform(-.4, .4))); top.append((xa + (xb - xa) * k_ / n, y, z))
        pic.poly(pts + top[::-1], conc, emissive=True)

    def wall_z(za, zb, x, h, seed):
        r = random.Random(seed); n = 10; pts = [(x, 0, za), (x, 0, zb)]; top = []; y = h
        for k_ in range(n + 1):
            y = max(0.6, min(h, y + r.uniform(-.4, .4))); top.append((x, y, za + (zb - za) * k_ / n))
        pic.poly(pts + top[::-1], conc, emissive=True)
    pic.box(x0, x1, 0, 0.08, z0, z1, "#7a746c", emissive=True)
    wall_z(z0, z1, x0, 2.4, 1)
    wall_x(x0, x1, z0, 2.3, 2)
    wall_x(x0, x0 + 2.6, z1, 2.2, 3)
    # упавшая балка крыши и лист профнастила
    A, B = c.p(x0 + 0.3, 1.9, z0 + 0.2), c.p(x0 + 1.9, 0.1, z0 + 0.6)
    if min(A[2], B[2]) > 0.5:
        pic.raw(min(A[2], B[2]) - 0.05, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{K}" stroke-width="{0.16 * c.f / min(A[2], B[2]) + 3:.1f}" stroke-linecap="round"/>'
                                         f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="#4a4c50" stroke-width="{0.16 * c.f / min(A[2], B[2]):.1f}" stroke-linecap="round"/>')
    pic.poly([(x0 + 0.1, 2.0, z1 - 0.1), (x0 + 1.6, 1.9, z1 - 0.2), (x0 + 1.5, 0.1, z1 - 1.1), (x0 + 0.1, 0.3, z1 - 0.9)], "#7a4a32", emissive=True)
    # ржавый стеллаж у задней стены (x0), полки смотрят на восток
    sx = x0 + 0.05; sz0, sz1 = -11.6, -9.2
    for z in (sz0, sz1):
        pic.box(sx, sx + 0.05, 0, 1.9, z - 0.025, z + 0.025, "#6a4a36", emissive=True)
        pic.box(sx + 0.45, sx + 0.5, 0, 1.9, z - 0.025, z + 0.025, "#6a4a36", emissive=True)
    for y in (0.35, 0.95, 1.55):
        pic.box(sx, sx + 0.5, y - 0.03, y, sz0, sz1, "#7a5238", top="#8a6040", emissive=True)
        zz = sz0 + 0.12
        while zz < sz1 - 0.1:
            if rnd.random() < 0.55:  # пустые ржавые банки, часть лежит
                pic.jar(sx + 0.25 + rnd.uniform(-.08, .08), y, zz, 0.045, 0.11, rnd.choice(["#8a5a3a", "#7a4a2e", "#6a5a4a"]), lid="#5a4030", label=None)
            zz += rnd.uniform(0.14, 0.26)
    # канистра масла на нижней полке: целая, красная
    cx_, cz_ = sx + 0.26, -10.0
    if not canister:
        return (cx_, 0.2, cz_)
    pic.box(cx_ - 0.09, cx_ + 0.09, 0.0, 0.34, cz_ - 0.17, cz_ + 0.17, "#a8281e", top="#c03a2a", side="#8a2018", emissive=True)
    A, B = c.p(cx_, 0.36, cz_ - 0.12), c.p(cx_, 0.36, cz_ + 0.06)
    pic.raw(min(A[2], B[2]) - 0.02, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="#8a2018" stroke-width="{max(2, 0.035 * c.f / A[2]):.1f}" stroke-linecap="round"/>')
    return (cx_, 0.2, cz_)


def s_garage(t, b, u):
    k = chunk_i(t, b)
    if k <= 2:
        w = eased(b, t, 0, 2)
        f = lerp(700, 1500, ss(eased(b, t, 2))) if k == 2 else 700
        tz = lerp(-10.4, -10.0, ss(eased(b, t, 2))) if k == 2 else -10.4
        ty = lerp(1.0, 0.25, ss(eased(b, t, 2))) if k == 2 else 1.0
        c = hand(look(-9.6, 1.5, -10.1, -13.8, ty, tz, f, 540, 960), t, 0.6)
        clear = ((-12.0, -10.2, 2.8),)
        pic = I.wasteland(c, t, clear=clear, gres=0.5)
        garage_set(pic, t)
        hx = lerp(-10.2, -12.3, ss(min(1, w * 1.3)))
        moving = w < 0.75
        put(pic, person("hero_out", view="back", step=1.0 if moving else 0.0, t=t * 1.1, rim=RIM_OUT), hx, -10.6)
        return out_svg(pic, t, 120), 0.0, 1.0
    # «Целая»: крупно рука в перчатке поднимает канистру, внутри плещется
    w = eased(b, t, 3)
    lift = ss(min(1, w * 2)) * 180; tilt = 6 * math.sin(t * 7) * (1 - w)
    s = ('<defs><radialGradient id="gbg" cx="50%" cy="40%" r="80%"><stop offset="0" stop-color="#6a625a"/><stop offset="1" stop-color="#1e1a17"/></radialGradient></defs>'
         '<rect width="1080" height="1920" fill="url(#gbg)"/>')
    s += f'<g transform="translate(540 {1200 - lift:.0f}) rotate({tilt:.1f})">'
    s += (f'<path d="M-260 -340 L200 -340 L260 -280 L260 380 Q260 420 220 420 L-220 420 Q-260 420 -260 380 Z" fill="#a8281e" stroke="{K}" stroke-width="12"/>'
          f'<path d="M-220 -200 L220 200 M220 -200 L-220 200" stroke="#8a2018" stroke-width="22"/><path d="M-220 -200 L220 200 M220 -200 L-220 200" stroke="#c03a2a" stroke-width="8"/>'
          f'<rect x="-200" y="-470" width="300" height="130" rx="40" fill="none" stroke="{K}" stroke-width="56"/><rect x="-200" y="-470" width="300" height="130" rx="40" fill="none" stroke="#a8281e" stroke-width="40"/>'
          f'<rect x="150" y="-430" width="90" height="90" rx="10" fill="#8a8a82" stroke="{K}" stroke-width="10"/>'
          f'<rect x="-160" y="40" width="320" height="120" rx="10" fill="#e8dcc0" stroke="{K}" stroke-width="7"/>'
          f'<text x="0" y="118" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#2a2420">МАСЛО</text>')
    s += (f'<path d="M-160 -500 Q-170 -560 -100 -580 L60 -580 Q120 -570 120 -500 L110 -420 L-150 -420 Z" fill="#26262a" stroke="{K}" stroke-width="10"/>'
          + "".join(f'<path d="M{-140 + i * 60} -420 Q{-150 + i * 60} -360 {-120 + i * 60} -340" fill="#26262a" stroke="{K}" stroke-width="9"/>' for i in range(4)))
    s += '</g>'
    for i in range(10):  # пепел слетает с канистры
        ph = (t * 1.2 + i / 10) % 1
        s += f'<circle cx="{300 + i * 50}" cy="{860 - lift + ph * 600:.0f}" r="5" fill="#c8c0b0" opacity="{1 - ph:.2f}"/>'
    return inner_svg(s), 0.0, 1.0


# ---------- 16. правило низины и ветра: разрез местности ----------
def s_zones(t, b, u):
    k = chunk_i(t, b)
    s = ('<defs><linearGradient id="zs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2622"/><stop offset="1" stop-color="#8a7c6c"/></linearGradient>'
         '<filter id="zb"><feGaussianBlur stdDeviation="14"/></filter></defs><rect width="1080" height="1920" fill="url(#zs)"/>')
    prof = [(x, 1150 + 260 * math.exp(-((x - 330) / 230) ** 2) - 330 * math.exp(-((x - 860) / 260) ** 2)) for x in range(-20, 1101, 20)]
    land = "M-20 1920 " + " ".join(f"L{x} {y:.0f}" for x, y in prof) + " L1100 1920 Z"
    # дым стоит в низине (куски 1-3)
    a = min(1.0, max(0.0, (t - b[4][1][0]) * 2))
    for i in range(7):
        x = 330 + (i - 3) * 70 + 20 * math.sin(t * 0.8 + i)
        s += f'<ellipse cx="{x:.0f}" cy="{1330 - 30 * math.sin(t + i):.0f}" rx="200" ry="90" fill="#24201c" opacity="{0.42 * a:.2f}" filter="url(#zb)"/>'
    s += f'<path d="{land}" fill="#3a332c" stroke="{K}" stroke-width="6"/>'
    s += f'<path d="{land}" fill="none" stroke="#6a5e50" stroke-width="3" transform="translate(0 10)" opacity=".5"/>'
    # ветер над холмом (куски 4-5)
    b2 = min(1.0, max(0.0, (t - b[4][4][0]) * 2)) if len(b[4]) > 4 else 0
    for i in range(5):
        ph = (t * 0.8 + i / 5) % 1; y = 640 + i * 46; x = -100 + ph * 1300
        s += f'<path d="M{x:.0f} {y} q60 -26 120 0 t120 0" fill="none" stroke="#e8e2d6" stroke-width="7" stroke-linecap="round" opacity="{b2 * (1 - abs(ph - .5) * 2):.2f}"/>'
    # человечки и таймеры
    def tag(x, y, txt, col, op):
        return (f'<g opacity="{op:.2f}" transform="translate({x} {y})"><rect x="-120" y="-50" width="240" height="100" rx="24" fill="{col}" stroke="{K}" stroke-width="6"/>'
                f'<text x="0" y="22" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="60" fill="#fff">{txt}</text></g>')
    y_low = [y for x, y in prof if x >= 330][0]; y_hi = [y for x, y in prof if x >= 860][0]
    s += C.place(person("hero_out", view="front", face="anxious", arms="head" if k >= 2 else "down", rim="#d8a070"), 330, y_low, 0.22)
    s += C.place(person("hero_out", view="front", face="determined", rim="#d8a070"), 860, y_hi, 0.22)
    s += tag(330, y_low - 300, "7 МИН", "#d8362b", min(1, max(0, (t - b[4][3][0]) * 3)))
    if len(b[4]) > 5:
        s += tag(860, y_hi - 300, "20 МИН", "#c89a20", min(1, max(0, (t - b[4][5][0]) * 3)))
    s += f'<text x="330" y="{y_low + 130:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="40" fill="#e8dcc8" opacity="{a:.2f}">НИЗИНА</text>'
    s += f'<text x="860" y="{y_hi + 130:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="40" fill="#e8dcc8" opacity="{b2:.2f}">НА ВЕТРУ</text>'
    return inner_svg(s), 0.0, 1.0 + 0.05 * ss(u)


# ---------- 17. радиус: карта сверху ----------
def s_map(t, b, u):
    k = chunk_i(t, b)
    s = '<defs><radialGradient id="mbg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#5a544c"/><stop offset="1" stop-color="#1e1b18"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#mbg)"/>'
    rnd = random.Random(4)
    cx, cy = 540, 900; R = 380  # 800 м
    # дорога, поля, руины домов квадратами
    s += f'<path d="M560 1920 L540 900 L470 0" fill="none" stroke="#7a7064" stroke-width="40"/><path d="M560 1920 L540 900 L470 0" fill="none" stroke="#5a5248" stroke-width="4" stroke-dasharray="30 24"/>'
    for i in range(60):
        x, y = rnd.uniform(0, 1080), rnd.uniform(200, 1700); w = rnd.uniform(24, 60)
        s += f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{w * rnd.uniform(.6, 1):.0f}" fill="#2e2a26" stroke="#1a1714" stroke-width="2" transform="rotate({rnd.uniform(-20, 20):.0f} {x:.0f} {y:.0f})"/>'
    # бункер и гараж соседа
    gx, gy = cx + 0.92 * R * math.cos(-2.2), cy + 0.92 * R * math.sin(-2.2)
    s += f'<circle cx="{cx}" cy="{cy}" r="26" fill="#f2c94c" stroke="{K}" stroke-width="6"/><text x="{cx}" y="{cy + 70}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="34" fill="#f2c94c">БУНКЕР</text>'
    s += f'<rect x="{gx - 22}" y="{gy - 22}" width="44" height="44" fill="#d8362b" stroke="{K}" stroke-width="6"/><text x="{gx}" y="{gy - 40}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="30" fill="#fff">ГАРАЖ</text>'
    # путь туда и обратно (куски 1-2)
    w1 = min(1.0, max(0.0, (t - b[4][1][0]) / max(.1, b[4][1][1] - b[4][1][0])))
    w2 = min(1.0, max(0.0, (t - b[4][2][0]) / max(.1, b[4][2][1] - b[4][2][0])))
    ex, ey = cx + (cx + 0.92 * R * math.cos(-2.2) - cx) * w1, cy + (0.92 * R * math.sin(-2.2)) * w1
    s += f'<line x1="{cx}" y1="{cy}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="#ffffff" stroke-width="8" stroke-dasharray="18 14"/>'
    if w2 > 0:
        fx, fy = cx + 0.92 * R * math.cos(-2.2), cy + 0.92 * R * math.sin(-2.2)
        s += f'<line x1="{fx:.0f}" y1="{fy:.0f}" x2="{fx + (cx - fx) * w2:.0f}" y2="{fy + (cy - fy) * w2:.0f}" stroke="#f2c94c" stroke-width="8" stroke-dasharray="18 14" transform="translate(16 10)"/>'
    # круг 800 м (кусок 3), всё дальше в красной тени (кусок 4-5)
    if k >= 3:
        a = ss(min(1.0, (t - b[4][3][0]) * 2))
        s += (f'<circle cx="{cx}" cy="{cy}" r="{R * a:.0f}" fill="#f2c94c" fill-opacity=".08" stroke="#f2c94c" stroke-width="8" stroke-dasharray="26 16"/>'
              f'<text x="{cx + R * .72:.0f}" y="{cy - R * .74:.0f}" font-family="{FONT}" font-weight="900" font-size="46" fill="#f2c94c" opacity="{a:.2f}">≈800 м</text>')
    if k >= 4:
        a = min(1.0, (t - b[4][4][0]) * 2)
        s += (f'<path d="M0 0 H1080 V1920 H0 Z M{cx - R} {cy} a{R} {R} 0 1 0 {2 * R} 0 a{R} {R} 0 1 0 {-2 * R} 0 Z" fill="#5a0a06" fill-rule="evenodd" opacity="{0.45 * a:.2f}"/>')
    return inner_svg(s), 0.0, 1.0 + 0.05 * ss(u)


# ---------- 18. на обратном пути: шипение из развалин ----------
def s_approach(t, b, u):
    hz = lerp(-19.5, -22.6, ss(u)); hx = lerp(-12.0, -12.5, ss(u))
    c = hand(look(hx + 0.9, 1.55, hz + 3.6, RX, 0.8, RZ, 760, 540, 930), t, 0.8)
    pic = I.wasteland(c, t, clear=((hx, hz, 0.8), (RX, RZ, 1.4)), gres=0.5)
    radio_objs(pic, t, 0.0)
    put(pic, person("hero_out", view="back", step=1.0 if u < 0.85 else 0.0, t=t * 1.0, rim=RIM_OUT), hx, hz)
    return out_svg(pic, t, 200), 0.0, 1.0


# ---------- 19. рация вблизи ----------
def s_radio(t, b, u):
    k = chunk_i(t, b)
    if k == 0:
        w = eased(b, t, 0)
        return radio_shot(t, radio_cam(lerp(-0.2, 0.0, w), lerp(1.2, 0.95, ss(w)), 0.7)), 0.0, 1.0
    if k <= 2:
        w = eased(b, t, 1, 2)
        return radio_shot(t, radio_cam(lerp(0.0, 0.35, ss(w)), 0.95, 0.65, tx=lerp(0.1, 0.55, ss(w)), ty=lerp(0.5, 0.2, ss(w)), f=lerp(900, 1100, ss(w)))), 0.0, 1.0
    w = eased(b, t, 3, 4)  # провода крупно: блестят, на них нет пепла
    return radio_shot(t, radio_cam(lerp(0.45, 0.6, w), lerp(0.75, 0.6, ss(w)), 0.45, tx=0.42, ty=0.32, f=lerp(1500, 1900, ss(w))), k=1.6), 0.0, 1.0


# ---------- 20. голос из рации ----------
def s_voice(t, b, u):
    k = chunk_i(t, b)
    amp = 0.0
    if k >= 2:
        amp = 0.5 + 0.5 * abs(math.sin(t * 17) * math.sin(t * 5.3))
    if k <= 3:
        w = eased(b, t, 0, 3)
        return radio_shot(t, radio_cam(lerp(0.0, -0.08, w), lerp(0.9, 0.62, ss(w)), 0.62, ty=0.58, f=lerp(1000, 1250, ss(w))), amp=amp), 0.4 * math.sin(t * 3) * amp, 1.0
    # «Когда?»: лицо героя крупно, за ним размытые руины
    w = eased(b, t, 4)
    c = I.Cam(-12.0, 1.6, -21.0, -0.3, -0.05, 760, 540, 960)
    pic = I.wasteland(c, t, gres=0.5)
    bg = out_svg(pic, t, 150)
    head = person("hero_out", view="front", face="shocked", rim=RIM_OUT, blink=False)
    sc_ = 3.5 + 0.2 * ss(w); g = C.place(head, 540, 860 + 922 * sc_ + 40 * (1 - ss(w)), sc_)
    body = f'<g filter="url(#vb)">{bg}</g><rect width="1080" height="1920" fill="#000" opacity=".25"/>{g}'
    return inner_svg(body, '<filter id="vb"><feGaussianBlur stdDeviation="10" edgeMode="duplicate"/></filter>'), 0.0, 1.0


# ---------- 21. финал: Макс в полумраке ----------
def s_end(t, b, u):
    I.FILL, I.CAL_MARKS = 0.2, 35
    c = I.Cam(lerp(-0.9, -0.85, u), 1.1, lerp(1.4, 0.6, ss(u)), 0.02, 0.0, lerp(820, 900, ss(u)))
    p = I.bunker(c, dim=True, lived=True)
    for n, x in (("grandpa", -2.5), ("mom", -2.0), ("girl", -1.55), ("kid", -1.15)):
        put(p, person(n, view="side", face="tired", sit=1.0, blink=True, rim="#7a8ab0"), x, -3.25)
    put(p, person("friend", view="front", face="serious", sit=True, rim="#ff9a5a", blink=AI.blink(t, 2), gaze=-2), -0.55, -2.2)
    I.FILL, I.CAL_MARKS = 1.0, 22
    return p.svg(sky="#0a0a0d", particles=("dust", 40), vignette=0.8, grain=0, ptime=t, overlay='<rect width="1080" height="1920" fill="#0a0e1a" opacity=".35"/>'), 0.0, 1.0


SCENES = dict(hook=s_hook, climb=s_climb, wide=s_wide, house=s_house, neigh=s_neigh, city=s_city, dizzy=s_dizzy, explain=s_explain,
              down=s_down, gen=s_gen, stakes=s_stakes, gear=s_gear, rule=s_rule, walk=s_walk, garage=s_garage, zones=s_zones,
              map=s_map, approach=s_approach, radio=s_radio, voice=s_voice, end=s_end)


# ---------- плашки и карточки поверх ----------
def card_svg(t, t0, t1, icon_svg, x, y, s=1.0, badge=None, bcol="#d8362b"):
    if not (t0 <= t < t1):
        return ""
    sc, op = pop(t, t0, 0.22); out = min(1.0, (t1 - t) / 0.2)
    bd = ""
    if badge:
        bd = (f'<g transform="translate(78 -96)"><circle r="40" fill="{bcol}" stroke="{K}" stroke-width="5"/>'
              f'<text x="0" y="16" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#fff">{badge}</text></g>')
    return (f'<g opacity="{op * out:.2f}" transform="translate({x} {y}) scale({sc * s:.3f})"><rect x="-120" y="-120" width="240" height="240" rx="34" fill="#000" opacity=".25" transform="translate(8 10)"/>'
            f'<rect x="-120" y="-120" width="240" height="240" rx="34" fill="#f6f1e6" stroke="{K}" stroke-width="6"/>{icon_svg}{bd}</g>')


def ico_eye():
    return (f'<path d="M-80 0 Q0 -70 80 0 Q0 70 -80 0 Z" fill="#fff" stroke="{K}" stroke-width="7"/><circle r="26" fill="#3a5a8a" stroke="{K}" stroke-width="5"/><circle r="10" fill="{K}"/>'
            f'<line x1="-80" y1="70" x2="80" y2="-70" stroke="#d8362b" stroke-width="14" stroke-linecap="round"/>')


def ico_nose():
    return (f'<path d="M-10 -80 Q-20 -10 -50 30 Q-40 60 0 56 Q40 60 50 30 Q20 -10 10 -80 Z" fill="#ecdcc0" stroke="{K}" stroke-width="7"/>'
            f'<ellipse cx="-20" cy="40" rx="10" ry="7" fill="{K}"/><ellipse cx="20" cy="40" rx="10" ry="7" fill="{K}"/>'
            f'<line x1="-80" y1="70" x2="80" y2="-70" stroke="#d8362b" stroke-width="14" stroke-linecap="round"/>')


def ico_co():
    return (f'<circle cx="-34" r="44" fill="#3a3a3a" stroke="{K}" stroke-width="6"/><circle cx="36" r="40" fill="#c8382a" stroke="{K}" stroke-width="6"/>'
            f'<text x="-34" y="16" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#fff">C</text><text x="36" y="16" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#fff">O</text>')


def ico_ash():
    rnd = random.Random(1)
    return "".join(f'<circle cx="{rnd.uniform(-70, 70):.0f}" cy="{rnd.uniform(-70, 70):.0f}" r="{rnd.uniform(6, 14):.0f}" fill="#9a9284" stroke="{K}" stroke-width="3"/>' for _ in range(16))


def overlays_for(t, b):
    name = b[0]; cs = b[4]; T1 = b[2]; ov = ""
    if name == "hook":
        ov += PILL(t, cs[1][0], cs[2][0], "20 МИН СНАРУЖИ", "r", 1)
    if name == "dizzy":
        ov += PILL(t, cs[0][0], T1, "7 МИН", "r", 1)
    if name == "explain" and len(cs) >= 7:
        ov += card_svg(t, cs[5][0], T1, ico_eye(), 300, 470) + card_svg(t, cs[6][0], T1, ico_nose(), 780, 470)
        ov += card_svg(t, cs[3][0], cs[5][0], ico_co(), 540, 470, badge="!")
    if name == "gen":
        ov += PILL(t, cs[3][0], T1, "МАСЛО ДЛЯ ЗАМЕНЫ: 0 Л", "r", 1) + PILL(t, cs[3][0] + 0.2, T1, "СОЛЯРКА: 65 ДНЕЙ", "w", 2)
    if name == "stakes":
        ov += CARD(t, cs[1][0], cs[2][0], "bulb", 540, 520, 1.0, "НЕТ")
        ov += CARD(t, cs[2][0], T1 + 0.01, "fan", 540, 520, 1.0) + PILL(t, cs[4][0], T1, "РУКАМИ 24/7", "r", 3)
    if name == "rule":
        ov += card_svg(t, cs[0][0], cs[2][0], ico_ash(), 300, 470, badge="✓", bcol="#2e8b57") + card_svg(t, cs[1][0], cs[2][0], ico_co(), 780, 470, badge="✕")
        ov += PILL(t, cs[3][0], T1, "ВРЕМЯ СНАРУЖИ", "r", 1)
    if name == "garage":
        ov += PILL(t, cs[3][0], T1, "МАСЛО: 5 Л", "y", 1)
    if name == "map":
        ov += PILL(t, cs[0][0], T1, "10 + 10 = 20 МИН", "w", 1)
        if len(cs) > 3:
            ov += PILL(t, cs[3][0], T1, "5 КМ/Ч × 10 МИН ≈ 830 М", "w", 2)
    if name == "voice" and len(cs) > 2:  # сообщение из рации: бегущая волна
        if cs[2][0] <= t < T1:
            bars = "".join(f'<rect x="{240 + i * 24}" y="{1640 - h:.0f}" width="14" height="{2 * h:.0f}" rx="7" fill="#7dff8a" opacity=".85"/>'
                           for i, h in enumerate([12 + 50 * abs(math.sin(t * 13 + i * 0.7) * math.sin(t * 4.1 + i)) for i in range(25)]))
            ov += f'<g>{bars}</g>'
    if name == "end" and t > cs[0][0]:
        sc, op = pop(t, cs[0][0] + 0.2)
        ov += (f'<g opacity="{op:.2f}" transform="translate(540 430) scale({sc:.3f})"><rect x="-460" y="-150" width="920" height="300" rx="36" fill="#0e0f14" opacity=".85"/>'
               f'<text x="0" y="-70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="34" fill="#9aa0b0">часть 5</text>'
               f'<text x="0" y="20" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="66" fill="#f2c94c">СКАЗАТЬ ПРО МАКСА?</text>'
               f'<text x="0" y="90" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="34" fill="#e8e8ee">ДА или НЕТ, пиши в комментах</text></g>')
        if t > cs[-1][0]:
            sc2, op2 = pop(t, cs[-1][0]); pulse = 1 + 0.04 * math.sin(t * 6)
            ov += (f'<g opacity="{op2:.2f}" transform="translate(540 1540) scale({sc2 * pulse:.3f})"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57" stroke="{K}" stroke-width="6"/>'
                   f'<text x="-180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
                   f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a" stroke="{K}" stroke-width="6"/><text x="180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')
    return ov


# ---------- переходы ----------
WHIP_AT = [BEAT[n][1] for n in ("house", "neigh", "city", "gen", "garage", "zones", "map", "radio")]
FLASH_AT = [BEAT["climb"][1], BEAT["dizzy"][1], BEAT["voice"][4][-1][0] if len(BEAT["voice"][4]) else 0]
DIP = [(BEAT["walk"][1], 0.5)]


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


# ---------- звуки части 4 ----------
def SFX():
    T = P.TOTAL; ev = []
    B = BEAT
    ev.append((B["hook"][1], "wind", 0.07, B["explain"][1] - B["hook"][1] + 0.5))
    ev.append((B["walk"][1], "wind", 0.07, B["end"][1] - B["walk"][1] + 0.5))
    ev.append((B["down"][1], "hum", 0.045, B["walk"][1] - B["down"][1], 50))
    ev.append((B["end"][1], "hum", 0.04, T - B["end"][1], 46))
    cs = B["hook"][4]
    ev += [(cs[2][0], "hiss", 0.07, B["hook"][2] - cs[2][0]), (cs[-1][0], "boom", 0.25)]
    cs = B["climb"][4]
    ev += [(cs[0][0] + 0.25 + i * 0.38, "step_metal", 0.12) for i in range(4)] + [(cs[1][0], "creak", 0.12, 0.8)]
    cs = B["neigh"][4]
    ev += [(cs[2][0] - 0.1, "whoosh", 0.12), (cs[3][0], "boom", 0.18)]
    b = B["dizzy"]; t_ = b[1] + 0.2
    while t_ < b[2]:
        ev.append((t_, "heart", 0.4)); t_ += 0.8
    cs = B["down"][4]
    ev += [(cs[0][0] + i * 0.4, "step_metal", 0.12) for i in range(4)] + [(cs[2][0], "splash", 0.12, 2.0)]
    b = B["gen"]; t_ = b[1]
    while t_ < B["stakes"][1] + 0.6:
        ev.append((t_, "knock_gen", 0.28)); t_ += 0.62
    ev.append((B["gen"][1], "hum", 0.08, B["stakes"][1] - B["gen"][1] + 0.6, 38))
    cs = B["stakes"][4]; ev.append((cs[2][0], "crank", 0.14, B["stakes"][2] - cs[2][0]))
    cs = B["gear"][4]; ev += [(c0 + 0.12, "drop", 0.3) for c0, c1, p_ in cs[1:]]
    cs = B["rule"][4]; t_ = cs[2][0]
    while t_ < B["rule"][2]:
        ev.append((t_, "tick", 0.18)); t_ += 0.5
    ev.append((cs[-1][0], "boom", 0.22))
    b = B["walk"]; dist = 6.1; n = int(dist / (STRIDE / 2))
    ev += [(b[1] + (k + 0.5) * (b[2] - b[1]) / n, "step_gravel", 0.16) for k in range(n)]
    cs = B["garage"][4]
    ev += [(cs[0][0] + i * 0.5, "step_gravel", 0.12) for i in range(4)] + [(cs[3][0] + 0.15, "slosh", 0.3)]
    b = B["approach"]; ev.append((b[1], "hiss", 0.05, b[2] - b[1]))
    ev += [(b[1] + 0.3 + i * 0.55, "step_gravel", 0.12) for i in range(int((b[2] - b[1]) / 0.55) - 1)]
    for nm in ("radio", "voice"):
        b = B[nm]; ev.append((b[1], "hiss", 0.1, b[2] - b[1]))
    ev.append((B["radio"][4][-1][0], "boom", 0.16))
    ev.append((B["voice"][4][-1][0], "boom", 0.4))
    ev.append((B["end"][4][-1][0], "boom", 0.22))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
