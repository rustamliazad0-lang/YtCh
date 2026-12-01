#!/usr/bin/env python3
"""Остров 2 «Один процент»: ключевые кадры на утверждение -> o2_out/*.png. Стиль «Поля»: два тона, без контура, глубина резкости."""
import math, os, random, subprocess
import ref_style as R, ref_lib as L
import o1_scenes_base as B
from ref_style import lin, rad, blur, caption, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "o2_out")
files = []


def save(name, s):
    fn = os.path.join(OUT, f"{name}.svg"); open(fn, "w").write(s); files.append(fn)


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


def bars(n=1):
    return "".join(f'<rect x="{36 + i * 18}" y="{56 - i * 8}" width="12" height="{14 + i * 8}" rx="2" fill="{"#fff" if i < n else "#3a3a4a"}"/>' for i in range(4))


def f1_call():
    d = rad("g1", [(0, "#6a5aa0", .6), (1, "#0e0c22", 0)])
    s = '<rect width="1080" height="1920" fill="#14122a"/><circle cx="540" cy="900" r="760" fill="url(#g1)"/>'
    rnd = random.Random(2)
    s += '<g opacity=".9">' + "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(1300, 1920):.0f}" r="{rnd.uniform(20, 70):.0f}" fill="#ff9a5a" opacity="{rnd.uniform(.05, .18):.2f}"/>' for _ in range(16)) + '</g>'
    scr = (f'<rect width="300" height="600" fill="#1c2a24"/>{bars(1)}<text x="250" y="52" text-anchor="end" font-family="{R.FONT}" font-weight="800" font-size="26" fill="#ff3b30">1%</text>'
           f'<circle cx="150" cy="200" r="62" fill="#c87a6a"/><text x="150" y="222" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="60" fill="#fff">М</text>'
           f'<text x="150" y="320" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="44" fill="#fff">Мама</text>'
           f'<text x="150" y="362" text-anchor="middle" font-family="{R.FONT}" font-weight="600" font-size="26" fill="#9ad0b0">00:03</text>'
           f'<circle cx="150" cy="500" r="44" fill="#ff3b30"/><path d="M128 504 q22 -18 44 0" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>')
    s += L.hand_phone(520, 1000, 1.2, -4, scr, dirt=.9, torn=True)
    s += caption("Один процент. *Мама берёт трубку.*", 1640, 70)
    save("o2_01_call", svg(s, d))


def f2_dead():
    s = '<rect width="1080" height="1920" fill="#08070f"/>'
    scr = ('<rect width="300" height="600" fill="#050507"/><path d="M0 0 L300 0 L0 380 Z" fill="#ffffff" opacity=".05"/>'
           '<ellipse cx="150" cy="260" rx="70" ry="90" fill="#2a2638" opacity=".5"/>')   # отражение лица в чёрном экране
    s += L.hand_phone(520, 1000, 1.2, -4, scr, dirt=.9, torn=True)
    s += caption("«Мам, это я…»", 1560, 80) + caption("Экран *гаснет* на полуслове.", 1660, 62)
    save("o2_02_dead", svg(s))


def f3_night():
    sv = B.s08(0.0, 0.0)
    over = '<rect width="1080" height="1920" fill="#0a0c2a" opacity=".62"/>'
    over += '<circle cx="300" cy="1760" r="420" fill="#ff8a3a" opacity=".22"/>' + L.sparks(300, 1700, 40, 0.0)
    over += caption("Зарядить *нечем*.", 1560, 80) + caption("Но телефон всегда с тобой.", 1660, 60)
    save("o2_03_night", add(sv, over))


def f4_112():
    s = '<rect width="1080" height="1920" fill="#101018"/>'
    scr = (f'<rect width="300" height="600" fill="#f2f2f6"/><text x="150" y="150" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="88" fill="#d8362b">112</text>'
           f'<text x="150" y="200" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="24" fill="#5a5a66">экстренный вызов</text>'
           + "".join(f'<circle cx="{75 + (k % 3) * 75}" cy="{270 + (k // 3) * 70}" r="28" fill="#dcdce4"/><text x="{75 + (k % 3) * 75}" y="{280 + (k // 3) * 70}" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="28" fill="#2a2a34">{k + 1}</text>' for k in range(9))
           + '<circle cx="150" cy="520" r="34" fill="#2f9a5a"/>')
    s += L.hand_phone(520, 980, 1.2, 0, scr)
    s += caption("*112* работает через любую сеть.", 1600, 66) + caption("Ты мог позвать на помощь.", 1700, 58)
    save("o2_04_112", svg(s))


