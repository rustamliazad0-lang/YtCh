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

    K = dict(thud=thud, clank=clank, whoosh=whoosh, boom=boom, drip=drip, tick=tick, step_metal=step_metal, step_gravel=step_gravel,
             drop=drop_soft, heart=heart, chime=chime, crash=crash, knock_gen=knock_gen, slosh=slosh, ping=ping)
    D = dict(wind=wind, hum=hum, hiss=hiss, creak=creak, splash=splash, crank=crank, waves=waves, rumble=rumble, rush=rush, turb=turb)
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
