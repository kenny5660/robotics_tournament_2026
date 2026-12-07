#!/usr/bin/env python3
"""Схема подключения (wiring diagram) минимального набора PipeRunner:

    3S 18650 (3 шт) -> предохранитель -> тумблер -> ┬ TB6612FNG VM -> 2 x JGY-370
                                                   └ DC-DC 5 В -> ESP32-CAM -> ToF

Рисуется в SVG «руками» (без matplotlib: в песочнице его нет), PNG — через cairosvg
из tools/pylibs.  Запуск:

    PYTHONPATH=tools/pylibs python3 docs/concept/calc/wiring_1tof.py

Выход: docs/concept/figures/fig_wiring_1tof.svg / .png
"""
import os

import cairosvg

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.abspath(os.path.join(HERE, "..", "figures"))
SVG = os.path.join(FIG, "fig_wiring_1tof.svg")
PNG = os.path.join(FIG, "fig_wiring_1tof.png")

W, H = 1760, 1270

# ------------------------------------------------------------------ палитра
INK = "#1f2328"
MUT = "#6b7280"
BG = "#ffffff"
FRAME = "#c9d1d9"
V12 = "#c1121f"
V5 = "#e07b00"
V33 = "#1f9d8b"
GND = "#111418"
SIG = "#1d3557"
I2C = "#6a4c93"
MOT = "#3d405b"
BADGE = "#fdf0d5"
WARN = "#b45309"

FONT = "DejaVu Sans"

_el = []


# ------------------------------------------------------------------ примитивы
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rect(x, y, w, h, fill="#ffffff", stroke=INK, sw=1.6, rx=10, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    _el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=13, color=INK, anchor="start", weight="normal", family=FONT):
    _el.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
               f'fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')


def wire(pts, color, w=2.4, dash=None):
    p = " ".join(f"{x},{y}" for x, y in pts)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    _el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" '
               f'stroke-linejoin="round" stroke-linecap="round"{d}/>')


def dot(x, y, color, r=4.6):
    _el.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def marker(x, y, n, color=WARN):
    _el.append(f'<circle cx="{x}" cy="{y}" r="9.5" fill="{color}"/>')
    text(x, y + 4.2, str(n), 12.5, "#ffffff", "middle", "bold")


def block(x, y, w, h, title, accent="#eef1f4", dash=None):
    rect(x, y, w, h, fill="#ffffff", stroke=INK, sw=2.0, rx=10, dash=dash)
    _el.append(f'<path d="M{x} {y + 30} L{x} {y + 10} Q{x} {y} {x + 10} {y} L{x + w - 10} {y} '
               f'Q{x + w} {y} {x + w} {y + 10} L{x + w} {y + 30} Z" fill="{accent}" stroke="none"/>')
    text(x + w / 2, y + 20.5, title, 15, INK, "middle", "bold")


def pin(x, y, label, side, color=INK, size=12.5, gap=9):
    if side == "left":
        text(x + gap, y + 4.4, label, size, color, "start")
    elif side == "right":
        text(x - gap, y + 4.4, label, size, color, "end")
    elif side == "top":
        text(x, y + 46, label, size, color, "middle")
    elif side == "bottom":
        text(x, y - 8, label, size, color, "middle")


def badge(x, y, label, color=V33, size=12):
    w = 12 + len(label) * 6.6
    rect(x, y - 13, w, 26, fill=BADGE, stroke=color, sw=1.6, rx=13)
    text(x + w / 2, y + 4.4, label, size, color, "middle", "bold")


# ------------------------------------------------------------------ полотно
rect(0, 0, W, H, fill=BG, stroke=BG, sw=0, rx=0)
text(40, 48, "Схема подключения: ESP32-CAM · ToF (опц.) · TB6612FNG · 2× JGY-370 · 3S (3×18650)",
     24, INK, "start", "bold")
text(40, 76, "PipeRunner · v0.4 · ToF: транзистор вспышки выпаян, GPIO4 = SDA · без ToF: кнопка СТАРТ (SB2) на GPIO15 "
             "без выпаивания · разъём J1 для прошивки · ● = соединение · печать A3", 13, MUT)

# ------------------------------------------------------------------ блоки
block(90, 80, 300, 160, "3S1P: 3 × 18650 + BMS 3S", accent="#f7dede")
for i, cx in enumerate((130, 208, 286)):
    rect(cx, 124, 64, 44, fill="#fbfbfb", stroke="#8a8f98", sw=1.4, rx=4)
    text(cx + 32, 152, "+   −", 13, INK, "middle", "bold")
    if i < 2:
        wire([(cx + 64, 146), (cx + 78, 146)], V12, 2.4)
text(240, 196, "11,1–12,6 В · зарядка внешняя", 11.5, MUT, "middle")
text(240, 214, "XT30 + тумблер + 18 AWG", 11.5, MUT, "middle")

