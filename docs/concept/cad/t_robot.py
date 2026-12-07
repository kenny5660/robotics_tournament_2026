#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Робот «Т» v0.5 — плита 5 мм как шасси (build123d, text-to-cad).

Компоновка:
  * нос удлинён: общая длина 220 мм (нос 140, корма 80);
  * корпус — плоская плита 5 мм по обтекаемому плану; к ней крепится всё;
  * два JGY-370 вплотную снизу плиты, колёса Ø43,2 × 22, центры ±44, развал 5°;
  * 3 × 18650 сверху плиты, над моторами;
  * платформа датчиков спереди: ToF впереди, ESP32-CAM 60° к полу;
  * лыжа с гладким загибом спереди (не цепляется за стыки трубы).

Запуск:  cad run docs/concept/cad/t_robot.py
"""
import math

import build123d as bd
from cad import model

# ------------------------------------------------------------------ параметры
L = 220.0
L_NOSE = 140.0
W_TIP = 20.0
W_DECK = 90.0
W_AXLE = 76.0
AXLE = 195.0
WHEEL_D, WHEEL_W = 43.2, 22.0
WHEEL_CY = 44.0
CAMBER = 5.0
Z_AXLE = (WHEEL_D / 2) * math.cos(math.radians(CAMBER)) \
         + (WHEEL_W / 2) * math.sin(math.radians(CAMBER))

PLATE_Z0, PLATE_T = 41.0, 5.0
PLATE_Z1 = PLATE_Z0 + PLATE_T
MOT_X0, MOT_X1, MOT_Y, MOT_Z0 = 118.0, AXLE, 32.0, 14.0
GEAR_X0, GEAR_X1 = 149.0, 195.0
GEAR_Z0, GEAR_Z1 = 14.5, 30.5
SAD_Z0, SAD_T = GEAR_Z1, 5.0
SAD_X0, SAD_X1, SAD_Y = 149.0, 199.0, 38.0
STANDOFF = [(155.0, 36.0), (155.0, -36.0), (192.0, 36.0), (192.0, -36.0)]
PLAT_X0, PLAT_X1, PLAT_Y, PLAT_T = 0.0, 44.0, 15.0, 5.0
SKID_X0, SKID_X1, SKID_Y, SKID_T = 12.0, 125.0, 7.0, 8.0
SKID_POSTS = (35.0, 100.0)
TRAY_X0, TRAY_X1, TRAY_Y = 117.0, 183.0, 30.0
RIB_Y = 22.0


def half_width(x):
    if x <= L_NOSE:
        v = (max(x, 0.0) / L_NOSE) ** 1.35
        return W_TIP / 2 + (W_DECK / 2 - W_TIP / 2) * (1 - math.cos(math.pi * v)) / 2
    if x <= L - 80.0:
        return W_DECK / 2
    t = min((x - (L - 80.0)) / 50.0, 1.0)
    s = 3 * t * t - 2 * t * t * t
    return W_DECK / 2 + (W_AXLE / 2 - W_DECK / 2) * s


def plan_face():
    pts = [(0.0, -W_TIP / 2)]
    for i in range(2, int(L), 2):
        pts.append((float(i), -half_width(i)))
    pts += [(L, -W_AXLE / 2), (L, W_AXLE / 2)]
    for i in range(int(L) - 2, 0, -2):
        pts.append((float(i), half_width(i)))
    pts.append((0.0, W_TIP / 2))
    clean = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-6:
            clean.append(q)
    return bd.make_face(bd.Polyline(*clean, close=True).edges())


def wheel_shape(cy, sign):
    w = bd.Cylinder(WHEEL_D / 2, WHEEL_W, rotation=(90, 0, 0))
    w = w.rotate(bd.Axis.X, sign * CAMBER).translate((AXLE, cy, Z_AXLE))
    hub = bd.Cylinder(6, WHEEL_W + 2, rotation=(90, 0, 0))
    hub = hub.rotate(bd.Axis.X, sign * CAMBER).translate((AXLE, cy, Z_AXLE))
    return w.fuse(hub)


@model
def plate():
    p = bd.extrude(plan_face(), amount=PLATE_T).translate((0, 0, PLATE_Z0))
    # облегчающие окна в хвосте (по бокам от моторов)
    for sy in (-1, 1):
        hole = bd.Box(30, 12, 20).translate((L - 30, sy * 26, PLATE_Z0))
        p = p.cut(hole)
    for sy in (-1, 1):   # колесо проходит через плиту
        p = p.cut(bd.Cylinder(24.0, 40).translate(
            (AXLE, sy * WHEEL_CY, PLATE_Z0 + PLATE_T / 2)))
    for sign in (-1, 1):  # бобышки под моторы, низ под 5°
        p = p.fuse(pad_shape(sign))
    for sy in (-1, 1):    # рёбра жёсткости вдоль окон под колёса
        rib = bd.Box(50.0, 5.0, 8.0).translate((193.0, sy * RIB_Y, PLATE_Z1 + 4.0))
        p = p.fuse(rib)
    for x in SKID_POSTS:  # бобышки под стойки лыжи
        b = bd.Cylinder(6.0, 6.0).translate((x, 0, PLATE_Z1 + 3.0))
        p = p.fuse(b)
    for sign in (-1, 1):  # отверстия М3 под углом развала
        for lx in (-16.5, 16.5):
            for ly in (-9.0, 9.0):
                p = p.cut(mount_hole(sign, lx, ly))
    for x in SKID_POSTS:  # сквозные отверстия под стойки лыжи
        p = p.cut(bd.Cylinder(3.2, 20).translate((x, 0, PLATE_Z0 + 2.5)))
    for sy in (-1, 1):    # каналы под провода
        p = p.cut(bd.Box(120.0, 6.0, 4.0).translate((115.0, sy * 6.0, PLATE_Z1)))
    for x, y in ((122.0, 25.0), (122.0, -25.0), (178.0, 25.0), (178.0, -25.0),
                 (8.0, 0.0), (40.0, 0.0)):   # пилоты М3 (саморез)
        p = p.cut(bd.Cylinder(1.35, 20).translate((x, y, PLATE_Z0 + 2.5)))
    p.label = "плита 5 мм"
    p.color = "#d9e3f2"
    return p


def motor_shape(sign):
    """JGY-370: вал по +Y, редуктор 46x32x16, вал 15 мм от верха редуктора."""
    body = bd.Cylinder(12.2, 31.0, rotation=(0, 90, 0)).translate((-38.5, 0, 0))
    gear = bd.Box(46.0, 32.0, 16.0).translate((0, 0, 7.0))
    shaft = bd.Cylinder(3.0, 12.0, rotation=(90, 0, 0)).translate((0, 22.0, 0))
    m = body.fuse(gear).fuse(shaft)
    m = m.rotate(bd.Axis.X, sign * CAMBER)
    m = m.translate((AXLE, sign * 16.0, 22.5))
    return m


def mount_points(sign):
    """Точки крепления на верхней грани редуктора (18 x 33) с учётом наклона."""
    a = math.radians(sign * CAMBER)
    pts = []
    for lx in (-16.5, 16.5):
        for ly in (-9.0, 9.0):
            y = ly * math.cos(a) - 15.0 * math.sin(a)
            z = ly * math.sin(a) + 15.0 * math.cos(a)
            pts.append((AXLE + lx, sign * 16.0 + y, 22.5 + z))
    return pts


@model
def motors():
    out = []
    for sign in (-1, 1):
        m = motor_shape(sign)
        m.label = "JGY-370"
        m.color = "#8b98ab"
        out.append(m)
    return bd.Compound(children=out)


def pad_shape(sign):
    """Бобышка под плитой: низ — по наклонённой грани редуктора (5°)."""
    b = bd.Box(46.0, 40.0, 26.0).translate((0.0, 0.0, 15.0 + 13.0))
    b = b.rotate(bd.Axis.X, sign * CAMBER).translate((AXLE, sign * 16.0, 22.5))
    b = b.cut(bd.Box(600, 600, 200).translate((0, 0, PLATE_Z0 + 100)))
    return b


def mount_hole(sign, lx, ly):
    h = bd.Cylinder(1.7, 80).translate((lx, ly, 15.0 + 40.0))
    h = h.rotate(bd.Axis.X, sign * CAMBER).translate((AXLE, sign * 16.0, 22.5))
    return h


@model
def wheel_right():
    w = wheel_shape(WHEEL_CY, +1)
    w.label = "колесо правое"
    w.color = "#39434f"
    return w


@model
def wheel_left():
    w = wheel_shape(-WHEEL_CY, -1)
    w.label = "колесо левое"
    w.color = "#39434f"
    return w


@model
def cells():
    out = []
    for cy in (-18.4, 0.0, 18.4):
        c = bd.Cylinder(9.2, 65, rotation=(0, 90, 0))
        c = c.translate((150.0, cy, PLATE_Z1 + 9.2))
        c.label = "18650"
        c.color = "#2f6fed"
        out.append(c)
    return bd.Compound(children=out)


@model
def battery_tray():
    """Лоток 3 x 18650: основание 4 мм, две стенки с гнёздами, пазы под стяжку."""
    base = bd.Box(TRAY_X1 - TRAY_X0, 2 * TRAY_Y, 4.0)
    base = base.translate(((TRAY_X0 + TRAY_X1) / 2, 0, PLATE_Z1 + 2.0))
    shape = base
    for x in (TRAY_X0, TRAY_X1):
        w = bd.Box(5.0, 2 * TRAY_Y, 26.0).translate((x, 0, PLATE_Z1 + 4.0 + 13.0))
        for cy in (-18.4, 0.0, 18.4):
            w = w.cut(bd.Cylinder(9.5, 12, rotation=(90, 0, 0))
                      .translate((x, cy, PLATE_Z1 + 4.0 + 9.2)))
        shape = shape.fuse(w)
    for x in (140.0, 160.0):   # пазы под стяжку (сквозь основание)
        shape = shape.cut(bd.Box(3.2, 14.0, 20.0).translate((x, 0, PLATE_Z1 + 2.0)))
    for x in (TRAY_X0 - 2.0, TRAY_X1 + 2.0):
        for y in (24.0, -24.0):
            shape = shape.cut(bd.Cylinder(1.35, 20).translate((x, y, PLATE_Z1 + 2.0)))
    shape.label = "лоток АКБ"
    shape.color = "#c9d4e4"
    return shape


@model
def platform():
    p = bd.Box(PLAT_X1 - PLAT_X0, 2 * PLAT_Y, PLAT_T)
    p = p.translate(((PLAT_X0 + PLAT_X1) / 2, 0, PLATE_Z1 + PLAT_T / 2))
    p.label = "платформа датчиков"
    p.color = "#c9d4e4"
    return p


@model
def camera():
    plate = bd.Box(40.5, 27.0, 4.5)
    plate = plate.rotate(bd.Axis.Y, -150)
    plate = plate.translate((31.5, 0, PLATE_Z1 + PLAT_T + 10.0))
    plate.label = "ESP32-CAM"
    plate.color = "#1f6f4a"
    return plate


@model
def tof():
    t = bd.Box(12.0, 20.0, 5.0).translate((7.0, 0, PLATE_Z1 + PLAT_T + 2.5))
    t.label = "ToF VL53L1X"
    t.color = "#14786b"
    return t


@model
def skid():
    a0 = 223.6
    p0 = (40.0 + 38.7 * math.cos(math.radians(a0)),
          38.7 + 38.7 * math.sin(math.radians(a0)))
    prof = [bd.CenterArc((40.0, 38.7), 38.7, a0, 270.0 - a0),
            bd.Line((40.0, 0.0), (SKID_X1, 0.0)),
            bd.Line((SKID_X1, 0.0), (SKID_X1, SKID_T)),
            bd.Line((SKID_X1, SKID_T), (20.0, SKID_T - 1.0)),
            bd.Line((20.0, SKID_T - 1.0), p0)]
    face = bd.make_face(bd.Wire(prof))
    s = bd.extrude(face, amount=2 * SKID_Y)
    s = s.translate((0, 0, 0))
    s = s.rotate(bd.Axis.X, 90).translate((0, SKID_Y, 0))
    # скругления передней кромки и бортов — «гладко», чтобы не цепляться
    for r in (5.0, 3.0, 2.0):
        try:
            edges = [e for e in s.edges() if e.center().X < 30.0]
            s = s.fillet(r, edges)
            break
        except Exception:  # noqa: BLE001
            continue
    for x in SKID_POSTS:   # стойки скользят в плите, поджаты пружиной
        post = bd.Cylinder(3.0, PLATE_Z1 - 6.0).translate((x, 0, 6.0 + (PLATE_Z1 - 6.0) / 2))
        post = post.cut(bd.Cylinder(1.5, 14).translate((x, 0, PLATE_Z1 - 5.0)))
        s = s.fuse(post)
    s.label = "лыжа"
    s.color = "#aab4c4"
    return s


@model
def skid_posts():
    out = []
    for x in (35.0, 100.0):
        z0 = 9.0
        p = bd.Box(10, 12, PLATE_Z0 - z0).translate((x, 0, (z0 + PLATE_Z0) / 2))
        p.label = "стойка лыжи"
        p.color = "#8b98ab"
        out.append(p)
    return bd.Compound(children=out)


@model
def springs():
    """Пружины лыжи (покупаемые, Ø8 наружный, проволока 1 мм)."""
    out = []
    for x in SKID_POSTS:
        try:
            path = bd.Helix(pitch=5.0, height=30.0, radius=3.4)
            wire = bd.sweep(bd.Circle(0.5), path)
            spr = wire.translate((x, 0, 9.0))
        except Exception:  # noqa: BLE001
            spr = bd.Cylinder(4.0, 30.0).translate((x, 0, 24.0))
        spr.label = "пружина"
        spr.color = "#d0d6de"
        out.append(spr)
    return bd.Compound(children=out)


@model
def robot():
    parts = [plate().shape, motors().shape, cells().shape,
             wheel_left().shape, wheel_right().shape,
             platform().shape, camera().shape, tof().shape,
             skid().shape, springs().shape, battery_tray().shape]
    asm = bd.Compound(children=parts)
    bb = asm.bounding_box()
    assert abs(bb.max.X - bb.min.X - L) < 1.0, f"длина {bb.max.X - bb.min.X:.1f}"
    return asm


if __name__ == "__main__":
    robot()
