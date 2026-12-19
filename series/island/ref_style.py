#!/usr/bin/env python3
"""Рисовка по референсу «Поля»: свет в два тона (тёплый свет, индиговая тень), без чёрного контура, мягкие градиенты,
светлая кромка по краю силуэта, глубина резкости. Герой: красная толстовка, тёмные растрёпанные волосы.
Здесь: палитры, текст, размытие, герой во весь рост (обычный и «Маугли»), кисть руки, телефон."""
import math, random

W, H = 1080, 1920
FONT = "'Inter Display', Inter, 'DejaVu Sans', sans-serif"

# палитра острова: тёплый закатный свет и индиговые тени
SUN = "#ffe6b8"; WARM = "#f2c98c"; PEACH = "#e8a874"; DUSK = "#c87a6a"
IND = "#2a2850"; IND2 = "#3e3a70"; IND3 = "#5a5490"; DEEP = "#16142e"
SKIN_L, SKIN, SKIN_D = "#f0c6a0", "#d89c78", "#6e4a5e"
RED_L, RED, RED_D = "#e0563e", "#b8322a", "#5a1e34"
HAIR, HAIR_L = "#1e1824", "#4a3a4a"
JEAN_L, JEAN, JEAN_D = "#5a76a8", "#3a5080", "#1e2448"


def uid(p, _c=[0]):
    _c[0] += 1; return f"{p}{_c[0]}"


def lin(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in [(st + (None,))[:3] for st in stops])
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(id_, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in [(st + (None,))[:3] for st in stops])
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def blur(id_, sd):
    return f'<filter id="{id_}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{sd}" edgeMode="duplicate"/></filter>'


def rimf(id_, col=SUN, dx=-4, dy=2, op=.85):
    """Светлая кромка со стороны света и мягкая индиговая тень с другой стороны, без контура."""
    return (f'<filter id="{id_}" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="erode" radius="2" result="i"/>'
            f'<feOffset in="i" dx="{dx}" dy="{dy}" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="e"/>'
            f'<feFlood flood-color="{col}" flood-opacity="{op}"/><feComposite in2="e" operator="in" result="r"/>'
            f'<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="r"/></feMerge></filter>')


def caption(text, y=1240, size=78):
    """Подпись как в референсе: белые узкие жирные буквы, мягкая тень, без жирной обводки; *слово* выделяется тёплым."""
    parts = text.split("*")
    sp = "".join(f'<tspan fill="{"#ffd28a" if k % 2 else "#ffffff"}">{p}</tspan>' for k, p in enumerate(parts) if p)
    n = len(text.replace("*", "")); sc = min(1.0, 900 / (n * size * 0.5))
    return (f'<g transform="translate(540 {y}) scale({0.82 * sc:.3f} {sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="{size}" '
            f'letter-spacing="1" style="paint-order:stroke" stroke="#000" stroke-opacity=".35" stroke-width="6">{sp}</text></g>')


def bignum(text, x=540, y=520, size=300, col="#2a2850", op=.9, sub=None):
    s = f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="{size}" fill="{col}" opacity="{op}" transform="translate({x} 0) scale(.82 1) translate({-x} 0)">{text}</text>'
    if sub:
        s += f'<text x="{x}" y="{y + 70}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" letter-spacing="14" fill="{col}" opacity="{op}">{sub}</text>'
    return s


def svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>{body}</svg>'


