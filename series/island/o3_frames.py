#!/usr/bin/env python3
"""Остров 3 «Ночь в джунглях: чей это лагерь»: ключевые кадры на утверждение -> o3_out/*.png"""
import math, os, random, re, subprocess
import ref_style as R, ref_lib as L
import o1_scenes_base as B
import o2_frames as F2
from ref_style import lin, rad, blur, caption, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "o3_out")
files = []


def save(name, s):
    fn = os.path.join(OUT, f"{name}.svg"); open(fn, "w").write(s); files.append(fn)


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


def hud(txt):
    w = len(txt) * 15 + 40
    return (f'<g transform="translate(40 60)"><rect width="{w}" height="46" rx="10" fill="#0e0f14" opacity=".72"/>'
            f'<text x="{w / 2}" y="31" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="24" fill="#c8ccd8">{txt}</text></g>')


def torch_light(cx, cy, r=520, dark=.86, flick=0.0):
    """Ночь вокруг, тёплый круг света от факела: всё дальше от огня тонет в темноте."""
    g = R.uid("tl")
    return (f'<defs><radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r * (1 + .04 * flick):.0f}">'
            f'<stop offset="0" stop-color="#ffb060" stop-opacity=".18"/><stop offset=".35" stop-color="#2a1a20" stop-opacity=".35"/>'
            f'<stop offset=".75" stop-color="#05060f" stop-opacity="{dark * .9:.2f}"/><stop offset="1" stop-color="#03040a" stop-opacity="{dark:.2f}"/></radialGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#{g})"/>'
            f'<defs><radialGradient id="{g}w" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r * .7:.0f}"><stop offset="0" stop-color="#ffb060" stop-opacity=".55"/><stop offset="1" stop-color="#ff8a3a" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#{g}w)" style="mix-blend-mode:screen"/>')


def eyes(n, seed, avoid=(540, 900, 380), col="#e8ff9a"):
    r = random.Random(seed); o = ""
    for _ in range(n):
        x, y = r.uniform(40, 1040), r.uniform(200, 1500)
        if math.hypot(x - avoid[0], y - avoid[1]) < avoid[2]:
            continue
        sz = r.uniform(4, 9); gap = sz * r.uniform(2.2, 3.4)
        o += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{sz * 2.6:.1f}" fill="{col}" opacity=".12"/><circle cx="{x + gap:.0f}" cy="{y:.0f}" r="{sz * 2.6:.1f}" fill="{col}" opacity=".12"/>'
              f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{sz:.1f}" ry="{sz * .7:.1f}" fill="{col}"/><ellipse cx="{x + gap:.0f}" cy="{y:.0f}" rx="{sz:.1f}" ry="{sz * .7:.1f}" fill="{col}"/>')
    return o


