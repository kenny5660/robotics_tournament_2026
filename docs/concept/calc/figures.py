#!/usr/bin/env python3
"""Figures for the robot concept (PNG, 160 dpi).

Run:  MPLCONFIGDIR=/tmp/mplconfig /tmp/mplvenv/bin/python figures.py
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 9
C_PIPE = "#a0522d"
C_HULL = "#9ec5e8"
C_HULL_E = "#2c5f8a"
C_WHEEL = "#333333"
C_PATCH = "#2e8b57"
C_PATH = "#d62728"
C_DECK = "#f2c14e"


def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", p)


# ---------------------------------------------------------------------------
# 1. Cross-section
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# 1. Cross-section
# ---------------------------------------------------------------------------
def cross_section():
    R = 95.1
    layers = RES["hull"]["layers"]
    wheel = RES["wheel"]
    fig, ax = plt.subplots(figsize=(7.6, 6.6))
    ax.add_patch(Circle((0, R), R, fill=False, lw=2.0, ec=C_PIPE, zorder=2))
    ax.add_patch(Circle((0, R), R + 4.9, fill=False, lw=5.0, ec=C_PIPE, alpha=0.55, zorder=1))
    right = [(l["W"] / 2, l["z"]) for l in layers]
    left = [(-l["W"] / 2, l["z"]) for l in reversed(layers)]
    ax.add_patch(Polygon(right + left, closed=True, fc=C_HULL, ec=C_HULL_E,
                         lw=1.8, alpha=0.35, zorder=3))
    for s in (-1, 1):
        ax.add_patch(FancyBboxPatch((s * wheel["centre_y_mm"] - 10, wheel["axle_z_mm"] - 30),
                                    20, 60, boxstyle="round,pad=0,rounding_size=6",
                                    fc=C_WHEEL, ec="black", lw=0.8, zorder=4))
        ax.add_patch(Circle((s * wheel["centre_y_mm"], wheel["axle_z_mm"]), 3.5,
                            fc="white", ec="black", lw=0.7, zorder=5))
        ax.add_patch(Rectangle((s * 36 - 4, 7.1), 8, 5, fc="#7f7f7f", ec="black", lw=0.6, zorder=5))
    # patch follows the pipe floor
    ys = [i * 25 / 20 for i in range(-20, 21)]
    zs = [R - math.sqrt(R * R - y * y) for y in ys]
    ax.fill_between(ys, zs, [z + 2 for z in zs], color=C_PATCH, zorder=6)
    ax.add_patch(Rectangle((-6, 12.5), 12, 3, fc="#8e44ad", ec="black", lw=0.6, zorder=7))
    # labels
    ax.text(0, 206, "Ø190,2 (R = 95,1)", ha="center", fontsize=9, color=C_PIPE)
    ax.text(0, 119, "корпус-«лодка», палуба 110", ha="center", fontsize=8, color=C_HULL_E)
    ax.annotate("колесо Ø60", xy=(37, 58), xytext=(58, 70), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("датчик\nцвета", xy=(0, 16.4), xytext=(0, 25), fontsize=6.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.text(0, 6.2, "метка", ha="center", fontsize=6.5, color="#14532d")
    ax.annotate("", xy=(36, -6), xytext=(-36, -6),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1f4e79"))
    ax.text(0, -11, "колея 72", ha="center", fontsize=8, color="#1f4e79")

    ax.set_xlim(-110, 110)
    ax.set_ylim(-20, 212)
    ax.set_aspect("equal")
    ax.set_xlabel("y, мм (поперёк трубы)")
    ax.set_ylabel("z, мм (от нижней точки трубы)")
    ax.set_title("Поперечное сечение: труба Ø190,2 и корпус-«лодка»")
    ax.grid(alpha=0.2)
    save(fig, "fig_cross_section.png")


# ---------------------------------------------------------------------------
# 2. Hull profile
# ---------------------------------------------------------------------------
def hull_profile():
    cs = RES["cross_section"]
    yaw = RES["straight_yaw"]
    z = [c["z_mm"] for c in cs]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    a1.plot(z, [c["pipe_chord_mm"] for c in cs], "o-", color=C_PIPE, label="проход трубы W(z)")
    a1.plot(z, [c["hull_width_mm"] for c in cs], "s-", color=C_HULL_E, label="ширина корпуса")
    a1.fill_between(z, [c["hull_width_mm"] for c in cs], [c["pipe_chord_mm"] for c in cs],
                    color="#cfe8c8", alpha=0.6, label="запас")
    a1.set_xlabel("z, мм")
    a1.set_ylabel("ширина, мм")
    a1.set_title("Ширина корпуса и проход трубы")
    a1.legend(fontsize=8)
    a1.grid(alpha=0.25)
    a2.barh([y["z"] for y in yaw], [y["max_yaw_deg"] for y in yaw], height=6,
            color="#5b8db8", edgecolor="black", lw=0.4)
    a2.axvline(45, color=C_PATH, ls="--", lw=1.2)
    a2.text(46, 12, "45° (тройник)", color=C_PATH, fontsize=8, rotation=90, va="bottom")
    a2.set_xlabel("макс. рыскание в прямой трубе, °")
    a2.set_ylabel("z, мм")
    a2.set_title("Запас на поворот по высоте (эллиптический план)")
    a2.set_xlim(0, 90)
    a2.grid(alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_hull_profile.png")


# ---------------------------------------------------------------------------
# 3. 45 deg tee plan
# ---------------------------------------------------------------------------
def junction():
    R = 95.1
    path = RES["junction"]["path"]
    fig, ax = plt.subplots(figsize=(8.6, 7.8))
    ang = math.radians(45)
    d = (math.cos(ang), math.sin(ang))
    # branch wall lines y = x + c intersect the main wall y = R at x = R - c
    c_top = R / math.sin(ang)               # +n wall: y = x + c_top
    x_top = R - c_top                        # -39.4
    x_bot = R + c_top                        # 229.6
    plug_x = 320
    ax.plot([-300, x_top], [R, R], color=C_PIPE, lw=3.5)
    ax.plot([x_bot, plug_x], [R, R], color=C_PIPE, lw=3.5)
    ax.plot([-300, plug_x], [-R, -R], color=C_PIPE, lw=3.5)
    ax.plot([plug_x, plug_x], [-R, R], color="#7f7f7f", lw=9)
    ax.text(plug_x + 8, 0, "заглушка", rotation=90, va="center", fontsize=8)
    ax.plot([x_top, x_top + 330 * d[0]], [R, R + 330 * d[1]], color=C_PIPE, lw=3.5)
    ax.plot([x_bot, x_bot + 330 * d[0]], [R, R + 330 * d[1]], color=C_PIPE, lw=3.5)
    ax.text(60, 250, "45°", fontsize=12, color=C_PIPE, rotation=45)
    L, W = 150, 110
    for i, (x, y, th) in enumerate(path):
        if i % 4 == 0 or i == len(path) - 1:
            ax.add_patch(Ellipse((x, y), L, W, angle=th, fill=False,
                                 ec="#2c5f8a", lw=0.8, alpha=0.55))
            ax.add_patch(Ellipse((x, y), 96, 68, angle=th, fill=False,
                                 ec="#2c5f8a", lw=0.7, ls="--", alpha=0.55))
    ax.plot([p[0] for p in path], [p[1] for p in path], "-", color=C_PATH, lw=2.2,
            label="путь (расчёт)")
    ax.plot([p[0] for p in path], [p[1] for p in path], "o", color=C_PATH, ms=3)
    ax.plot(0, 0, "k*", ms=11, zorder=8)
    ax.text(6, -12, "ось тройника", fontsize=8)
    ax.axhline(0, color="0.6", lw=0.6, ls=":")
    ax.axvline(0, color="0.6", lw=0.6, ls=":")
    ax.set_xlim(-300, 360)
    ax.set_ylim(-130, 330)
    ax.set_aspect("equal")
    ax.set_xlabel("x, мм")
    ax.set_ylabel("y, мм")
    ax.set_title("45°-тройник, план: корпус 150×110 (палуба) и 96×68 (низ, штрих)\n"
                 f"минимальный зазор ≥ {RES['junction']['clearance']['min_mm']:.1f} мм")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.15)
    save(fig, "fig_junction.png")


# ---------------------------------------------------------------------------
# 4. Qualification track (to scale)
# ---------------------------------------------------------------------------
def _pipe_seg(ax, a, ang, length, patch=None, patch_t=None):
    b = (a[0] + length * math.cos(ang), a[1] + length * math.sin(ang))
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#e8c9a8", lw=13, solid_capstyle="butt", zorder=1)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=C_PIPE, lw=1.0, zorder=2)
    for t in (100 + 60, 1200 - 100 - 60):
        x = a[0] + t * math.cos(ang)
        y = a[1] + t * math.sin(ang)
        ax.add_patch(Rectangle((x - 12, y - 12), 24, 24, angle=math.degrees(ang),
                               fc="white", ec="black", lw=0.8, zorder=3))
        if patch and abs(t - patch_t) < 1:
            ax.add_patch(Rectangle((x - 7, y - 7), 14, 14, angle=math.degrees(ang),
                                   fc=patch, ec="black", lw=0.5, zorder=4))
    return b


def track():
    fig, ax = plt.subplots(figsize=(12.5, 4.4))
    a15 = math.radians(15)
    a60 = math.radians(-30)
    def seg(p, ang, length):
        return (p[0] + length * math.cos(ang), p[1] + length * math.sin(ang))
    p0 = (0, 0)
    p1 = _pipe_seg(ax, p0, 0, 1200, patch="#2e8b57", patch_t=1040)
    f1 = seg(p1, 0, 150)
    ax.plot([p1[0], f1[0]], [p1[1], f1[1]], color=C_PIPE, lw=1.0, zorder=2)
    p2 = _pipe_seg(ax, f1, a15, 1200, patch="#1f6fd1", patch_t=1040)
    f2 = seg(p2, a15, 150)
    ax.plot([p2[0], f2[0]], [p2[1], f2[1]], color=C_PIPE, lw=1.0, zorder=2)
    stub = seg(f2, a15, 120)
    ax.plot([f2[0], stub[0]], [f2[1], stub[1]], color="#e8c9a8", lw=13, solid_capstyle="butt", zorder=1)
    ax.plot([f2[0], stub[0]], [f2[1], stub[1]], color=C_PIPE, lw=1.0, zorder=2)
    ax.plot(stub[0], stub[1], "X", color="black", ms=9, zorder=5)
    p3 = _pipe_seg(ax, f2, a60, 1200)
    ax.text(600, 70, "Труба 1 (1200)", ha="center", fontsize=8)
    ax.text(p2[0] - 320, p2[1] + 110, "Труба 2", fontsize=8)
    ax.text(p3[0] - 260, p3[1] + 110, "Труба 3", fontsize=8)
    ax.text(-30, -80, "Старт", fontsize=10, fontweight="bold")
    ax.text(p1[0] - 150, p1[1] + 75, "Отвод 15°", fontsize=8, color="#6b4f2a")
    ax.text(f2[0] - 120, f2[1] + 130, "Тройник 45° → заглушка", fontsize=8, color="#6b4f2a")
    ax.text(p3[0] - 120, p3[1] - 60, "Выход", fontsize=10, fontweight="bold")
    ax.set_aspect("equal")
    ax.set_xlim(-100, 3800)
    ax.set_ylim(-380, 560)
    ax.axis("off")
    ax.set_title("Квалификационная трасса (в масштабе): зелёная метка → налево, синяя → направо")
    save(fig, "fig_track_qual.png")


# ---------------------------------------------------------------------------
# 5. Finals (schematic chain)
# ---------------------------------------------------------------------------
def finals_track():
    fig, ax = plt.subplots(figsize=(12.5, 4.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    x = 0.9
    pipe_w, pipe_h = 1.7, 0.55
    jw = 0.62
    kinds = ["bend", "tee", "bend", "tee", "bend"]
    for i in range(5):
        ax.add_patch(FancyBboxPatch((x, 1.7), pipe_w, pipe_h,
                                    boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc="#e8c9a8", ec=C_PIPE, lw=1.0))
        # holes
        for fx in (0.18, 0.82):
            ax.add_patch(Rectangle((x + fx * pipe_w - 0.07, 1.7 + pipe_h / 2 - 0.07), 0.14, 0.14,
                                   fc="white", ec="black", lw=0.6))
        # patch before junction (right hole)
        col = ["#2e8b57", "#d62728", "#1f6fd1", "#2e8b57", "#1f6fd1"][i]
        ax.add_patch(Rectangle((x + 0.82 * pipe_w - 0.045, 1.7 + pipe_h / 2 - 0.045), 0.09, 0.09,
                               fc=col, ec="black", lw=0.4))
        ax.text(x + pipe_w / 2, 1.45, f"труба {i + 1}", ha="center", fontsize=8)
        x += pipe_w
        # junction
        k = kinds[i]
        if k == "bend":
            ax.plot([x, x + jw], [2.0, 2.12], color=C_PIPE, lw=1.2)
            ax.text(x + jw / 2, 2.42, "15°", ha="center", fontsize=7, color="#6b4f2a")
        else:
            ax.plot([x, x + jw], [2.0, 2.0], color=C_PIPE, lw=1.2)
            ax.plot([x + jw / 2, x + jw / 2], [2.0, 2.45], color=C_PIPE, lw=1.2)
            ax.plot(x + jw / 2, 2.5, "X", color="black", ms=6)
            ax.text(x + jw / 2 + 0.06, 2.62, "45°+заглушка", ha="center", fontsize=6.5, color="#6b4f2a")
        x += jw
    ax.annotate("", xy=(0.9, 1.98), xytext=(0.15, 1.98),
                arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.text(0.1, 1.55, "старт", fontsize=8)
    ax.annotate("", xy=(x + 0.6, 1.98), xytext=(x, 1.98),
                arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.text(x + 0.15, 1.55, "выход", fontsize=8)
    ax.text(6.5, 3.55, "Финал: 5 труб · 3 отвода 15° · 2 тройника 45° · 2 заглушки\n"
                       "маршрут и метки задаёт команда-соперник — робот должен быть универсальным",
            ha="center", fontsize=9)
    for k, (col, txt) in enumerate([("#2e8b57", "зелёный = налево"),
                                    ("#1f6fd1", "синий = направо"),
                                    ("#d62728", "красный = прямо")]):
        xx = 3.5 + k * 1.95
        ax.add_patch(Rectangle((xx, 0.72), 0.16, 0.16, fc=col, ec="black", lw=0.5))
        ax.text(xx + 0.22, 0.80, txt, fontsize=8, va="center")
    save(fig, "fig_track_finals.png")


# ---------------------------------------------------------------------------
# 6. FSM
# ---------------------------------------------------------------------------
def fsm():
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(2.35, 5.9)
    ax.axis("off")
    B = {
        "BOOT": (0.2, 4.7, 1.15, 0.5), "SELF_TEST": (1.75, 4.7, 1.35, 0.5),
        "ARMED": (3.5, 4.7, 1.15, 0.5), "CRUISE": (5.05, 4.7, 1.5, 0.5),
        "DECIDE": (7.05, 4.7, 1.3, 0.5), "TURN": (8.95, 4.7, 1.15, 0.5),
        "AVOID": (4.55, 2.95, 1.4, 0.6), "EXIT": (7.05, 2.95, 1.3, 0.6),
        "STOP": (8.95, 2.95, 1.15, 0.6),
    }
    for n, (x, y, w, h) in B.items():
        fc = "#f6d5a8" if n in ("CRUISE", "DECIDE", "TURN") else "#d6e6f5"
        if n in ("EXIT", "STOP"):
            fc = "#e6e6e6"
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=fc, ec="#2c3e50", lw=1.0))
        ax.text(x + w / 2, y + h / 2, n, ha="center", va="center", fontsize=9, fontweight="bold")
    def hchain(a, b):
        x1, y1, w1, h1 = B[a]; x2, y2, w2, h2 = B[b]
        ax.annotate("", xy=(x2, y2 + h2 / 2), xytext=(x1 + w1, y1 + h1 / 2),
                    arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50"))
    for a, b in [("BOOT", "SELF_TEST"), ("SELF_TEST", "ARMED"), ("ARMED", "CRUISE"),
                 ("CRUISE", "DECIDE"), ("DECIDE", "TURN")]:
        hchain(a, b)
    def poly(pts, label="", lp=None, color="#2c3e50"):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=1.0)
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="->", lw=1.0, color=color))
        if label and lp:
            ax.text(lp[0], lp[1], label, fontsize=7.5, color="#7a3b00", ha="center")
    # TURN -> CRUISE (above)
    poly([(9.52, 5.2), (9.52, 5.5), (5.8, 5.5), (5.8, 5.2)], "курс ок", (7.7, 5.58))
    # DECIDE -> CRUISE (no colour) short arc under the row
    ax.annotate("", xy=(6.55, 4.7), xytext=(7.05, 4.7),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50",
                                connectionstyle="arc3,rad=0.55"))
    ax.text(6.8, 4.36, "нет цвета", fontsize=7.5, color="#7a3b00", ha="center")
    # CRUISE -> AVOID
    ax.annotate("", xy=(5.15, 3.55), xytext=(5.4, 4.7),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50",
                                connectionstyle="arc3,rad=0.2"))
    ax.text(4.3, 4.12, "препятствие /\nзастревание", fontsize=7.2, color="#7a3b00", ha="center")
    # AVOID -> CRUISE
    ax.annotate("", xy=(5.9, 4.7), xytext=(5.6, 3.55),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50",
                                connectionstyle="arc3,rad=-0.2"))
    ax.text(6.15, 4.12, "просвет", fontsize=7.2, color="#7a3b00")
    # CRUISE -> EXIT
    ax.annotate("", xy=(7.4, 3.55), xytext=(6.55, 4.7),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50",
                                connectionstyle="arc3,rad=-0.2"))
    ax.text(7.15, 3.98, "выход", fontsize=7.2, color="#7a3b00")
    hchain("EXIT", "STOP")
    ax.text(5.25, 2.55, "3 отказа → STOP", fontsize=7.5, color="#a33", ha="center")
    ax.set_title("Конечный автомат (FSM) прошивки")
    save(fig, "fig_fsm.png")


# ---------------------------------------------------------------------------
# 7. Architecture (bus style)
# ---------------------------------------------------------------------------
def arch():
    fig, ax = plt.subplots(figsize=(11.5, 6.0))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 6.0)
    ax.axis("off")
    def box(x, y, w, h, title, sub="", fc="#d6e6f5", fs=9):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.07",
                                    fc=fc, ec="#2c3e50", lw=1.0))
        ax.text(x + w / 2, y + h - 0.12, title, ha="center", va="top", fontsize=fs, fontweight="bold")
        if sub:
            ax.text(x + w / 2, y + h - 0.30, sub, ha="center", va="top", fontsize=7)
    box(0.25, 4.55, 2.1, 0.9, "Питание", "2S LiPo · BEC 5 В", "#f6e0c8")
    box(0.25, 2.9, 2.1, 0.9, "Драйверы ×2", "PWM + DIR (выданные)", "#f6e0c8")
    box(0.25, 1.3, 2.1, 0.8, "Моторы ×2", "выданные", "#f6e0c8")
    box(2.95, 2.7, 2.2, 1.7, "ESP32-S3", "control 500 Гц\nnav 50 Гц\nsensor 50 Гц")
    # bus
    ax.plot([6.1, 6.1], [1.15, 5.0], color="#2c3e50", lw=2.2)
    ax.text(6.1, 5.1, "I²C / SPI", ha="center", fontsize=7.5)
    ax.annotate("", xy=(6.1, 3.55), xytext=(5.15, 3.55),
                arrowprops=dict(arrowstyle="<->", lw=1.2, color="#2c3e50"))
    sensors = [
        ("Цвет", "TCS34725 + LED", "#cfe8c8"),
        ("ToF вверх", "VL53L0X", "#d6e6f5"),
        ("ToF вперёд", "VL53L1X", "#d6e6f5"),
        ("ToF борт ×2", "VL53L0X", "#d6e6f5"),
        ("IMU", "ICM-20948", "#d6e6f5"),
        ("Энкодеры ×2", "AS5600", "#d6e6f5"),
    ]
    y = 4.55
    for t, s, c in sensors:
        box(6.6, y, 2.0, 0.55, t, s, c, fs=8)
        ax.plot([6.1, 6.6], [y + 0.275, y + 0.275], color="#2c3e50", lw=0.8)
        y -= 0.62
    box(2.95, 5.0, 1.5, 0.55, "Батарея", "2S · ADC", "#f6e0c8", fs=8)
    ax.annotate("", xy=(3.65, 4.4), xytext=(3.65, 5.0),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50"))
    ax.annotate("", xy=(2.95, 4.2), xytext=(2.35, 4.55),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50"))
    ax.annotate("", xy=(2.95, 3.6), xytext=(2.35, 3.4),
                arrowprops=dict(arrowstyle="<->", lw=1.0, color="#2c3e50"))
    ax.annotate("", xy=(1.3, 2.9), xytext=(1.3, 2.1),
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#2c3e50"))
    ax.set_title("Архитектура системы")
    save(fig, "fig_arch.png")


if __name__ == "__main__":
    cross_section()
    hull_profile()
    junction()
    track()
    finals_track()
    fsm()
    arch()
