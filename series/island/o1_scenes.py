#!/usr/bin/env python3
"""Остров 1: сцены для сборки. Каждая f(t, b, u) -> (svg, крен, зум)."""
import math, os, base64, random
import o1core as P
import o1_scenes_base as B
from ref_style import svg, lin, rad, blur, head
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
    d += lin("wvg", [(0, "#d8a49a", .9), (.25, "#9a6c8c", .92), (1, "#3a3468", .95)]) + lin("cvg", [(0, "#8a6a8e"), (.3, "#3e3a6e"), (1, "#141434")])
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
    ix, iy = 560, 1080
    PY = 0.2                                     # сжатие кругов по вертикали (перспектива моря)
    # 1) ударная волна в воздухе: прозрачная сфера с искажением и светлой кромкой, улетает быстрее всего
    ra = 120 + 3400 * e
    s += f'<circle cx="{ix}" cy="{iy}" r="{ra:.0f}" fill="#fff4e8" opacity="{max(0, .18 - e * .3):.2f}"/>'
    s += f'<circle cx="{ix}" cy="{iy}" r="{ra:.0f}" fill="none" stroke="#fffaf0" stroke-width="{30 - 20 * min(1, e):.0f}" opacity="{max(0, .55 - e * .9):.2f}" filter="url(#cb10)"/>'
    # 2) ударная волна по воде: тёмное кольцо ряби бежит к горизонту и к камере
    rw = 60 + 1900 * e
    s += f'<ellipse cx="{ix}" cy="{iy}" rx="{rw:.0f}" ry="{rw * PY:.0f}" fill="none" stroke="#1c1a40" stroke-width="{18 + 30 * e:.0f}" opacity="{max(0, .5 - e * .5):.2f}"/>'
    s += f'<ellipse cx="{ix}" cy="{iy - 4}" rx="{rw:.0f}" ry="{rw * PY:.0f}" fill="none" stroke="#fff0dc" stroke-width="5" opacity="{max(0, .8 - e * .7):.2f}"/>'
    # 3) валы воды: дальняя половина кольца за всплеском, ближняя половина бежит на камеру, растёт в перспективе
    HZ = hy
    def persp(y):
        return max(0.05, (y - HZ) / (iy - HZ))
    fronts = []
    for k in range(3):
        ek = e - 0.04 - k * 0.12
        if ek <= 0:
            continue
        r = 150 + 2400 * ek ** 1.7
        yf = iy + r * PY
        H = (110 - k * 25) * persp(yf) ** 1.5 * (0.6 + 0.4 * min(1, ek * 6))
        s += (f'<path d="M{ix - r:.0f} {iy} A{r:.0f} {r * PY:.0f} 0 0 1 {ix + r:.0f} {iy}" fill="none" stroke="#5a4a7a" stroke-width="{max(3, (26 - k * 6) * max(.3, 1 - ek)):.0f}" opacity=".35" filter="url(#cb4)"/>'
              f'<path d="M{ix - r:.0f} {iy - 6} A{r:.0f} {r * PY:.0f} 0 0 1 {ix + r:.0f} {iy - 6}" fill="none" stroke="#ffe8d4" stroke-width="4" opacity="{max(0, .35 - ek * .3):.2f}" filter="url(#cb4)"/>')
        fronts.append((r, yf, H, k, ek))
    # купол воды в первые доли секунды: вода вздувается полусферой и лопается
    if e < 0.35:
        dr = 90 + 900 * e
        s += f'<path d="M{ix - dr:.0f} {iy} A{dr:.0f} {dr * (1.1 - e * 2):.0f} 0 0 1 {ix + dr:.0f} {iy} Z" fill="#f4f6ff" opacity="{.85 - e * 2:.2f}" filter="url(#cb4)"/>'
    # хвост торчит из воды и уходит вниз (ниже воды не виден)
    sink = 90 * e
    s += (f'<clipPath id="above"><rect x="0" y="0" width="1080" height="{iy + 6}"/></clipPath>'
          f'<g clip-path="url(#above)"><g transform="translate({ix - 40} {iy - 30 + sink:.0f}) rotate(118) scale(1.0)">{PLANE}</g></g>')
    # 4) столб брызг и корона, тяжёлая вода падает обратно, водяная пыль висит облаком
    spray = ""
    for k in range(140):
        th = rnd.uniform(math.radians(195), math.radians(345)); v = rnd.uniform(800, 2400); g = 2400
        x = ix + math.cos(th) * v * e * rnd.uniform(.5, 1.0); y = iy + math.sin(th) * v * e + 0.5 * g * e * e
        r = rnd.uniform(6, 24) * (1 - 0.3 * e)
        if y < iy + 20:
            spray += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fffaf2" opacity="{max(0, .95 - e * .5):.2f}"/>'
    plumes = ""
    for k in range(13):
        th = math.radians(-90 + (k - 6) * 11 + rnd.uniform(-4, 4)); hh = rnd.uniform(420, 900) * min(1, e * 3.0) * (1 - 0.3 * e)
        bx_ = ix + (k - 6) * 24; tx, ty = bx_ + math.cos(th) * hh, iy + math.sin(th) * hh + 380 * e * e
        nx, ny = -math.sin(th), math.cos(th); w0 = rnd.uniform(55, 95)
        plumes += (f'<path d="M{bx_ - nx * w0:.0f} {iy + 20 - ny * w0:.0f} Q{(bx_ + tx) / 2 - nx * w0 * .5:.0f} {(iy + ty) / 2 - ny * w0 * .5:.0f} {tx:.0f} {ty:.0f} '
                   f'Q{(bx_ + tx) / 2 + nx * w0 * .5:.0f} {(iy + ty) / 2 + ny * w0 * .5:.0f} {bx_ + nx * w0:.0f} {iy + 20 + ny * w0:.0f} Z" fill="#fff6ec" opacity="{max(0, .9 - e * .5):.2f}"/>')
    s += f'<g filter="url(#cb4)">{plumes}{spray}</g>'
    s += f'<ellipse cx="{ix}" cy="{iy - 200 - 150 * e:.0f}" rx="{280 + 700 * e:.0f}" ry="{200 + 300 * e:.0f}" fill="#f4eef0" opacity="{min(.55, e * 1.2) * max(0, 1 - e * .4):.2f}" filter="url(#cb22)"/>'
    for r, yf, H, k, ek in sorted(fronts, key=lambda q: q[1]):   # ближняя половина вала: неровная волна с горбами
        rr = random.Random(100 + k)
        ph = [rr.uniform(0, 6.3) for _ in range(4)]
        N = 90; base, crest, lips = [], [], []
        for q in range(N + 1):
            a_ = q / N; ang = math.pi * a_                       # от левого края кольца через ближнюю точку к правому
            x = ix - r * math.cos(ang); yb = iy + r * PY * math.sin(ang)
            near = math.sin(ang)                                 # ближе к камере выше
            und = (0.55 + 0.25 * math.sin(a_ * 9 + ph[0] + t * 1.5) + 0.15 * math.sin(a_ * 23 + ph[1] - t * 2.2)
                   + 0.1 * math.sin(a_ * 51 + ph[2]))            # горбы и провалы вдоль гребня
            h = H * (0.25 + 0.75 * near) * max(.15, und)
            base.append((x, yb + 4 * math.sin(a_ * 17 + ph[3]))); crest.append((x, yb - h)); lips.append(und)
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in base) + " " + " ".join(f"{x:.0f},{y:.0f}" for x, y in reversed(crest))
        wall = f'<polygon points="{pts}" fill="url(#wvg)"/>'
        # светлая полоса под гребнем: солнце просвечивает через тонкую воду
        wall += '<polyline points="' + " ".join(f"{x:.0f},{y + max(2, H * .12):.0f}" for x, y in crest) + f'" fill="none" stroke="#ffc8a0" stroke-width="{max(2, H * .14):.0f}" opacity=".3"/>'
        # гребни-вершины заворачиваются вперёд, на них клочья пены; в провалах пены нет
        for q in range(2, N - 1):
            if lips[q] > lips[q - 1] and lips[q] >= lips[q + 1] and lips[q] > .7:
                x, y = crest[q]; w = H * (.25 + .3 * lips[q]); dn = H * .35
                wall += f'<ellipse cx="{x:.0f}" cy="{y + H * .05:.0f}" rx="{w * .9:.0f}" ry="{max(2, H * .09):.0f}" fill="#fff0e4" opacity=".55"/>'
                for z_ in range(10):
                    wall += f'<circle cx="{x + rr.uniform(-w, w):.0f}" cy="{y + rr.uniform(-H * .15, H * .1):.0f}" r="{max(1.5, H * rr.uniform(.03, .08)):.1f}" fill="#fff4ea" opacity=".6"/>'
            elif q % 3 == 0 and lips[q] > .5:
                x, y = crest[q]
                wall += f'<circle cx="{x:.0f}" cy="{y + 2:.0f}" r="{max(1.2, H * .03):.1f}" fill="#fff0e4" opacity=".45"/>'
        for q in range(int(8 + H / 8)):  # брызги срываются с вершин
            idx_ = rr.randrange(5, N - 5); x, y = crest[idx_]
            wall += f'<circle cx="{x + rr.uniform(-8, 8):.0f}" cy="{y - rr.uniform(4, H * .45 + 6):.0f}" r="{rr.uniform(1.5, 5) * persp(yf) ** .7:.1f}" fill="#fff4ea" opacity="{.6 * lips[idx_]:.2f}"/>'
        s += f'<g filter="url(#cb4)">{wall}</g>'
    cover = max(0.0, (e - 1.4) / 0.3)   # вал накрывает камеру: снизу встаёт тёмная вода, пузыри
    if cover > 0:
        yt = 1920 - 2100 * ss(min(1.0, cover))
        s += f'<g filter="url(#cb10)"><path d="M-60 {yt + 40:.0f} Q540 {yt - 140:.0f} 1140 {yt + 40:.0f} L1140 2300 L-60 2300 Z" fill="url(#cvg)"/>'
        s += f'<path d="M-60 {yt + 30:.0f} Q540 {yt - 150:.0f} 1140 {yt + 30:.0f}" fill="none" stroke="#fff0e4" stroke-width="40" opacity=".5"/></g>'
        rb = random.Random(7)
        s += "".join(f'<circle cx="{rb.uniform(0, 1080):.0f}" cy="{yt + rb.uniform(40, 1800) - 300 * cover:.0f}" r="{rb.uniform(4, 16):.0f}" fill="none" stroke="#b0a8d8" stroke-width="2" opacity=".3"/>' for _ in range(40))
    fl = max(0.0, 1 - e / 0.35)                        # вспышка удара
    dark = ss(max(0.0, (e - 1.6) / 0.25))               # вал накрыл камеру: темнота, следующий кадр из темноты
    s += f'<rect width="1080" height="1920" fill="#fff" opacity="{fl:.2f}"/><rect width="1080" height="1920" fill="#000" opacity="{dark:.2f}"/>'
    jolt = max(0.0, 1 - e / 0.6) + 1.2 * max(0.0, math.sin(min(math.pi, max(0.0, e - 1.25) * 4.0)))
    return svg(s, d), 5 * math.sin(t * 50) * jolt, 1.04 - 0.03 * e + 0.02 * jolt


