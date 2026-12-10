"""Mobilya malzeme ve aksesuar kütüphanesi (A1, 1/10)."""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadkit import Sheet

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "02_malzeme_aksesuar.dxf")

S = Sheet(841, 594, 10, OUT)
R = random.Random(20261210)


def rect(x1, y1, x2, y2, layer="TABLO", lw=None):
    S.rect(x1, y1, x2, y2, layer, lw=lw)


def txt(v, x, y, h=20, layer="YAZI", align="ml"):
    S.text(v, x, y, h, layer, align)


def card(x, y, w, h, code, title, spec):
    rect(x, y, x + w, y + h, "TABLO", lw=13)
    txt(code, x + 35, y + h - 65, 28, "YAZI", "ml")
    txt(title, x + 150, y + h - 65, 28, "YAZI", "ml")
    txt(spec, x + 35, y + 55, 20, "YAZI", "ml")
    return x + 85, y + 150, x + w - 85, y + h - 130


def _seg(c, x1, y1, x2, y2, slope):
    pts = []
    if slope > 0:
        for xx in (x1, x2):
            yy = xx + c
            if y1 <= yy <= y2:
                pts.append((xx, yy))
        for yy in (y1, y2):
            xx = yy - c
            if x1 <= xx <= x2:
                pts.append((xx, yy))
    else:
        for xx in (x1, x2):
            yy = -xx + c
            if y1 <= yy <= y2:
                pts.append((xx, yy))
        for yy in (y1, y2):
            xx = c - yy
            if x1 <= xx <= x2:
                pts.append((xx, yy))
    pts = sorted(set(pts))
    if len(pts) >= 2 and pts[0] != pts[-1]:
        S.line(pts[0], pts[-1], "MOBILYA")


def diag(x1, y1, x2, y2, step, layer="MOBILYA"):
    c = y1 - x2
    while c <= y2 - x1:
        _seg(c, x1, y1, x2, y2, +1)
        c += step


def diag2(x1, y1, x2, y2, step):
    c = x1 + y1
    while c <= x2 + y2:
        _seg(c, x1, y1, x2, y2, -1)
        c += step


def dots(x1, y1, x2, y2, step, r=10, layer="MOBILYA"):
    yy = y1 + step / 2
    while yy < y2:
        xx = x1 + step / 2
        while xx < x2:
            S.circle((xx, yy), r, layer)
            xx += step
        yy += step


def wavy(x1, y1, x2, y2, step, amp=18, layer="MOBILYA"):
    yy = y1 + step
    while yy < y2:
        pts = []
        x = x1
        while x <= x2:
            pts.append((x, yy + amp * math.sin((x - x1) / 170.0 + yy)))
            x += 35
        S.pline(pts, layer)
        yy += step


# --------------------------------------------------------------- pafta ---

S.text("MOBİLYA FABRİKASI", 200, 5770, 55, "YAZI", "ml")
S.text("MALZEME ve AKSESUAR KÜTÜPHANESİ  •  1/10  •  ÜRETİM REFERANSI",
       200, 5685, 26, "YAZI", "ml")
S.line((200, 5640), (3900, 5640), "YAZI", lw=18)
txt("Kodlar koltuk kataloğundaki A–F etiketleriyle eşleşir.",
    4300, 5750, 20, "YAZI", "ml")
txt("Metrajlar modele göre değişir; sünger yoğunluğu oturma/sırt için ayrı seçilir.",
    4300, 5700, 17, "YAZI", "ml")

# ---- üst sıra
sx = [300, 2275, 4250, 6225]
cy1 = 4150
cw, ch = 1850, 1100

