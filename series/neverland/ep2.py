"""Neverland, серия 2 «Выход» (глава 2). Герои цветные и упрощённые, как в серии 1; фоны чёрно-белые в духе манги:
тушь по контурам, плоские серые тона, скринтон точками в полутенях, штриховка в тенях.
Кадры на утверждение: python3 ep2.py --frames 1,5,...   Таймлайн: python3 ep2.py --tl"""
import math, os, random, sys, hashlib, subprocess, base64
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "hero"))
import ep1 as E
from ep1 import C, W, F, Cam, kid, mid, prone, monster, bunny, shot, since, ss, cam, bgc, forest_loc, wood_room, dining_table, hanging_lamps
from ep1 import DAY, NIGHT, WOOD, WHITE, FONT
from story_video import timeline, assemble, main
from story_common import doc

BEATS = [
    ("cold", "К кузову подходят / *существа* / выше любого взрослого. / Они говорят / о вкусе. / И о том, / что лучшие / ещё *подрастают*. / Дети бегут назад, / не чувствуя ног. / Теперь они знают: / Грейс-Филд / не приют. / Это *ферма*.", {"hud": "НОЧЬ"}),
    ("cage", "Теперь Эмма и Норман / знают правду. / Осталось понять, / как сбежать из дома, / который построен, / чтобы их *не выпускать*.", {"hud": "УТРО"}),
    ("t_cage", "Эмма: Норман… мы должны *бежать*. / Эмма: Все вместе. / Норман: Тогда сначала узнаем, / Норман: как отсюда выйти.", {"bg": "bedroom", "who": ("Эмма", "Норман")}),
    ("normal", "Никто не должен / догадаться, / что они видели. / Значит, / вести себя *как всегда*.", {}),
    ("t_normal", "Норман: Улыбайся, Эмма. / Норман: Как всегда. / Эмма: Я *смогу*.", {"bg": "bedroom", "who": ("Эмма", "Норман")}),
    ("breakfast", "За завтраком / всё как прежде. / Та же еда, / те же улыбки, / та же ласковая *Мама*. / Но домом / это место для них / больше не было.", {}),
    ("t_mama", "Мама: Доброе утро, / Мама: мои хорошие! / Дети: Доброе утро, *Мама*!", {"bg": "dining", "who": ("Изабелла",)}),
    ("t_kids", "Джильда: Эмма, ты сегодня / Джильда: какая-то *тихая*. / Эмма: Просто не выспалась. / Дон: Мама, а можно *добавки*?", {"bg": "dining", "who": ("Джильда", "Эмма"), "extra": "Дон"}),
    ("tests", "Тесты / тоже идут как обычно. / Им нужно и дальше / писать на *высший балл* / и ничем себя не выдать.", {}),
    ("t_tests", "Мама: Эмма, Норман, / Мама: снова *высший балл*. / Мама: Умницы.", {"bg": "class", "who": ("Изабелла",)}),
    ("inspect", "Они начинают / присматриваться ко всему. / Решётки на окнах / привинчены так, / что изнутри *не открыть*. / Каждый день расписан. / А когда малыш однажды / заблудился в лесу, / Мама нашла его / *подозрительно быстро*.", {}),
    ("t_inspect", "Эмма: Как она нашла его / Эмма: так *быстро*?", {"bg": "estate", "who": ("Эмма", "Норман")}),
    ("system", "Они сверяют, / когда уходили / другие дети. / Выходит / примерно *раз в два месяца*. / Времени мало.", {}),
    ("t_system", "Эмма: Конни… / Эмма: а до неё Томас… / Эмма: Значит, следующий *скоро*.", {"bg": "estate", "who": ("Эмма", "Норман")}),
    ("exits", "Норман рисует / на земле карту. / *Ворота* / и *лес*. / Ворота / слишком опасны.", {}),
    ("t_exits", "Норман: Выхода два. / Норман: Через ворота *нельзя*. / Эмма: Значит, *лес*.", {"bg": "estate", "who": ("Эмма", "Норман")}),
    ("when", "И тут они начинают / спорить, когда бежать. / Ночью / там *они*. / Днём / время игр.", {}),
    ("t_when", "Эмма: Бежим *ночью*? / Норман: Ночью там они. / Норман: И малыши не выдержат. / Норман: Днём, во время игр. / Эмма: Да, я тоже так думаю. / Эмма: Так можно *сделать*.", {"bg": "estate", "who": ("Эмма", "Норман")}),
    ("forest", "Чтобы проверить план, / они идут узнать, / что *за лесом*.", {}),
    ("t_forest", "Фил: Эмма, поиграем *в догонялки*? / Эмма: Потом, Фил. / Норман: Сначала проверим, / Норман: что *за лесом*.", {"bg": "forest", "who": ("Эмма", "Норман")}),
    ("wall", "А за лесом / их ждёт то, / чего они не ожидали. / Огромная *стена*. / Эмма: Это… *стена*? / Сбежать будет / гораздо труднее.", {"pause": 1.5}),
]
# Вступление идёт под уже записанный голос из серии 1 (video/voice-1.mp3, рассказчик + существа): тайминг берём из записи.
V1_A, V1_B, LEAD = 100.6, 131.4, .15   # кусок записи: от «К кузову подходят» до «Это ферма»
COLD_PHR = [   # (начало, конец в записи, фраза кусками)
    (100.76, 103.70, "К кузову подходят / *существа* / выше любого взрослого."),
    (104.06, 105.41, "Они говорят / о вкусе."),
    (105.71, 108.79, "Демон: Свежая. / Демон: Но не из лучших."),
    (109.40, 114.44, "Демон: Лучших здесь / Демон: растят отдельно. / Демон: Трое, / Демон: у всех *высшие баллы*."),
    (115.15, 116.42, "Демон: И долго / Демон: их ждать?"),
    (116.96, 121.45, "Демон: Пусть *подрастут*. / Демон: Такие попадают на стол / Демон: раз в несколько лет."),
    (122.57, 124.63, "И о том, / что лучшие / ещё *подрастают*."),
    (124.99, 126.81, "Дети бегут назад, / не чувствуя ног."),
    (127.27, 129.91, "Теперь они знают: / Грейс-Филд / не приют."),
    (129.91, 131.23, "Это *ферма*."),
]


def _cold_beat():
    from story_video import syl
    cs = []
    for a, b_, txt in COLD_PHR:
        parts = [c.strip() for c in txt.split("/")]
        w = [max(1, syl(c.split(": ", 1)[-1].replace("*", ""))) for c in parts]; t_ = a
        for c, wi in zip(parts, w):
            d = (b_ - a) * wi / sum(w); cs.append([t_ - V1_A + LEAD, t_ + d - V1_A + LEAD, c]); t_ += d
    for k in range(len(cs) - 1):
        cs[k][1] = cs[k + 1][0]
    return ["cold", 0.0, V1_B - V1_A + LEAD + .3, BEATS[0][2], cs]