def s04_wake(t, b, u):
    b3 = BEAT["s03"]; tend = b3[4][1][0] + 1.85
    if t < tend:  # вал от удара ещё идёт на камеру и накрывает её
        return s03(t, b3, 1.0)
    sv, r, z = wrap_static(B.s04, (1.08, 1.0))(t, b, u)
    e = max(0.0, 1 - (t - tend) / 1.2)  # из темноты, как будто открывает глаза
    return sv.replace("</svg>", f'<rect width="1080" height="1920" fill="#000" opacity="{e:.2f}"/></svg>'), r, z


def s04(t, b, u):
    """«Бровь рассечена, перевязал её рукавом толстовки»: крупно лицо, кровь на брови; руки заводят полосу красного
    рукава на лоб, натягивают, узел сбоку, концы треплет ветер."""
    k = chunk_i(t, b)
    if k < 2:
        return s04_wake(t, b, u)
    import ref_style as R
    t2, t3 = b[4][2][0], b[4][3][0]
    p = ss(min(1.0, max(0.0, (t - t3 - 0.1) / 1.6)))           # полоса ложится на лоб
    out_ = ss(min(1.0, max(0.0, (t - t3 - 1.9) / 0.6)))        # руки уходят
    d = blur("w14", 14) + lin("skw", [(0, R.SKIN_L), (.58, R.SKIN), (.58, R.SKIN_D), (1, R.SKIN_D)], 0, 0, 1, 0) + lin("rdw", [(0, R.RED_L), (.55, R.RED), (.55, R.RED_D), (1, R.RED_D)], 0, 0, 1, 0) + lin("hrw", [(0, R.HAIR), (1, R.HAIR)])
    _b, _d = B.scene_t(B.cam_mv(-1.0, 1.0, 5.0, 0.2, 0.0, 900, 540, 900))
    s = f'<defs>{_d}</defs><g filter="url(#w14)">{_b}</g>'
    zz = 3.5 + 0.25 * ss((t - t2) / max(.1, b[2] - t2))
    hy = 0; ids = {"sk": "skw", "rd": "rdw", "hr": "hrw"}
    wv = math.sin(t * 2.4)
    def arm(sg):  # предплечье снизу из угла, кулак у виска; левая рука голая (рукав ушёл на повязку)
        px = 540 + sg * (330 + 26 * math.sin(t * 9) * (1 - p) + 60 * p) ; py = 760 + 40 * math.sin(t * 7 + sg) * (1 - p) + 1100 * out_
        ex, ey = 540 + sg * 640, 2100
        col, cold = (R.SKIN, R.SKIN_D) if sg < 0 else (R.RED, R.RED_D)
        a_ = f'<path d="M{ex} {ey} L{px:.0f} {py + 60:.0f}" stroke="{cold}" stroke-width="150" stroke-linecap="round"/><path d="M{ex - sg * 14} {ey} L{px - sg * 10:.0f} {py + 60:.0f}" stroke="{col}" stroke-width="120" stroke-linecap="round"/>'
        if sg > 0:  # манжета рукава
            a_ += f'<path d="M{px - 70:.0f} {py + 150:.0f} L{px + 70:.0f} {py + 170:.0f}" stroke="{R.RED_D}" stroke-width="26" stroke-linecap="round"/>'
        a_ += (f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="74" ry="92" fill="{R.SKIN}"/><path d="M{px - sg * 74:.0f} {py:.0f} A74 92 0 0 {0 if sg > 0 else 1} {px:.0f} {py + 92:.0f} L{px:.0f} {py - 92:.0f} Z" fill="{R.SKIN_D}" opacity=".45"/>'
               + "".join(f'<path d="M{px - sg * 60:.0f} {py - 50 + i * 32:.0f} q{sg * 40} -8 {sg * 70} 4" fill="none" stroke="#a87060" stroke-width="5" stroke-linecap="round"/>' for i in range(4)))
        return a_
    hy = -960
    band = (f'<path d="M-64 {hy - 34} C-30 {hy - 48} 30 {hy - 48} 64 {hy - 34} L62 {hy - 12} C30 {hy - 24} -30 {hy - 24} -62 {hy - 12} Z" fill="url(#rdw)"/>'
            f'<path d="M-30 {hy - 40} q30 -6 60 0" fill="none" stroke="{R.RED_L}" stroke-width="4" opacity=".6"/><ellipse cx="26" cy="{hy - 28}" rx="13" ry="7" fill="#6a1420" opacity="{.75 * p:.2f}"/>')
    tails = (f'<path d="M-64 {hy - 26} C-84 {hy - 26 + wv * 6:.1f} -100 {hy - 14 + wv * 10:.1f} -108 {hy + 6 + wv * 12:.1f} L-94 {hy + 10 + wv * 10:.1f} C-86 {hy - 4} -76 {hy - 14} -62 {hy - 16} Z" fill="{R.RED_D}"/>'
             f'<path d="M-62 {hy - 20} C-78 {hy - 8} -86 {hy + 10 + wv * 6:.1f} -84 {hy + 30 + wv * 8:.1f} L-72 {hy + 28} C-72 {hy + 10} -66 {hy - 4} -60 {hy - 12} Z" fill="{R.RED}"/>')
    w = 70 * p
    ex_ = f'<clipPath id="bandclip"><rect x="{-w:.1f}" y="-1200" width="{2 * w:.1f}" height="400"/></clipPath><g clip-path="url(#bandclip)">{band}</g>'
    if p > .8:
        ex_ += f'<g opacity="{ss((p - .8) / .2):.2f}">{tails}</g>'
    def lerp2(a_, b_, k_):
        return (a_[0] + (b_[0] - a_[0]) * k_, a_[1] + (b_[1] - a_[1]) * k_)
    for sg in (-1, 1):  # руки подняты: плечо, локоть в сторону и вверх, кулак у виска держит конец полосы
        S = (122 * sg, -830)
        tug = 6 * math.sin(t * 10 + sg) * (1 - p)
        dn = max(out_, 1 - ss(min(1.0, max(0.0, (t - t3 + 0.35) / 0.45))))   # до «перевязал» руки опущены, потом поднимаются
        H = lerp2((sg * (78 + tug), -985), (sg * 150, -430), dn); E = lerp2((sg * 250, -930), (sg * 160, -640), dn)
        bare = sg < 0
        cu, cf = "url(#rdw)", ("url(#skw)" if bare else "url(#rdw)")
        ex_ += (f'<path d="M{S[0]} {S[1]} L{E[0]:.0f} {E[1]:.0f}" stroke="{R.RED_D}" stroke-width="80" stroke-linecap="round"/><path d="M{S[0]} {S[1]} L{E[0]:.0f} {E[1]:.0f}" stroke="{R.RED}" stroke-width="66" stroke-linecap="round"/>'
                f'<path d="M{E[0]:.0f} {E[1]:.0f} L{H[0]:.0f} {H[1]:.0f}" stroke="{R.SKIN_D if bare else R.RED_D}" stroke-width="58" stroke-linecap="round"/><path d="M{E[0]:.0f} {E[1]:.0f} L{H[0]:.0f} {H[1]:.0f}" stroke="{R.SKIN if bare else R.RED}" stroke-width="46" stroke-linecap="round"/>')
        if bare:  # рваный край рукава у локтя
            ex_ += f'<path d="M{E[0] - 30:.0f} {E[1] - 8:.0f} l8 14 l9 -12 l9 14 l9 -12 l9 14 l8 -14" fill="{R.RED}" stroke="{R.RED_D}" stroke-width="3"/>'
        ex_ += (f'<ellipse cx="{H[0]:.0f}" cy="{H[1]:.0f}" rx="27" ry="32" fill="{R.SKIN}"/><path d="M{H[0]:.0f} {H[1] - 32:.0f} A27 32 0 0 {1 if sg > 0 else 0} {H[0]:.0f} {H[1] + 32:.0f} Z" fill="{R.SKIN_D}" opacity=".5"/>'
                + "".join(f'<path d="M{H[0] - sg * 20:.0f} {H[1] - 18 + i * 11:.0f} q{-sg * 10} 2 {-sg * 22} 0" fill="none" stroke="#a87060" stroke-width="2.4" stroke-linecap="round"/>' for i in range(4)))
    s += R.hero(540, 900 + 965 * 2.4, h=2400, blood=True, face="tired", wind=.5, t=t, arms_up=True, extra=ex_)
    return svg(s, d), 0.4 * math.sin(t * 3) * (1 - p), 1.0


