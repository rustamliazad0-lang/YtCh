#!/usr/bin/env python3
"""Остров 2 «Один процент»: сцены. Каждая f(t, b, u) -> (svg, крен, зум). Рисунки из o2_frames.py и o1_scenes_base.py."""
import math, random
import o2core as P
import o1_scenes_base as B
import o2_frames as F
import ref_lib as L
import ref_style as R
from ref_style import svg, lin, rad, blur
from o2core import BEAT, chunk_i, ss

import re


def no_day(sv):
    """Убираем крупную подпись «212 ДЕНЬ» из кадра первой части: дата теперь только в плашке сверху."""
    return re.sub(r'<text[^>]*>(212|ДЕНЬ)</text>', '', sv)


NIGHT = '<rect width="1080" height="1920" fill="#0a0c2a" opacity=".62"/>'


def eased(b, t, k0, k1=None):
    cs = b[4]; k1 = k0 if k1 is None else k1; t0 = cs[min(k0, len(cs) - 1)][0]; t1 = cs[min(k1, len(cs) - 1)][1]
    return max(0.0, min(1.0, (t - t0) / max(0.01, t1 - t0)))


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


def phone_bg(t, glow="#6a5aa0"):
    d = rad("g1", [(0, glow, .6), (1, "#0e0c22", 0)])
    s = '<rect width="1080" height="1920" fill="#14122a"/><circle cx="540" cy="860" r="760" fill="url(#g1)"/>'
    rnd = random.Random(2)
    for _ in range(16):  # отблески костра в боке, мерцают
        x, y, r = rnd.uniform(0, 1080), rnd.uniform(1300, 1920), rnd.uniform(20, 70)
        s += f'<circle cx="{x:.0f}" cy="{y + 6 * math.sin(t * 2 + x):.0f}" r="{r:.0f}" fill="#ff9a5a" opacity="{max(.03, rnd.uniform(.05, .18) * (0.75 + 0.25 * math.sin(t * 7 + x))):.2f}"/>'
    return s, d


def call_screen(state, t, secs=0, typed=""):
    top = f'<rect width="300" height="600" fill="#1c2a24"/>{F.bars(1)}<text x="250" y="52" text-anchor="end" font-family="{R.FONT}" font-weight="800" font-size="26" fill="#ff3b30">1%</text>'
    if state == "ring":
        p = 1 + 0.12 * abs(math.sin(t * 5))
        return (top + f'<circle cx="150" cy="200" r="{62 * p:.0f}" fill="#c87a6a" opacity=".35"/><circle cx="150" cy="200" r="62" fill="#c87a6a"/><text x="150" y="222" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="60" fill="#fff">М</text>'
                f'<text x="150" y="320" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="44" fill="#fff">Мама</text>'
                f'<text x="150" y="362" text-anchor="middle" font-family="{R.FONT}" font-weight="600" font-size="26" fill="#9ad0b0">вызов…</text>'
                f'<circle cx="150" cy="500" r="44" fill="#ff3b30"/><path d="M128 504 q22 -18 44 0" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>')
    if state == "talk":
        wave = "".join(f'<rect x="{60 + i * 12}" y="{400 - (4 + 26 * abs(math.sin(t * 9 + i * 1.3))) :.0f}" width="7" height="{8 + 52 * abs(math.sin(t * 9 + i * 1.3)):.0f}" rx="3" fill="#7ad0a0"/>' for i in range(16))
        return (top + f'<circle cx="150" cy="200" r="62" fill="#c87a6a"/><text x="150" y="222" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="60" fill="#fff">М</text>'
                f'<text x="150" y="320" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="44" fill="#fff">Мама</text>'
                f'<text x="150" y="362" text-anchor="middle" font-family="{R.FONT}" font-weight="600" font-size="26" fill="#9ad0b0">00:{secs:02d}</text>' + wave
                + f'<circle cx="150" cy="500" r="44" fill="#ff3b30"/><path d="M128 504 q22 -18 44 0" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>')
    if state == "dead":
        return ('<rect width="300" height="600" fill="#050507"/><path d="M0 0 L300 0 L0 380 Z" fill="#ffffff" opacity=".05"/>'
                f'<ellipse cx="150" cy="260" rx="70" ry="90" fill="#2a2638" opacity=".5"/><path d="M40 {420 + 20 * math.sin(t):.0f} q60 -30 120 -10" stroke="#ff9a5a" stroke-width="10" opacity=".12" fill="none"/>')
    if state == "dial":
        keys = "".join(f'<circle cx="{75 + (k % 3) * 75}" cy="{270 + (k // 3) * 70}" r="28" fill="{"#c8c8d4" if str(k + 1) in typed[-1:] else "#dcdce4"}"/><text x="{75 + (k % 3) * 75}" y="{280 + (k // 3) * 70}" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="28" fill="#2a2a34">{k + 1}</text>' for k in range(9))
        g = 1 + 0.1 * math.sin(t * 8) if typed == "112" else 1
        return (f'<rect width="300" height="600" fill="#f2f2f6"/><text x="150" y="150" text-anchor="middle" font-family="{R.FONT}" font-weight="800" font-size="88" fill="#d8362b">{typed}</text>'
                f'<text x="150" y="200" text-anchor="middle" font-family="{R.FONT}" font-weight="700" font-size="24" fill="#5a5a66">экстренный вызов</text>' + keys
                + f'<circle cx="150" cy="520" r="{34 * g:.0f}" fill="#2f9a5a"/>')
    return top


