"""Yeni ürün gamı kataloğu: B-01 berjer, P-01 puf, L-01 L köşe (A1, 1/10)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadkit import Sheet
from furniture_models import MODELS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "09_yeni_modeller_katalog.dxf")

S = Sheet(841, 594, 10, OUT)  # A1, 1/10
S.title = "YENİ ÜRÜN GAMI KATALOĞU"

MOD = {m["code"]: m for m in MODELS}


# --------------------------------------------------------------- yardımcı ---

def rrect(x1, y1, x2, y2, r, layer="DUVAR", lw=None):
    r = min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0)
    S.line((x1 + r, y1), (x2 - r, y1), layer, lw=lw)
    S.line((x2 - r, y2), (x1 + r, y2), layer, lw=lw)
    S.line((x1, y1 + r), (x1, y2 - r), layer, lw=lw)
    S.line((x2, y1 + r), (x2, y2 - r), layer, lw=lw)
    for cx, cy, a0, a1 in [
        (x2 - r, y1 + r, 270, 360),
        (x2 - r, y2 - r, 0, 90),
        (x1 + r, y2 - r, 90, 180),
        (x1 + r, y1 + r, 180, 270),
    ]:
        e = S.msp.add_arc((cx, cy), r, a0, a1,
                          dxfattribs={"layer": layer})
        if lw is not None:
            e.dxf.lineweight = lw


def line(a, b, layer="MOBILYA", lw=None):
    S.line(a, b, layer, lw=lw)


def txt(value, x, y, h=18, layer="YAZI", align="mc", rot=0):
    S.text(value, x, y, h, layer, align, rot=rot)


def cross(cx, cy, r=20):
    S.circle((cx, cy), r, "MOBILYA")
    line((cx - 11, cy), (cx + 11, cy), "MOBILYA", 9)
    line((cx, cy - 11), (cx, cy + 11), "MOBILYA", 9)


def dims_plan(x, y, w, d):
    S.dim_h(x, x + w, y - 55, y, 20, tick=16)
    S.dim_v(y, y + d, x - 55, x, 20, tick=16)


def view_label(x, y, text):
    txt(text, x, y, 17, "YAZI")


# --------------------------------------------------------------- planlar ---

def plan_sofa(x, y, m):
    W, D, arm, back = m["W"], m["D"], m["arm_w"], m["back"]
    rrect(x, y, x + W, y + D, 45, "DUVAR", lw=30)
    line((x, y + D - back), (x + W, y + D - back), "ICDUVAR", 20)
    line((x + arm, y), (x + arm, y + D - back), "ICDUVAR", 20)
    line((x + W - arm, y), (x + W - arm, y + D - back),
         "ICDUVAR", 20)
    ix0, ix1 = x + arm + 15, x + W - arm - 15
    iy0, iy1 = y + 15, y + D - back - 15
    rrect(ix0, iy0, ix1, iy1, 22, "MOBILYA", lw=13)
    n = m["cushions"]
    for i in range(1, n):
        xx = ix0 + (ix1 - ix0) * i / n
        line((xx, iy0), (xx, iy1), "MOBILYA", 9)
    for lx, ly in [(70, 70), (W - 70, 70), (70, D - 70),
                   (W - 70, D - 70)]:
        cross(x + lx, y + ly)
    dims_plan(x, y, W, D)


def plan_puf(x, y, m):
    W, D = m["W"], m["D"]
    rrect(x, y, x + W, y + D, 45, "DUVAR", lw=30)
    rrect(x + 15, y + 15, x + W - 15, y + D - 15, 30,
          "MOBILYA", lw=13)
    for lx, ly in [(70, 70), (W - 70, 70), (70, D - 70),
                   (W - 70, D - 70)]:
        cross(x + lx, y + ly)
    dims_plan(x, y, W, D)


def plan_corner(x, y, m):
    W, D = m["W"], m["D"]
    main_d, ch_w, ch_d = m["main_d"], m["chaise_w"], m["chaise_d"]
    arm, back = m["arm_w"], m["back"]
    pts = [
        (x, y + ch_d), (x + W - ch_w, y + ch_d),
        (x + W - ch_w, y), (x + W, y),
        (x + W, y + D), (x, y + D),
    ]
    S.pline(pts, "DUVAR", close=True, lw=30)
    line((x, y + D - back), (x + W, y + D - back), "ICDUVAR", 20)
    line((x + arm, y + ch_d), (x + arm, y + D - back),
         "ICDUVAR", 20)
    # ana oturma yastıkları
    ix0, ix1 = x + arm + 15, x + W - 15
    iy0, iy1 = y + ch_d + 15, y + D - back - 15
    rrect(ix0, iy0, ix1, iy1, 22, "MOBILYA", lw=13)
    n = m["cushions"]
    for i in range(1, n):
        xx = ix0 + (ix1 - ix0) * i / n
        line((xx, iy0), (xx, iy1), "MOBILYA", 9)
    # şezlong yastığı
    rrect(x + W - ch_w + 10, y + 10, x + W - 10, y + ch_d - 10,
          30, "MOBILYA", lw=13)
    for lx, ly in [(70, ch_d + 70), (W - 70, D - 70),
                   (70, D - 70), (W - ch_w + 70, 70),
                   (W - 70, 70), (W - ch_w + 70, ch_d - 70)]:
        cross(x + lx, y + ly)
    S.dim_h(x, x + W, y - 55, y, 20, tick=16)
    S.dim_v(y, y + D, x - 55, x, 20, tick=16)
    S.dim_v(y, y + ch_d, x + W + 55, x + W, 20, tick=16)


# --------------------------------------------------------------- cepheler ---

def front_sofa(x, y, m):
    W, H = m["W"], m["H"]
    arm, back = m["arm_w"], m["back"]
    leg, seat, armh = m["leg"], m["seat"], m["arm"]
    for lx in (80, W - 150):
        S.rect(x + lx, y, x + lx + 70, y + leg, "DUVAR", lw=20)
    pts = [
        (x, y + leg), (x, y + armh), (x + arm, y + armh),
        (x + arm, y + H), (x + W - arm, y + H),
        (x + W - arm, y + armh), (x + W, y + armh),
        (x + W, y + leg),
    ]
    S.pline(pts, "DUVAR", lw=30)
    line((x, y + leg), (x + W, y + leg), "DUVAR", 20)
    line((x + arm, y + seat), (x + W - arm, y + seat),
         "ICDUVAR", 20)
    n = m["cushions"]
    iw = (W - 2 * arm) / n
    for i in range(1, n):
        xx = x + arm + iw * i
        line((xx, y + leg), (xx, y + H), "MOBILYA", 9)
    S.dim_h(x, x + W, y - 55, y, 20, tick=16)


def front_puf(x, y, m):
    W, H, leg, seat = m["W"], m["H"], m["leg"], m["seat"]
    for lx in (80, W - 150):
        S.rect(x + lx, y, x + lx + 70, y + leg, "DUVAR", lw=20)
    S.rect(x, y + leg, x + W, y + H, "DUVAR", lw=30)
    line((x, y + seat), (x + W, y + seat), "ICDUVAR", 20)
    line((x + 15, y + seat - 12), (x + W - 15, y + seat - 12),
         "MOBILYA", 9)
    S.dim_h(x, x + W, y - 55, y, 20, tick=16)


def front_corner(x, y, m):
    W, H = m["W"], m["H"]
    arm, back = m["arm_w"], m["back"]
    leg, seat, armh = m["leg"], m["seat"], m["arm"]
    ch_w = m["chaise_w"]
    for lx in (80, W - 150):
        S.rect(x + lx, y, x + lx + 70, y + leg, "DUVAR", lw=20)
    pts = [
        (x, y + leg), (x, y + armh), (x + arm, y + armh),
        (x + arm, y + H), (x + W, y + H), (x + W, y + leg),
    ]
    S.pline(pts, "DUVAR", lw=30)
    line((x, y + leg), (x + W, y + leg), "DUVAR", 20)
    line((x + arm, y + seat), (x + W, y + seat), "ICDUVAR", 20)
    n = m["cushions"]
    iw = (W - arm) / n
    for i in range(1, n):
        xx = x + arm + iw * i
        line((xx, y + leg), (xx, y + H), "MOBILYA", 9)
    # önde şezlong bloğu
    S.rect(x + W - ch_w, y + leg, x + W, y + seat, "DUVAR", lw=20)
    S.dim_h(x, x + W, y - 55, y, 20, tick=16)


def side_sofa(x, y, m):
    D, H = m["D"], m["H"]
    back = m["back"]
    leg, seat, armh = m["leg"], m["seat"], m["arm"]
    for lx in (50, D - 100):
        S.rect(x + lx, y, x + lx + 50, y + leg, "DUVAR", lw=20)
    pts = [
        (x, y + leg), (x, y + H), (x + back, y + H),
        (x + back, y + armh), (x + D, y + armh),
        (x + D, y + leg),
    ]
    S.pline(pts, "DUVAR", lw=30)
    line((x, y + leg), (x + D, y + leg), "DUVAR", 20)
    line((x + back, y + seat), (x + D, y + seat), "ICDUVAR", 20)
    S.dim_h(x, x + D, y - 55, y, 20, tick=16)


def side_puf(x, y, m):
    D, H, leg, seat = m["D"], m["H"], m["leg"], m["seat"]
    for lx in (50, D - 100):
        S.rect(x + lx, y, x + lx + 50, y + leg, "DUVAR", lw=20)
    S.rect(x, y + leg, x + D, y + H, "DUVAR", lw=30)
    line((x, y + seat), (x + D, y + seat), "ICDUVAR", 20)
    S.dim_h(x, x + D, y - 55, y, 20, tick=16)


def side_corner(x, y, m):
    D, H = m["D"], m["H"]
    main_d, ch_d, back = m["main_d"], m["chaise_d"], m["back"]
    leg, seat = m["leg"], m["seat"]
    for lx in (50, D - 100):
        S.rect(x + lx, y, x + lx + 50, y + leg, "DUVAR", lw=20)
    # taban + sırt
    S.rect(x, y + leg, x + D, y + leg + 170, "DUVAR", lw=20)
    S.rect(x + D - back, y + leg + 170, x + D, y + H,
           "DUVAR", lw=30)
    # şezlong ve ana oturma üstü
    line((x, y + seat), (x + ch_d, y + seat), "ICDUVAR", 20)
    line((x + ch_d, y + seat), (x + D - back, y + seat),
         "ICDUVAR", 20)
    line((x + ch_d, y + leg + 170), (x + ch_d, y + seat),
         "ICDUVAR", 20)
    S.dim_h(x, x + D, y - 55, y, 20, tick=16)


# ----------------------------------------------------------------- pafta ---

S.text("MOBİLYA FABRİKASI", 200, 5770, 55, "YAZI", "ml")
S.text("YENİ ÜRÜN GAMI KATALOĞU  •  1/10  •  ÖN ÜRETİM PAFTASI",
       200, 5685, 26, "YAZI", "ml")
S.line((200, 5640), (4200, 5640), "YAZI", lw=18)
S.text("Ölçüler mm; üretim öncesi teyide tabidir.", 8200, 5770, 17,
       "YAZI", "mr")

# B-01 paneli
S.rect(200, 3350, 4000, 5400, "TABLO", lw=9)
txt("B-01  •  BERJER", 225, 5330, 34, "YAZI", "ml")
txt("850 × 850 × 850   |   Oturma 420   |   Kol 620   |   Ayak 100",
    225, 5290, 21, "YAZI", "ml")
plan_sofa(450, 3950, MOD["B-01"])
view_label(875, 3875, "PLAN")
front_sofa(1700, 3900, MOD["B-01"])
view_label(2125, 3825, "ÖN")
side_sofa(2900, 3900, MOD["B-01"])
view_label(3325, 3825, "YAN")

# P-01 paneli
S.rect(4200, 3350, 6400, 5400, "TABLO", lw=9)
txt("P-01  •  PUF", 4225, 5330, 34, "YAZI", "ml")
txt("600 × 600 × 420   |   Oturma 420   |   Ayak 100",
    4225, 5290, 21, "YAZI", "ml")
plan_puf(4380, 4150, MOD["P-01"])
view_label(4680, 4075, "PLAN")
front_puf(5100, 4200, MOD["P-01"])
view_label(5400, 4125, "ÖN")
side_puf(5780, 4200, MOD["P-01"])
view_label(6080, 4125, "YAN")

# L-01 paneli
S.rect(200, 700, 6100, 3200, "TABLO", lw=9)
txt("L-01  •  L KÖŞE KOLTUK", 225, 3130, 34, "YAZI", "ml")
txt("2800 × 2000 × 850   |   Oturma 420   |   Kol 620   |   "
    "Ayak 100", 225, 3090, 21, "YAZI", "ml")
plan_corner(400, 900, MOD["L-01"])
view_label(1800, 820, "PLAN")
front_corner(3300, 2150, MOD["L-01"])
view_label(4700, 2075, "ÖN")
side_corner(3300, 1000, MOD["L-01"])
view_label(4300, 925, "YAN")

# model tablosu
tx, ty = 6300, 900
S.rect(tx, ty, tx + 1900, ty + 2200, "TABLO", lw=9)
txt("MODEL VERİLERİ", tx + 25, ty + 2110, 26, "YAZI", "ml")
head = ["Kod", "Ad", "G×D×Y", "Oturma", "Yastık", "Ayak"]
rows = [
    ["B-01", "Berjer", "850×850×850", "420", "1+1", "4"],
    ["P-01", "Puf", "600×600×420", "420", "1", "4"],
    ["L-01", "L köşe", "2800×2000×850", "420", "3+3+1", "6"],
]
cols = [120, 350, 480, 240, 240, 180]
rx = tx + 40
ry = ty + 1900
xs = []
acc = rx
for w in cols:
    xs.append(acc)
    acc += w
for i, htxt in enumerate(head):
    txt(htxt, xs[i] + cols[i] / 2.0, ry, 19, "YAZI")
line((rx, ry - 40), (rx + sum(cols), ry - 40), "TABLO", 12)
ry -= 130
for row in rows:
    for i, cell in enumerate(row):
        txt(cell, xs[i] + cols[i] / 2.0, ry, 17, "YAZI")
    line((rx, ry - 45), (rx + sum(cols), ry - 45), "TABLO", 9)
    ry -= 115

notes = [
    "• 1/10 ön üretim paftası; kesin ölçü ve malzeme teyide tabidir.",
    "• L-01 ana taban ve sırt paneli 2 parça üretilir.",
    "• Kumaş/sünger metrajı ve maliyet üretim paketinde.",
    "• B-01: 1 oturma + 1 sırt yastığı; P-01: 1 oturma.",
]
ny = ty + 1350
for n in notes:
    txt(n, tx + 40, ny, 16, "YAZI", "ml")
    ny -= 120

S.scale_bar(200, 200, 1000, 2, 55)

S.title_block(6420, 100, 180, 55, {
    "proje": "MOBİLYA FABRİKASI",
    "proje_alt": "BERJER / PUF / L KÖŞE KOLTUK",
    "pafta": "YENİ ÜRÜN GAMI KATALOĞU",
    "pafta_no": "M-02",
    "olcek": "1/10",
    "tarih": "10.12.2026",
    "cizen": "—",
    "kontrol": "—",
    "cizim_no": "MOB-KAT-02",
    "not": "Ön üretim şablonu — ölçü ve malzeme teyide tabidir.",
})

path = S.save()
print("OK", path)
