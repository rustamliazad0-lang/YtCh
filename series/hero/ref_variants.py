#!/usr/bin/env python3
"""10 вариантов героя в стиле референса «Тень кита»: простая плоская заливка, волосы одной тёмной массой
из угловатых прядей-клиньев, простые миндальные глаза, маленький нос и рот, тонкая светлая кромка по контуру."""
import math, random, os, subprocess

SK, SK_SH = "#d9a882", "#c08e6c"
HR, HR_L = "#2a2226", "#4a3a3c"
TEE, TEE_SH = "#8c9a86", "#76846f"
RIM = "#fff2dc"


def P(pts):
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"


def head(v, seed):
    r = random.Random(seed)
    fw, chin, lid, br = v["fw"], v["chin"], v["lid"], v["brow"]
    o = ""
    # шея и плечи в футболке
    o += f'<path d="M-200 330 C-190 236 -130 200 -56 192 L56 192 C130 200 190 236 200 330 Z" fill="{TEE}"/>'
    o += f'<path d="M60 194 C130 204 190 238 200 330 L110 330 C110 280 90 230 60 194 Z" fill="{TEE_SH}"/>'
    o += f'<path d="M-44 194 Q0 226 44 194" stroke="{TEE_SH}" stroke-width="12" fill="none"/>'
    o += f'<path d="M-32 96 L32 96 L38 200 L-38 200 Z" fill="{SK}"/><path d="M-36 120 Q0 150 36 120 L36 140 Q0 168 -36 140 Z" fill="{SK_SH}"/>'
    # затылок (за головой)
    back = [(-104 * fw, -60), (-112 * fw, -120), (-80 * fw, -176), (0, -196), (84 * fw, -178), (114 * fw, -118), (106 * fw, -60), (98 * fw, -30), (-98 * fw, -30)]
    o += f'<path d="M{-104 * fw:.0f} -60 C{-118 * fw:.0f} -150 {-80 * fw:.0f} -196 0 -198 C{84 * fw:.0f} -196 {120 * fw:.0f} -150 {106 * fw:.0f} -60 L{98 * fw:.0f} -30 L{-98 * fw:.0f} -30 Z" fill="{HR}"/>'
    # уши
    for sg in (-1, 1):
        o += f'<ellipse cx="{sg * 96 * fw:.0f}" cy="8" rx="14" ry="24" fill="{SK if sg < 0 else SK_SH}"/>'
    # лицо: широкие скулы, мягкий подбородок
    face = (f"M{-92 * fw:.0f} -70 C{-96 * fw:.0f} -140 {-50 * fw:.0f} -164 0 -164 C{50 * fw:.0f} -164 {96 * fw:.0f} -140 {92 * fw:.0f} -70 "
            f"C{94 * fw:.0f} -10 {88 * fw:.0f} 40 {60 * chin:.0f} 86 C{40 * chin:.0f} 112 18 122 0 122 C-18 122 {-40 * chin:.0f} 112 {-60 * chin:.0f} 86 C{-88 * fw:.0f} 40 {-94 * fw:.0f} -10 {-92 * fw:.0f} -70 Z")
    o += f'<path d="{face}" fill="{SK}"/>'
    o += f'<path d="M{92 * fw:.0f} -70 C{94 * fw:.0f} -10 {88 * fw:.0f} 40 {60 * chin:.0f} 86 C{40 * chin:.0f} 112 18 122 0 122 C{36 * chin:.0f} 100 {56 * fw:.0f} 50 {64 * fw:.0f} -10 Z" fill="{SK_SH}" opacity=".7"/>'
    # глаза: простые миндалины, тёмная радужка, верхнее веко линией (тяжёлое)
    for sg in (-1, 1):
        ex, ey = sg * 42 * fw, -18; h = 11 * (1 - lid) + 5
        o += f'<path d="M{ex - 20:.0f} {ey} Q{ex:.0f} {ey - h:.0f} {ex + 20:.0f} {ey} Q{ex:.0f} {ey + 7} {ex - 20:.0f} {ey} Z" fill="#f2e8dc"/>'
        o += f'<circle cx="{ex:.0f}" cy="{ey - 1}" r="{min(8, h - 1):.1f}" fill="#2a1a16"/>'
        o += f'<path d="M{ex - 22:.0f} {ey + 1} Q{ex:.0f} {ey - h - 3:.0f} {ex + 22:.0f} {ey}" stroke="#2a1a16" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M{ex - 16 * sg - 0:.0f} {ey - 30 + v["bt"] * sg:.0f} L{ex + 22 * sg:.0f} {ey - 32 - v["bt"] * 0:.0f}" stroke="{HR}" stroke-width="{br}" stroke-linecap="round"/>'
    # нос и рот: минимально
    o += f'<path d="M6 -2 L14 36 L0 40" stroke="{SK_SH}" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    o += f'<path d="M-16 66 Q0 {72 + v["smile"]} 16 66" stroke="#9a5a50" stroke-width="5" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M-12 74 Q0 82 12 74" stroke="#c8806e" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
    # волосы: верх одной массой + пряди-клинья волной (как у референса, но волнистые)
    top = [(-104 * fw, -140), (-110 * fw, -150), (-70 * fw, -186 - v["vol"]), (0, -206 - v["vol"]), (74 * fw, -190 - v["vol"]), (112 * fw, -150), (104 * fw, -140)]
    vv = v["vol"]
    o += (f'<path d="M{-104 * fw:.0f} -140 C{-118 * fw:.0f} -170 {-96 * fw:.0f} {-206 - vv:.0f} {-20 * fw:.0f} {-210 - vv:.0f} '
          f'C{60 * fw:.0f} {-214 - vv:.0f} {116 * fw:.0f} {-186 - vv * .6:.0f} {112 * fw:.0f} -150 L{104 * fw:.0f} -140 Z" fill="{HR}"/>')
    lean = v["lean"]; n = v["locks"]
    for k in range(n):   # чёлка: от пробора короче, к стороне зачёса длиннее, кончики загнуты волной
        u = k / (n - 1); x0 = -74 * fw + u * 148 * fw
        grow = (u if lean > 0 else 1 - u)
        L = v["fl"] * (0.45 + 0.9 * grow) * (0.85 + 0.3 * r.random())
        tip = (max(-88 * fw, min(88 * fw, x0 + lean * (18 + 30 * grow))), -165 + L)
        bend = lean * 22 * v.get("wave", 1)
        o += (f'<path d="M{x0 - 24:.0f} -176 C{x0 - 10 + bend:.0f} {-165 + L * .45:.0f} {tip[0] - bend:.0f} {tip[1] - 18:.0f} {tip[0]:.0f} {tip[1]:.0f} '
              f'C{tip[0] - bend * .2 + 10:.0f} {tip[1] - 30:.0f} {x0 + 20 + bend:.0f} {-165 + L * .35:.0f} {x0 + 28:.0f} -176 Z" fill="{HR}"/>')
    for sg in (-1, 1):   # виски: короткие пряди прикрывают только верх уха, ниже уха волос нет
        x0 = sg * 98 * fw; yb = -40 + min(v["side"], 50) * 0.5
        o += f'<path d="M{x0 - sg * 16:.0f} -120 Q{x0 + sg * 6:.0f} -80 {x0 + sg * 2:.0f} {yb:.0f} Q{x0 - sg * 10:.0f} -70 {x0 - sg * 30:.0f} -110 Z" fill="{HR}"/>'
    o += f'<path d="M{-70 * fw:.0f} {-176 - v["vol"]:.0f} Q{-20 * fw:.0f} {-200 - v["vol"]:.0f} {30 * fw:.0f} {-196 - v["vol"]:.0f}" stroke="{HR_L}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    # тонкая светлая кромка слева (контровой свет, как в референсе)
    o += f'<path d="M{-108 * fw:.0f} -150 C{-112 * fw:.0f} -180 {-90 * fw:.0f} {-204 - v["vol"]:.0f} {-20 * fw:.0f} {-208 - v["vol"]:.0f}" stroke="{RIM}" stroke-width="3" fill="none" opacity=".8"/>'
    o += f'<path d="M{-92 * fw:.0f} -60 C{-94 * fw:.0f} -10 {-88 * fw:.0f} 40 {-60 * chin:.0f} 86" stroke="{RIM}" stroke-width="3" fill="none" opacity=".7"/>'
    o += f'<path d="M-200 330 C-190 236 -130 200 -56 192" stroke="{RIM}" stroke-width="3" fill="none" opacity=".6"/>'
    return o


