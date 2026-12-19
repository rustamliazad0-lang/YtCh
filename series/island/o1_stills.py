#!/usr/bin/env python3
"""Остров 1: ключевые кадры на утверждение -> series/island/out/o1_*.png"""
import math, os, sys, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "..", "bunker")
sys.path.insert(0, B)
import illus as I, char as C, a_illus as AI  # noqa
import island as L  # noqa
OUT = os.path.join(HERE, "out"); FONT = AI.FONT; esc = AI.esc
RIM = "#fff2d0"


def cap(text, y=1340, size=86):
    segs = text.split("*"); spans = "".join(f'<tspan fill="{"#ff3b30" if k % 2 else "#ffffff"}">{esc(sg)}</tspan>' for k, sg in enumerate(segs) if sg)
    n = len(text.replace("*", "")); sc = min(1.0, 980 / (n * size * 0.62))
    return (f'<g transform="translate(540 {y}) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" xml:space="preserve" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'stroke="#0d0b0a" stroke-width="14" stroke-linejoin="round" paint-order="stroke">{spans}</text></g>')


def pill(text, kind="w", slot=0):
    return AI.pill(1.0, 0.0, 99.0, text, kind, slot)


def hud(txt):
    w = len(txt) * 15 + 40
    return (f'<g transform="translate(40 60)"><rect width="{w}" height="46" rx="10" fill="#0e0f14" opacity=".72" stroke="#3a3c46" stroke-width="2"/>'
            f'<text x="{w / 2}" y="31" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#c8ccd8">{esc(txt)}</text></g>')


def put(p, svg, X, Z, Y=0.0, flip=False):
    AI.put(p, svg, X, Z, Y, flip)


files = []


def save(name, svg):
    fn = os.path.join(OUT, f"o1_{name}.svg"); open(fn, "w").write(svg); files.append(fn)


# 1. 12 бутылок в ряд на песке крупно, за ними море и хвост
c = I.Cam(-1.6, 0.42, 1.2, 0.45, -0.05, 1000, 540, 980)
items = [("bottle", -1.9 + k * 0.1, -0.15 - k * 0.05, 0) for k in range(12)] + [("suitcase", -3.4, -1.6, 1)]
p = L.beach(c, items=items)
save("1_voda", L.svg(p, 0, overlay=hud("ДЕНЬ 1") + pill("12 × 0,5 Л = 6 Л", "w", 1) + pill("6 Л ÷ 6 = 1 Л", "r", 2) + cap("ЭТО *ДВА ДНЯ*")))

# 2. герой поднимается у кромки воды, вдали хвост самолёта
c = I.Cam(-3.5, 1.3, 6.0, 0.55, 0.0, 760, 540, 980)
p = L.beach(c, items=[("panel", 0.4, 0.5, 0), ("suitcase", -1.0, 1.2, 2)])
put(p, C.person("hero", view="front", face="shocked", rim=RIM, arms="down"), 1.0, 0.0)
save("2_bereg", L.svg(p, 0, overlay=hud("ДЕНЬ 1") + cap("ХВОСТ В *100 МЕТРАХ*")))

# 3. шестеро на пляже
c = I.Cam(-1.0, 1.35, 7.5, 0.25, 0.0, 760, 540, 960)
p = L.beach(c, items=[("seat", -5.8, -1.6, 0), ("suitcase", -2.4, -1.6, 0), ("suitcase", -5.2, 1.4, 1), ("panel", 1.0, -2.6, 0)])
put(p, C.person("pilot", view="front", face="tired", sit=True, rim=RIM), -4.6, -0.5)
put(p, C.person("pass_w", view="front", face="worried", rim=RIM), -3.4, 0.3)
put(p, C.person("pass_g", view="front", face="scared", rim=RIM), -2.8, 0.6)
put(p, C.person("pass_m1", view="front", face="serious", rim=RIM), -0.3, -0.4)
put(p, C.person("pass_m2", view="front", face="angry", rim=RIM), 0.8, -0.8)
put(p, C.person("hero", view="front", face="determined", rim=RIM), -1.6, 1.8)
save("3_shestero", L.svg(p, 0, overlay=hud("ДЕНЬ 1") + pill("ВЫЖИЛИ 6", "w", 1) + cap("ВЫЖИЛИ *ШЕСТЕРО*")))

# 4. вид сверху: огромная буква V из обломков на песке
c = I.Cam(-3.2, 34.0, 1.0, 0.0, -1.42, 900, 540, 960)
p = L.beach(c)
for sg in (-1, 1):  # два плеча буквы V: полосы обшивки, по 14 м
    A0 = (-4.0, -3.0); A1 = (-4.0 + sg * 6.5, -16.0)
    nx, nz = (A1[1] - A0[1]), -(A1[0] - A0[0]); nl = math.hypot(nx, nz); nx, nz = nx / nl * 0.7, nz / nl * 0.7
    p.poly([(A0[0] - nx, 0.03, A0[1] - nz), (A0[0] + nx, 0.03, A0[1] + nz), (A1[0] + nx, 0.03, A1[1] + nz), (A1[0] - nx, 0.03, A1[1] - nz)], "#eef1f4", emissive=True)
    for k in range(1, 7):
        u = k / 7; X = A0[0] + (A1[0] - A0[0]) * u; Z = A0[1] + (A1[1] - A0[1]) * u
        A, B = c.p(X - nx, 0.04, Z - nz), c.p(X + nx, 0.04, Z + nz)
        p.raw(A[2] - 0.1, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="#9aa4ac" stroke-width="3"/>')
put(p, C.person("hero", view="back", rim=RIM), 0.6, -12.0)
save("4_V", L.svg(p, 0, overlay=hud("ДЕНЬ 2") + pill("V = НУЖНА ПОМОЩЬ", "w", 1) + pill("X = НУЖЕН ВРАЧ", "y", 2) + cap("ВИДНО *СВЕРХУ*")))

# 5. закат: три костра треугольником, белый дым
c = I.Cam(-4.5, 1.5, 9.0, 0.3, 0.02, 760, 540, 960)
p = L.beach(c, night=0.0, sun_x=0.85)
fires = [(-3.0, -2.0), (-6.0, -6.5), (0.0, -6.5)]
for k, (fx, fz) in enumerate(fires):
    q = c.p(fx, 0, fz); sc = c.f / q[2]; s_ = ""
    for j in range(10):
        hh = (0.6 + j * 0.9) * sc; r = (0.4 + j * 0.25) * sc
        s_ += f'<circle cx="{q[0] + j * j * 0.06 * sc:.1f}" cy="{q[1] - hh:.1f}" r="{r:.1f}" fill="#f4f2ee" opacity="{0.75 - j * 0.06:.2f}"/>'
    s_ += f'<path d="M{q[0] - .5 * sc:.1f} {q[1]:.1f} Q{q[0]:.1f} {q[1] - 1.4 * sc:.1f} {q[0] + .5 * sc:.1f} {q[1]:.1f} Z" fill="#ff8a1a" stroke="#14110f" stroke-width="2"/><path d="M{q[0] - .25 * sc:.1f} {q[1]:.1f} Q{q[0]:.1f} {q[1] - .8 * sc:.1f} {q[0] + .25 * sc:.1f} {q[1]:.1f} Z" fill="#ffe04a"/>'
    p.raw(q[2], s_); p.glow(fx, 0.4, fz, 1.6, "#ffb040", 0.5)
put(p, C.person("hero", view="side", rim="#ffc890", arms="hold"), -1.8, -3.8, flip=True)
save("5_kostry", L.svg(p, 0, overlay='<rect width="1080" height="1920" fill="#ff9a40" opacity=".18" style="mix-blend-mode:multiply"/>' + hud("ДЕНЬ 2") + pill("3 КОСТРА = SOS", "w", 1) + cap("БЕЛЫЙ *ДЫМ*")))

# 6. ночь, дождь, вода с чехлов в бутылки
c = I.Cam(-3.0, 1.3, 6.5, 0.2, 0.0, 760, 540, 960)
p = L.beach(c, night=1.0, rain=1.0)
# брезент между двумя палками провисает, вода стекает струйкой в бутылку
P1, P2, P3_, P4_ = c.p(-5.2, 1.7, 1.2), c.p(-3.0, 1.6, 1.0), c.p(-3.1, 1.15, 2.4), c.p(-5.3, 1.25, 2.6)
M_ = c.p(-4.1, 1.05, 1.8)
p.raw(P1[2] - 0.3, f'<path d="M{P1[0]:.0f} {P1[1]:.0f} L{P2[0]:.0f} {P2[1]:.0f} Q{(P2[0] + P3_[0]) / 2:.0f} {M_[1]:.0f} {P3_[0]:.0f} {P3_[1]:.0f} L{P4_[0]:.0f} {P4_[1]:.0f} Q{M_[0]:.0f} {M_[1] + 30:.0f} {P1[0]:.0f} {P1[1]:.0f} Z" fill="#2c4a7a" stroke="#14110f" stroke-width="4"/>')
for X, Z, top in ((-5.2, 1.2, 1.7), (-3.0, 1.0, 1.6), (-3.1, 2.4, 1.15), (-5.3, 2.6, 1.25)):
    A, B = c.p(X, 0, Z), c.p(X, top, Z); p.raw(A[2] - 0.2, f'<line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="#14110f" stroke-width="9"/><line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="#6a4a2a" stroke-width="5"/>')
S0, S1 = c.p(-4.1, 1.05, 1.8), c.p(-4.1, 0.24, 1.8)
p.raw(S0[2] - 0.4, f'<line x1="{S0[0]:.0f}" y1="{S0[1]:.0f}" x2="{S1[0]:.0f}" y2="{S1[1]:.0f}" stroke="#bfe4f4" stroke-width="5" opacity=".9"/>')
p.jar(-4.1, 0, 1.8, 0.06, 0.24, "#bfe4f4", lid="#2c6aa0", label=None)
put(p, C.person("hero", view="front", face="relieved", rim="#8ab0e0"), -2.2, 3.0)
save("6_dozhd", L.svg(p, 0.3, night=1.0, rain=1.0, overlay=hud("НОЧЬ 2") + pill("3 + 4 = 7 Л", "w", 1) + cap("НОЧЬЮ *ДОЖДЬ*")))

# 7. утро: следы босых ног к джунглям
c = I.Cam(-4.6, 0.9, 1.8, -0.62, -0.2, 820, 540, 820)
p = L.beach(c, sun_x=0.2)
sv = ""
for k in range(16):
    X = -5.4 - k * 0.45 + 0.08 * (k % 2); Z = 0.5 - k * 0.65
    q = c.p(X, 0.01, Z)
    if q[2] > 0.5:
        sc = c.f / q[2]; rx = 0.09 * sc; ry = max(rx * 0.35, rx * c.y / q[2] * 2.2)
        sv += f'<ellipse cx="{q[0]:.1f}" cy="{q[1]:.1f}" rx="{rx:.1f}" ry="{max(1, ry):.1f}" fill="#6a5432" opacity=".85"/>'
        sv += "".join(f'<circle cx="{q[0] + (j - 2) * rx * .45:.1f}" cy="{q[1] - ry * 1.3:.1f}" r="{max(.6, rx * .16):.1f}" fill="#8a7046" opacity=".75"/>' for j in range(5))
p.raw(3000, sv)
save("7_sledy", L.svg(p, 0, overlay=hud("ДЕНЬ 3") + cap("СЛЕДЫ *НЕ ВАШИ*")))

subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *files], check=True)
print(len(files))
