#!/usr/bin/env python3
"""«Обещанный Неверленд», серия 1 (глава 1), версия 2: подробные фоны (world.py), настоящая перспектива,
связный пересказ от третьего лица, 2–4 ракурса на сцену. Голоса пока нет: тайминг по слогам. Музыки нет."""
import math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "hero"))
import chars as C
import world as W
import fx as F
from persp import Cam
from story_common import doc, FONT
from story_video import timeline, ss, cam, assemble, main

BEATS = [
    ("hook", "Двенадцатого октября / Конни уезжала / в новую семью. / Через час / Эмма нашла её / *в кузове грузовика*. / *Мёртвой*.", {"hud": "12 ОКТЯБРЯ 2045"}),
    ("intro", "Приют *Грейс-Филд* / стоит посреди леса. / Здесь живут / *тридцать восемь* сирот, / от младенцев / до одиннадцатилетних. / Родителей у них нет. / Есть *Мама*: / так дети зовут Изабеллу, / свою воспитательницу.", {}),
    ("mama", "Она будит их по утрам, / кормит / и укладывает спать. / Дети её *обожают* / и верят ей / во всём.", {}),
    ("tests", "Каждое утро / начинается с *теста*, / длинного и трудного. / Лучше всех / пишут трое старших. / *Эмма*, / быстрая / и очень добрая. / *Норман*, / тихий гений. / *Рэй*, / книжный червь / и вечный скептик. / У всех троих / *300 баллов* / из трёхсот.", {}),
    ("rules", "После тестов / дети свободны. / Они носятся по лесу / и играют в догонялки. / Норман всегда побеждает: / он заранее / просчитывает ходы. / Правил всего два. / Не подходить *к воротам*. / И не заходить / *за ограду* в лесу.", {}),
    ("conny", "Иногда Мама объявляет, / что кому-то / нашли семью. / Сегодня это *Конни*. / Она сияет / и прижимает к себе / плюшевого *кролика*. / Вечером дети / прощаются с ней / у дверей, / и Мама уводит её / к воротам.", {"hud": "ВЕЧЕР"}),
    ("bunny", "А потом / Эмма замечает / на столе / *кролика* Конни. / Она не расставалась с ним / ни на минуту. / И забыла.", {}),
    ("decide", "Эмма и Норман / решают догнать её. / Для этого / придётся нарушить правило / и пойти / *к воротам*.", {"hud": "НОЧЬ"}),
    ("gate", "Калитка в воротах / *открыта*. / За ними / стоит *грузовик*. / Вокруг / ни души. / Дети заглядывают / в кузов. / Там лежит *Конни*. / Неподвижная. / На груди / *красный цветок*.", {}),
    ("demons", "Сзади / *шаги*. / Эмма и Норман / прячутся / под грузовик. / К кузову подходят / *существа* / выше любого взрослого. / Они говорят / о вкусе. / И о том, / что лучшие / ещё *подрастают*.", {}),
    ("end", "Дети бегут назад, / не чувствуя ног. / Теперь они знают: / Грейс-Филд / не приют. / Это *ферма*. / И растят здесь / *их*. / А кролик Конни / так и остался лежать / *у грузовика*.", {}),
]
TL, TOTAL = timeline(BEATS, rate=.16)
TL_RAW = [list(b) for b in TL]


def voice_retime(tl, fn):
    """Если есть озвучка (video/voice-1-times.json: длительность каждой фразы), субтитры и сцены идут по голосу:
    фраза длится столько, сколько звучит, куски внутри делятся по слогам, между фразами пауза.
    После фразы «Они говорят о вкусе» пауза на голоса существ."""
    import json
    from story_video import syl
    V = json.load(open(fn))
    if "abs" in V:
        return voice_abs(tl, V["abs"], syl, V.get("dem_lines", []))
    D = V["sent"]; t = .3; out = []
    for i, (name, b0, b1, opt, cs) in enumerate(tl):
        nb0 = 0.0 if i == 0 else t; ncs = []; grp = []
        for c in cs:
            grp.append(c)
            txt = c[2].replace("*", "")
            if re.search(r"[.!?…]$", txt) or c is cs[-1]:
                sent = " ".join(g[2].replace("*", "") for g in grp); d = D.get(sent, sum(g[1] - g[0] for g in grp))
                w = [max(1, syl(g[2].replace("*", ""))) for g in grp]; s = sum(w)
                for g, ww in zip(grp, w):
                    ncs.append([t, t + d * ww / s, g[2]]); t += d * ww / s
                t += .45
                if sent == "Они говорят о вкусе.":
                    V_dem = V.get("dem", 0.0); opt = dict(opt, t_dem=t); t += V_dem + .3
                grp = []
        t += .25
        out.append([name, nb0, t, opt, ncs])
    for i in range(len(out) - 1):
        out[i][2] = out[i + 1][1]
    out[-1][2] = t + 2.4
    for b in out:
        for k in range(len(b[4]) - 1):
            b[4][k][1] = b[4][k + 1][0]
    return out, out[-1][2]


def voice_abs(tl, A, syl, DL=()):
    """Голос владельца (voice1_build.py): у каждой фразы точное начало и конец в записи; куски внутри по слогам,
    сцена меняется в паузе перед первой фразой следующего блока."""
    out = []
    for name, b0, b1, opt, cs in tl:
        ncs = []; grp = []
        for c in cs:
            grp.append(c)
            if re.search(r"[.!?…]$", c[2].replace("*", "")) or c is cs[-1]:
                sent = " ".join(g[2].replace("*", "") for g in grp); a, b = A[sent]
                w = [max(1, syl(g[2].replace("*", ""))) for g in grp]; s_ = sum(w); t = a
                for g, ww in zip(grp, w):
                    ncs.append([t, t + (b - a) * ww / s_, g[2]]); t += (b - a) * ww / s_
                grp = []
                if sent == "Они говорят о вкусе.":   # реплики существ между фразами рассказчика
                    for a2, b2, txt in DL:
                        ps = [x.strip() for x in txt.split("/")]; w = [max(1, syl(x)) for x in ps]; s2 = sum(w); t2 = a2
                        for x, ww in zip(ps, w):
                            ncs.append([t2, t2 + (b2 - a2) * ww / s2, x]); t2 += (b2 - a2) * ww / s2
        out.append([name, 0.0, ncs[-1][1], opt, ncs])
    for i in range(1, len(out)):
        out[i][1] = max(out[i - 1][4][-1][1], out[i][4][0][0] - .25)
    for i in range(len(out) - 1):
        out[i][2] = out[i + 1][1]
    out[-1][2] = out[-1][4][-1][1] + 2.4
    for b in out:
        for k in range(len(b[4]) - 1):
            b[4][k][1] = b[4][k + 1][0]
    return out, out[-1][2]


_VT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video", "voice-1-times.json")
DEM_LINES = []
_ENV = None


def voice_env(t):
    """Громкость голоса (0..1) в момент t по video/voice-1.mp3, сглаженная, 30 значений в секунду."""
    global _ENV
    if _ENV is None:
        import subprocess, numpy as np
        fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video", "voice-1.mp3")
        if not os.path.exists(fn):
            _ENV = np.zeros(1)
        else:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", "12000", "-f", "s16le", "-"], capture_output=True).stdout
            x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; n = len(x) // 400
            e = np.sqrt((x[:n * 400].reshape(n, 400) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, "same")
            _ENV = np.clip(e / (np.percentile(e, 97) + 1e-6), 0, 1)
    i = int(t * 30)
    return float(_ENV[i]) if 0 <= i < len(_ENV) else 0.0
if os.path.exists(_VT):
    TL, TOTAL = voice_retime(TL, _VT)
    import json as _json
    DEM_LINES = _json.load(open(_VT)).get("dem_lines", [])
PPM = 344 / 1.35

DAY = dict(sky=("#cfe0e6", "#f6ecd8"), g=("#c6d9a2", "#9fbd80", "#8aab6c", "#7a9c62"), tree=("#a3c28e", "#7ea474", "#5e8460"), trunk="#8a6a4e", cloud="#ffffff",
           flowers=["#fff8ec", "#f6dc7a", "#f2b8b0", "#c8b8e8"])
EVE = dict(sky=("#e9b89a", "#f9e0c0"), g=("#bfc994", "#94a874", "#829a64", "#728a58"), tree=("#a2ae80", "#7c8e68", "#5c7054"), trunk="#7a5c46", cloud="#fbe6d4",
           wall="#f6e4d0", shutter="#9a8a7a", fence="#c9a888")
NIGHT = dict(sky=("#0e1428", "#2a3456"), g=("#2a3450", "#1a2236", "#334060", "#2c3854"), tree=("#34425e", "#283450", "#1c2640"), trunk="#20242e", cloud="#3a4466")
BG = {}


def bgc(key, fn):
    if key not in BG:
        BG[key] = fn()
    return BG[key]


CUTS = {   # каждый план начинается с фразы, о которой он: доля сцены -> начало куска субтитров
    "hook": {.45: "Через час", .7: "в кузове грузовика", .88: "Мёртвой"},
    "intro": {.3: "Здесь живут", .62: "Есть"},
    "mama": {.5: "Дети её"},
    "tests": {.3: "Лучше всех", .74: "У всех троих"},
    "rules": {.26: "Норман всегда", .52: "Правил всего два", .76: "И не заходить"},
    "conny": {.2: "Сегодня это", .34: "Вечером дети", .68: "и Мама уводит"},
    "bunny": {.45: "Она не расставалась"},
    "decide": {.5: "Для этого"},
    "gate": {.28: "Дети заглядывают", .55: "Там лежит", .8: "Неподвижная"},
    "demons": {.25: "Они говорят", .9: "И о том"},
    "end": {.3: "Это", .6: "А кролик Конни"},
}


def cut_at(b, c):
    """Смена плана: начало фразы из CUTS (картинка меняется ровно с голосом), иначе ближайшее начало фразы к доле c."""
    if c <= 0:
        return b[1]
    ph = CUTS.get(b[0], {}).get(c)
    if ph:
        for ch in b[4]:
            if ch[2].replace("*", "").startswith(ph):
                return ch[0] - .15
    tg = b[1] + (b[2] - b[1]) * c; cs = b[4]
    st = [ch[0] for i, ch in enumerate(cs) if i > 0 and re.search(r"[.!?…»]$", cs[i - 1][2].replace("*", ""))]
    return min(st, key=lambda x: abs(x - tg)) - .15 if st else tg


def shot(t, b, cuts):
    return sum(t >= cut_at(b, c) for c in cuts)


def since(t, b, c):
    """Секунды с начала плана, который начинается на доле c сцены."""
    return t - cut_at(b, c)


def kid(Cm, name, X, Z, view="three", emo="спокойствие", pose=None, flip=False, lift=0.0, shadow=True, light=(1, 0)):
    x, y = Cm.p(X, lift, Z); s = Cm.k(Z) * 1.35 / 344; k = Cm.k(Z)
    o = ""
    if shadow:
        gx, gy = Cm.p(X, 0, Z)
        o += f'<ellipse cx="{gx + .3 * k * light[0]:.1f}" cy="{gy + .03 * k:.1f}" rx="{.5 * k:.1f}" ry="{.1 * k:.1f}" fill="#16201a" opacity=".22"/>'
    return o + C.char(name, view, emo, x=x, y=y, s=s, pose=pose, flip=flip)


def walker(Cm, name, t, t0, X0, Z, v, run=False, view="three", emo="спокойствие", vz=0.0):
    d = max(0.0, t - t0) * math.hypot(v, vz); X = X0 + max(0.0, t - t0) * v; Zz = Z + vz * max(0.0, t - t0)
    ph = 2 * math.pi * d * PPM / C.stride_units(run)
    return kid(Cm, name, X, Zz, view, emo, pose=dict(ph=ph, run=run), flip=v < 0)


def walk_to(Cm, name, t, t0, X, Z0, Z1, vz=.8, view="back", emo="испуг", lift=0.0):
    """Идёт от Z0 к Z1 (вглубь, спиной к камере) и останавливается: ноги шагают, пока идёт."""
    dt = max(0.0, t - t0); d = min(abs(Z1 - Z0), dt * abs(vz)); Zz = Z0 + d * (1 if Z1 > Z0 else -1)
    if d < abs(Z1 - Z0):
        return kid(Cm, name, X, Zz, view, emo, pose=dict(ph=2 * math.pi * d * PPM / C.stride_units()), lift=lift)
    return kid(Cm, name, X, Zz, view, emo, pose=dict(stand=True), lift=lift)


def mid(name, x, y, s, view="three", emo="спокойствие", flip=False, arms=None, rot=0.0):
    """Средний/крупный план: фигура стоит, низ уходит за кадр; y — точка ступней на экране."""
    return C.char(name, view, emo, x=x, y=y, s=s, flip=flip, pose=dict(stand=True, arms=arms or [None, None]), head_rot=rot)


def prone(name, x, y, s, emo="испуг", view="front", flip=False, cover=False):
    """Ребёнок лежит на животе лицом к нам (под грузовиком): спина и ноги уходят от камеры и почти не видны,
    видны голова, плечи и предплечья на земле. (x, y) — точка земли под подбородком; s — масштаб головы."""
    c = C.CH[name]; sk, sks, skol = c.get("skin", (C.SKIN, C.SKIN_S, C.SKIN_OL))
    cl, cls, clo = "#f4efe6", "#e2dace", "#d6cbbb"
    tr = f'translate({x:.1f} {y:.1f}) scale({-s if flip else s:.3f} {s:.3f})'
    o = f'<g transform="{tr}">'
    o += '<ellipse cx="0" cy="8" rx="120" ry="14" fill="#000" opacity=".35"/>'   # тень на земле
    o += f'<path d="M-46 -40 Q0 -58 46 -40 L52 -24 Q0 -36 -52 -24 Z" fill="{cls}" stroke="{clo}" stroke-width="2"/>'   # спина уходит вдаль
    o += f'<path d="M-62 4 Q-66 -30 -40 -36 Q0 -44 40 -36 Q66 -30 62 4 Z" fill="{cl}" stroke="{clo}" stroke-width="2.2"/>'   # плечи
    for sg in (-1, 1):   # предплечья лежат на земле, кисти впереди
        o += f'<path d="M{sg * 50} -6 Q{sg * 70} 2 {sg * 30} 6 L{sg * 14} 4" stroke="{clo}" stroke-width="22" stroke-linecap="round" fill="none"/>'
        o += f'<path d="M{sg * 50} -6 Q{sg * 70} 2 {sg * 30} 6 L{sg * 14} 4" stroke="{cl}" stroke-width="18" stroke-linecap="round" fill="none"/>'
        if not (cover and sg == 1):
            o += f'<ellipse cx="{sg * 12}" cy="4" rx="11" ry="7" fill="{sk}" stroke="{skol}" stroke-width="1.6"/>'
    o += f'<g transform="translate(0 -40)">{C.head(c, view, emo)}</g>'
    o += '</g>'
    return o


def cover_hand(x, y, s, flip=False):
    """Ладонь, зажимающая рот (рука лежащего рядом), пальцы поверх губ."""
    sk, skol = C.SKIN, C.SKIN_OL
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({-s if flip else s:.3f} {s:.3f})">'
            f'<path d="M70 26 Q40 22 22 14" stroke="#d6cbbb" stroke-width="24" stroke-linecap="round" fill="none"/>'
            f'<path d="M70 26 Q40 22 22 14" stroke="#f4efe6" stroke-width="20" stroke-linecap="round" fill="none"/>'
            f'<path d="M22 4 Q-4 -2 -18 4 Q-22 12 -14 18 Q4 24 24 22 Z" fill="{sk}" stroke="{skol}" stroke-width="1.8"/>'
            f'<path d="M-10 6 Q4 8 16 6 M-12 12 Q4 15 18 13" stroke="{skol}" stroke-width="1.3" fill="none"/></g>')


