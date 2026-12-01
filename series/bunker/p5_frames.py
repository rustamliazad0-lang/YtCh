#!/usr/bin/env python3
"""Бункер 5 «2 км за 20 минут: пожарная часть»: ключевые кадры на утверждение -> p5_out/*.png"""
import math, os, random, subprocess, sys
import illus as I, char as C, a_illus as AI
import p4_scenes as S
from p4core import look, K, M, FONT

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "p5_out")
files = []
RIM = S.RIM_OUT


def save(name, svg):
    fn = os.path.join(OUT, f"{name}.svg"); open(fn, "w").write(svg); files.append(fn)


def cap(text, y=1500, size=84):
    parts = text.split("*")
    sp = "".join(f'<tspan fill="{"#ffcf4a" if k % 2 else "#ffffff"}">{p}</tspan>' for k, p in enumerate(parts) if p)
    n = len(text.replace("*", "")); size = min(size, int(1650 / max(1, n)))
    return (f'<text x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'style="paint-order:stroke" stroke="#111" stroke-width="14" stroke-linejoin="round">{sp}</text>')


def hud(day="ДЕНЬ 543", tag=None, timer=None):
    s = f'<rect x="40" y="58" width="190" height="56" rx="12" fill="#151515" opacity=".85"/><text x="135" y="98" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="#e8e8e8">{day}</text>'
    if tag:
        s += f'<rect x="246" y="58" width="{len(tag) * 22 + 34}" height="56" rx="12" fill="#d8362b"/><text x="{263 + len(tag) * 11}" y="98" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="30" fill="#fff">{tag}</text>'
    if timer:
        s += (f'<rect x="842" y="58" width="198" height="56" rx="12" fill="#151515" stroke="#e8b830" stroke-width="3" opacity=".9"/>'
              f'<circle cx="876" cy="86" r="13" fill="none" stroke="#e8b830" stroke-width="3"/><line x1="876" y1="86" x2="876" y2="78" stroke="#e8b830" stroke-width="3"/>'
              f'<text x="960" y="98" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="34" fill="#ffd24a">{timer}</text>')
    return s


def bike_svg(ph=0.0, col="#2e5a4a"):
    """Старый велосипед деда в профиль, локальные единицы рига (1000 = 1,75 м), колёса стоят на 0."""
    R = 194; ax, bx = -300, 300; y = -R
    sp = ""
    for cx in (ax, bx):
        sp += f'<circle cx="{cx}" cy="{y}" r="{R}" fill="none" stroke="{K}" stroke-width="26"/><circle cx="{cx}" cy="{y}" r="{R}" fill="none" stroke="#2a2a2a" stroke-width="16"/>'
        for k in range(12):
            a = ph + k * math.pi / 6
            sp += f'<line x1="{cx}" y1="{y}" x2="{cx + math.cos(a) * (R - 8):.0f}" y2="{y + math.sin(a) * (R - 8):.0f}" stroke="#9a9a96" stroke-width="3"/>'
        sp += f'<circle cx="{cx}" cy="{y}" r="16" fill="#8a8a86" stroke="{K}" stroke-width="5"/>'
    crank = (-20, -200); seat = (-120, -560); head = (210, -600)
    fr = f'M{ax} {y} L{crank[0]} {crank[1]} L{seat[0] + 10} {seat[1] + 30} Z M{crank[0]} {crank[1]} L{head[0] - 10} {head[1] + 50} L{seat[0] + 10} {seat[1] + 40} M{head[0]} {head[1]} L{bx} {y}'
    sp += f'<path d="{fr}" fill="none" stroke="{K}" stroke-width="30" stroke-linejoin="round" stroke-linecap="round"/><path d="{fr}" fill="none" stroke="{col}" stroke-width="18" stroke-linejoin="round" stroke-linecap="round"/>'
    sp += f'<path d="M{seat[0] - 60} {seat[1] - 6} q60 -22 120 0 l-20 18 h-80 z" fill="#3a2a22" stroke="{K}" stroke-width="7"/>'
    sp += f'<path d="M{head[0]} {head[1]} l-10 -70 q40 -20 90 6" fill="none" stroke="{K}" stroke-width="18" stroke-linecap="round"/><path d="M{head[0]} {head[1]} l-10 -70 q40 -20 90 6" fill="none" stroke="#8a8a86" stroke-width="9" stroke-linecap="round"/>'
    pa = ph * 1.0
    p1 = (crank[0] + 70 * math.cos(pa), crank[1] + 70 * math.sin(pa)); p2 = (crank[0] - 70 * math.cos(pa), crank[1] - 70 * math.sin(pa))
    sp += f'<line x1="{p1[0]:.0f}" y1="{p1[1]:.0f}" x2="{p2[0]:.0f}" y2="{p2[1]:.0f}" stroke="{K}" stroke-width="16" stroke-linecap="round"/><circle cx="{crank[0]}" cy="{crank[1]}" r="38" fill="none" stroke="{K}" stroke-width="10"/>'
    sp += f'<path d="M{ax - 40} {y - 150} q120 -40 220 10" fill="none" stroke="{K}" stroke-width="12"/>'   # крыло
    sp += f'<rect x="{ax - 110}" y="{y - 260}" width="170" height="90" rx="10" fill="#6a5238" stroke="{K}" stroke-width="7"/>'          # багажник с рюкзаком
    return sp, seat, head, (p1, p2)


def rider(ph=0.0, view="side"):
    """Велосипед и герой на нём: сидит, руки на руле, ноги на педалях (сидячая поза рига поднята на седло)."""
    b, seat, head, ped = bike_svg(ph)
    body = C.person("hero_out", view="side", sit=True, arms="push", rim=RIM, face="determined")
    return b + f'<g transform="translate({seat[0] + 40} {seat[1] + 270})">{body}</g>'


def embankment(pic, z=-14.0, h=1.5, top=3.0, x0=-40, x1=40):
    """Насыпь железной дороги вдоль X: откосы, щебень, шпалы, два рельса блестят."""
    zf, zb = z + top / 2, z - top / 2
    pic.poly([(x0, 0, zf + h * 1.6), (x1, 0, zf + h * 1.6), (x1, h, zf), (x0, h, zf)], "#5a544e", emissive=True, stroke=False)   # ближний откос
    pic.poly([(x0, h, zf), (x1, h, zf), (x1, h, zb), (x0, h, zb)], "#6e6862", emissive=True, stroke=False, depth=None)
    c = pic.cam; rnd = random.Random(4)
    x = x0
    while x < x1:  # шпалы
        A, B = c.p(x, h + .02, zf - .35), c.p(x + .25, h + .02, zb + .35)
        if A[2] > .5 and B[2] > .5:
            q = [c.p(x, h + .03, zf - .3), c.p(x + .25, h + .03, zf - .3), c.p(x + .25, h + .03, zb + .3), c.p(x, h + .03, zb + .3)]
            pic.raw(max(p[2] for p in q) - .01, f'<polygon points="{" ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in q)}" fill="#3e3228" stroke="{K}" stroke-width="1.2"/>')
        x += .65
    for zz in (z + .72, z - .72):  # рельсы
        A, B = c.p(x0, h + .14, zz), c.p(x1, h + .14, zz)
        if A[2] > .3 and B[2] > .3:
            pic.raw(min(A[2], B[2]) - .02, f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{K}" stroke-width="7"/><line x1="{A[0]:.1f}" y1="{A[1] - 2:.1f}" x2="{B[0]:.1f}" y2="{B[1] - 2:.1f}" stroke="#a8a49c" stroke-width="3"/>')
    for k in range(200):  # щебень и пепел на откосе
        X = rnd.uniform(x0, x1); t_ = rnd.random(); Y = h * (1 - t_); Z = zf + h * 1.6 * t_
        q = c.p(X, Y, Z)
        if q[2] > .5:
            pic.raw(q[2] - .005, f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{max(.8, .04 * c.f / q[2]):.1f}" fill="#8a847c" opacity=".7"/>')


def frame_hook():
    c = I.Cam(14.2, 0.55, -6.2, 0.0, 0.13, 1050, 540, 1050)
    pic = I.wasteland(c, 0.0, clear=((14.5, -12.0, 4.0),), gres=0.5)
    embankment(pic)
    S.put(pic, rider(0.9), 14.4, -14.0, Y=1.6, flip=True)
    save("p5_01_hook", S.out_svg(pic, 0.0, 240, overlay=hud("ДЕНЬ 544", "СНАРУЖИ", "00:00") + cap("До пожарной части *2 км*.", 1320) + cap("А снаружи у тебя *20 минут*.", 1420, 70)))


def frame_max():
    c = I.Cam(1.9, 1.35, 3.4, 0.0, 0.04, 900, 540, 960)
    pic = I.bunker(c, hatch_open=False, dim=True, lived=True)
    S.put(pic, C.person("friend", view="side", arms="hold", face="serious", rim="#7ad8a0"), 1.7, 1.0, flip=True)
    pic.glow(2.4, 0.95, 1.05, 0.9, "#6ad890", 0.6)
    sv = pic.svg(sky="#0a0a10", particles=("dust", 30), vignette=0.85, grain=0)
    over = '<rect width="1080" height="1920" fill="#06101e" opacity=".42"/>' + hud("НОЧЬ 543") + cap("И его шёпот: *«Рано»*.", 1380)
    save("p5_02_max", sv.replace("</svg>", over + "</svg>"))


def frame_bike_wall():
    """Велосипед в соседском гараже (там же, где канистра масла в части 4): под упавшим листом профнастила."""
    c = look(-9.6, 1.3, -8.2, -12.8, 0.45, -9.3, 900, 540, 960)
    pic = I.wasteland(c, 0.0, clear=((-12.0, -10.2, 2.8),), gres=0.5)
    S.garage_set(pic, 0.0, canister=False)
    b, *_ = bike_svg(0.0, col="#5a6448")
    rnd = random.Random(8)
    b += "".join(f'<circle cx="{rnd.uniform(-300, 300):.0f}" cy="{rnd.uniform(-600, -200):.0f}" r="{rnd.uniform(6, 16):.0f}" fill="#8a5a3a" opacity=".55"/>' for _ in range(14))   # ржавчина и пепел
    S.put(pic, b, -12.0, -9.0, dz=-0.05)
    save("p5_03_bike", S.out_svg(pic, 0.0, 120, overlay=hud("ДЕНЬ 544", "СНАРУЖИ") + cap("В гараже соседа, за листом железа,", 1320, 64) + cap("стоит *старый велосипед*.", 1420, 74)))


def frame_calc():
    s = '<rect width="1080" height="1920" fill="#1a1816"/>'
    s += '<rect x="60" y="240" width="960" height="1000" rx="30" fill="#e8dcc0" stroke="#111" stroke-width="10"/>'
    for i in range(12):
        s += f'<line x1="{60 + i * 80}" y1="240" x2="{60 + i * 80}" y2="1240" stroke="#c8b898" stroke-width="2"/><line x1="60" y1="{240 + i * 84}" x2="1020" y2="{240 + i * 84}" stroke="#c8b898" stroke-width="2"/>'
    s += f'<rect x="130" y="1040" width="90" height="90" fill="#6a6058" stroke="#111" stroke-width="6"/><text x="175" y="1170" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="34" fill="#2a2420">ГАРАЖ</text>'
    s += f'<rect x="820" y="340" width="130" height="100" fill="#c0392b" stroke="#111" stroke-width="6"/><text x="885" y="480" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="30" fill="#2a2420">ПОЖАРНАЯ</text>'
    s += '<path d="M220 1080 C420 980 520 800 640 700 S800 500 860 440" fill="none" stroke="#5a4a3a" stroke-width="18" stroke-dasharray="6 18" stroke-linecap="round"/>'
    s += f'<text x="560" y="820" font-family="{FONT}" font-weight="900" font-size="60" fill="#2a2420" transform="rotate(-36 560 820)">2 км</text>'
    s += f'<circle cx="175" cy="1085" r="300" fill="none" stroke="#d8362b" stroke-width="6" stroke-dasharray="20 14" opacity=".8"/><text x="330" y="1220" font-family="{FONT}" font-weight="800" font-size="30" fill="#d8362b">пешком: 800 м</text>'
    rows = [("ПЕШКОМ", "2000 ÷ 83 = 24 мин", "#d8362b", "✕"), ("ВЕЛОСИПЕД", "2000 ÷ 250 = 8 мин", "#2f9a5a", "✓"), ("ИТОГО", "8 + 8 + 4 = 20", "#ffcf4a", "")]
    for i, (a, b_, col, m) in enumerate(rows):
        y = 1340 + i * 130
        s += f'<rect x="60" y="{y}" width="960" height="110" rx="20" fill="#24211e" stroke="{col}" stroke-width="5"/>'
        s += f'<text x="100" y="{y + 70}" font-family="{FONT}" font-weight="900" font-size="44" fill="{col}">{a}</text><text x="980" y="{y + 70}" text-anchor="end" font-family="{FONT}" font-weight="800" font-size="46" fill="#f0e8d8">{b_} {m}</text>'
    save("p5_04_calc", f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{s}{hud("НОЧЬ 543", "РАСЧЁТ")}</svg>')


def frame_ride():
    c = I.Cam(23.0, 2.3, -7.0, -0.3, -0.04, 700, 540, 900)
    pic = I.wasteland(c, 0.0, clear=((19.0, -12.0, 5.0),), gres=0.5)
    embankment(pic)
    S.put(pic, rider(2.1), 18.4, -14.0, Y=1.6, flip=True)
    save("p5_05_ride", S.out_svg(pic, 0.0, 260, overlay=hud("ДЕНЬ 544", "СНАРУЖИ", "04:30") + cap("Пепел хрустит под колёсами.", 1380, 76)))


def fire_station(pic, x0=-4.0, x1=4.0, z=-10.0, d=6.0, h=4.2):
    """Пожарная часть: кирпич, три высоких проёма ворот открыты, внутри темно и пусто, вывеска, каланча."""
    c = pic.cam
    pic.box(x0, x1, 0, h, z - d, z, "#8a4a3a", top="#6a5a50", side="#6a3a2e", emissive=True)
    pic.box(x1 - 1.6, x1, h, h + 3.6, z - 2.2, z - 0.6, "#7a4436", top="#5a4a42", side="#5e342a", emissive=True)   # каланча
    w = (x1 - x0 - 1.2) / 3
    for i in range(3):
        a = x0 + .3 + i * (w + .3)
        pic.poly([(a, 0, z + .01), (a + w, 0, z + .01), (a + w, 3.0, z + .01), (a, 3.0, z + .01)], "#0c0b0a", emissive=True, depth=c.p(a + w / 2, 1.5, z)[2] - .05)
        pic.poly([(a, 3.0, z + .02), (a + w, 3.0, z + .02), (a + w, 3.25, z + .02), (a, 3.25, z + .02)], "#c03a2a", emissive=True, depth=c.p(a + w / 2, 3.1, z)[2] - .06)
        for k in range(4):  # сорванная секционная дверь висит сверху
            yy = 2.6 + k * .1
            pic.poly([(a + .05, yy, z + .03), (a + w - .05, yy, z + .03), (a + w - .05, yy + .08, z + .03), (a + .05, yy + .08, z + .03)], "#9a948a", emissive=True, depth=c.p(a + w / 2, yy, z)[2] - .07)
    I.ftext(pic, (x0 + x1) / 2, 3.65, z + .05, "ПОЖАРНАЯ ЧАСТЬ", 0.42, col="#e8e0d0")


def frame_station():
    c = I.Cam(16.0, 1.5, 1.0, 0.0, 0.06, 680, 540, 960)
    pic = I.wasteland(c, 0.0, clear=((16.0, -12.0, 7.0), (15.0, -5.0, 1.6)), gres=0.5)
    fire_station(pic, 12.0, 20.0, -9.0)
    S.put(pic, C.person("hero_out", view="back", rim=RIM), 15.4, -5.0)
    b, *_ = bike_svg(0.0); S.put(pic, f'<g transform="rotate(-8 300 -200)">{b}</g>', 12.9, -8.75)   # прислонён к стене у ворот, сам не стоит
    save("p5_06_station", S.out_svg(pic, 0.0, 200, overlay=hud("ДЕНЬ 544", "СНАРУЖИ", "08:10") + cap("Ворота открыты. *Машин нет.*", 1380, 78)))


def frame_scba():
    s = ('<defs><linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a524a"/><stop offset="1" stop-color="#2a2622"/></linearGradient>'
         '<linearGradient id="cyl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c89a1a"/><stop offset=".35" stop-color="#ffd84a"/><stop offset="1" stop-color="#8a6a10"/></linearGradient></defs>'
         '<rect width="1080" height="1920" fill="url(#wl)"/>')
    for r in range(9):
        s += f'<line x1="0" y1="{r * 90 + 300}" x2="1080" y2="{r * 90 + 300}" stroke="#4a443e" stroke-width="3"/>'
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
        else:  # пустой крюк, чистый контур на пыльной стене
            s += f'<rect x="{x + 30}" y="{y - 20}" width="120" height="420" rx="56" fill="#4e4842" opacity=".55"/><ellipse cx="{x + 90}" cy="{y + 470}" rx="90" ry="70" fill="#4e4842" opacity=".45"/>'
    s += '</g>'
    s += f'<text x="540" y="300" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="110" fill="#ffcf4a" style="paint-order:stroke" stroke="#111" stroke-width="14">2 из 6</text>'
    save("p5_07_scba", f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{s}{hud("ДЕНЬ 544", "СНАРУЖИ", "08:50")}{cap("Баллоны *полные*.", 1425, 70)}</svg>')


def frame_board():
    s = '<rect width="1080" height="1920" fill="#2a2420"/>'
    s += '<rect x="80" y="360" width="920" height="760" rx="14" fill="#8a6a4a" stroke="#111" stroke-width="10"/><rect x="110" y="390" width="860" height="700" fill="#24302a"/>'
    s += f'<text x="540" y="460" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="40" fill="#c8ccc0" opacity=".55">ГРАФИК ДЕЖУРСТВ</text>'
    for i in range(6):
        y = 500 + i * 60
        s += f'<line x1="130" y1="{y}" x2="950" y2="{y}" stroke="#c8ccc0" stroke-width="2" opacity=".18"/>'
    s += '<rect x="110" y="390" width="860" height="700" fill="#24302a" opacity=".55"/>'
    for i, (line, y) in enumerate((("Бункер под гаражом.", 690), ("Шестеро.", 800), ("Ждать сигнала.", 910))):
        s += f'<text x="540" y="{y}" text-anchor="middle" font-family="Comic Sans MS, {FONT}" font-weight="700" font-size="76" fill="#f4f4ee" transform="rotate(-2 540 {y})">{line}</text>'
    s += '<path d="M220 980 q300 -14 640 10" stroke="#f4f4ee" stroke-width="6" fill="none" opacity=".8"/><rect x="840" y="1060" width="60" height="18" rx="6" fill="#f4f4ee"/>'
    s = s.replace('<rect width="1080" height="1920" fill="#2a2420"/>', '<rect width="1080" height="1920" fill="#2a2420"/><g transform="translate(0 -170)">', 1) + '</g>'
    s += ('<g transform="translate(540 1085) scale(.62)"><circle r="190" fill="#1e1e20" stroke="#111" stroke-width="14"/><circle r="160" fill="#f0e8d8"/>'
          + "".join(f'<line x1="{140 * math.sin(k * math.pi / 6):.0f}" y1="{-140 * math.cos(k * math.pi / 6):.0f}" x2="{156 * math.sin(k * math.pi / 6):.0f}" y2="{-156 * math.cos(k * math.pi / 6):.0f}" stroke="#111" stroke-width="6"/>' for k in range(12))
          + f'<path d="M0 0 L0 -160 A160 160 0 0 1 {160 * math.sin(11 / 60 * math.tau):.0f} {-160 * math.cos(11 / 60 * math.tau):.0f} Z" fill="#d8362b" opacity=".35"/>'
          + f'<line x1="0" y1="0" x2="{120 * math.sin(11 / 60 * math.tau):.0f}" y2="{-120 * math.cos(11 / 60 * math.tau):.0f}" stroke="#d8362b" stroke-width="10" stroke-linecap="round"/><circle r="14" fill="#111"/></g>')
    save("p5_08_board", f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{s}{hud("ДЕНЬ 544", "СНАРУЖИ", "11:00")}{cap("Спросить Макса прямо?", 1340, 80)}{cap("*ДА* или *НЕТ*", 1430, 70)}</svg>')


if __name__ == "__main__":
    for f in (frame_hook, frame_max, frame_bike_wall, frame_calc, frame_ride, frame_station, frame_scba, frame_board):
        f()
    subprocess.run(["node", os.path.join(HERE, "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