def phone_scene(t, scr, tremble=0.0, y=1040, glow="#6a5aa0"):
    s, d = phone_bg(t, glow)
    s += L.hand_phone(520, y, 1.38, -4 + 1.5 * math.sin(t * 0.9), scr, dirt=.9, torn=True, tremble=tremble)
    return svg(s, d)


def screen_macro(t, scr, tilt=0.0, glow="#2a2440", refl=0.0, fire=0.0):
    """Экран телефона на весь кадр (макро): рамка корпуса по краям, блик стекла, отражение лица и костра."""
    s = f'<rect width="1080" height="1920" fill="#08070f"/>'
    s += f'<g transform="translate(540 960) rotate({tilt:.2f}) translate(-540 -960)">'
    s += '<rect x="20" y="-60" width="1040" height="2040" rx="120" fill="#1a1a22"/>'
    s += f'<g transform="translate(70 0) scale(3.13)">{scr}</g>'
    if refl:   # отражение лица в чёрном стекле: размыто и едва видно, растрёпанные пряди, повязка
        hair = "".join(f'<path d="M{560 + 230 * math.cos(q):.0f} {760 + 250 * math.sin(q):.0f} q{40 * math.cos(q + .6):.0f} {-60:.0f} {90 * math.cos(q + 1.2):.0f} {-90:.0f}" stroke="#241e30" stroke-width="46" stroke-linecap="round" fill="none"/>'
                       for q in [math.pi + k_ * math.pi / 9 for k_ in range(10)])
        s += (f'<g opacity="{refl * 0.55:.2f}" filter="url(#smb)"><path d="M350 860 C340 620 450 520 560 520 C680 520 780 620 770 860 C760 1030 660 1130 560 1130 C460 1130 360 1030 350 860 Z" fill="#3a3448"/>'
              f'{hair}<path d="M360 720 C460 690 660 690 760 720 L756 780 C660 752 460 752 364 780 Z" fill="#6a1a20"/>'
              f'<ellipse cx="480" cy="860" rx="30" ry="12" fill="#151020"/><ellipse cx="640" cy="860" rx="30" ry="12" fill="#151020"/></g>')
    if fire:
        s += f'<g filter="url(#smb2)"><ellipse cx="760" cy="1560" rx="{260 + 30 * math.sin(t * 9):.0f}" ry="{180 + 20 * math.sin(t * 7):.0f}" fill="#ff8a3a" opacity="{fire * (0.22 + 0.06 * math.sin(t * 11)):.2f}"/></g>'
    s += '<path d="M60 -60 L700 -60 L60 1100 Z" fill="#ffffff" opacity=".05"/></g>'
    return svg(s, blur("smb", 10) + blur("smb2", 40))


