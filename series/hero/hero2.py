#!/usr/bin/env python3
"""Герой новых историй (похож на владельца канала): плоский 2D в два тона, стиль «Поля».
hero_full(x, y, h) — в полный рост; hero_head(x, y, s, face) — голова. Свет слева, тень справа с резкой границей."""
import math, random

SKIN, SKIN_D, SKIN_L = "#e2b48e", "#b98466", "#f0caa6"
HAIR, HAIR_D, HAIR_L = "#2e1e18", "#170f0c", "#6e4e3c"
TEE, TEE_D = "#8a9a84", "#66745f"        # шалфейная футболка
PANTS, PANTS_D = "#3e4248", "#2a2d32"     # тёмно-серые брюки
LIP, LIP_D = "#c88878", "#9a6258"
EYE = "#3a2418"
_n = [0]


def uid(p):
    _n[0] += 1; return f"{p}{_n[0]}"


def two_tone(path, light, dark, cid):
    return f'<path d="{path}" fill="{light}"/><path d="{path}" fill="{dark}" clip-path="url(#{cid})"/>'


def hair_mass(cx, top, w, seed=4):
    """Волнистые (не кудрявые) тёмно-каштановые волосы средней длины: объём сверху, пробор слева, длинная чёлка
    волной падает набок на лоб до бровей, по бокам пряди закрывают уши наполовину, сзади до шеи."""
    r = random.Random(seed); o = ""
    # затылок и бока (за лицом)
    o += (f'<path d="M{cx - w * 1.08:.0f} {top + 210} C{cx - w * 1.32:.0f} {top + 100} {cx - w * 1.05:.0f} {top - 40} {cx - w * .2:.0f} {top - 42} '
          f'C{cx + w * .7:.0f} {top - 56} {cx + w * 1.38:.0f} {top + 40} {cx + w * 1.12:.0f} {top + 215} '
          f'C{cx + w * .95:.0f} {top + 180} {cx + w * .9:.0f} {top + 140} {cx + w * .8:.0f} {top + 120} L{cx - w * .8:.0f} {top + 120} '
          f'C{cx - w * .95:.0f} {top + 150} {cx - w * 1.0:.0f} {top + 180} {cx - w * 1.08:.0f} {top + 210} Z" fill="{HAIR}"/>')
    # верхний объём: несколько крупных волнистых прядей, идут от пробора (слева) вправо и вниз
    locks = [(-0.55, 0.0, 1.5), (-0.3, -0.05, 1.6), (-0.05, -0.08, 1.55), (0.2, -0.04, 1.4), (0.45, 0.05, 1.2), (0.7, 0.2, 1.0)]
    for dx, dy, L in locks:
        x0, y0 = cx + w * dx, top - 10 + dy * 100
        x1, y1 = x0 + w * 0.55 * L, y0 + 60 + 40 * L
        o += (f'<path d="M{x0 - 30:.0f} {y0 + 20:.0f} C{x0 + 10:.0f} {y0 - 40:.0f} {x1 - 20:.0f} {y0 - 30:.0f} {x1:.0f} {y1:.0f} '
              f'C{x1 - 30:.0f} {y1 - 30:.0f} {x0 + 20:.0f} {y0 + 10:.0f} {x0 - 30:.0f} {y0 + 50:.0f} Z" fill="{HAIR}"/>')
        o += f'<path d="M{x0 - 10:.0f} {y0 + 6:.0f} C{x0 + 30:.0f} {y0 - 30:.0f} {x1 - 40:.0f} {y0 - 14:.0f} {x1 - 14:.0f} {y1 - 18:.0f}" stroke="{HAIR_L}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".75"/>'
    # чёлка: от пробора волной через лоб, кончик ложится к правой брови, лоб открыт слева
    o += (f'<path d="M{cx - w * .75:.0f} {top + 60} C{cx - w * .2:.0f} {top + 30} {cx + w * .45:.0f} {top + 50} {cx + w * .6:.0f} {top + 108} '
          f'C{cx + w * .63:.0f} {top + 124} {cx + w * .52:.0f} {top + 130} {cx + w * .44:.0f} {top + 116} '
          f'C{cx + w * .32:.0f} {top + 92} {cx + w * .05:.0f} {top + 80} {cx - w * .3:.0f} {top + 86} '
          f'C{cx - w * .55:.0f} {top + 90} {cx - w * .72:.0f} {top + 96} {cx - w * .86:.0f} {top + 104} Z" fill="{HAIR}"/>')
    o += f'<path d="M{cx - w * .3:.0f} {top + 70} C{cx + w * .1:.0f} {top + 56} {cx + w * .4:.0f} {top + 70} {cx + w * .52:.0f} {top + 104}" stroke="{HAIR_L}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
    # бока: короткие волнистые пряди прикрывают верх ушей
    for sg in (-1, 1):
        for k in range(2):
            x = cx + sg * w * (0.88 + k * 0.08); y = top + 110 + k * 16
            o += f'<path d="M{x:.0f} {y:.0f} c{sg * 14} 20 {sg * -8} 34 {sg * 8} 56" stroke="{HAIR}" stroke-width="18" fill="none" stroke-linecap="round"/>'
    # тёмные промежутки между прядями
    for k in range(9):
        x = cx + r.uniform(-w * .7, w * .7); y = top + r.uniform(20, 90)
        o += f'<path d="M{x:.0f} {y:.0f} q{r.uniform(20, 34):.0f} {r.uniform(-4, 10):.0f} {r.uniform(40, 60):.0f} {r.uniform(16, 34):.0f}" stroke="{HAIR_D}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
    return o


