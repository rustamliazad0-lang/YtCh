#!/usr/bin/env python3
"""Остров 3 «Ночь в джунглях»: сцены. Каждая f(t, b, u) -> (svg, крен, зум). Рисунки из o3_frames.py, движение здесь:
факел качается в руке на ходу, огонь дрожит, глаза загораются и моргают, камера идёт сквозь листья, панорама по надписи."""
import math, random
import o3core as P
import o3_frames as F
import ref_lib as L
import ref_style as R
from ref_style import svg, lin, rad, blur
from o3core import BEAT, chunk_i, ss

# кадры из o3_frames без подписей: перехватываем save, глушим caption/hud
_CAP = {}
F.caption = lambda *a, **k: ""
F.hud = lambda *a, **k: ""
F.save = lambda name, s: _CAP.__setitem__(name, s)
for f in (F.f2_torch, F.f3_eyes, F.f5_ridge, F.f7_message):
    f()
_BG = {}


def bgc(k, fn):
    if k not in _BG:
        _BG[k] = fn()
    return _BG[k]


def add(sv, over):
    i = sv.rfind("</svg>"); return sv[:i] + over + sv[i:]


def eased(b, t, k0, k1=None):
    cs = b[4]; k1 = k0 if k1 is None else k1; t0 = cs[min(k0, len(cs) - 1)][0]; t1 = cs[min(k1, len(cs) - 1)][1]
    return max(0.0, min(1.0, (t - t0) / max(0.01, t1 - t0)))


def shift(sv, dx=0.0, dy=0.0, sc=1.0, cx=540, cy=960):
    """Камера внутри кадра: сдвиг и масштаб вокруг точки (края закрыты запасом масштаба)."""
    i = sv.find(">", sv.find("<svg")) + 1; j = sv.rfind("</svg>")
    return sv[:i] + f'<g transform="translate({cx + dx:.1f} {cy + dy:.1f}) scale({sc:.4f}) translate({-cx} {-cy})">' + sv[i:j] + "</g>" + sv[j:]


def blink_eyes(t, n, seed, show=1.0, avoid=(540, 900, 380)):
    r = random.Random(seed); o = ""
    for k in range(n):
        x, y = r.uniform(30, 1050), r.uniform(150, 1500)
        if math.hypot(x - avoid[0], y - avoid[1]) < avoid[2]:
            continue
        if r.random() > show:
            continue
        ph = (t * r.uniform(.2, .5) + r.random()) % 1
        h = 0.15 if ph < 0.05 else 1.0          # моргают
        sz = r.uniform(4, 9); gap = sz * 2.6
        col = r.choice(["#e8ff9a", "#ffe08a", "#b8ffd0"])
        for dx in (-gap / 2, gap / 2):
            o += f'<ellipse cx="{x + dx:.0f}" cy="{y:.0f}" rx="{sz:.1f}" ry="{sz * h:.1f}" fill="{col}" opacity=".9"/><circle cx="{x + dx:.0f}" cy="{y:.0f}" r="{sz * 2.6:.0f}" fill="{col}" opacity=".08"/>'
    return o


def leaves_fg(t, v=1.0, seed=3):
    """Крупные размытые листья у самой камеры: проплывают мимо, дают глубину."""
    r = random.Random(seed); o = '<defs><filter id="lfb"><feGaussianBlur stdDeviation="9"/></filter></defs><g filter="url(#lfb)">'
    for k in range(5):
        side = -1 if k % 2 == 0 else 1
        base = r.uniform(0, 1); ph = (base + t * v * .18) % 1
        x = 540 + side * (620 + 900 * ph ** 2); y = r.uniform(300, 1700) + (ph - .5) * 400
        sz = 300 + 900 * ph
        o += L.big_leaf(x, y, sz, r.uniform(0, 360), col=("#14281c", "#0a160e"))
    return o + "</g>"


def torch_walk(t, x, y, flame=1.0, s=1.0):
    bob = 18 * abs(math.sin(t * 4.2)); sway = 14 * math.sin(t * 2.1)
    return F.torch_hand(x + sway, y + bob, s, flame=flame * (0.92 + 0.08 * math.sin(t * 17)), t=t)


