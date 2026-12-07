#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Схема концепта «робот буквой Т» v0.3: вид сверху + профиль + вид сзади.

Правки v0.3 (по замечаниям):
  * развал (кембер) колёс 5°;
  * колея посчитана от железа: редуктор JGY-370 32 мм + вал 12 мм -> центр
    колеса 44 мм, колея 88, габарит по колёсам 110;
  * ToF — на платформе сверху, на форму носа не влияет;
  * узкий нос спереди, обтекаемые ниши под колёса, лыжа спереди.

Выход:
    docs/concept/figures/fig_t_concept_plan.svg
    docs/concept/figures/fig_t_concept_plan.png

Запуск:
    PYTHONPATH=tools/pylibs python3 docs/concept/calc/t_concept_plan.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "figures")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- геометрия, мм
L_TOTAL = 190.0
L_NOSE = 110.0
W_TIP = 20.0
W_DECK = 90.0
W_AXLE = 76.0                  # ширина корпуса у оси (ниша)
X_DECK_END = 140.0             # конец палубы 90
X_SCOOP_END = 190.0

AXLE_X = 165.0
WHEEL_D, WHEEL_W = 43.2, 22.0
GEAR_W = 32.0                  # редуктор JGY-370 поперёк
SHAFT = 12.0                   # вал Ø6 x 12
WHEEL_CY = GEAR_W + SHAFT      # 44 — центр колеса от оси симметрии
CAMBER = 5.0
TRACK = 2 * WHEEL_CY           # 88
OVER_W = 2 * (WHEEL_CY + WHEEL_W / 2)   # 110

MOTOR_L = 76.8                 # JGY-370 целиком
CAM_L, CAM_W = 28.6, 27.0      # ESP32-CAM 40,5 x 27 под 45° -> 28,6 в плане
TOF_W, TOF_L = 20.0, 12.0
SKID_X0, SKID_X1, SKID_W = 16.0, 104.0, 14.0
PLAT_X0, PLAT_X1, PLAT_W = 46.0, 92.0, 34.0

# ---------------------------------------------------------------- лист
W, H = 1500, 1000
S = 3.4
OX, OY = 200.0, 380.0


def X(x):
    return OX + x * S


def Y(y):
    return OY + y * S


INK = "#1b2430"
INK2 = "#3d4c60"
MUT = "#6d7c92"
BODY_F = "#e4ecf8"
BODY_S = "#2c4470"
ACC = "#2f6fed"
TEAL = "#14786b"
RED = "#c0392b"
DIM = "#5d6b80"
PANEL = "#f7f9fd"
PANEL_S = "#e2e8f2"
WHEEL_F = "#39434f"
UI = "'DejaVu Sans', 'Liberation Sans', sans-serif"

parts = []


def add(s):
    parts.append(s)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def T(x, y, s, size=12.5, fill=INK, anchor="start", weight="400", rot=None,
      ls=None, op=None, bg=None):
    tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
    lsp = f' letter-spacing="{ls}"' if ls else ""
    opa = f' opacity="{op}"' if op else ""
    if bg:
        w = 0.63 * size * len(s) + 8
        h = size * 1.3
        rx = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        add(f'<rect x="{rx:.2f}" y="{y - size * 0.98:.2f}" width="{w:.2f}" '
            f'height="{h:.2f}" fill="{bg}"{tr}/>')
    add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{UI}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{tr}{lsp}{opa}>'
        f'{esc(s)}</text>')


def line(x1, y1, x2, y2, stroke=DIM, w=1.0, dash=None, cap="butt", op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op else ""
    add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
        f'stroke="{stroke}" stroke-width="{w}" stroke-linecap="{cap}"{d}{o}/>')


def tri(tipx, tipy, ang_deg, size=8.5, fill=DIM):
    a = math.radians(ang_deg)
    bx, by = tipx - size * math.cos(a), tipy - size * math.sin(a)
    nx, ny = -math.sin(a), math.cos(a)
    h = size * 0.36
    add(f'<path d="M {tipx:.2f} {tipy:.2f} L {bx + nx * h:.2f} {by + ny * h:.2f} '
        f'L {bx - nx * h:.2f} {by - ny * h:.2f} Z" fill="{fill}"/>')


