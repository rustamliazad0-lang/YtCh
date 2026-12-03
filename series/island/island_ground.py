#!/usr/bin/env python3
"""Пляж и море попиксельно с перспективой. Береговая линия идёт вглубь кадра (вдоль Z), справа море, слева песок.
Песок: зерно, рябь от ветра, мокрая полоса у воды, пена. Море: от бирюзовой отмели к синей глубине, волны вдоль
берега, блики солнца, у горизонта дымка. Возвращает <image> с PNG."""
import base64, io, math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bunker"))
from ground import fbm, vnoise, sstep, mixc, _hex  # noqa: E402


def shore_x(Z, t=0.0):
    """Где кончается песок (x берега) на глубине Z."""
    return 2.0 + 1.6 * np.sin(Z / 9.0) + 0.8 * np.sin(Z / 3.7 + 1.0)


SUNSET = dict(sand1="#e8b48a", sand2="#c8907a", wet="#8a6070", shallow="#c8907a", deep="#3a3468", foam="#fff0e0", haze="#f4c8a0", glit="#fff2d8")


def beach_ground(cam, t=0.0, W=1080, H=1920, res=0.5, night=0.0, wet_all=0.0, sun_x=0.7, pal=None):
    hy = cam.vy + cam.f * math.tan(cam.pitch)
    y0 = int(max(0, math.floor(hy + 1)))
    u, v = np.meshgrid(np.arange(0, W, 1.0 / res, dtype=np.float32), np.arange(y0, H, 1.0 / res, dtype=np.float32))
    a = (u - cam.vx) / cam.f; b = -(v - cam.vy) / cam.f; c = np.ones_like(a)
    cp, sp = math.cos(cam.pitch), math.sin(cam.pitch); cy_, sy_ = math.cos(cam.yaw), math.sin(cam.yaw)
    dy = b * cp + c * sp; fw1 = -b * sp + c * cp
    dx = a * cy_ + fw1 * sy_; fw = -a * sy_ + fw1 * cy_
    ok = dy < -1e-4
    tt = np.minimum(np.where(ok, -cam.y / np.where(ok, dy, -1), 1e5), 1e5)
    X = cam.x + tt * dx; Z = cam.z - tt * fw
    foot = tt / cam.f / res * np.maximum(1.0, tt / max(cam.y, 0.3) * 0.5)
    sx = shore_x(Z, t); d = X - sx            # >0 море, <0 песок
    # песок
    n1 = fbm(X, Z, 0.08, foot, 5, 3); n2 = fbm(X, Z, 1.2, foot, 4, 7); n3 = fbm(X, Z, 6.0, foot, 3, 11)
    P = pal or {}
    sand = mixc(np.broadcast_to(_hex(P.get("sand1", "#ead6a4")), X.shape + (3,)).copy(), _hex(P.get("sand2", "#d8bf88")), n1)
    rip = 0.5 + 0.5 * np.sin((X * 0.6 + Z * 2.2) * 3.0 + 3 * n2)
    sand *= (0.94 + 0.08 * rip * np.clip(1 - foot / 0.2, 0, 1) + 0.1 * (n3 - 0.5))[..., None]
    wet = sstep(-4.5, -0.3, d) + wet_all
    sand = mixc(sand, _hex(P.get("wet", "#b89a68")), np.clip(wet, 0, 1) * 0.75)
    sheen = sstep(-1.6, -0.2, d) * (1 - sstep(-0.2, 0.0, d))
    sand = mixc(sand, _hex(P.get("haze", "#cfe9f2")), sheen * 0.45)
    # море
    depth = np.clip(d / 40.0, 0, 1)
    sea = mixc(np.broadcast_to(_hex(P.get("shallow", "#4cc4bc")), X.shape + (3,)).copy(), _hex(P.get("deep", "#1d6a9c")), sstep(0.0, 1.0, depth) ** 0.7)
    wv = fbm(X * 0.25, Z * 1.6 + t * 0.6, 0.5, foot, 5, 21)
    sea *= (0.86 + 0.28 * wv)[..., None]
    # гребни волн: светлые линии параллельно берегу, идут к берегу, тоньше и бледнее вдали
    crest = np.sin(d * (2 * math.pi / 7.0) + t * 1.3 + 2.0 * (fbm(X * 0.05, Z * 0.05, 0.5, foot, 2, 51) - 0.5) * math.pi)
    cr = sstep(0.82, 0.97, crest) * sstep(1.0, 3.0, d) * (1 - sstep(25, 60, d)) * np.clip(1.0 - foot / 0.4, 0, 1)
    sea = mixc(sea, _hex(P.get("foam", "#f4fbfa")), cr * 0.55)
    sea = mixc(sea, _hex(P.get("deep", "#1d6a9c")) * 0.7, (sstep(0.6, 0.8, crest) - sstep(0.8, 0.95, crest)).clip(0, 1) * sstep(1.0, 3.0, d) * 0.25)
    # блики солнца: полоса к солнцу, искры где волна выше порога
    sx_scr = W * sun_x
    glit = sstep(0.58, 0.7, fbm(X * 0.25 + t * 0.3, Z * 3.0, 1.0, foot, 4, 31)) * np.exp(-((u - sx_scr) / (180.0 + 0.25 * (v - y0))) ** 2) * (1 - night)
    sea = mixc(sea, _hex(P.get("glit", "#ffffff")) * 0.85 + sea * 0.15, np.exp(-((u - sx_scr) / (90.0 + 0.4 * (v - y0))) ** 2) * 0.25 * (1 - night))
    sea = mixc(sea, _hex(P.get("glit", "#ffffff")), glit * 0.85)
    # пена у кромки, бежит туда-сюда
    sw = 0.6 * math.sin(t * 0.9)
    foam = sstep(0.55, 0.0, np.abs(d - sw - 0.4 * (wv - 0.5))) * sstep(0.35, 0.6, fbm(X, Z + t, 2.0, foot, 3, 41))
    col = np.where((d > 0)[..., None], sea, sand)
    col = mixc(col, _hex(P.get("foam", "#f4fbfa")), foam * 0.9)
    # дымка к горизонту
    haze = 1.0 - np.exp(-tt / 260.0)
    col = mixc(col, _hex(P.get("haze", "#cfe9f2") if night < 0.5 else "#1a2438"), haze * 0.85)
    if night > 0:
        col = col * (1 - 0.72 * night) + np.array([10, 16, 40], dtype=np.float32) * night * 0.4
    alpha = np.where(ok, 255, 0).astype(np.uint8)
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255).astype(np.uint8), alpha]), "RGBA")
    buf = io.BytesIO(); im.save(buf, "PNG")
    return f'<image x="0" y="{y0}" width="{W}" height="{H - y0}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" preserveAspectRatio="none"/>'
