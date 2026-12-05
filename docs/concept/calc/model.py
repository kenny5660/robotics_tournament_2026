#!/usr/bin/env python3
"""
Geometric feasibility + budgets for the pipe robot concept.

Model
-----
straight pipe : horizontal cylinder, ID 190.2 mm (R = 95.1 mm)
45 deg tee    : union of two horizontal cylinders of the same radius, branch
                at +45 deg in the horizontal plane (sharp crotch, no fillet)
robot hull    : stack of horizontal ELLIPSES (boat-hull plan).  The ellipse is
                the key trick: a sharp-cornered rectangle of the same size
                cannot yaw 45 deg in a 190 mm pipe, an ellipse can.

A pose (x, y, yaw) is valid when every sampled hull point lies in the free
space (main strip OR branch strip) with a clearance `margin`.

Run:  MPLCONFIGDIR=/tmp/mplconfig /tmp/mplvenv/bin/python model.py
"""
import json
import math
import os
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results.json")

# ----------------------------------------------------------------------------
# 1. Constants (regulation + fittings)
# ----------------------------------------------------------------------------
R = 95.1                     # inner radius of the straight pipe, mm
R_FIT = R                    # fitting bore radius (unknown -> sensitivity)
PIPE_L = 1200.0
PIPE_WALL = 4.9
HOLE = 120.0
HOLE_EDGE_OFFSET = 100.0
PATCH = 50.0
BEND_DEG = 15.0
TEE_DEG = 45.0
PLUG_X = 320.0               # modelled plug face, mm from junction centre
C45 = math.cos(math.radians(TEE_DEG))
S45 = math.sin(math.radians(TEE_DEG))

# hull layers: z, length, width (plan = ellipse -> boat hull)
# v0.2: bottom lengthened to house the 124 mm nose-to-nose drive (JGY-370,
# 42 mm wheel->flange stack, shaft 15 mm from reducer nose).
HULL = [
    (12.0, 130.0, 70.0),     # bottom plate (narrow: pipe chord is narrow here)
    (24.0, 132.0, 74.0),
    (37.0, 134.0, 78.0),     # waist: motor bay / battery
    (52.0, 138.0, 80.0),
    (60.0, 140.0, 82.0),     # tub top
    (72.0, 146.0, 100.0),    # deck underside (above wheel top)
    (84.0, 150.0, 110.0),    # deck, widest point (where the pipe is widest)
    (96.0, 148.0, 106.0),
    (108.0, 136.0, 86.0),    # top
]

WHEEL_R = 21.6                             # LEGO 43.2 x 22
WHEEL_W = 22.0
WHEEL_Y = 25.0                            # wheel centre plane, mm
WHEEL_CONTACT_Y = WHEEL_Y + WHEEL_W / 2   # outer-edge contact line = 36 mm
WHEEL_CONTACT_Z = R - math.sqrt(R * R - WHEEL_CONTACT_Y ** 2)
WHEEL_AXLE_Z = WHEEL_CONTACT_Z + math.sqrt(WHEEL_R ** 2 - (WHEEL_W / 2) ** 2)


def half_width(z, r=R):
    """Half chord of the pipe's horizontal section at height z."""
    return math.sqrt(max(0.0, r * r - (z - r) ** 2))


# ----------------------------------------------------------------------------
# 2. Free space
# ----------------------------------------------------------------------------
def free_depth(X, Y, z, margin=0.0, plug_x=PLUG_X):
    """Depth inside the union of the two pipe strips (<=0: outside)."""
    w = half_width(z, R_FIT) - margin
    d_main = np.where(X <= plug_x, w - np.abs(Y), -1e9)
    Yb = -S45 * X + C45 * Y
    Sb = C45 * X + S45 * Y
    d_branch = np.where(Sb >= 0.0, w - np.abs(Yb), -1e9)
    return np.maximum(d_main, d_branch)


def hull_points(n_theta=48, n_int=24):
    """Boundary + interior samples of every hull layer (elliptical plan)."""
    pts = [(z, 0.0, 0.0) for z, _, _ in HULL]
    for z, L, W in HULL:
        for t in np.linspace(0, 2 * np.pi, n_theta, endpoint=False):
            pts.append((z, L / 2 * np.cos(t), W / 2 * np.sin(t)))
        for t in np.linspace(0, 2 * np.pi, n_int, endpoint=False):
            pts.append((z, L / 4 * np.cos(t), W / 4 * np.sin(t)))
    return pts