# ---------- сцены ----------
def s_hook(t, b, u):
    sv = bgc("jn1", lambda: F.jungle_night(590, 700, 760))
    sv = add(sv, blink_eyes(t, 30, 5, avoid=(590, 700, 420)) + torch_walk(t, 560, 900) + leaves_fg(t, 1.2))
    return shift(sv, 20 * math.sin(t * .7), 0, 1.06 + .12 * ss(u)), 1.2 * math.sin(t * 2.1), 1.0


def torch_make(t, wrap=1.0, resin=0.0, fire=0.0):
    """Крупно: факел делают руками. Жердь с корой, пучок кокосового волокна, обмотка лианой, смола из половинки кокоса, огонь."""
    r = random.Random(4)
    d = (rad("tm_g", [(0, "#ff9a4a", .5), (.5, "#a2401a", .18), (1, "#120a10", 0)]) + blur("tm_b", 12) + blur("tm_b2", 4)
         + lin("tm_bark", [(0, "#4a2e1c"), (.45, "#7a5232"), (.6, "#8a6040"), (1, "#3a2414")], 0, 0, 1, 0)
         + rad("tm_res", [(0, "#ffd27a", .95), (.5, "#d8862a", .9), (1, "#7a3a10", .9)]))
    s = '<rect width="1080" height="1920" fill="#120c12"/><circle cx="260" cy="1620" r="1100" fill="url(#tm_g)"/>'
    s += L.sand(1380, cols=("#5a3a34", "#3a2428", "#1a1016"))
    # костёр в глубине слева: поленья, угли, языки огня в размытии
    s += '<g filter="url(#tm_b2)">' + "".join(f'<path d="M{120 + k * 30} {1560 - k * 8} L{380 - k * 20} {1500 + k * 10}" stroke="#2a1a12" stroke-width="26" stroke-linecap="round"/>' for k in range(3))
    s += "".join(f'<circle cx="{170 + r.uniform(0, 200):.0f}" cy="{1530 + r.uniform(-10, 20):.0f}" r="{r.uniform(4, 10):.0f}" fill="#ff7a2a" opacity="{.5 + .4 * math.sin(t * 5 + k):.2f}"/>' for k in range(16))
    for k, (dx, h, col) in enumerate(((0, 230, "#ff5a1a"), (-40, 170, "#ff8a2a"), (40, 180, "#ff8a2a"), (0, 120, "#ffd25a"))):
        hh = h * (1 + .1 * math.sin(t * 11 + k * 2))
        s += f'<path d="M{200 + dx} 1530 C{190 + dx} {1530 - hh * .5:.0f} {250 + dx} {1530 - hh * .8:.0f} {260 + dx} {1530 - hh:.0f} C{270 + dx} {1530 - hh * .7:.0f} {330 + dx} {1530 - hh * .45:.0f} {320 + dx} 1530 Z" fill="{col}" opacity=".9"/>'
    s += '</g>' + L.sparks(260, 1440, 26, t)
    # половинка кокоса со смолой справа внизу
    s += ('<g transform="translate(330 1760) scale(.85)"><ellipse rx="190" ry="96" fill="#3a2214"/><path d="M-190 0 C-180 110 180 110 190 0" fill="#5a3820"/>'
          + "".join(f'<path d="M{-170 + k * 24} {20 + abs(k - 7) * 3} q6 30 0 60" stroke="#2a180e" stroke-width="3" opacity=".6" fill="none"/>' for k in range(15))
          + '<ellipse cy="-8" rx="160" ry="70" fill="#f0e2c8"/><ellipse cy="-4" rx="140" ry="58" fill="url(#tm_res)"/>'
          '<path d="M-90 -30 q60 -20 120 0" stroke="#fff4c8" stroke-width="8" fill="none" opacity=".7" stroke-linecap="round"/></g>')
    # жердь по диагонали: кора, сучки, светлая сторона к огню
    s += '<g transform="translate(790 1540) rotate(-18)">'
    s += '<rect x="-30" y="-920" width="60" height="1300" rx="24" fill="url(#tm_bark)"/>'
    s += "".join(f'<path d="M{r.uniform(-24, 20):.0f} {-860 + k * 70} q{r.uniform(-6, 6):.0f} 30 {r.uniform(-4, 4):.0f} 60" stroke="#2a180e" stroke-width="3" opacity=".55" fill="none"/>' for k in range(16))
    s += '<ellipse cx="12" cy="-520" rx="12" ry="18" fill="#3a2414"/><ellipse cx="12" cy="-520" rx="6" ry="9" fill="#5a3a22"/>'
    # пучок волокна на конце: сотни волосков трёх оттенков, наматывается по мере wrap
    top = -900; bh = 320 * (0.35 + 0.65 * wrap)
    s += f'<ellipse cx="0" cy="{top + bh * .4:.0f}" rx="{86 * (0.5 + .5 * wrap):.0f}" ry="{bh * .62:.0f}" fill="#6a4426"/>'
    for k in range(int(160 * (0.3 + 0.7 * wrap))):
        y0 = top - 20 + r.uniform(0, bh); w = 80 * (0.5 + .5 * wrap) * math.sin(math.pi * min(1, max(0, (y0 - top + 20) / bh)))
        x0 = r.uniform(-w, w); col = r.choice(["#8a5a32", "#a8743e", "#6a4224", "#c08a50", "#5a361c"])
        s += f'<path d="M{x0:.0f} {y0:.0f} q{r.uniform(-30, 30):.0f} {r.uniform(-16, 16):.0f} {r.uniform(-50, 50):.0f} {r.uniform(-30, 30):.0f}" stroke="{col}" stroke-width="{r.uniform(1.5, 3.5):.1f}" fill="none" opacity=".9"/>'
    for k in range(18):   # волоски торчат наружу
        a_ = r.uniform(0, 2 * math.pi)
        s += f'<path d="M{70 * math.cos(a_) * wrap:.0f} {top + bh * .4 + bh * .55 * math.sin(a_):.0f} q{r.uniform(-20, 20):.0f} {r.uniform(-20, 20):.0f} {50 * math.cos(a_):.0f} {40 * math.sin(a_):.0f}" stroke="#b07a44" stroke-width="2" fill="none"/>'
    # обмотка лианой
    for k in range(int(4 * wrap) + 1):
        yy = top + 40 + k * bh / 5
        s += f'<path d="M-84 {yy:.0f} C-40 {yy + 24:.0f} 40 {yy + 24:.0f} 84 {yy - 6:.0f}" stroke="#3a5a2a" stroke-width="12" fill="none"/><path d="M-80 {yy - 3:.0f} C-40 {yy + 18:.0f} 40 {yy + 18:.0f} 80 {yy - 9:.0f}" stroke="#6a8a46" stroke-width="4" fill="none"/>'
    # смола: блестящие пятна и капли
    if resin > 0:
        for k in range(int(9 * resin)):
            yy = top + r.uniform(20, bh * .9); xx = r.uniform(-60, 60); rr = r.uniform(14, 30)
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rr:.0f}" ry="{rr * .7:.0f}" fill="#c87a20" opacity=".85"/><ellipse cx="{xx - rr * .3:.0f}" cy="{yy - rr * .25:.0f}" rx="{rr * .3:.0f}" ry="{rr * .18:.0f}" fill="#fff0b0" opacity=".85"/>'
        drip = 40 + 60 * ((t * .8) % 1)
        s += f'<path d="M30 {top + bh:.0f} q-6 {drip * .5:.0f} 0 {drip:.0f}" stroke="#d88a2a" stroke-width="10" stroke-linecap="round" fill="none" opacity="{resin:.2f}"/>'
    # огонь на пучке
    if fire > 0:
        s += f'<defs><radialGradient id="tm_fg"><stop offset="0" stop-color="#ffb050" stop-opacity=".45"/><stop offset=".4" stop-color="#ff8a2a" stop-opacity=".16"/><stop offset="1" stop-color="#ff8a2a" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="{top:.0f}" r="{560 * fire:.0f}" fill="url(#tm_fg)"/>'
        for k, (dx, h, col, op) in enumerate(((0, 420, "#ff5a1a", .85), (-46, 300, "#ff8a2a", .9), (46, 320, "#ff8a2a", .9), (0, 230, "#ffd25a", 1), (0, 120, "#fff4c0", 1))):
            hh = h * fire * (1 + .1 * math.sin(t * 13 + k * 1.7))
            s += f'<path d="M{dx - 80} {top + 60} C{dx - 96} {top - hh * .5:.0f} {dx - 14} {top - hh * .8:.0f} {dx} {top - hh:.0f} C{dx + 18} {top - hh * .7:.0f} {dx + 96} {top - hh * .45:.0f} {dx + 80} {top + 60} Q{dx} {top + 150} {dx - 80} {top + 60} Z" fill="{col}" opacity="{op}" transform="rotate(18 0 {top})" filter="url(#tm_b2)"/>'
    s += '</g>'
    # рука держит жердь снизу
    under, over = R.hand(800, 1560, 1.2, -18)
    s += under + over
    if fire > 0:
        s += L.sparks(520, 560, int(30 * fire), t, seed=9)
    return svg(s, d)