def dim_h(y, x1, x2, label, size=14):
    p1, p2 = X(x1), X(x2)
    line(p1 + 2, y, p2 - 2, y, DIM, 0.95)
    tri(p1, y, 180)
    tri(p2, y, 0)
    T((p1 + p2) / 2, y - 9, label, size, INK2, "middle", "600")


def dim_v(x, y1, y2, label, size=14, text_dx=-9, bg="#ffffff"):
    p1, p2 = Y(y1), Y(y2)
    line(x, p1 + 2, x, p2 - 2, DIM, 0.95)
    tri(x, p1, -90)
    tri(x, p2, 90)
    if label:
        T(x + text_dx, (p1 + p2) / 2, label, size, INK2, "middle", "600",
          rot=-90, bg=bg)


def ext_v(x, y_from, y_to):
    line(x, y_from, x, y_to, DIM, 0.8, dash="4 3", op=0.85)


def ext_h(y, x_from, x_to):
    line(x_from, y, x_to, y, DIM, 0.8, dash="4 3", op=0.85)


def balloon(x, y, n, r=11):
    add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="#ffffff" '
        f'stroke="{ACC}" stroke-width="1.9"/>')
    T(x, y + 4.6, str(n), 12.5, ACC, "middle", "700")


def leader(pts, stroke=ACC, w=1.25, dot=True):
    d = " ".join(("M" if i == 0 else "L") + f" {p[0]:.2f} {p[1]:.2f}"
                 for i, p in enumerate(pts))
    add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" '
        f'stroke-linejoin="round"/>')
    if dot:
        add(f'<circle cx="{pts[-1][0]:.2f}" cy="{pts[-1][1]:.2f}" r="2.2" '
            f'fill="{stroke}"/>')


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return 3 * t * t - 2 * t * t * t


def half_width(x):
    if x <= L_NOSE:
        v = (max(x, 0.0) / L_NOSE) ** 1.35
        return W_TIP / 2 + (W_DECK / 2 - W_TIP / 2) * (1 - math.cos(math.pi * v)) / 2
    if x <= X_DECK_END:
        return W_DECK / 2
    t = (x - X_DECK_END) / (X_SCOOP_END - X_DECK_END)
    return W_DECK / 2 + (W_AXLE / 2 - W_DECK / 2) * smooth(t)


def rounded_path(pts, rad):
    n = len(pts)
    d = []
    for i in range(n):
        pp, p, pn = pts[i - 1], pts[i], pts[(i + 1) % n]
        v1 = (pp[0] - p[0], pp[1] - p[1])
        v2 = (pn[0] - p[0], pn[1] - p[1])
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        u1 = (v1[0] / l1, v1[1] / l1)
        u2 = (v2[0] / l2, v2[1] / l2)
        r = min(rad[i], l1 / 2, l2 / 2)
        a = (p[0] + u1[0] * r, p[1] + u1[1] * r)
        b = (p[0] + u2[0] * r, p[1] + u2[1] * r)
        d.append("%s %.2f %.2f" % ("M" if i == 0 else "L", X(a[0]), Y(a[1])))
        if r > 0.05:
            d.append("Q %.2f %.2f %.2f %.2f" % (X(p[0]), Y(p[1]), X(b[0]), Y(b[1])))
    return " ".join(d) + " Z"


def plan_outline():
    xs = [x * 0.5 for x in range(0, int(X_SCOOP_END * 2) + 1)]
    right = [(x, half_width(x)) for x in xs]
    pts = [(0, -W_TIP / 2)]
    pts += [(x, -h) for x, h in right]
    pts += [(X_SCOOP_END, -W_AXLE / 2), (X_SCOOP_END, W_AXLE / 2)]
    pts += [(x, h) for x, h in reversed(right)]
    pts += [(0, W_TIP / 2)]
    clean = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-6:
            clean.append(q)
    pts = clean
    rad = [8.0] + [0.0] * (len(pts) - 2) + [8.0]
    rad[1 + len(right)] = 16.0
    rad[1 + len(right) + 1] = 16.0
    return rounded_path(pts, rad)


PLAN_D = plan_outline()

# ---------------------------------------------------------------- фон и шапка
add(f'<rect width="{W}" height="{H}" fill="#eef1f6"/>')
add(f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="16" '
    f'fill="#ffffff" stroke="#dde4ee" stroke-width="1.2"/>')
