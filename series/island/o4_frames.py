#!/usr/bin/env python3
"""Остров 4 «Не один»: ключевые кадры на утверждение -> o4_out/*.png"""
import math, os, random, subprocess
import ref_style as R, ref_lib as L
import o3_frames as F3
from ref_style import lin, rad, blur, caption, svg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "o4_out")
os.makedirs(OUT, exist_ok=True)
files = []
hud = F3.hud


def save(name, s):
    fn = os.path.join(OUT, f"{name}.svg"); open(fn, "w").write(s); files.append(fn)


def silhouette(x, y, h, col="#1a1430", cap=False, t=0.0):
    """Человек против света: силуэт в полный рост (без лица), фуражка пилота; кромка рассветного света по контуру."""
    f = R.uid("sil")
    body = R.hero(x, y, h, mowgli=False, wind=.2, t=t, light="left")
    if cap:
        k = h / 1000
        body += (f'<path d="M{x - 70 * k:.0f} {y - 975 * k:.0f} Q{x:.0f} {y - 1050 * k:.0f} {x + 70 * k:.0f} {y - 975 * k:.0f} L{x + 95 * k:.0f} {y - 958 * k:.0f} '
                 f'L{x - 60 * k:.0f} {y - 955 * k:.0f} Z" fill="#000"/>')
    return (f'<defs><filter id="{f}"><feFlood flood-color="{col}"/><feComposite in2="SourceAlpha" operator="in" result="s"/>'
            f'<feFlood flood-color="#ffd8a0"/><feComposite in2="SourceAlpha" operator="in"/><feOffset dx="-4" dy="0" result="rim"/>'
            f'<feMerge><feMergeNode in="rim"/><feMergeNode in="s"/></feMerge></filter></defs><g filter="url(#{f})">{body}</g>')


def dawn_sky(seed=3):
    d = lin("dw", [(0, "#2a2a5a"), (.45, "#8a6a8a"), (.75, "#f0a878"), (1, "#ffd8a0")])
    s = '<rect width="1080" height="1000" fill="url(#dw)"/>'
    s += L.cloud(260, 300, 1.1, top="#ffd8b0", bot="#8a5a7a", op=.8, seed=seed) + L.cloud(820, 420, .8, top="#ffd8b0", bot="#8a5a7a", op=.7, seed=seed + 1)
    s += '<circle cx="700" cy="860" r="90" fill="#fff0c8"/><circle cx="700" cy="860" r="260" fill="#ffd8a0" opacity=".25"/>'
    return s, d


def f1_wait():   # крючок: я остался у огня, ночь, лагерь
    s, d = F3.camp_body(hero=True)
    s += hud("НОЧЬ 213") + caption("Я остался *у огня*.", 1300, 80) + caption("Ждать.", 1400, 64)
    save("o4_01_wait", svg(s, d))


def reef_scene(water=0.0, walker=True):
    """Рассвет, отлив: из воды показался риф, по мокрым камням к берегу идёт человек. water 0..1: насколько вода вернулась."""
    s, d = dawn_sky()
    s += L.sea(860, 1920, 700, cols=("#ffd8a0", "#b07a8a", "#3a3468"), glitter=True)
    r = random.Random(4)
    for k in range(70):   # камни рифа: дорожка от горизонта к берегу, у воды блестят
        u = k / 70; y = 900 + 950 * u ** 1.5; x = 700 + (r.uniform(-1, 1) * 40 + (-260 * u)) + r.uniform(-120, 120) * u
        w = 18 + 150 * u * r.uniform(.6, 1.2); hgt = w * .35
        if r.random() < water * (1 - u * .3):
            continue
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{hgt:.0f}" fill="#3a2e3e"/><ellipse cx="{x - w * .2:.0f}" cy="{y - hgt * .4:.0f}" rx="{w * .5:.0f}" ry="{hgt * .3:.0f}" fill="#c89a8a" opacity=".5"/>'
    if walker:
        s += silhouette(560, 1240, 360)
    s += L.sand(1700, cols=("#c8946a", "#8a5a50", "#3a2a40"))
    return s, d


def f2_reef():
    s, d = reef_scene()
    s += hud("УТРО 214") + caption("По мокрым камням *кто-то шёл*.", 1300, 66) + caption("Вода в ручье отступила.", 1400, 56)
    save("o4_02_reef", svg(s, d))