def s_torch(t, b, u):
    k = chunk_i(t, b)
    wrap = ss(eased(b, t, 0, 1)) * .7 + .3
    resin = ss(eased(b, t, 2, 2)) if k >= 2 else 0.0
    fire = ss(min(1, (t - b[4][3][0]) / 0.8)) if k >= 3 else 0.0
    sv = torch_make(t, wrap, resin if k < 3 else 1.0, fire)
    return shift(sv, 0, -40 * ss(u), 1.04 + .06 * ss(u)), 0.0, 1.0


def _old_s_torch(t, b, u):
    sv = _CAP["o3_02_torch"]
    fl = 0.5 + 0.12 * math.sin(t * 9) + 0.06 * math.sin(t * 23)
    over = f'<circle cx="540" cy="1430" r="{380 * fl:.0f}" fill="#ff9a4a" opacity=".16"/>' + L.sparks(540, 1440, 40, t)
    k = eased(b, t, 0, 2)    # камера сначала на костре, потом поднимается к факелу
    return shift(add(sv, over), 0, 260 * (1 - ss(k)) - 60, 1.25 - .15 * ss(k)), 0.0, 1.0


def s_eyes(t, b, u):
    sv = bgc("jn3", lambda: F.jungle_night(540, 900, 520, n_eyes=0))
    show = 0.15 + 0.85 * ss(eased(b, t, 1, 3))
    sv = add(sv, blink_eyes(t, 70, 9, show, (540, 900, 330)) + torch_walk(t * .5, 520, 1050, 1.0, .95))
    ang = 30 * math.sin(t * .5)   # оглядывается: камера ведёт по кругу
    return shift(sv, ang * 3, 0, 1.12), 0.8 * math.sin(t * .5), 1.0


