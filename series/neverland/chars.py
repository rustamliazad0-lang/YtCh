#!/usr/bin/env python3
"""Простые персонажи Neverland по образцу листа владельца (ref/characters-sheet-ref.png): круглая голова,
глаза-точки без белка, тонкие брови, нос и рот линиями, крупные простые формы волос, мягкая пастель, тонкий контур.
char(name, view, emo) рисует фигуру ступнями в (0, 0), рост ~330 при масштабе 1. view: front/three/side/back."""
import math

SKIN, SKIN_S, SKIN_OL = "#fbe2d0", "#f3d0bb", "#ecc9b3"
WHITE, WHITE_S, WHITE_OL = "#f8f3ec", "#ece3d8", "#e0d4c4"
BOOT, BOOT_S = "#8a5a3a", "#6e442a"
BLACK, BLACK_S, BLACK_OL = "#4a4440", "#3c3632", "#3c3632"

CH = {
    "Эмма": dict(hair="#f2955c", hair_l="#f7b182", eye="#5fa86a", out="dress", k=.94, ahoge=True, style="short"),
    "Норман": dict(hair="#f3efe7", hair_l="#fffaf2", eye="#6aa4d8", out="pants", k=1.0, style="spiky"),
    "Рэй": dict(hair="#3a393f", hair_l="#55535a", eye="#2b2a33", out="pants", k=1.0, style="spiky_dark"),
    "Изабелла": dict(hair="#6e4c3c", hair_l="#8a6652", eye="#8a5ab0", out="mama", k=1.08, style="bun"),
    "Кроне": dict(hair="#2a2220", hair_l="#40342f", eye="#2a2a2a", out="mama", k=1.06, style="afro", skin=("#8c5c3e", "#764a30", "#5e3a24")),
    "Дон": dict(hair="#9a6a4a", hair_l="#b4866a", eye="#6a4630", out="shorts", k=.92, style="sweep"),
    "Джильда": dict(hair="#4c4838", hair_l="#625c48", eye="#4a3a2a", out="dress", k=.95, style="bob", glasses=True),
    "Фил": dict(hair="#4e5470", hair_l="#666c88", eye="#6a9ad0", out="shorts", k=.86, style="spiky_small"),
}

CAP = {
    "front": "M-38 8 C-44 -30 -24 -52 0 -52 C24 -52 44 -30 38 8 L32 -6 C26 -22 12 -28 0 -22 C-12 -28 -26 -22 -32 -6 Z",
    "three": "M-40 10 C-48 -30 -26 -52 3 -52 C30 -52 46 -34 40 -8 L34 -14 C28 -28 12 -30 4 -20 C-6 -28 -22 -22 -30 -2 Z",
    "side": "M-36 14 C-44 -30 -22 -52 4 -52 C28 -52 40 -34 36 -12 L28 -20 C18 -30 6 -26 -2 -16 C-8 -6 -10 2 -12 12 Z",
    "back": "M-38 16 C-46 -30 -24 -54 0 -54 C24 -54 46 -30 38 16 C30 30 12 36 0 36 C-12 36 -30 30 -38 16 Z",
}
BOWL = {
    "front": "M-38 10 C-44 -30 -24 -52 0 -52 C24 -52 44 -30 38 10 L33 -10 C16 -14 -16 -14 -33 -10 Z",
    "three": "M-40 12 C-48 -30 -26 -52 3 -52 C30 -52 46 -34 41 -4 L36 -12 C20 -16 -8 -14 -32 -8 Z",
    "side": "M-36 16 C-44 -30 -22 -52 4 -52 C28 -52 40 -34 37 -10 L30 -14 C16 -16 0 -12 -10 -6 C-10 2 -12 8 -12 14 Z",
    "back": CAP["back"],
}

