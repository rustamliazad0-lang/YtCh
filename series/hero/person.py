#!/usr/bin/env python3
"""Люди в манере референсов (Ребро Бога, Дождь 10 лет, Ржавка, Тень кита): полный рост, лицо в три четверти,
без контура, мягкая тень с дальней стороны, светлая кромка с ближней, заплатки с пунктирными швами.
person(x, y, s, pose) рисует фигуру ступнями в (x, y); рост при s=1 около 600 px. Смотрит вправо, d=-1 зеркалит."""
import math, random

SK, SKS, RIM = "#d9a882", "#b98466", "#fff2dc"
HERO = dict(skin=SK, skin_d=SKS, hair="#241c1e", hair_l="#3a2e30", jacket="#6f8f64", jacket_d="#55704d", patch="#b8873e",
            patch2="#9a5a3e", scarf="#c8543a", pants="#4a4250", pants_d="#38323e", boot="#2e2626", wrap="#d8c8a8", hero=True)


def _cap(p1, p2, w1, w2, col):
    """Конечность: трапеция между суставами и круги на концах (без дыр на сгибах)."""
    (x1, y1), (x2, y2) = p1, p2; a = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(a), math.cos(a)
    return (f'<path d="M{x1 + nx * w1:.1f} {y1 + ny * w1:.1f} L{x2 + nx * w2:.1f} {y2 + ny * w2:.1f} L{x2 - nx * w2:.1f} {y2 - ny * w2:.1f} '
            f'L{x1 - nx * w1:.1f} {y1 - ny * w1:.1f} Z" fill="{col}"/><circle cx="{x1:.1f}" cy="{y1:.1f}" r="{w1:.1f}" fill="{col}"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{w2:.1f}" fill="{col}"/>')


def _pt(p, ang, L):
    return (p[0] + L * math.sin(math.radians(ang)), p[1] + L * math.cos(math.radians(ang)))