_cb = _cold_beat()
TL, TOTAL = timeline(BEATS[1:], rate=.16, lead=_cb[2])
TL[0][1] = _cb[2]; TL.insert(0, _cb)
COLD = {c[2]: c for c in _cb[4]}

# ---------------------------------------------------------------- манга-фон
MANGA_DEFS = (
    '<filter id="mg" color-interpolation-filters="sRGB" x="-20%" y="-20%" width="140%" height="140%"><feColorMatrix type="saturate" values="0"/>'
    '<feComponentTransfer><feFuncR type="discrete" tableValues=".07 .36 .62 .86 .98"/><feFuncG type="discrete" tableValues=".07 .36 .62 .86 .98"/>'
    '<feFuncB type="discrete" tableValues=".07 .36 .62 .86 .98"/></feComponentTransfer></filter>'
    '<filter id="ink" color-interpolation-filters="sRGB" x="-20%" y="-20%" width="140%" height="140%"><feColorMatrix type="saturate" values="0" result="g"/>'
    '<feConvolveMatrix in="g" order="3" kernelMatrix="-1 -1 -1 -1 8 -1 -1 -1 -1" preserveAlpha="true" result="e"/>'
    '<feColorMatrix in="e" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  7 0 0 0 -.2"/><feMorphology operator="dilate" radius=".6"/></filter>'
    '<filter id="mid" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>'
    '<feComponentTransfer><feFuncR type="table" tableValues="0 .2 1 .9 .1 0"/><feFuncG type="table" tableValues="0 .2 1 .9 .1 0"/><feFuncB type="table" tableValues="0 .2 1 .9 .1 0"/></feComponentTransfer></filter>'
    '<filter id="drk" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>'
    '<feComponentTransfer><feFuncR type="table" tableValues="1 .9 .2 0 0 0"/><feFuncG type="table" tableValues="1 .9 .2 0 0 0"/><feFuncB type="table" tableValues="1 .9 .2 0 0 0"/></feComponentTransfer></filter>'
    '<pattern id="dots" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="5" cy="5" r="2.3" fill="#111"/></pattern>'
    '<pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><line x1="0" y1="4.5" x2="9" y2="4.5" stroke="#000" stroke-width="2"/></pattern>'
)
_mn = [0]


MCACHE = os.path.join(HERE, ".mcache")
_YY, _XX = np.mgrid[0:1920, 0:1080].astype(np.float32)
_u, _v = (_XX + _YY) / 1.41421, (_XX - _YY) / 1.41421
DOTS = (((_u % 10) - 5) ** 2 + ((_v % 10) - 5) ** 2 < 2.3 ** 2).astype(np.float32)
_w = _XX * math.sin(math.radians(38)) + _YY * math.cos(math.radians(38))
HATCH = (np.abs((_w % 9) - 4.5) < 1.0).astype(np.float32)
LEV = np.array([.07, .36, .62, .86, .98], np.float32)


def _table(g, vals):
    return np.interp(g, np.linspace(0, 1, len(vals)), vals).astype(np.float32)


MANGA = False   # владелец 2026-12-08: чёрно-белую мангу не делать, фоны цветные, как в серии 1


def manga(bg, tone=.5, hatch=.55):
    if not MANGA:
        return bg
    """Цветной фон → манга (растром, в numpy): плоские серые тона, скринтон в полутонах, штриховка в тенях, контур тушью."""
    os.makedirs(MCACHE, exist_ok=True)
    key = hashlib.md5(f"{tone}{hatch}{bg}".encode()).hexdigest()
    out = os.path.join(MCACHE, key + ".m.png")
    if not os.path.exists(out):
        src = os.path.join(MCACHE, key + ".svg"); open(src, "w").write(doc(bg, E.paper()))
        subprocess.run(["node", os.path.join(HERE, "raster.js"), src], check=True)
        a = np.asarray(Image.open(src[:-4] + ".png").convert("RGBA"), np.float32) / 255
        al = a[..., 3]
        g = (a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114)
        post = LEV[np.clip((g * 5).astype(int), 0, 4)]
        v = post * (1 - tone * _table(g, [0, .2, 1, .9, .1, 0]) * DOTS) * (1 - hatch * _table(g, [1, .9, .2, 0, 0, 0]) * HATCH)
        e = np.abs(ndimage.laplace(g * al + (1 - al) * .9))
        ink = ndimage.grey_dilation(np.clip(7 * e - .2, 0, 1), size=(2, 2))
        v = v * (1 - ink)
        al2 = np.maximum(al, ink * (al > .02))
        rgba = np.dstack([v, v, v, al2]); Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA").save(out)
        os.remove(src); os.remove(src[:-4] + ".png")
    return f'<image x="0" y="0" width="1080" height="1920" href="data:image/png;base64,{base64.b64encode(open(out, "rb").read()).decode()}"/>'


def fin2(body, dark=False):
    over = f'<rect width="1080" height="1920" fill="url(#{"vgd" if dark else "vg"})"/>'
    return doc(body + over, E.paper() + MANGA_DEFS)


def light(x, y, r, a=.35):
    """Свет в манга-фоне: белое пятно без цвета."""
    return F.sun(x, y, r, "#ffffff", a)


# ---------------------------------------------------------------- спальня: ряды кроватей, большие окна с решётками
def bars(Cm, xc, z, y0=1.3, y1=2.4, w=.55):
    """Решётка поверх окна: вертикальные прутья, две поперечины, болты в раме (головки снаружи)."""
    o = ""; k = Cm.k(z); col = "#3a3a3a"
    x = xc - w - .06
    while x <= xc + w + .07:
        o += W.line(Cm, (x, y0 - .05, z), (x, y1 + .05, z), col, max(2, .035 * k)); x += .14
    for yy in (y0 + .25, y1 - .25):
        o += W.line(Cm, (xc - w - .1, yy, z), (xc + w + .1, yy, z), col, max(2, .03 * k))
    for xx in (xc - w - .1, xc + w + .1):
        for yy in (y0 - .05, y1 + .05):
            p = Cm.p(xx, yy, z); o += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{max(2, .03 * k):.1f}" fill="#222"/>'
    return o


def bed(Cm, X, Z, L=1.8, Wd=.9, blanket="#c9c2b4"):
    """Кровать изголовьем к задней стене: деревянная рама, матрас, подушка, одеяло."""
    o = W.box(Cm, X - Wd / 2, X + Wd / 2, .15, .42, Z - L, Z, "#9a7450", "#7e5c3e", "#b08a62")
    o += W.box(Cm, X - Wd / 2 + .03, X + Wd / 2 - .03, .42, .52, Z - L + .03, Z - .03, "#f2eee6", "#dcd6cc", "#faf8f2")
    o += W.box(Cm, X - Wd / 2 + .02, X + Wd / 2 - .02, .5, .56, Z - L + .05, Z - .6, blanket, W.mix(blanket, "#000000", .15), W.mix(blanket, "#ffffff", .2))
    o += W.box(Cm, X - .3, X + .3, .52, .64, Z - .5, Z - .12, "#ffffff", "#e6e2da", "#ffffff")
    o += W.box(Cm, X - Wd / 2, X + Wd / 2, .15, 1.05, Z - .06, Z, "#8a6646", "#74563a", "#a07a54")   # изголовье
    return o