def f5_fire():
    d = lin("n5", [(0, "#06061a"), (.6, "#1a1840"), (1, "#2a2050")]) + rad("fg5", [(0, "#ffb060", 1), (.2, "#ff7a2a", .6), (1, "#ff7a2a", 0)]) + blur("b5", 6)
    s = '<rect width="1080" height="1920" fill="url(#n5)"/>'
    rnd = random.Random(5)
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 900):.0f}" r="{rnd.uniform(1, 2.6):.1f}" fill="#fff" opacity="{rnd.uniform(.3, 1):.2f}"/>' for _ in range(120))
    s += '<path d="M-20 1180 C160 1100 260 900 400 760 C470 700 520 640 560 600 C620 650 680 720 760 800 C860 900 960 1040 1100 1110 L1100 1300 L-20 1300 Z" fill="#14122c"/>'
    s += '<path d="M400 760 C470 700 520 640 560 600 C580 620 600 640 620 660" fill="none" stroke="#3a3260" stroke-width="5"/>'
    s += '<circle cx="580" cy="610" r="160" fill="url(#fg5)"/><circle cx="580" cy="612" r="10" fill="#fff4d8"/>'
    for k, x in enumerate((490, 540, 590)):  # три вспышки
        s += f'<circle cx="{x + 30}" cy="460" r="16" fill="#ffd28a" opacity="{1 if k < 3 else .2}"/>'
    s += '<rect y="1240" width="1080" height="680" fill="#0e0c26"/>'
    s += "".join(f'<path d="M{rnd.uniform(0, 1080):.0f} {1260 + k * 22} q60 -6 120 0" stroke="#3a3468" stroke-width="3" fill="none" opacity=".6"/>' for k, _ in enumerate(range(24)))
    s += '<path d="M560 1250 L520 1700 L640 1700 Z" fill="#ff9a4a" opacity=".12"/>'
    s += caption("За горой *чужой огонь*.", 1560, 76) + caption("Три вспышки. Пауза. Три вспышки.", 1660, 58)
    save("o2_05_fire", svg(s, d))


def footprint(x, y, s=1.0, rot=0.0, boot=False):
    o = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
    if boot:
        o += '<path d="M-46 -150 C-60 -110 -58 -40 -50 0 C-46 60 -40 110 0 120 C40 112 48 60 50 0 C58 -50 56 -120 40 -150 C20 -176 -26 -176 -46 -150 Z" fill="#9a6a5a" opacity=".55"/>'
        for k in range(9):
            o += f'<path d="M-40 {-140 + k * 28} L40 {-150 + k * 28}" stroke="#6a4038" stroke-width="9" opacity=".55"/>'
    else:
        o += '<path d="M-30 -60 C-40 -20 -38 40 -26 80 C-14 110 18 110 26 80 C36 40 34 -20 26 -60 C16 -84 -20 -84 -30 -60 Z" fill="#9a6a5a" opacity=".45"/>'
        for k, (tx, ty, r) in enumerate(((-26, -100, 13), (-6, -112, 12), (12, -108, 11), (26, -96, 10), (36, -78, 9))):
            o += f'<circle cx="{tx}" cy="{ty}" r="{r}" fill="#9a6a5a" opacity=".45"/>'
    return o + '</g>'


def f6_boot():
    d = blur("b6", 14) + lin("btl6", [(0, "#d8eaf8", .45), (1, "#a8c8e8", .65)], 0, 0, 1, 0)
    s = L.sand(0, cols=("#e8b88a", "#c08a6a", "#7a5060"))
    s += footprint(330, 1150, 1.6, -12) + footprint(420, 1540, 1.6, -8)
    s += footprint(760, 900, 2.0, 6, boot=True) + footprint(700, 1360, 2.0, 2, boot=True)
    s += ('<g transform="translate(860 1640) rotate(-70)"><rect x="-70" y="-240" width="140" height="440" rx="40" fill="url(#btl6)"/>'
          '<rect x="-30" y="-300" width="60" height="70" rx="8" fill="#3a7ac0"/><rect x="-66" y="-30" width="132" height="210" rx="34" fill="#6a9ae0" opacity=".55"/>'
          '<rect x="-70" y="-120" width="140" height="70" fill="#e8e0d0" opacity=".7"/><path d="M-50 -220 L-50 160" stroke="#fff" stroke-width="12" opacity=".35" stroke-linecap="round"/></g>')
    s += caption("День 213. След *ботинка*.", 1820, 70)
    save("o2_06_boot", svg(s, d))


def f7_choice():
    sv = B.s06a(0.0, 0.0)
    over = '<circle cx="760" cy="980" r="110" fill="#ff8a3a" opacity=".22"/><circle cx="760" cy="980" r="9" fill="#ffd8a0" opacity=".95"/>'
    over += caption("Идти ночью через джунгли?", 1560, 72) + caption("*ДА* или *НЕТ*", 1670, 70)
    save("o2_07_choice", add(sv, over))


if __name__ == "__main__":
    for f in (f1_call, f2_dead, f3_night, f4_112, f5_fire, f6_boot, f7_choice):
        f()
    subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
