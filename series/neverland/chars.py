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
    "Эмма": dict(num="63194", hair="#f2955c", hair_l="#f7b182", eye="#5fa86a", out="dress", k=.94, ahoge=True, style="short"),
    "Норман": dict(num="22194", hair="#f3efe7", hair_l="#fffaf2", eye="#6aa4d8", out="pants", k=1.0, style="spiky"),
    "Рэй": dict(num="81194", hair="#3a393f", hair_l="#55535a", eye="#2b2a33", out="pants", k=1.0, style="spiky_dark"),
    "Изабелла": dict(num="73584", hair="#6e4c3c", hair_l="#8a6652", eye="#8a5ab0", out="mama", k=1.08, style="bun"),
    "Кроне": dict(num="18684", hair="#2a2220", hair_l="#40342f", eye="#2a2a2a", out="mama", k=1.06, style="afro", skin=("#8c5c3e", "#764a30", "#5e3a24")),
    "Дон": dict(num="16194", hair="#9a6a4a", hair_l="#b4866a", eye="#6a4630", out="shorts", k=.92, style="sweep"),
    "Джильда": dict(num="65194", hair="#4c4838", hair_l="#625c48", eye="#4a3a2a", out="dress", k=.95, style="bob", glasses=True),
    "Конни": dict(num="48294", hair="#c49a6c", hair_l="#dcb88e", eye="#6a5a48", out="dress", k=.8, style="bob"),
    "Фил": dict(num="34394", hair="#4e5470", hair_l="#666c88", eye="#6a9ad0", out="shorts", k=.86, style="spiky_small"),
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
    "закрыты": (4, -1, 0.0, "calm"),   # глаза закрыты (сон, без сознания)
    "мертва": (6, -2, 0.0, "dead"),    # глаза закрыты, рот без улыбки, щёки впалые, тени под глазами
}


def mixc(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def mouth(kind, mx, my, w):
    if kind == "dead":   # уголки вниз, губы чуть разомкнуты
        return f'M{mx - w:.1f} {my + 2} Q{mx:.1f} {my - 1.5} {mx + w:.1f} {my + 2} M{mx - w * .4:.1f} {my + 1.2} L{mx + w * .4:.1f} {my + 1.2}'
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
    o += hair_layer(c, view, back=True)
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
        o += f'<rect x="-11" y="18" width="22" height="26" rx="8" fill="{sk}" stroke="{skol}" stroke-width="1.2"/>'   # шея сзади, голова целиком под волосами
    # черты лица
    ey = 6; ec = mixc(c["eye"], "#1a1416", .45); r1 = 3.0 * es; r2 = 2.5 * es
    def eye(x, r):   # вытянутый овал с бликом, как в образце
        if r <= 0:     # закрытый глаз: короткая дуга вниз
            return f'<path d="M{x - 4} {ey + 1} Q{x} {ey + 4} {x + 4} {ey + 1}" stroke="{ec}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        return (f'<ellipse cx="{x}" cy="{ey}" rx="{r * .85:.1f}" ry="{r * 1.3:.1f}" fill="{ec}"/>'
                f'<circle cx="{x + r * .3:.1f}" cy="{ey - r * .5:.1f}" r="{r * .32:.1f}" fill="#ffffff" opacity=".9"/>')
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
    if emo == "мертва":   # иссохшее лицо: провалы под скулами, тёмные круги под глазами, лицо сереет
        cx_ = {"front": (-14, 14), "three": (-2, 20), "side": (16,)}.get(view, ())
        for x in cx_:
            o += f'<ellipse cx="{x:.0f}" cy="17" rx="8" ry="7" fill="#8a7a80" opacity=".33"/>'
            o += f'<path d="M{x - 6:.0f} 9 Q{x - 7:.0f} 18 {x - 1:.0f} 24" stroke="#8a7a80" stroke-width="1.6" fill="none" opacity=".7"/>'
            o += f'<path d="M{x - 5:.0f} {ey + 5} Q{x + 1:.0f} {ey + 8} {x + 6:.0f} {ey + 5}" stroke="#7a6a74" stroke-width="2.2" fill="none" opacity=".55"/>'
        if view == "front":
            o += '<ellipse cx="0" cy="-16" rx="22" ry="10" fill="#8a7a80" opacity=".12"/>'
    if view == "side":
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
    o += hair_layer(c, view, back=False)
    return o