EMOS = {   # inner_up (град), lift (px), eye scale, mouth
    "спокойствие": (0, 0, 1.0, "calm"), "радость": (0, 2, 1.0, "joy"), "грусть": (14, 0, 1.0, "sad"),
    "удивление": (0, 6, 1.35, "surprise"), "испуг": (10, 5, 1.2, "fear"),
    "недовольство": (-14, -1, 1.0, "mad"), "задумчивость": (-4, 1, 1.0, "think"),
}


def mixc(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def mouth(kind, mx, my, w):
    if kind == "calm":
        return f'M{mx - w:.1f} {my} Q{mx:.1f} {my + 2} {mx + w:.1f} {my}'
    if kind == "joy":
        return f'M{mx - w:.1f} {my - 1} Q{mx:.1f} {my + w * 1.5:.1f} {mx + w:.1f} {my - 1} Z'
    if kind == "sad":
        return f'M{mx - w:.1f} {my + 3} Q{mx:.1f} {my - 3} {mx + w:.1f} {my + 3}'
    if kind == "surprise":
        return f'M{mx - 3:.1f} {my} a3 4.5 0 1 0 6 0 a3 4.5 0 1 0 -6 0 Z'
    if kind == "fear":
        return f'M{mx - w:.1f} {my + 1} Q{mx - w / 2:.1f} {my - 3} {mx:.1f} {my + 1} Q{mx + w / 2:.1f} {my + 5} {mx + w:.1f} {my + 1}'
    if kind == "mad":
        return f'M{mx - w:.1f} {my + 3} L{mx + w:.1f} {my - 1}'
    return f'M{mx - w * .7:.1f} {my} Q{mx + w * .3:.1f} {my + 3} {mx + w:.1f} {my - 2}'


def head(c, view, emo="спокойствие"):
    """Голова с центром в (0, 0), высота лица ~74."""
    inner, lift, es, mk = EMOS[emo]
    sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL)); hc, hl = c["hair"], c["hair_l"]; st = c["style"]
    back, front, o = "", "", ""
    hol = mixc(hc, "#000000", .24)
    # волосы позади лица
    if st == "afro":
        cx = {"front": 0, "three": -3, "side": -8, "back": 0}[view]
        back += f'<ellipse cx="{cx}" cy="-8" rx="45" ry="47" fill="{hc}"/>'
        for a in range(0, 360, 30):
            back += f'<circle cx="{cx + 43 * math.cos(math.radians(a)):.0f}" cy="{-8 + 45 * math.sin(math.radians(a)):.0f}" r="10" fill="{hc}"/>'
    if st == "short" and view == "back" and c.get("ahoge"):
        pass
    if st == "bob":
        back += "M-41 -6 C-46 -40 -22 -54 0 -54 C22 -54 46 -40 41 -6 L40 34 C28 40 -28 40 -40 34 Z" if view in ("front", "back") else ""
        back = f'<path d="{back}" fill="{hc}" stroke="{hol}" stroke-width="1.5"/>' if view in ("front", "back") else (
            f'<path d="M-40 -6 C-46 -40 -22 -54 6 -54 C30 -54 42 -40 38 -6 L{-30 if view == "three" else -36} 36 C-26 40 -34 38 -40 34 Z" fill="{hc}" stroke="{hol}" stroke-width="1.5"/>')
    if st == "bun":
        bx, by = {"front": (-30, -36), "three": (-36, -30), "side": (-38, -22), "back": (-8, -36)}[view]
        back += f'<circle cx="{bx}" cy="{by}" r="19" fill="{hc}" stroke="{hol}" stroke-width="1.5"/><circle cx="{bx - 4}" cy="{by - 5}" r="7" fill="{hl}" opacity=".6"/>'
    o += back
    # лицо
    if view == "front":
        o += f'<circle cx="-33" cy="4" r="6" fill="{sk}" stroke="{skol}" stroke-width="1.4"/><circle cx="33" cy="4" r="6" fill="{sk}" stroke="{skol}" stroke-width="1.4"/>'
        o += f'<ellipse cx="0" cy="0" rx="33" ry="37" fill="{sk}" stroke="{skol}" stroke-width="1.5"/>'
        o += f'<path d="M15 -30 C30 -20 34 10 20 30 C28 10 26 -16 15 -30 Z" fill="{sks}" opacity=".7"/>'
    elif view == "three":
        o += f'<ellipse cx="4" cy="0" rx="32" ry="37" fill="{sk}" stroke="{skol}" stroke-width="1.5"/>'
        o += f'<path d="M18 -32 C34 -20 36 12 20 32 C30 12 28 -16 18 -32 Z" fill="{sks}" opacity=".7"/>'
        o += f'<circle cx="-27" cy="6" r="6.5" fill="{sk}" stroke="{skol}" stroke-width="1.4"/>'
    elif view == "side":
        o += f'<ellipse cx="2" cy="0" rx="31" ry="37" fill="{sk}" stroke="{skol}" stroke-width="1.5"/>'
        o += f'<circle cx="33" cy="10" r="3.6" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>'
        o += f'<circle cx="-6" cy="6" r="7" fill="{sks}" stroke="{skol}" stroke-width="1.4"/>'
    else:
        o += f'<circle cx="-33" cy="4" r="6" fill="{sk}" stroke="{skol}" stroke-width="1.4"/><circle cx="33" cy="4" r="6" fill="{sk}" stroke="{skol}" stroke-width="1.4"/>'
        o += f'<ellipse cx="0" cy="2" rx="33" ry="37" fill="{sk}"/>'
    # черты лица
    ey = 6; ec = mixc(c["eye"], "#1a1416", .45); r1 = 3.0 * es; r2 = 2.5 * es
    def eye(x, r):
        return f'<circle cx="{x}" cy="{ey}" r="{r:.1f}" fill="{ec}"/>'
    def brow(x, a, w=11):
        return f'<path d="M{x - w / 2:.1f} {ey - 10 - lift} L{x + w / 2:.1f} {ey - 10 - lift}" stroke="{mixc(hc, sk, .35) if hc != "#f3efe7" else "#ddd2c2"}" stroke-width="1.7" stroke-linecap="round" transform="rotate({a:.1f} {x} {ey - 10 - lift})"/>'
    if view == "front":
        o += eye(-12, r1) + eye(12, r1) + brow(-12, -inner) + brow(12, inner)
        o += f'<path d="M-1 12 Q-2.5 17 1 17" stroke="{skol}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
        o += f'<path d="{mouth(mk, 0, 25, 5)}" stroke="#c98a7e" stroke-width="1.5" fill="{"#e9948a" if mk in ("joy", "surprise") else "none"}" stroke-linecap="round" stroke-linejoin="round"/>'
    elif view == "three":
        tb = -inner if emo != "задумчивость" else -10
        o += eye(0, r1) + eye(21, r2) + brow(0, -inner if emo != "задумчивость" else -12) + brow(21, inner if emo != "задумчивость" else 6, 9)
        o += f'<path d="M29 9 L33 16 L28 16" stroke="{skol}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        o += f'<path d="{mouth(mk, 15, 25, 4.5)}" stroke="#c98a7e" stroke-width="1.5" fill="{"#e9948a" if mk in ("joy", "surprise") else "none"}" stroke-linecap="round" stroke-linejoin="round"/>'
    elif view == "side":
        o += eye(15, r1) + brow(15, -inner)
        o += f'<path d="{mouth(mk, 25, 25, 3.5)}" stroke="#c98a7e" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
    # очки
    if c.get("glasses") and view != "back":
        gc = "#5a4a42"
        if view == "front":
            o += f'<circle cx="-12" cy="{ey}" r="11" fill="#fff" fill-opacity=".15" stroke="{gc}" stroke-width="1.7"/><circle cx="12" cy="{ey}" r="11" fill="#fff" fill-opacity=".15" stroke="{gc}" stroke-width="1.7"/><path d="M-1 {ey} L1 {ey}" stroke="{gc}" stroke-width="1.7"/>'
        elif view == "three":
            o += f'<circle cx="0" cy="{ey}" r="11" fill="#fff" fill-opacity=".15" stroke="{gc}" stroke-width="1.7"/><circle cx="21" cy="{ey}" r="9" fill="#fff" fill-opacity=".15" stroke="{gc}" stroke-width="1.7"/><path d="M11 {ey} L12 {ey}" stroke="{gc}" stroke-width="1.7"/><path d="M-11 {ey} L-24 {ey - 1}" stroke="{gc}" stroke-width="1.5"/>'
        else:
            o += f'<circle cx="15" cy="{ey}" r="10" fill="#fff" fill-opacity=".15" stroke="{gc}" stroke-width="1.7"/><path d="M5 {ey} L-8 {ey - 1}" stroke="{gc}" stroke-width="1.5"/>'
    # волосы спереди: одна мягкая масса с неровным краем (как на образце) и чёлка прядями
    o += hair_mass(c, view, hol)
    # блик на волосах
    o += f'<path d="M-18 -44 C-6 -50 10 -48 18 -42" stroke="{hl}" stroke-width="3.4" fill="none" stroke-linecap="round" opacity=".7"/>'
    return o


