#!/usr/bin/env python3
"""Бункер, часть 3: ядро (сценарий, тайминг, оверлеи). Сцены в p3_scenes.py, сборка в p3.py.
«Бункер, день 540: еды на 71 день».

python3 p4.py --frames 2,10.5      -> кадры в illus_out/p4_*.png (проверка)
python3 p4.py --seg 0,40 out.mp4   -> кусок видео без звука (для параллельного рендера)
python3 p4.py                      -> video/bunker-P4-youtube-1440p.mp4 и -tiktok-1080p.mp4
Пока нет video/voice-P4.mp3, тайминг считается по слогам (темп голоса части 2); когда голос есть,
фразы раскладываются по звучащим кускам записи (как в a_text.py), и каждая картинка встаёт под свои слова.
"""
import math, os, sys, json, subprocess, random
import illus as I, char as C
C.TIRED = True  # полтора года под землёй
import a_illus as AI

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, SCALE = 30, 4 / 3
M = AI.M
FONT = AI.FONT
OUT = os.path.join(HERE, "video", "bunker-P3.mp4")
VOICE = os.path.join(HERE, "video", "voice-P3.mp3")
esc, pop, ss = AI.esc, AI.pop, AI.ss
PILL, CARD = AI.pill, AI.card
K = "#14110f"

# ---------- сценарий: (сцена, речь кусками через " / ", *красное*, опции) ----------
BEATS = [
    ("hook", "Прошло / пятьсот сорок дней. / Еды осталось / на *семьдесят один*.", dict(hud="ДЕНЬ 540", tag=("4. ЕДА", "r"), hold=0.3)),
    ("knock", "Соседей ты / не пустил. / Они стучали / ещё три дня. / Потом / стук *прекратился*.", dict(hud="ДЕНЬ 365", tag=("ЛЮК ЗАКРЫТ", "y"), hold=0.4)),
    ("six", "В бункере шестеро: / семья / и Макс.", dict(hud="ДЕНЬ 540")),
    ("count", "Одиннадцать тысяч порций. / Шестеро, / три раза в день, / восемнадцать порций. / Девять тысяч семьсот двадцать / уже съедено. / Осталось / *тысяча двести восемьдесят*.", dict(hud="ДЕНЬ 540", tag=("4. ЕДА", "r"))),
    ("three", "Помнишь / правило трёх? / Без воды три дня, / без еды *три недели*. / Воду даёт скважина. / Еда *кончается*.", dict(hud="ДЕНЬ 540", tag=("ПРОВЕРКА", "y"))),
    ("air", "Первые недели / все спорили. / Потом разобрались: / воздух крутят руками, / по очереди. / Ты, Макс / и дед. / У фильтра / ты иногда думаешь / о тех, кому махал / через *забор*.", dict(hud="ДЕНЬ 540", tag=("ВОЗДУХ", "y"))),
    ("toilet", "Туалет сухой, / с опилками. / Бак стоков / под полом, / труба выведена *наружу*.", dict(hud="ДЕНЬ 540", tag=("ВЫ СПРАШИВАЛИ", "y"))),
    ("theft", "На сто третий день / пропала коробка тушёнки, / *двенадцать банок*. / Никто / не признался. / Теперь еда / под замком, / а ключ *у тебя*.", dict(hud="ДЕНЬ 103", tag=("4. ЕДА", "r"))),
    ("max", "На двести двадцатый день / Макс в первый раз / предложил *выйти*. / Ты сказал: / рано. / Он больше / не спрашивал.", dict(hud="ДЕНЬ 220")),
    ("kids", "Дети перестали / спрашивать / про *солнце*. / Это случилось / на триста пятый день.", dict(hud="ДЕНЬ 305")),
    ("fuel", "Хуже с генератором. / В баке было / семь тысяч двести шестьдесят литров, / он съедает / двенадцать в сутки. / Пятьсот сорок на двенадцать: / шесть тысяч четыреста восемьдесят. / Осталось / *семьсот восемьдесят литров*. / Это шестьдесят пять дней, / а потом / ни света, / ни *вентиляции*.", dict(hud="ДЕНЬ 540", tag=("СВЕТ", "y"))),
    ("gen", "И генератор / начал *стучать*. / Масло для замены / кончилось / ещё весной.", dict(hud="ДЕНЬ 540", tag=("СВЕТ", "y"))),
    ("radio", "Каждый вечер / ты включаешь рацию. / Полтора года / в ответ / одно *шипение*.", dict(hud="ДЕНЬ 540", tag=("НОЧЬ", "y"))),
    ("decide", "И ты считаешь / по-другому. / Выходить надо, / пока есть свет / и еда на дорогу. / Без света / и на пустой желудок / наружу *не выйдешь*.", dict(hud="ДЕНЬ 540")),
    ("ladder", "Утром / ты собираешь рюкзак. / Пятеро стоят / у лестницы / и *молчат*.", dict(hud="ДЕНЬ 540", tag=("УТРО", "y"))),
    ("wheel", "Ты поднимаешься / и кладёшь руки / на штурвал. / Три оборота. / Лязг *запоров*.", dict(hud="ДЕНЬ 540", hold=0.3)),
    ("light", "Свет бьёт в глаза. / Но это / *не солнце*. / Над тобой серое небо / без единого просвета.", dict(hud="ДЕНЬ 540", hold=0.4)),
    ("end", "Выходить? / Да или нет.", dict(hud="ДЕНЬ 540", hold=3.0)),
]