for x, code, title, spec in [
    (sx[0], "M-01", "KUMAŞ", "Polyester %100 • 320 g/m²"),
    (sx[1], "M-02", "DERİ", "Suni deri • 1,2 mm"),
    (sx[2], "M-03", "SÜNGER 28D", "Yumuşak • 28 kg/m³"),
    (sx[3], "M-04", "SÜNGER 35D", "Oturma • 35 kg/m³"),
]:
    x1, y1, x2, y2 = card(x, cy1, cw, ch, code, title, spec)
    if code == "M-01":
        diag(x1, y1, x2, y2, 150)
        diag2(x1, y1, x2, y2, 150)
    elif code == "M-02":
        dots(x1, y1, x2, y2, 95, 8)
        for k in range(4):
            yy = y1 + 170 + k * 150
            S.pline([(x1 + 80, yy), (x1 + 500, yy + 30),
                     (x1 + 950, yy - 20), (x2 - 80, yy + 10)], "MOBILYA")
    elif code == "M-03":
        for k in range(38):
            xx = R.uniform(x1 + 40, x2 - 40)
            yy = R.uniform(y1 + 40, y2 - 40)
            S.circle((xx, yy), R.uniform(28, 60), "MOBILYA")
    else:
        for k in range(80):
            xx = R.uniform(x1 + 30, x2 - 30)
            yy = R.uniform(y1 + 30, y2 - 30)
            S.circle((xx, yy), R.uniform(20, 42), "MOBILYA")

# ---- orta sıra
cy2 = 2900
for x, code, title, spec in [
    (sx[0], "M-05", "KONT PLAK", "Kayın • 18 mm"),
    (sx[1], "M-06", "MDF", "Standart • 18 mm"),
    (sx[2], "M-07", "METAL", "Profil / sac • 2 mm"),
    (sx[3], "M-08", "NONWOVEN", "80 g/m² • astar"),
]:
    x1, y1, x2, y2 = card(x, cy2, cw, ch, code, title, spec)
    if code == "M-05":
        wavy(x1, y1, x2, y2, 95, 18)
        wavy(x1, y1, x2, y2, 190, 10)
    elif code == "M-06":
        yy = y1 + 50
        while yy < y2:
            S.line((x1, yy), (x2, yy), "MOBILYA")
            yy += 55
    elif code == "M-07":
        diag(x1, y1, x2, y2, 60)
    else:
        dots(x1, y1, x2, y2, 80, 5)

# ---- aksesuar sırası
cy3 = 1650
for x, code, title, spec in [
    (sx[0], "A-01", "AHŞAP AYAK", "Masif • 80×80×100"),
    (sx[1], "A-02", "METAL AYAK", "Profil • 40×40×100"),
    (sx[2], "A-03", "ÇEKYAT MEKANİZMASI", "Click-clack • çift"),
    (sx[3], "A-04", "FERMUAR / ZIMBA", "5 mm spiral / 8 mm"),
]:
    x1, y1, x2, y2 = card(x, cy3, cw, ch - 50, code, title, spec)
    midx = (x1 + x2) / 2
    midy = (y1 + y2) / 2
    if code == "A-01":
        # plan 320×320 (4× büyütülmüş detay)
        S.rect(midx - 380, midy - 160, midx - 60, midy + 160, "MOBILYA")
        S.rect(midx - 330, midy - 110, midx - 110, midy + 110, "MOBILYA")
        # elevasyon 320×400
        S.rect(midx + 60, midy - 240, midx + 380, midy + 160, "MOBILYA")
        S.line((midx + 60, midy - 160), (midx + 380, midy - 160), "MOBILYA")
        S.dim_h(midx + 60, midx + 380, midy - 330, midy - 240, 18,
                text="80", tick=16)
        S.dim_v(midy - 240, midy + 160, midx + 30, midx + 60, 18,
                text="100", tick=16)
        txt("PLAN", midx - 220, midy + 220, 16, "YAZI", "mc")
        txt("Detay 4×", midx + 440, midy + 200, 15, "YAZI", "ml")
    elif code == "A-02":
        # plan Ø160
        S.circle((midx - 280, midy - 20), 80, "MOBILYA")
        S.circle((midx - 280, midy - 20), 35, "MOBILYA")
        # elevasyon 160×400
        pts = [(midx + 20, midy - 240), (midx + 180, midy - 240),
               (midx + 140, midy + 160), (midx + 60, midy + 160)]
        S.pline(pts, "MOBILYA", close=True)
        S.circle((midx + 100, midy - 260), 60, "MOBILYA")
        S.dim_h(midx + 20, midx + 180, midy - 350, midy - 240, 18,
                text="40", tick=16)
        S.dim_v(midy - 240, midy + 160, midx - 10, midx + 20, 18,
                text="100", tick=16)
        txt("Detay 4×", midx + 200, midy + 200, 15, "YAZI", "ml")
    elif code == "A-03":
        # yan şematik: kapalı ve açık
        S.rect(midx - 360, midy - 60, midx + 200, midy + 40, "MOBILYA")
        S.line((midx - 360, midy - 60), (midx - 450, midy - 230), "KOLON")
        S.line((midx + 200, midy - 60), (midx + 290, midy - 230), "KOLON")
        S.circle((midx - 330, midy - 80), 22, "KOLON")
        S.circle((midx + 170, midy - 80), 22, "KOLON")
        S.line((midx - 360, midy + 90), (midx + 260, midy + 90), "AKS")
        S.line((midx + 260, midy + 90), (midx + 430, midy - 160), "AKS")
        S.line((midx + 430, midy - 160), (midx + 300, midy - 210), "AKS")
        txt("KAPALI", midx - 350, midy + 140, 17, "YAZI", "ml")
        txt("AÇIK", midx + 300, midy + 140, 17, "YAZI", "ml")
    else:
        # fermuar
        S.line((midx - 430, midy), (midx + 430, midy), "MOBILYA")
        xx = midx - 400
        while xx < midx + 400:
            S.line((xx, midy - 35), (xx, midy + 35), "MOBILYA")
            xx += 45
        S.rect(midx - 40, midy - 85, midx + 40, midy + 85, "KOLON")
        txt("5 mm", midx, midy - 130, 16, "YAZI")