# ---------- кисть руки (вид сбоку/сверху), держит предмет ----------
def hand(x, y, s=1.0, rot=0.0, skin=(SKIN_L, SKIN, SKIN_D), dirt=0.0, sleeve=RED, sleeve_d=RED_D, torn=False):
    """Правая кисть снизу кадра, держит предмет большим пальцем сверху. Возвращает (svg_под_предметом, svg_над_предметом)."""
    g = uid("hg"); g2 = uid("hs")
    defs = (lin(g, [(0, skin[0]), (.55, skin[1]), (1, skin[2])], 1, 0, 0, 1) + lin(g2, [(0, sleeve), (1, sleeve_d)], 0, 0, 1, 0))
    T = f'transform="translate({x} {y}) rotate({rot}) scale({s})"'
    # предплечье и рукав
    under = (f'<defs>{defs}</defs><g {T}>'
             f'<path d="M-120 520 C-110 380 -60 250 -20 170 L90 190 C70 280 60 400 70 520 Z" fill="url(#{g})"/>'
             f'<path d="M-160 620 C-150 470 -120 380 -100 340 L110 360 C100 420 100 520 110 620 Z" fill="url(#{g2})"/>'
             + (f'<path d="M-100 340 l20 18 l18 -14 l22 20 l16 -12 l26 16 l18 -10 l30 14 l20 -8 L110 360 Z" fill="{sleeve_d}"/>' if torn else
                f'<path d="M-104 338 C-20 356 40 364 112 360" fill="none" stroke="{sleeve_d}" stroke-width="14"/>')
             # ладонь и пальцы, обхватывающие предмет снизу
             + f'<path d="M-40 190 C-90 120 -96 40 -70 -10 L120 -20 C150 40 140 140 100 200 Z" fill="url(#{g})"/>'
             + "".join(f'<path d="M{-60 + i * 46} {-10 + i * 4} C{-80 + i * 46} {-60} {-70 + i * 46} {-110} {-40 + i * 46} {-120} C{-20 + i * 46} {-122} {-10 + i * 46} {-100} {-14 + i * 46} {-60} L{-10 + i * 46} {0} Z" fill="url(#{g})"/>'
                       f'<path d="M{-44 + i * 46} {-112} q10 -4 18 4" fill="none" stroke="{skin[0]}" stroke-width="5" stroke-linecap="round" opacity=".8"/>'
                       for i in range(4))
             + "</g>")
    # большой палец поверх предмета
    over = (f'<g {T}><path d="M-60 120 C-130 60 -150 -40 -110 -90 C-96 -108 -70 -104 -66 -84 C-64 -40 -40 20 0 70 Z" fill="url(#{g})"/>'
            f'<path d="M-116 -86 q12 -10 30 -2" fill="none" stroke="{skin[0]}" stroke-width="6" stroke-linecap="round" opacity=".85"/>'
            + (f'<path d="M-50 150 q20 -10 50 4 M10 80 q30 -6 50 10" fill="none" stroke="#5a3e2e" stroke-width="10" opacity="{dirt:.2f}" stroke-linecap="round"/>' if dirt else "")
            + "</g>")
    return under, over


def phone(x, y, s=1.0, rot=0.0, screen=""):
    """Телефон с экраном; screen: svg в координатах экрана 300x600."""
    cid = uid("pc")
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><rect x="-170" y="-330" width="340" height="660" rx="46" fill="#121218"/>'
            f'<rect x="-170" y="-330" width="340" height="660" rx="46" fill="none" stroke="#5a5a6a" stroke-width="4"/>'
            f'<clipPath id="{cid}"><rect x="-150" y="-300" width="300" height="600" rx="30"/></clipPath><g clip-path="url(#{cid})"><g transform="translate(-150 -300)">{screen}</g></g>'
            f'<rect x="-40" y="-318" width="80" height="12" rx="6" fill="#222230"/></g>')