HS = {   # R, число прядей по контуру, их высота, острые ли кончики, чёлка (число прядей, длина)
    "short": (41, 9, 7, False, (5, 10)), "spiky": (41, 8, 10, False, (4, 14)), "spiky_dark": (41, 9, 9, True, (5, 11)),
    "sweep": (40, 7, 9, True, (4, 10)), "spiky_small": (40, 8, 10, True, (5, 11)), "bun": (40, 0, 0, False, (0, 0)),
    "bob": (41, 0, 0, False, (6, 6)), "afro": (0, 0, 0, False, (0, 0)),
}


def hair_mass(c, view, hol):
    st = c["style"]; hc = c["hair"]
    if st == "afro":
        cx = {"front": 0, "three": 1, "side": -2, "back": 0}[view]; o = ""
        if view != "back":
            for a in range(205, 340, 22):
                o += f'<circle cx="{cx + 34 * math.cos(math.radians(a)):.0f}" cy="{-4 + 40 * math.sin(math.radians(a)):.0f}" r="10" fill="{hc}"/>'
        return o
    R, n, amp, sharp, (nb, lb) = HS[st]
    cx = {"front": 0, "three": 3, "side": 0, "back": 0}[view]
    a0, a1 = {"front": (194, -14), "three": (200, -12), "side": (212, -2), "back": (210, -30)}[view]
    ry = R * 1.02
    def P(a, r):
        return (cx + r * math.cos(math.radians(a)) - (5 if view == "side" and 90 < a % 360 < 270 else 0), -6 - ry / R * r * math.sin(math.radians(a)))
    pts = []
    m = n * 2 if n else 24
    for k in range(m + 1):
        a = a0 + (a1 - a0) * k / m
        r = R + (amp if (k % 2 and n) else 0) * (1 if 25 < a < 155 or view == "back" else .6)
        pts.append(P(a, r))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for k in range(1, len(pts)):
        if sharp or k % 2 == 0 or not n:
            d += f" L{pts[k][0]:.1f} {pts[k][1]:.1f}"
        else:
            nx = pts[k + 1] if k + 1 < len(pts) else pts[k]
            d += f" Q{pts[k][0]:.1f} {pts[k][1]:.1f} {nx[0]:.1f} {nx[1]:.1f}"
    if view == "back":   # затылок: волосы закрывают голову до шеи, нижний край прядями
        bot = 22 if st != "bob" else 36
        for k in range(7):
            x = R - 2 * R * k / 6; y = bot + (6 if k % 2 else 0) * (0 if st in ("bun", "bob") else 1)
            d += f" L{cx + x * .95:.1f} {y:.1f}"
        return f'<path d="{d} Z" fill="{hc}" stroke="{hol}" stroke-width="1.2" stroke-linejoin="round"/>'
    # чёлка: от правого края лба к левому, кончики прядей вниз
    lx, rx = {"front": (-34, 34), "three": (-28, 38), "side": (-6, 34)}[view]
    side_y = {"front": 8, "three": 6, "side": -4}[view]
    if st == "bob":
        side_y = 34
    d += f" L{cx + rx:.1f} {side_y}"
    if nb:
        for k in range(nb * 2 + 1):
            x = rx - (rx - lx) * k / (nb * 2)
            base = -22 + 6 * abs(k / (nb * 2) - .5) * 2
            y = base + (lb if k % 2 else 0)
            if st == "bob":
                y = -12
            d += f" L{cx + x:.1f} {y:.1f}"
    else:   # гладкая причёска с пробором
        d += f" Q{cx + rx * .6:.1f} -30 {cx + (lx + rx) / 2 + 6:.1f} -36 Q{cx + lx * .6:.1f} -30 {cx + lx:.1f} -6"
    d += f" L{cx + lx:.1f} {side_y}"
    o = f'<path d="{d} Z" fill="{hc}" stroke="{hol}" stroke-width="1.2" stroke-linejoin="round"/>'
    if st == "short" and c.get("ahoge"):
        ax = cx + 2
        o += f'<path d="M{ax} -48 C{ax - 4} -66 {ax + 16} -74 {ax + 22} -60 C{ax + 26} -50 {ax + 10} -50 {ax + 13} -58" stroke="{hol}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M{ax} -48 C{ax - 4} -66 {ax + 16} -74 {ax + 22} -60 C{ax + 26} -50 {ax + 10} -50 {ax + 13} -58" stroke="{hc}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    return o