rect(430, 95, 80, 50, fill="#ffffff", stroke=V12, sw=2.0, rx=6)
text(470, 126, "5 A", 15, V12, "middle", "bold")
text(470, 141, "F1", 10.5, MUT, "middle")
rect(540, 95, 110, 50, fill="#ffffff", stroke=V12, sw=2.0, rx=6)
text(595, 126, "SA1", 15, V12, "middle", "bold")
text(595, 141, "есть", 10.5, MUT, "middle")

block(90, 320, 300, 170, "DC-DC понижающий", accent="#fde8d3")
text(250, 392, "12,6 → 5,0 В · ≥ 2 А (3 А)", 13, INK, "middle", "bold")
text(250, 414, "MP1584EN · LM2596 · buck 3 А", 11.5, MUT, "middle")
text(250, 436, "выставить 5,00 В до CAM", 11.5, WARN, "middle")
text(250, 458, "GND входа и выхода — общий", 11.5, MUT, "middle")

# --- ESP32-CAM
block(520, 380, 330, 360, "ESP32-CAM (AI-Thinker)", accent="#dce9f5")
text(660, 462, "OV2640 / OV5640 · PSRAM 8 МБ", 11.5, MUT, "middle")
text(660, 484, "5 В / 2 А — иначе ребуты и полосы", 11.5, WARN, "middle")
rect(570, 500, 244, 124, fill="#f7fafc", stroke="#b8c8d8", sw=1.3, rx=6)
text(692, 521, "ToF: транзистор выпаян", 11, "#a33", "middle", "bold")
text(692, 539, "→ GPIO4 = SDA", 10.5, "#a33", "middle", "bold")
text(692, 559, "кнопка SB2: GPIO15,", 10.5, MUT, "middle")
text(692, 575, "выпаивать не надо", 10.5, MUT, "middle")
text(692, 595, "моторы 12/13/14/2 · ШИМ на IN", 10.5, MUT, "middle")
text(692, 613, "SD-слот не используется", 10.5, MUT, "middle")

# --- J1 UART
block(260, 540, 150, 200, "J1 · UART", accent="#e3ecf5")
text(335, 598, "USB-TTL", 10.5, MUT, "middle")
text(335, 614, "TX→U0R, RX→U0T", 9, MUT, "middle")

# --- ToF
block(560, 860, 290, 180, "VL53L1X «TOF400C»", accent="#e6e0f0", dash="8 6")
text(705, 936, "3–5 В · I²C 0x29 · до 4 м", 12, MUT, "middle")
text(575, 1030, "опционально", 9.5, WARN, "start", "bold")
text(705, 958, "подтяжки SDA/SCL — на модуле", 11, MUT, "middle")
text(705, 976, "2,2 кОм; INT не нужен", 11, MUT, "middle")

# --- драйвер
block(1080, 380, 330, 420, "TB6612FNG (модуль)", accent="#dfe6d9")
text(1245, 480, "VM 2,5–13,5 В · 1,2 А/кан.", 12, MUT, "middle")
text(1245, 500, "пик 3,2 А (10 мс)", 11.5, MUT, "middle")
text(1245, 526, "A: AIN1/AIN2 → AO1/AO2", 11.5, SIG, "middle")
text(1245, 544, "B: BIN1/BIN2 → BO1/BO2", 11.5, SIG, "middle")
text(1245, 572, "ШИМ — на входы IN;", 11.5, WARN, "middle")
text(1245, 590, "PWMA/PWMB = 3,3 В постоянно", 11.5, WARN, "middle")
text(1245, 620, "STBY* — пин 4, см. сноску 6", 10.5, MUT, "middle")

for (bx, by, name) in ((1470, 410, "M1 · левый"), (1470, 590, "M2 · правый")):
    block(bx, by, 230, 150, name, accent="#e8e8ee")
    _el.append(f'<circle cx="{bx + 168}" cy="{by + 78}" r="25" fill="none" '
               f'stroke="#6b7280" stroke-width="2"/>')
    _el.append(f'<circle cx="{bx + 168}" cy="{by + 78}" r="6.5" fill="#6b7280"/>')
    text(bx + 115, by + 132, "JGY-370 · 12 В · 55 об/мин", 10, MUT, "middle")

# ------------------------------------------------------------------ провода
# 12 В
wire([(390, 120), (430, 120)], V12, 4.6)
wire([(510, 120), (540, 120)], V12, 4.6)
wire([(650, 120), (1370, 120), (1370, 380)], V12, 4.6)
wire([(700, 120), (700, 270), (200, 270), (200, 320)], V12, 4.6)
dot(700, 120, V12)
text(760, 108, "12,6 В — силовая шина", 12.5, V12, "start", "bold")