def f3_tide():   # объяснение: прилив и отлив дважды в сутки
    s = '<rect width="1080" height="1920" fill="#14163a"/>'
    s += f'<text x="540" y="250" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="56" fill="#f0e8d8">ПРИЛИВ И ОТЛИВ</text>'
    s += '<ellipse cx="540" cy="800" rx="330" ry="250" fill="#3a6aa8" opacity=".75"/><circle cx="540" cy="800" r="200" fill="#4a8a5a"/>'   # вода вытянута к Луне
    s += '<circle cx="960" cy="800" r="56" fill="#e8e4d8"/><path d="M880 800 L760 800" stroke="#e8e4d8" stroke-width="6" stroke-dasharray="14 10"/>'
    s += f'<text x="960" y="900" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="34" fill="#e8e4d8">Луна</text>'
    for txt, x, y in (("прилив", 900, 640), ("прилив", 180, 640), ("отлив", 540, 520), ("отлив", 540, 1110)):
        s += f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="36" fill="#9ac8ff">{txt}</text>'
    s += '<g transform="translate(330 1580)"><circle r="110" fill="#fdfaf0" stroke="#e8c070" stroke-width="10"/><path d="M0 0 L0 -80 M0 0 L56 28" stroke="#2a2850" stroke-width="10" stroke-linecap="round"/>'
    s += f'<text x="170" y="22" font-family="{R.FONT}" font-weight="900" font-size="64" fill="#ffd27a">≈ 6 часов</text></g>'
    s += hud("УТРО 214") + caption("Дважды в сутки *море отходит*.", 1300, 64) + caption("Через шесть часов возвращается.", 1400, 54)
    save("o4_03_tide", svg(s))


def f4_return():   # вот почему «Не иди за мной»: вода возвращается на риф
    s, d = reef_scene(water=.8, walker=False)
    s += '<path d="M-20 1500 C200 1460 400 1530 640 1490 C840 1460 960 1520 1100 1480" stroke="#fff6ea" stroke-width="10" fill="none" opacity=".8"/>'
    s += hud("УТРО 214") + caption("Вот почему *«Не иди за мной»*.", 1300, 64) + caption("Кто не знает прилива, тонет.", 1400, 56)
    save("o4_04_return", svg(s, d))


def f5_meet():   # он увидел меня и остановился: против солнца, на плече куртка с крыльями
    s, d = dawn_sky(7)
    s += L.sea(860, 1150, 700, cols=("#ffd8a0", "#b07a8a", "#3a3468"))
    s += L.sand(1120, cols=("#e0aa7a", "#a06a58", "#4a3048"))
    s += silhouette(700, 1680, 1020)
    s += R.hero(230, 1960, 1250, mowgli=True, wind=.4, light="right", face="worried")
    s += hud("УТРО 214") + caption("Он увидел меня и *остановился*.", 1300, 64)
    save("o4_05_meet", svg(s, d))


def f6_badge():   # крупно: форменная куртка, крылышки пилота, нашивка рейса
    d = blur("b6", 12) + lin("jk", [(0, "#2a3450"), (1, "#141a2c")])
    s, d0 = dawn_sky(9); s = f'<g filter="url(#b6)">{s}</g>'
    s += '<path d="M120 1920 C140 1400 260 900 520 760 C760 640 1000 700 1080 760 L1080 1920 Z" fill="url(#jk)"/>'
    s += '<path d="M520 760 C600 900 640 1200 620 1920" stroke="#0e1220" stroke-width="10" fill="none"/>'
    s += '<path d="M300 1100 L480 1050" stroke="#d8b050" stroke-width="12"/><path d="M300 1130 L480 1080" stroke="#d8b050" stroke-width="12"/>'   # нашивки на рукаве
    s += '<g transform="translate(780 1000)"><path d="M-170 0 Q-90 -40 -20 -10 L-20 10 Q-90 30 -170 0 Z M170 0 Q90 -40 20 -10 L20 10 Q90 30 170 0 Z" fill="#e8c060"/>'
    s += '<circle r="34" fill="#e8c060"/><circle r="22" fill="#2a3450"/><path d="M-10 -6 L10 -6 L0 12 Z" fill="#e8c060"/></g>'
    s += hud("УТРО 214") + caption("Куртка с *крыльями*.", 1300, 72) + caption("Второй пилот моего рейса.", 1400, 60)
    save("o4_06_badge", svg(s, d + d0))