def limb(p1, p2, w, fill, ol):
    d = f'M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}'
    return (f'<path d="{d}" stroke="{ol}" stroke-width="{w + 2.8}" stroke-linecap="round" fill="none"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')


def poly(pts, fill, ol, sw=1.6):
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)} Z" fill="{fill}" stroke="{ol}" stroke-width="{sw}" stroke-linejoin="round"/>'


def shade(pts, mid, fill, op=.9):
    return f'<path d="M{" L".join(f"{max(x, mid):.1f} {y:.1f}" for x, y in pts)} Z" fill="{fill}" opacity="{op}"/>'


def body(c, view):
    o = ""; out = c["out"]; sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL))
    full = out == "mama"
    gar, gars, garol = (BLACK, BLACK_S, BLACK_OL) if full else (WHITE, WHITE_S, WHITE_OL)
    sx = {"front": 1.0, "back": 1.0, "three": .78, "side": .56}[view]       # ширина корпуса по ракурсу
    off = {"front": 0, "back": 0, "three": 3, "side": 0}[view]
    sh_y, wa_y = -205, -135
    # ноги
    hip = -112
    def leg(x, depth_shade=False):
        r = ""
        if out == "pants":
            r += limb((x, hip), (x, -16), 15, WHITE_S if depth_shade else WHITE, WHITE_OL)
        elif out == "shorts":
            r += limb((x, -96), (x, -16), 13, sks if depth_shade else sk, skol)
            r += limb((x, hip), (x, -92), 17, WHITE_S if depth_shade else WHITE, WHITE_OL)
            r += limb((x, -26), (x, -16), 14, WHITE, WHITE_OL)
        elif out == "dress":
            r += limb((x, -90), (x, -16), 13, sks if depth_shade else sk, skol)
        return r
    def boot(x, dirx, far=False):
        col = BOOT_S if far else BOOT
        if view in ("front", "back"):
            return f'<ellipse cx="{x}" cy="-7" rx="11" ry="8" fill="{col}" stroke="#5a381f" stroke-width="1.2"/>'
        L = 24 if view == "side" else 20
        return f'<path d="M{x - 8} -20 L{x + 8} -20 L{x + 9} -14 C{x + L} -12 {x + L + 2} -2 {x + L - 2} 0 L{x - 9} 0 Z" fill="{col}" stroke="#5a381f" stroke-width="1.2" stroke-linejoin="round"/>'
    o += f'<ellipse cx="{off}" cy="2" rx="{44 * max(sx, .7)}" ry="7" fill="#e9d8c8" opacity=".6"/>'
    if view in ("front", "back"):
        xs = (-10, 10)
        if not full:
            for x in xs:
                o += leg(x) + boot(x, 1)
    elif view == "three":
        if not full:
            o += leg(8, True) + boot(8, 1, True) + leg(-6) + boot(-6, 1)
    else:
        if not full:
            o += leg(5, True) + boot(5, 1, True) + leg(-5) + boot(-5, 1)
    # корпус
    shw = 22 * sx; waw = 19 * sx
    if out in ("pants", "shorts"):
        hem = -116 if out == "pants" else -108
        pts = [(off - shw, sh_y), (off + shw, sh_y), (off + waw + 3, hem), (off - waw - 3, hem)]
        o += poly(pts, gar, garol) + shade(pts, off + 6 * sx, gars)
    elif out == "dress":
        hw = {"front": 40, "back": 40, "three": 32, "side": 24}[view]
        pts = [(off - shw, sh_y), (off + shw, sh_y), (off + hw, -86), (off - hw, -86)]
        o += poly(pts, gar, garol) + shade(pts, off + 6 * sx, gars)
    else:   # длинное платье мамы / сестры
        hw = {"front": 46, "back": 46, "three": 38, "side": 28}[view]
        pts = [(off - shw, sh_y), (off + shw, sh_y), (off + waw, -150), (off + hw, -14), (off - hw, -14), (off - waw, -150)]
        o += poly(pts, gar, garol) + shade(pts, off + 6 * sx, gars)
        o += f'<path d="M{off - hw} -14 Q{off} -9 {off + hw} -14" stroke="{garol}" stroke-width="1.6" fill="none"/>'
        o += f'<path d="M{off - hw + 6} -3 L{off + hw - 6} -3" stroke="#1a1614" stroke-width="10" stroke-linecap="round" opacity=".0"/>'
        for x in ((-12, 12) if view in ("front", "back") else (-4, 10) if view == "three" else (-3, 5)):   # носки ботинок из-под подола
            o += f'<ellipse cx="{off + x + (4 if view in ("three", "side") else 0)}" cy="-4" rx="{12 if view in ("front", "back") else 14}" ry="6" fill="{BLACK_S}"/>'
        if view != "back":   # фартук и воротник
            aw = {"front": 30, "three": 24, "side": 16}[view]
            ap = [(off - 14 * sx, -196), (off + 14 * sx, -196), (off + aw * .55, -150), (off + aw, -26), (off - aw, -26), (off - aw * .55, -150)]
            o += poly(ap, WHITE, WHITE_OL, 1.4) + shade(ap, off + 4 * sx, WHITE_S, .7)
            o += poly([(off - 12 * sx, sh_y), (off + 12 * sx, sh_y), (off + 5 * sx, sh_y + 12), (off - 5 * sx, sh_y + 12)], WHITE, WHITE_OL, 1.2)
        else:
            o += poly([(off - 10, -198), (off + 10, -198), (off + 6, -126), (off - 6, -126)], WHITE, WHITE_OL, 1.2)
    # шея
    o = o.replace("", "")
    neck = f'<rect x="{off - 7}" y="-228" width="14" height="26" fill="{sk}" stroke="{skol}" stroke-width="1"/>'
    o += neck
    # руки
    if view in ("front", "back"):
        for sg in (-1, 1):
            sh = (sg * (shw + 1), -199); el = (sg * (shw + 5), -158); wr = (sg * (shw + 3), -118)
            o += limb(sh, el, 12, gar, garol) + limb(el, wr, 11, gars if sg > 0 else gar, garol)
            o += f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="7" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>'
    elif view == "three":
        sh = (off + 14, -199); el = (off + 17, -158); wr = (off + 16, -118)       # дальняя рука
        o += limb(sh, el, 13, gars, garol) + limb(el, wr, 12, gars, garol)
        o += f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="6.5" fill="{sks}" stroke="{skol}" stroke-width="1.3"/>'
    else:
        sh = (off, -199); el = (off + 4, -158); wr = (off + 7, -119)
    return o