# земля
wire([(90, 150), (60, 150), (60, 1195), (1240, 1195), (1240, 800)], GND, 4.6)
wire([(90, 380), (60, 380)], GND, 4.6)
wire([(90, 460), (60, 460)], GND, 4.6)
dot(60, 380, GND)
dot(60, 460, GND)
wire([(700, 740), (700, 860)], GND, 4.6)
wire([(700, 1040), (700, 1195)], GND, 4.6)
dot(700, 1195, GND)
wire([(410, 600), (520, 600)], GND, 2.6)
text(880, 1215, "земля: силовая и сигнальная сходятся в одной точке — у батареи",
     12, GND, "start", "bold")

# 5 В
wire([(200, 490), (200, 580), (260, 580)], V5, 3.8)
wire([(200, 580), (200, 780), (620, 780)], V5, 3.8)
wire([(620, 740), (620, 860)], V5, 3.8)
dot(200, 580, V5)
dot(620, 780, V5)
text(212, 560, "5,0 В", 12.5, V5, "start", "bold")

# 3,3 В
wire([(680, 380), (680, 330), (1240, 330)], V33, 3.4)
for px in (1120, 1160, 1200, 1240):
    wire([(px, 330), (px, 380)], V33, 3.4)
for px in (1120, 1160, 1200):
    dot(px, 330, V33)
text(950, 318, "3,3 В — логика драйвера и XSHUT", 12.5, V33, "middle", "bold")

# сигналы CAM -> драйвер
for y in (470, 520, 570, 620):
    wire([(850, y), (1080, y)], SIG, 2.5)

# I2C
wire([(770, 740), (770, 860)], I2C, 2.8)
wire([(820, 740), (820, 860)], I2C, 2.8)
text(762, 760, "SDA", 10.5, I2C, "end", "bold")
text(828, 760, "SCL", 10.5, I2C, "start", "bold")

# UART: J1 -> CAM
for y in (600, 650, 690, 725):
    wire([(410, y), (520, y)], SIG, 2.4)

# SB1: кнопка BOOT между GND и IO0
dot(470, 600, SIG, 3.6); dot(470, 650, SIG, 3.6)
wire([(470, 600), (470, 610)], SIG, 2.4)
wire([(470, 644), (470, 650)], SIG, 2.4)
_el.append('<circle cx="470" cy="615" r="3.4" fill="#fff" stroke="%s" stroke-width="2"/>' % SIG)
_el.append('<circle cx="470" cy="639" r="3.4" fill="#fff" stroke="%s" stroke-width="2"/>' % SIG)
wire([(452, 626), (488, 626)], SIG, 2.8)
wire([(470, 626), (470, 632)], SIG, 2.8)
text(470, 668, "SB1", 10.5, SIG, "middle", "bold")
text(470, 682, "BOOT / СТАРТ", 9.5, SIG, "middle", "bold")

# выходы на моторы
for y in (470, 520, 620, 670):
    wire([(1410, y), (1470, y)], MOT, 3.8)

# SB2 — кнопка СТАРТ на GPIO15 (без выпаивания транзистора)
dot(700, 790, SIG, 3.6); dot(820, 790, SIG, 3.6)
wire([(700, 790), (765, 790)], SIG, 2.2, dash="4 4")
_el.append(f'<path d="M765 790 A5 5 0 0 1 775 790" fill="none" stroke="{SIG}" '
           f'stroke-width="2.2" stroke-dasharray="4 4"/>')
wire([(775, 790), (785, 790)], SIG, 2.2, dash="4 4")
wire([(805, 790), (820, 790)], SIG, 2.2, dash="4 4")
_el.append('<circle cx="785" cy="790" r="3.4" fill="#fff" stroke="%s" stroke-width="2"/>' % SIG)
_el.append('<circle cx="805" cy="790" r="3.4" fill="#fff" stroke="%s" stroke-width="2"/>' % SIG)
wire([(795, 776), (795, 786)], SIG, 2.4, dash="4 4")
wire([(780, 776), (810, 776)], SIG, 2.6, dash="4 4")
text(795, 814, "SB2", 10.5, SIG, "middle", "bold")
text(795, 828, "СТАРТ", 9.5, SIG, "middle", "bold")

# XSHUT
wire([(560, 940), (505, 940)], V33, 2.8)
badge(450, 940, "3,3 В")
text(504, 965, "XSHUT", 10.5, MUT, "end")

# INT
wire([(850, 1000), (895, 1000)], "#9aa0a6", 2.2, dash="5 4")
text(908, 1004, "INT — не подключён", 11, MUT, "start")

# ------------------------------------------------------------------ подписи выводов
pin(390, 120, "P+", "right")
pin(90, 150, "P−", "left")
pin(200, 320, "IN+", "top")
pin(90, 380, "IN−", "left")
pin(90, 460, "OUT−", "left")
pin(200, 490, "OUT+", "bottom")