def f7_map():   # 212 дней на одном острове: я с этой стороны, он с той, гора между нами
    s = '<rect width="1080" height="1920" fill="#2a4a78"/>'
    s += L.sea(0, 1920, 540, cols=("#3a6aa8", "#2a5a90", "#1a3a68"), glitter=False) + '<g transform="translate(0 -300)">'
    s += '<path d="M200 620 C320 420 760 400 880 600 C1000 820 940 1180 760 1300 C560 1420 300 1340 200 1120 C130 960 140 760 200 620 Z" fill="#e8c890"/>'
    s += '<path d="M240 660 C340 480 740 470 840 640 C950 840 890 1150 740 1250 C560 1370 320 1300 240 1110 C180 960 190 790 240 660 Z" fill="#5a9a5a"/>'
    s += '<path d="M430 980 L540 760 L650 980 Z" fill="#7a6a5a"/><path d="M500 840 L540 760 L580 840 Z" fill="#f0eee8"/>'   # гора посередине
    s += '<path d="M600 900 C640 1000 700 1060 760 1250" stroke="#8ac0ff" stroke-width="8" fill="none"/>'   # ручей к лагуне
    for x, y, txt in ((300, 1220, "Я"), (820, 1180, "ОН")):
        s += f'<circle cx="{x}" cy="{y}" r="22" fill="#ff7a3a"/><text x="{x}" y="{y - 40}" text-anchor="middle" font-family="{R.FONT}" font-weight="900" font-size="54" fill="#fff">{txt}</text>'
    s += '</g>' + f'<text x="540" y="1640" text-anchor="middle" font-family="{R.FONT}" font-weight="900" font-size="110" fill="#ffd27a">212 ДНЕЙ</text>'
    s += hud("УТРО 214") + caption("Мы жили на *одном острове*.", 1300, 66) + caption("И не знали друг о друге.", 1400, 58)
    save("o4_07_map", svg(s))


def f8_fires():   # три огня треугольником: сигнал бедствия
    d = lin("n8", [(0, "#06071c"), (1, "#1a1a3a")]) + rad("fg8", [(0, "#ffa050", .7), (1, "#ff7a2a", 0)])
    s = '<rect width="1080" height="1920" fill="url(#n8)"/>' + L.sea(500, 760, 540, cols=("#1a1a3a", "#14143a", "#0a0a24"), glitter=False)
    s += L.sand(740, cols=("#3a2e3e", "#2a2034", "#14101e"))
    for x, y, sc in ((540, 820, .55), (330, 1150, .9), (750, 1150, .9)):
        s += f'<circle cx="{x}" cy="{y}" r="{260 * sc:.0f}" fill="url(#fg8)"/>'
        s += f'<path d="M{x - 50 * sc:.0f} {y} C{x - 40 * sc:.0f} {y - 120 * sc:.0f} {x:.0f} {y - 150 * sc:.0f} {x:.0f} {y - 200 * sc:.0f} C{x + 20 * sc:.0f} {y - 140 * sc:.0f} {x + 60 * sc:.0f} {y - 110 * sc:.0f} {x + 50 * sc:.0f} {y} Z" fill="#ff8a2a"/>'
        s += f'<path d="M{x - 24 * sc:.0f} {y} C{x - 20 * sc:.0f} {y - 60 * sc:.0f} {x:.0f} {y - 80 * sc:.0f} {x:.0f} {y - 110 * sc:.0f} C{x + 10 * sc:.0f} {y - 70 * sc:.0f} {x + 30 * sc:.0f} {y - 60 * sc:.0f} {x + 24 * sc:.0f} {y} Z" fill="#ffd25a"/>'
    s += '<path d="M540 820 L330 1150 L750 1150 Z" fill="none" stroke="#ffd27a" stroke-width="5" stroke-dasharray="18 14" opacity=".7"/>'
    s += hud("НОЧИ 1–212") + caption("Три огня: *сигнал бедствия*.", 1300, 66) + caption("Его понимают везде.", 1400, 58)
    save("o4_08_fires", svg(s, d))


def tail_section(x, y, s=1.0):
    """Хвост самолёта в лагуне: киль с полосой, стабилизатор, обрыв фюзеляжа, ракушки и водоросли."""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += '<path d="M-420 0 L380 -40 L420 60 L-420 120 Z" fill="#d8dce4"/><path d="M-420 60 L420 30 L420 60 L-420 120 Z" fill="#a8aebc"/>'
    o += '<path d="M120 -40 L300 -520 L420 -520 L380 -40 Z" fill="#e4e8ee"/><path d="M200 -260 L390 -280 L385 -200 L170 -180 Z" fill="#c8323a"/>'
    o += '<path d="M60 -10 L-160 -60 L-120 -80 L120 -40 Z" fill="#c8ccd6"/>'
    o += '<path d="M-420 0 L-440 30 L-410 50 L-450 80 L-420 120" fill="none" stroke="#5a5e6a" stroke-width="10"/>'   # рваный край
    o += ''.join(f'<circle cx="{-380 + k * 70}" cy="{90 + (k % 2) * 10}" r="9" fill="#6a7a5a" opacity=".7"/>' for k in range(10))
    return o + '</g>'