def torch_hand(x, y, s=1.0, flame=1.0, t=0.0):
    """Факел в руке снизу справа: жердь, обмотка из волокна, лиана, пламя с языками; рука в рваном рукаве."""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += f'<path d="M260 760 L40 -40" stroke="#5a3a26" stroke-width="34" stroke-linecap="round"/><path d="M262 760 L46 -36" stroke="#7a5236" stroke-width="12" stroke-linecap="round"/>'
    o += '<path d="M10 -90 C-30 -40 -10 40 50 40 C110 40 120 -40 80 -90 Z" fill="#8a6a44"/>'
    for k in range(5):
        o += f'<path d="M{6 + k * 4} {-70 + k * 22} q40 10 80 -6" stroke="#4a6a3a" stroke-width="8" fill="none"/>'
    if flame:
        for k, (dx, h, col, op) in enumerate(((0, 300, "#ff6a1a", .85), (-30, 220, "#ff9a2a", .9), (30, 240, "#ff9a2a", .9), (0, 170, "#ffd25a", 1), (0, 90, "#fff4c0", 1))):
            hh = h * flame * (1 + .08 * math.sin(t * 13 + k))
            o += f'<path d="M{40 + dx - 60} -80 C{40 + dx - 70} {-80 - hh * .5:.0f} {40 + dx - 10} {-80 - hh * .8:.0f} {40 + dx} {-80 - hh:.0f} C{40 + dx + 14} {-80 - hh * .7:.0f} {40 + dx + 70} {-80 - hh * .45:.0f} {40 + dx + 60} -80 Z" fill="{col}" opacity="{op}"/>'
    # кисть: жердь идёт из кулака; ладонь позади жерди, четыре пальца обхватывают её спереди, большой палец лежит сверху
    o += f'<g transform="translate(200 380) rotate(-45)">'
    o += f'<path d="M-70 -40 C-80 30 -60 110 0 130 C70 140 110 90 110 20 C110 -40 70 -70 10 -70 C-30 -70 -60 -60 -70 -40 Z" fill="#b88068"/>'
    for k in range(4):
        y_ = -50 + k * 40
        o += f'<rect x="-46" y="{y_}" width="104" height="36" rx="17" fill="{R.SKIN}"/><path d="M40 {y_ + 6} q10 12 0 24" stroke="#a87060" stroke-width="4" fill="none"/>'
        o += f'<rect x="38" y="{y_ + 8}" width="16" height="20" rx="6" fill="#e8c0a8" opacity=".85"/>'
    o += f'<path d="M-60 -60 C-40 -110 20 -120 40 -90 C50 -74 30 -66 10 -70 C-10 -72 -30 -60 -46 -40 Z" fill="{R.SKIN}"/><rect x="18" y="-98" width="20" height="16" rx="6" fill="#e8c0a8" opacity=".85"/>'
    o += ''.join(f'<circle cx="{-30 + k * 22}" cy="{-10 + (k % 2) * 50}" r="6" fill="#8a6050" opacity=".5"/>' for k in range(4))
    o += '</g>'
    # предплечье в рваном рукаве: сужается к запястью, свет от огня с одной стороны, тень с другой, складки ткани
    o += f'<path d="M190 470 C230 460 280 462 300 476 C330 640 370 820 400 1000 L120 1000 C140 820 170 640 190 470 Z" fill="{R.RED}"/>'
    o += f'<path d="M260 466 C290 470 300 476 300 476 C330 640 370 820 400 1000 L300 1000 C300 820 280 640 260 466 Z" fill="{R.RED_D}" opacity=".55"/>'
    o += ''.join(f'<path d="M{170 + k * 8} {600 + k * 90} q60 -18 120 6" stroke="{R.RED_D}" stroke-width="6" fill="none" opacity=".6"/>' for k in range(4))
    o += f'<path d="M190 470 l14 20 l16 -16 l18 22 l18 -18 l20 20 l24 -16 L300 476" fill="none" stroke="{R.RED_D}" stroke-width="8"/>'
    return o + '</g>'


def jungle_night(lx=540, ly=900, r=560, seed_eyes=3, n_eyes=40):
    """Ночные джунгли без людей: стволы, лианы, кусты из прорисованных листочков, крупные листья на переднем плане в размытии."""
    rnd = random.Random(12)
    d = lin("jn", [(0, "#0e1a1a"), (1, "#1a2a22")]) + blur("jb1", 7) + blur("jb2", 3)
    s = '<rect width="1080" height="1920" fill="url(#jn)"/>'
    far = "".join(f'<rect x="{rnd.uniform(-40, 1100):.0f}" y="0" width="{rnd.uniform(22, 50):.0f}" height="1700" fill="#22362e" opacity=".8"/>' for _ in range(10))
    far += "".join(L.bush(rnd.uniform(0, 1080), rnd.uniform(900, 1300), rnd.uniform(260, 420), rnd.uniform(200, 320), cols=("#2e4a3a", "#24402e", "#1a3024"), seed=k) for k in range(7))
    s += f'<g filter="url(#jb1)">{far}</g>'
    mid = "".join(f'<path d="M{x} 0 C{x + 40} 400 {x - 30} 800 {x + 20} 1300" stroke="#2a3a24" stroke-width="7" fill="none"/>' for x in (180, 420, 760, 960))
    mid += "".join(L.monstera(rnd.uniform(0, 1080), rnd.uniform(1200, 1600), rnd.uniform(260, 380), rnd.uniform(-40, 40), col=("#5a9a5a", "#2a5a3a"), seed=k) for k in range(4))
    mid += "".join(L.fern(rnd.uniform(0, 1080), rnd.uniform(1500, 1800), rnd.uniform(300, 420), rnd.uniform(-30, 30), col=("#6aa060", "#3a6a42")) for k in range(4))
    mid += "".join(L.bush(rnd.uniform(0, 1080), rnd.uniform(1450, 1750), rnd.uniform(300, 460), rnd.uniform(220, 320), cols=("#6aa060", "#4a8048", "#2e5a36"), seed=20 + k) for k in range(4))
    s += f'<g filter="url(#jb2)">{mid}</g>'
    near = L.big_leaf(-60, 400, 520, 60, col=("#2a4a32", "#14281c")) + L.big_leaf(1140, 1700, 600, 230, col=("#2a4a32", "#14281c"))
    s += f'<g filter="url(#jb1)">{near}</g>'
    s += torch_light(lx, ly, r, dark=.82) + eyes(n_eyes, seed_eyes, (lx, ly, r * .55))
    return svg(s, d)


