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


PLANE = ('<path d="M-300 -14 C-200 -22 100 -26 260 -18 C300 -16 320 -6 322 0 C320 8 300 16 260 18 C100 24 -200 20 -300 12 Z" fill="#1e1c3a"/>'
         '<path d="M-10 -16 L-140 -190 L-90 -192 L70 -18 Z M-10 16 L-120 150 L-76 150 L70 18 Z" fill="#1e1c3a"/>'
         '<path d="M-250 -14 L-300 -110 L-268 -112 L-200 -14 Z M-250 12 L-286 70 L-262 70 L-210 12 Z" fill="#1e1c3a"/>'
         '<ellipse cx="-60" cy="-74" rx="40" ry="14" transform="rotate(-50 -60 -74)" fill="#2a2850"/><ellipse cx="-50" cy="70" rx="36" ry="12" transform="rotate(50 -50 70)" fill="#2a2850"/>'
         '<path d="M-280 -12 C-100 -22 120 -24 300 -10" fill="none" stroke="#ffb27a" stroke-width="3" opacity=".55"/>')


def turb_level(t, b):
    """Сила тряски: с фразы «Турбулентность» нарастает, идёт толчками."""
    tc = b[4][1][0]
    if t < tc:
        return 0.0
    return ss(min(1.0, (t - tc) / 0.35)) * (0.55 + 0.45 * abs(math.sin(t * 2.3) * math.sin(t * 1.1 + 0.7)))


def s02(t, b, u):
    I = turb_level(t, b)
    B.TURB[:] = [16 * I * math.sin(t * 37), 20 * I * math.sin(t * 29 + 1), 2.8 * I * math.sin(t * 23)]
    sv, r, z = wrap_static(B.s02, (1.0, 1.08), (-1, 1.5))(t, b, u)
    B.TURB[:] = [0.0, 0.0, 0.0]
    dx, dy = 9 * I * math.sin(t * 43 + 2), 11 * I * math.sin(t * 31)
    i0 = sv.index(">", sv.index("</defs>")) + 1 if "</defs>" in sv else sv.index(">") + 1
    sv = sv[:i0] + f'<g transform="translate({dx:.1f} {dy:.1f})">' + sv[i0:sv.rfind("</svg>")] + "</g></svg>"
    return sv, r + 1.4 * I * math.sin(t * 27), z + 0.012 * I