# ---- malzeme tablosu
TABX0, TABX1 = 300, 6100
TABY0, TABY1 = 700, 1550
rect(TABX0, TABY0, TABX1, TABY1, "TABLO", lw=13)
txt("MALZEME LİSTESİ", TABX0 + 30, TABY1 - 45, 25, "YAZI", "ml")
S.line((TABX0, TABY1 - 90), (TABX1, TABY1 - 90), "TABLO")

headers = [("KOD", 30), ("MALZEME", 180), ("TEKNİK ÖZELLİK", 1150),
           ("KULLANIM", 3350)]
for label, dx in headers:
    txt(label, TABX0 + dx, TABY1 - 140, 18, "YAZI", "ml")

rows = [
    ("M-01", "Kumaş", "Polyester %100, 320 g/m²", "Döşeme / A"),
    ("M-02", "Suni deri", "1,2 mm, PU kaplı", "Döşeme / A"),
    ("M-03", "Sünger 28D", "28 kg/m³, yumuşak", "Sırt / B"),
    ("M-04", "Sünger 35D", "35 kg/m³, oturma", "Oturma / B"),
    ("M-05", "Kayın kontrplak", "18 mm, su bazlı yapıştırıcı", "İskelet / C"),
    ("M-06", "MDF", "18 mm, E1", "Kapak / C"),
    ("M-07", "Metal", "2 mm sac / 30×30 profil", "Mekanizma / D"),
    ("M-08", "Nonwoven", "80 g/m² astar", "Astar / F"),
]
yy = TABY1 - 230
for row in rows:
    for (label, dx), val in zip(headers, row):
        txt(val, TABX0 + dx, yy, 17, "YAZI", "ml")
    yy -= 110
    S.line((TABX0, yy + 40), (TABX1, yy + 40), "TABLO")

S.scale_bar(300, 250, 1000, 2, 55)

S.title_block(6420, 100, 180, 55, {
    "proje": "MOBİLYA FABRİKASI",
    "proje_alt": "MALZEME / AKSESUAR KÜTÜPHANESİ",
    "pafta": "MALZEME ve AKSESUAR",
    "pafta_no": "M-02",
    "olcek": "1/10",
    "tarih": "10.12.2026",
    "cizen": "—",
    "kontrol": "—",
    "cizim_no": "MOB-MAL-01",
    "not": "Ön üretim referansı — tedarikçi teyidi gerekir.",
})

path = S.save()
print("OK", path)