add(f'<rect x="14" y="14" width="{W - 28}" height="6" rx="3" fill="{ACC}" '
    f'opacity="0.9"/>')

T(46, 66, "Робот «Т» — компоновка", 27, INK, "start", "700")
T(46, 93, "Нос 110 мм (20 → 90) · корма 80 · колея 88 (редуктор 32 + вал 12) · "
          "развал 5° · лыжа спереди · размеры в мм", 13, MUT)
T(W - 46, 60, "концепт v0.3 · 05.12.2026", 12, MUT, "end")
T(W - 46, 82, "план + профиль + вид сзади · лист 1/1", 12, MUT, "end")
line(44, 112, W - 44, 112, "#e3e8f0", 1.1)

# ---------------------------------------------------------------- панель
PX0, PX1 = 1090, W - 36
add(f'<rect x="{PX0}" y="124" width="{PX1 - PX0}" height="836" rx="12" '
    f'fill="{PANEL}" stroke="{PANEL_S}" stroke-width="1.2"/>')
T(PX0 + 22, 156, "УЗЛЫ", 10.5, MUT, "start", "700", ls="1.6")
line(PX0 + 22, 168, PX1 - 22, 168, "#dfe6f0", 1.0)

rows = [
    ("1", "Корпус обтекаемый: 190 × 90", "по колёсам 110, корпус у оси 76"),
    ("2", "Нос 20 мм в срезе", "плавное расширение до 90 к палубе"),
    ("3", "Обтекаемая ниша под колесо", "борт уходит 45 → 38 у оси"),
    ("4", "Колесо Ø43,2 × 22 — 2 шт.", "колея 88 по центрам, развал 5°"),
    ("5", "2 × JGY-370 вплотную", "редуктор 32 + вал 12 → центр 44"),
    ("6", "ESP32-CAM: 45° к полу", "на платформе сверху, смотрит вперёд"),
    ("7", "ToF VL53L1X — на платформе", "форму носа не занимает"),
    ("8", "Лыжа спереди: 88 × 14", "скользит по дну трубы, подпружинить"),
]
ry = 200
for n, a, b in rows:
    balloon(PX0 + 34, ry - 4, n, 10.5)
    T(PX0 + 52, ry, a, 12, INK2, "start", "600")
    T(PX0 + 52, ry + 16, b, 11, MUT)
    ry += 52

line(PX0 + 22, ry - 10, PX1 - 22, ry - 10, "#dfe6f0", 1.0)
T(PX0 + 22, ry + 18, "УТОЧНИТЬ", 10.5, MUT, "start", "700", ls="1.6")

bullets = [
    ("Развал 5° при дне трубы ~28° под колесом:",
     "касание по кромке, 5° — компромисс; можно до 28°."),
    ("Колея 88 = 2 × (32 + 12) — это по железу;",
     "габарит по колёсам 110, в трубу Ø190 влезает."),
    ("Ось 45° упирается в нос: рабочая зона камеры —",
     "верх кадра, ~50–150 мм впереди. Решаем в CAD."),
    ("Лыжа: материал (PETG / PTFE), ход подвеса",
     "и высота — решаем в CAD."),
]
by = ry + 46
for a, b in bullets:
    add(f'<circle cx="{PX0 + 26}" cy="{by - 4}" r="2.1" fill="{ACC}"/>')
    T(PX0 + 38, by, a, 11.2, INK2)
    T(PX0 + 38, by + 15, b, 11.2, INK2)
    by += 46

SB_X, SB_Y = PX0 + 26, 918
BAR = 100 * 1.6
line(SB_X, SB_Y, SB_X + BAR, SB_Y, INK2, 1.4)
for i in range(0, 11):
    xx = SB_X + i * BAR / 10
    hh = 7 if i % 5 == 0 else 4
    line(xx, SB_Y - hh, xx, SB_Y, INK2, 1.2)
T(SB_X, SB_Y - 20, "0", 9.5, MUT, "middle")
T(SB_X + BAR / 2, SB_Y - 20, "50", 9.5, MUT, "middle")
T(SB_X + BAR, SB_Y - 20, "100 мм", 9.5, MUT, "middle")

