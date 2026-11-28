#!/usr/bin/env python3
"""Земля пустоши попиксельно, с настоящей перспективой: для каждого пикселя ниже горизонта находим точку на земле (X, Z)
и считаем шум в мировых координатах. Слои: почва, гарь, пепельные наносы, мелкий щебень, борозды полей,
бывшая дорога (колея, сухая трава посередине, края размыты, местами засыпана пеплом), рельеф, воздушная дымка.
Возвращает <image> с PNG для вставки в SVG кадра."""
import base64, io, math
import numpy as np
from PIL import Image


def _hex(c):
    c = c.lstrip("#"); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def _hash(ix, iz, seed):
    h = (ix * 374761393 + iz * 668265263 + seed * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def vnoise(x, z, seed):
    xi, zi = np.floor(x), np.floor(z); fx, fz = x - xi, z - zi
    xi = xi.astype(np.int64); zi = zi.astype(np.int64)
    ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b = _hash(xi, zi, seed), _hash(xi + 1, zi, seed)
    c, d = _hash(xi, zi + 1, seed), _hash(xi + 1, zi + 1, seed)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uz


def fbm(x, z, f0, foot, octaves=6, seed=1):
    """Сумма октав; октава гаснет, когда её период меньше ~2 пикселей (без мерцания и каши вдали)."""
    tot = np.zeros_like(x); amp, norm, f = 1.0, 0.0, f0
    for i in range(octaves):
        w = np.clip(1.0 - foot * f * 2.0, 0.0, 1.0)
        tot += amp * (w * vnoise(x * f, z * f, seed + i * 17) + (1 - w) * 0.5)
        norm += amp; amp *= 0.5; f *= 2.0
    return tot / norm


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0); return t * t * (3 - 2 * t)


def mixc(a, b, t):
    return a + (b - a) * t[..., None]


def wasteland_ground(cam, road=(-1.4, 3.4), haze="#a99d8c", fogk=300.0, W=1080, H=1920, slabs=(), res=1.0):
    hy = cam.vy - cam.f * math.tan(cam.pitch)
    y0 = int(max(0, math.floor(hy + 1)))
    u, v = np.meshgrid(np.arange(0, W, 1.0 / res, dtype=np.float32), np.arange(y0, H, 1.0 / res, dtype=np.float32))
    a = (u - cam.vx) / cam.f; b = -(v - cam.vy) / cam.f; c = np.ones_like(a)
    cp, sp = math.cos(cam.pitch), math.sin(cam.pitch); cy_, sy_ = math.cos(cam.yaw), math.sin(cam.yaw)
    dy = b * cp + c * sp; fw1 = -b * sp + c * cp
    dx = a * cy_ + fw1 * sy_; fw = -a * sy_ + fw1 * cy_
    ok = dy < -1e-4
    t = np.where(ok, -cam.y / np.where(ok, dy, -1), 1e5)
    t = np.minimum(t, 1e5)
    X = cam.x + t * dx; Z = cam.z - t * fw
    foot = t / cam.f / res * np.maximum(1.0, t / max(cam.y, 0.3) * 0.5)   # размер пикселя на земле (с учётом растяжения вглубь)

    soil, burnt, ash, ash2 = _hex("#3e362e"), _hex("#1f1b18"), _hex("#aaa396"), _hex("#878075")
    gravel, grass, rutc, roadc = _hex("#6e675d"), _hex("#6a6048"), _hex("#2b2622"), _hex("#5f584e")

    n1 = fbm(X, Z, 0.045, foot, 7, 3)          # крупные пятна
    n2 = fbm(X, Z, 0.35, foot, 6, 9)           # средние
    n3 = fbm(X, Z, 3.0, foot, 4, 21)           # щебень, зерно
    nb = fbm(X, Z, 0.09, foot, 5, 33)          # гарь
    col = mixc(np.broadcast_to(soil, X.shape + (3,)).copy(), burnt, sstep(0.55, 0.68, nb) * 0.9)
    ashm = sstep(0.47, 0.64, n1 * 0.65 + n2 * 0.35)
    col = mixc(col, mixc(np.broadcast_to(ash2, X.shape + (3,)), ash, n2), ashm * 0.85)
    # поля с бороздами (вдоль дороги, сходятся в точку схода)
    xc = (road[0] + road[1]) / 2; dxr = np.abs(X - xc)
    field = sstep(7.0, 9.0, dxr) * sstep(0.42, 0.5, fbm(X, Z, 0.012, foot, 3, 51))
    fw_ = np.clip(1.0 - foot / 0.35, 0, 1)
    fur = 0.5 + 0.5 * np.sin(X * (2 * math.pi / 1.5) + 2.0 * (n2 - 0.5))
    col *= (1.0 - 0.28 * field * fw_ * fur)[..., None]
    # бывшая дорога: края размыты шумом, колея, трава посередине, наносы пепла поперёк
    hw = (road[1] - road[0]) / 2 + 0.6 * (fbm(X * 0 + xc, Z, 0.08, foot, 3, 61) - 0.5) + 0.25 * (n2 - 0.5)
    rm = sstep(hw + 0.35, hw - 0.35, dxr)
    rcol = mixc(mixc(np.broadcast_to(roadc, X.shape + (3,)), gravel, n3), soil, 0.3 * n2)
    for rx in (xc - 1.3, xc + 1.3):
        rw = 0.22 + 0.06 * (n2 - 0.5)
        rut = sstep(rw, rw * 0.4, np.abs(X - rx)) * np.clip(1.0 - foot / 0.12, 0.25, 1)
        rcol = mixc(rcol, rutc, rut * 0.85)
    mid = sstep(0.75, 0.45, dxr) * sstep(0.35, 0.6, fbm(X, Z, 1.2, foot, 4, 71))
    rcol = mixc(rcol, mixc(np.broadcast_to(grass, X.shape + (3,)), soil, n3), mid * 0.8)
    drift = sstep(0.55, 0.68, n1)                    # дорогу местами засыпало
    rcol = mixc(rcol, ash, drift * 0.8)
    col = mixc(col, rcol, rm)
    # щебень и зерно
    col *= (0.82 + 0.36 * n3)[..., None]
    speck = sstep(0.8, 0.86, fbm(X, Z, 9.0, foot, 2, 81)) * np.clip(1.0 - foot / 0.05, 0, 1)
    col = mixc(col, _hex("#b8b0a2"), speck * 0.6)
    # рельеф: свет сверху-слева по наклону среднего шума
    e = 0.15
    slope = fbm(X + e, Z, 0.35, foot, 4, 9) - fbm(X, Z - e, 0.35, foot, 4, 9)
    col *= (1.0 + np.clip(slope * 2.2, -0.25, 0.25))[..., None]
    # бетонные плиты (гараж) не трогаем: под ними всё равно вектор
    # дымка
    fog = 1.0 - np.exp(-t / fogk)
    col = mixc(col, _hex(haze), fog)
    alpha = np.where(ok, 255, 0).astype(np.uint8)
    rgba = np.dstack([np.clip(col, 0, 255).astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA")
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=False)
    href = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return f'<image x="0" y="{y0}" width="{W}" height="{H - y0}" href="{href}" preserveAspectRatio="none"/>'