def bunny(x, y, s, rot=0):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<ellipse cx="-9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(-12 -9 -58)"/>'
            f'<ellipse cx="-9" cy="-58" rx="3" ry="15" fill="#f2c8c0" transform="rotate(-12 -9 -58)"/>'
            f'<ellipse cx="9" cy="-58" rx="7" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2" transform="rotate(14 9 -58)"/>'
            f'<ellipse cx="9" cy="-58" rx="3" ry="15" fill="#f2c8c0" transform="rotate(14 9 -58)"/>'
            f'<ellipse cx="0" cy="0" rx="20" ry="22" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<path d="M-6 6 Q0 10 6 6" stroke="#cdbcaa" stroke-width="1.5" fill="none"/><path d="M-3 -8 L-3 14 M3 -8 L3 14" stroke="#ddd0c2" stroke-width="1" stroke-dasharray="2 2"/>'
            f'<circle cx="0" cy="-32" r="17" fill="#f1e6dc" stroke="#cdbcaa" stroke-width="2"/>'
            f'<circle cx="-6" cy="-34" r="2" fill="#5a4a42"/><circle cx="6" cy="-34" r="2" fill="#5a4a42"/><path d="M-2 -28 L0 -26 L2 -28" stroke="#b08a80" stroke-width="1.2" fill="none"/>'
            f'<path d="M-9 -18 L0 -14 L9 -18 L9 -10 L0 -14 L-9 -10 Z" fill="#7fa0c8"/><circle cx="-14" cy="12" r="6" fill="#ece0d4" stroke="#cdbcaa" stroke-width="1.5"/><circle cx="14" cy="12" r="6" fill="#ece0d4" stroke="#cdbcaa" stroke-width="1.5"/></g>')


def flower(x, y, s, rot=0, open_=1.0):
    """Красный цветок из этого мира: длинный тонкий стебель воткнут в грудь, цветок как лилия — шесть узких лепестков
    загибаются назад, длинные тычинки. Насыщенно-красный, к центру темнее."""
    o = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
    o += '<path d="M0 0 Q4 -60 -2 -130" stroke="#3e6a3e" stroke-width="7" fill="none" stroke-linecap="round"/>'
    o += '<path d="M1 -50 Q-30 -66 -40 -48 Q-20 -40 1 -50 Z" fill="#4e7e4a"/><path d="M0 -84 Q26 -104 38 -88 Q18 -78 0 -84 Z" fill="#5a8a52"/>'
    o += '<g transform="translate(-2 -132)">'
    for j, a in enumerate(range(-150, 210, 60)):
        L = 54 * open_; c = "#b4202a" if j % 2 else "#d0303a"
        o += (f'<path d="M0 0 C{-12} {-L * .45:.0f} {-10} {-L * .85:.0f} {4} {-L:.0f} C{14} {-L * .8:.0f} {10} {-L * .4:.0f} 0 0 Z" fill="{c}" transform="rotate({a})"/>'
              f'<path d="M0 0 C-3 {-L * .4:.0f} -1 {-L * .7:.0f} 3 {-L * .9:.0f}" stroke="#ff7a74" stroke-width="2" fill="none" opacity=".6" transform="rotate({a})"/>')
    for a in range(-40, 50, 20):   # тычинки
        o += f'<path d="M0 0 Q4 -30 {16 * math.sin(math.radians(a)):.0f} -46" stroke="#e8c070" stroke-width="2" fill="none" transform="rotate({a})"/><circle cx="{16 * math.sin(math.radians(a)):.0f}" cy="-47" r="3.5" fill="#f2d48a" transform="rotate({a})"/>'
    return o + '<circle r="9" fill="#5a0e14"/></g></g>'


# Конни мёртвая: лежит на боку, свернувшись, как эмбрион (колени к груди, голова опущена), глаза закрыты, кожа бледная
def _conny_dead():
    c = C.CH["Конни"]; old = c.get("skin")
    c["skin"] = ("#e8e0dc", "#d0c6c2", "#a89a96")          # бледная, сероватая, без румянца
    try:
        fig = C.char("Конни", "side", "мертва", x=0, y=0, s=3.3, pose=dict(legs=[(125, 150), (117, 144)], arms=[(40, 60), (50, 62)]), flip=False, head_rot=22)
    finally:
        if old is None:
            c.pop("skin")
        else:
            c["skin"] = old
    fig = re.sub(r'<ellipse cx="0" cy="2"[^>]*/>', "", fig, count=1)   # тень «стоя» не нужна
    dull = ('<defs><filter id="dull" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values=".55"/></filter></defs>')
    return dull + f'<g filter="url(#dull)" transform="translate(170 1010) rotate(90)">{fig}</g>'


CONNY_DEAD = _conny_dead()
FLOWER_XY = (668, 1040)
FLOWER_ROT = 150


def truck_inside(t, l, zoom=1.0):
    """Внутри кузова под тентом: смотрим с заднего борта вглубь. Дуги каркаса полукругом, зелёный брезент, доски пола,
    лунный свет из-за спины. Конни лежит поперёк кузова, в груди красный цветок. Без крови."""
    Ci = Cam(540, 760, 1000, 1.25)
    o = '<rect x="-300" y="-300" width="1680" height="2520" fill="#0d110c"/>'
    ribs = [1.6 + j * .75 for j in range(7)]
    def arch(Z, sc=1.0):
        pts = [(-1.15, 0, Z), (-1.15, .9, Z)]
        for q in range(13):
            a = math.pi * q / 12; pts.append((-1.15 * math.cos(a), .9 + 1.1 * math.sin(a), Z))
        pts += [(1.15, .9, Z), (1.15, 0, Z)]
        return [Ci.p(*p) for p in pts]
    for j in range(len(ribs) - 1, 0, -1):   # брезент между дугами: дальше темнее
        A, B = arch(ribs[j]), arch(ribs[j - 1])
        sh = .5 + .5 * j / len(ribs)
        col = W.mix("#55663e", "#0d110c", sh)
        o += '<polygon points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in A + B[::-1]) + f'" fill="{col}"/>'
        o += '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in B) + f'" fill="none" stroke="{W.mix("#2e3824", "#0d110c", sh)}" stroke-width="{max(2, 12 / ribs[j - 1]):.1f}"/>'
    fl = [Ci.p(-1.15, 0, 1.0), Ci.p(1.15, 0, 1.0), Ci.p(1.15, 0, ribs[-1]), Ci.p(-1.15, 0, ribs[-1])]
    o += '<polygon points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in fl) + '" fill="#2c2620"/>'
    for j in range(1, 8):
        X = -1.15 + j * 2.3 / 8
        o += W.line(Ci, (X, 0, 1.0), (X, 0, ribs[-1]), "#1a1612", 3)
    # лунный свет из-за спины: светлое пятно-арка на полу и на брезенте
    o += F.beam([Ci.p(-.9, 0, 1.0), Ci.p(.9, 0, 1.0), Ci.p(.6, 0, 3.4), Ci.p(-.6, 0, 3.4)], "#9fb2e0", .16, t)
    o += F.sun(540, 1400, 900, "#b8c8f0", .14)
    o += CONNY_DEAD
    o += flower(*FLOWER_XY, 1.3 + .02 * math.sin(l * 2), FLOWER_ROT)
    o += F.motes(t, 18, 75, "#d8e0f8", .4, size=(1.2, 3), drift=(3, -4))
    o += '<path d="M-60 2000 L-60 1720 Q540 1660 1140 1720 L1140 2000 Z" fill="#141a12"/><path d="M-60 1720 Q540 1660 1140 1720" stroke="#2a3324" stroke-width="10" fill="none"/>'   # задний борт у камеры
    return o