def f1_hook():
    sv = jungle_night(590, 700, 760)
    sv = add(sv, torch_hand(560, 900, 1.0) + hud("НОЧЬ 213") + caption("Я нарушил *третье правило*.", 1330, 74) + caption("Ночью я пошёл в джунгли.", 1420, 60))
    save("o3_01_hook", sv)


def f2_torch():
    d = rad("fg2", [(0, "#ff9a4a", .55), (1, "#ff9a4a", 0)]) + blur("b2", 10)
    s = '<rect width="1080" height="1920" fill="#120c14"/><circle cx="540" cy="1500" r="900" fill="url(#fg2)"/>'
    s += L.sand(1250, cols=("#6a4a40", "#4a3236", "#24161e"))
    s += L.sparks(540, 1500, 50, 0.0)
    s += '<path d="M380 1520 L700 1480 M420 1460 L660 1540 M460 1500 L620 1430" stroke="#3a2418" stroke-width="30" stroke-linecap="round"/>'
    s += '<g filter="url(#b2)"><path d="M440 1480 C460 1380 520 1340 540 1300 C560 1360 640 1380 640 1480 Z" fill="#ff8a2a"/></g><path d="M480 1480 C500 1400 530 1380 540 1350 C556 1400 600 1410 600 1480 Z" fill="#ffd25a"/>'
    # жердь с обмоткой из кокосового волокна, перевязана лианой; рядом половинка кокоса со смолой, куча волокна
    s += '<g transform="translate(250 1080) rotate(-28)"><rect x="0" y="-14" width="640" height="28" rx="12" fill="#6a4a30"/><path d="M500 -60 C470 -60 460 60 500 60 L640 60 C680 60 680 -60 640 -60 Z" fill="#8a6a44"/>'
    s += ''.join(f'<path d="M{510 + k * 26} -58 q10 58 0 116" stroke="#4a6a3a" stroke-width="9" fill="none"/>' for k in range(5))
    s += ''.join(f'<path d="M{520 + k * 12} -60 q{(k % 3 - 1) * 10} -26 {(k % 2) * 14 - 7} -40" stroke="#a8845a" stroke-width="4" fill="none"/>' for k in range(10)) + '</g>'
    s += '<g transform="translate(800 1240)"><ellipse rx="130" ry="70" fill="#4a3220"/><ellipse cy="-14" rx="110" ry="48" fill="#2a1a10"/><ellipse cy="-20" rx="80" ry="30" fill="#c8862a" opacity=".85"/><path d="M-40 -30 q20 20 50 6" stroke="#ffd27a" stroke-width="6" fill="none"/></g>'
    s += ''.join(f'<path d="M{150 + k * 9} {1300 - (k % 5) * 8} q20 -30 50 -10" stroke="#a8845a" stroke-width="4" fill="none" opacity=".8"/>' for k in range(26))
    s += hud("НОЧЬ 213") + caption("Факел из *кокосового волокна* и смолы.", 1330, 66) + caption("Горит минут двадцать.", 1420, 58)
    save("o3_02_torch", svg(s, d))