def bedroom(Cm, D=11.0, Wd=10.0):
    o = wood_room(Cm, 1.0, D=D, Wd=Wd, back_win=3, win_left=0, seed=51, furniture=False, pictures=False)
    for j in range(3):   # решётки на окнах задней стены
        xc = -Wd / 2 + (j + 1) * Wd / 4
        o += bars(Cm, xc, D - .05)
    beds = [(X, Z) for Z in (D - .1, D - 2.6, D - 5.1) for X in (-3.6, -1.2, 1.2, 3.6)]
    for X, Z in sorted(beds, key=lambda q: -q[1]):
        o += bed(Cm, X, Z)
    return o


# ---------------------------------------------------------------- сцены
_ENV = None


def env(t):
    """Громкость записанного голоса в момент t ролика (0..1): по ней существа открывают пасть и двигаются в такт речи."""
    global _ENV
    if _ENV is None:
        try:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(V1_A), "-t", str(V1_B - V1_A), "-i", os.path.join(HERE, "video", "voice-1.mp3"),
                                  "-ac", "1", "-ar", "6000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.int16).astype(float); n = len(x) // 200
            r = np.sqrt((x[:n * 200].reshape(n, 200) ** 2).mean(1)); _ENV = np.clip(r / (np.percentile(r, 95) + 1), 0, 1)
        except Exception:
            _ENV = np.zeros(1)
    i = int((t - LEAD) * 30)
    return float(_ENV[i]) if 0 <= i < len(_ENV) else 0.0


def low_bg(tilt=0.0, sd=5):
    """Ракурс снизу: ночное небо, стволы сходятся вверх к точке схода, кроны тёмные. tilt сдвигает точку схода."""
    r = random.Random(sd); vx, vy = 540 + tilt, -2400
    o = W.sky(NIGHT, 2400, 81, clouds=False, stars=True) + '<rect width="1080" height="1920" fill="#0a0e1a" opacity=".35"/>'
    for i in range(9):
        xb = -260 + i * 200 + r.uniform(-60, 60); wb = r.uniform(70, 130); f = .62
        xt = xb + (vx - xb) * f; yt = 1920 + (vy - 1920) * f; wt = wb * (1 - f) * 1.1
        o += f'<path d="M{xb - wb:.0f} 1960 L{xb + wb:.0f} 1960 L{xt + wt:.0f} {yt:.0f} L{xt - wt:.0f} {yt:.0f} Z" fill="#0c111d"/>'
        o += f'<path d="M{xb + wb * .55:.0f} 1960 L{xt + wt * .5:.0f} {yt:.0f}" stroke="#1c2436" stroke-width="{wb * .18:.0f}"/>'
    for i in range(14):   # кроны по краю неба
        x = r.uniform(-100, 1180); y = r.uniform(-120, 260)
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(120, 220):.0f}" fill="#070a12"/>'
    return o + F.sun(540, 300, 900, "#c8d6ff", .12)


def demon(x, y, h, var, t, speaking, spear=False, lean=0.0, look=0.0, walk=None):
    """Существо: когда говорит, качает головой и маской в такт голосу, пасть открывается, свободная рука жестикулирует."""
    e = env(t) if speaking else 0.0
    hr = look + (5 * math.sin(t * 4.3) + 6 * e if speaking else 1.5 * math.sin(t * 1.3))
    br = 6 * math.sin(t * 1.6)   # дыхание: плечи чуть поднимаются
    return monster(x, y + br, h, step=walk if walk is not None else 0.0, eye=.5 + .5 * e if speaking else .25, lean=lean + (1.2 * e if speaking else 0),
                   var=var, head_rot=hr, talk=e, spear=spear, arm=(.5 + .5 * math.sin(t * 2.2)) * min(1, e * 3) if speaking and not spear else 0,
                   head_s=.82, stretch=1.12)


def under_truck(t, feet):
    """Вид из-под кузова наружу: днище сверху, колёса по бокам, в проёме ноги существ; на переднем плане затылки детей."""
    Cm = F.CamM(540, 1000, 1300, .32, oz=0)
    o = W.sky(NIGHT, 1000, 74, clouds=False, stars=True) + W.far_forest(Cm, NIGHT, 50, 13, 70) + W.ground(Cm, NIGHT, 1000, 75, tufts=70, flowers=0)
    o += '<rect x="-200" y="-400" width="1480" height="2800" fill="#030409" opacity=".25"/>' + F.sun(540, 1100, 900, "#c8d6ff", .3)
    o += f'<rect x="-20" y="900" width="1120" height="600" fill="#5a6890" opacity=".35"/>'   # лунный свет снаружи: силуэты ног читаются
    o += feet
    yb = Cm.p(0, .62, 3.2)[1]
    o += f'<rect x="-20" y="-20" width="1120" height="{yb + 20:.0f}" fill="#040508"/><path d="M-20 {yb:.0f} L1100 {yb:.0f}" stroke="#12151d" stroke-width="14"/>'
    o += f'<path d="M-20 {yb - 120:.0f} L1100 {yb - 150:.0f}" stroke="#0c0e14" stroke-width="30"/>'
    for wx in (-150, 1230):
        o += f'<rect x="{wx - 190}" y="{yb - 40:.0f}" width="380" height="{1500 - yb:.0f}" rx="120" fill="#050507"/><circle cx="{wx}" cy="{(yb + 1460) / 2:.0f}" r="110" fill="#0d0f13"/>'
    o += '<rect y="1500" width="1080" height="440" fill="#07080c"/>'
    o += C.char("Эмма", "back", "испуг", x=250, y=2900, s=4.2) + C.char("Норман", "back", "испуг", x=860, y=2880, s=4.0, flip=True)
    return o + '<rect width="1080" height="1920" fill="#05060a" opacity=".22"/>', yb