def s_why(t, b, u):
    sv = _CAP["o3_03_eyes"]
    k = chunk_i(t, b)
    if k >= 5:      # «чем больше глаз»: вокруг схемы загораются десятки глаз
        sv = add(sv, blink_eyes(t, 60, 21, ss(eased(b, t, 5, 8)), (640, 760, 360)))
    pulse = 0.5 + 0.5 * math.sin(t * 6)
    sv = add(sv, f'<circle cx="920" cy="730" r="{30 + 14 * pulse:.0f}" fill="#9affc8" opacity="{.25 + .2 * pulse:.2f}"/>')
    return shift(sv, -60 + 60 * ss(u), 0, 1.0 + .08 * ss(u)), 0.0, 1.0


def s_dark(t, b, u):
    cs = b[4]; k = chunk_i(t, b)
    sv = bgc("jn4", lambda: F.jungle_night(470, 820, 420, seed_eyes=9, n_eyes=24))
    # гаснет на «гаснет», вспыхивает снова на «зажигаю»
    if k < 1:
        fl = 1.0
    elif k < 2:
        fl = max(0.18, 1 - (t - cs[1][0]) * 2.5)
    else:
        e = t - cs[2][0]; fl = 0.18 + 0.82 * ss(min(1, e / 1.2))
    dark = f'<rect width="1080" height="1920" fill="#000" opacity="{.55 * (1 - fl):.2f}"/>'
    smoke = ""
    if fl < .9:
        smoke = '<defs><filter id="smk"><feGaussianBlur stdDeviation="14"/></filter></defs><g filter="url(#smk)">' + "".join(
            f'<circle cx="{450 + 40 * math.sin(q + t)}" cy="{860 - q * 60 - 30 * t % 60}" r="{30 + q * 8}" fill="#6a6a70" opacity="{(.35 - q * .03) * (1 - fl):.2f}"/>' for q in range(9)) + '</g>'
    sv = add(sv, dark + blink_eyes(t, 26, 13, 1.0 - .5 * fl, (470, 820, 300)) + smoke + torch_walk(t * .6, 420, 1000, fl, .9) + leaves_fg(t, .6, 8))
    return shift(sv, 0, -40 * ss(u), 1.08), 0.6 * math.sin(t * 3), 1.0