def finger(x, y, press=0.0):
    """Кончик указательного пальца снизу: грязный, ноготь на фаланге; при нажатии чуть вдавливается."""
    yy = y + 30 * (1 - press)
    return (f'<path d="M{x - 70:.0f} 2000 C{x - 80:.0f} {yy + 400:.0f} {x - 66:.0f} {yy + 80:.0f} {x - 40:.0f} {yy + 20:.0f} C{x - 20:.0f} {yy - 14:.0f} {x + 30:.0f} {yy - 14:.0f} {x + 46:.0f} {yy + 22:.0f} '
            f'C{x + 70:.0f} {yy + 80:.0f} {x + 84:.0f} {yy + 400:.0f} {x + 90:.0f} 2000 Z" fill="{R.SKIN}"/>'
            f'<path d="M{x + 10:.0f} {yy + 10:.0f} C{x + 40:.0f} {yy + 40:.0f} {x + 70:.0f} {yy + 300:.0f} {x + 90:.0f} 2000 L{x + 40:.0f} 2000 C{x + 30:.0f} {yy + 300:.0f} {x + 20:.0f} {yy + 80:.0f} {x + 10:.0f} {yy + 10:.0f} Z" fill="#b88068"/>'
            f'<rect x="{x - 26:.0f}" y="{yy + 6:.0f}" width="52" height="58" rx="18" fill="#e8c0a8" opacity=".9"/>'
            + "".join(f'<circle cx="{x + dx:.0f}" cy="{yy + dy:.0f}" r="7" fill="#8a6050" opacity=".55"/>' for dx, dy in ((-30, 160), (20, 230), (-10, 330))))