def head(c, look=0.0, up=0.0, face="calm", blink=False):
    """Голова в три четверти (смотрит вправо). Центр черепа в (0,0), высота ~110. look: доп. поворот к зрителю 0..1."""
    o = ""
    # шея
    o += f'<path d="M-14 40 L14 40 L16 72 L-16 72 Z" fill="{c["skin_d"]}"/>'
    # затылок/ухо слева, лицо смещено вправо
    face_d = ("M-40 -6 C-42 -44 -18 -60 6 -60 C32 -60 46 -40 46 -12 C46 6 44 20 40 30 "
              "C34 44 22 54 8 56 C-8 56 -24 48 -34 34 C-40 24 -41 10 -40 -6 Z")
    o += f'<path d="{face_d}" fill="{c["skin"]}"/>'
    o += f'<path d="M30 -48 C42 -36 46 -20 46 -12 C46 6 44 20 40 30 C34 44 22 54 8 56 C22 46 30 30 32 10 C34 -10 34 -30 30 -48 Z" fill="{c["skin_d"]}" opacity=".55"/>'
    o += f'<ellipse cx="-30" cy="4" rx="8" ry="12" fill="{c["skin_d"]}"/><path d="M-32 -2 Q-26 4 -31 10" stroke="#9a6a50" stroke-width="2" fill="none"/>'
    # глаза: ближний крупнее, дальний уже, зрачки к направлению взгляда
    ey = -2 - up * .3
    for ex, w, k in ((4, 9, 1.0), (30, 7, .8)):
        if blink:
            o += f'<path d="M{ex - w} {ey} Q{ex} {ey + 3} {ex + w} {ey}" stroke="#2a1a14" stroke-width="3" fill="none" stroke-linecap="round"/>'
        else:
            o += f'<ellipse cx="{ex}" cy="{ey}" rx="{w}" ry="{w * .82:.1f}" fill="#f3ebe0"/><circle cx="{ex + 2.5 * k:.1f}" cy="{ey - up * .15:.1f}" r="{4.6 * k:.1f}" fill="#2a1c16"/>'
            o += f'<circle cx="{ex + 3.6 * k:.1f}" cy="{ey - 1.6:.1f}" r="1.3" fill="#fff"/>'
    bt = {"calm": (0, 0), "worried": (-4, 3), "determined": (4, -2), "scared": (-6, 4)}[face]
    o += f'<path d="M-6 {ey - 15 + bt[0]:.0f} L12 {ey - 17 + bt[1]:.0f}" stroke="{c["hair"]}" stroke-width="5" stroke-linecap="round"/>'
    o += f'<path d="M24 {ey - 16 + bt[1]:.0f} L37 {ey - 14 + bt[0] * .5:.0f}" stroke="{c["hair"]}" stroke-width="4.5" stroke-linecap="round"/>'
    # нос клинышком у дальней щеки, румянец, рот
    o += f'<path d="M34 4 L42 20 L33 22 Z" fill="{c["skin_d"]}"/>'
    o += f'<ellipse cx="-4" cy="20" rx="9" ry="5" fill="#e07a6a" opacity=".35"/>'
    mouth = {"calm": "M14 34 Q22 37 29 33", "worried": "M15 36 Q22 32 29 35", "determined": "M15 35 L29 34", "scared": "M17 33 Q22 41 28 33 Z"}[face]
    o += f'<path d="{mouth}" stroke="#7e4038" stroke-width="3" fill="{"#5a2a26" if face == "scared" else "none"}" stroke-linecap="round"/>'
    # волосы: плоская тёмная масса по форме головы (затылок слева), чёлка угловатыми клиньями до бровей
    hc = c["hair"]
    if c.get("bun"):
        o += f'<circle cx="-22" cy="-62" r="20" fill="{hc}"/>'
    o += (f'<path d="M-44 14 C-50 -30 -34 -70 2 -72 C34 -73 52 -54 50 -26 L44 -22 L38 -30 L30 -18 L24 -30 L16 -16 L10 -30 L2 -14 '
          f'L-6 -28 L-14 -18 L-20 -30 L-26 -4 L-28 12 Z" fill="{hc}"/>')
    if c.get("hero"):   # скруглённые локоны по контуру (вариант 9)
        for k in range(7):
            a = math.pi * (1.0 + .82 * k / 6); cx = 46 * math.cos(a) + 2; cy = -18 + 54 * math.sin(a)
            o += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="13" ry="9" transform="rotate({math.degrees(a) + 90:.0f} {cx:.0f} {cy:.0f})" fill="{hc}"/>'
        o += f'<path d="M-40 -2 C-44 10 -40 20 -34 26 C-36 14 -34 6 -30 0 Z" fill="{hc}"/>'
    o += f'<path d="M-24 -56 C-6 -66 18 -64 32 -54 C14 -56 -2 -52 -14 -44 Z" fill="{c["hair_l"]}"/>'
    if not c.get("hero"):
        o += f'<path d="M-40 -40 C-30 -64 -14 -71 2 -72" stroke="{RIM}" stroke-width="2.5" fill="none" opacity=".75"/>'
    return f'<g transform="rotate({-up * .6:.1f})">{o}</g>'