FACES = {
    "calm":       dict(lid=0.46, brow=0, mouth=0, look=0),
    "worried":    dict(lid=0.30, brow=-8, mouth=-3, look=0),
    "determined": dict(lid=0.50, brow=7, mouth=1, look=0),
    "down":       dict(lid=0.62, brow=0, mouth=0, look=6),     # смотрит вниз, тяжёлые веки, как на фото
}


def hero_head(cx, cy, s=1.0, face="calm"):
    """Голова в локальных координатах (s = масштаб, 1.0 ≈ голова 230 px высотой). cy — центр лица."""
    F = FACES[face]; g = uid("hh"); cid = g + "c"
    o = f'<g transform="translate({cx} {cy}) scale({s})"><defs><clipPath id="{cid}"><rect x="18" y="-400" width="400" height="800"/></clipPath></defs>'
    # шея
    o += two_tone("M-34 90 L34 90 L40 170 L-40 170 Z", SKIN, SKIN_D, cid)
    o += '<path d="M-34 104 Q0 128 34 104 L34 118 Q0 140 -34 118 Z" fill="#9a6a52" opacity=".45"/>'
    # уши (наполовину под волосами)
    for sg in (-1, 1):
        o += f'<path d="M{sg * 92} -6 C{sg * 118} -18 {sg * 122} 30 {sg * 98} 44 Z" fill="{SKIN if sg < 0 else SKIN_D}"/>'
    # лицо: овал, мягкая челюсть, скулы
    o += '<path d="M-94 -60 C-98 -130 -60 -160 0 -160 C60 -160 98 -130 94 -60 C96 0 90 50 70 84 C48 116 22 128 0 128 C-22 128 -48 116 -70 84 C-90 50 -96 0 -94 -60 Z" fill="%s"/>' % SKIN
    o += '<path d="M94 -60 C96 0 90 50 70 84 C48 116 22 128 0 128 C30 112 52 80 62 40 C70 0 66 -60 60 -110 C80 -100 92 -82 94 -60 Z" fill="%s"/>' % SKIN_D   # тень по правой щеке и челюсти
    # брови: прямые, густые, тёмные
    b = F["brow"]
    for sg in (-1, 1):
        o += f'<path d="M{sg * 18} {-46 + (b if sg < 0 else b) * 0.6:.0f} C{sg * 40} {-54 - b * 0.2:.0f} {sg * 62} {-54 + b * 0.3:.0f} {sg * 80} {-46 - b * .5:.0f}" stroke="{HAIR}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    # глаза: миндаль, тяжёлое верхнее веко, тёмно-карие
    for sg in (-1, 1):
        ex = sg * 48; ey = -12
        lid = F["lid"]; open_ = 14 * (1 - lid) + 2
        o += f'<path d="M{ex - 24} {ey} Q{ex} {ey - open_ - 4:.0f} {ex + 24} {ey} Q{ex} {ey + 8} {ex - 24} {ey} Z" fill="#f4ece4"/>'
        o += f'<circle cx="{ex + F["look"] * 0}" cy="{ey + F["look"] * .4:.1f}" r="{8 + 0 * open_:.1f}" fill="{EYE}" clip-path="url(#{g}e{sg})"/>'
        o += f'<clipPath id="{g}e{sg}"><path d="M{ex - 24} {ey} Q{ex} {ey - open_ - 4:.0f} {ex + 24} {ey} Q{ex} {ey + 8} {ex - 24} {ey} Z"/></clipPath>'
        o += f'<path d="M{ex - 26} {ey + 1} Q{ex} {ey - open_ - 6:.0f} {ex + 26} {ey - 1}" stroke="#2a1a14" stroke-width="5" fill="none" stroke-linecap="round"/>'   # линия века
        o += f'<path d="M{ex - 20} {ey - open_ - 10:.0f} Q{ex} {ey - open_ - 18:.0f} {ex + 22} {ey - open_ - 10:.0f}" stroke="#a87458" stroke-width="3" fill="none" opacity=".6"/>'   # складка века
    # нос: прямой, кончик округлый, тень сбоку
    o += '<path d="M4 -8 C8 20 14 36 20 50 C14 58 -4 60 -16 54" stroke="#a87458" stroke-width="4" fill="none" stroke-linecap="round"/>'
    o += f'<ellipse cx="2" cy="50" rx="18" ry="10" fill="{SKIN_L}" opacity=".5"/>'
    # губы: полные
    m = F["mouth"]
    o += f'<path d="M-26 84 Q-10 {76 - m} 0 79 Q10 {76 - m} 26 84 Q12 90 0 89 Q-12 90 -26 84 Z" fill="{LIP_D}"/>'
    o += f'<path d="M-24 85 Q0 {104 + m} 24 85 Q0 92 -24 85 Z" fill="{LIP}"/>'
    o += '<path d="M-10 108 Q0 112 10 108" stroke="#a87458" stroke-width="3" fill="none" opacity=".5"/>'
    # родинка на левой щеке
    o += '<circle cx="62" cy="48" r="3.4" fill="#5a3a2c"/>'
    o += hair_mass(0, -180, 100)
    return o + '</g>'