# ---------- тайминг ----------
VOW = "аеёиоуыэюя"


def syl(c):
    n = 0.0
    for w in c.replace("—", " ").replace("«", "").replace("»", "").split():
        n += max(1, sum(ch in VOW for ch in w.lower())) + 0.35
    return n


def gap_after(c):
    c = c.replace("*", "").rstrip("»").strip()
    if c.endswith((".", "?", "!")):
        return 0.48
    if c.endswith((",", ":")):
        return 0.22
    return 0.05


RATE = 0.181  # секунд на слог в звучащей речи (замер по голосу части 2)


def voiced_intervals(audio):
    import re
    T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], capture_output=True, text=True).stdout)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    st_ = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en_ = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    voiced, cur = [], 0.0
    for a, b in zip(st_, en_ + [T] * (len(st_) - len(en_))):
        if a > cur + 0.02:
            voiced.append((cur, a))
        cur = max(cur, b)
    if cur < T - 0.02:
        voiced.append((cur, T))
    if len(voiced) < 8:  # под голосом музыка: ищем речь по энергии в полосе голоса 300-3400 Гц с порогом по распределению
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-af", "highpass=f=300,lowpass=f=3400", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768; w = 320; n = len(x) // w
        e = np.convolve(20 * np.log10(np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9), np.ones(5) / 5, "same")
        th = np.percentile(e, 25) + 4; v = e > th; segs = []; i = 0
        while i < n:
            if v[i]:
                j = i
                while j < n and v[j]:
                    j += 1
                segs.append([i * 0.02, j * 0.02]); i = j
            else:
                i += 1
        voiced = []
        for a_, b_ in segs:
            if voiced and a_ - voiced[-1][1] < 0.18:
                voiced[-1][1] = b_
            else:
                voiced.append([a_, b_])
        voiced = [tuple(s_) for s_ in voiced if s_[1] - s_[0] > 0.12]
    return T, voiced