# ---------------------------------------------------------------- колёса и корпус
def wheel(cy_mm):
    cx, cy = X(AXLE_X), Y(cy_mm)
    L, Wd = WHEEL_D * S, WHEEL_W * S
    add(f'<g transform="translate({cx:.2f} {cy:.2f})">')
    add(f'<rect x="{-L / 2:.2f}" y="{-Wd / 2:.2f}" width="{L:.2f}" height="{Wd:.2f}" '
        f'rx="7" fill="{WHEEL_F}" stroke="#1c232b" stroke-width="1.2"/>')
    for i in (1, 2, 3, 4, 5):
        xx = -L / 2 + i * L / 6
        add(f'<line x1="{xx:.2f}" y1="{-Wd / 2 + 5:.2f}" x2="{xx:.2f}" '
            f'y2="{Wd / 2 - 5:.2f}" stroke="#ffffff" stroke-width="1" opacity="0.20"/>')
    add('</g>')


wheel(-WHEEL_CY)
wheel(WHEEL_CY)

add(f'<clipPath id="planClip"><path d="{PLAN_D}"/></clipPath>')
add(f'<path d="{PLAN_D}" fill="{BODY_F}" stroke="{BODY_S}" '
    f'stroke-width="2.2" stroke-linejoin="round"/>')



# моторы вплотную (скрытые) + валы к колёсам
for sy in (-1, 1):
    y0, y1 = (0.8, GEAR_W) if sy > 0 else (-GEAR_W, -0.8)
    add(f'<rect x="{X(AXLE_X - MOTOR_L):.2f}" y="{Y(y0):.2f}" '
        f'width="{MOTOR_L * S:.2f}" height="{(y1 - y0) * S:.2f}" rx="4" fill="none" '
        f'stroke="#9aa7b8" stroke-width="1.1" stroke-dasharray="5 4" opacity="0.85"/>')
    line(X(AXLE_X), Y(sy * GEAR_W), X(AXLE_X), Y(sy * WHEEL_CY), "#8b98ab", 2.4,
         op=0.9)

line(X(AXLE_X), Y(-W_AXLE / 2), X(AXLE_X), Y(W_AXLE / 2), RED, 1.0,
     dash="14 3 3 3", op=0.75)
line(X(-34), Y(0), X(L_TOTAL + 8), Y(0), RED, 0.9, dash="16 4 3 4", op=0.5)

# лыжа (скрытая)
add(f'<rect x="{X(SKID_X0):.2f}" y="{Y(-SKID_W / 2):.2f}" '
    f'width="{(SKID_X1 - SKID_X0) * S:.2f}" height="{SKID_W * S:.2f}" rx="6" '
    f'fill="none" stroke="#8b98ab" stroke-width="1.3" stroke-dasharray="6 3"/>')

# ---------------------------------------------------------------- платформа, камера, ToF
add(f'<rect x="{X(PLAT_X0):.2f}" y="{Y(-PLAT_W / 2):.2f}" '
    f'width="{(PLAT_X1 - PLAT_X0) * S:.2f}" height="{PLAT_W * S:.2f}" rx="8" '
    f'fill="#f3f7ff" stroke="#7c8ba1" stroke-width="1.5"/>')

cam_x0 = 60.0
add(f'<rect x="{X(cam_x0):.2f}" y="{Y(-CAM_W / 2):.2f}" width="{CAM_L * S:.2f}" '
    f'height="{CAM_W * S:.2f}" rx="4" fill="#ffffff" stroke="{ACC}" stroke-width="1.7"/>')
add(f'<rect x="{X(cam_x0):.2f}" y="{Y(-CAM_W / 2):.2f}" width="7" '
    f'height="{CAM_W * S:.2f}" fill="{ACC}" opacity="0.14"/>')
add(f'<rect x="{X(cam_x0 + 2):.2f}" y="{Y(-5):.2f}" width="{10 * S:.2f}" '
    f'height="{10 * S:.2f}" rx="2.5" fill="#22314d"/>')
add(f'<circle cx="{X(cam_x0 + 7):.2f}" cy="{Y(0):.2f}" r="{3.2 * S:.2f}" '
    f'fill="#0e1722"/>')
