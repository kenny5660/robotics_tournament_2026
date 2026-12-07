#!/usr/bin/env python3
"""
Концепт «пуля»: геометрия, ход дуг, усилия, ПТО от выданного колеса.

Что считаем
-----------
1. Зазор корпуса Ø110 вдоль плавного 45°-поворота в тройнике
   (точная карта расстояний до границы свободного пространства).
2. Предельную длину корпуса: зазор vs длина.
3. Ход дуг в тройнике (зазор на шпангоутах) и в отводе 15° (наклон корпуса).
4. Усилия: тяга одного колеса, сопротивление, момент на руление, ступенька 4,9 мм.
5. ПТО «шина → барабан»: момент, скорость, время хода.
6. Бюджеты массы и времени.

Запуск:  /tmp/mplvenv/bin/python bullet_model.py
"""
import json
import math
import os

import numpy as np

import model as base

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "bullet_results.json")

R = 95.1                     # радиус просвета трубы, мм
TEE = math.radians(45.0)

# --- компоновка --------------------------------------------------------------
D_BODY = 110.0
L_BODY = 240.0
NOSE_FRAC, TAIL_FRAC = 0.30, 0.22
X_ARC_REAR = -70.0           # шпангоут с 4 дугами (45/135/225/315)
X_WHEEL = -10.0              # ось ведущего колеса
WHEEL_Y = 84.1               # центр колеса (контакт на 3 часах, y=95,1): метка свободна
X_FEELER = 85.0              # передние рулевые дуги
R_TURN = 241.5               # радиус плавного поворота (касание y=0 и y=x)
WHEEL_R, WHEEL_W = 21.6, 22.0

base.R_FIT = R

# ---------------------------------------------------------------------------
# 1. Корпус-пуля
# ---------------------------------------------------------------------------
def radius_profile(L, a, nose_frac=NOSE_FRAC, tail_frac=TAIL_FRAC):
    ln, lt = nose_frac * L, tail_frac * L

    def r(u):
        u = np.asarray(u, float)
        out = np.full(u.shape, a, float)
        m = u > (L / 2 - ln)
        t = (u[m] - (L / 2 - ln)) / ln
        out[m] = a * np.sqrt(np.clip(1.0 - t * t, 0.0, 1.0))
        m = u < (-L / 2 + lt)
        t = ((-L / 2 + lt) - u[m]) / lt
        out[m] = a * (1.0 - t)
        return out
    return r


def body_points(L, a, n_st=None, n_phi=16):
    """(u, v, w): вдоль оси, влево, вверх. Экватор (w=0) + внутренние кольца."""
    n_st = n_st or max(9, int(L / 10) + 1)
    prof = radius_profile(L, a)
    pts = [(0.0, 0.0, 0.0)]
    for u in np.linspace(-L / 2 + 1e-3, L / 2 - 1e-3, n_st):
        rr = float(prof(u))
        for phi in np.linspace(0, 2 * np.pi, n_phi, endpoint=False):
            pts.append((float(u), rr * math.cos(phi), rr * math.sin(phi)))
    return pts


def place(pts, x0, y0, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(x0 + u * c - v * s, y0 + u * s + v * c, R + w) for u, v, w in pts]


# ---------------------------------------------------------------------------
# 2. Точная карта расстояний до стенки (2D на высоте оси)
# ---------------------------------------------------------------------------
_EDT = {}


def chamfer(inside, step):
    INF = 1e9
    D = np.where(inside, INF, 0.0).astype(np.float64)
    a, b = step, step * math.sqrt(2.0)
    nx, ny = D.shape
    jj = np.arange(ny)
    for _ in range(2):
        for i in range(1, nx):
            prev = D[i - 1]
            D[i] = np.minimum(D[i], prev + a)
            D[i, 1:] = np.minimum(D[i, 1:], prev[:-1] + b)
            D[i, :-1] = np.minimum(D[i, :-1], prev[1:] + b)
            t = D[i] - a * jj
            D[i] = np.minimum.accumulate(t) + a * jj
        for i in range(nx - 2, -1, -1):
            nxt = D[i + 1]
            D[i] = np.minimum(D[i], nxt + a)
            D[i, 1:] = np.minimum(D[i, 1:], nxt[:-1] + b)
            D[i, :-1] = np.minimum(D[i, :-1], nxt[1:] + b)
            t = D[i] + a * jj
            D[i] = np.minimum.accumulate(t[::-1])[::-1] - a * jj
    return D


