#!/usr/bin/env python3
"""Schematic motion diagrams for the PipeRunner robot:
   top view (straight), cross-section (centering), 45-deg junction turn.
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, Polygon
from matplotlib import transforms

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")

R = 95.1
HULL = [(12, 130, 70), (24, 132, 74), (37, 134, 78), (52, 138, 80),
        (60, 140, 82), (72, 146, 100), (84, 150, 110), (96, 148, 106), (108, 136, 86)]
WHEEL_R, WHEEL_W, WHEEL_CY, WHEEL_Z = 21.6, 22.0, 25.0, 25.67
GX0, GX1, GY0, GY1, GZ0, GZ1 = 48, 62, 39, 79, 36, 56
DECK_L, DECK_W = 150.0, 110.0

BLUE = "#5c9bd6"; DARK = "#3a3a40"; ORANGE = "#f08c1e"; TEAL = "#2e7d7d"
PVC = "#e9eff3"; EDGE = "#8fa6b4"; RED = "#c0392b"; GREEN = "#2e9e4f"


def band(ax, p0, ang_deg, length, width, **kw):
    a = np.radians(ang_deg)
    u = np.array([np.cos(a), np.sin(a)])
    v = np.array([-np.sin(a), np.cos(a)])
    p0 = np.asarray(p0, float)
    pts = [p0 + v * width / 2, p0 + v * width / 2 + u * length,
           p0 - v * width / 2 + u * length, p0 - v * width / 2]
    ax.add_patch(Polygon(pts, closed=True, **kw))


def guide_rects(ax, fill, z=None):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = GX0 if sx > 0 else -GX1
            y0 = GY0 if sy > 0 else -GY1
            ax.add_patch(Rectangle((x0, y0), GX1 - GX0, GY1 - GY0,
                                   facecolor=fill, edgecolor="#a85400", lw=1.2, zorder=4))


# ---------------------------------------------------------------- Panel A
def panel_top(ax):
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((-340, -R), 680, 2 * R, facecolor=PVC, edgecolor=EDGE, lw=1.6, zorder=0))
    for y in (R, -R):
        ax.plot([-340, 340], [y, y], color=EDGE, lw=2.2, zorder=1)
    for sy in (-1, 1):
        ax.add_patch(Rectangle((-WHEEL_R, sy * WHEEL_CY - WHEEL_W / 2), 2 * WHEEL_R, WHEEL_W,
                               facecolor="none", edgecolor=DARK, lw=1.6, ls="--", zorder=3))
    guide_rects(ax, ORANGE)
    ax.add_patch(Ellipse((0, 0), DECK_L, DECK_W, facecolor=BLUE, edgecolor="#2f6a99",
                         lw=2, alpha=0.72, zorder=5))
    ax.annotate("", xy=(235, 0), xytext=(95, 0), arrowprops=dict(arrowstyle="-|>", lw=3, color=RED), zorder=6)
    ax.text(205, 12, "движение", color=RED, fontsize=11, fontweight="bold")
    ax.annotate("", xy=(-DECK_L / 2, -72), xytext=(DECK_L / 2, -72),
                arrowprops=dict(arrowstyle="<->", color="#333", lw=1))
    ax.text(0, -84, "корпус 150", ha="center", fontsize=9, color="#333")
    ax.annotate("", xy=(DECK_L / 2 + 26, -DECK_W / 2), xytext=(DECK_L / 2 + 26, DECK_W / 2),
                arrowprops=dict(arrowstyle="<->", color="#333", lw=1))
    ax.text(DECK_L / 2 + 32, 0, "110", va="center", fontsize=9, color="#333")
    ax.annotate("", xy=(-R, R + 20), xytext=(R, R + 20), arrowprops=dict(arrowstyle="<->", color="#557", lw=1))
    ax.text(0, R + 28, "труба Ø190,2", ha="center", fontsize=9, color="#557")
    ax.text(-(GX0 + GX1) / 2, GY1 + 8, "направляющие", ha="center", fontsize=8.5, color="#a85400")
    ax.text(0, -WHEEL_CY - 16, "колёса (под корпусом)", ha="center", fontsize=8, color=DARK)
    ax.set_xlim(-340, 340)
    ax.set_ylim(-R - 42, R + 44)
    ax.set_title("Вид сверху — движение по прямой", fontsize=12, fontweight="bold")
    ax.axis("off")


# ---------------------------------------------------------------- Panel B
def panel_front(ax):
    ax.set_aspect("equal")
    ax.add_patch(Circle((0, R), R, facecolor=PVC, edgecolor=EDGE, lw=2))
    right = [(h[2] / 2, h[0]) for h in HULL]
    left = [(-h[2] / 2, h[0]) for h in HULL]
    poly = right + left[::-1]
    ax.add_patch(Polygon(poly, closed=True, facecolor=BLUE, edgecolor="#2f6a99", lw=2, alpha=0.78, zorder=3))
    for sy in (-1, 1):
        ax.add_patch(Circle((sy * WHEEL_CY, WHEEL_Z), WHEEL_R, facecolor=DARK,
                            edgecolor="#111", lw=1.2, alpha=0.9, zorder=4))
    for sy in (-1, 1):
        ax.add_patch(Rectangle((sy * GY0 if sy > 0 else -GY1, GZ0), GY1 - GY0, GZ1 - GZ0,
                               facecolor=ORANGE, edgecolor="#a85400", lw=1.2, zorder=5))
    ax.add_patch(Rectangle((-10, 35), 20, 8, facecolor=TEAL, edgecolor="#1d5252", lw=1, zorder=6))
    # centering arrows
    ax.annotate("", xy=(0, 12), xytext=(0, 30), arrowprops=dict(arrowstyle="-|>", lw=1.6, color=RED))
    ax.annotate("", xy=(-GY0 - 2, 46), xytext=(-GY1 + 2, 46),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=RED))
    ax.annotate("", xy=(GY0 + 2, 46), xytext=(GY1 - 2, 46),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=RED))
    ax.text(0, -18, "труба Ø190,2", ha="center", fontsize=9, color="#557")
    ax.text(0, 92, "корпус-«лодка»\nниз 70 → палуба 110", ha="center", fontsize=8.5, color="#2f6a99")
    ax.text(WHEEL_CY - 2, WHEEL_Z, "Ø43,2", fontsize=8, color="white", ha="center", va="center")
    ax.text(GY1 + 4, (GZ0 + GZ1) / 2, "направ-\nляющая", fontsize=8, color="#a85400", va="center")
    ax.text(14, 48, "камера\n(вниз)", fontsize=8, color=TEAL, va="center")
    ax.set_xlim(-125, 135)
    ax.set_ylim(-34, 2 * R + 10)
    ax.set_title("Поперечное сечение — прижим направляющих", fontsize=12, fontweight="bold")
    ax.axis("off")


# ---------------------------------------------------------------- Panel C
def panel_junction(ax):
    ax.set_aspect("equal")
    L = 320
    band(ax, (-L, 0), 0, 2 * L, 2 * R, facecolor=PVC, edgecolor=EDGE, lw=1.6, zorder=0)
    band(ax, (0, 0), 45, 300, 2 * R, facecolor=PVC, edgecolor=EDGE, lw=1.6, zorder=0)
    ax.add_patch(Rectangle((-58, -25), 50, 50, facecolor=GREEN, edgecolor="#1f6b34", lw=1, alpha=0.9, zorder=2))
    ax.text(-33, -35, "метка", ha="center", fontsize=8.5, color="#1f6b34")
    for (cx, cy, ang, alpha) in [(-175, 0, 0, 0.30), (-60, 0, 0, 0.50),
                                 (0, 0, 22.5, 0.60), (72, 72, 45, 0.92)]:
        tr = transforms.Affine2D().rotate_deg_around(0, 0, ang) + ax.transData
        ax.add_patch(Ellipse((cx, cy), DECK_L, DECK_W, transform=tr, facecolor=BLUE,
                             edgecolor="#2f6a99", lw=1.6, alpha=alpha, zorder=3))
    ax.annotate("", xy=(98, 98), xytext=(-150, 0),
                arrowprops=dict(arrowstyle="-|>", lw=2.2, color=RED,
                                connectionstyle="arc3,rad=0.28"), zorder=6)
    ax.text(-155, -62, "траектория", color=RED, fontsize=10, fontweight="bold")
    ax.text(125, 24, "ветка 45°", fontsize=9.5, color="#557")
    ax.text(-155, 40, "прямая", fontsize=9.5, color="#557")
    ax.text(-33, 42, "тройник", fontsize=9, color="#333")
    ax.set_xlim(-300, 270)
    ax.set_ylim(-110, 250)
    ax.set_title("Поворот на 45°-тройнике по цветной метке", fontsize=12, fontweight="bold")
    ax.axis("off")


if __name__ == "__main__":
    fig = plt.figure(figsize=(15.5, 12.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.12], hspace=0.22, wspace=0.16)
    panel_top(fig.add_subplot(gs[0, 0]))
    panel_front(fig.add_subplot(gs[0, 1]))
    panel_junction(fig.add_subplot(gs[1, :]))
    fig.text(0.5, 0.012, "PipeRunner v0.2 — схема движения: корпус 150×110, колёса LEGO Ø43,2 (колея 72), "
             "4 направляющие, камера ESP32-CAM + передний ToF", ha="center", fontsize=9, color="#444")
    out = os.path.join(OUT, "fig_motion_scheme.png")
    fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)