def s_cold(t, u, b):   # продолжение серии 1: существа у грузовика глазами детей снизу, разговор, бег домой, «Это ферма»
    c = lambda txt: COLD[txt][0]
    l1, l2, l3, l4 = c("Демон: Свежая."), c("Демон: Лучших здесь"), c("Демон: И долго"), c("Демон: Пусть *подрастут*.")
    tw, trun, tfarm = c("И о том,"), c("Дети бегут назад,"), c("Это *ферма*.")
    if t < 2.5:   # из-под грузовика: в проёме подходят огромные ноги, земля дрожит
        l = t; p = ss(l / 2.2)
        feet = demon(1250 - 640 * p, 1490, 1700, 0, t, False, spear=True, walk=l * 3.2 * (1 - p)) + demon(1550 - 700 * p, 1470, 1600, 1, t, False, walk=l * 3.2 * (1 - p) + 1)
        o, _ = under_truck(t, feet)
        return E.fin(cam(o, 1.0, 0, 6 * math.sin(l * 7) * (1 - p)), dark=True)
    if t < l1 - .05:   # снизу вверх: камера поднимается от ног к маскам, существа выше деревьев, точка схода вверху
        l = t - 2.5; p = ss(l / 2.4)
        o = low_bg(-40 * p) + demon(330, 2080, 1380, 0, t, False, spear=True, lean=-3, look=8) + demon(800, 2040, 1300, 1, t, False, lean=4, look=-8)
        o += '<path d="M-40 1960 L-40 1500 L260 1600 L420 1960 Z" fill="#040508"/>'   # край кузова снизу слева
        return E.fin(cam(o, 1.25 - .25 * p, 0, 700 * (1 - p), 0, 540, 1900), dark=True)
    if t < l2 - .3:   # первый говорит: крупно снизу, копьё, второй сбоку не в фокусе
        l = t - l1
        o = low_bg(30, 6) + F.blur(demon(960, 2200, 1500, 1, t, False, look=-10), 4) + demon(420, 2240, 1650, 0, t, True, spear=True, look=6)
        return E.fin(cam(o, 1.02 + .03 * ss(l / 3), 0, 0, -2.5), dark=True)
    if t < 11.3:   # второй отвечает, пасть с зубами двигается в такт
        l = t - l2
        o = low_bg(-30, 7) + F.blur(demon(110, 2200, 1500, 0, t, False, spear=True, look=10), 4) + demon(650, 2240, 1650, 1, t, True, look=-6)
        return E.fin(cam(o, 1.02 + .03 * ss(l / 2.5), 0, 0, 2.5), dark=True)
    if t < l3 - .3:   # под грузовиком: лица детей, за ними в полосе света ноги существ, голос продолжает
        l = t - 11.3
        o = '<rect width="1080" height="1920" fill="#07090f"/><rect x="-20" y="1180" width="1120" height="150" fill="#3a4258" opacity=".55"/>' + F.sun(540, 1250, 700, "#c8d6ff", .12)
        o += demon(300, 1335, 700, 0, t, False, spear=True) + demon(760, 1330, 660, 1, t, True)
        o += '<rect x="-20" y="0" width="1120" height="1180" fill="#040508"/><path d="M-20 1180 L1100 1180" stroke="#111420" stroke-width="16"/>'
        o += '<rect y="1330" width="1080" height="600" fill="#0e1119"/>'
        o += prone("Эмма", 330, 1880, 3.8, view="front") + prone("Норман", 770, 1860, 3.6, view="front", flip=True)
        return E.fin(cam(o + '<rect width="1080" height="1920" fill="#05060a" opacity=".25"/>', 1.0 + .04 * ss(l / 3)), dark=True)
    if t < l4 - .2:   # «И долго их ждать?»: оба снизу, первый наклоняется ко второму
        l = t - l3 + .3
        o = low_bg(0, 8) + demon(330, 2080, 1380, 0, t, True, spear=True, lean=6 * ss(l / .8), look=12) + demon(800, 2040, 1300, 1, t, False, look=-10)
        return E.fin(cam(o, 1.0, 0, 0), dark=True)
    if t < tw - .2:   # «Пусть подрастут…»: маска второго крупно снизу, медленный наезд
        l = t - l4
        o = low_bg(20, 9) + demon(560, 2700, 2150, 1, t, True, look=-4)
        return E.fin(cam(o, 1.0 + .06 * ss(l / 4.5), 0, 0, -1.5), dark=True)
    if t < trun - .05:   # из-под грузовика: существа разворачиваются и уходят
        l = t - tw + .2; p = ss(l / 2.3)
        feet = demon(610 + 760 * p, 1490 - 90 * p, 1700 - 500 * p, 0, t, False, spear=True, walk=l * 3) + demon(850 + 700 * p, 1470 - 90 * p, 1600 - 460 * p, 1, t, False, walk=l * 3 + 1)
        o, _ = under_truck(t, feet)
        return E.fin(cam(o, 1.0), dark=True)
    if t >= tfarm - .1:   # «Это ферма»: крупно шея Эммы, номер как бирка
        l = t - tfarm; m = ss(l / 1.3)
        o = '<rect width="1080" height="1920" fill="#1a2234"/>' + F.sun(540, 760, 700, "#9fb4d8", .35)
        o += C.char("Эмма", "three", "испуг", x=700, y=2110 - 30 * m, s=4.9 + .25 * m, flip=True)   # левой стороной шеи к нам
        a = ss((l - .25) / .4)   # лупа: номер на шее крупно
        nx, ny = 700 + 2 * 4.63, 2110 - 30 * m - 205 * (4.9 + .25 * m) * .94
        o += (f'<g opacity="{a:.2f}"><path d="M{nx - 34:.0f} {ny:.0f} L380 1060" stroke="#f2e6d8" stroke-width="5"/>'
              f'<circle cx="250" cy="1060" r="160" fill="#f6dfcf" stroke="#f2e6d8" stroke-width="10"/>'
              '<defs><linearGradient id="nk" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".18"/><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset=".75" stop-color="#000" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient></defs>'
              + C.neck_num("63194", 280, 1088, 150, -.55, 66) + '<circle cx="250" cy="1060" r="155" fill="url(#nk)" transform="rotate(180 250 1060)"/></g>')
        return E.fin(o, dark=True)
    l = (t - trun + .05); v = 2.8   # бег домой сбоку (как в серии 1)
    Cm = F.CamM(540, 1000, 1400, 1.0, ox=-14 + v * l, oz=-2)
    o = E.bg_estate(Cm, NIGHT, night=True, lit=.9, seed=91, path_on=False, mz=24) + W.fog(940, "#5a6688", .14)
    o += E.walker(Cm, "Норман", t, b[1], -14.6 - v * (trun - .05 - b[1]), 4.6, v, run=True, view="side", emo="испуг")
    o += E.walker(Cm, "Эмма", t, b[1], -13.2 - v * (trun - .05 - b[1]), 4.1, v, run=True, view="side", emo="испуг")
    return E.fin(o + E.night_air(t, (0, 0), 16, 92), dark=True)