def build_edt(step=1.0):
    if _EDT.get("step") == step:
        return _EDT
    xs = np.arange(-500.0, 421.0, step)
    ys = np.arange(-200.0, 421.0, step)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    w = R
    d_main = np.where(X <= 320.0, w - np.abs(Y), -1e9)
    Yb = -base.S45 * X + base.C45 * Y
    Sb = base.C45 * X + base.S45 * Y
    d_branch = np.where(Sb >= 0.0, w - np.abs(Yb), -1e9)
    inside = np.maximum(d_main, d_branch) >= 0.0
    _EDT.update(step=step, xs=xs, ys=ys, D=chamfer(inside, step), mask=inside)
    return _EDT


def clear2d(X, Y):
    e = build_edt()
    xs, ys, D = e["xs"], e["ys"], e["D"]
    fi = np.round((np.asarray(X) - xs[0]) / e["step"])
    fj = np.round((np.asarray(Y) - ys[0]) / e["step"])
    inside = (fi >= 0) & (fi < len(xs)) & (fj >= 0) & (fj < len(ys))
    i = np.clip(fi.astype(int), 0, len(xs) - 1)
    j = np.clip(fj.astype(int), 0, len(ys) - 1)
    return np.where(inside, D[i, j], 0.0)


def body_clearance(pts, x0, y0, yaw):
    """Минимальный зазор по экватору (точки w=0)."""
    c, s = math.cos(yaw), math.sin(yaw)
    m = 1e9
    for u, v, w in pts:
        if abs(w) > 1e-6:
            continue
        m = min(m, float(clear2d(x0 + u * c - v * s, y0 + u * s + v * c)))
    return m


# ---------------------------------------------------------------------------
# 3. Плавный маршрут поворота
# ---------------------------------------------------------------------------
def reference_path(Rp=R_TURN, step=5.0):
    """Прямая y=0 → дуга радиуса Rp → ось ветки y=x (45°)."""
    x0 = -Rp * (1.0 - math.cos(TEE)) / math.sin(TEE)   # x, где начинается дуга
    pts, x = [], -300.0
    while x <= x0:
        pts.append((x, 0.0, 0.0))
        x += step
    ang = 0.0
    while ang <= 45.0:
        ar = math.radians(ang)
        pts.append((x0 + Rp * math.sin(ar), Rp - Rp * math.cos(ar), ang))
        ang += math.degrees(step / Rp)
    xe = x0 + Rp * math.sin(TEE)
    x = xe
    while x <= 240.0:
        pts.append((x, x, 45.0))
        x += step
    return pts


def clearance_along(pts, path):
    rows = []
    for x, y, yaw in path:
        rows.append(body_clearance(pts, x, y, math.radians(yaw)))
    k = int(np.argmin(rows))
    return {"min_mm": round(min(rows), 1), "at": [round(path[k][0], 1), round(path[k][1], 1),
                                                  round(path[k][2], 1)]}


def min_clearance(pts, path):
    return min(body_clearance(pts, x, y, math.radians(yaw)) for x, y, yaw in path)


# ---------------------------------------------------------------------------
# 4. Ход дуг: зазор на шпангоутах вдоль маршрута
# ---------------------------------------------------------------------------
def ray_gap(x0, y0, dx, dy, max_d=200.0, step=0.4):
    d = 0.0
    while d < max_d:
        if float(clear2d(x0 + dx * d, y0 + dy * d)) <= 0.0:
            return d
        d += step
    return max_d


def gaps_along_path(path, a, x_rear=X_ARC_REAR, x_front=X_FEELER):
    rows = []
    for x, y, yaw_deg in path:
        th = math.radians(yaw_deg)
        c, s = math.cos(th), math.sin(th)
        row = {"x": round(x, 1), "y": round(y, 1), "yaw": round(yaw_deg, 1)}
        for name, xl, side in (("rear_left", x_rear, +1), ("rear_right", x_rear, -1),
                               ("front_left", x_front, +1), ("front_right", x_front, -1)):
            px = x + xl * c - side * a * s
            py = y + xl * s + side * a * c
            row[name] = round(ray_gap(px, py, -side * s, side * c), 1)
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# 5. Отвод 15°: наклон корпуса
# ---------------------------------------------------------------------------
def bend():
    half = math.radians(15.0 / 2)
    shift = L_BODY / 2 * math.sin(half)
    gap0 = R - D_BODY / 2
    return {
        "tilt_deg": 7.5,
        "end_shift_mm": round(shift, 1),
        "nominal_gap_mm": round(gap0, 1),
        "gap_front_mm": round(gap0 - X_FEELER * math.sin(half), 1),
        "gap_rear_mm": round(gap0 - abs(X_ARC_REAR) * math.sin(half), 1),
        "length_limit_mm": round(2 * gap0 / math.sin(half), 0),
    }