def monster(x, y, h, step=0.0, eye=1.0, lean=0.0, var=0, head_rot=0.0, talk=0.0, spear=False, arm=0.0, head_s=1.0, stretch=1.0):
    """Базовый демон (по кадру владельца ref/demons-base.jpg): огромное мускулистое тёмное тело, тёмно-синий капюшон-плащ
    на голове и плечах, вместо лица белая костяная маска-щит с трещинами, острая книзу, на ней один или два глаза друг над другом,
    белые рога из-под капюшона, длинные бледные руки с длинными когтями. var: 0 — два рога и два глаза, 1 — один глаз и зубы,
    2 — бараний рог и оскал черепа. Ключевых и звероподобных демонов здесь нет: их делать только по описанию владельца."""
    s = h / 600; BODY, BODYS, CLOAK, CLOAKH = "#423f50", "#2a2836", "#1d2032", "#30344c"
    MASK, MASKS, CRACK, HAND, CLAW = "#ece7ef", "#bdb4c6", "#8f86a0", "#bfaead", "#f1ebe6"
    o = f'<g transform="translate({x:.1f} {y:.1f}) rotate({lean:.2f}) scale({s:.3f} {s * stretch:.3f})">'
    for sg, ph in ((-1, 0), (1, math.pi)):   # ноги: толстые бёдра, колено вперёд, когти на пальцах
        a = 10 * math.sin(step + ph); kx = sg * 62 + a * 3; fx = sg * 70 + a * 6
        o += f'<path d="M{sg * 70} -250 Q{kx + sg * 40:.0f} -170 {kx:.0f} -110 Q{fx - sg * 10:.0f} -50 {fx:.0f} -10" stroke="{BODY}" stroke-width="70" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M{sg * 50} -240 Q{kx + sg * 20:.0f} -170 {kx - sg * 12:.0f} -115" stroke="{BODYS}" stroke-width="16" fill="none" stroke-linecap="round"/>'
        for c in (-1, 0, 1):
            o += f'<path d="M{fx + c * 16:.0f} -6 q{c * 6 + 4:.0f} 10 {c * 10 + 10:.0f} 14" stroke="{CLAW}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    # торс: широкие плечи, грудь горбом вперёд
    o += f'<path d="M-150 -380 Q-175 -300 -110 -230 Q0 -200 110 -230 Q175 -300 150 -380 Q0 -430 -150 -380 Z" fill="{BODY}"/>'
    o += f'<path d="M-70 -300 Q0 -280 70 -300" stroke="{BODYS}" stroke-width="8" fill="none"/><path d="M0 -360 L0 -240" stroke="{BODYS}" stroke-width="6"/>'
    if spear:   # копьё в правой руке (как на кадре владельца): длинное древко, широкий наконечник наверху
        hx_ = 232 + 6 * math.sin(step * .5 + 1)
        o += f'<path d="M{hx_ + 30:.0f} 120 L{hx_ - 70:.0f} -1150" stroke="#7d8496" stroke-width="18" stroke-linecap="round"/><path d="M{hx_ + 26:.0f} 120 L{hx_ - 74:.0f} -1150" stroke="#b9c0cf" stroke-width="5" opacity=".7"/>'
        o += f'<path d="M{hx_ - 70:.0f} -1140 L{hx_ - 100:.0f} -1230 L{hx_ - 82:.0f} -1400 L{hx_ - 52:.0f} -1232 Z" fill="#c9cfdb"/><path d="M{hx_ - 82:.0f} -1400 L{hx_ - 77:.0f} -1150" stroke="#8a90a0" stroke-width="3"/>'
    for sg in (-1, 1):   # руки: плечо-шар, предплечье вниз, бледная кисть с длинными когтями
        sw = 6 * math.sin(step * .5 + sg)
        if sg == -1 and arm:   # жест свободной рукой, когда говорит: кисть поднимается вперёд-вбок
            sw = -40 * arm
        o += f'<ellipse cx="{sg * 150}" cy="-360" rx="62" ry="54" fill="{BODY}"/><ellipse cx="{sg * 160}" cy="-372" rx="30" ry="18" fill="#4a4858" opacity=".55"/>'
        o += f'<path d="M{sg * 165} -330 Q{sg * 230} -270 {sg * 232 + sw:.0f} -190" stroke="{BODY}" stroke-width="58" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M{sg * 205} -300 Q{sg * 245} -250 {sg * 248 + sw:.0f} -200" stroke="#555266" stroke-width="10" fill="none" stroke-linecap="round" opacity=".6"/>'
        hx = sg * 232 + sw
        gy = -110 * arm if sg == -1 else 0
        if gy:
            o += f'<path d="M{sg * 200} -300 L{hx:.0f} {-200 + gy:.0f}" stroke="{BODY}" stroke-width="56" stroke-linecap="round"/>'
        o += f'<g transform="translate(0 {gy:.0f})">'
        o += f'<path d="M{hx - 30:.0f} -195 Q{hx:.0f} -215 {hx + 30:.0f} -195 L{hx + 26:.0f} -150 Q{hx:.0f} -138 {hx - 26:.0f} -150 Z" fill="{HAND}"/>'
        for c in range(4):   # когти: длинные, загнуты внутрь
            cx = hx - 22 + c * 15
            o += f'<path d="M{cx:.0f} -150 Q{cx + sg * 2:.0f} -110 {cx - sg * 14:.0f} -80" stroke="{CLAW}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            o += f'<path d="M{cx:.0f} -192 L{cx:.0f} -156" stroke="#9c8a8a" stroke-width="2.5"/>'
        o += '</g>'
    o += f'<g transform="rotate({head_rot:.2f} 0 -380) translate(0 -380) scale({head_s:.3f}) translate(0 380)">'
    # капюшон-плащ: острый капюшон обтягивает маску, ниже тяжело спадает на плечи, края неровные
    o += (f'<path d="M0 -650 Q60 -630 88 -560 Q100 -470 120 -420 Q190 -380 205 -300 L170 -280 L150 -310 L120 -270 L80 -300 L40 -262 L0 -295 '
          f'L-40 -262 L-80 -300 L-120 -270 L-150 -310 L-170 -280 L-205 -300 Q-190 -380 -120 -420 Q-100 -470 -88 -560 Q-60 -630 0 -650 Z" fill="{CLOAK}"/>')
    o += f'<path d="M0 -615 Q52 -590 62 -520 Q66 -440 0 -340 Q-66 -440 -62 -520 Q-52 -590 0 -615 Z" fill="#0b0c18"/>'   # тень внутри капюшона
    o += f'<path d="M70 -600 Q96 -500 126 -430 Q170 -390 190 -320" stroke="{CLOAKH}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M-80 -420 Q-120 -360 -110 -290 M95 -410 Q120 -350 105 -285 M-40 -350 Q-50 -310 -40 -270" stroke="#14162a" stroke-width="7" fill="none" stroke-linecap="round"/>'
    # рога из-под капюшона
    if var == 2:   # бараний рог, загнут назад
        o += f'<path d="M40 -560 Q120 -640 150 -560 Q160 -500 120 -470" stroke="#d9d0d8" stroke-width="26" fill="none" stroke-linecap="round"/>'
        for q in range(5):
            o += f'<path d="M{70 + q * 18} {-600 + q * 22} l14 -10" stroke="{CRACK}" stroke-width="3"/>'
    else:
        for sg in (-1, 1):
            o += f'<path d="M{sg * 36} -575 Q{sg * 52} -640 {sg * 62} -690 Q{sg * 30} -640 {sg * 14} -590 Z" fill="{MASK}"/><path d="M{sg * 44} -600 L{sg * 56} -660" stroke="{MASKS}" stroke-width="4"/>'
    # маска-щит: острая книзу, тень с правого края, трещины
    o += f'<path d="M-50 -585 Q0 -605 50 -585 Q62 -500 42 -430 Q22 -370 0 -350 Q-22 -370 -42 -430 Q-62 -500 -50 -585 Z" fill="{MASK}"/>'
    o += f'<path d="M50 -585 Q62 -500 42 -430 Q22 -370 0 -350 Q24 -420 30 -500 Q34 -560 50 -585 Z" fill="{MASKS}" opacity=".7"/>'
    o += f'<path d="M0 -598 L4 -560 L-8 -530 M-40 -520 L-20 -505 L-24 -470 M30 -470 L16 -440 L22 -410 M-30 -420 L-12 -400" stroke="{CRACK}" stroke-width="2.6" fill="none" stroke-linejoin="round"/>'
    eyes = [-525, -455] if var == 0 else [-505]
    for ey in eyes:   # глаз: жёлто-оливковая радужка, тёмный зрачок; светится, когда демон говорит
        o += f'<ellipse cx="0" cy="{ey}" rx="17" ry="17" fill="#3a3346"/><circle cx="0" cy="{ey}" r="13" fill="#c9bf86"/><circle cx="0" cy="{ey}" r="6" fill="#1a1620"/><circle cx="-4" cy="{ey - 4}" r="2.5" fill="#fff"/>'
        o += f'<circle cx="0" cy="{ey}" r="26" fill="#f0e090" opacity="{.35 * eye:.2f}"/><circle cx="0" cy="{ey}" r="13" fill="#fff4b0" opacity="{.45 * eye:.2f}"/>'
    if var in (1, 2):   # оскал внизу маски; talk открывает челюсть
        jd = 16 * talk
        if jd > .5:
            o += f'<path d="M-30 -421 L30 -421 L22 {-421 + jd + 18:.0f} L-22 {-421 + jd + 18:.0f} Z" fill="#120d16"/>'
        for q in range(7):
            tx = -27 + q * 9
            o += f'<path d="M{tx} -420 L{tx + 4} {-398 + abs(q - 3) * 3} L{tx + 8} -420" fill="#fbf7f2" stroke="{CRACK}" stroke-width="1.5"/>'
            o += f'<path d="M{tx} {-398 + jd:.1f} L{tx + 4} {-414 + jd + abs(q - 3) * 2:.1f} L{tx + 8} {-398 + jd:.1f}" fill="#efe9e2" stroke="{CRACK}" stroke-width="1.5"/>' if jd > .5 else ""
        o += f'<path d="M-32 -421 L32 -421" stroke="{CRACK}" stroke-width="3"/>'
    return o + '</g></g>'


def paper():
    return ('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/>'
            '<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .4  0 0 0 0 .32  0 0 0 .05 0"/></filter>'
            '<radialGradient id="vg" cx=".5" cy=".45" r=".78"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>'
            '<radialGradient id="vgd" cx=".5" cy=".45" r=".75"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>')


def fin(body, dark=False, warm=False):
    over = '<rect width="1080" height="1920" filter="url(#paper)"/>'
    over += f'<rect width="1080" height="1920" fill="url(#{"vgd" if dark else "vg"})"/>'
    if warm:
        over += '<rect width="1080" height="1920" fill="#ffb060" opacity=".06"/>'
    return doc(body + over, paper())


# ------------------------------------------------------------- фоны
def bg_estate(Cm, P, night=False, lit=0.0, seed=1, path_on=True, mz=30):
    hy = Cm.vy - Cm.f * Cm.h / 1000
    o = W.sky(P, Cm.vy, seed, clouds=not night, stars=night, moon=(830, 260, 46) if night else None)
    o += W.far_forest(Cm, P, 90, 16, seed + 1) + W.far_forest(Cm, P, 70, 13, seed + 2)
    o += W.ground(Cm, P, Cm.vy, seed + 3, tufts=220 if not night else 140, flowers=0 if night else 40)
    # лес начинается метрах в пятидесяти от дома: сзади и по бокам поляны
    o += W.forest_band(Cm, P, mz + 48, 18, seed + 4, step=3.2, x0=-90, x1=90)
    o += W.forest_band(Cm, P, mz + 20, 17, seed + 6, step=3.4, x0=-95, x1=-52) + W.forest_band(Cm, P, mz + 20, 17, seed + 7, step=3.4, x0=52, x1=95)
    o += W.meadow_hills(Cm, P, seed + 8, z0=mz + 3, z1=mz + 46, night=night)
    o += W.conifer(Cm, P, 25, mz + 4, 15, seed=seed) if not night else W.conifer(Cm, P, 25, mz + 4, 15, seed=seed).replace("#3e5a3c", "#1a2232")
    o += W.manor(Cm, P, 0, mz, night=night, lit=lit)
    o += W.meadow_hills(Cm, P, seed + 9, z0=11, z1=mz - 4, xr=40, night=night, hmin=.2, hmax=.5)   # пологие бугры перед домом, без тропинки
    return o


def bg_class(Cm, from_board=False):
    """Комната тестов почти вся белая: стены, парты, стулья. from_board: камера стоит у доски и смотрит на класс,
    вдали задняя стена с окнами и полками."""
    if from_board:
        o = wood_room(Cm, 1.0, D=11, back_win=2, win_left=3, seed=42, furniture=False, pictures=False, pal=WHITE)
        return o + W.shelf(Cm, 3.9, 10.4) + W.shelf(Cm, -3.9, 10.4, seed=9)
    o = wood_room(Cm, 1.0, D=13, back_win=0, win_left=3, seed=41, furniture=False, pictures=False, pal=WHITE)
    o += W.blackboard(Cm, 0, 12.99) + W.shelf(Cm, 3.8, 12.3) + W.shelf(Cm, -3.8, 12.3, seed=9)
    return o


WOOD = dict(wall="#c29262", floor="#9a6c44", ceil="#ad8056", beam="#6e4a2e", post="#7a5234", furn="#a2744a", top="#b88a5c")
WHITE = dict(wall="#f1ede5", floor="#d9cbb2", ceil="#f6f2ea", beam="#e0d9cc", post="#e6e0d4", furn="#f4f1ea", top="#fdfbf6", bg="#ece6da", lines=.07)   # комната тестов почти вся белая


def dining_table(Cm, tz, X0=-3.4, X1=3.4, plates=True, seed=0):
    """Длинный деревянный стол со скатертью и стульями с обеих сторон (дальние спинкой от нас, ближние спинкой к нам)."""
    wd = WOOD["furn"]; o = ""
    xs = [X0 + .5 + j * (X1 - X0 - 1.0) / 5 for j in range(6)]
    for X in xs:
        o += W.chair(Cm, X, tz + 1.5, wood=wd, back_far=True)
    o += W.box(Cm, X0, X1, .72, .8, tz, tz + 1.2, "#946a44", "#865c38", WOOD["top"])
    for X in (X0 + .2, X1 - .3):
        for Zz in (tz + .1, tz + 1.0):
            o += W.box(Cm, X, X + .1, 0, .72, Zz, Zz + .1, "#7a5232", "#6e4a2c", "#946a44")
    o += W.poly(Cm, [(X0 + .1, .801, tz + .05), (X1 - .1, .801, tz + .05), (X1 - .1, .801, tz + 1.15), (X0 + .1, .801, tz + 1.15)], "#f8f2e6")
    o += W.poly(Cm, [(X0 + .1, .801, tz + .05), (X1 - .1, .801, tz + .05), (X1 - .1, .5, tz + .05), (X0 + .1, .5, tz + .05)], "#efe6d6", ' stroke="#d8ccb8" stroke-width="2"')
    if plates:
        for X in xs:
            for zz in (tz + .35, tz + .85):
                p = Cm.p(X, .81, zz); k = Cm.k(zz)
                o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{.18 * k:.1f}" ry="{.05 * k:.1f}" fill="#ffffff" stroke="#d8ccc0" stroke-width="1"/>'
                q = Cm.p(X + .28, .81, zz - .03)
                o += f'<rect x="{q[0]:.1f}" y="{q[1] - .13 * k:.1f}" width="{.06 * k:.1f}" height="{.13 * k:.1f}" fill="#dfeaf0" opacity=".8"/>'
        for X in (X0 + (X1 - X0) * .33, X0 + (X1 - X0) * .66):   # хлеб и кувшин на середине
            p = Cm.p(X, .81, tz + .6); k = Cm.k(tz + .6)
            o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1] - .05 * k:.1f}" rx="{.22 * k:.1f}" ry="{.08 * k:.1f}" fill="#c98a48"/>'
            o += f'<rect x="{p[0] + .3 * k:.1f}" y="{p[1] - .28 * k:.1f}" width="{.12 * k:.1f}" height="{.28 * k:.1f}" rx="{.03 * k:.1f}" fill="#e8eef0" stroke="#b8c4c8" stroke-width="1"/>'
    for X in xs:
        o += W.chair(Cm, X, tz - .3, wood=wd, back_far=False)
    return o