def build_tl():
    chunks = [(bi, p_.strip()) for bi, (n, text, o) in enumerate(BEATS) for p_ in text.split("/")]
    if not os.path.exists(VOICE):
        starts, t = [], 0.4
        for k, (bi, c) in enumerate(chunks):
            starts.append(t); t += RATE * syl(c) + gap_after(c)
            if k + 1 == len(chunks) or chunks[k + 1][0] != bi:
                t += BEATS[bi][2].get("hold", 0.2)
        end_all = t + 0.5
    else:
        T, voiced = voiced_intervals(VOICE)
        phrases, cur = [], []
        for k, (bi, c) in enumerate(chunks):
            cur.append(k)
            if c.replace("*", "").rstrip("»").endswith((".", "?", "!", ":")):
                phrases.append(cur); cur = []
        if cur:
            phrases.append(cur)
        W = [sum(syl(chunks[k][1]) for k in ph) for ph in phrases]
        rate = sum(b - a for a, b in voiced) / sum(W)
        n, m = len(voiced), len(phrases); INF = 1e18
        dp = [[INF] * (n + 1) for _ in range(m + 1)]; bk = [[None] * (n + 1) for _ in range(m + 1)]; dp[0][0] = 0.0
        for j_ in range(m):
            for st in range(n):
                if dp[j_][st] >= INF:
                    continue
                for g in range(1, 5):
                    if j_ + g > m:
                        break
                    wsum = sum(W[j_:j_ + g])
                    for e in range(st + 1, min(n, st + 6) + 1):
                        dur = voiced[e - 1][1] - voiced[st][0]
                        c_ = dp[j_][st] + (dur - rate * wsum) ** 2 + 2.5 * (g - 1)
                        if c_ < dp[j_ + g][e]:
                            dp[j_ + g][e], bk[j_ + g][e] = c_, (j_, st)
        groups, j_, e = [], m, n
        while j_ > 0:
            pj, st = bk[j_][e]; groups.append((pj, j_, voiced[st][0], voiced[e - 1][1])); j_, e = pj, st
        groups.reverse()
        starts = [0.0] * len(chunks)
        for pj, j2, a, b in groups:
            ks = [k for ph in phrases[pj:j2] for k in ph]; ws = [syl(chunks[k][1]) for k in ks]; acc = 0.0
            for k, w in zip(ks, ws):
                starts[k] = a + (b - a) * acc / sum(ws); acc += w
        vst = [a for a, b in voiced]
        for k in range(1, len(chunks)):
            if chunks[k - 1][1].replace("*", "").rstrip("»").endswith((".", "?", ":", "!")):
                near = min(vst, key=lambda a: abs(a - starts[k]))
                if abs(near - starts[k]) < 1.0 and near > starts[k - 1] + 0.3:
                    starts[k] = near
        for k in range(1, len(chunks)):
            starts[k] = max(starts[k], starts[k - 1] + 0.25)
        starts = [max(0.0, x - 0.05) for x in starts]
        end_all = T + BEATS[-1][2].get("hold", 2.5)
    flat = [[bi, s_, c] for (bi, c), s_ in zip(chunks, starts)]
    tl = []
    for k, (bi, t0, c) in enumerate(flat):
        flat[k] = [bi, t0, flat[k + 1][1] if k + 1 < len(flat) else end_all, c]
    for bi, (name, text, opt) in enumerate(BEATS):
        cs = [[t0, t1, c] for b_, t0, t1, c in flat if b_ == bi]
        tl.append((name, cs[0][0], cs[-1][1], opt, cs))
    tl = [(n, (0.0 if k == 0 else a), b, o, c) for k, (n, a, b, o, c) in enumerate(tl)]
    return tl, end_all


TL, TOTAL = build_tl()
KW = [c0 for b in TL for (c0, c1, p) in b[4] if "*" in p]
BEAT = {b[0]: b for b in TL}


def beat_at(t):
    for b in TL:
        if t < b[2]:
            return b
    return TL[-1]


def chunk_i(t, b):
    k = 0
    for i, (c0, c1, p) in enumerate(b[4]):
        if t >= c0:
            k = i
    return k


def u_of(t, b):
    return max(0.0, min(1.0, (t - b[1]) / max(0.01, b[2] - b[1])))


def look(px, py, pz, tx, ty, tz, f=760, vx=540, vy=960):
    dx, dy, fw = tx - px, ty - py, pz - tz
    yaw = math.atan2(dx, fw); fw2 = math.hypot(dx, fw); pitch = math.atan2(dy, fw2)
    return I.Cam(px, py, pz, yaw, pitch, f, vx, vy)