pin(680, 380, "3V3", "top")
pin(520, 600, "GND", "left")
pin(520, 650, "IO0", "left", size=11)
pin(520, 690, "U0T", "left", size=11)
pin(520, 725, "U0R", "left", size=11)
pin(620, 740, "5V", "bottom")
pin(700, 740, "GND", "bottom")
pin(770, 740, "GPIO4", "bottom", size=11)
pin(820, 740, "GPIO15", "bottom", size=11)
for y, lab in ((470, "GPIO12"), (520, "GPIO13"), (570, "GPIO14"), (620, "GPIO2")):
    pin(850, y, lab, "right")

pin(260, 580, "5V", "left", size=11)
for y, lab in ((600, "GND"), (650, "IO0"), (690, "U0T"), (725, "U0R")):
    pin(410, y, lab, "right", size=11)

pin(620, 860, "VIN", "top")
pin(700, 860, "GND", "top")
pin(770, 860, "SDA", "top")
pin(820, 860, "SCL", "top")

for px, lab in ((1120, "VCC"), (1160, "PWMA"), (1200, "PWMB"), (1240, "STBY*"), (1370, "VM")):
    pin(px, 380, lab, "top", size=11)
for y, lab in ((470, "AIN1"), (520, "AIN2"), (570, "BIN1"), (620, "BIN2")):
    pin(1080, y, lab, "left")
for y, lab in ((470, "AO1"), (520, "AO2"), (620, "BO1"), (670, "BO2")):
    pin(1410, y, lab, "right")
pin(1240, 800, "GND", "bottom")

pin(1470, 470, "+", "left")
pin(1470, 520, "−", "left")
pin(1470, 620, "+", "left")
pin(1470, 670, "−", "left")

# ------------------------------------------------------------------ маркеры
marker(1396, 352, 1)
marker(640, 706, 2)
marker(1000, 664, 3)
marker(300, 518, 4)
marker(536, 508, 5)
marker(1290, 600, 6)

# ------------------------------------------------------------------ легенда
rect(110, 1010, 420, 168, fill="#fbfbfc", stroke=FRAME, sw=1.2, rx=8)
text(128, 1034, "ОБОЗНАЧЕНИЯ", 12, MUT, "start", "bold")
rows = [(V12, "12,6 В — силовая (18–20 AWG)", 4.6),
        (V5, "5,0 В — питание CAM и ToF (22 AWG)", 3.8),
        (V33, "3,3 В — логика драйвера (26 AWG)", 3.4),
        (GND, "GND — общая земля (18–20 AWG)", 4.6),
        (SIG, "сигналы: GPIO → IN драйвера; UART", 2.5),
        (I2C, "I²C: SDA / SCL (26–28 AWG)", 2.8)]
for i, (c, lab, wid) in enumerate(rows):
    y = 1058 + i * 20
    wire([(128, y), (166, y)], c, wid)
    text(178, y + 4.4, lab, 11.5, INK)

# ------------------------------------------------------------------ сноски
text(1396, 902, "СНОСКИ", 12, MUT, "start", "bold")
notes = [
    (1, ["470 мкФ / 25 В + 100 нФ — на клемме VM", "драйвера, провода короче 5 см."]),
    (2, ["470 мкФ / 10 В + 100 нФ — на 5 В у CAM."]),
    (3, ["R1–R4 = 10 кОм: AIN1/AIN2/BIN1/BIN2 → GND.", "Держат моторы неподвижными при старте", "и не дают GPIO12/GPIO2 уйти в 1."]),
    (4, ["Прошивка: SA1 выключить → 5 В от USB-TTL,", "IO0 на GND, RST, залить, снять IO0, RST."]),
    (5, ["Вспышка: транзистор выпаиваем только", "под ToF (GPIO4 = SDA). С кнопкой на", "GPIO15 — не трогаем, вспышка жива."]),
    (6, ["STBY: пин 4 подписан NC — проверить", "омметром; если это STBY, он должен", "быть в 1, иначе моторы молчат."]),
    (7, ["ToF и SB2 — или/или. ToF: GPIO4/15 и", "транзистор выпаян. SB2: GPIO15 + GND,", "INPUT_PULLUP, транзистор НЕ трогаем."]),
]
_y = 930
for n, lines in notes:
    marker(1406, _y - 4, n)
    for j, ln in enumerate(lines):
        text(1424, _y + j * 15, ln, 10.5, INK if j == 0 else MUT)
    _y += 24 + 15 * (len(lines) - 1)

# ------------------------------------------------------------------ вывод
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
       f'viewBox="0 0 {W} {H}">' + "".join(_el) + "</svg>")
with open(SVG, "w", encoding="utf-8") as f:
    f.write(svg)
cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=PNG, scale=2.0,
                 background_color="white")
print("SVG:", SVG)
print("PNG:", PNG)