def f3_eyes():
    s = '<rect width="1080" height="1920" fill="#0b0d18"/>'
    s += f'<text x="540" y="260" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="56" fill="#f0e8d8">ПОЧЕМУ ГЛАЗА СВЕТЯТСЯ</text>'
    # глаз в разрезе: зрачок, хрусталик, сетчатка, за ней зеркальный слой; луч от факела входит и отражается обратно
    s += '<circle cx="640" cy="760" r="300" fill="#1e2232" stroke="#c8ccd8" stroke-width="6"/>'
    s += '<ellipse cx="350" cy="760" rx="40" ry="120" fill="#6a8aa0" opacity=".8"/>'
    s += '<path d="M640 460 A300 300 0 0 1 640 1060" fill="none" stroke="#c84a6a" stroke-width="22"/>'
    s += '<path d="M660 470 A290 290 0 0 1 660 1050" fill="none" stroke="#9affc8" stroke-width="12"/>'
    s += '<path d="M60 720 L350 740 L920 700" stroke="#ffb060" stroke-width="10" fill="none"/><path d="M920 760 L350 780 L60 820" stroke="#e8ff9a" stroke-width="10" fill="none" stroke-dasharray="20 12"/>'
    s += '<path d="M60 720 l30 -14 l0 28 z" fill="#ffb060"/><path d="M60 820 l30 -14 l0 28 z" fill="#e8ff9a"/>'
    for txt, x, y, col in (("свет факела", 120, 690, "#ffb060"), ("отражение", 120, 880, "#e8ff9a"), ("сетчатка", 760, 420, "#e87a9a"), ("зеркальный слой", 720, 1120, "#9affc8")):
        s += f'<text x="{x}" y="{y}" font-family="{R.FONT}" font-weight="800" font-size="38" fill="{col}">{txt}</text>'
    s += eyes(12, 7, (540, 760, 600))
    s += hud("НОЧЬ 213") + caption("За сетчаткой слой, *как зеркало*.", 1330, 68) + caption("Больше глаз — мелкие звери, не хищники.", 1420, 54)
    save("o3_03_eyes", svg(s))


def f4_climb():
    sv = jungle_night(470, 820, 420, seed_eyes=9, n_eyes=24)
    smoke = '<g filter="url(#smk)">' + ''.join(f'<circle cx="{560 + 40 * math.sin(k)}" cy="{860 - k * 60}" r="{30 + k * 8}" fill="#6a6a70" opacity="{.35 - k * .03:.2f}"/>' for k in range(9)) + '</g><defs><filter id="smk"><feGaussianBlur stdDeviation="14"/></filter></defs>'
    sv = add(sv, smoke + torch_hand(420, 1000, 0.9, flame=0.25) + hud("НОЧЬ 213") + caption("Дважды факел *гаснет*.", 1330, 74) + caption("Я раздуваю тлеющий край.", 1420, 58))
    save("o3_04_climb", sv)


def f5_ridge():
    d = lin("n5", [(0, "#04051a"), (.5, "#14163a"), (1, "#1c1a40")]) + blur("b5", 8) + rad("cf", [(0, "#ffb060", .9), (.3, "#ff7a2a", .35), (1, "#ff7a2a", 0)])
    s = '<rect width="1080" height="1920" fill="url(#n5)"/>'
    rnd = random.Random(3)
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 700):.0f}" r="{rnd.uniform(.8, 2.3):.1f}" fill="#fff" opacity="{rnd.uniform(.3, 1):.2f}"/>' for _ in range(120))
    s += '<rect y="640" width="1080" height="260" fill="#10123a"/>' + "".join(f'<path d="M{rnd.uniform(0, 1000):.0f} {650 + k * 11} h{rnd.uniform(40, 120):.0f}" stroke="#3a3a78" stroke-width="2" opacity=".6"/>' for k in range(22))
    s += '<path d="M-20 900 C200 860 420 900 600 880 C800 860 960 900 1100 880 L1100 1940 L-20 1940 Z" fill="#0c0e26"/>'
    s += '<path d="M640 880 C620 980 700 1060 660 1180 C630 1280 700 1360 690 1480" stroke="#5a6aa8" stroke-width="10" fill="none" opacity=".7"/>'   # ручей к морю блестит
    s += '<circle cx="640" cy="905" r="120" fill="url(#cf)"/><circle cx="640" cy="905" r="7" fill="#fff4d0"/>'
    for k in range(40):   # кроны под гребнем
        x = rnd.uniform(-40, 1120); y = rnd.uniform(1180, 1700)
        s += L.palm(x, y + 200, rnd.uniform(120, 220), rnd.uniform(-25, 25), light="#0a0b1e", dark="#06071a", trunk=("#0a0b1e", "#06071a"), seed=k, sil=True)
    s += '<path d="M-20 1650 C300 1600 700 1680 1100 1620 L1100 1940 L-20 1940 Z" fill="#05061a"/>'
    s += hud("НОЧЬ 213") + caption("С гребня видно: *огонь у ручья*.", 1330, 70)
    save("o3_05_ridge", svg(s, d))