def s_ridge(t, b, u):
    sv = _CAP["o3_05_ridge"]
    g = 0.85 + 0.15 * math.sin(t * 8)
    sv = add(sv, f'<circle cx="640" cy="905" r="{60 * g:.0f}" fill="#ffb060" opacity=".25"/>')
    k = eased(b, t, 0, 2)    # выход на гребень: камера поднимается из-под крон и открывает долину
    return shift(sv, 0, -380 * (1 - ss(k)), 1.2 - .1 * ss(u), 640, 905), 0.0, 1.0


def s_camp(t, b, u):
    s, d = F.camp_body(t)
    sv = svg(s, d)
    return shift(sv, 120 - 240 * ss(u), 0, 1.15), 0.0, 1.0


def s_pot(t, b, u):
    s, d = F.camp_body(t)
    bub = "".join(f'<circle cx="{480 + (q * 37) % 80:.0f}" cy="{1258 - 6 * abs(math.sin(t * 6 + q)):.0f}" r="{3 + q % 3}" fill="#e8f4ff" opacity=".8"/>' for q in range(8))
    sv = svg(s + bub, d)
    return shift(sv, 0, 60 * ss(u), 1.7 + .2 * ss(u), 520, 1270), 0.0, 1.0


def s_msg(t, b, u):
    sv = _CAP["o3_07_message"]
    k = eased(b, t, 0, 2)    # камера ведёт по буквам, потом вниз по следам к воде
    return shift(sv, 0, 150 - 300 * ss(k), 1.06, 540, 960), 0.0, 1.0


def s_end(t, b, u):
    s, d = F.camp_body(t, hero=True)
    return shift(svg(s, d), 0, 0, 1.0 + .08 * ss(u)), 0.0, 1.0


SCENES = dict(hook=s_hook, torch=s_torch, eyes=s_eyes, why=s_why, dark=s_dark, ridge=s_ridge, camp=s_camp, pot=s_pot, msg=s_msg, end=s_end)


def overlays_for(t, b):
    name = b[0]; cs = b[4]; ov = ""
    if name == "end" and t > cs[1][0]:
        sc, op = P.pop(t, cs[1][0]); pulse = 1 + 0.04 * math.sin(t * 6)
        ov += (f'<g opacity="{op:.2f}" transform="translate(540 1080) scale({sc * pulse:.3f})"><rect x="-330" y="-70" width="300" height="140" rx="30" fill="#2e8b57"/>'
               f'<text x="-180" y="28" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="80" fill="#fff">ДА</text>'
               f'<rect x="30" y="-70" width="300" height="140" rx="30" fill="#e8443a"/><text x="180" y="28" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="80" fill="#fff">НЕТ</text></g>')
    return ov


WHIP_AT = [BEAT[n][1] for n in ("torch", "why", "ridge", "pot")]
DIP = [(BEAT["camp"][1], 0.4), (BEAT["msg"][1], 0.35), (BEAT["end"][1], 0.4)]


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
    """Тихо и по-настоящему: ровный ночной стрекот, мягкие шаги по листве в джунглях, ветер на гребне, ручей и прибой у лагеря."""
    T = P.TOTAL; B_ = BEAT; ev = []
    ev.append((0.0, "insects", 0.07, T))
    for nm in ("hook", "eyes", "dark"):
        b = B_[nm]; t_ = b[1] + 0.4
        while t_ < b[2]:
            ev.append((t_, "step_gravel", 0.05)); t_ += 0.62
    ev.append((B_["ridge"][1], "wind", 0.08, B_["camp"][1] - B_["ridge"][1]))
    ev.append((B_["camp"][1], "waves", 0.05, T - B_["camp"][1]))
    return ev