def body_front_arm(c, view):
    """Ближняя рука рисуется поверх корпуса (для 3/4 и профиля)."""
    out = c["out"]; sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL))
    gar, garol = (BLACK, BLACK_OL) if out == "mama" else (WHITE, WHITE_OL)
    if view == "three":
        sh = (-17, -199); el = (-20, -158); wr = (-17, -118)
    elif view == "side":
        sh = (0, -199); el = (5, -158); wr = (9, -119)
    else:
        return ""
    return (limb(sh, el, 12, gar, garol) + limb(el, wr, 11, gar, garol) +
            f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="7" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>')


def char(name, view="front", emo="спокойствие", x=0, y=0, s=1.0):
    c = CH[name]; k = c["k"] * s
    off = {"front": 0, "back": 0, "three": 3, "side": 0}[view]
    hx = {"front": 0, "back": 0, "three": 3, "side": 0}[view]
    o = body(c, view) + body_front_arm(c, view)
    o += f'<g transform="translate({hx} -266) scale(1.42)">{head(c, view, emo)}</g>'
    return f'<g transform="translate({x} {y}) scale({k:.3f})">{o}</g>'


def sheet():
    names = list(CH)
    o = '<rect width="1536" height="1024" fill="#fdf3ec"/>'
    for i, n in enumerate(names):
        col, row = i % 4, i // 4
        x0 = 10 + col * 383; y0 = 96 + row * 446
        o += f'<rect x="{x0}" y="{y0}" width="368" height="410" rx="16" fill="none" stroke="#f1dccf" stroke-width="1.5"/>'
        o += f'<rect x="{x0 + 92}" y="{y0 - 36}" width="184" height="44" rx="22" fill="#f6dfd1"/><text x="{x0 + 184}" y="{y0 - 6}" text-anchor="middle" font-family="Arial, sans-serif" font-size="25" fill="#5a4a42">{n}</text>'
        for j, v in enumerate(("front", "three", "side", "back")):
            o += char(n, v, x=x0 + 49 + j * 90, y=y0 + 388, s=.84)
    o += ('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/>'
          '<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .42  0 0 0 0 .35  0 0 0 .07 0"/></filter><rect width="1536" height="1024" filter="url(#paper)"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 1536 1024">{o}</svg>'


def emotions(names=("Эмма", "Норман", "Рэй")):
    o = '<rect width="1536" height="1024" fill="#fdf3ec"/>'
    emos = list(EMOS); sc = 1.3
    for r, n in enumerate(names):
        o += f'<text x="20" y="{r * 340 + 40}" font-family="Arial, sans-serif" font-size="26" fill="#5a4a42">{n}</text>'
        for j, e in enumerate(emos):
            cx = 108 + j * 205; cy = r * 340 + 190         # cy: центр головы на экране
            o += f'<clipPath id="cl{r}{j}"><rect x="{cx - 102}" y="{cy - 150}" width="204" height="250"/></clipPath><g clip-path="url(#cl{r}{j})">'
            o += char(n, "three", e, x=cx - 6, y=cy + 262 * sc * CH[n]["k"], s=sc) + '</g>'
            o += f'<text x="{cx}" y="{cy + 126}" text-anchor="middle" font-family="Arial, sans-serif" font-size="20" fill="#7a6a62">{e}</text>'
    o += ('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/>'
          '<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .42  0 0 0 0 .35  0 0 0 .07 0"/></filter><rect width="1536" height="1024" filter="url(#paper)"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 1536 1024">{o}</svg>'


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(here, "frames"), exist_ok=True)
    open(os.path.join(here, "frames", "sheet.svg"), "w").write(sheet())
    open(os.path.join(here, "frames", "emotions.svg"), "w").write(emotions())