# ---------- герой во весь рост (фронт) в стиле референса ----------
def hero(x, y, h=1500, mowgli=False, wind=0.0, t=0.0, light="right", blood=False, face="calm", arms_up=False, extra=""):
    """Ступни в (x, y), рост h пикселей. Пропорции ~7.5 голов. mowgli: рваная толстовка без левого рукава ниже локтя,
    повязка на лбу из того же красного рукава, грязь, закатанные рваные джинсы, босиком."""
    k = h / 1000.0; ids = {n: uid(n) for n in ("sk", "rd", "jn", "hr", "rim", "ft")}
    sg = 1 if light == "right" else -1
    # плоская 2D-заливка: основной цвет и тень одним тоном с чёткой границей (как в референсе), без объёмного градиента
    defs = (lin(ids["sk"], [(0, SKIN), (.62, SKIN), (.62, "#b88068"), (1, "#b88068")], .5 + .5 * sg, 0, .5 - .5 * sg, 0)
            + lin(ids["rd"], [(0, RED), (.64, RED), (.64, "#8e2430"), (1, "#8e2430")], .5 + .5 * sg, 0, .5 - .5 * sg, 0)
            + lin(ids["jn"], [(0, JEAN), (.62, JEAN), (.62, "#2a3a68"), (1, "#2a3a68")], .5 + .5 * sg, 0, .5 - .5 * sg, 0)
            + lin(ids["hr"], [(0, HAIR), (1, HAIR)], 0, 0, 0, 1)
            + rimf(ids["rim"], SUN, -4 * sg, 1, .9))
    wv = wind * math.sin(t * 2.3)
    s = ""
    # тень на песке
    s += f'<ellipse cx="0" cy="0" rx="150" ry="18" fill="{DEEP}" opacity=".35"/>'
    # ноги: бедро шире, колено уже с мягким выступом, икра, тонкая щиколотка; джинсы собираются складками у колена и щиколотки
    for sgn in (-1, 1):
        hx = 44 * sgn
        o = lambda v: hx + v * sgn  # наружная сторона ноги — по знаку
        leg = (f"M{o(-46)} -470 C{o(-50)} -400 {o(-44)} -320 {o(-36)} -262 "     # внутренняя линия бедра
               f"C{o(-34)} -246 {o(-36)} -232 {o(-32)} -214 "                     # колено внутри
               f"C{o(-30)} -160 {o(-26)} -100 {o(-20)} -52 "                      # голень внутри
               f"L{o(22)} -52 C{o(30)} -110 {o(40)} -170 {o(36)} -214 "           # икра снаружи
               f"C{o(40)} -232 {o(42)} -248 {o(38)} -264 "                        # колено снаружи
               f"C{o(48)} -330 {o(52)} -410 {o(48)} -470 Z")
        if mowgli:
            # закатанные до середины голени рваные джинсы, голая голень и ступня
            jean = (f"M{o(-46)} -470 C{o(-50)} -400 {o(-44)} -320 {o(-36)} -262 C{o(-34)} -246 {o(-36)} -232 {o(-32)} -214 "
                    f"C{o(-31)} -190 {o(-30)} -175 {o(-29)} -160 L{o(38)} -160 C{o(38)} -190 {o(37)} -200 {o(36)} -214 "
                    f"C{o(40)} -232 {o(42)} -248 {o(38)} -264 C{o(48)} -330 {o(52)} -410 {o(48)} -470 Z")
            s += f'<path d="{leg}" fill="url(#{ids["sk"]})"/>'
            s += f'<path d="{jean}" fill="url(#{ids["jn"]})"/>'
            s += f'<path d="M{o(-31)} -168 L{o(39)} -168 L{o(40)} -150 L{o(-30)} -150 Z" fill="{JEAN_L}"/>'   # подвёрнутая манжета
            s += f'<path d="M{o(-30)} -150 l8 8 l8 -6 l8 8 l9 -7 l9 8 l9 -6 l9 7 l8 -8" fill="none" stroke="{JEAN_D}" stroke-width="3"/>'
            s += f'<path d="M{o(-26)} -262 C{o(-10)} -276 {o(20)} -276 {o(32)} -258 C{o(24)} -238 {o(-14)} -236 {o(-26)} -262 Z" fill="url(#{ids["sk"]})"/>'  # дыра на колене
            s += f'<path d="M{o(-26)} -262 l6 -6 l6 4 l7 -6 l7 5 l7 -6 l7 5 l7 -4" fill="none" stroke="#e8e0d0" stroke-width="2.5"/>'
            s += f'<path d="M{o(-20)} -120 q{20 * sgn} 6 {38 * sgn} 0 M{o(-14)} -80 q{16 * sgn} 6 {30 * sgn} -2" fill="none" stroke="#5a3e2e" stroke-width="6" opacity=".35"/>'
            # ступня босая: пятка, свод, пальцы
            s += (f'<path d="M{o(-20)} -54 C{o(-24)} -20 {o(-16)} -2 {o(0)} 0 L{o(54)} 0 C{o(66)} -2 {o(66)} -14 {o(54)} -20 C{o(40)} -26 {o(28)} -34 {o(22)} -54 Z" fill="url(#{ids["sk"]})"/>'
                  + "".join(f'<circle cx="{o(34 + j * 7)}" cy="-6" r="{5 - j * .6:.1f}" fill="{SKIN}"/>' for j in range(4)))
        else:
            s += f'<path d="{leg}" fill="url(#{ids["jn"]})"/>'
            s += f'<path d="M{o(-30)} -240 q{30 * sgn} 10 {62 * sgn} -2 M{o(-28)} -226 q{26 * sgn} 6 {54 * sgn} 0" fill="none" stroke="{JEAN_D}" stroke-width="4" opacity=".6"/>'  # складки у колена
            s += f'<path d="M{o(-22)} -92 q{24 * sgn} 8 {44 * sgn} 0 M{o(-22)} -74 q{22 * sgn} 6 {44 * sgn} 0" fill="none" stroke="{JEAN_D}" stroke-width="4" opacity=".6"/>'    # гармошка у щиколотки
            s += f'<path d="M{o(4)} -460 L{o(2)} -60" fill="none" stroke="{JEAN_L}" stroke-width="3" opacity=".5"/>'   # боковой шов
            s += (f'<path d="M{o(-28)} -56 L{o(30)} -56 C{o(38)} -40 {o(60)} -26 {o(66)} -12 L{o(66)} 0 L{o(-28)} 0 Z" fill="#f0eee8"/>'
                  f'<path d="M{o(-28)} -6 L{o(66)} -6 L{o(66)} 0 L{o(-28)} 0 Z" fill="#c8c4bc"/><path d="M{o(-14)} -44 l{30 * sgn} 0 M{o(-12)} -34 l{30 * sgn} 0" stroke="#9a968e" stroke-width="3"/>')
    # толстовка: свободная, подол на резинке собирается, карман-кенгуру, шнурки, складки; у Маугли рваная и в пятнах
    if mowgli:
        xs = list(range(-118, 119, 18)); hem = " ".join(f"L{x_} {-440 + (12 if i % 2 else -4)}" for i, x_ in enumerate(xs))
    else:
        hem = "C-110 -436 -60 -432 0 -432 C60 -432 110 -436 118 -440"
    s += (f'<path d="M-46 -866 C-100 -860 -128 -836 -132 -792 C-132 -700 -124 -580 -128 -500 C-130 -476 -126 -456 -118 -444 {hem} '
          f'C126 -456 130 -476 128 -500 C124 -580 132 -700 132 -792 C128 -836 100 -860 46 -866 Z" fill="url(#{ids["rd"]})"/>')
    if not mowgli:
        s += f'<path d="M-118 -470 C-60 -462 60 -462 118 -470 L118 -442 C60 -434 -60 -434 -118 -442 Z" fill="{RED_D}" opacity=".55"/>'   # резинка
        s += "".join(f'<line x1="{x_}" y1="-466" x2="{x_}" y2="-440" stroke="{RED_D}" stroke-width="2" opacity=".6"/>' for x_ in range(-110, 112, 12))
    s += f'<path d="M-78 -620 L78 -620 L98 -500 L-98 -500 Z" fill="{RED}" opacity=".9"/><path d="M-78 -620 Q-96 -570 -98 -500 M78 -620 Q96 -570 98 -500" fill="none" stroke="{RED_D}" stroke-width="5"/>'
    s += f'<path d="M-78 -620 L78 -620" stroke="{RED_D}" stroke-width="4" opacity=".7"/>'
    s += f'<path d="M-40 -760 Q-28 -690 -44 -630 M48 -748 Q38 -680 54 -628 M-118 -560 Q-104 -520 -112 -486 M118 -560 Q104 -520 112 -486" fill="none" stroke="{RED_D}" stroke-width="5" opacity=".5"/>'
    s += f'<path d="M-96 -800 Q-112 -790 -128 -760 M96 -800 Q112 -790 128 -760" fill="none" stroke="{RED_D}" stroke-width="4" opacity=".6"/>'  # плечевые швы
    for sgn in (-1, 1):  # шнурки капюшона
        s += f'<path d="M{18 * sgn} -836 C{20 * sgn} -800 {14 * sgn} -770 {20 * sgn} -730" fill="none" stroke="#f0ece4" stroke-width="5" stroke-linecap="round"/><rect x="{18 * sgn - 4}" y="-734" width="8" height="16" rx="3" fill="#c8c4bc"/>'
    if mowgli:
        for hx_, hy_, r_ in ((-62, -690, 20), (60, -560, 15), (-30, -520, 11)):
            s += (f'<path d="M{hx_ - r_} {hy_} l{r_ * .4} {-r_ * .8} l{r_ * .5} {r_ * .3} l{r_ * .6} {-r_ * .4} l{r_ * .4} {r_ * .9} l{-r_ * .6} {r_ * .5} l{-r_ * .7} {-r_ * .2} Z" fill="url(#{ids["sk"]})"/>'
                  f'<path d="M{hx_ - r_} {hy_} l{r_ * .4} {-r_ * .8} l{r_ * .5} {r_ * .3} l{r_ * .6} {-r_ * .4} l{r_ * .4} {r_ * .9}" fill="none" stroke="{RED_D}" stroke-width="3"/>')
        s += f'<ellipse cx="40" cy="-700" rx="34" ry="14" fill="#4a2e26" opacity=".25"/><ellipse cx="-70" cy="-540" rx="26" ry="12" fill="#4a2e26" opacity=".22"/>'
    # капюшон за шеей
    s += f'<path d="M-92 -856 C-100 -910 -60 -930 0 -930 C60 -930 100 -910 92 -856 C60 -830 -60 -830 -92 -856 Z" fill="{RED_D}"/>'
    # руки: плечо скруглено, локоть чуть согнут, предплечье сужается; левая у Маугли голая ниже локтя (рукав ушёл на повязку)
    for sgn in ((-1, 1) if not arms_up else ()):
        sh = 122 * sgn
        up = (f'M{sh - 30 * sgn} -836 C{sh + 20 * sgn} -836 {sh + 40 * sgn} -800 {sh + 40 * sgn} -760 C{sh + 42 * sgn} -700 {sh + 36 * sgn} -650 {sh + 34 * sgn} -610 '
              f'L{sh - 16 * sgn} -606 C{sh - 18 * sgn} -660 {sh - 24 * sgn} -720 {sh - 30 * sgn} -836 Z')
        s += f'<path d="{up}" fill="url(#{ids["rd"]})"/>'
        fo = (f'M{sh - 16 * sgn} -610 L{sh + 34 * sgn} -614 C{sh + 32 * sgn} -560 {sh + 26 * sgn} -500 {sh + 22 * sgn} -462 L{sh - 8 * sgn} -462 C{sh - 12 * sgn} -500 {sh - 16 * sgn} -560 {sh - 16 * sgn} -610 Z')
        bare = mowgli and sgn < 0
        s += f'<path d="{fo}" fill="url(#{ids["sk" if bare else "rd"]})"/>'
        if bare:
            s += f'<path d="M{sh - 18 * sgn} -612 l8 14 l9 -12 l9 14 l9 -12 l9 14 l8 -14" fill="{RED}" stroke="{RED_D}" stroke-width="3"/>'
        else:
            s += f'<path d="M{sh - 10 * sgn} -476 L{sh + 24 * sgn} -478 L{sh + 23 * sgn} -458 L{sh - 9 * sgn} -456 Z" fill="{RED_D}"/>'
        hx0 = sh + 7 * sgn
        s += (f'<path d="M{hx0 - 18} -460 C{hx0 - 26} -420 {hx0 - 22} -384 {hx0 - 6} -372 C{hx0 + 8} -366 {hx0 + 22} -380 {hx0 + 22} -410 C{hx0 + 22} -432 {hx0 + 18} -450 {hx0 + 16} -460 Z" fill="url(#{ids["sk"]})"/>'
              f'<path d="M{hx0 - 20 * sgn} -452 C{hx0 - 34 * sgn} -430 {hx0 - 34 * sgn} -412 {hx0 - 24 * sgn} -404" fill="none" stroke="{SKIN}" stroke-width="12" stroke-linecap="round"/>'
              + "".join(f'<path d="M{hx0 - 10 + i * 8} -400 L{hx0 - 9 + i * 8} -378" stroke="{SKIN_D}" stroke-width="2.4" opacity=".5" stroke-linecap="round"/>' for i in range(4)))
    s += head(-960, ids, mowgli=mowgli, wv=wv, face=face, blood=blood) + extra
    return (f'<g transform="translate({x} {y}) scale({k:.4f})"><defs>{defs}</defs><g filter="url(#{ids["rim"]})">{s}</g></g>')