def s07(t, b, u):
    """Сбор воды ночью: два банановых листа желобом сводят дождь в свёрнутый лист-воронку, воронка вставлена в
    обрезанную бутылку в песке. Капли бегут по жилкам, на кончике воронки набухает капля, срывается, падает в воду,
    круги и брызги. Свет в два тона: холодная луна справа, тёплый костёр слева."""
    rnd = random.Random(9)
    P0, PER, FALL = b[1] + 0.4, 1.1, 0.3
    d = (lin("n7", [(0, "#0a0920"), (.7, "#1a1c46"), (1, "#2a2440")]) + blur("q14", 14) + blur("q3", 3)
         + rad("fire7", [(0, "#ff9a4a", .55), (.5, "#c8582a", .2), (1, "#c8582a", 0)])
         + lin("lfA", [(0, "#6a9a5a"), (.55, "#4a7a4a"), (.55, "#24484a"), (1, "#182e3a")], 0, 0, 1, 1)
         + lin("lfB", [(0, "#5a8a50"), (.5, "#3e6a46"), (.5, "#1e3c42"), (1, "#142836")], 1, 0, 0, 1)
         + lin("cone", [(0, "#7aa060"), (.45, "#4e7a48"), (.45, "#21423e"), (1, "#15282e")], 0, 0, 1, 0)
         + lin("btl", [(0, "#c8d8f0", .22), (.18, "#e8f0ff", .42), (.3, "#a8c0e8", .16), (.8, "#8aa0d0", .2), (1, "#c0d0f0", .38)], 0, 0, 1, 0)
         + lin("wat", [(0, "#6a90d0", .55), (1, "#2a4a8a", .75)])
         + lin("snd7", [(0, "#4a3a48"), (1, "#1c1626")]))
    z = 1.0 + 0.05 * ss(u)
    s = '<rect width="1080" height="1920" fill="url(#n7)"/>'
    # фон в размытии: силуэты джунглей, светлячки, костёр слева внизу
    bg = L.monstera(140, 980, 520, -20, col=("#141a36", "#0e1228"), seed=3) + L.big_leaf(980, 900, 640, 200, col=("#151b38", "#0d1128"))
    bg += L.fern(860, 1300, 520, -30, col=("#161c3a", "#0e1228")) + L.big_leaf(60, 600, 560, 160, col=("#131936", "#0c1026"))
    s += f'<g filter="url(#q14)">{bg}</g>'
    s += '<circle cx="80" cy="1700" r="760" fill="url(#fire7)"/>'
    for k in range(18):  # светлячки
        x = rnd.uniform(0, 1080) + 20 * math.sin(t * .8 + k); y = rnd.uniform(200, 1500) + 14 * math.cos(t * .6 + k * 2)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(3, 7):.1f}" fill="#d8ff9a" opacity="{.25 + .25 * math.sin(t * 3 + k):.2f}" filter="url(#q3)"/>'
    # мелкий дождь
    rain = ""
    for k in range(70):
        x0 = rnd.uniform(-100, 1180); sp = rnd.uniform(1400, 2000); y = (rnd.uniform(0, 2100) + sp * t) % 2100 - 100
        rain += f'<line x1="{x0 + y * .12:.0f}" y1="{y:.0f}" x2="{x0 + y * .12 + 7:.0f}" y2="{y + 46:.0f}" stroke="#b8c8f0" stroke-width="1.6" opacity=".28"/>'
    s += rain
    # песок
    s += '<path d="M0 1700 C300 1670 700 1690 1080 1660 L1080 1920 L0 1920 Z" fill="url(#snd7)"/>'
    for k in range(60):
        s += f'<circle cx="{rnd.uniform(0, 1080):.0f}" cy="{rnd.uniform(1700, 1920):.0f}" r="{rnd.uniform(1, 3):.1f}" fill="#6a5468" opacity=".6"/>'
    # бутылка: обрезанная полторашка, вкопана в песок, рёбра, остаток этикетки, вода
    level = 1600 - 70 * ss(u)
    BX0, BX1, BT, BB = 410, 710, 1150, 1790
    s += f'<ellipse cx="560" cy="{BB + 6}" rx="190" ry="26" fill="#0c0a18" opacity=".6"/>'
    s += f'<path d="M{BX0} {BT} L{BX1} {BT} L{BX1} {BB - 30} Q{BX1} {BB} {BX1 - 40} {BB} L{BX0 + 40} {BB} Q{BX0} {BB} {BX0} {BB - 30} Z" fill="url(#btl)" stroke="#d8e4ff" stroke-width="2.5" stroke-opacity=".5"/>'
    s += f'<path d="M{BX0 + 4} {level:.0f} L{BX1 - 4} {level:.0f} L{BX1 - 4} {BB - 30} Q{BX1 - 4} {BB - 4} {BX1 - 40} {BB - 4} L{BX0 + 40} {BB - 4} Q{BX0 + 4} {BB - 4} {BX0 + 4} {BB - 30} Z" fill="url(#wat)"/>'
    s += f'<ellipse cx="560" cy="{level:.0f}" rx="146" ry="11" fill="#9ab8f0" opacity=".7"/>'
    for yy in (1240, 1330, 1700):  # рёбра бутылки
        s += f'<path d="M{BX0} {yy} Q560 {yy + 14} {BX1} {yy}" fill="none" stroke="#dce8ff" stroke-width="3" opacity=".3"/>'
    s += f'<rect x="{BX0 + 2}" y="1400" width="{BX1 - BX0 - 4}" height="120" fill="#b83a3a" opacity=".45"/><rect x="{BX0 + 2}" y="1420" width="160" height="80" fill="#e8e0d0" opacity=".25"/>'
    s += f'<path d="M{BX0 + 26} {BT + 30} L{BX0 + 26} {BB - 50}" stroke="#ffffff" stroke-width="14" opacity=".2" stroke-linecap="round"/>'
    s += f'<path d="M{BX1 - 30} {BT + 40} L{BX1 - 30} {BB - 60}" stroke="#ffd0a0" stroke-width="5" opacity=".18" stroke-linecap="round"/>'
    s += f'<path d="M{BX0 - 6} {BT} L{BX1 + 6} {BT}" stroke="#e8f0ff" stroke-width="5" opacity=".55" stroke-linecap="round"/>'
    s += '<path d="M380 1760 C450 1745 680 1745 740 1760 L760 1800 L360 1800 Z" fill="url(#snd7)"/>'   # песок присыпан вокруг
    # листья-желоб: сходятся к воронке
    s += '<path d="M-90 140 C240 150 470 560 520 930 C400 780 140 760 -90 800 Z" fill="url(#lfA)"/>'
    s += '<path d="M-90 140 C10 120 60 150 90 170" fill="none" stroke="#0e1e22" stroke-width="3" opacity=".4"/>'
    s += '<path d="M-60 300 C200 360 420 640 520 930" fill="none" stroke="#a0d08a" stroke-width="5" opacity=".55"/>'
    s += '<path d="M1170 120 C840 140 650 560 600 930 C720 780 960 740 1170 780 Z" fill="url(#lfB)"/>'
    s += '<path d="M1140 260 C860 330 690 640 600 930" fill="none" stroke="#7ab0a0" stroke-width="5" opacity=".45"/>'
    for i in range(1, 8):  # боковые жилки
        u_ = i / 8
        ax, ay = -60 + 580 * u_, 300 + 630 * u_ ** 1.3
        s += f'<path d="M{ax:.0f} {ay:.0f} q{-70:.0f} {60:.0f} {-130:.0f} {150 - i * 8:.0f}" fill="none" stroke="#8ab87a" stroke-width="2.5" opacity=".35"/>'
        bx_, by_ = 1140 - 540 * u_, 260 + 670 * u_ ** 1.3
        s += f'<path d="M{bx_:.0f} {by_:.0f} q{70:.0f} {70:.0f} {120:.0f} {150 - i * 8:.0f}" fill="none" stroke="#6a9a90" stroke-width="2.5" opacity=".3"/>'
    # воронка: свёрнутый лист, шов спиралью, перевязан лианой, носик в горлышке
    s += '<path d="M440 860 C500 840 620 840 680 860 L590 1180 L566 1196 L540 1180 Z" fill="url(#cone)"/>'
    s += '<path d="M440 860 C520 900 600 960 590 1180" fill="none" stroke="#0e1e22" stroke-width="4" opacity=".6"/><path d="M440 860 C500 840 620 840 680 860" fill="none" stroke="#a8d090" stroke-width="5" opacity=".6"/>'
    s += '<path d="M478 990 Q562 1012 640 990" fill="none" stroke="#5a3a28" stroke-width="13"/><path d="M478 990 Q562 1012 640 990" fill="none" stroke="#8a6040" stroke-width="5"/>'
    # бусины воды на листьях (блестят от костра и луны)
    for k in range(40):
        side = k % 2; u_ = rnd.uniform(.1, .95)
        x = (-60 + 560 * u_ + rnd.uniform(-40, 70)) if side == 0 else (1140 - 520 * u_ - rnd.uniform(-40, 70)); y = (300 if side == 0 else 260) + 640 * u_ ** 1.3 + rnd.uniform(-10, 60)
        r = rnd.uniform(4, 11)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.1f}" ry="{r * .8:.1f}" fill="#c8dcff" opacity=".45"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .3:.1f}" fill="#fff" opacity=".85"/>'
    # ручейки бегут по жилкам к воронке
    for k in range(6):
        side = k % 2; ph = (t * .55 + k / 6) % 1
        if side == 0:
            x, y = -60 + 580 * ph, 300 + 630 * ph ** 1.3
        else:
            x, y = 1140 - 540 * ph, 260 + 670 * ph ** 1.3
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="9" ry="14" fill="#d8e8ff" opacity=".8" transform="rotate({-40 if side == 0 else 40} {x:.0f} {y:.0f})"/><circle cx="{x - 3:.0f}" cy="{y - 5:.0f}" r="3" fill="#fff"/>'
    # капля на кончике: набухает, срывается, падает, всплеск — удар совпадает со звуком капли
    ph = (t - P0) % PER; tip = (566, 1198)
    if ph < PER - FALL:
        g = ph / (PER - FALL); r = 6 + 12 * g ** 1.5
        s += f'<path d="M{tip[0] - r * .6:.0f} {tip[1]:.0f} Q{tip[0] - r:.0f} {tip[1] + r * 1.6:.0f} {tip[0]} {tip[1] + r * 1.9:.0f} Q{tip[0] + r:.0f} {tip[1] + r * 1.6:.0f} {tip[0] + r * .6:.0f} {tip[1]:.0f} Z" fill="#d8e8ff" opacity=".9"/>'
        s += f'<circle cx="{tip[0] - r * .3:.0f}" cy="{tip[1] + r:.0f}" r="{r * .25:.1f}" fill="#fff"/>'
    else:
        f_ = (ph - (PER - FALL)) / FALL; y = tip[1] + 30 + (level - tip[1] - 30) * f_ ** 2
        s += f'<ellipse cx="{tip[0]}" cy="{y:.0f}" rx="11" ry="{14 + 10 * f_:.0f}" fill="#d8e8ff" opacity=".95"/><circle cx="{tip[0] - 3}" cy="{y - 4:.0f}" r="3.5" fill="#fff"/>'
    e = ((t - P0) % PER) if t >= P0 else 9.0   # время после удара
    if e < 0.7:
        for i in range(3):
            rr = 10 + (e - i * .08) * 260
            if rr > 10:
                s += f'<ellipse cx="566" cy="{level:.0f}" rx="{rr:.0f}" ry="{rr * .09:.1f}" fill="none" stroke="#e0ecff" stroke-width="3" opacity="{max(0, .8 - e * 1.2 - i * .2):.2f}"/>'
        if e < 0.3:
            for j in range(7):  # корона брызг
                a_ = math.pi * (j + .5) / 7; v = 260
                x = 566 + math.cos(a_) * v * e * .6 * (1 if j % 2 else -1); y = level - math.sin(a_) * v * e + 900 * e * e
                s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#e8f2ff" opacity="{1 - e * 3:.2f}"/>'
            s += f'<path d="M562 {level:.0f} L566 {level - 70 * math.sin(e / .3 * math.pi):.0f} L570 {level:.0f} Z" fill="#e8f2ff" opacity=".8"/>'
    body = f'<g transform="translate(540 1100) scale({z:.4f}) translate(-540 -1100)">{s}</g>'
    return svg(body, d), 0.0, 1.0


