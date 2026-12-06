#!/usr/bin/env python3
"""Звуки для частей 3-4: синтез в numpy, без чужих сэмплов. Немного и только на важных движениях,
плюс тихий фон (ветер снаружи, гул внутри), чтобы тишина не звенела.
events: список (время, вид, громкость, длительность)."""
import math, wave
import numpy as np

SR = 48000


def build_sfx(path, total, events, sr=SR):
    n = int((total + 0.5) * sr); out = np.zeros(n); rng = np.random.default_rng(1)

    def add(t0, x, g=1.0):
        i = int(max(0, t0) * sr)
        if i >= n:
            return
        x = x[: n - i]; out[i:i + len(x)] += g * x

    def env(d, a=0.005, k=8.0):
        t = np.arange(int(d * sr)) / sr
        return t, np.minimum(1, t / a) * np.exp(-k * t)

    def lp(x, k=12):
        return np.convolve(x, np.ones(k) / k, mode="same")

    def fade(x, a=0.3, b=0.5):
        t = np.arange(len(x)) / sr; d = len(x) / sr
        return x * np.clip(np.minimum(t / a, (d - t) / b), 0, 1)

    def wind(d):
        x = rng.normal(size=int(d * sr)); x = lp(x, 60) - lp(x, 400) * 0.6
        t = np.arange(len(x)) / sr
        g = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t + 1) * np.sin(2 * np.pi * 0.07 * t)
        return fade(x * g * 3.0, 0.6, 0.6)

    def hum(d, f0=50):
        t = np.arange(int(d * sr)) / sr
        x = 0.6 * np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(2 * np.pi * 2 * f0 * t) + 0.12 * lp(rng.normal(size=len(t)), 30)
        return fade(x, 0.4, 0.5)

    def hiss(d):
        x = rng.normal(size=int(d * sr)); x = x - lp(x, 6)
        t = np.arange(len(x)) / sr
        return fade(x * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t)) * 0.5, 0.2, 0.3)

    def thud():
        t, e = env(0.6, 0.002, 9)
        x = 0.9 * np.sin(2 * np.pi * 58 * t) + 0.25 * np.sin(2 * np.pi * 116 * t) + 0.18 * np.sin(2 * np.pi * 412 * t) * np.exp(-22 * t)
        return (x + 0.35 * lp(rng.normal(size=len(t)), 40) * np.exp(-40 * t)) * e

    def clank():
        t, e = env(1.2, 0.002, 4)
        x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-k * t) for f, a, k in ((523, .5, 5), (1187, .35, 7), (1840, .25, 9), (2550, .15, 12), (90, .6, 6)))
        return x * e + 0.3 * lp(rng.normal(size=len(t)), 6) * np.exp(-25 * t)

    def creak(d=0.8):
        t = np.arange(int(d * sr)) / sr; f = 180 + 120 * t / d + 15 * np.sin(2 * np.pi * 7 * t)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * 0.25 + 0.15 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / sr)
        return lp(x, 8) * np.sin(np.pi * t / d) ** 1.5

    def whoosh(d=0.32):
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t)); x = lp(x, 5) - lp(x, 60)
        return x * np.sin(np.pi * t / d) ** 2

    def boom(d=1.8):
        t, e = env(d, 0.004, 2.6)
        return (np.sin(2 * np.pi * (46 - 8 * t) * t) + 0.3 * lp(rng.normal(size=len(t)), 60)) * e

    def drip():
        t, e = env(0.18, 0.001, 30)
        return np.sin(2 * np.pi * (900 + 1400 * np.exp(-30 * t)) * t) * e

    def tick():
        t, e = env(0.05, 0.0005, 120)
        return np.sin(2 * np.pi * 3200 * t) * e

    def step_metal():
        t, e = env(0.25, 0.001, 20)
        return (0.5 * np.sin(2 * np.pi * 740 * t) + 0.3 * np.sin(2 * np.pi * 1310 * t) + 0.4 * lp(rng.normal(size=len(t)), 4)) * e

    def step_gravel():
        t, e = env(0.22, 0.004, 18)
        x = rng.normal(size=len(t)); return (lp(x, 3) - lp(x, 30)) * e * 1.2

    def drop_soft():  # вещь ложится на стол
        t, e = env(0.3, 0.002, 16)
        return (0.7 * np.sin(2 * np.pi * 120 * t) + 0.5 * lp(rng.normal(size=len(t)), 10)) * e

    def splash(d=1.2):
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t)); x = lp(x, 3) - lp(x, 20)
        return x * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 2.3 * t))) * np.sin(np.pi * t / d)

    def heart():
        t, e = env(0.35, 0.003, 12)
        x = np.sin(2 * np.pi * 52 * t) * e; t2, e2 = env(0.3, 0.003, 14)
        y = np.zeros(int(0.5 * sr)); y[:len(x)] += x; k = int(0.17 * sr); y[k:k + len(e2)] += 0.7 * np.sin(2 * np.pi * 48 * t2) * e2
        return y

    def knock_gen():  # стук мотора: глухо и металлически
        t, e = env(0.3, 0.001, 22)
        return (0.8 * np.sin(2 * np.pi * 70 * t) + 0.3 * np.sin(2 * np.pi * 380 * t) * np.exp(-30 * t) + 0.2 * lp(rng.normal(size=len(t)), 8)) * e

    def slosh():
        t = np.arange(int(0.7 * sr)) / sr; x = lp(rng.normal(size=len(t)), 25)
        return x * np.sin(np.pi * t / 0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * t)) * 3

    def crank(d):  # скрип ручного привода фильтра
        t = np.arange(int(d * sr)) / sr; ph = (t * 1.5) % 1
        x = np.sin(2 * np.pi * (300 + 200 * ph) * t) * np.exp(-6 * ph) * 0.3 + 0.1 * lp(rng.normal(size=len(t)), 10)
        return fade(x, 0.2, 0.3)

    def ping():
        t, e = env(0.35, 0.003, 14)
        return (0.6 * np.sin(2 * np.pi * 1318 * t) + 0.4 * np.sin(2 * np.pi * 1760 * t) * (t > 0.07)) * e

    def waves(d):  # прибой: волна накатывает и с шипением уходит, период ~6 с
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t))
        lo = lp(x, 90); hi = lp(x, 6) - lp(x, 40)
        ph = (t / 6.3 + 0.3 * np.sin(t * 0.21)) % 1
        sw = np.exp(-((ph - 0.25) / 0.12) ** 2); wash = np.exp(-((ph - 0.42) / 0.16) ** 2)
        return fade(lo * (0.5 + 1.6 * sw) * 2.2 + hi * wash * 0.9, 1.0, 1.0)

    def rumble(d):  # турбулентность: низкий гул, толчки, дребезг салона
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t))
        jolt = np.zeros(len(t)); k = 0
        while k < len(t):
            L = int(sr * rng.uniform(0.08, 0.25)); jolt[k:k + L] += rng.uniform(0.5, 1.0) * np.hanning(min(L, len(t) - k)); k += int(sr * rng.uniform(0.15, 0.5))
        low = lp(x, 400) * 6; rattle = (lp(x, 4) - lp(x, 12)) * (np.sin(2 * np.pi * 17 * t) > 0.6)
        return fade((low * (0.4 + jolt) + rattle * jolt * 0.5) * 1.5, 0.3, 0.3)

    def rush(d):  # падение: рёв встречного ветра нарастает и становится выше
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t))
        a = lp(x, 40) - lp(x, 300) * .5; b_ = lp(x, 8) - lp(x, 40)
        g = (t / d) ** 1.2
        return fade((a * (0.5 + g) * 2.5 + b_ * g * 2.0) * (0.85 + 0.15 * np.sin(2 * np.pi * 7 * t)), 0.2, 0.05)

    def bp(x, lo, hi):  # грубая полоса: разность двух сглаживаний
        return lp(x, max(1, int(sr / hi / 2))) - lp(x, max(2, int(sr / lo / 2)))

    def turb(d):  # турбулентность в салоне: рёв двигателей, провалы с глухим ударом, дребезг полок и пластика, скрип
        t = np.arange(int(d * sr)) / sr; x = rng.normal(size=len(t))
        roar = bp(x, 60, 900) * 2.2 + bp(rng.normal(size=len(t)), 900, 4000) * 0.35
        out_ = roar * (0.8 + 0.2 * np.sin(2 * np.pi * 0.4 * t))
        k = int(sr * 0.25)
        while k < len(t) - sr // 4:
            big = rng.random() < 0.35
            L = int(sr * (0.5 if big else 0.25)); tt = np.arange(L) / sr
            thump = np.sin(2 * np.pi * (55 - 25 * tt / tt[-1]) * tt) * np.exp(-tt * (6 if big else 12)) * (1.6 if big else 0.8)
            out_[k:k + L] += thump[: len(t) - k]
            out_[k:k + L] *= 1 + (0.6 if big else 0.3) * np.hanning(L)[: len(t) - k]
            for j in range(rng.integers(4, 10)):  # дребезг: короткие металлические щелчки полок
                q = k + int(sr * rng.uniform(0, 0.35))
                if q + 2000 < len(t):
                    tc = np.arange(1500) / sr; f = rng.uniform(1800, 4200)
                    out_[q:q + 1500] += rng.uniform(.15, .45) * np.sin(2 * np.pi * f * tc) * np.exp(-tc * 90) * (1 + rng.normal(size=1500) * .3)
            if rng.random() < 0.4:  # скрип пластика
                L2 = int(sr * rng.uniform(.15, .3)); tc = np.arange(L2) / sr; q = k + int(sr * .05)
                if q + L2 < len(t):
                    out_[q:q + L2] += 0.25 * np.sign(np.sin(2 * np.pi * (240 + 120 * np.sin(tc * 30)) * tc)) * np.hanning(L2) * lp(rng.normal(size=L2), 20) * 3
            k += int(sr * rng.uniform(0.35, 0.8))
        return fade(out_, 0.25, 0.3)

    def chime():  # сигнал «пристегните ремни»: дин-дон
        t = np.arange(int(1.4 * sr)) / sr
        a1 = np.sin(2 * np.pi * 784 * t) + .3 * np.sin(2 * np.pi * 1568 * t)
        a2 = np.sin(2 * np.pi * 622 * t) + .3 * np.sin(2 * np.pi * 1244 * t)
        e1 = np.minimum(1, t / .004) * np.exp(-t * 3.5); t2 = np.clip(t - .45, 0, None); e2 = (t > .45) * np.minimum(1, t2 / .004) * np.exp(-t2 * 3.0)
        return (a1 * e1 + a2 * e2) * 0.5

    def crash():  # удар о воду: обвал низа, скрежет и рвущийся металл, хлопок воды, падающие брызги, глухое эхо
        d = 3.2; t = np.arange(int(d * sr)) / sr; n_ = len(t); x = rng.normal(size=n_)
        f = 70 * np.exp(-t * 1.2) + 28
        low = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 1.6) * 2.2 + lp(x, 300) * 8 * np.exp(-t * 2.0)
        slam = (lp(x, 2) - lp(x, 30)) * np.exp(-t * 9) * 3.0 + bp(x, 200, 3000) * np.exp(-t * 5) * 2.5
        metal = np.zeros(n_)
        for f0 in (410, 667, 1043, 1530, 2210, 2890):  # резонансы корпуса, затухают по-разному
            metal += np.sin(2 * np.pi * f0 * (1 + .01 * np.sin(t * 7)) * t) * np.exp(-t * rng.uniform(2.5, 5)) * rng.uniform(.15, .35)
        grains = np.zeros(n_); k = 0
        while k < int(1.4 * sr):  # рвущийся металл: рой коротких хрустов
            L = int(sr * rng.uniform(.005, .03)); q = k
            if q + L < n_:
                grains[q:q + L] += bp(rng.normal(size=L), 800, 6000) * np.hanning(L) * rng.uniform(.5, 1.6) * (1 - k / (1.4 * sr))
            k += int(sr * rng.uniform(.004, .03))
        spray = bp(rng.normal(size=n_), 1500, 9000) * np.clip((t - .15) / .2, 0, 1) * np.exp(-np.clip(t - .35, 0, None) * 1.4) * 0.9
        y = low + slam + metal * 1.2 + grains * 1.4 + spray
        echo = np.zeros(n_); dl = int(.19 * sr); echo[dl:] = lp(y, 40)[:-dl] * .35
        y = (y + echo) * np.minimum(1, t / .002)
        return np.tanh(y / 3.0) * 1.1  # плотный удар без одиночного пика, чтобы не глушил остальной звук при нормализации

    def tone(f, d, vib=0.0, vr=6.0, harm=(1.0,)):  # тон с меняющейся частотой f(t) (массив или число)
        t = np.arange(int(d * sr)) / sr
        fr = (f(t) if callable(f) else np.full(len(t), f)) * (1 + vib * np.sin(2 * np.pi * vr * t))
        ph = 2 * np.pi * np.cumsum(fr) / sr
        return t, sum(a_ * np.sin((i + 1) * ph) for i, a_ in enumerate(harm))

    def gull():  # чайка: 2-4 крика «кья», высокий, с изломом вверх-вниз
        out_ = np.zeros(int(1.6 * sr)); q = 0
        for _ in range(rng.integers(2, 5)):
            d = rng.uniform(.18, .32); f0 = rng.uniform(1500, 1900)
            t, x = tone(lambda t: f0 * (1 + .35 * np.sin(np.pi * t / d) - .25 * t / d), d, harm=(1, .6, .35, .2))
            x = x * np.sin(np.pi * t / d) ** .6 * (1 + .3 * rng.normal(size=len(t)) * .2)
            if q + len(x) < len(out_):
                out_[q:q + len(x)] += x
            q += int(sr * (d + rng.uniform(.05, .15)))
        return out_ * .35

    def parrot():  # попугай: резкий хриплый крик, частота скачет
        d = rng.uniform(.35, .6); f0 = rng.uniform(900, 1300)
        t, x = tone(lambda t: f0 * (1 + .5 * np.sin(2 * np.pi * 9 * t) * np.exp(-3 * t) + .3 * (t / d)), d, harm=(1, .8, .7, .5, .4, .3))
        rasp = 1 + .9 * (lp(rng.normal(size=len(t)), 3) > 0)
        return x * rasp * np.sin(np.pi * t / d) ** .4 * .25

    def tropic_bird():  # тропическая птица: трель вверх
        out_ = np.zeros(int(1.2 * sr)); q = 0
        for k in range(rng.integers(5, 10)):
            d = .07; t, x = tone(lambda t: 2400 + 1800 * t / d + 60 * k, d, harm=(1, .2))
            out_[q:q + len(x)] += x * np.sin(np.pi * t / d); q += int(sr * .09)
        return out_ * .18

    def _voice(d, f0fn, rough=0.5, breath=0.35, formants=((320, 1.0), (850, .7), (2300, .25)), seed=0, lpf=1600):
        """Голос большой кошки: импульсы связок с дрожью частоты, субгармоника (хрип), шум дыхания, форманты глотки."""
        from scipy.signal import butter, lfilter
        r = np.random.default_rng(seed); t = np.arange(int(d * sr)) / sr
        f = f0fn(t) * (1 + 0.04 * lp(r.normal(size=len(t)), 400) * 8)
        ph = np.cumsum(f) / sr
        src = (ph % 1.0) ** 6 * 4 - 0.5                                       # острые импульсы связок
        src *= 1 + rough * np.sign(np.sin(np.pi * ph))                        # каждый второй импульс сильнее: хрип
        src += breath * r.normal(size=len(t))
        out_ = np.zeros(len(t))
        for fc, g in formants:
            b_, a_ = butter(2, [fc * .7 / (sr / 2), min(.99, fc * 1.35 / (sr / 2))], btype="band")
            out_ += g * lfilter(b_, a_, src)
        b_, a_ = butter(2, 140 / (sr / 2)); out_ += 0.6 * lfilter(b_, a_, src)  # грудной низ
        b_, a_ = butter(3, lpf / (sr / 2)); out_ = lfilter(b_, a_, out_)       # большое тело: верх глушится
        return t, out_

    def jaguar():  # ягуар «пилит»: серия хриплых грудных выдохов-вдохов «ух-ух-ух», каждый ниже и тише
        n_ = 7; out_ = np.zeros(int(4.0 * sr)); q = 0
        for k in range(n_):
            d = 0.26 if k % 2 == 0 else 0.2; g = (1.0 if k % 2 == 0 else 0.55) * (1 - k * .07)
            t, x = _voice(d, lambda t: (120 - 30 * t / d) * (1 - k * .03), rough=.8, breath=.5, seed=k, lpf=1500)
            env_ = np.minimum(1, t / .025) * np.exp(-((t / d) ** 2) * 3)
            out_[q:q + len(x)] += x * env_ * g; q += int(sr * (d + (0.13 if k % 2 == 0 else 0.2)))
        return out_[:q + int(.3 * sr)] * 2.2

    def growl():  # низкий рык: долгий, рокочущий, нарастает и стихает
        d = 2.0
        t, x = _voice(d, lambda t: 62 + 10 * np.sin(2 * np.pi * .7 * t), rough=1.0, breath=.6, formants=((260, 1.0), (700, .6), (1900, .15)), seed=11, lpf=1100)
        am = 0.65 + 0.35 * np.sin(2 * np.pi * 24 * t + 2 * np.sin(2 * np.pi * 3 * t))   # рокот
        return fade(x * am * np.sin(np.pi * t / d) ** .7, .25, .5) * 2.4

    def snake():  # змея: сухое шипение волнами
        d = 1.3; t = np.arange(int(d * sr)) / sr; x = bp(rng.normal(size=len(t)), 3000, 10000)
        return x * np.sin(np.pi * t / d) ** .5 * (0.6 + 0.4 * np.sin(2 * np.pi * 2.2 * t)) * .9

    def rustle():  # шорох в листве: ящерица бежит
        d = .9; t = np.arange(int(d * sr)) / sr; x = bp(rng.normal(size=len(t)), 1200, 7000)
        g = np.zeros(len(t)); k = 0
        while k < len(t):
            L = int(sr * rng.uniform(.01, .04)); g[k:k + L] += np.hanning(min(L, len(t) - k)); k += int(sr * rng.uniform(.02, .07))
        return x * g * .8

    def insects(d):  # цикады и сверчки: ровное стрекотание
        t = np.arange(int(d * sr)) / sr
        c1 = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 38 * t) > .2) * (.6 + .4 * np.sin(2 * np.pi * .3 * t))
        c2 = np.sin(2 * np.pi * 5200 * t) * (np.sin(2 * np.pi * 3.2 * t) > .5) * (np.sin(2 * np.pi * 55 * t) > 0)
        return fade((c1 * .12 + c2 * .1) + bp(rng.normal(size=len(t)), 3000, 8000) * .15, 1.0, 1.0)

    def frogs(d):  # лягушки ночью: «ква» с разных сторон
        out_ = np.zeros(int(d * sr)); q = int(sr * .3)
        while q < len(out_) - sr:
            dd = rng.uniform(.12, .2); f0 = rng.uniform(380, 650)
            t, x = tone(lambda t: f0 * (1 + .4 * t / dd), dd, harm=(1, .7, .5, .3))
            x *= (np.sin(2 * np.pi * 60 * t) > -.2) * np.sin(np.pi * t / dd)
            out_[q:q + len(x)] += x * rng.uniform(.1, .25); q += int(sr * rng.uniform(.25, .9))
        return out_

    def alarm(d):  # сигнализация в кабине: тревожные двойные гудки
        t = np.arange(int(d * sr)) / sr; ph = t % .5
        x = np.sign(np.sin(2 * np.pi * 1000 * t)) * .5 + np.sin(2 * np.pi * 2000 * t) * .3
        return lp(x, 4) * ((ph < .12) | ((ph > .18) & (ph < .3))) * .45

    def engine_bad(d):  # сломанный двигатель: вой турбины плавает, рвётся, хлопки и кашель
        t = np.arange(int(d * sr)) / sr
        f = 900 + 350 * np.sin(2 * np.pi * .7 * t) + 120 * np.sin(2 * np.pi * 3.3 * t) - 300 * (t / d)
        whine = np.sin(2 * np.pi * np.cumsum(f) / sr) * .35 + np.sin(2 * np.pi * np.cumsum(f * 2.02) / sr) * .15
        cut = 1 - .85 * (lp(rng.normal(size=len(t)), 4000) * 40 > .6)
        roar = bp(rng.normal(size=len(t)), 80, 600) * 2.5 * (0.6 + .4 * np.sin(2 * np.pi * 1.3 * t))
        y = (whine + roar) * lp(cut, 800)
        k = int(sr * .3)
        while k < len(t) - sr // 3:  # хлопки (помпаж)
            L = int(sr * .25); tt = np.arange(L) / sr
            y[k:k + L] += (np.sin(2 * np.pi * 60 * tt) * 2 + bp(rng.normal(size=L), 200, 4000) * 3) * np.exp(-tt * 18)
            k += int(sr * rng.uniform(.5, 1.4))
        return fade(y, .3, .2)

    def crickets(d):  # сверчки ночью: короткие трели «цирп-цирп» нескольких сверчков на разном расстоянии
        n_ = int(d * sr); out_ = np.zeros(n_)
        for ci in range(5):
            f0 = rng.uniform(3900, 4800); g = rng.uniform(.25, 1.0) * (.5 if ci > 2 else 1); per = rng.uniform(.55, 1.1)
            q = int(sr * rng.uniform(0, per))
            while q < n_ - sr // 4:
                L = int(sr * .14); t = np.arange(L) / sr
                pulses = (np.sin(2 * np.pi * 28 * t) > .1).astype(float)
                x = np.sin(2 * np.pi * f0 * t) * pulses * np.sin(np.pi * t / (L / sr)) ** .5
                out_[q:q + L] += x * g * .22
                q += int(sr * per * rng.uniform(.85, 1.15)) if rng.random() > .12 else int(sr * per * 3)
        return fade(out_ + bp(rng.normal(size=n_), 2500, 7000) * .03, 1.0, 1.0)

    def _foot(dur, heel, toe_dt, grit, bright):
        # настоящий шаг: удар пятки, через 50-90 мс перекат на носок, хруст песка и мелких камешков под подошвой,
        # всё глухое (подошва мягкая), каждый шаг немного другой
        n_ = int(dur * sr); t = np.arange(n_) / sr; x = np.zeros(n_)
        def hit(q0, g, f):
            L = min(n_ - q0, int(sr * .05)); tt = np.arange(L) / sr
            x[q0:q0 + L] += g * (np.sin(2 * np.pi * f * tt) * np.exp(-70 * tt) + .6 * lp(rng.normal(size=L), 6) * np.exp(-110 * tt))
        hit(0, heel, rng.uniform(70, 110))
        hit(int(sr * toe_dt), heel * rng.uniform(.35, .6), rng.uniform(120, 170))
        for _ in range(int(grit)):   # зёрна хруста, гуще сразу после удара
            q0 = int(sr * min(dur - .01, rng.exponential(dur / 3.5)))
            L = min(n_ - q0, int(sr * rng.uniform(.0015, .005))); tt = np.arange(L) / sr
            x[q0:q0 + L] += rng.uniform(.05, .3) * rng.normal(size=L) * np.exp(-900 * tt)
        x = lp(x, int(sr / bright))   # глухость
        return x * np.exp(-6 * t) * fade(np.ones(n_), .001, .03)

    def step_soft():  # шаг ребёнка по утоптанной земле и песку
        return _foot(rng.uniform(.18, .24), 1.0, rng.uniform(.055, .09), rng.integers(25, 45), rng.uniform(3500, 5000))

    def step_run():  # бег: пятка и носок почти вместе, удар резче, хруста больше
        return _foot(rng.uniform(.13, .17), 1.2, rng.uniform(.025, .04), rng.integers(35, 60), rng.uniform(4500, 6000))

    def step_giant():  # шаг огромного существа: низкий удар, дрожь земли, хруст
        t, e = env(1.1, 0.004, 4.5)
        x = 1.1 * np.sin(2 * np.pi * (38 - 6 * t) * t) + .35 * np.sin(2 * np.pi * 76 * t) * np.exp(-8 * t)
        x += .4 * bp(rng.normal(size=len(t)), 150, 1500) * np.exp(-14 * t)
        return x * e

    def birds(d):  # птицы днём в лесу: редкие короткие трели и посвисты нескольких птиц на разном расстоянии
        n_ = int(d * sr); out_ = np.zeros(n_)
        for bi in range(4):
            g = rng.uniform(.4, 1.0) * (.5 if bi > 1 else 1); fbase = rng.uniform(2600, 4800); q = int(sr * rng.uniform(0, 2.5))
            while q < n_ - sr:
                notes = rng.integers(2, 7); kind = rng.integers(0, 3); q2 = q
                for _ in range(notes):
                    L = int(sr * rng.uniform(.04, .11)); t = np.arange(L) / sr; T = L / sr
                    if kind == 0:   f = fbase * (1 + .35 * t / T)              # восходящий посвист
                    elif kind == 1: f = fbase * (1.3 - .4 * t / T)             # нисходящий
                    else:           f = fbase * (1 + .08 * np.sin(2 * np.pi * 45 * t))   # трель
                    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * t / T) ** 1.5
                    if q2 + L < n_: out_[q2:q2 + L] += x * g * .2
                    q2 += L + int(sr * rng.uniform(.02, .07))
                q = q2 + int(sr * rng.uniform(1.2, 4.0))
        return fade(lp(out_, 2), 1.0, 1.0)

    def murmur(d):  # приглушённые голоса существ: очень низкая речь без слов, слоги, паузы, из-за борта
        from scipy.signal import butter, lfilter
        n_ = int(d * sr); out_ = np.zeros(n_); q = 0; spk = 0
        while q < n_ - sr // 3:
            L = int(sr * rng.uniform(.9, 2.2)); t = np.arange(L) / sr
            f0 = (58 if spk == 0 else 72) * (1 + .12 * np.sin(2 * np.pi * rng.uniform(.4, .9) * t) - .1 * t / (L / sr))
            ph = np.cumsum(f0) / sr; src = (ph % 1.0) ** 5 * 4 - .4 + .2 * rng.normal(size=L)
            syl = np.clip(np.sin(2 * np.pi * rng.uniform(3.0, 4.5) * t + rng.uniform(0, 6)), 0, 1) ** .6
            y = np.zeros(L)
            for fc, g in ((300, 1.0), (750, .55), (1700, .2)):
                b_, a_ = butter(2, [fc * .7 / (sr / 2), fc * 1.3 / (sr / 2)], btype="band"); y += g * lfilter(b_, a_, src)
            b_, a_ = butter(3, 900 / (sr / 2)); y = lfilter(b_, a_, y)
            seg = y * syl * np.sin(np.pi * t / (L / sr)) ** .3
            out_[q:q + L] += seg[: n_ - q] * 1.6
            q += L + int(sr * rng.uniform(.25, .7)); spk = 1 - spk
        return out_

    K = dict(thud=thud, clank=clank, whoosh=whoosh, boom=boom, drip=drip, tick=tick, step_metal=step_metal, step_gravel=step_gravel,
             drop=drop_soft, heart=heart, chime=chime, crash=crash, gull=gull, parrot=parrot, tropic_bird=tropic_bird, jaguar=jaguar, growl=growl, snake=snake, step_soft=step_soft, step_run=step_run, step_giant=step_giant, rustle=rustle, knock_gen=knock_gen, slosh=slosh, ping=ping)
    D = dict(wind=wind, hum=hum, hiss=hiss, creak=creak, splash=splash, crank=crank, waves=waves, rumble=rumble, rush=rush, turb=turb, insects=insects, frogs=frogs, crickets=crickets, birds=birds, murmur=murmur, alarm=alarm, engine_bad=engine_bad)
    for ev in events:
        t0, kind, g = ev[0], ev[1], ev[2]
        if kind in D:
            d = ev[3] if len(ev) > 3 else 1.0
            if kind == "hum":
                add(t0, hum(d, ev[4] if len(ev) > 4 else 50), g)
            else:
                add(t0, D[kind](d), g)
        else:
            add(t0, K[kind](), g)
    peak = np.max(np.abs(out)) or 1.0
    out = out / max(1.0, peak) * 0.9
    with wave.open(path, "w") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr)
        wv.writeframes((out * 32767).astype("<i2").tobytes())
