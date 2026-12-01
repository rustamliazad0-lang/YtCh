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


def phone_scene(t, scr, tremble=0.0, y=860, glow="#6a5aa0"):
    s, d = phone_bg(t, glow)
    s += L.hand_phone(520, y, 1.2, -4 + 1.5 * math.sin(t * 0.9), scr, dirt=.9, torn=True, tremble=tremble)
    return svg(s, d)


# ---------- сцены ----------
def s_hook(t, b, u):
    k = chunk_i(t, b)
    scr = call_screen("ring" if k < 2 else "talk", t, int(max(0, t - b[4][2][0])))
    return phone_scene(t, scr, tremble=2.5 * math.sin(t * 23)), 0.0, 1.0 + 0.05 * ss(u)


def s_call(t, b, u):
    secs = int(max(0, t - BEAT["hook"][4][2][0]))
    return phone_scene(t, call_screen("talk", t, secs), tremble=2 * math.sin(t * 19)), 0.6 * math.sin(t * 1.4), 1.05 + 0.06 * ss(u)


def s_me(t, b, u):
    k = chunk_i(t, b); cs = b[4]
    off = t >= cs[1][0] + 0.15
    if not off:
        secs = int(max(0, t - BEAT["hook"][4][2][0]))
        flick = t > cs[1][0] - 0.3 and int(t * 20) % 3 == 0
        sv = phone_scene(t, call_screen("dead" if flick else "talk", t, secs), tremble=3 * math.sin(t * 23))
    else:
        sv = phone_scene(t, call_screen("dead", t), glow="#2a2440")
    return sv, 0.0, 1.11 + 0.04 * ss(u)


def s_heard(t, b, u):
    sv = no_day(B.s08(0.0, 0.0))
    fl = 0.18 + 0.05 * math.sin(t * 9) + 0.03 * math.sin(t * 23)
    over = NIGHT + f'<circle cx="300" cy="1760" r="460" fill="#ff8a3a" opacity="{fl:.2f}"/>' + L.sparks(300, 1700, 40, t)
    return add(sv, over), 0.0, 1.0 + 0.06 * ss(u)


def s_glass(t, b, u):
    sv = phone_scene(t, call_screen("dead", t), y=900, glow="#2a2440")
    return sv, 1.2 * math.sin(t * 0.8), 1.0 + 0.05 * ss(u)


def s_fact(t, b, u):
    k = chunk_i(t, b)
    typed = "112"[:max(0, min(3, int((t - b[4][1][0]) / 0.28) + 1))] if k >= 1 else ""
    return phone_scene(t, call_screen("dial", t, typed=typed), glow="#3a3a5a"), 0.0, 1.0 + 0.04 * ss(u)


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