add(f'<circle cx="{X(cam_x0 + 7):.2f}" cy="{Y(0):.2f}" r="{1.4 * S:.2f}" '
    f'fill="#5f7fa8"/>')

add(f'<rect x="{X(PLAT_X0 + 1):.2f}" y="{Y(-TOF_W / 2):.2f}" '
    f'width="{TOF_L * S:.2f}" height="{TOF_W * S:.2f}" rx="3" fill="#ffffff" '
    f'stroke="{TEAL}" stroke-width="1.6"/>')
for sy in (-1, 1):
    add(f'<circle cx="{X(PLAT_X0 + 4.2):.2f}" cy="{Y(sy * 4.4):.2f}" '
        f'r="{2.1 * S:.2f}" fill="{TEAL}" opacity="0.85"/>')

# ---------------------------------------------------------------- размеры
ext_v(X(0), Y(-W_TIP / 2), 164)
ext_v(X(L_NOSE), Y(-W_DECK / 2), 206)
ext_v(X(L_TOTAL), Y(-W_AXLE / 2), 164)
dim_h(212, 0, L_NOSE, "110")
dim_h(212, L_NOSE, L_TOTAL, "80")
dim_h(172, 0, L_TOTAL, "190")


ext_h(Y(-W_TIP / 2), X(0) - 30, X(0) - 4)
ext_h(Y(W_TIP / 2), X(0) - 30, X(0) - 4)
dim_v(X(0) - 30, -W_TIP / 2, W_TIP / 2, "20", 13, text_dx=-8)

# габарит по колёсам (110)
ext_h(Y(-OVER_W / 2), X(AXLE_X + 26), X(236))
ext_h(Y(OVER_W / 2), X(AXLE_X + 26), X(236))
dim_v(X(236), -OVER_W / 2, OVER_W / 2, "110")

# ---------------------------------------------------------------- выноски
balloon(X(120), Y(26), "1")
leader([(X(24), Y(-24)), (X(24), Y(-8))])
balloon(X(24), Y(-30), "2")
leader([(X(146), Y(-30)), (X(162), Y(-40))])
balloon(X(144), Y(-33), "3")
leader([(X(170), Y(64)), (X(170), Y(57))])
balloon(X(170), Y(70), "4")
balloon(X(176), Y(0), "5")
leader([(X(84), Y(-32)), (X(78), Y(-14.5))])
balloon(X(84), Y(-38), "6")
leader([(X(40), Y(-30)), (X(50), Y(-11))])
balloon(X(40), Y(-36), "7")
leader([(X(32), Y(34)), (X(34), Y(8))])
balloon(X(32), Y(40), "8")

# ---------------------------------------------------------------- вставка: профиль
BXX0, BYY0, BXX1, BYY1 = 40, 645, 560, 935
add(f'<rect x="{BXX0}" y="{BYY0}" width="{BXX1 - BXX0}" height="{BYY1 - BYY0}" '
    f'rx="10" fill="#f8fafd" stroke="{PANEL_S}" stroke-width="1.2"/>')
T(BXX0 + 16, BYY0 + 22, "ПРОФИЛЬ (СХЕМА)", 10, MUT, "start", "700", ls="1.2")

PS = 1.7
PFX, PFY = 110.0, 880.0


def px(x):
    return PFX + x * PS


def pz(z):
    return PFY - z * PS


line(70, PFY, 545, PFY, "#93a4ba", 1.8)
for xx in range(74, 545, 14):
    line(xx, PFY, xx - 7, PFY + 8, "#c3cedd", 1.0)

add(f'<path d="M {px(0):.2f} {pz(12):.2f} '
    f'L {px(110):.2f} {pz(14):.2f} L {px(142):.2f} {pz(14):.2f} '
    f'L {px(142):.2f} {pz(21.6):.2f} '
    f'A {26 * PS:.2f} {26 * PS:.2f} 0 0 1 {px(186):.2f} {pz(40.4):.2f} '
    f'L {px(186):.2f} {pz(56):.2f} L {px(110):.2f} {pz(56):.2f} '
    f'C {px(74):.2f} {pz(48):.2f} {px(36):.2f} {pz(32):.2f} {px(0):.2f} {pz(26):.2f} Z" '
    f'fill="{BODY_F}" stroke="{BODY_S}" stroke-width="1.8"/>')