def camp_body(t=0.0, hero=False):
    d = lin("nc", [(0, "#06071c"), (.6, "#16183c"), (1, "#24204a")]) + rad("cg", [(0, "#ffa050", .6), (.5, "#ff7a2a", .18), (1, "#ff7a2a", 0)]) + blur("bc", 6) + blur("bc2", 16)
    s = '<rect width="1080" height="1920" fill="url(#nc)"/>'
    rnd = random.Random(8)
    s += '<g filter="url(#bc)">' + "".join(L.palm(x, 1100, rnd.uniform(380, 520), rnd.uniform(-15, 15), light="#141a30", dark="#0c1022", trunk=("#1a1a2c", "#0e0e1e"), seed=i, sil=True) for i, x in enumerate((60, 260, 820, 1020))) + '</g>'
    s += '<path d="M-20 1080 C300 1050 700 1100 1100 1060 L1100 1940 L-20 1940 Z" fill="#2a2234"/>'
    s += '<path d="M-20 1120 C260 1100 520 1150 1100 1110 L1100 1170 C520 1210 260 1160 -20 1180 Z" fill="#3a4a80" opacity=".7"/>'   # ручей
    # брезент между двумя пальмами
    s += '<path d="M190 760 L840 720 L900 1180 L130 1210 Z" fill="#2a5a8a"/><path d="M190 760 L840 720 L520 980 Z" fill="#3a6a9a"/><path d="M190 760 L130 1210 M840 720 L900 1180" stroke="#0e1a2a" stroke-width="10"/>'
    s += '<path d="M190 760 L120 640 M840 720 L940 600" stroke="#8a7a5a" stroke-width="5"/>'
    # сеть сохнет на жердях
    s += '<path d="M880 1060 L880 1320 M1060 1040 L1060 1320" stroke="#5a3a26" stroke-width="14"/>'
    s += '<path d="M880 1080 Q970 1140 1060 1060 L1060 1280 Q970 1320 880 1300 Z" fill="none" stroke="#c8b898" stroke-width="2"/>' + "".join(f'<path d="M{880 + k * 18} 1080 L{880 + k * 18} 1300" stroke="#c8b898" stroke-width="1.5" opacity=".7"/><path d="M880 {1090 + k * 20} L1060 {1080 + k * 20}" stroke="#c8b898" stroke-width="1.5" opacity=".7"/>' for k in range(10))
    # костёр и котелок на треноге, пар
    s += '<circle cx="520" cy="1460" r="560" fill="url(#cg)"/>'
    s += '<path d="M420 1500 L620 1460 M440 1440 L600 1520" stroke="#3a2418" stroke-width="26" stroke-linecap="round"/>'
    s += '<g filter="url(#bc)"><path d="M450 1470 C470 1380 510 1340 520 1290 C540 1350 600 1380 600 1470 Z" fill="#ff8a2a"/></g><path d="M480 1470 C496 1400 516 1380 522 1350 C536 1400 570 1410 572 1470 Z" fill="#ffd25a"/>'
    s += '<path d="M400 1500 L520 1180 L640 1500" stroke="#5a3a26" stroke-width="10" fill="none"/><path d="M520 1180 L520 1260" stroke="#2a2a2a" stroke-width="4"/>'
    s += '<path d="M460 1260 L580 1260 L570 1330 Q520 1350 470 1330 Z" fill="#4a4a50"/><ellipse cx="520" cy="1260" rx="60" ry="14" fill="#8ab0d0"/>'
    s += '<g filter="url(#bc2)">' + "".join(f'<circle cx="{520 + 20 * math.sin(k * 1.7)}" cy="{1220 - k * 50}" r="{24 + k * 10}" fill="#e8e8f0" opacity="{.4 - k * .04:.2f}"/>' for k in range(8)) + '</g>'
    s += L.sparks(520, 1440, 30, t)
    if hero:
        s += R.hero(780, 1640, 900, mowgli=True, wind=.6, t=t, light="left", face="worried")
    return s, d


