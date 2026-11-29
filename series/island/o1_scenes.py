#!/usr/bin/env python3
"""Остров 1: сцены для сборки. Каждая f(t, b, u) -> (svg, крен, зум)."""
import math, os, base64, random
import o1core as P
import o1_scenes_base as B
from ref_style import svg, lin, rad, blur
import ref_lib as L
from o1core import BEAT, chunk_i, ss

HERE = os.path.dirname(os.path.abspath(__file__))
_WIDE = None


def wide_png():
    global _WIDE
    if _WIDE is None:
        p = os.path.join(HERE, "out", "v3_00_ostrov.png")
        _WIDE = "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
    return _WIDE


def s00(t, b, u, zoom0=1.0, zoom1=1.18, cy=1120):
    """Общий план острова: медленный наезд на остров, облака плывут, дым колышется, чайки летят."""
    z = zoom0 + (zoom1 - zoom0) * ss(u)
    body = f'<g transform="translate(540 {cy}) scale({z:.4f}) translate(-540 {-cy})"><image href="{wide_png()}" x="0" y="0" width="1080" height="1920"/></g>'
    rnd = random.Random(5)
    for k in range(6):  # чайки летят
        x = (rnd.uniform(0, 1080) + t * rnd.uniform(30, 60)) % 1200 - 60; y = rnd.uniform(560, 900) + 10 * math.sin(t * 2 + k); w = rnd.uniform(9, 15); fl = 4 * math.sin(t * 8 + k)
        body += f'<path d="M{x - w:.0f} {y:.0f} q{w / 2:.0f} {-w / 2 + fl:.0f} {w:.0f} 0 q{w / 2:.0f} {-w / 2 + fl:.0f} {w:.0f} 0" fill="none" stroke="#2a2440" stroke-width="2.4" opacity=".75"/>'
    return svg(body), 0.0, 1.0


def wrap_static(fn, zoom=(1.0, 1.08), roll=(0.0, 0.0), pan=(0, 0)):
    def f(t, b, u):
        z = zoom[0] + (zoom[1] - zoom[0]) * ss(u); r = roll[0] + (roll[1] - roll[0]) * ss(u)
        sv = fn(t, u)
        if pan != (0, 0):
            sv = svg(f'<g transform="translate({pan[0] * u:.1f} {pan[1] * u:.1f})">{sv}</g>')
        return sv, r, z
    return f


def s03(t, b, u):
    sv, r, z = wrap_static(B.s03, (1.0, 1.1), (0, 4))(t, b, u)
    k = chunk_i(t, b)
    if k == 1:  # «Удар»: вспышка и тряска
        e = max(0.0, 1 - (t - b[4][1][0]) / 0.5)
        sv = sv.replace("</svg>", f'<rect width="1080" height="1920" fill="#fff" opacity="{e:.2f}"/></svg>')
        r += 4 * math.sin(t * 50) * e
    return sv, r, z


def s04(t, b, u):
    sv, r, z = wrap_static(B.s04, (1.08, 1.0))(t, b, u)
    e = max(0.0, 1 - (t - b[1]) / 1.4)  # из темноты, как будто открывает глаза
    return sv.replace("</svg>", f'<rect width="1080" height="1920" fill="#000" opacity="{e:.2f}"/></svg>'), r, z


SCENES = dict(
    s01=wrap_static(B.s01, (1.0, 1.06)), s02=wrap_static(B.s02, (1.0, 1.08), (-1, 1.5)), s03=s03, s04=s04,
    s00=s00, s05=wrap_static(B.s05, (1.0, 1.1)), s05b=wrap_static(B.s05, (1.1, 1.18)),
    s06=wrap_static(B.s06, (1.0, 1.06)), s06a=wrap_static(B.s06a, (1.0, 1.1)), s06b=wrap_static(B.s06b, (1.0, 1.08), pan=(-30, 0)),
    s07=wrap_static(B.s07, (1.0, 1.05)), s00b=lambda t, b, u: s00(t, b, u, 1.18, 1.02),
    s08=wrap_static(B.s08, (1.0, 1.08)), s09=wrap_static(B.s09, (1.0, 1.1)), s09b=wrap_static(B.s09, (1.1, 1.2)), end=wrap_static(B.s09, (1.2, 1.26)),
)


def overlays_for(t, b):
    name = b[0]; cs = b[4]; ov = ""
    if name == "end" and t > cs[1][0]:
        sc, op = P.pop(t, cs[1][0])
        ov += (f'<g opacity="{op:.2f}" transform="translate(540 420) scale({sc:.3f})"><rect x="-450" y="-120" width="900" height="240" rx="36" fill="#0e0f1e" opacity=".85"/>'
               f'<text x="0" y="-10" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="66" fill="#ffd28a">ПОЗВОНИТЬ</text>'
               f'<text x="0" y="70" text-anchor="middle" font-family="{P.FONT}" font-weight="900" font-size="54" fill="#ffffff">или ПОСЛУШАТЬ?</text></g>')
    return ov


WHIP_AT = [BEAT[n][1] for n in ("s02", "s04", "s05", "s06", "s06a", "s07", "s08")]
FLASH_AT = []
DIP = [(BEAT["s03"][2], 0.4)]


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
    ev.append((0.0, "wind", 0.05, B_["s02"][1]))
    ev.append((B_["s02"][1], "hum", 0.07, B_["s03"][1] - B_["s02"][1], 90))   # гул салона
    ev.append((B_["s03"][4][1][0], "boom", 0.6))
    ev.append((B_["s04"][1], "wind", 0.08, B_["s06a"][1] - B_["s04"][1]))
    ev.append((B_["s06a"][1], "hum", 0.03, B_["s06b"][1] - B_["s06a"][1], 40))
    ev.append((B_["s06b"][1], "wind", 0.06, B_["s07"][1] - B_["s06b"][1]))
    b = B_["s07"]; ev += [(b[1] + 0.4 + i * 1.1, "drip", 0.14) for i in range(int((b[2] - b[1]) / 1.1))]
    ev.append((B_["s00b"][1], "wind", 0.08, T - B_["s00b"][1]))
    for nm in ("s09", "s09b"):
        b = B_[nm]; t_ = b[1] + .3
        while t_ < b[2]:
            ev.append((t_, "heart", 0.3)); t_ += 0.9
    ev.append((B_["s09b"][4][-1][0], "ping", 0.25))
    ev += [(w - 0.14, "whoosh", 0.1) for w in WHIP_AT]
    return ev
