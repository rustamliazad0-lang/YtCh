#!/usr/bin/env python3
"""Бункер 6 «Макс признался: их ещё четверо»: ключевые кадры на утверждение -> p6_out/*.png"""
import math, os, random, subprocess
import illus as I, char as C, a_illus as AI
import p4_scenes as S
import p5_frames as F5
from p5_frames import cap, hud
from p4core import look, K, M, FONT

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "p6_out")
files = []
NIGHT = '<rect width="1080" height="1920" fill="#06101e" opacity=".42"/>'


def save(name, svg):
    fn = os.path.join(OUT, f"{name}.svg"); open(fn, "w").write(svg); files.append(fn)


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


def flat(body, h=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{body}{h}</svg>'


def tanks():
    """Два дыхательных аппарата за спиной (вид со спины, локальные единицы рига)."""
    o = ""
    for dx in (-70, 10):
        o += (f'<rect x="{dx}" y="-800" width="66" height="270" rx="30" fill="#e8b82a" stroke="#14110f" stroke-width="7"/>'
              f'<rect x="{dx + 22}" y="-826" width="22" height="30" fill="#2a2a2a" stroke="#14110f" stroke-width="5"/>')
    o += '<path d="M-90 -790 L-60 -560 M90 -790 L60 -560" stroke="#1e1e20" stroke-width="16"/>'
    return o


def f1_confess():
    c = I.Cam(1.9, 1.35, 2.6, 0.0, 0.04, 1050, 540, 960)
    p = I.bunker(c, dim=True, lived=True)
    p.glow(2.4, 0.95, 1.05, 0.9, "#6ad890", 0.55)
    S.put(p, C.person("friend", view="side", arms="hold", face="sad", rim="#7ad8a0"), 1.7, 1.0)
    sv = p.svg(sky="#0a0a10", particles=("dust", 25), vignette=0.85, grain=0)
    save("p6_01_confess", add(sv, NIGHT + hud("ДЕНЬ 544") + cap("*Нас не шестеро.*", 1320, 86) + cap("Их ещё четверо.", 1420, 74)))


def f2_return():
    c = I.Cam(0.2, 0.9, 0.6, 0.15, 0.32, 720)
    p = I.bunker(c, hatch_open=True, dim=True, lived=True)
    body = C.person("hero_out", view="back", arms="climb", step=1.0, t=0.4, rim="#c8c0b0") + tanks()
    S.put_in_hatch(p, body, 1.0, -3.2, 0.9)
    sv = p.svg(sky="#101014", particles=("dust", 50), vignette=0.7, grain=0)
    save("p6_02_return", add(sv, hud("ДЕНЬ 544", "БУНКЕР") + cap("Ты вернулся с *двумя аппаратами*.", 1380, 72)))


def f3_table():
    c = look(0.6, 1.5, 1.2, -0.9, 0.85, -2.6, 820, 540, 960)
    p = I.bunker(c, dim=True, lived=True)
    # Макс сидит на лавке у задней стены (лавка есть в бункере), семья стоит по бокам, герой спиной к нам
    S.put(p, C.person("friend", view="front", sit=True, face="sad", rim="#c8c0b0"), -1.15, -3.55)
    for n, x, z, f in (("grandpa", -2.35, -3.0, "worried"), ("mom", -1.85, -2.85, "worried"), ("girl", -0.35, -2.9, "scared"), ("kid", 0.05, -2.8, "scared")):
        S.put(p, C.person(n, view="front", face=f, rim="#c8c0b0", blink=False), x, z)
    S.put(p, C.person("hero_out", view="back", rim="#c8c0b0") + tanks(), 0.75, -1.2)
    sv = p.svg(sky="#101014", particles=("dust", 40), vignette=0.75, grain=0)
    save("p6_03_table", add(sv, hud("ДЕНЬ 544", "БУНКЕР") + cap("«Макс, кто ждёт *сигнала*?»", 1380, 76)))


def f4_map():
    s = '<rect width="1080" height="1920" fill="#1a1816"/><g transform="translate(0 -90)">'
    s += '<rect x="60" y="240" width="960" height="1000" rx="30" fill="#e8dcc0" stroke="#111" stroke-width="10"/>'
    for i in range(12):
        s += f'<line x1="{60 + i * 80}" y1="240" x2="{60 + i * 80}" y2="1240" stroke="#c8b898" stroke-width="2"/><line x1="60" y1="{240 + i * 84}" x2="1020" y2="{240 + i * 84}" stroke="#c8b898" stroke-width="2"/>'
    s += f'<rect x="150" y="1040" width="80" height="80" fill="#6a6058" stroke="#111" stroke-width="6"/><text x="190" y="1160" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="32" fill="#2a2420">БУНКЕР</text>'
    s += f'<rect x="420" y="800" width="80" height="60" fill="#c0392b" stroke="#111" stroke-width="5"/><text x="460" y="890" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#2a2420">ПОЖАРНАЯ 2 км</text>'
    s += (f'<g transform="translate(860 360)"><path d="M0 0 L-40 120 L40 120 Z" fill="none" stroke="#111" stroke-width="8"/><path d="M-70 -40 Q0 40 70 -40" fill="none" stroke="#111" stroke-width="10"/>'
          f'<line x1="0" y1="-20" x2="0" y2="0" stroke="#111" stroke-width="8"/><text x="0" y="170" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="#2a2420">РЛС</text></g>')
    s += '<path d="M190 1080 C360 900 600 640 860 480" fill="none" stroke="#2a2420" stroke-width="8" stroke-dasharray="4 16" stroke-linecap="round"/>'
    s += f'<text x="560" y="700" font-family="{FONT}" font-weight="900" font-size="64" fill="#2a2420" transform="rotate(-40 560 700)">6 км</text>'
    s += f'<circle cx="190" cy="1080" r="260" fill="none" stroke="#d8362b" stroke-width="5" stroke-dasharray="18 12" opacity=".8"/>'
    s += '</g>'
    save("p6_04_map", flat(s, hud("ДЕНЬ 544", "МАКС") + cap("Радиолокационная станция, *6 км*.", 1380, 70)))


def bars_card(title, rows, unit):
    s = '<rect width="1080" height="1920" fill="#1a1816"/>'
    s += f'<text x="540" y="330" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#f0e8d8">{title}</text>'
    mx = max(v for _, v, _ in rows)
    for i, (lab, v, col) in enumerate(rows):
        y = 470 + i * 260; w = 820 * v / mx
        s += f'<text x="130" y="{y}" font-family="{FONT}" font-weight="800" font-size="46" fill="{col}">{lab}</text>'
        s += f'<rect x="130" y="{y + 30}" width="{w:.0f}" height="120" rx="20" fill="{col}"/><text x="{130 + w - 24:.0f}" y="{y + 112}" text-anchor="end" font-family="{FONT}" font-weight="900" font-size="70" fill="#1a1816">{v} {unit}</text>'
    return s


def f5_food():
    s = bars_card("ЕДА: 1 190 ПОРЦИЙ", [("6 человек × 3 раза", 66, "#2f9a5a"), ("10 человек × 3 раза", 40, "#d8362b")], "дней")
    s += f'<text x="540" y="1100" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="40" fill="#b8b0a0">1 190 ÷ 18 ≈ 66   ·   1 190 ÷ 30 ≈ 40</text>'
    save("p6_05_food", flat(s, hud("ДЕНЬ 545", "РАСЧЁТ") + cap("Десятерым еды на *сорок дней*.", 1380, 72)))


def f6_fuel():
    s = bars_card("СОЛЯРКА", [("720 л ÷ 12 л в сутки", 60, "#f2c94c"), ("+400 л от них", 93, "#2f9a5a")], "дней")
    s += f'<text x="540" y="1100" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="40" fill="#b8b0a0">1 120 ÷ 12 ≈ 93</text>'
    save("p6_06_fuel", flat(s, hud("ДЕНЬ 545", "РАСЧЁТ") + cap("С их соляркой *93 дня* света.", 1380, 72)))


def f7_family():
    c = look(-0.6, 1.3, -1.2, -1.2, 1.1, -3.2, 900, 540, 960)
    p = I.bunker(c, dim=True, lived=True)
    for n, x, z, f in (("mom", -1.5, -3.1, "worried"), ("girl", -1.05, -3.0, "scared"), ("kid", -0.65, -2.95, "scared"), ("grandpa", -2.05, -3.0, "serious")):
        S.put(p, C.person(n, view="front", face=f, rim="#c8c0b0"), x, z)
    sv = p.svg(sky="#101014", particles=("dust", 30), vignette=0.8, grain=0)
    save("p6_07_family", add(sv, hud("ДЕНЬ 545", "БУНКЕР") + cap("Соседям вы *не открыли*.", 1380, 76)))


def f8_hatch():
    c = look(-0.2, 1.1, 0.2, 1.0, 2.8, -3.0, 820, 540, 1000)
    p = I.bunker(c, dim=True, lived=True)
    hx, hy, hd = c.p(1.0, 2.79, -3.0)
    sv = p.svg(sky="#0a0a10", particles=("dust", 30), vignette=0.9, grain=0)
    rays = "".join(f'<path d="M{hx - 40 + k * 40:.0f} {hy:.0f} L{hx - 260 + k * 260:.0f} 1600" stroke="#fff4d0" stroke-width="30" opacity=".10"/>' for k in range(3))
    over = NIGHT + f'<defs><radialGradient id="hg8"><stop offset="0" stop-color="#fff4d0" stop-opacity=".55"/><stop offset="1" stop-color="#fff4d0" stop-opacity="0"/></radialGradient></defs><ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="230" ry="110" fill="url(#hg8)"/>' + rays
    over += hud("НОЧЬ 545") + cap("Открыть им люк?", 1340, 80) + cap("*ДА* или *НЕТ*", 1430, 70)
    save("p6_08_hatch", add(sv, over))


if __name__ == "__main__":
    for f in (f1_confess, f2_return, f3_table, f4_map, f5_food, f6_fuel, f7_family, f8_hatch):
        f()
    subprocess.run(["node", os.path.join(HERE, "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