def hero_full(x, y, h=1500, face="calm", t=0.0):
    """В полный рост, ступни в (x, y). Стройный, высокий, плечи неширокие, длинные ноги.
    Футболка свободная, но короче, чем на фото: край на уровне тазовых косточек, не ниже."""
    k = h / 1500; g = uid("hf"); cid = g + "c"
    o = f'<g transform="translate({x} {y}) scale({k:.4f})"><defs><clipPath id="{cid}"><rect x="30" y="-1600" width="400" height="1700"/></clipPath></defs>'
    o += '<ellipse cx="0" cy="0" rx="170" ry="20" fill="#1a1620" opacity=".3"/>'
    # ноги (брюки прямые, чуть свободные, собираются у щиколотки)
    for sg in (-1, 1):
        p = f"M{sg * 6} -840 L{sg * 112} -840 C{sg * 118} -600 {sg * 104} -300 {sg * 92} -70 L{sg * 26} -70 C{sg * 20} -300 {sg * 10} -600 {sg * 6} -840 Z"
        o += two_tone(p, PANTS, PANTS_D, cid)
        o += f'<path d="M{sg * 30} -110 q{sg * 30} 12 {sg * 60} 0" stroke="{PANTS_D}" stroke-width="5" fill="none"/>'
        o += f'<path d="M{sg * 60} -560 q{sg * 10} 40 {sg * 4} 80" stroke="{PANTS_D}" stroke-width="4" fill="none" opacity=".8"/>'
        # стопы
        o += f'<path d="M{sg * 22} -70 L{sg * 96} -70 C{sg * 110} -40 {sg * 120} -14 {sg * 112} 0 L{sg * 14} 0 C{sg * 10} -30 {sg * 16} -54 {sg * 22} -70 Z" fill="{"#e8e4dc" if sg < 0 else "#c8c2b8"}"/>'
        o += f'<path d="M{sg * 14} 0 L{sg * 112} 0" stroke="#4a4440" stroke-width="10"/>'
    # футболка: плечи, рукава до середины плеча, низ на уровне таза (−820), чуть свободная, складки
    tee = "M-150 -1290 C-100 -1310 -60 -1314 0 -1310 C60 -1314 100 -1310 150 -1290 L178 -1150 L132 -1130 L128 -900 C126 -860 120 -830 116 -812 C40 -798 -40 -798 -116 -812 C-120 -830 -126 -860 -128 -900 L-132 -1130 L-178 -1150 Z"
    o += two_tone(tee, TEE, TEE_D, cid)
    o += f'<path d="M-36 -1310 Q0 -1284 36 -1310" stroke="{TEE_D}" stroke-width="10" fill="none"/>'
    for i in range(3):
        o += f'<path d="M{-80 + i * 60} -980 q{10 + i * 4} 60 {-4 + i * 6} 150" stroke="{TEE_D}" stroke-width="4" fill="none" opacity=".7"/>'
    o += f'<path d="M-116 -812 C-40 -798 40 -798 116 -812" stroke="{TEE_D}" stroke-width="6" fill="none"/>'
    # руки: голые предплечья из рукавов, опущены, локти слегка согнуты, кисти расслаблены
    for sg in (-1, 1):
        arm = f"M{sg * 140} -1150 C{sg * 156} -1060 {sg * 160} -980 {sg * 154} -900 C{sg * 152} -860 {sg * 146} -820 {sg * 140} -790 L{sg * 108} -790 C{sg * 112} -830 {sg * 114} -870 {sg * 112} -910 C{sg * 110} -990 {sg * 112} -1070 {sg * 118} -1140 Z"
        o += f'<path d="{arm}" fill="{SKIN}"/>' + (f'<path d="{arm}" fill="{SKIN_D}" clip-path="url(#{cid})"/>' if sg > 0 else "")
        hx = sg * 124
        o += (f'<path d="M{hx - 22} -792 C{hx - 30} -750 {hx - 24} -712 {hx - 6} -700 C{hx + 10} -694 {hx + 26} -706 {hx + 26} -740 C{hx + 26} -762 {hx + 22} -780 {hx + 20} -792 Z" fill="{SKIN if sg < 0 else SKIN_D}"/>'
              + "".join(f'<path d="M{hx - 12 + i * 8} -726 L{hx - 11 + i * 8} -704" stroke="#9a6a52" stroke-width="2.4" opacity=".5"/>' for i in range(4)))
    o += hero_head(0, -1470, 0.92, face)
    return o + '</g>'


def sheet():
    W, H = 1080, 1920
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    s += '<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e2a4a"/><stop offset="1" stop-color="#c88a6a"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>'
    s += hero_full(330, 1840, 1560, "calm")
    for i, f in enumerate(("calm", "worried", "determined", "down")):
        y = 250 + i * 440
        s += f'<circle cx="830" cy="{y}" r="190" fill="#f4e8dc" opacity=".14"/>' + hero_head(830, y + 10, 0.82, f)
        s += f'<text x="830" y="{y + 225}" text-anchor="middle" font-family="Arial" font-weight="700" font-size="28" fill="#fff">{dict(calm="спокойный", worried="встревожен", determined="решительный", down="смотрит вниз")[f]}</text>'
    return s + '</svg>'


if __name__ == "__main__":
    import os, subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    fn = os.path.join(here, "hero_sheet.svg"); open(fn, "w").write(sheet())
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
