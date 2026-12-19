#!/usr/bin/env python3
"""Часть 3 «День 540»: ключевые кадры на утверждение (только кадры, без видео).
python3 p3_stills.py  -> illus_out/p3_*.png"""
import math, os, subprocess
import illus as I, char as C
C.TIRED = True  # полтора года под землёй
import a_illus as AI

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "illus_out")
FONT = AI.FONT; esc = AI.esc


def cap(text, y=1200, size=86):
    segs = text.split("*"); spans = ""
    for k, sg in enumerate(segs):
        if sg:
            spans += f'<tspan fill="{"#ff3b30" if k % 2 else "#ffffff"}">{esc(sg)}</tspan>'
    n = len(text.replace("*", "")); sc = min(1.0, 980 / (n * size * 0.64))
    return (f'<g transform="translate(540 {y}) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" xml:space="preserve" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'stroke="#0d0b0a" stroke-width="14" stroke-linejoin="round" paint-order="stroke">{spans}</text></g>')


def hud(txt, tag=None, kind="r"):
    w = len(txt) * 15 + 40
    s = (f'<g transform="translate(40 60)"><rect width="{w}" height="46" rx="10" fill="#0e0f14" opacity=".72" stroke="#3a3c46" stroke-width="2"/>'
         f'<text x="{w / 2}" y="31" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#c8ccd8">{esc(txt)}</text></g>')
    if tag:
        tw = len(tag) * 17 + 36; fill = {"r": "#d8362b", "y": "#f2c94c"}[kind]; fg = {"r": "#ffffff", "y": "#1d1a17"}[kind]
        s += (f'<g transform="translate({40 + w + 14} 60)"><rect width="{tw}" height="46" rx="10" fill="{fill}" stroke="#14110f" stroke-width="3"/>'
              f'<text x="{tw / 2}" y="32" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="26" fill="{fg}">{esc(tag)}</text></g>')
    return s


def pill(text, kind="w", slot=0):
    return AI.pill(1.0, 0.0, 99.0, text, kind, slot)


def poll():
    return (f'<g transform="translate(540 1560)"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57" stroke="#14110f" stroke-width="6"/><text x="-180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
            f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a" stroke="#14110f" stroke-width="6"/><text x="180" y="28" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')


def person(name, **kw):
    return C.person(name, **kw)


def save(name, pic, overlay="", **kw):
    fn = os.path.join(OUT, f"p3_{name}.svg"); open(fn, "w").write(pic.svg(overlay=overlay, **kw)); return fn


KW = dict(sky="#101014", particles=("dust", 40), vignette=0.7, grain=0)
files = []

# 1. День 540: пустые полки, герой смотрит на них
I.FILL, I.CAL_MARKS = 0.16, 35
c = I.Cam(-0.3, 1.25, 1.0, 0, .06, 800); p = I.bunker(c, dim=True, lived=True)
AI.put(p, person("hero", view="side", face="tired", arms="down", rim="#ffb060"), -1.6, -1.5, flip=True)
files.append(save("1_den540", p, hud("ДЕНЬ 540", "4. ЕДА") + pill("ЕДА: 1 280 ПОРЦИЙ", "w", 1) + pill("= 71 ДЕНЬ", "r", 2) + cap("ЕДЫ ОСТАЛОСЬ НА *71 ДЕНЬ*", 1300), **KW))

# 2. Шестеро: семья и Макс
c = I.Cam(-0.9, 1.15, 1.2, 0, .05, 820); p = I.bunker(c, dim=True, lived=True)
for n, x, f in (("grandpa", -2.5, "tired"), ("mom", -2.0, "sad"), ("girl", -1.55, "sad"), ("kid", -1.15, "tired")):
    AI.put(p, person(n, view="side", face=f, sit=1.0, rim="#ffb060"), x, -3.25)
for n, x, z, f in (("hero", -1.5, -2.2, "serious"), ("friend", -0.4, -2.3, "tired")):
    AI.put(p, person(n, view="front", face=f, rim="#ffb060"), x, z)
files.append(save("2_shestero", p, hud("ДЕНЬ 540") + pill("6 × 3 = 18 ПОРЦИЙ В ДЕНЬ", "w", 1) + cap("В БУНКЕРЕ *ШЕСТЕРО*", 1300), **KW))

# 3. Воздух крутят руками
I.FILL, I.CAL_MARKS = 1.0, 22
c = I.Cam(0.4, 1.15, 0.9, 0, .05, 760); p = I.techroom(c, t=1.3, manual=True)
AI.put(p, person("friend", view="front", face="tired", arms="crank", t=1.3, rim="#ffc890"), -0.1 + 0.4575, -2.65, dz=-0.5)
AI.put(p, person("hero", view="front", face="serious", rim="#ffc890"), -0.75, -1.5)
files.append(save("3_fvu_ruki", p, hud("ДЕНЬ 540", "ВОЗДУХ", "y") + cap("ВОЗДУХ КРУТЯТ *РУКАМИ*", 1300), **KW))

# 4. Еда под замком
I.FILL, I.CAL_MARKS = 0.2, 35
c = I.Cam(-1.6, 1.3, -0.3, 0, .05, 900); p = I.bunker(c, dim=True, lived=True)
for yy in (0.85, 1.4):
    I.sag(p, (-3.0, yy, -3.93), (-0.3, yy, -3.93), col="#8a9198", w=7, drop=0.07)
q = c.p(-1.65, 1.12, -3.92); rr = 0.1 * c.f / q[2]
p.raw(q[2] - 0.2, f'<path d="M{q[0] - rr * .6:.1f} {q[1] - rr * .2:.1f} v{-rr * .8:.1f} a{rr * .6:.1f} {rr * .6:.1f} 0 0 1 {rr * 1.2:.1f} 0 v{rr * .8:.1f}" fill="none" stroke="#c8ccd0" stroke-width="{rr * .22:.1f}"/>'
                    f'<rect x="{q[0] - rr:.1f}" y="{q[1] - rr * .3:.1f}" width="{rr * 2:.1f}" height="{rr * 1.5:.1f}" rx="{rr * .2:.1f}" fill="#b8962e" stroke="{I.INK}" stroke-width="2.5"/>'
                    f'<circle cx="{q[0]:.1f}" cy="{q[1] + rr * .35:.1f}" r="{rr * .22:.1f}" fill="#1a1a1a"/>')
AI.put(p, person("hero", view="front", face="serious", arms="count", prop="key", rim="#ffb060"), -0.5, -2.3)
files.append(save("4_zamok", p, hud("ДЕНЬ 103") + pill("ПРОПАЛО 12 БАНОК", "r", 1) + cap("ЕДА ПОД *ЗАМКОМ*", 1300), **KW))

# 5. Солярка
I.FILL, I.CAL_MARKS = 1.0, 22
c = I.Cam(0.9, 1.3, 0.9, 0, .05, 760); p = I.techroom(c, t=2.0, fx={"light": 1.0}, gauge=(780, 7260))
AI.put(p, person("hero", view="front", face="serious", rim="#ffc890"), -0.9, -1.5)
files.append(save("5_solyarka", p, hud("ДЕНЬ 540", "СВЕТ", "y") + pill("7 260 − 540 × 12 = 780 Л", "w", 1) + pill("= 65 ДНЕЙ", "r", 2) + cap("ЕЩЁ *65 ДНЕЙ* СВЕТА", 1300), **KW))

# 6. Рация
I.FILL, I.CAL_MARKS = 0.2, 35
c = I.Cam(1.4, 1.2, 3.4, 0.28, .04, 800); p = I.bunker(c, dim=True, lived=True)
AI.put(p, person("hero", view="side", face="tired", arms="hold", rim="#9ad0ff"), 1.6, 1.0)
rx, ry, _ = c.p(2.45, 1.0, 1.0); p.glow(2.45, 1.0, 1.1, 0.7, "#5aff9a", 0.35)
bub = (f'<g transform="translate({rx - 40:.0f} {ry - 260:.0f})"><path d="M0 0 L320 0 Q340 0 340 20 L340 100 Q340 120 320 120 L90 120 L40 160 L56 120 L20 120 Q0 120 0 100 Z" fill="#f6f1e6" stroke="#14110f" stroke-width="5"/>'
       f'<text x="170" y="82" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="56" fill="#1d1a17">ш-ш-ш…</text></g>')
files.append(save("6_ratsiya", p, hud("ДЕНЬ 540", "НОЧЬ", "y") + bub + cap("ПОЛТОРА ГОДА — *ШИПЕНИЕ*", 1300), **KW))

# 7. Пятеро у лестницы, герой лезет
I.FILL, I.CAL_MARKS = 0.2, 35
c = I.Cam(-0.3, 1.25, 1.2, 0, .1, 760); p = I.bunker(c, dim=True, lived=True)
for n, x, f in (("grandpa", -2.2, "serious"), ("mom", -1.55, "worried"), ("girl", -1.0, "scared"), ("kid", -0.55, "scared"), ("friend", 0.15, "serious")):
    AI.put(p, person(n, view="front", face=f, rim="#ffb060"), x, -2.0)
AI.put(p, person("hero", view="back", arms="climb", step=1.0, t=0.2, rim="#ffb060"), 1.0, -3.2, 0.9)
files.append(save("7_lestnitsa", p, hud("ДЕНЬ 540", "УТРО", "y") + cap("ПЯТЕРО *МОЛЧАТ*", 1300), **KW))

# 8. Люк открыт: серое небо
c = I.Cam(1.0, 1.4, -2.35, 0, 1.3, 1000); p = I.bunker_up(c, outside="ash")
files.append(save("8_lyuk", p, hud("ДЕНЬ 540") + cap("НО ЭТО *НЕ СОЛНЦЕ*", 1180) + poll() + pill("ВЫХОДИТЬ?", "w", 1), sky="#0c0a0a", particles=("ash", 60), vignette=0.6, grain=0))

# 9. Снаружи: герой, плохо
c = I.Cam(1.0, 1.4, 3.4, 0, 0, 760, 540, 860); p = I.wasteland(c, clear=((1.0, 0.8, 0.6),))
AI.put(p, person("hero", view="front", face="anxious", arms="head", rim="#d8a070"), 1.0, 0.8)
files.append(save("9_snaruzhi", p, hud("ДЕНЬ 540", "СНАРУЖИ") + cap("ГОЛОВА *КРУЖИТСЯ*", 1500), sky="#3a322e", particles=("ash", 260), vignette=0.65, grain=0))

# 10. Снаружи: общий план
c = I.Cam(-1.9, 1.55, 4.6, 0, 0, 600, 540, 820); p = I.wasteland(c, clear=((0.9, -0.4, 0.6),))
AI.put(p, person("hero", view="back", rim="#d8a070"), 0.9, -0.4)
files.append(save("10_gorod", p, hud("ДЕНЬ 540", "СНАРУЖИ") + cap("ГОРОДА *БОЛЬШЕ НЕТ*", 1500), sky="#3a322e", particles=("ash", 260), vignette=0.65, grain=0))

only = os.environ.get("ONLY")
if only:
    files = [f for f in files if any(o in f for o in only.split(","))]
subprocess.run(["node", os.path.join(HERE, "render_frames.js"), "--png", *files], check=True)
print(len(files), "кадров")