def valid_grid(margin, xs, ys, thetas, pts=None):
    pts = pts or hull_points()
    nx, ny, nt = len(xs), len(ys), len(thetas)
    ok = np.ones((nx, ny, nt), dtype=bool)
    Xg, Yg = np.meshgrid(xs, ys, indexing="ij")
    for it, th in enumerate(thetas):
        c, s = math.cos(th), math.sin(th)
        for z, u, v in pts:
            X = Xg + u * c - v * s
            Y = Yg + u * s + v * c
            ok[:, :, it] &= (free_depth(X, Y, z, margin) >= 0.0)
    return ok


def bfs(ok, xs, ys, thetas, start, goal_s, goal_theta):
    nx, ny, nt = ok.shape
    si = (int(np.argmin(np.abs(xs - start[0]))),
          int(np.argmin(np.abs(ys - start[1]))),
          int(np.argmin(np.abs(thetas - start[2]))))
    if not ok[si]:
        return None
    prev = np.full((nx, ny, nt, 3), -1, dtype=np.int32)
    seen = np.zeros((nx, ny, nt), dtype=bool)
    seen[si] = True
    q = deque([si])
    goal = None
    while q:
        i, j, k = q.popleft()
        if abs(thetas[k] - goal_theta) < 1e-9:
            S = C45 * xs[i] + S45 * ys[j]
            if S >= goal_s:
                goal = (i, j, k)
                break
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for dk in (-1, 0, 1):
                    if di == 0 and dj == 0 and dk == 0:
                        continue
                    a, b, c = i + di, j + dj, k + dk
                    if not (0 <= a < nx and 0 <= b < ny and 0 <= c < nt):
                        continue
                    if seen[a, b, c] or not ok[a, b, c]:
                        continue
                    seen[a, b, c] = True
                    prev[a, b, c] = (i, j, k)
                    q.append((a, b, c))
    if goal is None:
        return None
    path, cur = [], goal
    while cur != (-1, -1, -1):
        path.append(cur)
        p = prev[cur]
        cur = (int(p[0]), int(p[1]), int(p[2]))
    path.reverse()
    pts = [(float(xs[i]), float(ys[j]), float(math.degrees(thetas[k])))
           for i, j, k in path]
    out = pts[::2]
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def make_grid():
    xs = np.arange(-260, 281, 10.0)
    ys = np.arange(-80, 241, 10.0)
    thetas = np.radians(np.arange(0, 46, 5.0))
    return xs, ys, thetas


def max_feasible_margin(r_fit=R, lo=0.0, hi=14.0, iters=7):
    global R_FIT
    R_FIT = r_fit
    xs, ys, thetas = make_grid()
    start = (-250.0, 0.0, 0.0)
    gth = math.radians(45.0)
    best, path = None, None
    for _ in range(iters):
        mid = (lo + hi) / 2
        ok = valid_grid(mid, xs, ys, thetas)
        p = bfs(ok, xs, ys, thetas, start, 200.0, gth)
        if p is not None:
            best, path = mid, p
            lo = mid
        else:
            hi = mid
    return best, path