def f9_tail():
    s, d = dawn_sky(11)
    s = s.replace('cy="860" r="90"', 'cy="760" r="90"')
    s += L.sea(900, 1920, 700, cols=("#ffd8a0", "#6ab0b0", "#1a6a7a"))
    s += tail_section(520, 1060, 1.1)
    s += '<path d="M-20 1220 C300 1200 700 1260 1100 1210 L1100 1260 C700 1310 300 1250 -20 1270 Z" fill="#9ae0e0" opacity=".45"/>'   # вода у обшивки
    s += L.sand(1560, cols=("#f0c890", "#c0906a", "#5a4048"))
    s += R.hero(260, 1880, 560, mowgli=True, light="right", face="worried") + silhouette(420, 1860, 560, col="#2a2440")
    s += hud("УТРО 214") + caption("В лагуне — *хвост нашего самолёта*.", 1300, 62)
    save("o4_09_tail", svg(s, d))


def f10_beacon():   # аварийный маяк: шлёт сигнал на спутник, но батарея села
    s = '<rect width="1080" height="1920" fill="#14163a"/>'
    s += f'<text x="540" y="250" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="56" fill="#f0e8d8">АВАРИЙНЫЙ МАЯК</text>'
    s += '<g transform="translate(540 900)"><rect x="-200" y="-130" width="400" height="260" rx="30" fill="#ff7a1a"/><rect x="-170" y="-100" width="340" height="80" rx="10" fill="#ffffff"/>'
    s += f'<text x="0" y="-45" text-anchor="middle" font-family="{R.FONT}" font-weight="900" font-size="50" fill="#14163a">ELT 406</text>'
    s += '<path d="M140 -130 L170 -330" stroke="#2a2a2a" stroke-width="14" stroke-linecap="round"/><circle cx="-110" cy="60" r="26" fill="#3a1010"/></g>'
    s += '<g transform="translate(880 420)"><rect x="-40" y="-26" width="80" height="52" fill="#c8ccd8"/><rect x="-140" y="-16" width="90" height="32" fill="#4a6aa8"/><rect x="50" y="-16" width="90" height="32" fill="#4a6aa8"/></g>'
    for k in range(3):
        s += f'<path d="M{720 + k * 26} {600 - k * 40} q60 -40 80 -110" stroke="#9ac8ff" stroke-width="6" fill="none" opacity="{.3:.2f}" stroke-dasharray="12 10"/>'
    s += '<g transform="translate(540 1110)"><rect x="-90" y="-36" width="170" height="72" rx="10" fill="none" stroke="#f0e8d8" stroke-width="7"/><rect x="80" y="-14" width="14" height="28" fill="#f0e8d8"/>'
    s += '<rect x="-80" y="-26" width="22" height="52" fill="#e04a3a"/></g>'
    s += hud("УТРО 214") + caption("Маяк шлёт сигнал *на спутник*.", 1300, 64) + caption("Но батарея давно села.", 1400, 58)
    save("o4_10_beacon", svg(s))


def f11_choice():   # в хвосте аккумулятор, у меня в руке телефон: зарядить?
    d = rad("gl", [(0, "#ffd8a0", .35), (1, "#ffd8a0", 0)]) + blur("b11", 9)
    s = '<rect width="1080" height="1920" fill="#1a1c2a"/>'
    s += '<g filter="url(#b11)"><path d="M0 0 L1080 0 L1080 700 Q540 640 0 700 Z" fill="#a8aebc"/><rect x="0" y="700" width="1080" height="40" fill="#5a5e6a"/></g>'   # внутри хвоста
    s += '<g transform="translate(380 960)"><rect x="-230" y="-150" width="460" height="300" rx="20" fill="#2a2c34"/><rect x="-230" y="-150" width="460" height="70" rx="20" fill="#3a3c46"/>'
    s += '<rect x="-170" y="-200" width="70" height="50" fill="#c8322a"/><rect x="100" y="-200" width="70" height="50" fill="#2a2a2a" stroke="#888" stroke-width="4"/>'
    s += f'<text x="0" y="40" text-anchor="middle" font-family="{R.FONT}" font-weight="900" font-size="56" fill="#ffd27a">24 V</text></g>'
    s += '<path d="M245 760 C300 640 600 760 700 1240" stroke="#c8322a" stroke-width="12" fill="none"/>'
    s += L.hand_phone(760, 1500, 1.0, -12, screen="0%", dirt=.5, torn=True)
    s += '<circle cx="540" cy="960" r="600" fill="url(#gl)"/>'
    s += hud("УТРО 214") + caption("Зарядить телефон?", 1300, 80) + caption("*ДА* или *НЕТ*", 1400, 70)
    save("o4_11_choice", svg(s, d))


if __name__ == "__main__":
    for f in (f1_wait, f2_reef, f3_tide, f4_return, f5_meet, f6_badge, f7_map, f8_fires, f9_tail, f10_beacon, f11_choice):
        f()
    subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png"] + files, check=True)
    print("ok", len(files))
