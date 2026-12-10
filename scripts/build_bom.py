"""K-01 3D koltuk için parça kırılımı + CNC/BOM paftası (A2, 1/10)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadkit import Sheet
from furniture_parts import BOXES, PARTS, CNC, LAYERS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "04_parca_bom.dxf")

S = Sheet(594, 420, 10, OUT)

# 3D katmanlarını bu paftada da kullan
for name, (color, lw) in LAYERS.items():
    try:
        lay = S.doc.layers.get(name)
    except Exception:
        lay = None
    if lay is None:
        lay = S.doc.layers.add(name, color=color)
    lay.dxf.color = 40 if name == "3D-SUNGER" else color
    lay.dxf.lineweight = 25

COS = math.cos(math.radians(30))
SIN = math.sin(math.radians(30))
IOX, IOY = 900.0, 760.0


def iso(x, y, z):
    return (IOX + (x - y) * COS, IOY + (x + y) * SIN + z)


def iso_box(b, offset=(0, 0, 0)):
    x1, y1, z1, x2, y2, z2, layer, _ = b
    ox, oy, oz = offset
    pts = []
    for x in (x1, x2):
        for y in (y1, y2):
            for z in (z1, z2):
                pts.append(iso(x + ox, y + oy, z + oz))
    # 0..7: x1y1z1, x1y1z2, x1y2z1, x1y2z2, x2y1z1,...
    edges = [(0, 1), (2, 3), (4, 5), (6, 7),
             (0, 2), (1, 3), (4, 6), (5, 7),
             (0, 4), (1, 5), (2, 6), (3, 7)]
    for a, c in edges:
        S.line(pts[a], pts[c], layer, lw=13)


for b in BOXES:
    iso_box(b)

# parça numaraları için temsili kutu merkezleri
seen = {}
for b in BOXES:
    no = b[7]
    if no not in seen:
        seen[no] = b
for no, b in seen.items():
    x1, y1, z1, x2, y2, z2, layer, _ = b
    cx, cy = iso((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2)
    S.circle((cx, cy), 72, "KOLON")
    S.text(str(no), cx, cy, 60, "KOLON")

# ---------------------------------------------------------------- pafta ---

S.text("K-01  •  3'LÜ KOLTUK", 200, 4040, 42, "YAZI", "ml")
S.text("PARÇA KIRILIMI  ve  CNC KESİM LİSTESİ  •  1/10",
       200, 3960, 24, "YAZI", "ml")
S.line((200, 3920), (2900, 3920), "YAZI", lw=18)
S.text("2200 × 900 × 850   |   Oturma 420   |   Kol 620   |   Ayak 100",
       200, 3865, 20, "YAZI", "ml")

# malzeme/renk açıklaması
S.text("3D katı model: 03_koltuk_3d.dwg", 200, 620, 18, "YAZI", "ml")
S.text("Karkas gri • döşeme kırmızı • sünger sarı • ayak kahve", 200, 575,
       17, "YAZI", "ml")
S.text("Ölçüler mm; CNC kesim ve metrajlar ön üretim içindir.", 200, 530,
       17, "YAZI", "ml")

# ---------------------------------------------------------- BOM tablosu ---

BX0, BX1 = 3100, 5800
BY0, BY1 = 2430, 3800
S.rect(BX0, BY0, BX1, BY1, "TABLO", lw=13)
S.text("PARÇA LİSTESİ", BX0 + 30, BY1 - 50, 24, "YAZI", "ml")
S.line((BX0, BY1 - 95), (BX1, BY1 - 95), "TABLO")

cols = [(3130, "NO"), (3230, "PARÇA"), (3980, "ÖLÇÜ (mm)"),
        (4780, "MALZEME"), (5650, "ADET")]
for x, label in cols:
    S.text(label, x, BY1 - 140, 16, "YAZI", "ml")

yy = BY1 - 220
for no, name, dim, mat, qty in PARTS:
    vals = [str(no), name, dim, mat, str(qty)]
    for (x, _), val in zip(cols, vals):
        S.text(val, x, yy, 16, "YAZI", "ml")
    yy -= 130
    S.line((BX0, yy + 40), (BX1, yy + 40), "TABLO")

# ---------------------------------------------------------- CNC tablosu ---

CX0, CX1 = 3100, 5800
CY0, CY1 = 1100, 2300
S.rect(CX0, CY0, CX1, CY1, "TABLO", lw=13)
S.text("CNC KESİM LİSTESİ  •  18 mm kontrplak", CX0 + 30, CY1 - 50,
       22, "YAZI", "ml")
S.line((CX0, CY1 - 95), (CX1, CY1 - 95), "TABLO")
cnc_cols = [(3130, "NO"), (3230, "PARÇA"), (4380, "ÖLÇÜ (mm)"),
            (5450, "ADET")]
for x, label in cnc_cols:
    S.text(label, x, CY1 - 140, 16, "YAZI", "ml")
yy = CY1 - 220
for no, name, dim, qty in CNC:
    vals = [str(no), name, dim, str(qty)]
    for (x, _), val in zip(cnc_cols, vals):
        S.text(val, x, yy, 16, "YAZI", "ml")
    yy -= 150
    S.line((CX0, yy + 40), (CX1, yy + 40), "TABLO")

S.title_block(4060, 100, 180, 55, {
    "proje": "MOBİLYA FABRİKASI",
    "proje_alt": "K-01 PARÇA / CNC LİSTESİ",
    "pafta": "PARÇA KIRILIMI ve CNC",
    "pafta_no": "M-03",
    "olcek": "1/10",
    "tarih": "10.12.2026",
    "cizen": "—",
    "kontrol": "—",
    "cizim_no": "MOB-K01-BOM",
    "not": "Ön üretim şablonu — CNC ve metraj teyide tabidir.",
})

path = S.save()
print("OK", path)