def path_clearance(path, step=5.0):
    """Min wall clearance along a densified path; returns (min, per-zone)."""
    dense = []
    for a, b in zip(path[:-1], path[1:]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for i in range(n):
            t = i / n
            dense.append((a[0] + (b[0] - a[0]) * t,
                          a[1] + (b[1] - a[1]) * t,
                          math.radians(a[2] + (b[2] - a[2]) * t)))
    dense.append((path[-1][0], path[-1][1], math.radians(path[-1][2])))
    pts = hull_points(48, 0)   # boundary only: min depth is on the boundary
    rows = []
    for x, y, th in dense:
        c, s = math.cos(th), math.sin(th)
        dmin = 1e9
        for z, u, v in pts:
            d = float(free_depth(np.array([x + u * c - v * s]),
                                 np.array([y + u * s + v * c]), z, 0.0))
            if d < dmin:
                dmin = d
        rows.append((x, dmin))
    return {
        "min_mm": round(min(d for _, d in rows), 2),
        "straight_mm": round(min(d for x, d in rows if x < -5), 2),
        "turn_mm": round(min(d for x, d in rows if -5 <= x <= 100), 2),
        "branch_mm": round(min(d for x, d in rows if x > 100), 2),
    }


def straight_yaw_limit():
    out = []
    for z, L, W in HULL:
        w = half_width(z)
        best = 0.0
        for deg in np.arange(0, 90.5, 0.5):
            th = math.radians(deg)
            sup = math.sqrt((L / 2) ** 2 * math.sin(th) ** 2 +
                            (W / 2) ** 2 * math.cos(th) ** 2)
            if sup <= w:
                best = deg
            else:
                break
        out.append({"z": z, "L": L, "W": W, "half_chord": round(w, 2),
                    "max_yaw_deg": best})
    return out


# ----------------------------------------------------------------------------
# 3. Budgets
# ----------------------------------------------------------------------------
def budgets():
    mass_kg = 1.10
    mu_roll, accel, v_cruise, g = 0.045, 0.40, 0.18, 9.81
    wheel_r = WHEEL_R / 1000.0
    f = mass_kg * g * mu_roll + mass_kg * accel + 0.40
    torque_total = f * wheel_r
    mu_pad, n_pad, r_pad = 0.10, mass_kg * g * 0.35, 0.050
    t_yaw_pads = 2 * mu_pad * n_pad * r_pad
    mu_lat, n_wheel = 0.60, mass_kg * g * 0.65 / 2
    t_yaw_wheels = 2 * mu_lat * n_wheel * (WHEEL_CONTACT_Y / 1000.0) * 0.6
    t_yaw = t_yaw_pads + t_yaw_wheels
    rpm = v_cruise / (2 * math.pi * wheel_r) * 60
    p_mot = 2 * (torque_total / 2) * (v_cruise / wheel_r)
    p_elec, t_run = 1.0, 120.0
    e_wh = (p_mot + p_elec) * t_run / 3600.0

    def track(n_pipes, n_fit, fit_len=150.0):
        return n_pipes * PIPE_L + n_fit * fit_len

    def run_time(length_mm, stops, turns):
        return (length_mm / 1000.0) / v_cruise + stops * 0.4 + turns * 1.4

    qual_len, fin_len = track(3, 2), track(5, 5)
    return {
        "mass_assumed_kg": mass_kg,
        "cruise_speed_m_s": v_cruise,
        "accel_m_s2": accel,
        "wheel_radius_mm": WHEEL_R,
        "rolling_force_N": round(f, 3),
        "wheel_torque_total_Nm": round(torque_total, 4),
        "wheel_torque_each_Nm": round(torque_total / 2, 4),
        "yaw_scrub_torque_Nm": round(t_yaw, 4),
        "wheel_rpm_at_cruise": round(rpm, 1),
        "motor_power_W": round(p_mot, 3),
        "elec_power_W": p_elec,
        "energy_2min_Wh": round(e_wh, 3),
        "qual_track_mm": qual_len,
        "final_track_mm": fin_len,
        "qual_time_s": round(run_time(qual_len, 3, 1), 1),
        "final_time_s": round(run_time(fin_len, 9, 5), 1),
        "time_limit_s": 120,
    }


# ----------------------------------------------------------------------------
# 4. Main
# ----------------------------------------------------------------------------
def main():
    global R_FIT
    R_FIT = R
    margin, path = max_feasible_margin(R, 0.0, 14.0, 7)
    clear = path_clearance(path) if path else None

    yaw = straight_yaw_limit()
    cross = [{"z_mm": z, "hull_width_mm": W, "pipe_chord_mm": round(2 * half_width(z), 2),
              "clearance_each_side_mm": round(half_width(z) - W / 2, 2)}
             for z, _, W in HULL]

    sens = []
    for rf in (95.1, 93.0, 91.0, 89.0):
        m, p = max_feasible_margin(rf, 0.0, 14.0, 7)
        sens.append({"fitting_radius_mm": rf,
                     "max_margin_mm": None if m is None else round(m, 2),
                     "feasible": m is not None})
    R_FIT = R

    out = {
        "constants": {
            "pipe_inner_diameter_mm": 2 * R, "pipe_length_mm": PIPE_L,
            "hole_mm": HOLE, "hole_edge_offset_mm": HOLE_EDGE_OFFSET,
            "patch_mm": PATCH, "bend_deg": BEND_DEG, "tee_deg": TEE_DEG,
        },
        "hull": {"layers": [{"z": z, "L": L, "W": W} for z, L, W in HULL],
                 "length_mm": max(l for _, l, _ in HULL),
                 "width_mm": max(w for _, _, w in HULL),
                 "height_mm": max(z for z, _, _ in HULL)},
        "cross_section": cross,
        "straight_yaw": yaw,
        "straight_yaw_limit_deg": min(y["max_yaw_deg"] for y in yaw),
        "wheel": {"radius_mm": WHEEL_R, "width_mm": WHEEL_W,
                  "centre_y_mm": WHEEL_Y, "contact_y_mm": WHEEL_CONTACT_Y,
                  "contact_z_mm": round(WHEEL_CONTACT_Z, 2),
                  "axle_z_mm": round(WHEEL_AXLE_Z, 2)},
        "junction": {
            "feasible": path is not None,
            "max_margin_mm": None if margin is None else round(margin, 2),
            "clearance": clear,
            "path": path,
        },
        "sensitivity_fitting_radius": sens,
        "budget": budgets(),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: out[k] for k in
                      ("junction", "sensitivity_fitting_radius", "budget")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