# ---------- волосы: одна цельная масса на голове, пряди свисают вниз (по силе тяжести), чёлка зубцами вниз ----------
def _q(a, b, bend):
    """Кривая от a к b, изогнутая на bend по нормали."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    return f"Q{mx - dy / L * bend:.1f} {my + dx / L * bend:.1f} {b[0]:.1f} {b[1]:.1f}"


def _ell(cx, cy, rx, ry, a):
    return (cx + rx * math.cos(math.radians(a)), cy - ry * math.sin(math.radians(a)))


def _rim(cx, cy, rx, ry, a0, a1, n, amp, droop, spiky, wave=.3):
    """Край причёски по дуге от a0 к a1. Пучки на боках свисают вниз, на макушке смотрят вверх-наружу."""
    o = ""; prev = _ell(cx, cy, rx, ry, a0); step = (a1 - a0) / n; h = math.radians(abs(step) / 2)
    for k in range(n):
        aa = a0 + step * (k + 1); am = a0 + step * (k + .5)
        nxt = _ell(cx, cy, rx, ry, aa)
        if amp <= 0:                     # гладкая дуга
            mid = _ell(cx, cy, rx / math.cos(h), ry / math.cos(h), am)
            o += f"Q{mid[0]:.1f} {mid[1]:.1f} {nxt[0]:.1f} {nxt[1]:.1f}"
        elif spiky:
            side = max(-1.0, min(1.0, (am - 90) / 70))      # -1 правый бок, +1 левый бок, 0 макушка
            ta = am + side * abs(step) * droop / 60          # кончик смещён вниз по контуру
            ta = max(-6.0, min(186.0, ta)) if a0 > a1 else ta   # ниже висков кончики не торчат в стороны
            a_ = amp * (.75 + .25 * abs(side)) if droop >= 0 else amp * (.15 + .85 * abs(side) ** 1.5)   # новый стиль: макушка гладкая, завитки на боках
            low = max(0.0, -math.sin(math.radians(ta))) if a0 > a1 else 0.0
            a_ *= 1 - min(1.0, low * 3)
            tip = _ell(cx, cy, rx + a_ - low * 14, ry + a_, ta)
            lead = 1 if (ta - am) * (1 if step > 0 else -1) > 0 else -1
            o += _q(prev, tip, -a_ * wave * lead) + _q(tip, nxt, -a_ * wave * .4 * lead)
        else:
            mid = _ell(cx, cy, rx / math.cos(h) + amp * 1.4, ry / math.cos(h) + amp * 1.4, am)
            o += f"Q{mid[0]:.1f} {mid[1]:.1f} {nxt[0]:.1f} {nxt[1]:.1f}"
        prev = nxt
    return o


def _fringe(pts, bend=2.5):
    """Чёлка как в образце: крупные пряди от пробора, между ними треугольники лба. pts слева направо, обход справа налево."""
    o = ""; rp = list(reversed(pts))
    for k in range(1, len(rp)):
        o += " " + _q(rp[k - 1], rp[k], bend if rp[k][1] > rp[k - 1][1] else -bend)
    return o


def _bangs(pts, notch, bend):
    """Чёлка справа налево: зубцы pts [(x, y)] вниз, между ними выемки на высоте notch."""
    o = ""; pr = None
    for k, (x, y) in enumerate(reversed(pts)):
        if pr is not None:
            nx_ = (pr[0] + x) / 2; o += _q(pr, (nx_, notch), bend) + _q((nx_, notch), (x, y), bend)
        else:
            o += f"L{x:.1f} {y:.1f}"
        pr = (x, y)
    return o


HAIR = {
    # R, верх, бок до y, пучков, высота пучка, свисание, острые?, зубцы чёлки, высота выемок
    "Эмма": dict(R=43, top=50, side=4, n=11, amp=8, droop=-30, spiky=True, wave=.8, fringe=[(-31, 0), (-19, 3), (-7, -24), (3, 7), (14, -8), (24, 5), (31, 0)], bangs=[(-29, -8), (-16, -2), (-3, -7), (10, -3), (24, -8)], notch=-25, bend=-4, ahoge=True),
    "Норман": dict(R=39, top=47, side=2, n=8, amp=6, droop=-25, spiky=True, wave=.6, fringe=[(-31, -2), (-24, 4), (10, -25), (21, 2), (31, -2)], bangs=[(-27, -10), (-15, -2), (-2, -6), (12, -10), (25, -14)], notch=-26, bend=-3),
    "Рэй": dict(R=42, top=50, side=4, n=8, amp=8, droop=-20, spiky=True, wave=.6, fringe=[(-31, -2), (-13, 2), (-3, -28), (5, 12), (13, -10), (24, 5), (31, -2)], bangs=[(-28, -7), (-16, -1), (-4, -5), (9, -9), (23, -12)], notch=-26, bend=-3),
    "Дон": dict(R=42, top=49, side=2, n=8, amp=7, droop=-25, spiky=True, wave=.6, fringe=[(-31, -4), (-20, -4), (-11, -22), (1, 2), (13, -16), (24, 0), (31, -4)], bangs=[(-24, -14), (-10, -12), (4, -15), (18, -13), (28, -17)], notch=-28, bend=-2),
    "Конни": dict(R=42, top=49, side=22, n=9, amp=3, droop=0, spiky=False, bangs=[(-27, -10), (-13, -7), (0, -10), (13, -7), (27, -10)], notch=-21, bend=-1),
    "Фил": dict(R=41, top=48, side=3, n=8, amp=7, droop=-25, spiky=True, wave=.6, fringe=[(-31, -2), (-16, 3), (-6, -20), (4, 6), (16, -10), (26, 3), (31, -2)], bangs=[(-27, -8), (-14, -2), (0, -7), (13, -4), (26, -10)], notch=-25, bend=-3),
    "Джильда": dict(R=43, top=50, side=32, n=6, amp=0, droop=0, spiky=False, bangs=[(-30, -12), (-15, -10), (0, -10), (15, -10), (30, -12)], notch=-13, bend=0, bob=True),
    "Изабелла": dict(R=41, top=48, side=14, n=6, amp=0, droop=0, spiky=False, bangs=None, notch=0, bend=0, bun=True),
    "Кроне": dict(afro=True),
}


def _front_path(H):
    R, top, sd = H["R"], H["top"], H["side"]; cx, cy = 0, -8
    o = f"M{-R + 6} {sd}" if not H.get("bob") and not H.get("bun") else f"M{-R + 1} {sd}"
    if H.get("bob"):
        o += f"L{-R - 1} {sd - 20} "
    o += _rim(cx, cy, R, top - 8, 195 if not H.get("bob") else 180, -15 if not H.get("bob") else 0, H["n"], H["amp"], H["droop"], H["spiky"], H.get("wave", .3))
    if H.get("bob"):
        o += f"L{R + 1} {sd}"
    else:
        o += f"Q{R - 1} {sd - 8} {R - 6} {sd}" if not H.get("bun") else f"L{R - 1} {sd}"
    if H.get("bob"):        # прямые боковые занавески, прямая чёлка
        o += f"L{R - 11} {sd} L{R - 12} -8 " + _bangs(H["bangs"], H["notch"], 0) + f" L{-R + 12} -8 L{-R + 11} {sd} Z"
    elif H.get("bun"):      # пробор по центру, две гладкие пряди к вискам
        o += f"Q{R - 4} -6 {R - 9} -14 Q22 -36 0 -40 Q-22 -36 {-R + 9} -14 Q{-R + 4} -6 {-R + 1} {sd} Z"
    elif H.get("fringe"):
        fr = H["fringe"]
        o += f" Q{R - 9} {sd - 4} {fr[-1][0]} {fr[-1][1]}" + _fringe(fr) + f" Q{-R + 9} {sd - 4} {-R + 6} {sd} Z"
    else:
        o += f"Q{R - 9} {sd - 12} {R - 11} -14 " + _bangs(H["bangs"], H["notch"], H["bend"]) + f" Q{-R + 9} {sd - 12} {-R + 6} {sd} Z"
    return o


def _side_path(H):
    R, top = H["R"], H["top"]; cx, cy = -6, -9; ry = top - 8
    F = _ell(cx, cy, R, ry, 42); Fs = f"{F[0]:.1f} {F[1]:.1f}"
    if H.get("bob"):
        return f"M{Fs} " + _rim(cx, cy, R, ry, 42, 190, 6, 0, 0, False) + " L-47 32 L0 32 L1 -10 Q16 -12 31 -11 Q32 -22 " + Fs + " Z"
    nape = _ell(cx, cy, R, ry, 216)
    o = f"M{Fs} " + _rim(cx, cy, R, ry, 42, 216, max(5, H["n"] - 2), H["amp"], H["droop"], H["spiky"], H.get("wave", .3))
    if H.get("bun"):
        o += f" Q{nape[0] + 2:.1f} {nape[1] + 12:.1f} -22 28 Q-14 22 -13 12 Q-11 -6 6 -18"
    else:   # затылок до шеи: пряди сходят вниз и касаются шеи
        o += f" Q{nape[0] + 3:.1f} {nape[1] + 12:.1f} -27 32 Q-23 27 -19 31 L-8 36 Q-11 22 -13 12 Q-11 -6 6 -18"
    if H.get("bun"):
        return o + f" Q22 -26 {Fs} Z"
    t1, t2 = H["bangs"][-2][1], H["bangs"][-1][1]
    return o + " " + _q((6, -18), (21, t1 - 2), -2) + " " + _q((21, t1 - 2), (25, H["notch"]), -1) + " " + _q((25, H["notch"]), (33, t2 - 2), -2) + f" Q34 -24 {Fs} Z"


def _back_path(H):
    """Сзади волосы закрывают всю голову до затылка: купол, бока до шеи, пряди на затылке."""
    R, top = H["R"] + 1, H["top"]; cx, cy = 0, -8
    if H.get("bob"):
        st = _ell(cx, cy, R, top - 8, 180)
        return f"M{st[0]:.1f} {st[1]:.1f} " + _rim(cx, cy, R, top - 8, 180, 0, 6, 0, 0, False) + f" L{R + 1} 34 Q0 39 {-R - 1} 34 Z"
    st = _ell(cx, cy, R, top - 8, 205)
    o = f"M{st[0]:.1f} {st[1]:.1f} " + _rim(cx, cy, R, top - 8, 205, -25, H["n"] + 2, H["amp"], H["droop"], H["spiky"], H.get("wave", .3))
    if H.get("bun"):
        return o + f" Q{R - 6} 30 0 34 Q{-R + 6} 30 {st[0]:.1f} {st[1]:.1f} Z"
    e = _ell(cx, cy, R, top - 8, -25)
    o += f" Q{e[0] - 2:.1f} 26 {R - 12} 30"
    xs = [R - 12 - k * (2 * R - 24) / 5 for k in range(6)]
    for k, x in enumerate(xs[:-1]):
        nx_ = xs[k + 1]; tip = ((x + nx_) / 2 + 2, 40 + (3 if k % 2 else 0))
        o += " " + _q((x, 30), tip, -2) + " " + _q(tip, (nx_, 30), -1)
    return o + f" Q{st[0] + 2:.1f} 26 {st[0]:.1f} {st[1]:.1f} Z"


def _three_path(H):
    """Три четверти без сжатия: затылок уходит влево, чёлка смещена к лицу, у уха височная прядь, ухо видно."""
    R, top, sd = H["R"], H["top"], H["side"]; cx, cy = -3, -8; ry = top - 8
    bx = lambda x: 8 + .86 * x
    if H.get("bob"):
        st = _ell(cx, cy, R + 2, ry, 180)
        return (f"M{st[0]:.1f} {st[1]:.1f} " + _rim(cx, cy, R + 2, ry, 180, 0, 6, 0, 0, False) +
                f" L{cx + R + 2} 32 L33 32 L31 -9 " + _bangs([(bx(x), y) for x, y in H["bangs"]], H["notch"], 0) +
                f" L-19 -9 L-22 32 L{st[0]:.1f} 32 Z")
    st = _ell(cx, cy, R + 2, ry, 200); en = _ell(cx, cy, R + 2, ry, -14)
    o = f"M{st[0]:.1f} {st[1]:.1f} " + _rim(cx, cy, R + 2, ry, 200, -14, H["n"], H["amp"], H["droop"], H["spiky"], H.get("wave", .3))
    o += f" Q{en[0] - 1:.1f} {sd - 6:.1f} {37} {sd - 4} Q34 {sd - 14} 31 -14"
    if H.get("bun"):
        o += " Q26 -34 8 -41 Q-8 -34 -17 -14"
    else:
        if H.get("fringe"):
            fr = [(bx(x), y) for x, y in H["fringe"]]
            o += f" L{fr[-1][0]:.1f} {fr[-1][1]:.1f}" + _fringe(fr) + " L-17 -6"
        else:
            o += " " + _bangs([(bx(x), y) for x, y in H["bangs"]], H["notch"], H["bend"])
            o += " L-17 -14"
    # височная прядь перед ухом, потом волосы за ухом и затылок
    o += f" Q-19 -2 -20 {sd * .5 + 6:.1f} Q-23 -2 -25 -6 Q-33 -8 -33 4 Q-29 19 -18 28 L-10 36 Q-16 33 -21 36 Q-24 30 -30 32 Q-33 26 -38 26 Q-43 16 {st[0]:.1f} {st[1]:.1f} Z"
    return o


def hair_layer(c, view, back):
    name = [k for k, v in CH.items() if v is c][0]; H = HAIR[name]
    hc, hl = c["hair"], c["hair_l"]; hol = mixc(hc, "#000000", .28); hsh = mixc(hc, "#000000", .12)
    if H.get("afro"):
        if not back and view == "back":
            pts = [(44 * math.cos(math.radians(a)), -6 + 46 * math.sin(math.radians(a)), 12 + (a % 40) / 10) for a in range(0, 360, 30)]
            circ = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>' for x, y, r in pts)
            core = '<ellipse cx="0" cy="-6" rx="42" ry="44"/>'
            return f'<g fill="{hol}" stroke="{hol}" stroke-width="2.4">{core}{circ}</g><g fill="{hc}">{core}{circ}</g>' + "".join(f'<path d="M{x - r * .5:.1f} {y - r * .2:.1f} q{r * .5:.1f} {-r * .5:.1f} {r:.1f} 0" stroke="{hl}" stroke-width="2" fill="none" opacity=".5"/>' for x, y, r in pts[::2])
        if not back and view == "side":
            pts = [(-14 + 32 * math.cos(math.radians(a)), -8 + 40 * math.sin(math.radians(a)), 11 + (a % 40) / 10) for a in range(90, 290, 20)]
            pts += [(-2 + 26 * math.cos(math.radians(a)), -10 + 32 * math.sin(math.radians(a)), 9) for a in (250, 270, 290, 310)]
            circ = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>' for x, y, r in pts)
            core = '<ellipse cx="-18" cy="-8" rx="27" ry="38"/>'
            return f'<g fill="{hol}" stroke="{hol}" stroke-width="2.4">{core}{circ}</g><g fill="{hc}">{core}{circ}</g>'
        cx = {"front": 0, "three": -3, "side": -8, "back": 0}[view]; o = ""
        pts = []
        if back:
            for a in range(0, 360, 24):
                rr = 45 + 3 * math.sin(a * 3)
                pts.append((cx + rr * math.cos(math.radians(a)), -8 + rr * 1.04 * math.sin(math.radians(a)), 11 + (a % 48) / 12))
            core = f'<ellipse cx="{cx}" cy="-8" rx="44" ry="46"/>'
        else:
            for a in range(200, 345, 18):
                pts.append((cx + 3 + 33 * math.cos(math.radians(a)), -6 + 38 * math.sin(math.radians(a)), 9 + (a % 36) / 9))
            core = ""
        circ = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>' for x, y, r in pts)
        o += f'<g fill="{hol}" stroke="{hol}" stroke-width="2.4">{core}{circ}</g><g fill="{hc}">{core}{circ}</g>'
        if back:
            o += "".join(f'<path d="M{x - r * .5:.1f} {y - r * .2:.1f} q{r * .5:.1f} {-r * .5:.1f} {r:.1f} 0" stroke="{hl}" stroke-width="2" fill="none" opacity=".5"/>' for x, y, r in pts[::2])
        return o
    tf = ""
    if H.get("fringe"):
        hol = mixc(hc, "#000000", .13)
    st = f'fill="{hc}" stroke="{hol}" stroke-width="{1.3 if H.get("fringe") else 1.8}" stroke-linejoin="round"'
    o = ""
    if back:   # тень волос позади лица: даёт объём, видна между прядями и под бобом
        if view == "front":
            R = H["R"]; sd = H["side"]
            o += f'<path d="M{-R + 5} {sd - 6} C{-R - 1} -40 -20 -50 0 -50 C20 -50 {R + 1} -40 {R - 5} {sd - 6} Z" fill="{hsh}" transform="{tf}"/>'
            if not H.get("bob"):
                o += f'<ellipse cx="0" cy="-6" rx="{R - 1}" ry="{H["top"] - 8}" fill="{hsh}"/>'
        if view == "three" and not H.get("bob"):   # затылок и волосы за ухом сплошной массой: фон не просвечивает между прядями
            o += f'<ellipse cx="-3" cy="-6" rx="{H["R"] - 1}" ry="{H["top"] - 8}" fill="{hsh}"/><path d="M-6 34 Q-28 36 -40 24 Q-50 -6 -42 -32 Q-22 -54 8 -50 L6 34 Z" fill="{hsh}"/><path d="M14 -42 Q40 -36 45 -16 Q45 2 36 10 L14 10 Z" fill="{hsh}"/>'
        if H.get("bun"):
            bx, by = {"front": (-38, 2), "three": (-40, 0), "side": (-44, -4), "back": (34, 4)}[view]
            o += f'<circle cx="{bx}" cy="{by}" r="16" {st}/><path d="M{bx - 9} {by - 4} Q{bx} {by - 12} {bx + 9} {by - 4}" stroke="{hol}" stroke-width="1.1" fill="none" opacity=".5"/>'
        return o
    if view == "back":
        d = _back_path(H)
    elif view == "three":
        d = _three_path(H)
    elif view == "side":
        d = _side_path(H)
    else:
        d = _front_path(H)
    o += f'<path d="{d}" {st} transform="{tf}"/>'
    # тонкие линии прядей от макушки к выемкам чёлки
    if view in ("front", "three") and H.get("bangs") and not H.get("bob") and not H.get("fringe"):
        bs = H["bangs"]
        for k in range(len(bs) - 1):
            nx_ = (bs[k][0] + bs[k + 1][0]) / 2
            o += f'<path d="M{nx_ * .55:.1f} -40 Q{nx_ * .9:.1f} -34 {nx_:.1f} {H["notch"] - 1}" stroke="{hol}" stroke-width="1" fill="none" opacity=".45" transform="{tf}"/>'
    if view == "back":
        o += f'<path d="M0 -48 Q-4 -20 -2 10 M-20 -40 Q-26 -10 -24 14 M20 -40 Q26 -10 24 14" stroke="{hol}" stroke-width="1" fill="none" opacity=".35"/>'
    # мягкий блик
    if view != "back":
        hd = {"front": "M-26 -36 Q0 -48 26 -36", "three": "M-22 -36 Q2 -48 28 -36", "side": "M-30 -30 Q-8 -48 18 -40"}[view]
        o += f'<path d="{hd}" stroke="{hl}" stroke-width="4.5" fill="none" stroke-linecap="round" opacity="{.22 if H.get("fringe") else .5}" transform="{tf}"/>'
    if H.get("ahoge"):
        ax = {"front": 2, "three": 6, "side": 0, "back": 0}[view]
        cd = f"M{ax} -48 C{ax - 2} -62 {ax + 12} -70 {ax + 18} -60 C{ax + 22} -52 {ax + 10} -50 {ax + 11} -57"
        o += f'<path d="{cd}" stroke="{hol}" stroke-width="5.4" fill="none" stroke-linecap="round"/><path d="{cd}" stroke="{hc}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return o


def limb(p1, p2, w, fill, ol):
    d = f'M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}'
    return (f'<path d="{d}" stroke="{ol}" stroke-width="{w + 2.8}" stroke-linecap="round" fill="none"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')


def _rounded(pts, r=7):
    """Замкнутый контур со скруглёнными углами (мягкие формы как на листе-образце)."""
    n = len(pts); o = ""
    for k in range(n):
        p0, p1, p2 = pts[k - 1], pts[k], pts[(k + 1) % n]
        def cut(a, b):
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; t = min(r, L * .45) / L
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        a = cut(p1, p0); b = cut(p1, p2)
        o += (f"M{a[0]:.1f} {a[1]:.1f}" if k == 0 else f" L{a[0]:.1f} {a[1]:.1f}") + f" Q{p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
    return o + " Z"


def arm(sh, el, wr, w1, w2, f1, f2, ol):
    """Рука одним контуром: плечо, локоть, запястье без шва на сгибе."""
    d = f"M{sh[0]:.1f} {sh[1]:.1f} L{el[0]:.1f} {el[1]:.1f} L{wr[0]:.1f} {wr[1]:.1f}"
    return (f'<path d="{d}" stroke="{ol}" stroke-width="{w1 + 2.8}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            f'<path d="M{sh[0]:.1f} {sh[1]:.1f} L{el[0]:.1f} {el[1]:.1f}" stroke="{f1}" stroke-width="{w1}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{el[0]:.1f} {el[1]:.1f} L{wr[0]:.1f} {wr[1]:.1f}" stroke="{f2}" stroke-width="{w2}" stroke-linecap="round" fill="none"/>')


def poly(pts, fill, ol, sw=1.6, r=7):
    return f'<path d="{_rounded(pts, r)}" fill="{fill}" stroke="{ol}" stroke-width="{sw}" stroke-linejoin="round"/>'


def shade(pts, mid, fill, op=.9, r=7):
    return f'<path d="{_rounded([(max(x, mid), y) for x, y in pts], r)}" fill="{fill}" opacity="{op}"/>'


def body(c, view, pose=None):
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
            r += limb((x, hip), (x, -16), 17, WHITE_S if depth_shade else WHITE, WHITE_OL)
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
    if pose:
        o += _posed_legs(c, view, pose, leg_colors(c))
    elif view in ("front", "back"):
        xs = (-11, 11)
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
    shw = 27 * sx; waw = 24 * sx
    if out in ("pants", "shorts"):
        hem = -116 if out == "pants" else -108
        pts = [(off - shw, sh_y), (off + shw, sh_y), (off + waw + 3, hem), (off - waw - 3, hem)]
        o += poly(pts, gar, garol) + shade(pts, off + 6 * sx, gars)
    elif out == "dress" and pose and pose.get("legs") and view == "side":   # свернувшись: подол накрывает поджатые бёдра
        a, b = pose["legs"][1]; kn, _ = _leg_joints(math.radians(a), math.radians(b), (0, -112))
        pts = [(off - shw, sh_y), (off + shw, sh_y), (kn[0] + 4, kn[1] - 16), (kn[0] + 12, kn[1] + 2), (kn[0] - 2, kn[1] + 16), (off - 22, -96)]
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
    if pose:
        o += _posed_arms(c, view, pose, far=True)
    elif view in ("front", "back"):
        for sg in (-1, 1):
            sh = (sg * (shw - 2), -197); el = (sg * (shw + 3), -158); wr = (sg * (shw + 2), -120)
            o += arm(sh, el, wr, 15, 14, gar, gars if sg > 0 else gar, garol)
            o += f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="7" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>'
    elif view == "three":
        sh = (off + 16, -197); el = (off + 19, -158); wr = (off + 18, -120)       # дальняя рука
        o += arm(sh, el, wr, 15, 14, gars, gars, garol)
        o += f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="6.5" fill="{sks}" stroke="{skol}" stroke-width="1.3"/>'
    else:
        sh = (off, -199); el = (off + 4, -158); wr = (off + 7, -119)
    return o


def body_front_arm(c, view, pose=None):
    """Ближняя рука рисуется поверх корпуса (для 3/4 и профиля)."""
    out = c["out"]; sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL))
    gar, garol = (BLACK, BLACK_OL) if out == "mama" else (WHITE, WHITE_OL)
    if pose:
        return _posed_arms(c, view, pose, far=False)
    if view == "three":
        sh = (-17, -197); el = (-21, -158); wr = (-18, -120)
    elif view == "side":
        sh = (0, -199); el = (5, -158); wr = (9, -119)
    else:
        return ""
    return (arm(sh, el, wr, 15, 14, gar, gar, garol) +
            f'<circle cx="{wr[0]}" cy="{wr[1] + 7}" r="7" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>')


def neck_num(num, cx, y, r, th0, size, flip=False, col="#24323f"):
    """Цифры на цилиндре шеи: каждая сжата по cos угла, на краю бледнеет и уходит за шею."""
    step = size * .5 / r; n = len(num); o = ""
    for i, d in enumerate(num[::-1] if flip else num):
        th = th0 + (i - (n - 1) / 2) * step
        c_ = math.cos(th)
        if c_ <= .12:
            continue
        x = cx + r * math.sin(th); a = min(1, (c_ - .12) / .45) * .85
        fx = "scale(-1 1)" if flip else ""
        o += (f'<g transform="translate({x:.2f} {y}) {fx} scale({c_:.3f} 1)"><text x="0" y="0" text-anchor="middle" '
              f'font-family="DejaVu Sans Mono, monospace" font-weight="700" font-size="{size}" fill="{col}" opacity="{a:.2f}">{d}</text></g>')
    return o


def char(name, view="front", emo="спокойствие", x=0, y=0, s=1.0, pose=None, flip=False, head_rot=0.0):
    """pose: dict(ph=фаза шага в радианах, run=False, arms=..., stand=True) — см. _gait. flip: смотреть влево."""
    c = CH[name]; k = c["k"] * s
    hx = {"front": 0, "back": 0, "three": 3, "side": 0}[view]
    dy = _gait(view, pose)[2] if pose else 0.0
    o = body(c, view, pose) + body_front_arm(c, view, pose)
    tilt = head_rot + (1.6 * math.sin(pose.get("ph", 0) * 2) if pose and pose.get("ph") is not None and not pose.get("stand") else 0)
    o += f'<g transform="translate({hx} -266) rotate({tilt:.2f} 0 40) scale(1.42)">{head(c, view, emo)}</g>'
    if c.get("num"):   # номер на ЛЕВОЙ стороне шеи (сторона самого героя), обёрнут вокруг круглой шеи
        # угол левой стороны шеи от зрителя в координатах рисунка; flip зеркалит рисунок, поэтому угол другой
        th_deg = {("front", False): 80, ("front", True): -80, ("three", False): 135, ("three", True): -45,
                  ("side", False): 0, ("side", True): 180, ("back", False): -75, ("back", True): 75}[(view, bool(flip))]
        cx = {"three": hx - 1, "side": -1, "back": 0, "front": 0}[view]
        o += neck_num(c["num"], cx, -205, 7.0, math.radians(th_deg), 4.8, flip)
    fl = "scale(-1 1)" if flip else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f}) {fl} translate(0 {dy:.1f})">{o}</g>'


# ---------- движение: суставы ног и рук, шаг без скольжения ----------
L_TH, L_SH, L_UA, L_FA = 50.0, 46.0, 39.0, 38.0


def stride_units(run=False):
    """Сколько единиц рисунка проходит фигура за полный цикл шага (2π), чтобы ступни не скользили."""
    A = math.radians(38 if run else 24)
    return 2 * 2 * (L_TH + L_SH) * math.sin(A) * .92


def _leg_joints(a, b, hip):
    kn = (hip[0] + L_TH * math.sin(a), hip[1] + L_TH * math.cos(a))
    an = (kn[0] + L_SH * math.sin(a - b), kn[1] + L_SH * math.cos(a - b))
    return kn, an


def _gait(view, pose):
    """Углы бёдер/коленей двух ног (дальняя, ближняя) и смещение корпуса вниз, чтобы опорная ступня стояла на земле."""
    if pose.get("legs"):                     # заданная поза ног (сидя, свернувшись): [(бедро, колено), (бедро, колено)] в градусах
        return [(math.radians(a), math.radians(b)) for a, b in pose["legs"]], 1.0, 0.0
    if pose.get("stand") or pose.get("ph") is None:
        return [(0, .05), (0, .05)], 1.0, 0.0
    run = pose.get("run", False); A = math.radians(38 if run else 24); ph = pose["ph"]
    legs = []
    for d in (0, math.pi):
        p = ph + d; a = A * math.sin(p)
        b = math.radians(6) + math.radians(85 if run else 32) * max(0.0, math.cos(p)) ** 1.5
        legs.append((a, b))
    if view in ("front", "back"):   # спереди/сзади: при беге корпус подпрыгивает на каждом шаге
        return legs, 1.0, (-8 * abs(math.sin(ph)) if run else 0.0)
    lowest = max(_leg_joints(a, b, (0, -112))[1][1] for a, b in legs)
    dy = -16 - lowest
    if run:
        dy -= 9 * abs(math.sin(ph))
    return legs, 1.0, dy


def leg_colors(c):
    out = c["out"]; sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL))
    if out == "pants":
        return (WHITE, WHITE_S, WHITE_OL, 17), (WHITE, WHITE_S, WHITE_OL, 16)
    if out == "shorts":
        return (WHITE, WHITE_S, WHITE_OL, 17), (sk, sks, skol, 13)
    if out == "dress":
        return (sk, sks, skol, 13), (sk, sks, skol, 13)
    return None, None


def _boot_at(an, ang, far, view):
    col = BOOT_S if far else BOOT
    if view in ("front", "back"):
        return f'<ellipse cx="{an[0]:.1f}" cy="{an[1] + 9:.1f}" rx="11" ry="8" fill="{col}" stroke="#5a381f" stroke-width="1.2"/>'
    L = 22 if view == "side" else 18
    x, y = an
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({-math.degrees(ang) * .5:.1f})">'
            f'<path d="M-8 -4 L8 -4 L9 2 C{L} 4 {L + 2} 14 {L - 2} 16 L-9 16 Z" fill="{col}" stroke="#5a381f" stroke-width="1.2" stroke-linejoin="round"/></g>')


def _posed_legs(c, view, pose, cols):
    thc, shc = cols; legs, _, _ = _gait(view, pose); o = ""
    fx = {"three": .8, "side": 1.0}.get(view, 0)
    if view in ("front", "back"):
        if pose.get("sit"):   # сидит за столом: ноги скрыты столом и сиденьем
            return ""
        for i, x in enumerate((-11, 11)):
            a, b = legs[i]; lift = 0 if pose.get("stand") or pose.get("ph") is None else (34 if pose.get("run") else 12) * max(0.0, math.sin(pose["ph"] + i * math.pi))
            an = (x * (1 - lift / 120), -16 - lift)   # поднятая нога: колено вверх, стопа под коленом
            if thc:
                mid = (x * (1 + lift / 60), -64 - lift * .7)
                o += arm((x, -112), mid, an, thc[3], shc[3], thc[0], shc[0], thc[2]) if thc[0] != shc[0] else limb((x, -112), an, thc[3], thc[0], thc[2])
            o += _boot_at(an, 0, False, view)
        return o
    hips = {"three": (8, -6), "side": (4, -3)}[view]
    for i in (0, 1):     # 0 дальняя (с тенью), 1 ближняя
        a, b = legs[i]; hip = (hips[i], -112)
        kn, an = _leg_joints(a, b, hip)
        kn = (hip[0] + (kn[0] - hip[0]) * fx, kn[1]); an = (hip[0] + (an[0] - hip[0]) * fx, an[1])
        far = i == 0
        if thc:
            tcol = thc[1] if far else thc[0]; scol = shc[1] if far else shc[0]
            if c["out"] == "dress":
                o += arm((hip[0], -92), kn, an, 13, 13, scol, scol, shc[2])
            elif c["out"] == "shorts":
                o += arm(hip, kn, an, 13, 13, scol, scol, shc[2])
                mid = (hip[0] + (kn[0] - hip[0]) * .45, hip[1] + (kn[1] - hip[1]) * .45)
                o += limb(hip, mid, 17, tcol, thc[2])
            else:
                o += arm(hip, kn, an, 17, 16, tcol, scol, thc[2])
        o += _boot_at(an, a - b, far, view)
    return o


def _posed_arms(c, view, pose, far):
    """Руки: вращение от плеча, сгиб только вперёд в локте, кисть за предплечьем. Мах противоположен ноге."""
    out = c["out"]; sk, sks, skol = c.get("skin", (SKIN, SKIN_S, SKIN_OL)); mama = out == "mama"
    gar, gars, garol = (BLACK, BLACK_S, BLACK_OL) if mama else (WHITE, WHITE_S, WHITE_OL)
    run = pose.get("run", False); ph = pose.get("ph"); A = math.radians(38 if run else 24)
    moving = ph is not None and not pose.get("stand")
    def ang(i):
        if pose.get("arms") and pose["arms"][i] is not None:
            aa, eb = pose["arms"][i]; return math.radians(aa), math.radians(eb)
        if not moving:
            return math.radians(3), math.radians(8)
        return -A * .85 * math.sin(ph + i * math.pi), math.radians(80 if run else 16)
    def draw(sh, aa, eb, fx, fill, shf, hand_sk):
        el = (sh[0] + L_UA * math.sin(aa) * fx, sh[1] + L_UA * math.cos(aa))
        wr = (el[0] + L_FA * math.sin(aa + eb) * fx, el[1] + L_FA * math.cos(aa + eb))
        hd = (wr[0] + 7 * math.sin(aa + eb) * fx, wr[1] + 7 * math.cos(aa + eb))
        return arm(sh, el, wr, 15, 14, fill, shf, garol) + f'<circle cx="{hd[0]:.1f}" cy="{hd[1]:.1f}" r="7" fill="{hand_sk}" stroke="{skol}" stroke-width="1.3"/>'
    if view in ("front", "back"):
        if not far:
            return ""
        o = ""
        for i, sg in enumerate((-1, 1)):
            aa, eb = ang(i)
            # спереди мах рук виден как укорочение; поднятая рука (aa > 60°) разворачивается в сторону
            if abs(math.degrees(aa)) > 50:
                o += draw((sg * 25, -197), aa * -sg, eb * -sg, 1.0, gar, gars if sg > 0 else gar, sk)
            elif run and moving and not (pose.get("arms") and pose["arms"][i] is not None):   # бег спереди: локти согнуты, руки работают попеременно
                f_ = max(0.0, math.sin(ph + i * math.pi)); sh = (sg * 25, -197)
                el = (sg * 34, -160 + 8 * (1 - f_)); wr = (sg * (28 - 10 * f_), -132 - 34 * f_)
            else:
                sh = (sg * 25, -197); el = (sg * 30, -158 + 6 * (1 - math.cos(aa))); wr = (sg * 29, -120 + 14 * (1 - math.cos(aa + eb)) - 10 * abs(math.sin(eb)))
            if abs(math.degrees(aa)) <= 50:
                o += arm(sh, el, wr, 15, 14, gar, gars if sg > 0 else gar, garol) + f'<circle cx="{wr[0]:.1f}" cy="{wr[1] + 7:.1f}" r="7" fill="{sk}" stroke="{skol}" stroke-width="1.3"/>'
        return o
    fx = .8 if view == "three" else 1.0
    if far:
        aa, eb = ang(0); sh = (19, -197) if view == "three" else (2, -199)
        return draw(sh, aa, eb, fx, gars, gars, sks)
    aa, eb = ang(1); sh = (-17, -197) if view == "three" else (0, -199)
    return draw(sh, aa, eb, fx, gar, gar, sk)


def sheet():
    names = [n for n in CH if n != "Конни"]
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