# колесо в арке
add(f'<circle cx="{px(165):.2f}" cy="{pz(21.6):.2f}" r="{21.6 * PS:.2f}" '
    f'fill="{WHEEL_F}" stroke="#1c232b" stroke-width="1.2"/>')
add(f'<circle cx="{px(165):.2f}" cy="{pz(21.6):.2f}" r="{4 * PS:.2f}" '
    f'fill="#e4ecf8" opacity="0.9"/>')

# лыжа
add(f'<path d="M {px(10):.2f} {pz(13):.2f} L {px(16):.2f} {pz(0.4):.2f} '
    f'L {px(100):.2f} {pz(0.4):.2f} L {px(104):.2f} {pz(9):.2f} '
    f'L {px(17):.2f} {pz(10):.2f} Z" fill="#c9d4e4" stroke="#7c8ba1" '
    f'stroke-width="1.3"/>')

# платформа + ToF + камера
add(f'<rect x="{px(PLAT_X0):.2f}" y="{pz(60):.2f}" width="{(PLAT_X1 - PLAT_X0) * PS:.2f}" '
    f'height="{4 * PS:.2f}" rx="2" fill="#ffffff" stroke="#7c8ba1" stroke-width="1.4"/>')
add(f'<rect x="{px(PLAT_X0 + 1):.2f}" y="{pz(66):.2f}" width="{TOF_L * PS:.2f}" '
    f'height="{6 * PS:.2f}" rx="2" fill="#ffffff" stroke="{TEAL}" stroke-width="1.4"/>')
line(px(PLAT_X0 + 1), pz(63), px(-14), pz(63), TEAL, 1.2, dash="5 4")
tri(px(-14), pz(63), 180, 6, TEAL)

add(f'<g transform="rotate(45 {px(74):.2f} {pz(68):.2f})">'
    f'<rect x="{px(74) - 13 * PS:.2f}" y="{pz(68) - 5 * PS:.2f}" '
    f'width="{26 * PS:.2f}" height="{10 * PS:.2f}" rx="2" fill="#ffffff" '
    f'stroke="{ACC}" stroke-width="1.5"/>'
    f'<rect x="{px(74) - 13 * PS + 2:.2f}" y="{pz(68) + 4 * PS:.2f}" '
    f'width="{9 * PS:.2f}" height="{6 * PS:.2f}" rx="1.5" fill="#22314d"/></g>')
line(px(64), pz(66), px(46), pz(66), INK2, 0.9, dash="3 3")
add(f'<path d="M {px(50):.2f} {pz(66):.2f} A {14 * PS:.2f} {14 * PS:.2f} 0 0 0 '
    f'{px(50):.2f} {pz(52):.2f}" fill="none" stroke="{INK2}" stroke-width="1"/>')
T(px(44), pz(56), "45°", 10.5, INK2, "end", "600")

T(px(96), pz(66), "ESP32-CAM", 10, INK2, "start", "600")
T(px(20), pz(20), "лыжа", 10, INK2, "start", "600")
leader([(px(28), pz(18)), (px(30), pz(8))], stroke=INK2, w=1.0)
T(px(196), pz(20), "колесо Ø43,2", 10, MUT, "start", "600")
leader([(px(193), pz(18)), (px(189), pz(18))], stroke=INK2, w=1.0)
T(px(2), PFY + 18, "пол трубы (Ø190,2)", 9.8, MUT)

# ---------------------------------------------------------------- вставка: вид сзади
RXX0, RYY0, RXX1, RYY1 = 590, 645, 900, 935
add(f'<rect x="{RXX0}" y="{RYY0}" width="{RXX1 - RXX0}" height="{RYY1 - RYY0}" '
    f'rx="10" fill="#f8fafd" stroke="{PANEL_S}" stroke-width="1.2"/>')
T(RXX0 + 16, RYY0 + 22, "ВИД СЗАДИ: РАЗВАЛ 5°", 10, MUT, "start", "700", ls="1.2")

RS = 1.35
RCX, RFLOOR = 745.0, 800.0


def rz(z):
    return RFLOOR - z * RS


def ry_pt(y):
    return RCX + y * RS