def hand(c, t, a=1.0):
    """Ручная камера: мелкое дыхание кадра."""
    c.vx += a * (5 * math.sin(t * 1.3) + 2.5 * math.sin(t * 3.1 + 1)); c.vy += a * (4 * math.sin(t * 1.1 + 2) + 2 * math.sin(t * 2.7)); return c


def lerp(a, b, w):
    return a + (b - a) * w


OUTKW = dict(sky="#3a322e", vignette=0.62, grain=0)


# ---------- оверлеи ----------
def caption(t):
    for b in TL:
        for c0, c1, p in b[4]:
            if c0 <= t < c1:
                sc, op = pop(t, c0, 0.12)
                out = []
                for w in p.split(" "):
                    out.append(f'<tspan fill="{"#ff3b30" if "*" in w else "#ffffff"}">{esc(w.replace("*", ""))}</tspan>')
                tw = len(p.replace("*", "")) * 86 * 0.62
                sc *= min(1.0, 980 / max(1, tw))
                yy = {"end": 1250, "count": 1560, "toilet": 1620, "kids": 1560, "fuel": 1560, "wheel": 1560}.get(b[0], 1340)
                return (f'<g transform="translate(540 {yy}) scale({sc:.3f})"><text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="86" '
                        f'stroke="#0d0b0a" stroke-width="14" stroke-linejoin="round" paint-order="stroke">{" ".join(out)}</text></g>')
    return ""


def hud(t, b):
    o = b[3]; s = ""
    if o.get("hud"):
        txt = o["hud"]; w = len(txt) * 15 + 40
        s += (f'<g transform="translate(40 60)"><rect width="{w}" height="46" rx="10" fill="#0e0f14" opacity=".72" stroke="#3a3c46" stroke-width="2"/>'
              f'<text x="{w / 2}" y="31" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#c8ccd8">{esc(txt)}</text></g>')
        if o.get("tag"):
            tag, kind = o["tag"]; tw = len(tag) * 17 + 36
            fill = {"r": "#d8362b", "y": "#f2c94c"}[kind]; fg = {"r": "#ffffff", "y": "#1d1a17"}[kind]
            s += (f'<g transform="translate({40 + w + 14} 60)"><rect width="{tw}" height="46" rx="10" fill="{fill}" stroke="#14110f" stroke-width="3"/>'
                  f'<text x="{tw / 2}" y="32" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="26" fill="{fg}">{esc(tag)}</text></g>')
    if o.get("timer"):  # сколько он снаружи: минуты бегут быстрее, чем секунды ролика
        a, z = o["timer"]; mins = a + (z - a) * u_of(t, b); mm = int(mins); sec = int((mins - mm) * 60)
        col = "#f2c94c" if mins < 15 else "#ff3b30"
        s += (f'<g transform="translate(1040 60)"><rect x="-196" width="196" height="46" rx="10" fill="#0e0f14" opacity=".8" stroke="{col}" stroke-width="3"/>'
              f'<circle cx="-168" cy="23" r="12" fill="none" stroke="{col}" stroke-width="3"/><line x1="-168" y1="23" x2="-168" y2="15" stroke="{col}" stroke-width="3"/>'
              f'<text x="-90" y="33" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="28" fill="{col}">{mm:02d}:{sec:02d}</text></g>')
    return s


def punch(t):
    v = 0.0
    for k in KW:
        d = t - k
        if 0 <= d < 0.5:
            v = max(v, math.sin(min(1, d / 0.16) * math.pi / 2) * (1 - max(0, d - 0.16) / 0.34))
    return v


def wrap(inner, t, roll=0.0, zoom=1.0, over="", dx=0.0, dy=0.0):
    z = zoom * (1 + 0.05 * punch(t)); sc = z * (1 + abs(roll) * 0.035)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><rect width="1080" height="1920" fill="#0b0b0e"/>'
            f'<g transform="translate({540 + dx:.1f} {960 + dy:.1f}) rotate({roll:.2f}) scale({sc:.4f}) translate(-540 -960)">{inner}</g>{over}</svg>')


def inner_svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{defs}</defs>{body}</svg>'


