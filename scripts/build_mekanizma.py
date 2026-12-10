"""Ç-01 çekyat click-clack mekanizması — kapalı/açık kinematik pafta (A2, 1/5)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadkit import Sheet

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "05_cek_yat_mekanizmasi.dxf")

S = Sheet(841, 594, 5, OUT)  # A1, 1/5


def bar(a, b, t=32, layer="DUVAR", lw=25):
    x1, y1 = a
    x2, y2 = b
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * t / 2.0, dx / L * t / 2.0
    pts = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
           (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
    S.pline(pts, layer, close=True, lw=lw)


def circle(c, r=22, layer="KOLON"):
    S.circle(c, r, layer)
    S.circle(c, 4, layer)


def dims_closed(ox, oy):
    # ox, oy: yerel y,z -> pafta x,y
    S.dim_h(ox + 0, ox + 950, oy - 160, oy, 14, tick=12)
    S.dim_v(oy, oy + 850, ox - 110, ox, 14, tick=12)


def dims_open(ox, oy):
    S.dim_h(ox + 0, ox + 1500, oy - 160, oy, 14, tick=12)
    S.dim_v(oy, oy + 850, ox - 110, ox, 14, tick=12)


def draw_closed(ox, oy):
    # zemin / sabit taban
    S.line((ox, oy), (ox + 950, oy), "AKS")
    bar((ox + 50, oy + 100), (ox + 900, oy + 100), 28, "DUVAR", 20)
    # oturma çerçevesi
    bar((ox + 100, oy + 420), (ox + 650, oy + 420), 45, "DUVAR", 30)
    # sırt çerçevesi
    bar((ox + 650, oy + 420), (ox + 650, oy + 850), 55, "DUVAR", 30)
    # arka ayak / destek
    bar((ox + 100, oy + 100), (ox + 100, oy + 420), 28, "MOBILYA", 18)
    bar((ox + 800, oy + 100), (ox + 600, oy + 420), 28, "MOBILYA", 18)
    bar((ox + 600, oy + 420), (ox + 650, oy + 420), 24, "MOBILYA", 18)
    for p in [(ox + 100, oy + 100), (ox + 100, oy + 420),
              (ox + 600, oy + 420), (ox + 650, oy + 420),
              (ox + 650, oy + 850), (ox + 800, oy + 100)]:
        circle(p, 18)
    S.text("KAPALI  •  OTURMA", ox + 475, oy + 920, 32, "YAZI", "mc")
    dims_closed(ox, oy)


def draw_open(ox, oy):
    S.line((ox, oy), (ox + 1500, oy), "AKS")
    bar((ox + 50, oy + 100), (ox + 900, oy + 100), 28, "DUVAR", 20)
    # oturma yatağı (öne açılmış)
    bar((ox + 0, oy + 420), (ox + 650, oy + 420), 45, "DUVAR", 30)
    # sırt yatağa yatmış
    bar((ox + 650, oy + 420), (ox + 1500, oy + 420), 55, "DUVAR", 30)
    bar((ox + 650, oy + 480), (ox + 1500, oy + 480), 55, "DUVAR", 30)
    # destek linkleri
    bar((ox + 100, oy + 100), (ox + 100, oy + 420), 28, "MOBILYA", 18)
    bar((ox + 800, oy + 100), (ox + 700, oy + 420), 28, "MOBILYA", 18)
    bar((ox + 700, oy + 420), (ox + 650, oy + 420), 24, "MOBILYA", 18)
    for p in [(ox + 100, oy + 100), (ox + 100, oy + 420),
              (ox + 650, oy + 420), (ox + 700, oy + 420),
              (ox + 800, oy + 100), (ox + 1500, oy + 420)]:
        circle(p, 18)
    # hareket yayı: sırt üst noktası (650,850) -> (1500,420)
    pts = []
    for k in range(21):
        a = math.radians(90 - 90 * k / 20.0)
        pts.append((ox + 650 + 430 * math.cos(a),
                    oy + 420 + 430 * math.sin(a)))
    S.pline(pts, "AKS")
    S.text("HAREKET YÖNÜ", ox + 1030, oy + 690, 14, "AKS", "mc")
    S.text("AÇIK  •  YATAK", ox + 750, oy + 920, 32, "YAZI", "mc")
    dims_open(ox, oy)


# pafta başlığı
S.text("Ç-01  •  ÇEKYAT MEKANİZMASI", 200, 2780, 54, "YAZI", "ml")
S.text("CLICK-CLACK  •  KAPALI / AÇIK KİNEMATİK ŞEMA  •  1/5",
       200, 2690, 30, "YAZI", "ml")
S.line((200, 2640), (3900, 2640), "YAZI", lw=20)

draw_closed(300, 950)
draw_open(1500, 950)

# hareket açıklaması
S.text("Sırt, arka pivot etrafında 90° döner; oturma yatağı öne kayar.",
       3000, 870, 16, "YAZI", "ml")
S.text("Şematik mekanizmadır; gerçek link boyları ve yay/stoper tedarikçi geometrisine göre güncellenmelidir.",
       3000, 820, 13, "YAZI", "ml")

# parça tablosu
TX0, TX1 = 300, 2800
TY0, TY1 = 180, 700
S.rect(TX0, TY0, TX1, TY1, "TABLO", lw=13)
S.text("MEKANİZMA PARÇALARI (1 ÇİFT)", TX0 + 25, TY1 - 30, 18, "YAZI", "ml")
S.line((TX0, TY1 - 55), (TX1, TY1 - 55), "TABLO")
cols = [(325, "NO"), (420, "PARÇA"), (1250, "MALZEME"), (2400, "ADET")]
for x, label in cols:
    S.text(label, x, TY1 - 80, 13, "YAZI", "ml")
rows = [
    ("1", "Taban rayı", "40×40×2 profil", "2"),
    ("2", "Oturma çerçevesi", "30×30×2 profil", "2"),
    ("3", "Sırt çerçevesi", "30×30×2 profil", "2"),
    ("4", "Yan link", "6 mm sac", "4"),
    ("5", "Pivot pimi", "Ø12 paslanmaz", "8"),
    ("6", "Stoper / yay", "Yay çeliği", "2"),
]
yy = TY1 - 115
for row in rows:
    for (x, _), val in zip(cols, row):
        S.text(val, x, yy, 13, "YAZI", "ml")
    yy -= 65
    S.line((TX0, yy + 20), (TX1, yy + 20), "TABLO")

# ölçü notu
S.text("Kapalı derinlik 950  •  Açık derinlik 1500  •  Oturma 420  •  Sırt 850",
       3000, 730, 14, "YAZI", "ml")
S.text("Pivotlar Ø12; tüm çelik parçalar 2 mm sac/profil.", 3000, 685,
       13, "YAZI", "ml")

S.title_block(3200, 100, 180, 55, {
    "proje": "MOBİLYA FABRİKASI",
    "proje_alt": "Ç-01 ÇEKYAT MEKANİZMASI",
    "pafta": "KİNEMATİK MEKANİZMA",
    "pafta_no": "M-04",
    "olcek": "1/5",
    "tarih": "10.12.2026",
    "cizen": "—",
    "kontrol": "—",
    "cizim_no": "MOB-C01-MEK",
    "not": "Şematik ön üretim — gerçek mekanizma geometrisi teyide tabidir.",
})

path = S.save()
print("OK", path)