def crotch():
    w = R
    X = (base.C45 * w - w) / base.S45
    return {"point_mm": [round(X, 1), round(w, 1)],
            "dist_from_axis_mm": round(math.hypot(X, w), 1),
            "arc_retract_mm": round(R * (1.0 / math.sin(math.radians(67.5)) - 1.0), 1)}


# ---------------------------------------------------------------------------
# 6. Усилия и ПТО
# ---------------------------------------------------------------------------
def forces():
    g, m = 9.81, 1.00
    n_wheel = 20.0
    mu = 0.8
    traction = mu * n_wheel
    f_roll = 0.03 * n_wheel
    f_arcs = 4 * 3.0 * 0.12
    f_feel = 2 * 3.0 * 0.12
    f_acc = m * 0.30
    drag = f_roll + f_arcs + f_feel + f_acc
    arm = (X_FEELER - X_ARC_REAR) / 1000.0
    t_yaw = 10.0 * arm
    t_res = 4 * 3.0 * 0.12 * R / 1000.0 + mu * n_wheel * abs(X_WHEEL - X_ARC_REAR) / 1000.0 * 0.35
    t_motor, rpm = 0.32, 55.0
    v_tire = rpm / 60 * 2 * math.pi * WHEEL_R / 1000.0
    mu_p, n_p = 0.7, 25.0
    t_pto = min(mu_p * n_p, t_motor / (WHEEL_R / 1000.0)) * WHEEL_R / 1000.0
    drum_r = 8.0
    winch = v_tire * (WHEEL_R / drum_r)
    f_step = m * g * math.tan(math.acos((WHEEL_R - 4.9) / WHEEL_R))
    return {
        "wheel_normal_N": n_wheel, "traction_N": round(traction, 1),
        "drag_N": round(drag, 2), "traction_margin": round(traction / drag, 1),
        "yaw_available_Nm": round(t_yaw, 2), "yaw_resistance_Nm": round(t_res, 2),
        "yaw_margin": round(t_yaw / t_res, 1),
        "motor_torque_Nm": t_motor, "tire_speed_m_s": round(v_tire, 3),
        "pto_torque_Nm": round(t_pto, 2), "drum_torque_Nm": round(t_pto * WHEEL_R / drum_r * 0.9, 2),
        "winch_speed_m_s": round(winch, 2), "cable_force_N": round(t_pto * WHEEL_R / drum_r * 0.9 / (drum_r / 1000.0), 0),
        "stroke_40mm_s": round(0.040 / winch, 2),
        "step_force_N": round(f_step, 1), "step_margin": round(traction / f_step, 1),
        "efficiency_pto": 0.9,
    }


def budgets():
    mass = {"корпус PETG": 200, "моторы JGY-370 ×2": 320, "аккумулятор 3S": 170,
            "электроника/камера/ToF": 90, "колесо, рычаги, дуги": 90,
            "ПТО (барабан, тяга, ролик)": 60, "провода/разъёмы": 45, "крепёж": 30}
    dry = sum(mass.values())
    v = 0.115

    def run(mm, stops, turns):
        return mm / 1000.0 / v + stops * 0.8 + turns * 1.2
    return {"mass_g": mass, "dry_mass_g": dry, "race_mass_g": dry + 80, "speed_m_s": v,
            "qual_time_s": round(run(3900, 1, 1), 1), "final_time_s": round(run(6750, 2, 3), 1),
            "time_limit_s": 120}


# ---------------------------------------------------------------------------
def main():
    a = D_BODY / 2
    path = reference_path()
    pts = body_points(L_BODY, a)

    lengths = {}
    for L in (200.0, 240.0, 280.0, 320.0, 360.0):
        lengths[str(int(L))] = round(min_clearance(body_points(L, a), path), 1)

    gaps = gaps_along_path(path, a)
    gap_stats = {}
    for k in ("rear_left", "rear_right", "front_left", "front_right"):
        v = [g[k] for g in gaps]
        gap_stats[k] = {"min": round(min(v), 1), "max": round(max(v), 1),
                        "retract_mm": round((R - a) - min(v), 1)}

    out = {
        "concept": {"diameter_mm": D_BODY, "length_mm": L_BODY,
                    "rear_arcs_x_mm": X_ARC_REAR, "wheel_x_mm": X_WHEEL,
                    "wheel_y_mm": WHEEL_Y, "wheel_contact_y_mm": R,
                    "feeler_x_mm": X_FEELER,
                    "turn_radius_mm": R_TURN},
        "clearance": {"along_path": clearance_along(pts, path), "vs_length": lengths},
        "gaps": {"stats": gap_stats, "rows": gaps},
        "bend_15deg": bend(),
        "crotch": crotch(),
        "forces": forces(),
        "budgets": budgets(),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "gaps"}, ensure_ascii=False, indent=2))
    print("gaps:", json.dumps(gap_stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