def person(x, y, s=1.0, pose=None, c=None, d=1):
    """pose: walk (фаза 0..1 или None), run (bool), arms: ((плечо, локоть), (плечо, локоть)) в градусах от вертикали,
    face, up (взгляд вверх, градусы), lean (наклон корпуса), blink."""
    p = dict(walk=None, run=False, arms=None, face="calm", up=0, lean=0, blink=False, bob=True)
    p.update(pose or {}); c = c or HERO
    ph = p["walk"]; run = p["run"]; amp = 30 if run else 20
    lean = p["lean"] + (12 if run else 0)
    sw = math.sin(2 * math.pi * ph) if ph is not None else 0.0
    bob = (abs(math.cos(2 * math.pi * ph)) * (14 if run else 7)) if (ph is not None and p["bob"]) else 0
    hip = (0, -270 + bob)
    # ноги: бедро, голень, стопа; дальняя нога темнее и рисуется первой
    legs = []
    for k, sg in ((0, -1), (1, 1)):
        a = sg * amp * sw
        knee_b = max(0, -sg * sw) * (80 if run else 34) + (18 if run else 0) + (6 if ph is None else 0)
        kn = _pt(hip, a, 132); an = _pt(kn, a - knee_b, 128)
        legs.append((k, kn, an, a - knee_b))
    o = ""
    def leg(kn, an, sa, far):
        pc = c["pants_d"] if far else c["pants"]
        r = _cap((hip[0] + (-6 if far else 6), hip[1]), kn, 22, 18, pc) + _cap(kn, an, 18, 13, pc)
        r += _cap((an[0], an[1] - 30), (an[0] + 2, an[1] - 6), 15, 15, c["wrap"])
        for j in range(3):
            r += f'<path d="M{an[0] - 15:.0f} {an[1] - 30 + j * 9:.0f} L{an[0] + 15:.0f} {an[1] - 26 + j * 9:.0f}" stroke="#a89878" stroke-width="2" opacity=".7"/>'
        r += f'<path d="M{an[0] - 16:.0f} {an[1] - 10:.0f} L{an[0] + 10:.0f} {an[1] - 12:.0f} C{an[0] + 34:.0f} {an[1] - 8:.0f} {an[0] + 38:.0f} {an[1] + 4:.0f} {an[0] + 32:.0f} {an[1] + 6:.0f} L{an[0] - 18:.0f} {an[1] + 6:.0f} Z" fill="{c["boot"]}" transform="rotate({-sa * .3:.1f} {an[0]:.0f} {an[1]:.0f})"/>'
        return r
    far_leg = legs[0]; near_leg = legs[1]
    # руки
    if p["arms"] is None:
        aa = -amp * (1.0 if run else 1.1) * sw if ph is not None else 4
        arms = ((-aa, -70 if run else -10), (aa, -70 if run else -10)) if ph is not None else ((6, -6), (-4, -8))
    else:
        arms = p["arms"]
    tor = f'rotate({lean:.1f} {hip[0]} {hip[1]})'
    sh_far = (10, hip[1] - 196); sh_near = (-14, hip[1] - 190)
    def arm(sh, a1, a2, far):
        col = c["jacket_d"] if far else c["jacket"]
        el = _pt(sh, a1, 100); wr = _pt(el, a1 + a2, 92)
        r = _cap(sh, el, 22, 18, col) + _cap(el, wr, 18, 15, col)
        hx, hy = _pt(wr, a1 + a2, 22)
        r += f'<g transform="translate({wr[0]:.1f} {wr[1]:.1f}) rotate({-(a1 + a2):.1f})"><path d="M-12 -4 L12 -4 L13 26 C12 40 4 44 0 44 C-6 44 -13 38 -13 26 Z" fill="{c["skin_d"] if far else c["skin"]}"/>'
        r += f'<path d="M-12 6 C-22 10 -22 22 -14 26 Z" fill="{c["skin_d"] if far else c["skin"]}"/></g>'
        return r
    o += leg(far_leg[1], far_leg[2], far_leg[3], True)
    body_far = arm(sh_far, arms[1][0], arms[1][1], True); body = ""
    # куртка: округлые плечи, расширение к подолу, заплатки с пунктиром, шарф
    jh = hip[1]
    body += (f'<path d="M-46 {jh - 182} C-40 {jh - 202} 34 {jh - 204} 42 {jh - 182} L52 {jh + 30} C20 {jh + 38} -26 {jh + 38} -54 {jh + 30} Z" fill="{c["jacket"]}"/>')
    body += f'<path d="M20 {jh - 196} C36 {jh - 196} 42 {jh - 186} 42 {jh - 182} L52 {jh + 18} C42 {jh + 21} 32 {jh + 22} 24 {jh + 23} Z" fill="{c["jacket_d"]}"/>'
    body += f'<line x1="6" y1="{jh - 186}" x2="10" y2="{jh + 22}" stroke="{c["jacket_d"]}" stroke-width="3"/>'
    for (px, py, pw, ph_, col) in ((-40, jh - 120, 34, 40, c["patch"]), (16, jh - 40, 28, 32, c["patch2"])):
        body += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph_}" fill="{col}"/><rect x="{px + 4}" y="{py + 4}" width="{pw - 8}" height="{ph_ - 8}" fill="none" stroke="#efe2c8" stroke-width="1.6" stroke-dasharray="4 3" opacity=".8"/>'
    body += f'<path d="M-54 {jh + 18} L-46 {jh - 182}" stroke="{RIM}" stroke-width="2.5" opacity=".6"/>'
    body += f'<path d="M-34 {jh - 196} C-20 {jh - 186} 20 {jh - 186} 34 {jh - 198} L30 {jh - 176} C14 {jh - 168} -18 {jh - 168} -32 {jh - 178} Z" fill="{c["scarf"]}"/>'
    body += f'<g transform="translate(4 {jh - 290}) scale(1.28)">{head(c, up=p["up"], face=p["face"], blink=p["blink"])}</g>'
    o += f'<g transform="{tor}">{body_far}</g>' + leg(near_leg[1], near_leg[2], near_leg[3], False) + f'<g transform="{tor}">{body}</g>'
    o += f'<g transform="{tor}">{arm(sh_near, arms[0][0], arms[0][1], False)}</g>'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s * d:.4f} {s:.4f})">{o}</g>'