def f6_camp():
    s, d = camp_body()
    s += hud("НОЧЬ 213") + caption("Лагерь пустой. *Огонь ещё горит.*", 1330, 70) + caption("Вода в котелке кипит.", 1420, 58)
    save("o3_06_camp", svg(s, d))


def f7_message():
    d = blur("fpb", 5) + rad("fg7", [(0, "#ff9a4a", .45), (1, "#ff9a4a", 0)])
    s = L.sand(0, cols=("#b8805a", "#8a5a48", "#4a2e36"))
    rnd = random.Random(2)
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 1920):.0f}" r="{rnd.uniform(1, 3):.1f}" fill="{rnd.choice(["#d8a880", "#6a4038"])}" opacity=".55"/>' for _ in range(500))
    # буквы процарапаны палкой: тень в бороздке, светлый валик по краю
    words = (("НЕ ИДИ", 560), ("ЗА МНОЙ", 780))
    rr = random.Random(9)
    for wtxt, y in words:
        n = len(wtxt); x0 = 540 - (n - 1) * 62
        for i, ch in enumerate(wtxt):
            if ch == " ":
                continue
            x = x0 + i * 124 + rr.uniform(-8, 8); yy = y + rr.uniform(-14, 14); a_ = rr.uniform(-9, 9); sz = rr.uniform(150, 180)
            for dx, dy, col, sw, op in ((5, 7, "#f0c8a0", 12, .45), (0, 0, "#4a2a26", 9, .95), (-2, -2, "#6a4036", 4, .8)):
                s += (f'<text x="{x + dx:.0f}" y="{yy + dy:.0f}" text-anchor="middle" font-family="Comic Sans MS, {R.FONT}" font-weight="400" font-size="{sz:.0f}" fill="none" stroke="{col}" '
                      f'stroke-width="{sw}" stroke-linecap="round" stroke-dasharray="{rr.uniform(40, 90):.0f} {rr.uniform(4, 10):.0f}" opacity="{op}" transform="rotate({a_:.1f} {x:.0f} {yy:.0f})">{ch}</text>')
    s += '<path d="M820 860 L940 960" stroke="#5a3a26" stroke-width="18" stroke-linecap="round"/>'   # брошенная палка
    # цепочка следов к воде: шаг за шагом, левый и правый попеременно по обе стороны линии ходьбы, носки вперёд
    (ax, ay), (bx, by) = (430, 960), (640, 1900)
    L_ = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L_, (by - ay) / L_; lx, ly = uy, -ux   # левая сторона идущего
    ang = math.degrees(math.atan2(ux, -uy))
    for i in range(4):
        left = i % 2 == 0; off = 75 if left else -75; d_ = 110 + i * 270
        x, y = ax + ux * d_ + lx * off, ay + uy * d_ + ly * off
        if left:   # левая нога: зеркало правой подошвы
            s += f'<g transform="translate({x:.0f} {y:.0f}) scale(-1 1) translate({-x:.0f} {-y:.0f})">' + F2.footprint(round(x), round(y), .8, -(ang - 8), boot=True, seed=11 + i) + '</g>'
        else:
            s += F2.footprint(round(x), round(y), .8, ang + 8, boot=True, seed=11 + i)
    s += '<path d="M1080 1500 C900 1560 820 1700 860 1920 L1080 1920 Z" fill="#cfd8f0" opacity=".45"/>'   # следы уходят к воде, пена накрывает последний
    s += '<circle cx="200" cy="1900" r="700" fill="url(#fg7)"/>'
    s += hud("НОЧЬ 213") + caption("На песке написано палкой.", 1330, 68)
    save("o3_07_message", svg(s, d))


def f8_choice():
    s, d = camp_body(hero=True)
    s += hud("НОЧЬ 213") + caption("Ждать у огня?", 1300, 80) + caption("*ДА* или *НЕТ*", 1400, 70)
    save("o3_08_choice", svg(s, d))


if __name__ == "__main__":
    for f in (f1_hook, f2_torch, f3_eyes, f4_climb, f5_ridge, f6_camp, f7_message, f8_choice):
        f()
    subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
