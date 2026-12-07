#!/usr/bin/env python3
"""Figure set for the «bullet» concept (PNG, 170 dpi).

Run:  MPLCONFIGDIR=/tmp/mplconfig /tmp/mplvenv/bin/python bullet_figures.py
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import (Arc, Circle, FancyBboxPatch, Polygon, Rectangle)

import bullet_model as BM

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = json.load(open(os.path.join(HERE, "bullet_results.json"), encoding="utf-8"))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 9

R = 95.1
C_PIPE = "#a0522d"
C_BODY = "#9ec5e8"
C_BODY_E = "#2c5f8a"
C_ARC = "#4d4d4d"
C_WHEEL = "#333333"
C_PATCH = "#2e8b57"
C_PATH = "#d62728"
C_FEEL = "#e07b39"

A = RES["concept"]["diameter_mm"] / 2
L = RES["concept"]["length_mm"]
X_R = RES["concept"]["rear_arcs_x_mm"]
X_W = RES["concept"]["wheel_x_mm"]
X_F = RES["concept"]["feeler_x_mm"]
WHEEL_Y = RES["concept"]["wheel_y_mm"]      # контакт колеса, мм от оси


def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", p)


def prof(u):
    ln, lt = 0.30 * L, 0.22 * L
    if u > L / 2 - ln:
        t = (u - (L / 2 - ln)) / ln
        return A * math.sqrt(max(0.0, 1 - t * t))
    if u < -L / 2 + lt:
        t = ((-L / 2 + lt) - u) / lt
        return A * (1 - t)
    return A


def arc_patch(ax, ang, r_out, span=15, **kw):
    ax.add_patch(Arc((0, R), 2 * r_out, 2 * r_out, theta1=ang - span, theta2=ang + span, **kw))


# ---------------------------------------------------------------------------
# 1. Поперечное сечение
# ---------------------------------------------------------------------------
def cross_section():
    fig, ax = plt.subplots(figsize=(7.4, 6.6))
    ax.set_aspect("equal")
    ax.add_patch(Circle((0, R), R + 4.9, fill=False, lw=5.0, ec=C_PIPE, alpha=0.5, zorder=1))
    ax.add_patch(Circle((0, R), R, fill=False, lw=2.0, ec=C_PIPE, zorder=2))
    ax.add_patch(Circle((0, R), A, fc=C_BODY, ec=C_BODY_E, lw=1.8, alpha=0.55, zorder=3))

    ys = np.linspace(-25, 25, 60)
    zs = R - np.sqrt(R * R - ys ** 2)
    ax.fill_between(ys, zs, zs + 1.7, color=C_PATCH, zorder=6)
    ax.annotate("метка 50×50", xy=(0, 1), xytext=(0, -12), ha="center", fontsize=7.2,
                color="#14532d", arrowprops=dict(arrowstyle="-", lw=0.6, color="#14532d"))

    for ang in (45, 135, 225, 315):
        th = math.radians(ang)
        dx, dy = math.cos(th), math.sin(th)
        r0, r1 = A + 1.5, R - 2.5
        n = 5
        zz = []
        for i in range(n + 1):
            rr = r0 + (r1 - r0) * i / n
            off = 3.2 * ((i % 2) - 0.5)
            zz.append((dx * rr - dy * off, R + dy * rr + dx * off))
        ax.plot([p[0] for p in zz], [p[1] for p in zz], color="#999999", lw=0.9, zorder=4)
        ax.plot([dx * r0, dx * r1], [R + dy * r0, R + dy * r1], color=C_ARC, lw=1.0, zorder=4)
        arc_patch(ax, ang, r1 + 1, lw=4.4, color=C_ARC, zorder=5)

    # колесо — на 3 часах
    ax.add_patch(FancyBboxPatch((WHEEL_Y - 11, R - 21.6), 22, 43.2,
                                boxstyle="round,pad=0,rounding_size=3",
                                fc=C_WHEEL, ec="black", lw=1.0, zorder=7))
    ax.add_patch(FancyBboxPatch((WHEEL_Y - 8.4, R - 18.5), 16.8, 37,
                                boxstyle="round,pad=0,rounding_size=2.4",
                                fc="#555555", ec="none", zorder=7))
    ax.plot([WHEEL_Y - 11, WHEEL_Y + 11], [R, R], color="white", lw=1.0, zorder=8)
    ax.annotate("", xy=(R + 3, R), xytext=(WHEEL_Y + 11, R),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#b03030"), zorder=9)
    ax.text(R + 5, R + 7, "N = 20 Н", fontsize=7.5, color="#b03030")
    ax.text(WHEEL_Y, R - 33, "колесо Ø43,2\nшина LEGO", ha="center", fontsize=6.8, color="#222")

    ax.add_patch(Rectangle((-7, R - A - 6), 14, 6, fc="#6a5acd", ec="black", lw=0.7, zorder=8))
    ax.add_patch(Polygon([(-7, R - A - 6), (-26, 2), (26, 2), (7, R - A - 6)],
                         closed=True, fc="#f2d17a", alpha=0.25, ec="none", zorder=5))
    ax.annotate("камера ↓ 40 мм", xy=(-9, R - A + 1), xytext=(-40, 26), fontsize=6.8,
                color="#4a3f8f", arrowprops=dict(arrowstyle="-", lw=0.6, color="#4a3f8f"))

    # размеры
    ax.annotate("", xy=(-R - 12, 0), xytext=(-R - 12, 2 * R),
                arrowprops=dict(arrowstyle="<->", lw=1.0, color=C_PIPE))
    ax.text(-R + 2, -11, "Ø190,2", ha="center", fontsize=8.5, color=C_PIPE)
    ax.annotate("", xy=(-R + 2, R), xytext=(-A + 2, R),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="#777"))
    ax.text(-(R + A) / 2, R + 6, "40,1", ha="center", fontsize=7.5, color="#555")
    ax.annotate("", xy=(25, -9), xytext=(WHEEL_Y - 11, -9),
                arrowprops=dict(arrowstyle="<->", lw=0.9, color="#555"))
    ax.text(50, -16, "48 — метка вне колеса", ha="center", fontsize=7.2, color="#333")
    ax.text(0, 209, "4 дуги ±45°: пояс центрирования", ha="center", fontsize=8, color=C_ARC)
    ax.set_xlim(-108, 128)
    ax.set_ylim(-30, 216)
    ax.axis("off")
    save(fig, "fig_bullet_section.png")


# ---------------------------------------------------------------------------
# 2. Компоновка: бок + план
# ---------------------------------------------------------------------------
def layout():
    fig = plt.figure(figsize=(9.6, 7.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.0], hspace=0.30)

    us = np.linspace(-L / 2, L / 2, 160)
    rs = [prof(u) for u in us]
    pu = np.r_[us, us[::-1]]
    pv = np.r_[rs, [-r for r in rs[::-1]]]

    # (a) бок x-z
    a1 = fig.add_subplot(gs[0])
    a1.set_aspect("equal")
    a1.plot([-150, 152], [0, 0], color=C_PIPE, lw=3)
    a1.plot([-150, 152], [2 * R, 2 * R], color=C_PIPE, lw=3)
    a1.fill(pu, R + pv, color=C_BODY, ec=C_BODY_E, lw=1.5, alpha=0.55, zorder=3)
    a1.add_patch(Circle((X_W, R), 21.6, fc="none", ec=C_WHEEL, lw=1.3, ls=(0, (4, 2)), zorder=6))
    a1.add_patch(Circle((X_W, R), 2.5, fc=C_WHEEL, ec="none", zorder=6))
    for dy in (-1, 1):
        a1.plot([X_R - 5, X_R + 5], [R + dy * (A + 8)] * 2, color=C_ARC, lw=5,
                solid_capstyle="round", zorder=6)
    for dy in (-1, 1):
        a1.annotate("", xy=(X_F, R + dy * (A + 26)), xytext=(X_F, R + dy * (A + 2)),
                    arrowprops=dict(arrowstyle="-|>", lw=1.7, color=C_FEEL), zorder=7)
    a1.add_patch(Rectangle((-8, R - A - 6), 16, 6, fc="#6a5acd", ec="black", lw=0.6, zorder=8))
    a1.add_patch(Polygon([(-8, R - A - 6), (-26, 2), (26, 2), (8, R - A - 6)],
                         closed=True, fc="#f2d17a", alpha=0.30, ec="none", zorder=4))
    a1.annotate("", xy=(2, 2 * R - 2), xytext=(2, R + A + 2),
                arrowprops=dict(arrowstyle="<|-|>", lw=0.9, color="#2e7d32", ls=":"))
    a1.annotate("", xy=(L / 2 + 18, R), xytext=(L / 2 - 1, R),
                arrowprops=dict(arrowstyle="-|>", lw=1.1, color="#2e7d32"))
    a1.plot([-30], [R], marker="x", ms=8, color="#c62828", zorder=9)
    for x, t in ((X_R, "дуги −70"), (X_W, "колесо −10"), (X_F, "руль +85")):
        a1.plot([x, x], [-9, -17], color="#777", lw=0.7)
        a1.text(x, -26, t, ha="center", fontsize=7, color="#555")
    a1.text(-148, 2 * R + 6, "труба Ø190,2", fontsize=7.5, color=C_PIPE)
    a1.set_xlim(-152, 178)
    a1.set_ylim(-34, 2 * R + 14)
    a1.axis("off")
    a1.text(-148, 8, "колесо — привод (мотор 1); пояс дуг — центрирование;\n"
                     "руль — две дуги поворота (мотор 2)", fontsize=6.6, color="#444")
    # (b) план x-y
    a2 = fig.add_subplot(gs[1])
    a2.set_aspect("equal")
    a2.plot([-150, 152], [-R, -R], color=C_PIPE, lw=2.5)
    a2.plot([-150, 152], [R, R], color=C_PIPE, lw=2.5)
    a2.fill_between([-150, 152], -25, 25, color=C_PATCH, alpha=0.14, zorder=0)
    a2.text(-146, 30, "коридор метки |y| ≤ 25", fontsize=7, color="#14532d")
    a2.fill(pu, pv, color=C_BODY, ec=C_BODY_E, lw=1.5, alpha=0.55, zorder=3)
    a2.add_patch(Rectangle((X_W - 21.6, WHEEL_Y - 11), 43.2, 22, fc=C_WHEEL, ec="black",
                           lw=0.9, alpha=0.85, zorder=6))
    a2.annotate("колесо", xy=(X_W, WHEEL_Y - 12), xytext=(X_W - 62, 62),
                fontsize=7, color="#222", arrowprops=dict(arrowstyle="-|>", lw=0.8, color="#555"))
    for dy in (1, -1):
        a2.annotate("", xy=(X_F + 10, dy * (R - 3)), xytext=(X_F, dy * (A + 4)),
                    arrowprops=dict(arrowstyle="-|>", lw=1.6, color=C_FEEL), zorder=8)
    a2.text(X_F + 16, R + 10, "рулевые дуги", fontsize=7, color=C_FEEL, ha="center")
    a2.set_xlim(-152, 178)
    a2.set_ylim(-128, 118)
    a2.axis("off")
    save(fig, "fig_bullet_layout.png")


# ---------------------------------------------------------------------------
# 3. Тройник 45°: маршрут и позы
# ---------------------------------------------------------------------------
def tee():
    fig, ax = plt.subplots(figsize=(9.2, 5.8))
    ax.set_aspect("equal")
    e = BM.build_edt()
    xs, ys, mask = e["xs"], e["ys"], e["mask"]
    ax.contourf(xs, ys, mask.T.astype(float), levels=[0.5, 1.5], colors=["#fdf6ef"])
    ax.contour(xs, ys, mask.T.astype(float), levels=[0.5], colors=[C_PIPE], linewidths=2.0)

    ax.add_patch(Rectangle((-260, -60), 120, 120, fill=False, ec="#1f6feb", lw=1.4, ls="--"))
    ax.add_patch(Rectangle((-225, -25), 50, 50, color=C_PATCH, alpha=0.85, zorder=4))
    ax.text(-200, -78, "отверстие 120×120", ha="center", fontsize=7, color="#1f6feb")
    ax.text(-200, 0, "метка", ha="center", va="center", fontsize=6.8, color="white", zorder=5)

    path = np.array([(x, y) for x, y, _ in BM.reference_path() if x <= 170])
    ax.plot(path[:, 0], path[:, 1], color=C_PATH, lw=1.8, zorder=6)
    ax.text(74, 116, "ось корпуса", color=C_PATH, fontsize=7, rotation=45)

    us = np.linspace(-L / 2, L / 2, 80)
    pu = np.r_[us, us[::-1]]
    pv = np.r_[[prof(t) for t in us], [-prof(t) for t in us[::-1]]]
    for x, y, yaw in [(-190, 0, 0), (-40, 10, 10), (20, 32, 27), (78, 78, 45)]:
        th = math.radians(yaw)
        c, s = math.cos(th), math.sin(th)
        ax.fill(x + pu * c - pv * s, y + pu * s + pv * c, color=C_BODY, alpha=0.26,
                ec=C_BODY_E, lw=1.1, zorder=5)

    x0, y0, th0 = -40, 10, 10
    th = math.radians(th0)
    px = x0 + X_F * math.cos(th) + 55 * math.sin(th)
    py = y0 + X_F * math.sin(th) - 55 * math.cos(th)
    ax.annotate("", xy=(px - 4, -90), xytext=(px, py),
                arrowprops=dict(arrowstyle="-|>", lw=1.8, color=C_FEEL), zorder=8)
    ax.plot([px - 4, px - 4], [-90, -80], color=C_FEEL, lw=4.5, solid_capstyle="round", zorder=8)
    ax.text(px + 8, -70, "рулевая дуга\nупирается в стенку", fontsize=7, color=C_FEEL)

    ax.plot([-39.4], [95.1], marker="o", ms=6, color="#c62828", zorder=9)
    ax.annotate("клин 135° — кромка горловины", xy=(-39.4, 95.1), xytext=(-160, 168),
                fontsize=7.5, color="#c62828",
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color="#c62828"))
    ax.text(-292, -80, "вход", fontsize=8)
    ax.text(238, 52, "ветка 45°", fontsize=8, color=C_PIPE, rotation=45)
    ax.text(-292, 100, "прямая труба", fontsize=8, color=C_PIPE)
    ax.plot([320, 320], [-95, 95], color="#5d4037", lw=6)
    ax.text(312, -30, "заглушка", fontsize=7.5, color="#5d4037", rotation=90, ha="right")
    ax.text(-60, -110, "минимальный зазор корпуса по маршруту — 30,7 мм",
            fontsize=7.5, color="#333", ha="left")
    ax.set_xlim(-300, 330)
    ax.set_ylim(-112, 205)
    ax.axis("off")
    save(fig, "fig_bullet_tee.png")


# ---------------------------------------------------------------------------
# 4. Ход дуг
# ---------------------------------------------------------------------------
def gaps_fig():
    rows = RES["gaps"]["rows"]
    xs = [r["x"] for r in rows]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.8, 4.2),
                                 gridspec_kw={"width_ratios": [1.6, 1.0], "wspace": 0.42})
    for k, lab, col in (("front_right", "передняя правая (рулевая)", C_FEEL),
                        ("rear_right", "задняя правая", "#7f7f7f"),
                        ("front_left", "передняя левая", "#2c7fb8"),
                        ("rear_left", "задняя левая", "#1f4e79")):
        y = np.minimum([r[k] for r in rows], 120)
        a1.plot(xs, y, lw=1.8, color=col, label=lab)
    a1.axhline(40.1, color="#999", lw=0.8, ls=":")
    a1.text(-248, 42.5, "номинал 40,1", fontsize=7, color="#666")
    a1.axhspan(40.1, 75, color=C_FEEL, alpha=0.10)
    a1.text(-246, 79, "рабочий ход рулевой дуги (до 75 мм)", fontsize=7, color=C_FEEL)
    a1.axvline(-39.4, color="#c62828", lw=0.8, ls="--")
    a1.text(-35, 12, "кромка\nгорловины", fontsize=6.8, color="#c62828")
    a1.set_xlabel("x корпуса, мм")
    a1.set_ylabel("зазор от шпангоута до стенки, мм")
    a1.set_ylim(0, 128)
    a1.set_xlim(-250, 190)
    a1.legend(fontsize=7, loc="upper right", framealpha=0.95)
    a1.grid(alpha=0.25)
    a1.text(-246, 116, "выше 120 — дуга стенки не достаёт", fontsize=6.5, color="#777")

    items = [("клин горловины", 7.8, "#c62828"),
             ("тройник 45°", 6.9, "#7f7f7f"),
             ("отвод 15°", 15.7, "#1f4e79"),
             ("люфт + запас", 10.0, "#aaaaaa")]
    for i, (nm, v, col) in enumerate(items):
        a2.barh(i, v, color=col, alpha=0.85, height=0.6)
        a2.text(v + 0.5, i, f"{v:.1f}", va="center", fontsize=8)
        a2.text(-0.4, i, nm, va="center", ha="right", fontsize=7.5)
    a2.axvline(25, color="#333", lw=1.0, ls="--")
    a2.text(25.5, 3.35, "проектный\nход 25 мм", fontsize=7)
    a2.set_xlabel("требуемый ход дуги, мм")
    a2.set_xlim(-14, 33)
    a2.set_ylim(-0.6, 3.9)
    a2.set_yticks([])
    a2.grid(axis="x", alpha=0.25)
    save(fig, "fig_bullet_arcs.png")


# ---------------------------------------------------------------------------
# 5. Механика ПТО
# ---------------------------------------------------------------------------
def pto():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.0, 3.9),
                                 gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.18})
    a1.set_xlim(0, 100)
    a1.set_ylim(0, 52)
    a1.axis("off")

    boxes = [(9, "мотор 2\nJGY-370\n0,32 Н·м"),
             (29, "колесо\nØ43,2\nшина LEGO"),
             (50, "барабан\nØ16"),
             (69, "трос →\nкачалка"),
             (88, "рулевые\nдуги")]
    for x, txt in boxes:
        a1.add_patch(FancyBboxPatch((x - 7.4, 24), 14.8, 15,
                                    boxstyle="round,pad=0.5,rounding_size=2",
                                    fc="#eef3f8", ec="#2c5f8a", lw=1.1))
        a1.text(x, 31.5, txt, ha="center", va="center", fontsize=7.2)
    for x0, x1, lab, dy in ((16.4, 21.4, "", 0), (36.4, 42.6, "µN\n17,5 Н", 0),
                            (57.4, 61.6, "0,78\nН·м", 0), (76.4, 80.6, "", 0)):
        a1.annotate("", xy=(x1, 31.5), xytext=(x0, 31.5),
                    arrowprops=dict(arrowstyle="-|>", lw=1.3, color="#333"))
        if lab:
            a1.text((x0 + x1) / 2, 41.5, lab, ha="center", fontsize=6.6, color="#333")
    a1.text(50, 18, "шина прижата к барабану N = 25 Н: момент 0,32 Н·м,",
            ha="center", fontsize=7)
    a1.text(50, 13.5, "ход 40 мм за 0,12 с; проскальзывание = предохранитель",
            ha="center", fontsize=7)
    a1.text(50, 6.5, "червяк JGY-370 самотормозящий — дуга держится без тока",
            ha="center", fontsize=6.8, color="#555")

    # качалка
    a2.set_aspect("equal")
    a2.axis("off")
    a2.add_patch(Circle((0, 0), 70, fill=False, ec=C_PIPE, lw=2.0))
    a2.add_patch(Circle((0, 0), 52, fc=C_BODY, ec=C_BODY_E, lw=1.4, alpha=0.6))
    a2.plot([-52, 52], [0, 0], color="#444", lw=1.1, ls="--")
    a2.add_patch(Circle((0, 0), 2.4, fc="white", ec="#444", zorder=6))
    a2.text(0, -10, "качалка", fontsize=7, ha="center", color="#444")
    # правая выдвинута, левая убрана
    a2.plot([52, 74], [0, 0], color=C_FEEL, lw=5, solid_capstyle="round", zorder=5)
    a2.plot([-52, -66], [0, 0], color="#2c7fb8", lw=5, solid_capstyle="round", zorder=5)
    a2.annotate("", xy=(86, 0), xytext=(64, 0),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=C_FEEL))
    a2.text(80, 11, "упор в\nстенку", fontsize=7, color=C_FEEL, ha="center")
    a2.annotate("", xy=(-80, 0), xytext=(-60, 0),
                arrowprops=dict(arrowstyle="<|-", lw=1.4, color="#2c7fb8"))
    a2.text(-74, 10, "убрана", fontsize=7, color="#2c7fb8", ha="center")
    a2.annotate("", xy=(0, 16), xytext=(0, 3),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#444"))
    a2.text(4, 18, "сдвиг качалки\n±30 мм", fontsize=7, color="#444")
    a2.set_xlim(-92, 100)
    a2.set_ylim(-66, 66)
    save(fig, "fig_bullet_pto.png")


if __name__ == "__main__":
    cross_section()
    layout()
    tee()
    gaps_fig()
    pto()
