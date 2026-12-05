#!/usr/bin/env python3
"""Остров 3 «Ночь в джунглях»: сцены. Каждая f(t, b, u) -> (svg, крен, зум). Рисунки из o3_frames.py, движение здесь:
факел качается в руке на ходу, огонь дрожит, глаза загораются и моргают, камера идёт сквозь листья, панорама по надписи."""
import math, random
import o3core as P
import o3_frames as F
import ref_lib as L
import ref_style as R
from ref_style import svg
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


def s_torch(t, b, u):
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
    T = P.TOTAL; B_ = BEAT; ev = []
    ev.append((0.0, "insects", 0.14, T)); ev.append((0.0, "frogs", 0.3, B_["ridge"][1]))
    for nm in ("hook", "eyes", "dark"):
        b = B_[nm]; t_ = b[1] + 0.3
        while t_ < b[2]:
            ev.append((t_, "step_gravel", 0.12)); t_ += 0.48
    ev.append((B_["eyes"][1] + 0.8, "rustle", 0.3)); ev.append((B_["eyes"][1] + 2.4, "growl", 0.12))
    cs = B_["dark"][4]; ev.append((cs[1][0], "whoosh", 0.25)); ev.append((cs[2][0] + 0.3, "whoosh", 0.18))
    b = B_["dark"]; t_ = cs[1][0]
    while t_ < b[2]:
        ev.append((t_, "heart", 0.22)); t_ += 0.8
    ev.append((B_["ridge"][1], "wind", 0.12, B_["camp"][1] - B_["ridge"][1]))
    ev.append((B_["camp"][1], "waves", 0.06, T - B_["camp"][1]))
    ev.append((B_["pot"][1], "slosh", 0.15))
    cs = B_["msg"][4]; ev.append((cs[2][0], "boom", 0.25))
    ev.append((B_["end"][4][-1][0], "boom", 0.22))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