def beach_call(t, u):
    """Общий план ночью: он стоит у кромки воды и держит светящийся телефон у уха, волны набегают, звёзды."""
    d = lin("nb", [(0, "#070820"), (.55, "#1a1a44"), (1, "#2a2450")]) + rad("phg", [(0, "#bfe8d0", .9), (.3, "#7ad0a0", .35), (1, "#7ad0a0", 0)])
    s = '<rect width="1080" height="1920" fill="url(#nb)"/>'
    rnd = random.Random(4)
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 900):.0f}" r="{rnd.uniform(.8, 2.4):.1f}" fill="#fff" opacity="{rnd.uniform(.3, 1) * (0.8 + 0.2 * math.sin(t * 3 + i)):.2f}"/>' for i in range(130))
    s += '<rect y="960" width="1080" height="420" fill="#121236"/>'
    for k in range(18):  # волны бегут к берегу
        yy = 970 + ((k * 24 + t * 30) % 420)
        s += f'<path d="M{rnd.uniform(-100, 900):.0f} {yy:.0f} q{rnd.uniform(60, 140):.0f} -6 {rnd.uniform(160, 300):.0f} 0" stroke="#4a4888" stroke-width="{1 + (yy - 960) / 140:.1f}" fill="none" opacity=".6"/>'
    s += '<path d="M-20 1380 C300 1350 700 1400 1100 1370 L1100 1940 L-20 1940 Z" fill="#2a2440"/>'
    wv = 0.5 + 0.5 * math.sin(t * 0.9)
    s += f'<path d="M-20 {1385 + 20 * wv:.0f} C300 {1360 + 20 * wv:.0f} 700 {1410 + 20 * wv:.0f} 1100 {1378 + 20 * wv:.0f}" stroke="#cfd0f0" stroke-width="6" opacity=".55" fill="none"/>'
    h = 980; hx, hy = 520, 1720
    # обе руки рисуем сами (у hero() руки выключены): правая с телефоном у уха, левая живая —
    # прижата к груди, обхватывает себя от холода, пальцы сжимают толстовку, плечо подрагивает с дыханием
    br = math.sin(t * 1.7)
    def limb(a, b_, c_, wout, win, cout, cin):
        d_ = f"M{a[0]:.0f} {a[1]:.0f} L{b_[0]:.0f} {b_[1]:.0f} L{c_[0]:.0f} {c_[1]:.0f}"
        return (f'<path d="{d_}" stroke="{cout}" stroke-width="{wout}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
                f'<path d="{d_}" stroke="{cin}" stroke-width="{win}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    # левая (голая ниже локтя: рукав ушёл на повязку)
    LS = (-122, -832 + 4 * br); LE = (-170 + 6 * br, -650); LH = (-30 + 4 * math.sin(t * 2.3), -700 + 5 * br)
    arm_l = limb(LS, LE, LE, 74, 58, R.RED_D, R.RED)
    arm_l += limb(LE, LH, LH, 52, 40, "#b88068", R.SKIN)
    arm_l += f'<path d="M{LE[0] - 30:.0f} {LE[1] - 4:.0f} l10 14 l9 -12 l10 14 l9 -12 l10 14 l8 -14" fill="{R.RED}" stroke="{R.RED_D}" stroke-width="3"/>'
    arm_l += (f'<ellipse cx="{LH[0] + 8:.0f}" cy="{LH[1]:.0f}" rx="30" ry="24" fill="{R.SKIN}"/>'
              + "".join(f'<path d="M{LH[0] + 20 + k * 2:.0f} {LH[1] - 18 + k * 11:.0f} q16 2 22 10" stroke="#a87060" stroke-width="5" fill="none" stroke-linecap="round"/>' for k in range(4))
              + f'<path d="M{LH[0] + 30:.0f} {LH[1] - 26:.0f} q30 10 40 40" stroke="{R.RED_D}" stroke-width="5" fill="none" opacity=".7"/>')   # складки толстовки в кулаке
    # правая: плечо поднято, локоть в сторону, кисть у уха держит телефон
    RS = (122, -838); RE = (205 + 3 * br, -735); RH = (62, -955)
    arm_r = limb(RS, RE, RH, 74, 56, R.RED_D, R.RED)
    arm_r += (f'<circle cx="{RH[0]}" cy="{RH[1]}" r="150" fill="url(#phg)"/>'
              f'<rect x="{RH[0] - 14}" y="{RH[1] - 34}" width="28" height="56" rx="6" fill="#bfe8d0"/>'
              f'<ellipse cx="{RH[0] + 8}" cy="{RH[1] + 22}" rx="26" ry="22" fill="{R.SKIN}"/>'
              + "".join(f'<path d="M{RH[0] - 10 + k * 9} {RH[1] - 4} q-4 -18 2 -30" stroke="{R.SKIN}" stroke-width="10" stroke-linecap="round" fill="none"/>' for k in range(3)))
    s += f'<g opacity=".95">{R.hero(hx, hy, h, mowgli=True, wind=1.0, t=t, light="right", face="tired", arms_up=True, extra=arm_l + arm_r)}</g>'
    return svg(s, d)



# ---------- сцены ----------
def s_hook(t, b, u):
    k = chunk_i(t, b)
    scr = call_screen("ring" if k < 2 else "talk", t, int(max(0, t - b[4][2][0])))
    return phone_scene(t, scr, tremble=2.5 * math.sin(t * 23)), 1.0 * math.sin(t * 0.8), 1.0 + 0.10 * ss(u)


def s_call(t, b, u):
    return beach_call(t, u), 0.0, 1.0 + 0.10 * ss(u)


def s_me(t, b, u):
    cs = b[4]
    secs = int(max(0, t - BEAT["hook"][4][2][0]))
    off = t >= cs[1][0] + 0.15
    if not off:
        flick = t > cs[1][0] - 0.35 and int(t * 20) % 3 == 0
        return screen_macro(t, call_screen("dead" if flick else "talk", t, secs), tilt=0.6 * math.sin(t * 2)), 0.0, 1.0 + 0.05 * ss(u)
    e = t - cs[1][0] - 0.15
    sv = screen_macro(t, call_screen("dead", t), refl=min(0.5, e * 0.6))
    return add(sv, f'<rect width="1080" height="1920" fill="#fff" opacity="{max(0, .35 - e * 2):.2f}"/>'), 0.0, 1.05


def s_heard(t, b, u):
    sv = no_day(B.s08(t, u))
    fl = 0.18 + 0.05 * math.sin(t * 9) + 0.03 * math.sin(t * 23)
    over = NIGHT + f'<circle cx="300" cy="1760" r="460" fill="#ff8a3a" opacity="{fl:.2f}"/>' + L.sparks(300, 1700, 40, t)
    return add(sv, over), 0.0, 1.0 + 0.06 * ss(u)


def s_glass(t, b, u):
    return screen_macro(t, call_screen("dead", t), tilt=2.0 * math.sin(t * 0.7), refl=0.5, fire=1.0), 0.0, 1.0 + 0.06 * ss(u)


def s_fact(t, b, u):
    k = chunk_i(t, b); t1 = b[4][1][0]
    n = max(0, min(3, int((t - t1) / 0.28) + 1)) if k >= 1 else 0
    typed = "112"[:n]
    sv = screen_macro(t, call_screen("dial", t, typed=typed), glow="#3a3a5a")
    keys = {1: (70 + 75 * 3.13 * 0 + 75 * 3.13, 0), }
    # куда жмёт палец: «1», «1», «2», потом зелёная кнопка
    tgt = [(70 + 75 * 3.13, 270 * 3.13), (70 + 75 * 3.13, 270 * 3.13), (70 + 150 * 3.13, 270 * 3.13), (70 + 150 * 3.13, 520 * 3.13)]
    i = min(3, n) if k < 4 else 3
    x, y = tgt[i]
    ph = ((t - t1) / 0.28) % 1 if k >= 1 else 0.5
    press = 1.0 if ph < 0.35 else 0.0
    shade = '<defs><linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".5" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs><rect y="1180" width="1080" height="340" fill="url(#cbg)"/>'
    return add(sv, finger(x, y - 40, press) + shade), 0.0, 1.0 + 0.04 * ss(u)


def s_night(t, b, u):
    g = ss(eased(b, t, 2)) * (0.85 + 0.15 * math.sin(t * 11))
    return F.fire_svg(g, cap=False), 0.0, 1.0 + 0.05 * ss(u)


def s_flash(t, b, u):
    # три вспышки, пауза, три вспышки: по слову диктора
    k = chunk_i(t, b); cs = b[4]
    g = 0.15
    for kk in (0, 2):
        if k == kk:
            ph = (t - cs[kk][0]) / max(0.3, cs[kk][1] - cs[kk][0])
            g = 0.15 + 0.85 * (math.sin(min(1, ph) * 3 * math.pi) ** 2)
    return F.fire_svg(g, cap=False), 0.0, 1.08 + 0.04 * ss(u)


def boot_scene(t, b, u, pan=1.0, show_bottle=True):
    d = blur("b6", 14) + blur("fpb", 5) + lin("btl6", [(0, "#d8eaf8", .45), (1, "#a8c8e8", .65)], 0, 0, 1, 0)
    s = L.sand(0, cols=("#e8b88a", "#c08a6a", "#7a5060"))
    rnd = random.Random(6)
    s += "".join(f'<path d="M0 {y_} q270 {rnd.uniform(-14, 14):.0f} 540 0 t540 0" fill="none" stroke="#b0786a" stroke-width="3" opacity=".25"/>' for y_ in range(120, 1900, 46))
    s += "".join(f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(0, 1920):.0f}" r="{rnd.uniform(1, 3):.1f}" fill="{rnd.choice(["#f4d0a8", "#9a6a5a"])}" opacity=".55"/>' for _ in range(500))
    s += F.footprint(300, 1180, 1.5, -10, seed=1) + F.footprint(400, 1560, 1.5, -6, seed=2)
    s += F.footprint(770, 640, 1.6, 8, boot=True, seed=3) + F.footprint(660, 1250, 1.6, 3, boot=True, seed=4)
    if show_bottle:
        s += ('<g transform="translate(860 1640) rotate(-70)"><rect x="-70" y="-240" width="140" height="440" rx="40" fill="url(#btl6)"/>'
              '<rect x="-30" y="-300" width="60" height="70" rx="8" fill="#3a7ac0"/><rect x="-66" y="-30" width="132" height="210" rx="34" fill="#6a9ae0" opacity=".55"/>'
              '<rect x="-70" y="-120" width="140" height="70" fill="#e8e0d0" opacity=".7"/><path d="M-50 -220 L-50 160" stroke="#fff" stroke-width="12" opacity=".35" stroke-linecap="round"/></g>')
    # пена накатывает с края кадра и уходит
    w = 0.5 + 0.5 * math.sin(t * 0.9)
    s += f'<path d="M1080 0 L{1080 - 90 * w:.0f} 0 C{1040 - 120 * w:.0f} 500 {1060 - 80 * w:.0f} 1200 {1020 - 110 * w:.0f} 1920 L1080 1920 Z" fill="#fff6ea" opacity=".55"/>'
    dy = -384 * (1 - pan)   # камера едет вдоль следов по увеличенной картинке, края не открываются
    return svg(f'<g transform="translate(-108 {dy:.0f}) scale(1.2)">{s}</g>', d)


def s_day(t, b, u):
    k = chunk_i(t, b)
    if k < 2:   # утро: идёт вдоль берега, вид его глазами: камера шагает вперёд, покачивается, свои босые следы позади не видны, впереди мокрый песок
        w = eased(b, t, 0, 1); z = 6.0 - 4.5 * w; bob = 0.04 * abs(math.sin(t * 5.2))
        cam = B.PS.Cam(0.6 + 0.2 * w, 1.55 + bob, z, -0.18, -0.06, 760, 540, 980)
        B.T_ = t
        body, dd = B.scene_t(cam, palms=((-1.2, 0.5, 10, -1.6, 5),))
        return svg(f'<defs>{dd}</defs>' + body + '<rect width="1080" height="1920" fill="#ffd8a0" opacity=".10"/>'), 0.8 * math.sin(t * 2.6), 1.0
    pan = ss(eased(b, t, 2, 3))
    return boot_scene(t, b, u, pan, show_bottle=k >= 4), 0.0, 1.0


def s_someone(t, b, u):
    sv = B.s06b(t, u)
    return add(sv, '<rect width="1080" height="1920" fill="#000" opacity=".12"/>'), 0.0, 1.0 + 0.08 * ss(u)


def s_end(t, b, u):
    sv = B.s06a(t, u)
    k = chunk_i(t, b)
    g = 0.6 + 0.4 * math.sin(t * 5)
    over = (f'<defs><radialGradient id="fg7"><stop offset="0" stop-color="#ffb060" stop-opacity=".6"/><stop offset=".35" stop-color="#ff7a2a" stop-opacity=".22"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="760" cy="980" r="{200 * g:.0f}" fill="url(#fg7)"/><circle cx="760" cy="980" r="7" fill="#ffd8a0" opacity=".95"/>')
    return add(sv, over), 0.0, 1.0 + 0.06 * ss(u)


SCENES = dict(hook=s_hook, call=s_call, me=s_me, heard=s_heard, glass=s_glass, fact=s_fact, night=s_night, flash=s_flash, day=s_day, someone=s_someone, end=s_end)


def overlays_for(t, b):
    name = b[0]; cs = b[4]; ov = ""
    if name == "end" and t > cs[-1][0]:
        sc, op = P.pop(t, cs[-1][0]); pulse = 1 + 0.04 * math.sin(t * 6)
        ov += (f'<g opacity="{op:.2f}" transform="translate(540 1080) scale({sc * pulse:.3f})"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57"/>'
               f'<text x="-180" y="28" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
               f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a"/><text x="180" y="28" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')
    return ov


WHIP_AT = [BEAT[n][1] for n in ("heard", "fact", "day", "someone")]
DIP = [(BEAT["night"][1], 0.4), (BEAT["end"][1], 0.4)]


def CUT_FX(sv, t):
    a, dirn = 0.0, 1
    for w in WHIP_AT:
        d = t - w
        if -0.12 < d < 0.12:
            a = 1 - abs(d) / 0.12; dirn = -1 if d < 0 else 1
    if a > 0:
        sv = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><filter id="wb" x="-30%" y="-5%" width="160%" height="110%">'
              f'<feGaussianBlur stdDeviation="{60 * a:.0f} 0" edgeMode="duplicate"/></filter></defs><rect width="1080" height="1920" fill="#111"/><g filter="url(#wb)" transform="translate({540 - dirn * 220 * a:.0f} 960) scale({1 + 0.4 * a:.3f}) translate(-540 -960)">{sv}</g></svg>')
    over = ""
    for c0, dur in DIP:
        d = abs(t - c0)
        if d < dur:
            over += f'<rect width="1080" height="1920" fill="#000" opacity="{1 - d / dur:.2f}"/>'
    if over:
        i = sv.rfind("</svg>"); sv = sv[:i] + over + sv[i:]
    return sv


def SFX():
    T = P.TOTAL; B_ = BEAT; ev = []
    ev.append((0.0, "waves", 0.12, B_["night"][1]))
    ev.append((B_["night"][1], "waves", 0.08, B_["day"][1] - B_["night"][1]))
    ev.append((B_["night"][1], "insects", 0.08, B_["day"][1] - B_["night"][1]))
    ev.append((B_["day"][1], "waves", 0.16, B_["end"][1] - B_["day"][1]))
    for nm in ("day", "someone"):
        b = B_[nm]; t_ = b[1] + 1.0
        while t_ < b[2] - 0.8:
            ev.append((t_, "gull", 0.1)); t_ += 3.3
    b = B_["someone"]; ev.append((b[1] + 0.2, "parrot", 0.2)); ev.append((b[1] + 1.2, "tropic_bird", 0.2))
    a6, b6 = B_["end"][1], T
    ev.append((a6, "insects", 0.16, b6 - a6)); ev.append((a6, "frogs", 0.4, b6 - a6))
    ev.append((B_["end"][4][3][0], "jaguar", 0.3))
    cs = B_["hook"][4]
    ev += [(cs[0][0] + 0.3 + i * 1.1, "ping", 0.08) for i in range(2)]          # гудки
    cs = B_["call"][4]
    ev += [(cs[0][0], "ping", 0.12), (cs[1][0], "ping", 0.12)]
    cs = B_["me"][4]; ev.append((cs[1][0] + 0.1, "thud", 0.25))                   # экран гаснет
    b = B_["heard"]; t_ = b[1]
    while t_ < B_["fact"][1]:
        ev.append((t_, "heart", 0.25)); t_ += 0.95
    cs = B_["fact"][4]; ev += [(cs[1][0] + i * 0.28, "tick", 0.15) for i in range(3)]
    cs = B_["flash"][4]
    for kk in (0, 2):
        ev += [(cs[kk][0] + i * (cs[kk][1] - cs[kk][0]) / 3, "whoosh", 0.08) for i in range(3)]
    cs = B_["day"][4]; ev.append((cs[3][0], "boom", 0.18))
    cs = B_["someone"][4]; ev.append((cs[1][0], "boom", 0.22))
    ev.append((B_["end"][4][-1][0], "boom", 0.22))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
