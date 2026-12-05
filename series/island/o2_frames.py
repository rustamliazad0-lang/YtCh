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
    s += L.hand_phone(520, 860, 1.2, -4, scr, dirt=.9, torn=True)
    s += caption("Один процент. *Мама берёт трубку.*", 1400, 70)
    save("o2_01_call", svg(s, d))


def f2_dead():
    s = '<rect width="1080" height="1920" fill="#08070f"/>'
    scr = ('<rect width="300" height="600" fill="#050507"/><path d="M0 0 L300 0 L0 380 Z" fill="#ffffff" opacity=".05"/>'
           '<ellipse cx="150" cy="260" rx="70" ry="90" fill="#2a2638" opacity=".5"/>')   # отражение лица в чёрном экране
    s += L.hand_phone(520, 860, 1.2, -4, scr, dirt=.9, torn=True)
    s += caption("«Мам, это я…»", 1330, 80) + caption("Экран *гаснет* на полуслове.", 1420, 62)
    save("o2_02_dead", svg(s))


def f3_night():
    import re
    sv = re.sub(r'<text[^>]*>(212|ДЕНЬ)</text>', '', B.s08(0.0, 0.0))
    over = '<rect width="1080" height="1920" fill="#0a0c2a" opacity=".62"/>'
    over += '<circle cx="300" cy="1760" r="420" fill="#ff8a3a" opacity=".22"/>' + L.sparks(300, 1700, 40, 0.0)
    over += caption("Зарядить *нечем*.", 1400, 80)
    save("o2_03_night", add(sv, over))


def f4_112():
    s = '<rect width="1080" height="1920" fill="#101018"/>'
    scr = (f'<rect width="300" height="600" fill="#f2f2f6"/><text x="150" y="150" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="88" fill="#d8362b">112</text>'
           f'<text x="150" y="200" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="24" fill="#5a5a66">экстренный вызов</text>'
           + "".join(f'<circle cx="{75 + (k % 3) * 75}" cy="{270 + (k // 3) * 70}" r="28" fill="#dcdce4"/><text x="{75 + (k % 3) * 75}" y="{280 + (k // 3) * 70}" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="28" fill="#2a2a34">{k + 1}</text>' for k in range(9))
           + '<circle cx="150" cy="520" r="34" fill="#2f9a5a"/>')
    s += L.hand_phone(520, 860, 1.2, -4, scr, dirt=.9, torn=True)
    s += caption("*112* работает через любую сеть.", 1330, 66) + caption("Ты мог позвать на помощь.", 1420, 58)
    save("o2_04_112", svg(s))