def wood_room(Cm, P_light=1.0, D=12, Wd=10, H=3.4, back_win=3, win_left=2, seed=31, furniture=True, pictures=True, pal=None):
    """Всё внутри дома из дерева: стены из вертикальных досок, пол из досок, потолок с тёмными балками, столбы,
    буфет с посудой, высокие часы, картины в рамах, подвесные лампы."""
    import random as _r
    pal = pal or WOOD
    r = _r.Random(seed); x0, x1, z0, z1 = -Wd / 2, Wd / 2, 1.0, D
    o = f'<rect x="-300" y="-400" width="1680" height="2800" fill="{pal.get("bg", "#a87c52")}"/>' + W.room(Cm, Wd, D, H, pal["wall"], pal["floor"], pal["ceil"], win_left=win_left, light=P_light, back_win=0)
    dk = W.mix(pal["wall"], "#000000", pal.get("lines", .2))
    xx = x0
    while xx < x1:   # доски задней стены
        o += W.line(Cm, (xx, 0, z1 - .005), (xx, H, z1 - .005), dk, 1.3); xx += .32
    for side, xw in ((0, x0), (1, x1)):   # доски боковых стен (между окнами тоже)
        zz = z0
        while zz < z1:
            o += W.line(Cm, (xw, 0, zz), (xw, H, zz), dk, 1.1); zz += .38
    for _ in range(18):   # сучки
        X = r.uniform(x0 + .2, x1 - .2); Y = r.uniform(.4, H - .3); p = Cm.p(X, Y, z1 - .01); k = Cm.k(z1)
        o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{.04 * k:.1f}" ry="{.07 * k:.1f}" fill="{W.mix(pal["wall"], "#000000", .3)}" opacity=".5"/>'
    for y0_, y1_ in ((.95, 1.05), (2.55, 2.62)):   # перила-рейки по стенам
        o += W.poly(Cm, [(x0, y0_, z1 - .01), (x1, y0_, z1 - .01), (x1, y1_, z1 - .01), (x0, y1_, z1 - .01)], pal["post"])
        o += W.poly(Cm, [(x0, y0_, z0), (x0, y0_, z1), (x0, y1_, z1), (x0, y1_, z0)], pal["post"])
        o += W.poly(Cm, [(x1, y0_, z0), (x1, y0_, z1), (x1, y1_, z1), (x1, y1_, z0)], pal["post"])
    for j in range(back_win):   # окна в задней стене с деревянными рамами
        xc = x0 + (j + 1) * Wd / (back_win + 1)
        o += W.window_front(Cm, xc - .55, xc + .55, 1.3, 2.4, z1 - .02, {"shutter": "#8aa09a"}, lit=.0, shutters=False)
        o += W.poly(Cm, [(xc - .65, 1.22, z1 - .03), (xc + .65, 1.22, z1 - .03), (xc + .65, 1.3, z1 - .03), (xc - .65, 1.3, z1 - .03)], pal["post"])
    for xc in ((x0 + Wd / (back_win + 1) * 1.5, x0 + Wd / (back_win + 1) * 2.5) if pictures else ()):   # картины между окнами
        o += W.poly(Cm, [(xc - .3, 1.6, z1 - .03), (xc + .3, 1.6, z1 - .03), (xc + .3, 2.2, z1 - .03), (xc - .3, 2.2, z1 - .03)], "#5a3a22")
        o += W.poly(Cm, [(xc - .24, 1.66, z1 - .04), (xc + .24, 1.66, z1 - .04), (xc + .24, 2.14, z1 - .04), (xc - .24, 2.14, z1 - .04)], r.choice(["#8fae8a", "#c9b07a", "#9ab4c8"]))
        o += W.poly(Cm, [(xc - .24, 1.66, z1 - .05), (xc + .24, 1.66, z1 - .05), (xc + .1, 1.9, z1 - .05)], "#6a8a5a", 'opacity=".7"')
    for zz in (z0 + 3, z0 + 6.5, z1 - .2):   # столбы вдоль стен
        for xw, s_ in ((x0, 1), (x1, -1)):
            o += W.box(Cm, min(xw, xw + .25 * s_), max(xw, xw + .25 * s_), 0, H, zz - .12, zz + .12, pal["post"], W.mix(pal["post"], "#000000", .2), pal["post"])
    o += W.box(Cm, -.15, .15, H - .25, H, z0, z1, pal["beam"], W.mix(pal["beam"], "#000000", .2), pal["beam"])   # продольная балка
    if not furniture:
        return o
    # буфет с тарелками справа у задней стены
    bx, bz = x1 - 1.3, z1 - .5
    o += W.box(Cm, bx - .8, bx + .8, 0, .9, bz - .1, bz + .4, pal["furn"], W.mix(pal["furn"], "#000000", .2), pal["top"])
    o += W.box(Cm, bx - .75, bx + .75, .9, 2.2, bz + .15, bz + .4, W.mix(pal["furn"], "#000000", .15), W.mix(pal["furn"], "#000000", .25), pal["top"])
    for y_ in (1.25, 1.65, 2.05):
        o += W.poly(Cm, [(bx - .72, y_, bz + .14), (bx + .72, y_, bz + .14), (bx + .72, y_ + .04, bz + .14), (bx - .72, y_ + .04, bz + .14)], pal["top"])
        for q in range(6):
            p = Cm.p(bx - .6 + q * .24, y_ + .17, bz + .13); k = Cm.k(bz)
            o += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{.1 * k:.1f}" fill="#f6f2ea" stroke="#9ab0c4" stroke-width="{max(1, .015 * k):.1f}"/>'
    for dx in (-.4, .4):
        o += W.poly(Cm, [(bx + dx - .3, .15, bz - .11), (bx + dx + .3, .15, bz - .11), (bx + dx + .3, .75, bz - .11), (bx + dx - .3, .75, bz - .11)], "none", f'stroke="{W.mix(pal["furn"], "#000000", .3)}" stroke-width="2"')
    # высокие часы слева
    cx_, cz_ = x0 + .9, z1 - .4
    o += W.box(Cm, cx_ - .25, cx_ + .25, 0, 2.3, cz_ - .1, cz_ + .2, "#7a4e2e", "#643e22", "#8a5a36")
    p = Cm.p(cx_, 1.9, cz_ - .11); k = Cm.k(cz_)
    o += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{.17 * k:.1f}" fill="#f4ecd8" stroke="#3a2614" stroke-width="{max(1, .02 * k):.1f}"/>'
    o += f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1] - .12 * k:.1f}" stroke="#2a1a0c" stroke-width="{max(1, .015 * k):.1f}"/><line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{p[0] + .08 * k:.1f}" y2="{p[1]:.1f}" stroke="#2a1a0c" stroke-width="{max(1, .015 * k):.1f}"/>'
    q = Cm.p(cx_, 1.0, cz_ - .11)
    o += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{.09 * k:.1f}" fill="#d8b050"/>'
    return o


def hanging_lamps(Cm, zs=(4.0, 7.5, 10.5), H=3.4):
    o = ""
    for zz in zs:
        if zz <= getattr(Cm, "oz", 0) + .6:
            continue
        top = Cm.p(0, H, zz); p = Cm.p(0, 2.55, zz); k = Cm.k(zz)
        o += f'<line x1="{top[0]:.1f}" y1="{top[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="#3a2a1c" stroke-width="{max(1, .015 * k):.1f}"/>'
        o += f'<circle cx="{p[0]:.1f}" cy="{p[1] + .2 * k:.1f}" r="{.6 * k:.1f}" fill="#ffd890" opacity=".14"/>'
        o += f'<path d="M{p[0] - .08 * k:.1f} {p[1]:.1f} L{p[0] + .08 * k:.1f} {p[1]:.1f} L{p[0] + .26 * k:.1f} {p[1] + .2 * k:.1f} L{p[0] - .26 * k:.1f} {p[1] + .2 * k:.1f} Z" fill="#5e7a5a"/>'
        o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1] + .2 * k:.1f}" rx="{.26 * k:.1f}" ry="{.05 * k:.1f}" fill="#fff0c0"/>'
    return o


def bg_dining(Cm, P_light=1.0, tz=5.2, tables=True):
    o = wood_room(Cm, P_light)
    if tables:
        o += dining_table(Cm, tz + 3.2, plates=True)
        o += dining_table(Cm, tz, plates=True)
    return o + hanging_lamps(Cm)


def bg_gate(Cm, opn, night=True, truck_on=True, lamp=1.0, seed=11, flap=0.0):
    """Ворота: кирпичная стена уходит выше кадра, в ней глубокий тёмный арочный проём. В дальнем конце проёма,
    уже во дворе за стеной, стоит армейский грузовик задом к воротам."""
    P = NIGHT if night else DAY; Zw = 14; Zt = Zw + W.GATE["D"] + 1.4
    o = W.sky(P, Cm.vy, seed, clouds=not night, stars=night)
    o += W.far_forest(Cm, P, 60, 14, seed + 1) + W.ground(Cm, P, Cm.vy, seed + 2, tufts=180, flowers=0 if night else 30)
    o += W.forest_band(Cm, P, 30, 12, seed + 3, step=2.4)
    if night:   # за стеной ночью лес почти чёрный, видно только силуэт грузовика
        o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".9"/>'
    if truck_on:
        o += W.path(Cm, P, 0, 0, Zw, 30, 1.6, "#3a4460" if night else "#d8caa6", seed + 4)
        if lamp > 0:
            g = Cm.p(0, 0, Zt); kk = Cm.k(Zt)
            o += f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="{3 * kk:.1f}" ry="{.6 * kk:.1f}" fill="#ffd98a" opacity=".14"/>'
        o += W.truck_rear(Cm, 0.0, Zt, night=night, flap=max(flap, .18 * opn))
    o += W.wall_gate(Cm, P, Zw, night=night, lamp=lamp, wicket=opn)
    o += W.path(Cm, P, 0, 0, 2.5, Zw - .2, 1.4, "#3a4460" if night else "#e2d4b2", seed + 5)
    if night:
        o += F.wash("#8ea8e0", .12, 540, -200, 1600) + W.fog(Cm.vy + 40, "#5a6688", .16)
    return o


# ------------------------------------------------------------- сцены
# У каждого плана своё движение камеры по миру (CamM: наезд oz, проезд ox, кран h), передний план размыт и едет быстрее,
# в воздухе пыльца, пылинки или светлячки, свет лучами. Простых наездов зумом почти нет.
SUNXY = (120, 230)            # солнце слева сверху (тени вправо, как в world.SUN)
FG_DAY = ("#3f5a3a", "#5d7c50")
FG_NIGHT = ("#121a2c", "#1e2a40")
FG_EVE = ("#4a4a32", "#6e6a44")


def day_air(t, par=(0, 0), n=34, sunxy=SUNXY, ray_a=.2, seed=1):
    return F.rays(sunxy[0], sunxy[1], 25, 80, 7, 2300, "#fff4cf", ray_a, seed, t) + F.motes(t, n, seed + 1, "#fffbe6", .55, par=par, size=(1.4, 4))


def night_air(t, par=(0, 0), n=18, seed=3):
    return F.motes(t, n, seed, "#e8f59a", .9, area=(0, 700, 1080, 1800), size=(2, 4), drift=(10, -6), par=par, glow=True, blink=True)


def s_hook(t, u, b):
    k = shot(t, b, [.45, .7, .88])
    if k == 0:   # ночь: наезд из-за спин к открытым воротам, грузовик под фонарём, у фонаря вьются мотыльки
        l = since(t, b, 0); m = ss(l / 3.6)
        Cm = F.CamM(540, 1060, 1400, 1.1 + .25 * m, oz=1.3 * m, ox=-.15 * m)
        o = bg_gate(Cm, 1.0)
        lx, ly = Cm.p(0, W.GATE_LAMP[1] + .2, 14 + W.GATE["D"] - .3)
        o += F.rays(lx, ly, 60, 120, 5, 3.2 * Cm.k(19), "#ffe2a0", .14, 7, t) + F.moths(t, lx, ly, 7, 3, 40 * Cm.k(19) / 100)
        o += kid(Cm, "Норман", -.7, 4.6, "back", "испуг", pose=dict(stand=True))
        o += kid(Cm, "Эмма", .2, 4.1, "back", "испуг", pose=dict(stand=True, arms=[None, (55, 75)]))
        o += F.fg_grass(1980, *FG_NIGHT, seed=11, dx=-260 * m, sd=7, hmax=300) + night_air(t, (-120 * m, 0))
        return fin(o, dark=True)
    if k == 2:   # «в кузове грузовика»: под тентом лежит Конни
        l = since(t, b, .7)
        return fin(cam(truck_inside(t, l + 2), 1.06 + .05 * ss(l / 1.6), -40, 0), dark=True)
    if k == 3:   # «Мёртвой»: крупно цветок в груди
        l = since(t, b, .88)
        return fin(cam(truck_inside(t, l + 4), 2.3 + .15 * ss(l / 1.5), 540 - FLOWER_XY[0], 1000 - FLOWER_XY[1] + 20 * ss(l / 1.5), cx=FLOWER_XY[0], cy=FLOWER_XY[1] - 60), dark=True)
    l = since(t, b, .45)   # крупно: лицо Эммы, фон размыт, свет фонаря сбоку
    o = bgc("hook1", lambda: F.blur(W.sky(NIGHT, 1900, 3, clouds=False, stars=True) + W.forest_band(Cam(540, 1500, 1400, 1.1), NIGHT, 12, 12, 4, step=2.4), 10)
            + F.sun(900, 520, 600, "#ffd98a", .35))
    o += mid("Эмма", 520 - 30 * ss(l / 3), 1880, 4.3, "three", "испуг", arms=[None, (60, 85)], rot=-3 + 2 * ss(l / 2))
    o += bunny(560 - 30 * ss(l / 3), 1430, 2.4, -6)
    o += F.motes(t, 14, 5, "#ffe8b0", .5, size=(2, 6))
    return fin(cam(o, 1.02 + .05 * ss(l / 3), 0, -20 * ss(l / 3)), dark=True)


def s_intro(t, u, b):
    k = shot(t, b, [.3, .62])
    if k == 0:   # кран: с высоты над лесом опускаемся к дому, солнце сбоку, лучи, птицы
        l = since(t, b, 0); m = ss(l / 4.2)
        Cm = F.CamM(540, 520 + 220 * m, 1150, 13.0 - 8.5 * m, oz=-2 + 9 * m)
        o = bg_estate(Cm, DAY, seed=21, mz=34)
        o += F.depth_haze(Cm.vy - 160, Cm.vy + 140, "#fdf3dc", .45)
        o += F.birds(l, 620, 330, 5, 7, "#6a6a70") + F.sun(*SUNXY, 700, "#fff3cf", .7) + day_air(t, (0, 300 * m), 22)
        o += F.fg_frame_top(*FG_DAY, seed=4, dx=60 * m, y=-80 - 260 * (1 - m))
        return fin(o)
    if k == 1:   # лужайка: камера проезжает вбок вслед за бегущими, ствол и куст на переднем плане проносятся мимо
        l = since(t, b, .3); m = l
        Cm = F.CamM(540, 860, 1300, 1.4, ox=-1.2 + .9 * m)
        o = bg_estate(Cm, DAY, seed=23) + W.tree(Cm, DAY, -9, 15, 10, 5) + W.tree(Cm, DAY, 10, 17, 11, 6)
        o += F.dapple(Cm, -12, 12, 3, 12, 8, a=.18)
        t0 = b[1] + (b[2] - b[1]) * .3
        o += walker(Cm, "Джильда", t, t0, 3.0, 7, -.6)
        o += walker(Cm, "Дон", t, t0, -4.5, 5.2, 1.7, run=True, emo="радость")
        o += walker(Cm, "Фил", t, t0 + .3, -5.8, 4.6, 1.6, run=True, emo="радость")
        o += walker(Cm, "Эмма", t, t0, 3.2, 3.6, -1.5, run=True, emo="радость")
        sx = Cm.p(2.2, 0, 1.6)[0]
        o += F.fg_trunk(sx, "#4a3a2c", 190, 9) + F.fg_bush(Cm.p(-1.4, 0, 1.4)[0], 2000, 2.2, *FG_DAY, seed=9)
        o += day_air(t, (-500 * m * .3, 0))
        return fin(o)
    l = since(t, b, .62); m = ss(l / 4)   # Мама идёт к дому, камера отъезжает назад и чуть вбок, за ней малыши
    Cm = F.CamM(540, 880, 1400, 1.3 + .3 * m, oz=.4 - 1.2 * m, ox=-1.0 + 1.6 * m)
    o = bg_estate(Cm, DAY, seed=25, mz=24) + F.dapple(Cm, -8, 8, 3, 10, 26, a=.16)
    t0 = b[1] + (b[2] - b[1]) * .62
    o += walker(Cm, "Изабелла", t, t0, -2.6, 4.6, .55)
    o += walker(Cm, "Конни", t, t0, -3.7, 5.1, .55)
    o += walker(Cm, "Фил", t, t0 + .2, -4.4, 4.2, .55)
    o += F.fg_grass(1990, *FG_DAY, seed=12, dx=-200 * m, hmax=220) + day_air(t, (-300 * m, 0))
    return fin(o)


