#!/usr/bin/env python3
"""Z-buffer render of the v0.2 robot (multi-part, color-coded)."""
import os
import struct

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "..", "cad")
FIG = os.path.join(HERE, "..", "figures")

# (file, base color)
PARTS = [
    ("v02_hull.stl", (0.36, 0.62, 0.85)),      # blue — корпус
    ("v02_skids.stl", (0.80, 0.80, 0.80)),     # grey — донные скользуны
    ("v02_wheels.stl", (0.25, 0.25, 0.28)),    # dark — колёса
    ("v02_motors.stl", (0.58, 0.60, 0.64)),    # metal — моторы/редукторы/муфты
    ("v02_guides.stl", (0.95, 0.55, 0.15)),    # orange — направляющие
    ("v02_sensors.stl", (0.20, 0.45, 0.45)),   # teal — камера + ToF
]


def load_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        buf = np.frombuffer(f.read(n * 50), dtype=np.uint8).reshape(n, 50)
    return buf[:, 12:48].copy().view("<f4").reshape(n, 3, 3)


def load_all():
    tris, cols = [], []
    for name, color in PARTS:
        t = load_stl(os.path.join(CAD, name))
        tris.append(t)
        cols.append(np.tile(np.array(color, float), (len(t), 1)))
    return np.concatenate(tris), np.concatenate(cols)


def render(tri, base, eye_dir, up_hint, out, W=1100, H=950, light=(0.4, -0.6, 0.8)):
    fwd = np.array(eye_dir, float)
    fwd /= np.linalg.norm(fwd)
    up_hint = np.array(up_hint, float)
    right = np.cross(fwd, up_hint)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    inten = 0.42 + 0.58 * np.clip(np.abs(n @ L), 0, 1)
    col = np.clip(base * inten[:, None], 0, 1)
    P = tri.reshape(-1, 3)
    u = (P @ right).reshape(-1, 3)
    v = (P @ up).reshape(-1, 3)
    d = (P @ fwd).reshape(-1, 3)
    pad = 30
    u0, u1 = u.min(), u.max()
    v0, v1 = v.min(), v.max()
    s = min((W - 2 * pad) / (u1 - u0), (H - 2 * pad) / (v1 - v0))
    px = (u - u0) * s + (W - (u1 - u0) * s) / 2
    py = H - ((v - v0) * s + (H - (v1 - v0) * s) / 2)
    zbuf = np.full((H, W), np.inf)
    img = np.ones((H, W, 3), float)
    order = np.argsort(-d.mean(axis=1))
    for i in order:
        x, y, z = px[i], py[i], d[i]
        xmin, xmax = int(max(0, np.floor(x.min()))), int(min(W - 1, np.ceil(x.max())))
        ymin, ymax = int(max(0, np.floor(y.min()))), int(min(H - 1, np.ceil(y.max())))
        if xmin > xmax or ymin > ymax:
            continue
        xs = np.arange(xmin, xmax + 1) + 0.5
        ys = np.arange(ymin, ymax + 1) + 0.5
        X, Y = np.meshgrid(xs, ys)
        x0, x1, x2 = x
        y0, y1, y2 = y
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        Z = w0 * z[0] + w1 * z[1] + w2 * z[2]
        sub = zbuf[ymin:ymax + 1, xmin:xmax + 1]
        m = inside & (Z < sub)
        if not m.any():
            continue
        sub[m] = Z[m]
        img[ymin:ymax + 1, xmin:xmax + 1][m] = col[i]
    fig, ax = plt.subplots(figsize=(W / 160, H / 160))
    ax.imshow(img, interpolation="none")
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(out, dpi=160, facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    tri, base = load_all()
    print("triangles", len(tri))
    render(tri, base, (1.2, -1.5, -1.0), (0, 0, 1), os.path.join(FIG, "fig_v02_iso.png"))
    render(tri, base, (0.0, -1.0, -0.3), (0, 0, 1), os.path.join(FIG, "fig_v02_side.png"))
    render(tri, base, (0.0, 0.0, -1.0), (0, 1, 0), os.path.join(FIG, "fig_v02_top.png"))
    render(tri, base, (-1.0, 0.0, -0.15), (0, 0, 1), os.path.join(FIG, "fig_v02_front.png"))