def s03(t, b, u):
    """«Свет погас. Удар.» Самолёт пикирует сквозь облака: облака несутся назад, ветер срывается с крыльев
    и корпуса полосами, внизу открывается море, удар о воду, всплеск, темнота."""
    t0, ti, t1 = b[1], b[4][1][0], b[2]
    rnd = random.Random(31)
    ang = 30.0; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))   # направление полёта: вниз-вправо
    d = blur("cb4", 4) + blur("cb10", 10) + blur("cb22", 22)
    g_sea = "csea"; d += lin(g_sea, [(0, "#f2c08e"), (.18, "#c48a8a"), (1, "#2c2a5a")])
    if t < ti:
        a = (t - t0) / max(.01, ti - t0); e = t - t0
        hy = 1920 - 1280 * ss(max(0.0, (a - 0.35) / 0.65))          # горизонт моря поднимается: самолёт выходит из облаков
        s = B.sky(1920, (860, 380), cols=("#2a2656", "#6a4270", "#d8806a", "#ffd2a0"))
        if hy < 1920:  # море внизу, волны сгущаются к горизонту
            s += f'<rect y="{hy:.0f}" width="1080" height="{1920 - hy + 2:.0f}" fill="url(#{g_sea})"/>'
            for k in range(22):
                uu = (k / 22) ** 2; y = hy + (1920 - hy) * uu; w = 60 + 400 * uu
                for j in range(3):
                    x = (rnd.uniform(0, 1080) - e * 900 * (0.3 + uu)) % 1300 - 110
                    s += f'<path d="M{x - w / 2:.0f} {y:.0f} q{w / 2:.0f} {-3 - 6 * uu:.0f} {w:.0f} 0" fill="none" stroke="#fff0dc" stroke-width="{1 + 3 * uu:.1f}" opacity="{.25 + .35 * uu:.2f}"/>'
            s += f'<rect y="{hy - 40:.0f}" width="1080" height="80" fill="#ffd8b0" opacity=".35" filter="url(#cb22)"/>'
        # облака: три слоя, несутся навстречу (вверх-влево), ближние быстрее и крупнее
        clouds_back, clouds_front = "", ""
        for k in range(18):
            layer = k % 3; sp = (900, 1700, 3200)[layer]; sc = (1.6, 2.6, 4.6)[layer]
            bx, by = rnd.uniform(-400, 1500), rnd.uniform(-600, 2600)
            x = (bx - ca * sp * e) % 2200 - 500; y = (by - sa * sp * e - 0.5 * hy * 0) % 3400 - 700
            if layer < 2 and y > hy + 100:
                continue
            fade = 1.0 - 0.8 * ss(max(0.0, (a - 0.5) / 0.5))       # к концу облака редеют
            c = L.cloud(x, y, sc, top="#ffe2c4", bot="#9a6a86", op=round((.5, .8, .32)[layer] * fade, 2), seed=40 + k)
            if layer == 2:
                clouds_front += c
            else:
                clouds_back += c
        s += f'<g filter="url(#cb4)">{clouds_back}</g>'
        # самолёт: в центре, трясёт всё сильнее
        sh = 3 + 10 * a
        dv = ss(max(0.0, (a - 0.6) / 0.4))                          # последние мгновения: летит прямо в воду
        px, py = 540 + sh * math.sin(e * 47) + 40 * dv, 860 + sh * math.cos(e * 39) + 40 * a + 280 * dv
        sc_p = 0.9 + 0.35 * a + 0.5 * dv
        # ветер: срывается с концов крыльев и хвоста длинными струями назад (вверх-влево), полосы вдоль корпуса
        wind = ""
        for (wx, wy) in ((-115, -190), (-98, 150), (-290, -110), (-280, 70), (322, 0)):
            X = px + sc_p * (wx * ca - wy * sa); Y = py + sc_p * (wx * sa + wy * ca)
            L_ = 700 + 300 * a; wob = 18 * math.sin(e * 9 + wx)
            wind += (f'<path d="M{X:.0f} {Y:.0f} q{-ca * L_ * .5 + wob:.0f} {-sa * L_ * .5 - wob:.0f} {-ca * L_:.0f} {-sa * L_:.0f}" fill="none" stroke="#fff4e6" '
                     f'stroke-width="{5 if wx != 322 else 9}" stroke-linecap="round" opacity=".55"/>')
        for k in range(46):  # полосы потока, мчатся мимо
            ox, oy = rnd.uniform(-700, 700), rnd.uniform(-1100, 1100); ln = rnd.uniform(120, 420); spd = rnd.uniform(2500, 4200)
            ph = (rnd.uniform(0, 3000) + spd * e) % 3000 - 1500
            cx_, cy_ = 540 + ox * sa * -1 + ca * -ph, 960 + ox * ca + sa * -ph
            cx_ += oy * 0.0
            wind += f'<line x1="{cx_:.0f}" y1="{cy_:.0f}" x2="{cx_ - ca * ln:.0f}" y2="{cy_ - sa * ln:.0f}" stroke="#fff6ea" stroke-width="{rnd.uniform(1.5, 4):.1f}" stroke-linecap="round" opacity="{rnd.uniform(.25, .6):.2f}"/>'
        s += f'<g filter="url(#cb4)">{wind}</g>'
        # дымный след из двигателя
        smoke = "".join(f'<circle cx="{px - ca * (60 + i * 55) * sc_p:.0f}" cy="{py - sa * (60 + i * 55) * sc_p - 74 * sc_p:.0f}" r="{(16 + i * 9) * sc_p:.0f}" fill="#2e2a50" opacity="{max(0, .6 - i * .04):.2f}"/>' for i in range(14))
        s += f'<g filter="url(#cb10)">{smoke}</g>'
        s += f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang + 4 * math.sin(e * 6):.1f}) scale({sc_p:.3f})">{PLANE}</g>'
        s += f'<circle cx="{px - 60 * sc_p:.0f}" cy="{py - 74 * sc_p:.0f}" r="{22 * sc_p:.0f}" fill="#ff8a3a" opacity="{.6 + .3 * math.sin(e * 30):.2f}" filter="url(#cb4)"/>'
        s += f'<g filter="url(#cb22)">{clouds_front}</g>'
        if t < b[4][1][0] - 0.0 and chunk_i(t, b) == 0:  # «Свет погас»: в салоне мигнул и погас свет, кадр темнеет рывками
            fl = 0.25 if (int(e * 12) % 5 == 0 and e < 0.8) else 0.0
            s += f'<rect width="1080" height="1920" fill="#000" opacity="{fl:.2f}"/>'
        return svg(s, d), -4 * a, 1.0 + 0.06 * a
    # удар о воду: всплеск короной, брызги летят вверх и в стороны, хвост торчит из воды, кольца на воде
    e = t - ti
    hy = 640
    s = B.sky(hy, (860, 380), cols=("#2a2656", "#6a4270", "#d8806a", "#ffd2a0"))
    s += f'<rect y="{hy}" width="1080" height="{1920 - hy}" fill="url(#{g_sea})"/>'
    for k in range(22):
        uu = (k / 22) ** 2; y = hy + (1920 - hy) * uu; w = 60 + 400 * uu
        for j in range(3):
            x = rnd.uniform(0, 1080)
            s += f'<path d="M{x - w / 2:.0f} {y:.0f} q{w / 2:.0f} {-3 - 6 * uu:.0f} {w:.0f} 0" fill="none" stroke="#fff0dc" stroke-width="{1 + 3 * uu:.1f}" opacity="{.25 + .35 * uu:.2f}"/>'
    ix, iy = 560, 1180
    for k in range(4):  # кольца
        r = 80 + e * (700 + k * 260)
        s += f'<ellipse cx="{ix}" cy="{iy + 20}" rx="{r:.0f}" ry="{r * .22:.0f}" fill="none" stroke="#fff4e6" stroke-width="{max(1, 10 - k * 2):.0f}" opacity="{max(0, .8 - e * .7 - k * .15):.2f}"/>'
    # хвост и крыло торчат из воды, самолёт уходит вниз
    sink = 60 * e
    s += f'<g transform="translate({ix - 40} {iy - 40 + sink:.0f}) rotate(118) scale(1.15)">{PLANE}</g>'
    s += f'<rect x="0" y="{iy + 10:.0f}" width="1080" height="{1920 - iy:.0f}" fill="url(#{g_sea})" opacity=".97"/>'
    for k in range(10):
        uu = ((k + 12) / 22) ** 2; y = hy + (1920 - hy) * uu
        s += f'<path d="M0 {y:.0f} Q540 {y - 8:.0f} 1080 {y:.0f}" fill="none" stroke="#fff0dc" stroke-width="2" opacity=".3"/>'
    # корона брызг
    spray = ""
    for k in range(120):
        th = rnd.uniform(math.radians(200), math.radians(340)); v = rnd.uniform(900, 2200); g = 2600
        x = ix + math.cos(th) * v * e * rnd.uniform(.6, 1.0); y = iy + math.sin(th) * v * e + 0.5 * g * e * e
        r = rnd.uniform(6, 26) * (1 - 0.4 * e)
        if y < iy + 30:
            spray += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fffaf2" opacity="{max(0, .95 - e * .6):.2f}"/>'
    plumes = ""
    for k in range(11):  # корона: струи веером, тонкие к вершине, с каплями на концах
        th = math.radians(-90 + (k - 5) * 13 + rnd.uniform(-4, 4)); hh = rnd.uniform(380, 760) * min(1, e * 3.2) * (1 - 0.35 * e)
        bx_ = ix + (k - 5) * 26; tx, ty = bx_ + math.cos(th) * hh, iy + math.sin(th) * hh + 300 * e * e
        nx, ny = -math.sin(th), math.cos(th); w0 = rnd.uniform(55, 90)
        plumes += (f'<path d="M{bx_ - nx * w0:.0f} {iy + 20 - ny * w0:.0f} Q{(bx_ + tx) / 2 - nx * w0 * .5:.0f} {(iy + ty) / 2 - ny * w0 * .5:.0f} {tx:.0f} {ty:.0f} '
                   f'Q{(bx_ + tx) / 2 + nx * w0 * .5:.0f} {(iy + ty) / 2 + ny * w0 * .5:.0f} {bx_ + nx * w0:.0f} {iy + 20 + ny * w0:.0f} Z" fill="#fff6ec" opacity="{max(0, .9 - e * .55):.2f}"/>'
                   f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="{w0 * .45:.0f}" fill="#fffaf2" opacity="{max(0, .9 - e * .55):.2f}"/>')
    spray = plumes + spray
    s += f'<g filter="url(#cb4)">{spray}</g>'
    s += f'<ellipse cx="{ix}" cy="{iy}" rx="{300 + e * 400:.0f}" ry="{120 + e * 60:.0f}" fill="#ffffff" opacity="{max(0, .6 - e):.2f}" filter="url(#cb22)"/>'
    fl = max(0.0, 1 - e / 0.35)                        # вспышка удара
    dark = ss(max(0.0, (t - (t1 - 0.45)) / 0.45))      # уходит в темноту, следующий кадр из темноты
    s += f'<rect width="1080" height="1920" fill="#fff" opacity="{fl:.2f}"/><rect width="1080" height="1920" fill="#000" opacity="{dark:.2f}"/>'
    return svg(s, d), 5 * math.sin(t * 50) * max(0.0, 1 - e / 0.6), 1.04 - 0.03 * e


def s04(t, b, u):
    sv, r, z = wrap_static(B.s04, (1.08, 1.0))(t, b, u)
    e = max(0.0, 1 - (t - b[1]) / 1.4)  # из темноты, как будто открывает глаза
    return sv.replace("</svg>", f'<rect width="1080" height="1920" fill="#000" opacity="{e:.2f}"/></svg>'), r, z


SCENES = dict(
    s01=wrap_static(B.s01, (1.0, 1.06)), s02=s02, s03=s03, s04=s04,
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
    tc = B_["s02"][4][1][0]
    ev.append((tc - 0.5, "chime", 0.25))                                       # «пристегните ремни»
    ev.append((tc, "turb", 0.25, B_["s03"][1] - tc + 0.3))
    ev.append((tc + 0.8, "alarm", 0.12, B_["s03"][1] - tc - 0.8))             # тревога в кабине
    ev.append((tc + 1.5, "engine_bad", 0.22, B_["s03"][4][1][0] - tc - 1.5))  # двигатель рвётся и кашляет до самого удара                    # турбулентность: рёв, провалы, дребезг полок, скрип
    ev.append((B_["s03"][1], "rush", 0.35, B_["s03"][4][1][0] - B_["s03"][1] + 0.1))   # падение: рёв ветра нарастает
    ev.append((B_["s03"][4][1][0], "crash", 0.9))
    # прибой фоном: тихо на пляже, ещё тише, когда мы в джунглях
    ev.append((0.0, "waves", 0.13, B_["s02"][1]))
    ev.append((B_["s04"][1], "waves", 0.18, B_["s06a"][1] - B_["s04"][1]))
    ev.append((B_["s06a"][1], "waves", 0.06, B_["s00b"][1] - B_["s06a"][1]))
    ev.append((B_["s00b"][1], "waves", 0.18, T - B_["s00b"][1]))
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
    # голоса локаций
    rs = random.Random(77)
    def sprinkle(kind, g, a_, b_, gap):
        t_ = a_ + rs.uniform(0.2, gap)
        while t_ < b_ - 0.8:
            ev.append((t_, kind, g * rs.uniform(.6, 1.0))); t_ += rs.uniform(gap * .6, gap * 1.4)
    for nm in ("s01", "s04", "s00", "s05", "s05b", "s06", "s00b", "s08"):   # пляж: чайки вдалеке
        sprinkle("gull", 0.12, B_[nm][1], B_[nm][2], 3.5)
    a6, b6 = B_["s06a"][1], B_["s06a"][2]                                  # ночные джунгли
    ev.append((a6, "insects", 0.18, b6 - a6)); ev.append((a6, "frogs", 0.5, b6 - a6))
    ev.append((B_["s06a"][4][2][0] + 0.2, "jaguar", 0.35)); ev.append((B_["s06a"][4][4][0], "snake", 0.08))
    a7, b7 = B_["s06b"][1], B_["s06b"][2]                                  # дневные джунгли: птицы, шорох ящерицы, змея
    ev.append((a7, "insects", 0.1, b7 - a7))
    ev.append((a7 + 0.1, "parrot", 0.3)); ev.append((a7 + 1.0, "tropic_bird", 0.3)); ev.append((a7 + 2.1, "parrot", 0.22))
    ev.append((B_["s06b"][4][1][0], "rustle", 0.25)); ev.append((B_["s06b"][4][3][0] + 0.3, "snake", 0.09))
    ev.append((B_["s06b"][4][5][0], "jaguar", 0.25))
    sprinkle("tropic_bird", 0.2, a7 + 3.0, B_["s06b"][4][5][0], 2.0)
    a8, b8 = B_["s07"][1], B_["s07"][2]
    ev.append((a8, "insects", 0.12, b8 - a8)); ev.append((a8, "frogs", 0.3, b8 - a8))
    return ev