def fire_svg(glow=1.0, cap=True):
    d = (lin("n5", [(0, "#05061a"), (.55, "#151638"), (1, "#24204a")]) + blur("b5", 8) + blur("b5b", 22)
         + '<radialGradient id="fg5" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffb060" stop-opacity=".85"/><stop offset=".3" stop-color="#ff7a2a" stop-opacity=".35"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient>'
         + lin("mtn", [(0, "#24214a"), (.35, "#16163a"), (1, "#0e0e2a")], 0, 0, 0, 1))
    s = '<rect width="1080" height="1920" fill="url(#n5)"/>'
    rnd = random.Random(5)
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 820):.0f}" r="{rnd.uniform(.8, 2.4):.1f}" fill="#fff" opacity="{rnd.uniform(.3, 1):.2f}"/>' for _ in range(140))
    s += f'<ellipse cx="610" cy="760" rx="420" ry="300" fill="url(#fg5)" opacity="{glow:.2f}"/>'     # зарево из-за гребня на небе и дыме
    s += '<g filter="url(#b5b)"><path d="M480 560 C540 470 640 420 720 470 C760 400 820 430 800 520 Z" fill="#6a4a5a" opacity=".45"/></g>'  # дым над огнём
    def ridge_pts(seed, y0, amp, peaks):
        r = random.Random(seed); xs = list(range(-40, 1141, 20)); out = []
        for x in xs:
            y = y0 - sum(a * math.exp(-((x - px) / w) ** 2) for px, a, w in peaks)
            y += 14 * math.sin(x / 37 + seed) + 8 * math.sin(x / 13 + 2 * seed) + r.uniform(-6, 6)   # скалы и уступы
            out.append((x, y))
        return out
    back = ridge_pts(3, 1000, 1, [(260, 230, 170), (560, 300, 120), (880, 260, 200)])
    s += '<polygon points="' + " ".join(f"{x},{y:.0f}" for x, y in back) + ' 1140 1300 -40 1300" fill="#1c1a40" opacity=".9"/>'
    ridge = ridge_pts(7, 1080, 1, [(150, 180, 160), (430, 330, 150), (610, 270, 90), (780, 390, 130), (1000, 220, 170)])
    s += '<polygon points="' + " ".join(f"{x},{y:.0f}" for x, y in ridge) + ' 1140 1300 -40 1300" fill="url(#mtn)"/>'
    sad = [(x, y) for x, y in ridge if 500 <= x <= 720]
    s += '<polyline points="' + " ".join(f"{x},{y:.0f}" for x, y in sad) + f'" fill="none" stroke="#ff9a4a" stroke-width="6" opacity="{.7 * glow:.2f}" filter="url(#b5)"/>'
    s += '<polyline points="' + " ".join(f"{x},{y - 1:.0f}" for x, y in sad) + f'" fill="none" stroke="#ffc888" stroke-width="2" opacity="{.85 * glow:.2f}"/>'
    for k in range(34):  # пальмы и кроны силуэтами на склонах
        x = rnd.uniform(-20, 1100); top = min(y for xx, y in ridge if abs(xx - x) <= 20) + rnd.uniform(40, 240)
        s += L.palm(x, top, rnd.uniform(60, 120), rnd.uniform(-20, 20), light="#0e0e28", dark="#0a0a20", trunk=("#0e0e28", "#0a0a20"), seed=k, sil=True)
    s += '<g filter="url(#b5b)"><rect x="-20" y="1120" width="1120" height="90" fill="#2a2850" opacity=".55"/></g>'   # туман у подножия
    # море и пляж: отблеск зарева на воде, мокрый песок
    s += '<rect y="1220" width="1080" height="700" fill="#0d0c26"/>'
    s += "".join(f'<path d="M{rnd.uniform(-40, 1080):.0f} {1240 + k * 18} q{rnd.uniform(40, 90):.0f} -5 {rnd.uniform(90, 180):.0f} 0" stroke="#3a3468" stroke-width="2.5" fill="none" opacity=".6"/>' for k in range(30))
    s += "".join(f'<path d="M{600 + rnd.uniform(-60, 60):.0f} {1250 + k * 22} h{rnd.uniform(20, 60):.0f}" stroke="#ff9a4a" stroke-width="3" opacity="{.5 - k * .02:.2f}"/>' for k in range(20))
    s += '<path d="M-20 1560 C300 1520 700 1580 1100 1540 L1100 1940 L-20 1940 Z" fill="#1a1630"/>'
    if cap:
        s += caption("За горой *чужой огонь*.", 1330, 76) + caption("Три вспышки. Пауза. Три вспышки.", 1420, 58)
    return svg(s, d)


def f5_fire():
    save("o2_05_fire", fire_svg())


_FP = [0]


def _dent(path, uid, base, dark, light, dx=7, dy=9, rim=True):
    """Вмятина в песке: тень на дальней от света стенке (свет слева сверху), блик на ближней, валик вытолкнутого песка."""
    o = ""
    if rim:
        o += f'<path d="{path}" fill="none" stroke="{light}" stroke-width="22" opacity=".35" filter="url(#fpb)"/>'
    o += f'<clipPath id="{uid}"><path d="{path}"/></clipPath><g clip-path="url(#{uid})"><path d="{path}" fill="{dark}"/>'
    o += f'<path d="{path}" fill="{base}" transform="translate({dx} {dy})" opacity=".9"/>'
    o += f'<path d="{path}" fill="none" stroke="{light}" stroke-width="5" transform="translate({-dx * .4} {-dy * .4})" opacity=".35"/></g>'
    return o