def head(hy, ids, mowgli=False, wv=0.0, face="calm", blood=False):
    """Голова в манере референса: череп шире у висков, скулы, мягкий подбородок; глаза тёмным миндалём с веком,
    нос тенью, губы; густая растрёпанная шевелюра крупными прядями со светлыми бликами, чёлка набок, пряди на ветру."""
    s = f'<path d="M-24 {hy + 70} L24 {hy + 70} L28 {hy + 120} L-28 {hy + 120} Z" fill="url(#{ids["sk"]})"/>'   # шея
    s += f'<path d="M-24 {hy + 96} Q0 {hy + 112} 24 {hy + 96} L24 {hy + 110} Q0 {hy + 124} -24 {hy + 110} Z" fill="{SKIN_D}" opacity=".35"/>'
    # уши
    for sg in (-1, 1):
        s += f'<path d="M{56 * sg} {hy + 2} C{70 * sg} {hy - 6} {74 * sg} {hy + 26} {58 * sg} {hy + 34} Z" fill="{SKIN}"/>'
    # лицо: виски, скулы, сужение к подбородку
    face_d = (f"M0 {hy - 84} C38 {hy - 84} 60 {hy - 58} 60 {hy - 16} C60 {hy + 14} 54 {hy + 40} 40 {hy + 60} "
              f"C28 {hy + 76} 14 {hy + 84} 0 {hy + 84} C-14 {hy + 84} -28 {hy + 76} -40 {hy + 60} C-54 {hy + 40} -60 {hy + 14} -60 {hy - 16} C-60 {hy - 58} -38 {hy - 84} 0 {hy - 84} Z")
    s += f'<path d="{face_d}" fill="url(#{ids["sk"]})"/>'
    s += f'<path d="M-50 {hy + 30} C-40 {hy + 56} -20 {hy + 74} 0 {hy + 78}" fill="none" stroke="{SKIN_D}" stroke-width="10" opacity=".18"/>'   # тень на скуле
    ey = hy + 4
    brow_in = {"calm": 0, "sad": -6, "tired": -2, "shock": -10}.get(face, 0)
    for sg in (-1, 1):
        ex = 23 * sg
        ec = uid("ec")
        s += (f'<clipPath id="{ec}"><path d="M{ex - 14} {ey + 1} Q{ex} {ey - 10} {ex + 14} {ey + 1} Q{ex} {ey + 8} {ex - 14} {ey + 1} Z"/></clipPath>'
              f'<path d="M{ex - 14} {ey + 1} Q{ex} {ey - 10} {ex + 14} {ey + 1} Q{ex} {ey + 8} {ex - 14} {ey + 1} Z" fill="#f2ebe2"/>'            # белок
              f'<g clip-path="url(#{ec})"><circle cx="{ex + 1 * sg}" cy="{ey - 1}" r="7.5" fill="#6a4630"/><circle cx="{ex + 1 * sg}" cy="{ey - 1}" r="3.6" fill="#1a1012"/>'
              f'<path d="M{ex - 14} {ey - 4} Q{ex} {ey - 12} {ex + 14} {ey - 4} L{ex + 14} {ey - 10} L{ex - 14} {ey - 10} Z" fill="{SKIN_D}" opacity=".35"/></g>'
              f'<circle cx="{ex + 3.5 * sg}" cy="{ey - 3.5}" r="1.8" fill="#fff" opacity=".9"/>'
              f'<path d="M{ex - 15} {ey + 1} Q{ex} {ey - 11} {ex + 15} {ey + 1}" fill="none" stroke="#24161a" stroke-width="3.6" stroke-linecap="round"/>'       # веко с ресницами
              f'<path d="M{ex - 17 * sg} {ey - 18 + (brow_in if sg < 0 else 0) * (-1 if face == "sad" else 1)} Q{ex} {ey - 25} {ex + 17 * sg} {ey - 19 + (brow_in if sg > 0 else 0)}" fill="none" stroke="{HAIR}" stroke-width="7" stroke-linecap="round"/>')
        if face in ("tired", "sad"):
            s += f'<path d="M{ex - 11} {ey + 9} Q{ex} {ey + 14} {ex + 11} {ey + 9}" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".45"/>'
    s += f'<path d="M3 {ey + 2} C6 {ey + 18} 12 {ey + 28} 6 {ey + 34} C2 {ey + 37} -6 {ey + 36} -9 {ey + 33}" fill="none" stroke="{SKIN_D}" stroke-width="4" opacity=".55" stroke-linecap="round"/>'
    s += f'<path d="M-1 {ey + 14} C3 {ey + 22} 4 {ey + 28} 1 {ey + 32} L-6 {ey + 32} C-4 {ey + 24} -3 {ey + 18} -1 {ey + 14} Z" fill="{SKIN_D}" opacity=".18"/>'
    my = ey + 50
    s += f'<path d="M-15 {my} Q0 {my + (-2 if face in ("sad", "tired") else 3)} 15 {my}" fill="none" stroke="#7a3e44" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M-9 {my + 9} Q0 {my + 13} 9 {my + 9}" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".35"/>'
    if mowgli:
        rnd = random.Random(3)
        s += "".join(f'<circle cx="{rnd.uniform(-44, 44):.0f}" cy="{hy + rnd.uniform(40, 80):.0f}" r="1.1" fill="{HAIR}" opacity=".28"/>' for _ in range(110))   # щетина
        s += f'<path d="M-48 {ey + 22} q12 6 22 -2 M30 {ey - 40} q10 6 18 0 M20 {ey + 30} q10 4 18 -2" fill="none" stroke="#6a4e3e" stroke-width="5" opacity=".25" stroke-linecap="round"/>'
    if blood:
        s += f'<path d="M30 {ey - 30} C24 {ey - 14} 30 {ey + 6} 36 {ey + 14} C40 {ey} 40 {ey - 18} 34 {ey - 30} Z" fill="#a01c28" opacity=".9"/>'
    # шевелюра: силуэт крупными прядями (выходит за голову), объём сверху, бакенбарды
    rnd = random.Random(11)
    pts = []
    for i in range(15):
        a_ = math.radians(168 + i * (204 / 14))
        r_ = 84 + (14 if i % 2 else -2) + rnd.uniform(-4, 6) + (8 if 4 < i < 10 else 0)
        sway = wv * 10 * (1 - abs(i - 7) / 7)
        pts.append((r_ * math.cos(a_) * 0.95 + sway, hy - 20 + r_ * math.sin(a_) * 0.98))
    hair_d = f"M-62 {hy + 30} "
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        cx_, cy_ = (x1 + x2) / 2 * 1.12, (y1 + y2) / 2 - 10 - (hy - 20) * 0.0
        hair_d += f"Q{cx_:.1f} {(y1 + y2) / 2 - 12:.1f} {x2:.1f} {y2:.1f} "
    hair_d += f"L62 {hy + 30} L58 {hy - 18} "
    # чёлка: пряди набок, кончики заострены, справа налево
    fr = [(52, hy - 40), (38, hy - 22), (34, hy - 50), (16, hy - 26), (12, hy - 54), (-8, hy - 30), (-12, hy - 56), (-32, hy - 32), (-36, hy - 54), (-56, hy - 30), (-58, hy - 16)]
    for (fx, fy) in fr:
        hair_d += f"L{fx + wv * 6 * (fy < hy - 40):.1f} {fy:.1f} "
    hair_d += "Z"
    s += f'<path d="{hair_d}" fill="url(#{ids["hr"]})"/>'
    # блики и внутренние пряди
    for i in range(7):
        x0 = -44 + i * 15; y0 = hy - 92 + abs(i - 3) * 6
        s += f'<path d="M{x0} {y0} Q{x0 + 8 + wv * 6:.1f} {y0 + 22} {x0 - 4} {y0 + 44}" fill="none" stroke="{HAIR_L}" stroke-width="{5 if i % 2 else 3}" stroke-linecap="round" opacity=".7"/>'
    s += f'<path d="M-30 {hy - 92} Q0 {hy - 104} 34 {hy - 90}" fill="none" stroke="{HAIR_L}" stroke-width="5" stroke-linecap="round" opacity=".35"/>'
    # пряди, которые треплет ветер
    for i, (bx, by, L) in enumerate(((-34, hy - 96, 30), (4, hy - 104, 36), (38, hy - 92, 26))):
        ex_ = bx + L * 0.8 + wv * 18; ey_ = by - L * 0.1 + 6
        s += f'<path d="M{bx - 10} {by + 10} Q{(bx + ex_) / 2:.1f} {by - L * .32:.1f} {ex_:.1f} {ey_:.1f} Q{(bx + ex_) / 2 + 2:.1f} {by - L * .05:.1f} {bx + 10} {by + 12} Z" fill="url(#{ids["hr"]})"/>'
    if mowgli:  # повязка из красного рукава поверх лба, концы узла треплет ветер, пятно крови
        s += (f'<path d="M-64 {hy - 34} C-30 {hy - 48} 30 {hy - 48} 64 {hy - 34} L62 {hy - 12} C30 {hy - 24} -30 {hy - 24} -62 {hy - 12} Z" fill="url(#{ids["rd"]})"/>'
              f'<path d="M-30 {hy - 40} q30 -6 60 0" fill="none" stroke="{RED_L}" stroke-width="4" opacity=".6"/>'
              f'<path d="M-64 {hy - 26} C-84 {hy - 26 + wv * 6:.1f} -100 {hy - 14 + wv * 10:.1f} -108 {hy + 6 + wv * 12:.1f} L-94 {hy + 10 + wv * 10:.1f} C-86 {hy - 4} -76 {hy - 14} -62 {hy - 16} Z" fill="{RED_D}"/>'
              f'<path d="M-62 {hy - 20} C-78 {hy - 8} -86 {hy + 10 + wv * 6:.1f} -84 {hy + 30 + wv * 8:.1f} L-72 {hy + 28} C-72 {hy + 10} -66 {hy - 4} -60 {hy - 12} Z" fill="{RED}"/>'
              f'<ellipse cx="26" cy="{hy - 28}" rx="13" ry="7" fill="#6a1420" opacity=".75"/>')
    return s