pipe = []
for i in range(-80, 81, 2):
    zz = 95.1 - math.sqrt(max(95.1 ** 2 - i ** 2, 0))
    pipe.append((RCX + i * RS, rz(zz)))
d = " ".join(("M" if i == 0 else "L") + f" {p[0]:.2f} {p[1]:.2f}"
             for i, p in enumerate(pipe))
add(f'<path d="{d}" fill="none" stroke="#93a4ba" stroke-width="1.8"/>')

body_path = (f'M {ry_pt(-45):.2f} {rz(56):.2f} L {ry_pt(45):.2f} {rz(56):.2f} '
             f'L {ry_pt(45):.2f} {rz(48):.2f} L {ry_pt(38):.2f} {rz(48):.2f} '
             f'L {ry_pt(38):.2f} {rz(14):.2f} L {ry_pt(-38):.2f} {rz(14):.2f} '
             f'L {ry_pt(-38):.2f} {rz(48):.2f} L {ry_pt(-45):.2f} {rz(48):.2f} Z')
add(f'<path d="{body_path}" fill="{BODY_F}" stroke="{BODY_S}" stroke-width="1.8"/>')

wz = 95.1 - math.sqrt(95.1 ** 2 - WHEEL_CY ** 2)
for sy, ang in ((-1, CAMBER), (1, -CAMBER)):
    cy = ry_pt(sy * WHEEL_CY)
    cz = wz + 21.6
    add(f'<g transform="translate({cy:.2f} {rz(cz):.2f}) rotate({ang})">'
        f'<rect x="{-WHEEL_W * RS / 2:.2f}" y="{-21.6 * RS:.2f}" '
        f'width="{WHEEL_W * RS:.2f}" height="{43.2 * RS:.2f}" rx="4" '
        f'fill="{WHEEL_F}" stroke="#1c232b" stroke-width="1.2"/></g>')
    line(cy, rz(cz) - 14, cy, RFLOOR + 10, "#8b98ab", 0.9, dash="4 3")
    T(cy, rz(cz) + 4, "5°", 10, "#ffffff", "middle", "700")

# ширина корпуса 90
line(ry_pt(-45), rz(70), ry_pt(-45), rz(58), DIM, 0.8, dash="4 3", op=0.85)
line(ry_pt(45), rz(70), ry_pt(45), rz(58), DIM, 0.8, dash="4 3", op=0.85)
line(ry_pt(-45), rz(66), ry_pt(45), rz(66), DIM, 0.95)
tri(ry_pt(-45), rz(66), 180)
tri(ry_pt(45), rz(66), 0)
T(RCX, rz(66) - 7, "90", 11, INK2, "middle", "600")

line(ry_pt(-WHEEL_CY), RFLOOR + 26, ry_pt(WHEEL_CY), RFLOOR + 26, DIM, 0.95)
tri(ry_pt(-WHEEL_CY), RFLOOR + 26, 180)
tri(ry_pt(WHEEL_CY), RFLOOR + 26, 0)
T(RCX, RFLOOR + 40, "колея 88 по центрам", 10, INK2, "middle", "600")

T(RCX, RYY0 + 44, "дно трубы: под колесом уклон ~28°", 9.6, MUT, "middle")
T(RCX, RYY1 - 14, "габарит по колёсам 110 · низ — по дуге трубы", 9.6, MUT, "middle")

# ---------------------------------------------------------------- подвал
line(44, 955, 1060, 955, "#e3e8f0", 1.0)
T(44, 976, "Схема концепта, не рабочий чертёж. Высоты профиля — ориентировочные, "
           "уточняются в CAD. Привязка — от передней кромки носа.", 10.3, MUT)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
       f'viewBox="0 0 {W} {H}">\n' + "\n".join(parts) + "\n</svg>\n")

svg_path = os.path.join(OUT, "fig_t_concept_plan.svg")
png_path = os.path.join(OUT, "fig_t_concept_plan.png")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg)

try:
    import cairosvg
except ImportError:
    cairosvg = None

if cairosvg:
    cairosvg.svg2png(url=svg_path, write_to=png_path,
                     output_width=int(W * 1.4), output_height=int(H * 1.4))
    print("ok:", svg_path)
    print("ok:", png_path)
else:
    print("svg:", svg_path, "(cairosvg не найден — PNG не собран)", file=sys.stderr)