V = [
    dict(fw=1.0, chin=1.0, lid=.55, brow=7, bt=2, vol=10, lean=1, locks=7, fl=60, side=40, smile=2, wave=1.0),
    dict(fw=1.05, chin=.95, lid=.6, brow=8, bt=0, vol=26, lean=1, locks=6, fl=78, side=55, smile=0, wave=1.6),
    dict(fw=.98, chin=1.05, lid=.5, brow=7, bt=3, vol=6, lean=-1, locks=7, fl=58, side=36, smile=2, wave=.8),
    dict(fw=1.08, chin=1.0, lid=.62, brow=9, bt=0, vol=34, lean=1, locks=8, fl=46, side=70, smile=1, wave=1.4),
    dict(fw=1.02, chin=.92, lid=.55, brow=7, bt=-2, vol=14, lean=1, locks=5, fl=92, side=48, smile=0, wave=1.2),
    dict(fw=1.0, chin=1.0, lid=.45, brow=8, bt=2, vol=2, lean=-1, locks=9, fl=40, side=26, smile=3, wave=.6),
    dict(fw=1.1, chin=1.05, lid=.6, brow=9, bt=1, vol=38, lean=1, locks=7, fl=68, side=80, smile=1, wave=1.8),
    dict(fw=1.04, chin=.95, lid=.52, brow=7, bt=0, vol=18, lean=-1, locks=6, fl=84, side=60, smile=2, wave=1.3),
    dict(fw=.97, chin=1.0, lid=.65, brow=8, bt=-1, vol=12, lean=1, locks=8, fl=52, side=90, smile=0, wave=1.0),
    dict(fw=1.06, chin=.98, lid=.5, brow=7, bt=2, vol=24, lean=-1, locks=7, fl=64, side=44, smile=2, wave=1.5),
]

if __name__ == "__main__":
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#f2dcb8"/><stop offset=".6" stop-color="#d8b48c"/><stop offset="1" stop-color="#6a5a78"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#bg)"/>')
    for i, v in enumerate(V):
        cx = 270 + (i % 2) * 540; cy = 220 + (i // 2) * 372
        cl = f'cl{i}'
        s += f'<clipPath id="{cl}"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" rx="20"/></clipPath><g clip-path="url(#{cl})"><rect x="{cx - 262}" y="{cy - 200}" width="524" height="360" fill="#000" opacity=".06"/><g transform="translate({cx} {cy + 10}) scale(.74)">{head(v, 30 + i)}</g></g>'
        s += f'<circle cx="{cx - 215}" cy="{cy - 160}" r="30" fill="#2a2226"/><text x="{cx - 215}" y="{cy - 149}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="32" fill="#ffcf4a">{i + 1}</text>'
    s += '</svg>'
    here = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(here, "hero_ref_variants.svg"); open(fn, "w").write(s)
    subprocess.run(["node", os.path.join(here, "..", "bunker", "render_frames.js"), "--png", fn], check=True)