def footprint(x, y, s=1.0, rot=0.0, boot=False, seed=1):
    _FP[0] += 1; n = _FP[0]; r = random.Random(seed)
    base, dark, light = "#c89474", "#7a4e46", "#f4d0a8"
    o = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
    if boot:
        sole = ("M-52 -128 C-66 -96 -60 -40 -42 -4 C-30 18 -30 40 -34 64 L-38 104 C-38 136 -16 150 4 150 C26 150 44 136 44 104 L42 60 "   # правая нога: подъём внутри (слева), носок скошен к большому пальцу
                "C42 36 50 14 58 -10 C70 -46 62 -96 46 -122 C30 -150 -20 -180 -52 -128 Z")
        o += _dent(sole, f"fp{n}", base, dark, light)
        lug = lambda X, Y, w, h, a: f'<rect x="{X - w / 2:.0f}" y="{Y - h / 2:.0f}" width="{w}" height="{h}" rx="5" transform="rotate({a} {X} {Y})" fill="{dark}" opacity=".85"/><rect x="{X - w / 2 + 2:.0f}" y="{Y - h / 2 + 3:.0f}" width="{w - 4}" height="{h - 4}" rx="4" transform="rotate({a} {X} {Y})" fill="{base}" opacity=".55"/>'
        o += f'<g clip-path="url(#fp{n})">'
        for row in range(6):   # носок: ёлочка из грунтозацепов
            Y = -138 + row * 22
            for side in (-1, 1):
                for k in range(2):
                    X = side * (12 + k * 24)
                    if abs(X) < 52 - (2 if row else 10):
                        o += lug(X, Y + k * 4, 20, 12, side * 28)
        for k in range(3):     # подъём: редкие поперечные планки
            o += lug(4, 2 + k * 18, 56 - k * 6, 8, 0)
        for row in range(3):   # каблук: отдельный блок с квадратными шипами
            for col in (-22, 0, 22):
                o += lug(col + 3, 92 + row * 20, 16, 14, 0)
        o += f'<path d="M-36 72 L44 72" stroke="{dark}" stroke-width="5" opacity=".7"/></g>'
    else:
        foot = "M-30 -58 C-42 -18 -40 40 -28 82 C-18 112 18 112 28 82 C36 46 30 10 34 -24 C38 -52 26 -80 0 -82 C-18 -82 -26 -74 -30 -58 Z"
        o += _dent(foot, f"fp{n}", base, dark, light, 5, 6)
        o += f'<path d="M-30 -10 C-12 -2 10 -2 30 -16" stroke="{base}" stroke-width="16" opacity=".55" fill="none"/>'   # свод стопы мельче
        for k, (tx, ty, rr) in enumerate(((-24, -102, 13), (-3, -114, 11), (14, -110, 10), (28, -98, 9), (37, -80, 8))):
            o += _dent(f"M{tx - rr} {ty} a{rr} {rr * 1.15} 0 1 0 {2 * rr} 0 a{rr} {rr * 1.15} 0 1 0 {-2 * rr} 0 Z", f"fp{n}t{k}", base, dark, light, 3, 4, rim=False)
    for k in range(18):  # песчинки, осыпавшиеся в след
        o += f'<circle cx="{r.uniform(-50, 50):.0f}" cy="{r.uniform(-140, 140):.0f}" r="{r.uniform(1, 2.5):.1f}" fill="#f0c8a0" opacity=".7"/>'
    return o + '</g>'


def f6_boot():
    d = blur("b6", 14) + blur("fpb", 5) + lin("btl6", [(0, "#d8eaf8", .45), (1, "#a8c8e8", .65)], 0, 0, 1, 0)
    s = L.sand(0, cols=("#e8b88a", "#c08a6a", "#7a5060"))
    rnd = random.Random(6)
    s += "".join(f'<path d="M0 {y_} q270 {rnd.uniform(-14, 14):.0f} 540 0 t540 0" fill="none" stroke="#b0786a" stroke-width="3" opacity=".25"/>' for y_ in range(120, 1900, 46))   # рябь от ветра
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 1920):.0f}" r="{rnd.uniform(1, 3):.1f}" fill="{rnd.choice(["#f4d0a8", "#9a6a5a"])}" opacity=".55"/>' for _ in range(500))
    s += footprint(300, 1180, 1.5, -10, seed=1) + footprint(400, 1560, 1.5, -6, seed=2)
    s += footprint(770, 640, 1.6, 8, boot=True, seed=3) + footprint(660, 1250, 1.6, 3, boot=True, seed=4)
    s += ('<g transform="translate(860 1640) rotate(-70)"><rect x="-70" y="-240" width="140" height="440" rx="40" fill="url(#btl6)"/>'
          '<rect x="-30" y="-300" width="60" height="70" rx="8" fill="#3a7ac0"/><rect x="-66" y="-30" width="132" height="210" rx="34" fill="#6a9ae0" opacity=".55"/>'
          '<rect x="-70" y="-120" width="140" height="70" fill="#e8e0d0" opacity=".7"/><path d="M-50 -220 L-50 160" stroke="#fff" stroke-width="12" opacity=".35" stroke-linecap="round"/></g>')
    s += caption("День 213. След *ботинка*.", 1410, 70)
    save("o2_06_boot", svg(s, d))


def f7_choice():
    sv = B.s06a(0.0, 0.0)
    over = ('<defs><radialGradient id="fg7"><stop offset="0" stop-color="#ffb060" stop-opacity=".6"/><stop offset=".35" stop-color="#ff7a2a" stop-opacity=".22"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="760" cy="980" r="200" fill="url(#fg7)"/><circle cx="760" cy="980" r="7" fill="#ffd8a0" opacity=".95"/>')
    over += caption("Идти ночью через джунгли?", 1330, 72) + caption("*ДА* или *НЕТ*", 1420, 70)
    save("o2_07_choice", add(sv, over))


if __name__ == "__main__":
    for f in (f1_call, f2_dead, f3_night, f4_112, f5_fire, f6_boot, f7_choice):
        f()
    subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