PALETTES = [("#7a4a6a", "#5a3450", "#c8963e"), ("#3c6a8a", "#2c5068", "#d8b050"), ("#a85a3a", "#7e4028", "#e0c080"),
            ("#5a7a5a", "#425a42", "#c86a4a"), ("#8a7a5a", "#6a5c42", "#5a8aa8"), ("#9a3a3a", "#702828", "#d8c8a8")]


def folk(seed, bun=None):
    r = random.Random(seed); j, jd, pt = PALETTES[seed % len(PALETTES)]
    sk = r.choice((("#d9a882", "#b98466"), ("#c8926a", "#a87452"), ("#e6b896", "#c8987a"), ("#a8724e", "#8a5a3a")))
    return dict(skin=sk[0], skin_d=sk[1], hair=r.choice(("#241c1e", "#3a2a1e", "#5a3a22", "#8a8a8a")), hair_l="#4a3a34",
                jacket=j, jacket_d=jd, patch=pt, patch2=r.choice(("#d8c8a8", "#6a5a4a", "#c8543a")), scarf=r.choice(("#d8c8a8", "#c8543a", "#3a5a6a")),
                pants=r.choice(("#4a4250", "#3a3a3a", "#5a4a3a")), pants_d="#2e2a30", boot="#2a2222", wrap="#c8b898", bun=bun if bun is not None else r.random() < .4, hero=False)


def sil(x, y, s, ph=None, col="#1a1220", rim=RIM, d=1, run=False, up=0):
    """Фоновый силуэт той же фигуры: плоский тёмный, тонкая светлая кромка."""
    c = dict(skin=col, skin_d=col, hair=col, hair_l=col, jacket=col, jacket_d=col, patch=col, patch2=col, scarf=col, pants=col, pants_d=col, boot=col, wrap=col, hero=False)
    g = person(x, y, s, dict(walk=ph, run=run, up=up), c, d)
    return g.replace(f'stroke="{RIM}"', f'stroke="{rim}"').replace('fill="#f3ebe0"', f'fill="{col}"').replace('fill="#2a1c16"', f'fill="{col}"').replace('fill="#fff"', f'fill="{col}"').replace('fill="#e07a6a"', f'fill="{col}"')