def dining_light(Cm, t, wins=2, D=12, W_=10):
    """Столбы солнца из окон левой стены столовой и пылинки в них."""
    o = ""
    x0 = -W_ / 2; z0 = 1.0
    for j in range(wins):
        za = z0 + 1.5 + j * (D - 3) / max(1, wins - .5); zb = za + 1.3
        if not Cm.vis(za):
            continue
        pts = [Cm.p(x0, 3.0, za), Cm.p(x0, 3.0, zb), Cm.p(x0 + 3.4, 0, zb + 1.3), Cm.p(x0 + 3.4, 0, za + 1.3), Cm.p(x0, 1.2, za)]
        o += F.beam(pts, "#fff0c0", .28, t + j)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        o += F.motes(t, 16, 40 + j, "#fff6dc", .8, area=(min(xs), min(ys), max(xs), max(ys)), size=(1.2, 3.2), drift=(4, -6))
    return o


def s_mama(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # столовая: камера медленно едет вдоль стола, свет из окон столбами
        l = since(t, b, 0); m = ss(l / 3.4); Cm = F.CamM(540, 760, 1500, 1.5, ox=-.6 + 1.0 * m, oz=-.2 + .3 * m); tz = 2.4
        o = bg_dining(Cm, 1.0, tz=6.0)
        names = (("Дон", -2.0), ("Джильда", -1.0), ("Эмма", 0), ("Норман", 1.0), ("Рэй", 2.0))
        th = .5   # детский стол пониже, дети сидят на стульях лицом к нам
        o += "".join(W.chair(Cm, X, tz + 1.45, wood=WOOD["furn"], back_far=True, seat=.3, back=.95) for n, X in names)
        o += "".join(kid(Cm, n, X, tz + 1.35, "front", "радость" if n in ("Эмма", "Дон") else "спокойствие", pose=dict(stand=True, sit=True, arms=[(30, 60), (30, 60)]), lift=-.14, shadow=False) for n, X in names)
        o += W.box(Cm, -2.8, 2.8, th - .08, th, tz, tz + 1.2, "#946a44", "#865c38", WOOD["top"]) + W.poly(Cm, [(-2.7, th + .001, tz + .05), (2.7, th + .001, tz + .05), (2.7, th + .001, tz + 1.15), (-2.7, th + .001, tz + 1.15)], "#f8f2e6") + W.poly(Cm, [(-2.7, th + .001, tz), (2.7, th + .001, tz), (2.7, .2, tz), (-2.7, .2, tz)], "#efe6d6", ' stroke="#d8ccb8" stroke-width="2"')
        for n, X in names:
            p = Cm.p(X, th + .01, tz + .8); kk = Cm.k(tz + .8)
            o += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{.2 * kk:.1f}" ry="{.06 * kk:.1f}" fill="#ffffff" stroke="#d8ccc0" stroke-width="1"/><ellipse cx="{p[0]:.1f}" cy="{p[1] - 2:.1f}" rx="{.11 * kk:.1f}" ry="{.03 * kk:.1f}" fill="#e8b860"/>'
            o += F.motes(t, 3, int(X * 10) + 70, "#ffffff", .35, area=(p[0] - 25, p[1] - 90, p[0] + 25, p[1] - 10), size=(3, 6), drift=(0, -40))   # пар над тарелкой
        o += walker(Cm, "Изабелла", t, b[1], -2.6, 2.0, .5, emo="радость")
        o += dining_light(Cm, t) + F.wash("#ffcf8a", .22, 0, 300)
        return fin(o, warm=True)
    l = since(t, b, .5); m = ss(l / 3.2)   # Мама с малышами: камера опускается и подъезжает, фон в дымке, лучи
    Cm = F.CamM(540, 980, 1500, 1.5 - .35 * m, oz=.6 * m)
    o = F.blur(bg_estate(Cm, DAY, seed=27, path_on=False, mz=26), 3)
    o += kid(Cm, "Изабелла", .2, 3.6, "three", "радость", pose=dict(stand=True, arms=[(30, 50), (35, 60)]))
    o += kid(Cm, "Фил", -.9, 3.1, "three", "радость", pose=dict(stand=True, arms=[None, (70, 40)]))
    o += kid(Cm, "Конни", 1.1, 3.2, "three", "радость", pose=dict(stand=True), flip=True)
    o += F.sun(*SUNXY, 800, "#fff0c8", .55) + day_air(t, (0, 0), 30, ray_a=.24) + F.fg_grass(1990, *FG_DAY, seed=13, dx=0, hmax=200)
    return fin(o, warm=True)


def s_tests(t, u, b):
    k = shot(t, b, [.3, .74])
    if k == 0:   # класс со стороны доски: дети сидят за белыми партами лицом к нам и пишут тест, камера медленно наезжает
        l = since(t, b, 0); m = ss(l / 3.6); Cm = F.CamM(540, 900, 1650, 1.05 - .05 * m, oz=-.3 + .6 * m)
        o = bg_class(Cm, from_board=True)
        rows = [("Джильда", -.8, 7.0), ("Дон", .8, 7.0), ("Фил", -.8, 5.3), ("Рэй", .8, 5.3), ("Эмма", -.8, 3.6), ("Норман", .8, 3.6)]
        for n, X, Zz in sorted(rows, key=lambda q: -q[2]):
            o += W.chair(Cm, X, Zz + .5, wood="#e4ddcf", back_far=True, seat=.31, back=.55)   # стул за спиной, спинка ниже плеч
            o += kid(Cm, n, X, Zz + .4, "front", "задумчивость" if n in ("Эмма", "Норман", "Рэй") else "спокойствие",
                     pose=dict(stand=True, sit=True, arms=[(30, 62), (30, 62)]), lift=-.14 + .004 * math.sin(t * 6 + X), shadow=False)
            o += W.desk(Cm, X, Zz, wood=WHITE["furn"], h=.44)   # белая парта перед ребёнком, лист с тестом
        o += dining_light(Cm, t, wins=3, D=11)
        return fin(o)
    if k == 1:   # трое по очереди: имя и черта характера; фон размыт и едет в другую сторону
        l = since(t, b, .3); cs = b[4]
        tn = {"Эмма": cs[5][0], "Норман": cs[7][0], "Рэй": cs[9][0]}
        cur = "Эмма" if t < tn["Норман"] else "Норман" if t < tn["Рэй"] else "Рэй"
        ll = t - tn[cur]
        flip = cur == "Норман"; sgn = -1 if flip else 1
        Cm = F.CamM(540, 760, 1150, 1.6, ox=sgn * (.5 - .5 * ss(ll / 2)))
        o = F.blur(bg_class(Cm), 6) + dining_light(Cm, t, wins=3, D=13)
        emo = {"Эмма": "радость", "Норман": "спокойствие", "Рэй": "недовольство"}[cur]
        o += f'<rect width="1080" height="1920" fill="#f6ead2" opacity=".35"/>'
        o += mid(cur, 540 + sgn * 40 * (1 - ss(ll / .4)), 1700, 3.1, "three", emo, flip=flip, rot=2 * math.sin(ll * 2))
        a = ss(ll / .35)
        o += (f'<g opacity="{a:.2f}" transform="translate(540 260)"><rect x="-230" y="-56" width="460" height="96" rx="48" fill="#fffaf0" stroke="#d9a46a" stroke-width="5"/>'
              f'<text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="54" fill="#6a4a32">{cur.upper()}</text></g>')
        return fin(cam(o, 1.0 + .04 * ss(ll / 2)), warm=True)
    l = since(t, b, .74); m = ss(l / 3)   # трое у доски: камера дугой обходит их, над каждым загорается «300»
    Cm = F.CamM(540, 900, 1400, 1.4, ox=.25 - .35 * m, oz=-.6 + .4 * m)
    o = bg_class(Cm) + dining_light(Cm, t, wins=3, D=13)
    for j, (n, X) in enumerate((("Эмма", -1.2), ("Норман", 0), ("Рэй", 1.2))):
        o += kid(Cm, n, X, 4.2, "front", "радость" if n == "Эмма" else "спокойствие", pose=dict(stand=True))
        a = ss((l - .4 * j) / .35); p = Cm.p(X, 2.15, 4.2)
        if a > 0:
            o += (f'<g transform="translate({p[0]:.0f} {p[1]:.0f}) scale({.6 + .4 * a:.2f})" opacity="{a:.2f}"><rect x="-100" y="-58" width="200" height="100" rx="18" fill="#fffaf0" stroke="#d9482f" stroke-width="6"/>'
                  f'<text x="0" y="16" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="66" fill="#d9482f">300</text></g>')
    return fin(o + F.wash("#ffd79a", .18, 0, 500), warm=True)


# ---------------------------------------------------------------- лес Грейс-Филд: одна локация на все лесные планы
# Карта (X — восток, Z — север, дом позади на юге): просека с севера на юг по X=0 (|X|<2.4), к востоку от неё поляна
# для игр (X 2.4..40, Z -2..10), на краю поляны у просеки старый дуб (-3.4, 11), пень (11, 7.2), поваленное бревно (16, 9.3).
_FOREST = []


def forest_trees():
    if not _FOREST:
        r = random.Random(4242); Z = -30.0
        while Z < 70:
            X = -40.0 + r.uniform(0, 2)
            while X < 90:
                if not (abs(X) < 2.4 or (2.4 < X < 40 and -2 < Z < 10) or math.hypot(X + 3.4, Z - 11) < 2.4):
                    _FOREST.append((X + r.uniform(-.5, .5), Z + r.uniform(-.5, .5), r.uniform(8, 12), r.randint(0, 999)))
                X += r.uniform(2.0, 3.2)
            Z += r.uniform(1.8, 2.6)
    return _FOREST


def forest_loc(Cm, P, night=False, extra=(), depth=26, path_col=None):
    """Лес Грейс-Филд с камерой Cm: небо, дальний лес, земля, просека, поляна, дуб, пень, бревно и деревья по карте.
    extra: [(Z, svg)] — дети и прочее, сортируются по глубине вместе с деревьями."""
    vy = Cm.vy; sd = 31
    o = (W.sky(P, vy, sd, clouds=False, stars=True, moon=(780, 300, 40)) if night else W.sky(P, vy, sd))
    o += W.far_forest(Cm, P, Cm.oz + 60, 14, sd + 1) + W.ground(Cm, P, vy, sd + 2, tufts=160, flowers=0 if night else 30)
    o += W.forest_band(Cm, P, Cm.oz + depth + 4, 12, sd + 3, x0=Cm.ox - 40, x1=Cm.ox + 40, step=2.2)
    o += W.path(Cm, P, 0, 0, Cm.oz + .6, Cm.oz + depth + 4, 1.2, path_col or ("#38425c" if night else "#c9b183"), sd + 4)
    items = [(Z, "t", (X, h, sd_)) for X, Z, h, sd_ in forest_trees() if Cm.vis(Z) and 1.2 < Z - Cm.oz < depth and -500 < Cm.p(X, 0, Z)[0] < 1600]
    items.append((11, "t", (-3.4, 15, 777)))
    trunk = W.mix(P["trunk"], "#000000", .1)
    sx, sy = Cm.p(11, 0, 7.2); k = Cm.k(7.2)   # пень
    if Cm.vis(7.2) and -300 < sx < 1400:
        items.append((7.2, "s", f'<rect x="{sx - .3 * k:.0f}" y="{sy - .35 * k:.0f}" width="{.6 * k:.0f}" height="{.35 * k:.0f}" fill="{trunk}"/>'
                      f'<ellipse cx="{sx:.0f}" cy="{sy - .35 * k:.0f}" rx="{.3 * k:.0f}" ry="{.08 * k:.0f}" fill="{W.mix(P["trunk"], "#e8d2a8", .45)}"/>'))
    if Cm.vis(9.3):   # поваленное бревно вдоль поляны
        a_, b_ = Cm.p(14.5, .22, 9.1), Cm.p(18, .22, 9.5); ka, kb = Cm.k(9.1), Cm.k(9.5)
        if -400 < a_[0] < 1500 or -400 < b_[0] < 1500:
            items.append((9.3, "s", f'<path d="M{a_[0]:.0f} {a_[1] - .22 * ka:.0f} L{b_[0]:.0f} {b_[1] - .22 * kb:.0f} L{b_[0]:.0f} {b_[1] + .22 * kb:.0f} L{a_[0]:.0f} {a_[1] + .22 * ka:.0f} Z" fill="{trunk}"/>'
                          f'<ellipse cx="{a_[0]:.0f}" cy="{a_[1]:.0f}" rx="{.12 * ka:.0f}" ry="{.22 * ka:.0f}" fill="{W.mix(P["trunk"], "#e8d2a8", .45)}"/>'))
    items += [(Z, "x", sv) for Z, sv in extra]
    for Zi, kind, d in sorted(items, key=lambda q: -q[0]):
        o += W.tree(Cm, P, d[0], Zi, d[1], d[2]) if kind == "t" else d
    return o


def s_rules(t, u, b):
    k = shot(t, b, [.26, .52, .76])
    if k == 0 and t < b[4][3][0] - .1:   # бегут по просеке прямо на камеру: камера низко пятится с ними, деревья проносятся по бокам, справа открывается поляна
        l = since(t, b, 0); v = 3.2; bob = 9 * math.sin(l * 2 * math.pi * 2.7)
        Cm = F.CamM(540, 1000 + bob, 1350, .75, oz=6 - v * l, ox=.35 * math.sin(l * 1.3))
        kids = [("Эмма", -.9, 9.2, "радость", .45), ("Норман", 1.2, 10.6, "спокойствие", -.35), ("Дон", .4, 12.8, "удивление", -.2), ("Джильда", -1.6, 13.6, "радость", .3)]
        ex = [(Z0 - v * l, walker(Cm, n, t, b[1], X0, Z0, vx, run=True, view="three", emo=emo, vz=-v)) for n, X0, Z0, emo, vx in kids]
        o = forest_loc(Cm, DAY, extra=ex) + F.depth_haze(860, 1080, "#f6f0d8", .35)
        o += F.dapple(Cm, -4, 4, Cm.oz + 2, Cm.oz + 12, int(l * 3) % 3 + 30, a=.2, n=26)
        o += F.rays(260, -100, 40, 95, 8, 2400, "#fff4cf", .2, 31, t) + F.leaves(t, 12, 33, par=(0, 300 * l))
        return fin(o)
    if k == 0:   # догонялки на поляне: камера несётся вбок рядом, Эмма догоняет Дона и хлопает по плечу, Дон вздрагивает, Норман уходит в сторону
        l = since(t, b, 0); v = 2.6; bob = 6 * math.sin(l * 2 * math.pi * 2.7)
        lt = t - b[4][3][0]   # с начала «и играют в догонялки»
        t0 = b[1]; xd = lambda q: q + v * (t - t0)
        Cm = F.CamM(540, 1000 + bob, 1900, .85, ox=xd(1.4) - .6, oz=-1)   # камера держит Эмму и Дона в центре
        tag = .75   # момент касания
        gap = max(.5, 1.6 - 1.45 * lt) if lt < tag else .5 + 1.2 * (lt - tag)   # Эмма догоняет, после касания Дон убегает
        don_x = xd(1.4) + (.0 if lt < tag else .9 * (lt - tag)); em_x = don_x - gap - .1
        reach = ss((lt - (tag - .3)) / .3) * (1 - ss((lt - tag - .35) / .3))
        ph_e = 2 * math.pi * (em_x * 1.0) * PPM / C.stride_units(True); ph_d = 2 * math.pi * don_x * PPM / C.stride_units(True)
        hop = .12 * math.sin(math.pi * min(1, max(0, (lt - tag) / .35))) if lt > tag else 0
        ex = [(4.4 + .6 * max(0, lt - .3), walker(Cm, "Норман", t, t0, -1.0, 4.4, v * .9, run=True, view="three", emo="спокойствие", vz=.6 if lt > .3 else 0)),
              (4.6, kid(Cm, "Дон", don_x, 4.6, "side", "удивление" if lt > tag else "радость", pose=dict(ph=ph_d, run=True), lift=hop)),
              (4.5, kid(Cm, "Эмма", em_x, 4.5, "side", "радость", pose=dict(ph=ph_e, run=True, arms=[None, (55 + 40 * reach, 60 - 55 * reach)] if reach > .05 else None)))]
        o = forest_loc(Cm, DAY, extra=ex) + F.depth_haze(840, 1060, "#f6f0d8", .35)
        o += F.dapple(Cm, Cm.ox - 6, Cm.ox + 10, 3, 8, int(l * 2) % 3 + 30, a=.2, n=26)
        if lt > tag and lt < tag + .5:   # «хлоп»: вспышка у плеча Дона
            px, py = Cm.p(don_x - .1, 1.05, 4.6); a_ = 1 - (lt - tag) / .5
            o += f'<g opacity="{a_:.2f}" stroke="#fff6d8" stroke-width="7" stroke-linecap="round">' + "".join(
                f'<line x1="{px + 40 * math.cos(q):.0f}" y1="{py + 40 * math.sin(q):.0f}" x2="{px + 80 * math.cos(q):.0f}" y2="{py + 80 * math.sin(q):.0f}"/>' for q in (-2.4, -1.6, -.8)) + '</g>'
        for X in (5, 11.5, 18, 24.5):   # стволы у самой камеры
            sx = Cm.p(X, 0, .3)[0]
            if -200 < sx < 1300:
                o += F.fg_trunk(sx, "#3a2e24", 220, 10)
        o += F.rays(260, -100, 40, 95, 8, 2400, "#fff4cf", .22, 31, t) + F.leaves(t, 9, 33, par=(-700 * l * .2, 0))
        return fin(o)
    if k == 1:   # Норман прикидывает ходы: крупно, фон размыт, камера медленно обходит, листья падают
        l = since(t, b, .26); m = ss(l / 3)
        Cm = F.CamM(540, 980, 1400, 1.1, ox=-.4 + .6 * m, oz=.3 * m)
        o = F.blur(bgc("glade_norman", lambda: forest_loc(F.CamM(540, 980, 1400, 1.1, ox=9, oz=-.5), DAY)), 7)
        o += F.rays(200, -50, 50, 100, 6, 2400, "#fff4cf", .2, 36, t)
        o += kid(Cm, "Норман", .2, 3.4, "three", "задумчивость", pose=dict(stand=True, arms=[None, (35, 115)]), flip=True)
        o += F.leaves(t, 6, 37, size=(14, 30)) + F.motes(t, 20, 38, "#fffbe6", .5)
        return fin(o)
    if k == 3:   # «и не заходить за ограду в лесу»: ограда на краю леса, камера подкрадывается к детям, за оградой тёмный лес
        l = since(t, b, .76); m = ss(l / 3.2); Cm = F.CamM(540, 960, 1400, 1.3 - .2 * m, oz=1.4 * m)
        o = W.sky(DAY, 960, 40) + W.far_forest(Cm, DAY, 60, 15, 41) + W.ground(Cm, DAY, 960, 42, tufts=180)
        o += W.forest_band(Cm, dict(DAY, tree=("#5e7e58", "#45643f", "#33502f"), trunk="#3e3028"), 12, 13, 43, step=2.0)
        o += F.depth_haze(860, 1080, "#c8d2c4", .55) + W.fence(Cm, DAY, 8, -20, 20) + W.tree(Cm, DAY, -5, 6, 9, 44)
        o += kid(Cm, "Эмма", -.8, 4.6, "back", pose=dict(stand=True)) + kid(Cm, "Фил", .4, 4.9, "back", pose=dict(stand=True))
        o += F.fg_bush(80 - 120 * m, 1990, 2.6, *FG_DAY, seed=14) + F.fg_bush(1080 + 120 * m, 2010, 2.2, *FG_DAY, seed=15)
        return fin(o + F.motes(t, 16, 41, "#fffbe6", .45))
    l = since(t, b, .52); m = ss(l / 3.2)   # «не подходить к воротам»: закрытые ворота днём: кран вверх из-за детей, ворота растут над ними
    Cm = F.CamM(540, 1000 - 120 * m, 1400, .9 + 1.4 * m, oz=.8 * m)
    o = bg_gate(Cm, 0.0, night=False, truck_on=False, lamp=0)
    o += kid(Cm, "Норман", -1.5, 4.4, "back", pose=dict(stand=True)) + kid(Cm, "Эмма", -.3, 4.1, "back", pose=dict(stand=True))
    o += F.fg_grass(1990, *FG_DAY, seed=16, dx=0, hmax=330 - 150 * m) + F.motes(t, 18, 42, "#fffbe6", .45)
    return fin(o)


def hug_close(t, l, bg, emo, warm_col, sad=0.0):
    """Крупно: Конни обеими руками прижимает кролика к груди, на каждом вдохе сжимает его крепче (кролик сплющивается),
    камера медленно наезжает; фон размыт."""
    sq = .5 + .5 * math.sin(l * 2 * math.pi * .7); sq = ss(sq)
    o = bg
    o += mid("Конни", 540, 2250, 5.2, "front", emo, arms=[(62, 95), (62, 95)], rot=1.5 * math.sin(l * 1.4))
    bx, by = 540, 1580 - 8 * sq
    o += (f'<g transform="translate({bx} {by}) scale({1 + .07 * sq:.3f} {1 - .09 * sq:.3f}) translate({-bx} {-by})">'
          + bunny(bx, by + 40, 3.7, -4 + 3 * sq) + '</g>')
    sk, skol = C.SKIN, C.SKIN_OL
    for sg in (-1, 1):   # пальцы сжимают кролика поверх
        hx = bx + sg * (66 - 8 * sq); hy = by + 30
        o += f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="34" ry="26" fill="{sk}" stroke="{skol}" stroke-width="5"/>'
        for q in range(3):
            o += f'<path d="M{hx - sg * 6:.0f} {hy - 16 + q * 13:.0f} q{-sg * 26:.0f} 2 {-sg * 34:.0f} 8" stroke="{skol}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    o += f'<rect width="1080" height="1920" fill="{warm_col}" opacity=".12"/>'
    return fin(cam(o, 1.0 + .06 * ss(l / 3), 0, -30 * ss(l / 3)), warm=True)


def s_conny(t, u, b):
    k = shot(t, b, [.2, .34, .68])
    if k == 1:   # «Сегодня это Конни. Она сияет и прижимает к себе плюшевого кролика»: крупно, сжимает кролика
        l = since(t, b, .2)
        bg = bgc("conny_din", lambda: F.blur(bg_dining(F.CamM(540, 980, 1500, 1.3, oz=.7), .6), 12)) + F.motes(t, 18, 61, "#fff2d0", .5, size=(2, 6))
        return hug_close(t, l, bg, "радость", "#ffcf8a")
    if k == 2:   # «Вечером дети прощаются с ней у дверей»: крупно на закате, Конни прощается и крепко сжимает кролика, за ней размытые машущие дети
        l = since(t, b, .34)
        bg = bgc("conny_eve", lambda: F.blur(bg_estate(F.CamM(540, 960, 1400, 1.3, oz=.3), EVE, seed=51, lit=.6, mz=14), 12)) + F.sun(980, 300, 800, "#ffd4a0", .5)
        bg += F.motes(t, 20, 62, "#ffe2b8", .55, size=(2, 6))
        return hug_close(t, l, bg, "радость", "#ff9a5a")
    if k == 3:
        k = 2
    if k == 0:   # столовая: Конни сияет, прижимает кролика; камера подъезжает к ней
        l = since(t, b, 0); m = ss(l / 3); Cm = F.CamM(540, 980, 1500, 1.3, oz=.7 * m, ox=-.2 * m)
        o = F.blur(bg_dining(Cm, .6), 2)
        o += kid(Cm, "Изабелла", 1.2, 3.9, "three", "радость", pose=dict(stand=True), flip=True)
        o += kid(Cm, "Конни", -.2, 3.0, "three", "радость", pose=dict(stand=True, arms=[(60, 80), (60, 85)]))
        o += bunny(*Cm.p(-.05, .55, 2.95), .45 * Cm.k(3.0) / 100)
        o += kid(Cm, "Эмма", -1.2, 3.6, "three", "радость", pose=dict(stand=True))
        o += dining_light(Cm, t) + F.wash("#ffcf8a", .22, 0, 300)
        return fin(o, warm=True)
    if k == 1:   # вечер у дверей: закат, окна зажглись, камера медленно отъезжает и поднимается
        l = since(t, b, .34); m = ss(l / 3.4); Cm = F.CamM(540, 960, 1400, 1.25 + .5 * m, oz=.3 - .9 * m)
        o = bg_estate(Cm, EVE, seed=51, lit=.6, mz=14, path_on=False)
        wv = 70 + 25 * math.sin(l * 9)
        o += kid(Cm, "Джильда", -2.4, 6.6, "three", "грусть", pose=dict(stand=True))
        o += kid(Cm, "Дон", 2.2, 6.8, "three", "радость", pose=dict(stand=True, arms=[None, (wv, 20)]), flip=True)
        o += kid(Cm, "Норман", 1.0, 5.6, "three", "спокойствие", pose=dict(stand=True), flip=True)
        o += kid(Cm, "Эмма", -1.3, 5.2, "three", "радость", pose=dict(stand=True, arms=[None, (wv, 20)]))
        o += kid(Cm, "Конни", .0, 4.2, "back", "радость", pose=dict(stand=True))
        o += F.wash("#ff9a5a", .3, 1080, 200, 1700) + F.sun(1000, 260, 700, "#ffd4a0", .5) + F.rays(1000, 260, 100, 160, 6, 2200, "#ffd8a8", .16, 52, t)
        o += F.motes(t, 24, 53, "#ffe2b8", .5) + F.fg_grass(1995, *FG_EVE, seed=17, dx=80 * m, hmax=200)
        return fin(o, warm=True)
    l = since(t, b, .68)   # Мама и Конни уходят к воротам: камера идёт следом за ними, ворота приближаются
    z = 3.4 + .6 * l; ph = 2 * math.pi * .6 * l * PPM / C.stride_units()
    Cm = F.CamM(540, 900, 1300, 1.5, oz=.45 * l)
    o = W.sky(EVE, 900, 52) + W.far_forest(Cm, EVE, 60, 15, 53) + W.ground(Cm, EVE, 900, 54) + W.forest_band(Cm, EVE, 34, 12, 55, step=2.6)
    o += W.wall_gate(Cm, EVE, 26, opn=0.0)
    o += W.path(Cm, EVE, 0, 0, 2, 25.6, 1.2, "#e2cfac", 56) + W.tree(Cm, EVE, -6, 10, 9, 57) + W.tree(Cm, EVE, 7, 12, 10, 58)
    o += F.depth_haze(820, 1000, "#f6c89a", .45)
    o += kid(Cm, "Изабелла", .45, z, "back", pose=dict(ph=ph)) + kid(Cm, "Конни", -.4, z, "back", pose=dict(ph=ph + 1.3))
    o += F.wash("#ff9a5a", .25, 540, 700, 1500) + F.motes(t, 20, 57, "#ffe2b8", .45)
    return fin(o, warm=True)


def s_bunny(t, u, b):
    k = shot(t, b, [.45])
    if k == 0:   # кролик один на столе: камера плывёт вбок вокруг него, фон размыт, пыль в луче
        l = since(t, b, 0); m = ss(l / 3.2); Cb = F.CamM(540, 560, 1400, 1.75 - .2 * m, ox=.5 - .8 * m, oz=.3 * m)
        o = F.blur(bg_dining(Cb, .4, tz=2.2), 2.5)
        p = Cb.p(-.1, .8, 2.6)
        o += bunny(p[0], p[1] - 6, .5 * Cb.k(2.6) / 100, -8)
        o += F.rays(-80, 300, 10, 50, 4, 2000, "#ffd8a0", .2, 61, t) + F.motes(t, 26, 62, "#fff0d0", .6, size=(1.5, 4)) + F.wash("#ffb070", .2, 0, 200)
        return fin(o, warm=True)
    l = since(t, b, .45); m = ss(l / 3)
    Cm = F.CamM(540, 860, 1300, 1.3, oz=.6 * m, ox=-.3 * m)
    o = F.blur(bg_dining(Cm, .4, tz=3.9), 2)
    lift = ss(l / .9)
    p = Cm.p(-.3, .8, 4.3)   # кролик забыт на столе
    o += bunny(p[0], p[1], .5 * Cm.k(4.3) / 100, -8)
    o += kid(Cm, "Норман", .9, 3.3, "three", "задумчивость", pose=dict(stand=True), flip=True)
    o += kid(Cm, "Эмма", -.7, 3.1, "three", "удивление", pose=dict(stand=True, arms=[None, (25 + 55 * lift, 60)]))
    o += dining_light(Cm, t) + F.wash("#ffb070", .22, 0, 200)
    return fin(o, warm=True)


def s_decide(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # ночь у дома: бегут вдоль фасада, камера едет за ними, кусты переднего плана мелькают, светлячки
        l = since(t, b, 0); v = 1.9; Cm = F.CamM(540, 1000, 1500, 1.3, ox=-3 + v * l)
        o = bg_estate(Cm, NIGHT, night=True, lit=.8, seed=61, path_on=False, mz=16)
        o += walker(Cm, "Норман", t, b[1], -4.2, 4.2, v, run=True, view="side", emo="испуг")
        o += walker(Cm, "Эмма", t, b[1], -3.0, 3.8, v, run=True, view="side", emo="испуг")
        for X in (-1, 4, 8.5):
            sx = Cm.p(X, 0, 1.5)[0]
            if -300 < sx < 1400:
                o += F.fg_bush(sx, 2000, 2.4, *FG_NIGHT, seed=int(X * 7) + 70)
        o += night_air(t, (-400 * l * .4, 0)) + F.wash("#8ea8e0", .14, 900, 200)
        return fin(o, dark=True)
    l = since(t, b, .5)   # ночью по той же просеке мимо старого дуба: бегут наискосок на камеру, камера пятится
    v = 2.2; Cm = F.CamM(540, 960 + 7 * math.sin(l * 2 * math.pi * 2.4), 1300, .9, oz=10 - v * l)
    zn, ze = 16.4 - v * l, 16 - v * l
    ex = [(zn, walker(Cm, "Норман", t, cut_at(b, .5), 1.0, 16.4, -.2, run=True, view="three", emo="испуг", vz=-v)),
          (ze, walker(Cm, "Эмма", t, cut_at(b, .5), -.7, 16, .2, run=True, view="three", emo="испуг", vz=-v))]
    o = forest_loc(Cm, NIGHT, night=True, extra=ex)
    o += F.rays(780, 300, 95, 140, 5, 1700, "#c8d6ff", .1, 67, t) + W.fog(980, "#5a6688", .16)
    o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#0a1024" opacity=".25"/>'
    o += night_air(t, (0, 0), 22, 69)
    return fin(o, dark=True)


def s_gate(t, u, b):
    k = shot(t, b, [.28, .55, .8])
    if k == 0:   # ворота распахиваются, камера наезжает через плечо детей, у фонаря мотыльки, туман
        l = since(t, b, 0); m = ss(l / 3); Cm = F.CamM(540, 1040, 1400, 1.2 + .2 * m, oz=1.2 * m, ox=.2 * m)
        o = bg_gate(Cm, .25 + .75 * ss(l / 1.6))
        lx, ly = Cm.p(0, W.GATE_LAMP[1] + .2, 14 + W.GATE["D"] - .3)
        o += F.rays(lx, ly, 60, 120, 5, 3.2 * Cm.k(19), "#ffe2a0", .14, 71, t) + F.moths(t, lx, ly, 6, 72, 40 * Cm.k(19) / 100)
        t0 = b[1] + .6   # калитка открылась: дети крадутся к ней по проёму
        o += walk_to(Cm, "Норман", t, t0 + .15, .6, 4.5, 7.2, .75) + walk_to(Cm, "Эмма", t, t0, -.5, 4.2, 6.9, .75)
        return fin(o + night_air(t, (0, 0), 10, 73), dark=True)
    if k == 1:   # во дворе за воротами: дети подходят к заднему борту, полог приподнимается, внутри темнота
        l = since(t, b, .28); m = ss(l / 3); Cm = F.CamM(540, 1040, 1400, 1.25, ox=-.4 + .5 * m, oz=.4 * m)
        o = W.sky(NIGHT, 1040, 71, clouds=False, stars=True) + W.far_forest(Cm, NIGHT, 50, 13, 70) + W.ground(Cm, NIGHT, 1040, 72, tufts=90, flowers=0)
        o += W.forest_band(Cm, NIGHT, 18, 11, 73, step=2.2) + '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".88"/>'
        o += F.wash("#8ea8e0", .06, 540, 0, 1500)
        o += W.truck_rear(Cm, .25, 5.8, flap=.6 * ss((l - 2.0) / 1.0))
        o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".38"/>'   # грузовик в тени
        t0 = b[1] + (b[2] - b[1]) * .28; up = .06 * ss((l - 1.9) / .5)   # подходят к борту и привстают на цыпочки
        o += walk_to(Cm, "Норман", t, t0, .75, 2.9, 4.6, .9, lift=up) + walk_to(Cm, "Эмма", t, t0 + .1, -.35, 2.6, 4.3, .9, lift=up)
        o += F.sun(980, 300, 700, "#ffd98a", .16) + F.fg_grass(1990, *FG_NIGHT, seed=18, dx=-120 * m, hmax=220)
        return fin(o, dark=True)
    if k == 2:   # в кузове: Конни лежит неподвижно, в груди красный цветок (без крови)
        l = since(t, b, .55)
        return fin(cam(truck_inside(t, l), 1.0 + .08 * ss(l / 3), -30 * ss(l / 3), 0), dark=True)
    l = since(t, b, .8)   # лица крупно, фон размыт
    o = bgc("gate3", lambda: F.blur(W.sky(NIGHT, 1900, 74, clouds=False, stars=True) + '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".85"/>' + W.truck_rear(Cam(540, 1300, 1400, 1.0), 1.4, 6.0), 9) + F.sun(980, 520, 600, "#ffd98a", .28))
    o += mid("Норман", 740 + 15 * ss(l / 3), 1800, 3.4, "three", "испуг", flip=True) + mid("Эмма", 340 - 15 * ss(l / 3), 1860, 3.6, "three", "испуг", rot=-2)
    return fin(cam(o, 1.0 + .04 * ss(l / 3)) + F.motes(t, 10, 76, "#ffe8b0", .4), dark=True)


def s_demons(t, u, b):
    k = shot(t, b, [.25, .9])
    cs_ = b[4]; tA, tB = cs_[2][0] - .1, cs_[4][0] + .55
    if k == 0 and t < tA:   # «Сзади шаги»: дети у заднего борта, за спиной тяжёлые шаги, оба вздрагивают и оборачиваются к нам
        l = t - b[1]; Cm = F.CamM(540, 1040, 1400, 1.25, ox=.1, oz=.4 + .25 * ss(l / 1.2))
        o = W.sky(NIGHT, 1040, 71, clouds=False, stars=True) + W.far_forest(Cm, NIGHT, 50, 13, 70) + W.ground(Cm, NIGHT, 1040, 72, tufts=90, flowers=0)
        o += W.forest_band(Cm, NIGHT, 18, 11, 73, step=2.2) + '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".88"/>'
        o += F.wash("#8ea8e0", .06, 540, 0, 1500) + W.truck_rear(Cm, .25, 5.8, flap=.6)
        o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".38"/>'
        turned = t > cs_[1][0] + .05; hop = .05 * math.sin(math.pi * min(1, max(0, (t - cs_[1][0]) / .3))) if turned else 0
        for n, X, Z, fl in (("Норман", .75, 4.6, True), ("Эмма", -.35, 4.3, False)):
            o += kid(Cm, n, X, Z, "three" if turned else "back", "испуг", pose=dict(stand=True), flip=fl, lift=hop)
        o += F.sun(980, 300, 700, "#ffd98a", .16) + F.fg_grass(1990, *FG_NIGHT, seed=18, dx=0, hmax=220)
        return fin(cam(o, 1.0 + .02 * math.sin(l * 9) * (1 if turned else 0)), dark=True)   # земля чуть дрожит от шагов
    if k == 0 and t < tB:   # «Эмма и Норман прячутся под грузовик»: камера уже под кузовом, смотрит наружу; дети приседают и вползают к нам
        l = t - tA; D = tB - tA; p = min(1.0, l / D)
        Cm = F.CamM(540, 1000, 1300, .32, oz=0)
        o = W.sky(NIGHT, 1000, 74, clouds=False, stars=True) + W.far_forest(Cm, NIGHT, 50, 13, 70) + W.ground(Cm, NIGHT, 1000, 75, tufts=70, flowers=0)
        o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".55"/>' + F.sun(540, 900, 800, "#c8d6ff", .14)
        for n, X, d0, fl in (("Эмма", -.3, 0.0, False), ("Норман", .35, .1, True)):
            q = min(1.0, max(0.0, (p - d0) / .9))
            if q < .35:   # стоят у борта, ноги видны в проёме, приседают
                o += kid(Cm, n, X, 3.0, "front", "испуг", pose=dict(stand=True), flip=fl, lift=-.75 * ss(q / .35))
            else:         # на животе ползут под кузов, прямо на камеру
                qq = ss((q - .35) / .65); Z = 3.0 - 1.3 * qq; x, y = Cm.p(X, 0, Z); sc = .26 * Cm.k(Z) / 74
                o += prone(n, x, y, sc, view="front", flip=fl)
        yb = Cm.p(0, .62, 3.2)[1]   # днище кузова сверху: стоящих видно по пояс, головы скрыты; сдвоенные колёса по бокам
        o += f'<rect x="-20" y="-20" width="1120" height="{yb + 20:.0f}" fill="#040508"/><path d="M-20 {yb:.0f} L1100 {yb:.0f}" stroke="#12151d" stroke-width="14"/>'
        o += f'<path d="M-20 {yb - 120:.0f} L1100 {yb - 150:.0f}" stroke="#0c0e14" stroke-width="30"/>'
        for wx in (-150, 1230):   # колёса: шина с протектором и диском
            o += f'<rect x="{wx - 190}" y="{yb - 40:.0f}" width="380" height="{1500 - yb:.0f}" rx="120" fill="#050507"/>'
            for q_ in range(9):
                yy = yb + q_ * (1460 - yb) / 9
                o += f'<path d="M{wx - (180 if wx < 0 else -180)} {yy:.0f} l{(-28 if wx < 0 else 28)} 22" stroke="#15171c" stroke-width="10"/>'
            o += f'<circle cx="{wx}" cy="{(yb + 1460) / 2:.0f}" r="110" fill="#0d0f13"/>'
        o += '<rect y="1900" width="1080" height="40" fill="#030305"/>'
        return fin(cam(o, 1.0), dark=True)
    if k == 0:   # под кузовом в темноте: два испуганных лица, за ними полоска света; шаги всё ближе, свет на миг гаснет
        l = t - tB
        o = '<rect width="1080" height="1920" fill="#07090f"/>'
        dim = .25 * max(0.0, math.sin(min(math.pi, max(0.0, (l - .6) * 2.2))))
        o += f'<rect x="-20" y="1180" width="1120" height="150" fill="#3a4258" opacity="{.55 - dim:.2f}"/>' + F.sun(540, 1250, 700, "#c8d6ff", .12 - dim * .3)
        o += '<rect x="-20" y="0" width="1120" height="1180" fill="#040508"/><path d="M-20 1180 L1100 1180" stroke="#111420" stroke-width="16"/>'
        o += '<rect y="1330" width="1080" height="600" fill="#0e1119"/>'
        o += prone("Эмма", 330, 1880, 3.8, view="front") + prone("Норман", 770, 1860, 3.6, view="front", flip=True)
        o += '<rect width="1080" height="1920" fill="#05060a" opacity=".3"/>'
        return fin(cam(o, 1.0 + .03 * ss(l / 2.5)), dark=True)
    if k == 0:   # (старый план с ногами существ, не используется: серия 1 кончается раньше)
        l = since(t, b, 0)
        o = '<rect width="1080" height="1920" fill="#151b2b"/><rect y="1150" width="1080" height="800" fill="#1d2334"/>'
        o += F.sun(540, 1300, 900, "#ffd98a", .12)
        o += '<rect x="-20" y="0" width="1120" height="420" fill="#090b11"/><rect x="-20" y="380" width="1120" height="40" fill="#14161e"/>'
        o += '<circle cx="150" cy="430" r="110" fill="#08090e"/><circle cx="930" cy="430" r="110" fill="#08090e"/><circle cx="150" cy="430" r="46" fill="#1e222c"/><circle cx="930" cy="430" r="46" fill="#1e222c"/>'
        o += monster(980 - 160 * l, 1290, 2300, l * 3.0, eye=.0) + monster(1500 - 160 * l, 1310, 2250, l * 3.0 + 1, eye=0, var=1)
        o += '<rect x="-20" y="0" width="1120" height="420" fill="#090b11"/>'
        o += prone("Эмма", 300, 1840, 2.9, view="three") + prone("Норман", 790, 1850, 3.0, view="three", flip=True)
        o += F.motes(t, 18, 81, "#b8b0a0", .35, area=(0, 420, 1080, 1900), size=(1, 3), drift=(-20, -4))   # пыль от шагов
        return fin(cam(o, 1.03 + .03 * ss(l / 3), 0, 0), dark=True)
    if k == 1:   # снизу из-под грузовика: сверху днище и колесо, существа нависают над кузовом и разговаривают
        l = since(t, b, .25); m = ss(l / 16)
        sp = next((i % 2 for i, (a, e, _) in enumerate(DEM_LINES) if a - .1 <= t <= e + .1), None)   # кто сейчас говорит
        ev = voice_env(t)   # щель-глаз говорящего разгорается в такт его голосу, сами существа стоят неподвижно
        def eye(i):
            return .45 + .55 * ev if sp == i else .4
        o = W.sky(NIGHT, 1500, 81, clouds=False, stars=True) + F.sun(560, 760, 900, "#ffd98a", .2)
        o += F.blur(W.far_forest(F.CamM(540, 1480, 1400, 1.0), NIGHT, 60, 12, 82), 4)
        o += monster(330, 1560, 930, 0, eye=eye(0))
        o += monster(770, 1530, 860, 1, eye=eye(1), var=1)
        o += '<path d="M-20 1540 L1100 1500 L1100 1960 L-20 1960 Z" fill="#161b26"/>'
        r = random.Random(83)
        for j in range(160):   # гравий у самой камеры: крупнее внизу
            yy = 1520 + (r.random() ** .6) * 420; rr = 1.5 + (yy - 1500) / 40 * r.uniform(.5, 1.2)
            o += f'<ellipse cx="{r.uniform(-20, 1100):.0f}" cy="{yy:.0f}" rx="{rr:.1f}" ry="{rr * .6:.1f}" fill="#2a3040" opacity=".8"/>'
        o += '<path d="M-20 -20 L1100 -20 L1100 120 L-20 200 Z" fill="#07080d"/>'   # край днища грузовика над головой
        o += '<path d="M-20 150 L1100 80" stroke="#151821" stroke-width="22"/><path d="M-20 200 L1100 120" stroke="#1c202a" stroke-width="5"/>'
        o += '<circle cx="-170" cy="1380" r="430" fill="#040508"/><circle cx="-170" cy="1380" r="250" fill="#0b0d13"/><circle cx="-170" cy="1380" r="90" fill="#171a22"/>'   # ближнее колесо
        o += '<rect x="-20" y="150" width="140" height="900" fill="#06070b"/><rect x="1000" y="80" width="100" height="1250" fill="#06070b"/>'   # рама и дальнее колесо по бокам
        o += '<circle cx="1120" cy="1420" r="260" fill="#040508"/><circle cx="1120" cy="1420" r="150" fill="#0b0d13"/>'
        o += F.blur('<path d="M-40 1960 L-40 1720 Q120 1660 260 1760 Q300 1860 260 1960 Z" fill="#05060a"/><path d="M1120 1960 L1120 1760 Q960 1700 860 1800 Q830 1880 860 1960 Z" fill="#05060a"/>', 10)
        o += F.motes(t, 14, 84, "#b8b0a0", .3, area=(0, 360, 1080, 1700), size=(1, 3), drift=(-6, -3))
        return fin(cam(o, 1.04 + .06 * m, 0, 30 - 70 * m), dark=True)
    l = since(t, b, .9)   # Норман зажимает Эмме рот, оба замерли
    o = '<rect width="1080" height="1920" fill="#10141f"/><rect x="-20" y="0" width="1120" height="360" fill="#07080d"/>' + F.sun(800, 1100, 700, "#ffd98a", .1)
    o += '<rect y="1500" width="1080" height="420" fill="#141824"/>'   # земля под грузовиком
    o += prone("Норман", 760, 1750, 3.2, view="three", flip=True, cover=True)
    o += prone("Эмма", 380, 1790, 3.4, view="three")
    o += cover_hand(380 + 14 * 3.4, 1790 - 22 * 3.4, 2.7, flip=False)
    return fin(cam(o, 1.0 + .04 * ss(l / 3)), dark=True)


def s_end(t, u, b):
    k = shot(t, b, [.3, .6])
    if k == 0:   # бегут домой через поляну: камера сбоку несётся рядом, дом с горящими окнами впереди справа, трава мелькает
        l = since(t, b, 0); v = 2.8; t0 = b[1]
        Cm = F.CamM(540, 1000 + 6 * math.sin(l * 2 * math.pi * 2.8), 1400, 1.0, ox=-14 + v * l, oz=-2)
        o = bg_estate(Cm, NIGHT, night=True, lit=.9, seed=91, path_on=False, mz=24) + W.fog(940, "#5a6688", .14)
        o += walker(Cm, "Норман", t, t0, -14.6, 4.6, v * 1.0, run=True, view="side", emo="испуг")
        o += walker(Cm, "Эмма", t, t0, -13.2, 4.1, v * 1.0, run=True, view="side", emo="испуг")
        o += night_air(t, (-400 * l * .4, 0), 16, 92)
        for X in (-12, -7, -2.5, 2):
            sx = Cm.p(X, 0, .4)[0]
            if -300 < sx < 1400:
                o += F.fg_bush(sx, 2000, 2.2, *FG_NIGHT, seed=int(X * 5) + 90)
        return fin(o, dark=True)
    if k == 1:   # кран вверх: ограда как загон, дом, вокруг лес
        l = since(t, b, .3); m = ss(l / 4.2); Cm = F.CamM(540, 330 + 160 * (1 - m), 1200, 14 + 14 * m, oz=10 * (1 - m))
        o = W.sky(NIGHT, Cm.vy, 92, clouds=False, stars=True) + W.ground(Cm, NIGHT, Cm.vy, 93, tufts=0, flowers=0)
        o += W.forest_band(Cm, NIGHT, 60, 14, 94, x0=-50, x1=50, step=2.6) + W.forest_band(Cm, NIGHT, 54, 13, 95, x0=-50, x1=50, step=2.8)
        for zz in range(44, 14, -4):
            o += W.forest_band(Cm, NIGHT, zz, 12, 96 + zz, x0=-50, x1=-18, step=3) + W.forest_band(Cm, NIGHT, zz, 12, 97 + zz, x0=18, x1=50, step=3)
        o += W.fence(Cm, NIGHT, 46, -16, 16, night=True, step=2.5) + W.manor(Cm, NIGHT, 0, 34, night=True, lit=.9)
        o += W.stone_wall(Cm, NIGHT, 14, -16, 16, 4, True) + W.fog(Cm.vy + 200, "#5a6688", .12)
        return fin(o, dark=True)
    l = since(t, b, .6); m = ss(l / 4); Cm = F.CamM(540, 1000, 1500, .6 - .15 * m, oz=.6 * m)   # кролик в пыли под грузовиком
    at = lambda nm, f: cut_at(B[nm], f)   # те же точки смены планов, что и в картинке
    o += F.sun(760, 1240, 800, "#ffd98a", .22) + F.rays(1050, 560, 110, 160, 4, 1500, "#ffd98a", .1, 99, t)
    p = Cm.p(-.3, 0, 2.2)
    o += f'<g transform="translate({p[0]:.0f} {p[1] - 30:.0f}) rotate(78)">{bunny(0, 0, 3.2 * Cm.k(2.2) / (1500 / 2.2))}</g>'
    o += F.motes(t, 20, 100, "#e8dcc0", .35, area=(0, 1000, 1080, 1900), size=(1, 3), drift=(6, -3))
    return fin(o, dark=True)


SC = {"hook": s_hook, "intro": s_intro, "mama": s_mama, "tests": s_tests, "rules": s_rules, "conny": s_conny,
      "bunny": s_bunny, "decide": s_decide, "gate": s_gate, "demons": s_demons, "end": s_end}


EP1_END = {bb[0]: bb for bb in TL}["demons"][4][5][0] - .15   # конец серии 1: перед «К кузову подходят»


def frame(t):
    if t >= EP1_END:   # серия 1 кончилась: картинка идёт дальше без субтитров
        from story_video import beat_at
        b = beat_at(TL, t); return SC[b[0]](t, max(0.0, min(1.0, (t - b[1]) / max(.01, b[2] - b[1]))), b)
    return assemble(t, TL, SC, title="ОБЕЩАННЫЙ НЕВЕРЛЕНД")


def SFX():
    """Звуки без музыки: сверчки ночью (и тише вечером), шаги детей, когда идут или бегут, скрип калитки,
    шорох тента, тяжёлые шаги существ и их приглушённые голоса из-под грузовика."""
    B = {b[0]: b for b in TL}; ev = []
    at = lambda nm, f: B[nm][1] + (B[nm][2] - B[nm][1]) * f
    def steps(t0, t1, kind, every, g, jit=.06, seed=0):
        r = random.Random(seed); t_ = t0
        while t_ < t1:
            ev.append((t_ + r.uniform(-jit, jit), kind, .45 * g * r.uniform(.75, 1.0))); t_ += every * r.uniform(.9, 1.1)
    ev.append((0.0, "crickets", .06, B["hook"][2]))
    # днём на улице тихо поют птицы: двор приюта, свободное время, начало сцены с Конни до вечера
    ev.append((B["intro"][1], "birds", .05, B["intro"][2] - B["intro"][1]))
    ev.append((B["rules"][1], "birds", .05, B["rules"][2] - B["rules"][1]))
    ev.append((B["conny"][1], "birds", .03, at("conny", .34) - B["conny"][1]))
    ev.append((at("conny", .34), "crickets", .03, B["conny"][2] - at("conny", .34)))
    ev.append((B["decide"][1], "crickets", .065, TOTAL - B["decide"][1]))
    steps(at("intro", .3), at("intro", .62), "step_run", .3, 0.150, seed=1)
    steps(at("intro", .62), B["intro"][2], "step_soft", .55, 0.135, seed=2)
    steps(B["mama"][1], at("mama", .5), "step_soft", .62, 0.105, seed=3)
    steps(B["rules"][1], at("rules", .26), "step_run", .29, 0.165, seed=4)
    steps(at("conny", .68), B["conny"][2], "step_soft", .5, 0.135, seed=5)
    steps(B["decide"][1], B["decide"][2], "step_run", .28, 0.165, seed=6)
    ev.append((B["gate"][1] + .2, "creak", .25, 1.0))                     # калитка
    steps(B["gate"][1] + .6, B["gate"][1] + .6 + 3.5, "step_soft", .48, 0.105, seed=7)
    g1 = at("gate", .28); steps(g1, g1 + 1.9, "step_soft", .45, 0.105, seed=8)
    ev.append((g1 + 2.0, "rustle", .3))                                 # полог расходится
    t_ = B["demons"][1] + .3                                             # шаги существ: сзади, всё ближе
    while t_ < at("demons", .25) - .3:   # подходят и останавливаются, когда начинают говорить
        ev.append((t_, "step_giant", min(.55, .25 + .04 * (t_ - B["demons"][1])))); t_ += .85
    cs = B["demons"][4]
    if not DEM_LINES:   # без записанных голосов существ — неразборчивое бормотание
        ev.append((cs[8][0], "murmur", .3, B["demons"][2] - cs[8][0]))
    steps(B["end"][1], at("end", .3), "step_run", .28, 0.165, seed=9)
    return ev


if __name__ == "__main__":
    VO = os.path.join(HERE, "video", "voice-1.mp3")   # голос владельца (рассказчик + существа), собирает voice1_build.py
    out = os.path.join(HERE, "video", "neverland-1-voice.mp4" if os.path.exists(_VT) and os.path.exists(VO) else "neverland-1.mp4")
    main(__file__, TL, TOTAL, frame, out, os.path.join(HERE, "vframes"))
    if not any(a in sys.argv for a in ("--seg", "--tl", "--frames")):   # заменить тишину звуками
        import subprocess
        sys.path.insert(0, os.path.join(HERE, "..", "bunker")); from p_audio import build_sfx
        fx = os.path.join(HERE, "video", "_sfx.wav"); build_sfx(fx, TOTAL, SFX()); tmp = out.replace(".mp4", "_s.mp4")
        dem = os.path.join(HERE, "video", "voice-1-demons.mp3")
        if out.endswith("-voice.mp4"):   # серия кончается на «прячутся под грузовик»: голос обрывается, шаги ещё звучат, затемнение
            aud = ["-i", VO, "-filter_complex", f"[1:a]volume=.8[s];[2:a]atrim=0:{EP1_END:.2f},afade=t=out:st={EP1_END - .2:.2f}:d=0.2,volume=1.0[v];"
                   f"[s][v]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={EP1_END + 1.4:.2f}:d=0.9[a];[0:v]fade=t=out:st={EP1_END + 1.3:.2f}:d=1.0[vv]",
                   "-map", "[vv]", "-map", "[a]"]
        elif os.path.exists(dem):   # записанные голоса существ: ниже по тону, на фразу «Они говорят о вкусе»
            t_d = {b[0]: b for b in TL}["demons"][4][8][0]
            aud = ["-i", dem, "-filter_complex", f"[2:a]asetrate=48000*0.85,aresample=48000,adelay={int(t_d * 1000)}|{int(t_d * 1000)},volume=1.4[d];[1:a][d]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
        else:
            aud = ["-map", "0:v", "-map", "1:a"]
        vend = out.endswith("-voice.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-i", fx, *aud, *(["-c:v", "libx264", "-crf", "19", "-preset", "medium"] if vend else ["-c:v", "copy"]),
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{(EP1_END + 2.3) if vend else TOTAL:.2f}", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, out); os.remove(fx); print("звук добавлен")