SCENES = dict(
    s01=wrap_static(B.s01, (1.0, 1.06)), s02=s02, s03=s03, s04=s04,
    s00=s00, s05=wrap_static(B.s05, (1.0, 1.1)), s05b=wrap_static(B.s05, (1.1, 1.18)),
    s06=wrap_static(B.s06, (1.0, 1.06)), s06a=wrap_static(B.s06a, (1.0, 1.1)), s06b=wrap_static(B.s06b, (1.0, 1.08), pan=(-30, 0)),
    s07=s07, s00b=lambda t, b, u: s00(t, b, u, 1.18, 1.02),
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


WHIP_AT = [BEAT[n][1] for n in ("s02", "s05", "s06", "s06a", "s07", "s08")]
FLASH_AT = []
DIP = []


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
    ev.append((B_["s06b"][4][1][0], "rustle", 0.07)); ev.append((B_["s06b"][4][3][0] + 0.3, "snake", 0.09))
    ev.append((B_["s06b"][4][5][0], "growl", 0.3))
    sprinkle("tropic_bird", 0.2, a7 + 3.0, B_["s06b"][4][5][0], 2.0)
    a8, b8 = B_["s07"][1], B_["s07"][2]
    ev.append((a8, "insects", 0.12, b8 - a8)); ev.append((a8, "frogs", 0.3, b8 - a8))
    return ev