def s_cage(t, u, b):
    k = shot(t, b, [.4])
    D = 11.0
    if k == 0:   # решётка на окне спальни крупно: камера медленно едет к прутьям, снаружи утренний свет
        l = since(t, b, 0); m = ss(l / 3)
        Cm = F.CamM(540, 900, 1500, 1.85, ox=-2.5, oz=D - 3.2 + 1.0 * m)
        o = manga(bedroom(Cm, D)) + light(540, 820, 700, .55) + F.rays(540, 700, 70, 110, 7, 2000, "#ffffff", .12, 5, t)
        return fin2(o)
    l = since(t, b, .4); m = ss(l / 3.5)   # Эмма у окна, молчит; медленный наезд на лицо
    Cm = F.CamM(540, 900, 1500, 1.5, ox=-1.6, oz=D - 5 + .5 * m)
    o = manga(bedroom(Cm, D)) + light(700, 760, 600, .4)
    o += mid("Эмма", 470, 2050, 4.3 + .4 * m, "three", "задумчивость", flip=True, rot=-2)
    return fin2(cam(o, 1.0 + .03 * m))


def s_normal(t, u, b):
    k = shot(t, b, [.35, .7])
    D = 11.0
    Cm = F.CamM(540, 880, 1450, 1.45, ox=0, oz=.6)
    if k == 0:   # Эмма в спальне, крупно, задумчиво смотрит в сторону окна
        o = F.blur(manga(bedroom(Cm, D)), 6)
        o += mid("Эмма", 540, 1880, 3.7, "three", "задумчивость")
        return fin2(o + light(540, 600, 700, .3))
    if k == 1:   # в дверях Норман, коротко переглядываются
        Cm2 = F.CamM(540, 880, 1450, 1.45, ox=3.2, oz=1.4)
        o = F.blur(manga(bedroom(Cm2, D)), 6)
        o += mid("Норман", 640, 1880, 3.6, "three", "спокойствие", flip=True)
        return fin2(o)
    o = F.blur(manga(bedroom(Cm, D)), 6)   # остальные дети просыпаются как обычно, ничего не знают
    o += mid("Джильда", 300, 1900, 3.2, "three", "спокойствие") + mid("Дон", 780, 1920, 3.4, "three", "радость", flip=True)
    return fin2(o + light(540, 600, 700, .3))


def s_breakfast(t, u, b):
    k = shot(t, b, [.3, .7])
    if k == 0:   # столовая общим планом: длинные столы, дети, Мама спокойно следит
        Cm = F.CamM(540, 620, 1400, 2.7, oz=.4)
        o = manga(wood_room(Cm, 1.0) + hanging_lamps(Cm))
        for tz, ns in ((7.4, ("Дон", "Джильда", "Фил", "Рэй")), (4.6, ("Эмма", "Норман", "Дон", "Фил"))):
            for j, n in enumerate(ns):
                X = -2.4 + j * 1.6
                if tz < 5 and n in ("Дон", "Фил"):
                    continue
                o += kid(Cm, n, X, tz + .9, "front", "спокойствие", pose=dict(stand=True, sit=True, arms=[(30, 60), (30, 60)]), lift=.22, shadow=False)
            o += manga(dining_table(Cm, tz))
        o += kid(Cm, "Изабелла", 3.2, 3.2, "three", "радость", pose=dict(stand=True, arms=[(15, 70), (15, 70)]), flip=True)
        return fin2(o + light(300, 500, 700, .3))
    if k == 1:   # Эмма расставляет тарелки, Норман садится к детям
        Cm = F.CamM(540, 820, 1500, 1.45, ox=-.6, oz=.8)
        o = manga(wood_room(Cm, 1.0) + dining_table(Cm, 4.6))
        o += kid(Cm, "Эмма", -1.2, 4.1, "three", "спокойствие", pose=dict(stand=True, arms=[(70, 20), (60, 30)]))
        p = Cm.p(-.85, .75, 4.0); kk = Cm.k(4.0)
        o += f'<ellipse cx="{p[0]:.0f}" cy="{p[1]:.0f}" rx="{.18 * kk:.0f}" ry="{.05 * kk:.0f}" fill="#fff" stroke="#bbb" stroke-width="2"/>'
        o += kid(Cm, "Норман", 1.0, 5.5, "front", "спокойствие", pose=dict(stand=True, sit=True, arms=[(30, 60), (30, 60)]), lift=-.14, shadow=False)
        return fin2(o)
    Cm = F.CamM(540, 900, 1500, 1.3, oz=1.0)   # крупно: короткий взгляд друг на друга
    o = F.blur(manga(wood_room(Cm, 1.0) + dining_table(Cm, 5.0)), 6)
    o += mid("Эмма", 330, 2000, 3.6, "three", "спокойствие") + mid("Норман", 760, 2000, 3.5, "three", "спокойствие", flip=True)
    return fin2(o)


