#!/usr/bin/env python3
"""Одна камера на сцену: всё (дома, люди, перья) стоит на одной земле, размер по расстоянию.
Мир в метрах: X вправо, Y вверх, Z вглубь. Экран 1080x1920."""
import math
from person import person

PERSON_UNITS = 600.0   # рост фигуры person() при s=1 (ступни -> макушка)
H_M = 1.65             # рост человека, м


class Cam:
    def __init__(self, vx=540, vy=820, f=1100, h=1.7):
        self.vx, self.vy, self.f, self.h = vx, vy, f, h

    def p(self, X, Y, Z):
        Z = max(Z, .05)
        return self.vx + self.f * X / Z, self.vy + self.f * (self.h - Y) / Z

    def k(self, Z):
        return self.f / max(Z, .05)            # пикселей на метр на глубине Z

    def man(self, X, Z, pose=None, c=None, d=1, shadow=True, height=H_M):
        x, y = self.p(X, 0, Z); s = self.k(Z) * height / PERSON_UNITS
        o = ""
        if shadow:
            o += f'<ellipse cx="{x:.1f}" cy="{y + 2 * s:.1f}" rx="{70 * s:.1f}" ry="{14 * s:.1f}" fill="#000" opacity=".28"/>'
        return o + person(x, y, s, pose, c, d)

    def poly(self, pts, **attr):
        a = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in attr.items())
        return '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in (self.p(*q) for q in pts)) + f'" {a}/>'


def runner(t, t0, X0, Z0, dirx, dirz=0.0, run=True, speed=None):
    """Позиция и фаза бегуна: скорость по шагу (бег ~5 м/с, ходьба ~1.4 м/с), фаза шага согласована с перемещением."""
    v = speed if speed is not None else (5.0 if run else 1.4)
    dt = max(0.0, t - t0); L = math.hypot(dirx, dirz) or 1
    X = X0 + v * dt * dirx / L; Z = Z0 + v * dt * dirz / L
    stride = 2.2 if run else 1.4                # метров за полный цикл шага
    ph = (v * dt / stride) % 1
    return X, Z, ph