def s_tests(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # белая комната тестов со стороны доски: дети за отдельными партами
        Cm = F.CamM(540, 900, 1650, 1.05, oz=-.1)
        o = manga(E.bg_class(Cm, from_board=True), tone=.35, hatch=.4)
        rows = [("Джильда", -.8, 7.0), ("Дон", .8, 7.0), ("Фил", -.8, 5.3), ("Рэй", .8, 5.3), ("Эмма", -.8, 3.6), ("Норман", .8, 3.6)]
        for n, X, Zz in sorted(rows, key=lambda q: -q[2]):
            o += manga(W.chair(Cm, X, Zz + .5, wood="#e4ddcf", back_far=True, seat=.31, back=.55), .3, .3)
            o += kid(Cm, n, X, Zz + .4, "front", "задумчивость", pose=dict(stand=True, sit=True, arms=[(30, 62), (30, 62)]), lift=-.14, shadow=False)
            o += manga(W.desk(Cm, X, Zz, wood=WHITE["furn"], h=.44), .3, .3)
        return fin2(o)
    l = since(t, b, .5)   # лист с результатом: у обоих высший балл
    Cm = F.CamM(540, 900, 1400, 1.4)
    o = F.blur(manga(E.bg_class(Cm), .35, .4), 6)
    for j, (n, x) in enumerate((("Эмма", 330), ("Норман", 750))):
        o += f'<g transform="translate({x} 980) rotate({-4 + 8 * j})"><rect x="-170" y="-230" width="340" height="460" fill="#fdfcf8" stroke="#222" stroke-width="5"/>'
        for q in range(7):
            o += f'<line x1="-130" y1="{-150 + q * 45}" x2="{90 - (q % 3) * 30}" y2="{-150 + q * 45}" stroke="#555" stroke-width="5"/>'
        o += (f'<text x="0" y="-180" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="38" fill="#222">{n.upper()}</text>'
              f'<circle cx="60" cy="150" r="70" fill="none" stroke="#d9482f" stroke-width="8"/><text x="60" y="172" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="60" fill="#d9482f">300</text></g>')
    return fin2(o)


def s_inspect(t, u, b):
    k = shot(t, b, [.2, .45, .62, .78])
    if k == 0:   # идут по саду, говорят тихо, в стороне от детей
        Cm = F.CamM(540, 980, 1400, 1.25, ox=-2, oz=-6)
        o = manga(E.bg_estate(Cm, DAY, seed=27, path_on=False, mz=16))
        o += kid(Cm, "Эмма", -2.6, 3.4, "three", "задумчивость", pose=dict(ph=1.0)) + kid(Cm, "Норман", -1.7, 3.7, "three", "спокойствие", pose=dict(ph=2.6))
        o += kid(Cm, "Дон", 4.0, 9.0, "front", "радость", pose=dict(ph=.5, run=True)) + kid(Cm, "Фил", 5.2, 10.0, "three", "радость", pose=dict(ph=2, run=True), flip=True)
        return fin2(o + light(200, 300, 800, .3))
    if k == 1:   # решётка окна крупно (снаружи дома)
        Cm = F.CamM(540, 960, 1500, 1.85, oz=-1.4)
        o = manga('<rect x="-300" y="-400" width="1680" height="2800" fill="#d8ccb2"/>' + W.window_front(Cm, -.55, .55, 1.3, 2.4, 1.0, {"shutter": "#8aa09a"}, shutters=False) + bars(Cm, 0, .97))
        return fin2(o + light(700, 500, 600, .3))
    if k == 2:   # винты решётки: головки снаружи, изнутри не добраться
        o = '<rect width="1080" height="1920" fill="#cfc4ad"/>'
        o += '<rect x="140" y="560" width="800" height="120" fill="#555"/><rect x="420" y="300" width="120" height="1300" fill="#555"/>'
        for x, y in ((280, 620), (800, 620), (480, 1000)):
            o += f'<circle cx="{x}" cy="{y}" r="46" fill="#888" stroke="#111" stroke-width="7"/><path d="M{x - 30} {y} L{x + 30} {y}" stroke="#111" stroke-width="10"/>'
        o = manga(o)
        o += f'<g transform="translate(540 1250)"><rect x="-300" y="-70" width="600" height="120" rx="20" fill="#fffaf0" stroke="#222" stroke-width="5"/><text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#222">ВИНТЫ СНАРУЖИ</text></g>'
        return fin2(o)
    if k == 3:   # дом снаружи: красивый, но со всех сторон граница
        Cm = F.CamM(540, 1000, 1300, 3.5, oz=-14)
        return fin2(manga(E.bg_estate(Cm, DAY, seed=31, path_on=False, mz=10) + W.fence(Cm, DAY, 46, -30, 30)) + light(540, 300, 800, .3))
    # воспоминание: малыш заблудился, Мама находит его почти сразу (сепия)
    Cm = F.CamM(540, 960, 1400, 1.3, oz=0)
    o = forest_loc(Cm, DAY) + kid(Cm, "Изабелла", .3, 4.2, "three", "радость", pose=dict(stand=True, arms=[(60, 30), None]), flip=True)
    o += kid(Cm, "Фил", -.6, 4.0, "front", "грусть", pose=dict(stand=True))
    o = f'<g filter="url(#sep)">{o}</g><rect width="1080" height="1920" fill="#5a3e1e" opacity=".12"/>'
    o += f'<g transform="translate(540 230)"><rect x="-230" y="-50" width="460" height="86" rx="43" fill="#fffaf0" opacity=".9"/><text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#5a3e1e">ВОСПОМИНАНИЕ</text></g>'
    sep = '<filter id="sep"><feColorMatrix type="matrix" values=".39 .77 .19 0 0  .35 .69 .17 0 0  .27 .53 .13 0 0  0 0 0 1 0"/></filter>'
    return doc(o, E.paper() + MANGA_DEFS + sep)


def ground_drawing(o_lines):
    """Палкой на земле: светлая утоптанная земля, линии рисунка."""
    o = '<rect width="1080" height="1920" fill="#a89a80"/>'
    r = random.Random(3)
    for _ in range(260):
        o += f'<circle cx="{r.uniform(0, 1080):.0f}" cy="{r.uniform(0, 1920):.0f}" r="{r.uniform(2, 7):.1f}" fill="#7e705a" opacity=".5"/>'
    return manga(o + o_lines, .3, .3)


def s_system(t, u, b):
    k = shot(t, b, [.25, .55])
    if k == 0:   # стоят друг против друга
        Cm = F.CamM(540, 960, 1400, 1.2, ox=3, oz=-2)
        o = F.blur(manga(E.bg_estate(Cm, DAY, seed=27, path_on=False, mz=20)), 4)
        o += mid("Эмма", 300, 2000, 3.4, "three", "задумчивость") + mid("Норман", 790, 2000, 3.3, "three", "спокойствие", flip=True)
        return fin2(o)
    if k == 1:   # три проводов: листки календаря без дат, на каждом силуэт ребёнка у ворот
        o = manga('<rect width="1080" height="1920" fill="#d9d0bf"/>')
        for j in range(3):
            x = 220 + j * 320; y = 900 + (j % 2) * 60
            o += (f'<g transform="translate({x} {y}) rotate({-5 + 5 * j})"><rect x="-130" y="-170" width="260" height="340" fill="#fdfcf8" stroke="#222" stroke-width="5"/>'
                  f'<rect x="-130" y="-170" width="260" height="60" fill="#333"/><path d="M-60 120 L-60 -20 Q0 -80 60 -20 L60 120" fill="none" stroke="#222" stroke-width="6"/>'
                  f'<circle cx="0" cy="40" r="18" fill="#444"/><rect x="-12" y="58" width="24" height="50" fill="#444"/></g>')
        return fin2(o)
    lines = '<path d="M120 960 L960 960" stroke="#3a3020" stroke-width="10" stroke-linecap="round"/>'   # Норман чертит линию времени
    for j, x in enumerate((220, 470, 720)):
        lines += f'<path d="M{x} 900 L{x} 1020" stroke="#3a3020" stroke-width="10"/><path d="M{x + 30} 860 q110 -60 220 0" stroke="#3a3020" stroke-width="6" fill="none" stroke-dasharray="14 12"/>'
    lines += f'<text x="590" y="820" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="54" fill="#3a3020">≈ 2 мес.</text>'
    o = ground_drawing(lines) + f'<path d="M840 1500 L960 1030" stroke="#5a4028" stroke-width="22" stroke-linecap="round"/>'
    o += mid("Норман", 820, 2080, 3.0, "three", "задумчивость", flip=True, arms=[None, (110, 20)])
    return fin2(o)


def s_exits(t, u, b):
    k = shot(t, b, [.45, .7, .85])
    if k == 0:   # карта на земле: дом, лес, ворота; два выхода подсвечены
        l = since(t, b, 0)
        mp = ('<rect x="380" y="1060" width="320" height="170" fill="none" stroke="#3a3020" stroke-width="10"/><path d="M380 1060 L540 960 L700 1060" fill="none" stroke="#3a3020" stroke-width="10"/>'
              '<path d="M160 900 Q540 380 920 900 Q980 1400 540 1620 Q100 1400 160 900 Z" fill="none" stroke="#3a3020" stroke-width="9" stroke-dasharray="20 14"/>')
        for x, y in ((250, 700), (330, 560), (760, 560), (840, 700), (200, 1100), (880, 1100)):
            mp += f'<path d="M{x} {y} l-30 50 l60 0 Z M{x + 40} {y + 20} l-26 44 l52 0 Z" fill="none" stroke="#3a3020" stroke-width="7"/>'
        mp += '<path d="M480 1620 L600 1620" stroke="#3a3020" stroke-width="16"/>'
        mp += (f'<text x="540" y="1300" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#3a3020">ДОМ</text>'
               f'<text x="540" y="560" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#3a3020">ЛЕС</text>'
               f'<text x="340" y="1640" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="44" fill="#3a3020">ВОРОТА</text>')
        o = ground_drawing(mp)
        o += '<circle cx="540" cy="1620" r="110" fill="none" stroke="#e0a020" stroke-width="12"/><circle cx="540" cy="640" r="150" fill="none" stroke="#e0a020" stroke-width="12"/>'
        o += '<text x="700" y="1580" font-family="{F}" font-weight="900" font-size="80" fill="#e0a020">1</text><text x="720" y="600" font-family="{F}" font-weight="900" font-size="80" fill="#e0a020">2</text>'.replace("{F}", FONT)
        return fin2(o)
    if k == 1:   # ворота ночью: фонарь, грузовик, слишком опасно
        Cm = F.CamM(540, 1040, 1400, 1.6, oz=1.0)
        return fin2(manga(E.bg_gate(Cm, 0.0, night=True, truck_on=True, lamp=.8), .45, .6), dark=True)
    Cm = F.CamM(540, 1000, 1400, 1.2, oz=-1)   # лес; Норман показывает на него
    o = manga(forest_loc(Cm, DAY))
    o += kid(Cm, "Норман", .9, 2.6, "back", "спокойствие", pose=dict(stand=True, arms=[None, (150, 10)])) + kid(Cm, "Эмма", -.5, 2.4, "back", "спокойствие", pose=dict(stand=True))
    return fin2(o + light(540, 400, 900, .3))


def s_when(t, u, b):
    k = shot(t, b, [.3, .62, .85])
    if k == 1:   # экран пополам: слева ночь (ворота, маски), справа день (дети играют)
        Cm = F.CamM(540, 1040, 1400, 1.6, oz=1.0)
        left = manga(E.bg_gate(Cm, 0.0, night=True, truck_on=True, lamp=.8), .45, .6) + monster(560, 1500, 700, eye=.8)
        Cm2 = F.CamM(540, 1000, 1400, 1.25, ox=9, oz=-.5)
        right = manga(forest_loc(Cm2, DAY)) + kid(Cm2, "Дон", 8.5, 4.4, "side", "радость", pose=dict(ph=1, run=True)) + kid(Cm2, "Джильда", 9.8, 4.8, "side", "радость", pose=dict(ph=3, run=True))
        o = (f'<clipPath id="cl"><rect x="0" y="0" width="540" height="1920"/></clipPath><clipPath id="cr"><rect x="540" y="0" width="540" height="1920"/></clipPath>'
             f'<g clip-path="url(#cl)"><g transform="translate(-270 0)">{left}</g></g><g clip-path="url(#cr)"><g transform="translate(270 0)">{right}</g></g>'
             '<path d="M540 0 L540 1920" stroke="#111" stroke-width="12"/>')
        for x, s_ in ((270, "НОЧЬ"), (810, "ДЕНЬ")):
            o += f'<g transform="translate({x} 260)"><rect x="-120" y="-50" width="240" height="86" rx="43" fill="#fffaf0" stroke="#222" stroke-width="5"/><text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="46" fill="#222">{s_}</text></g>'
        return fin2(o)
    Cm = F.CamM(540, 960, 1400, 1.2, ox=3, oz=-2)   # разговор: Эмма смотрит на Нормана, он выбирает день, она кивает
    o = F.blur(manga(E.bg_estate(Cm, DAY, seed=27, path_on=False, mz=20)), 4)
    emo_e = "задумчивость" if k == 0 else "радость"
    o += mid("Эмма", 300, 2000, 3.4, "three", emo_e) + mid("Норман", 790, 2000, 3.3, "three", "спокойствие" if k < 2 else "радость", flip=True, arms=[None, (100, 30)] if k == 2 else None)
    return fin2(o)


def s_forest(t, u, b):
    k = shot(t, b, [.5])
    if k == 0:   # уходят от дома по поляне к лесу, камера сзади
        Cm = F.CamM(540, 1000, 1400, 1.3, oz=-12)
        o = manga(forest_loc(Cm, DAY, depth=30))
        o += kid(Cm, "Эмма", -.5, -8.6, "back", "спокойствие", pose=dict(ph=1.0)) + kid(Cm, "Норман", .4, -8.4, "back", "спокойствие", pose=dict(ph=2.5))
        return fin2(o + light(540, 300, 900, .3))
    Cm = F.CamM(540, 1000, 1400, 1.2, oz=14)   # чаща темнеет и густеет
    o = manga(forest_loc(Cm, DAY, depth=22), .6, .7) + '<rect width="1080" height="1920" fill="#000" opacity=".25"/>'
    o += kid(Cm, "Эмма", -.4, 17.0, "back", "спокойствие", pose=dict(ph=1.0)) + kid(Cm, "Норман", .4, 17.2, "back", "спокойствие", pose=dict(ph=2.5))
    return fin2(o, dark=True)


def giant_wall(Cm, Z, H=20.0):
    """Стена 20 м: серые бетонные плиты со швами и потёками, верх уходит за кадр."""
    def P(X, Y):
        p = Cm.p(X, Y, Z); return f"{p[0]:.0f},{p[1]:.0f}"
    o = f'<polygon points="{P(-80, 0)} {P(80, 0)} {P(80, H)} {P(-80, H)}" fill="#a9a59c"/>'
    for X in range(-80, 81, 4):
        o += W.line(Cm, (X, 0, Z - .01), (X, H, Z - .01), "#5e5a52", 3)
        o += f'<polygon points="{P(X + .6, H)} {P(X + 1.1, H)} {P(X + 1.0, H * .55)} {P(X + .8, H * .4)}" fill="#7a766c" opacity=".45"/>'
    for Y in range(0, int(H) + 1, 3):
        o += W.line(Cm, (-80, Y, Z - .01), (80, Y, Z - .01), "#5e5a52", 3)
    return o


def s_wall(t, u, b):
    k = shot(t, b, [.3, .62])
    Zw = 8.0
    if k == 0:   # край леса: дети останавливаются, впереди просвет
        Cm = F.CamM(540, 1000, 1400, 1.2, oz=30)
        o = manga(forest_loc(Cm, DAY, depth=7) + giant_wall(Cm, 30 + Zw))
        o += kid(Cm, "Эмма", -.4, 33, "back", "удивление", pose=dict(stand=True)) + kid(Cm, "Норман", .4, 33.2, "back", "удивление", pose=dict(stand=True))
        return fin2(o)
    if k == 1:   # камера поднимается: стена поперёк пути, дети крошечные
        l = since(t, b, .3); m = ss(l / 3)
        Cm = F.CamM(540, 1500 - 700 * m, 1100, 1.0 + 3 * m, oz=26)
        o = manga(W.sky(DAY, Cm.vy, 5) + W.ground(Cm, DAY, Cm.vy, 6, tufts=80) + giant_wall(Cm, 26 + Zw) + W.forest_band(Cm, DAY, 26 + 1.5, 9, 7, x0=-30, x1=-3, step=2) + W.forest_band(Cm, DAY, 26 + 1.5, 9, 8, x0=3, x1=30, step=2))
        o += kid(Cm, "Эмма", -.3, 26 + 4, "back", "удивление", pose=dict(stand=True)) + kid(Cm, "Норман", .3, 26 + 4.2, "back", "удивление", pose=dict(stand=True))
        return fin2(o)
    l = since(t, b, .62)   # со спины смотрят вверх, держим кадр; «Продолжение следует…»
    Cm = F.CamM(540, 1350, 1100, 1.0, oz=26)
    o = manga(W.sky(DAY, Cm.vy, 5) + W.ground(Cm, DAY, Cm.vy, 6, tufts=80) + giant_wall(Cm, 26 + Zw))
    o += mid("Эмма", 380, 2150, 3.2, "back", "удивление") + mid("Норман", 700, 2150, 3.1, "back", "удивление")
    a = ss((t - (b[2] - 2.0)) / .5)
    o += f'<g opacity="{a:.2f}"><text x="540" y="380" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="64" fill="#111" stroke="#fff" stroke-width="10" paint-order="stroke">ПРОДОЛЖЕНИЕ СЛЕДУЕТ…</text></g>'
    return fin2(o)


def s_talk(t, u, b):
    """Разговор: двое средним планом на размытом фоне места; говорящий чуть ближе и покачивает головой."""
    bg = b[3]["bg"]; who = b[3]["who"]
    cur = next((c[2] for c in b[4] if c[0] <= t < c[1]), b[4][-1][2])
    spk = cur.split(": ", 1)[0] if ": " in cur else ""
    spk = "Изабелла" if spk == "Мама" else spk
    if bg == "bedroom":
        Cm = F.CamM(540, 880, 1450, 1.45, ox=0, oz=.6); back = bedroom(Cm, 11.0)
    elif bg == "dining":
        Cm = F.CamM(540, 760, 1500, 1.7, oz=-.4); back = wood_room(Cm, 1.0) + dining_table(Cm, 4.6) + hanging_lamps(Cm)
    elif bg == "class":
        Cm = F.CamM(540, 900, 1650, 1.05, oz=-.1); back = E.bg_class(Cm, from_board=True)
    elif bg == "forest":
        Cm = F.CamM(540, 1000, 1400, 1.2, oz=-1); back = forest_loc(Cm, DAY)
    else:
        Cm = F.CamM(540, 960, 1400, 1.2, ox=3, oz=-2); back = E.bg_estate(Cm, DAY, seed=27, path_on=False, mz=20)
    o = F.blur(back, 6)
    if len(who) == 1:
        if spk == "Дети":   # дети хором: ряд малышей
            for i, (n, x) in enumerate((("Дон", 200), ("Джильда", 420), ("Фил", 640), ("Конни", 860))):
                o += mid(n, x, 1160, 1.7, "three", "радость", flip=i % 2 == 1, rot=3 * math.sin(t * 9 + i))
        else:
            o += mid(who[0], 540, 1900, 3.3, "three", "радость", rot=2.5 * math.sin(t * 8))
        return fin2(o + light(540, 500, 800, .25))
    ex = b[3].get("extra")
    if spk and spk not in who and spk != "Дети":   # реплика героя, которого нет в паре (Фил, Дон): он входит в кадр по центру сзади
        o += mid(spk, 545, 1700, 2.6, "three", "радость", rot=3 * math.sin(t * 9))
    elif ex:
        o += mid(ex, 545, 1700, 2.6, "three", "спокойствие")
    for n, x, fl in ((who[0], 310, False), (who[1], 780, True)):
        on = n == spk
        o += mid(n, x + (20 if on and not fl else -20 if on else 0), 1880 if on else 1900, 3.45 if on else 3.3, "three",
                 "задумчивость" if not on else "спокойствие", flip=fl, rot=(3 * math.sin(t * 9) if on else 0))
    return fin2(o + light(540, 500, 800, .25))


SC = {"cold": s_cold, "cage": s_cage, "normal": s_normal, "breakfast": s_breakfast, "tests": s_tests, "inspect": s_inspect,
      "system": s_system, "exits": s_exits, "when": s_when, "forest": s_forest, "wall": s_wall}
for _b in BEATS:
    if _b[0].startswith("t_"):
        SC[_b[0]] = s_talk


def frame(t):
    return assemble(t, TL, SC)


if __name__ == "__main__":
    out = os.path.join(HERE, "video", "neverland-2.mp4")
    main(__file__, TL, TOTAL, frame, out, os.path.join(HERE, "vframes2"))
    if not any(a in sys.argv for a in ("--seg", "--tl", "--frames")):   # вступление: записанный голос серии 1 + шаги, дальше пока тишина
        sys.path.insert(0, os.path.join(HERE, "..", "bunker")); from p_audio import build_sfx
        ev = [(.2 + .85 * i, "step_giant", .3 + .06 * i) for i in range(3)]
        tw, trun = COLD["И о том,"][0], COLD["Дети бегут назад,"][0]
        ev += [(tw + .85 * i, "step_giant", .5 - .1 * i) for i in range(3)]
        ev += [(trun + .28 * i, "step_run", .07) for i in range(int((COLD["Это *ферма*."][0] - trun) / .28))]
        fx = os.path.join(HERE, "video", "_sfx2.wav"); build_sfx(fx, TOTAL, ev); tmp = out.replace(".mp4", "_s.mp4")
        vo = os.path.join(HERE, "video", "voice-1.mp3"); d = int(LEAD * 1000)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-i", fx, "-ss", str(V1_A), "-t", str(V1_B - V1_A), "-i", vo, "-filter_complex",
                        f"[2:a]adelay={d}|{d},volume=1.0[v];[1:a]volume=.8[s];[s][v]amix=inputs=2:duration=first:normalize=0[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, out); os.remove(fx); print("звук добавлен")
