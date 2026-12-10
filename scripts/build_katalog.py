"""Mobilya fabrikası koltuk üretim kataloğu (A1, 1/10)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadkit import Sheet

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "01_koltuk_katalogu.dxf")

S = Sheet(841, 594, 10, OUT)  # A1, 1/10
S.title = "KOLTUK ÜRETİM KATALOĞU"

MODELS = [
    dict(code="K-01", name="3'LÜ KOLTUK", W=2200, D=900, H=850,
         seat=420, arm=620, leg=100, arm_w=180, back=200, cushions=3),
    dict(code="Ç-01", name="ÇEKYAT", W=2000, D=950, H=850,
         seat=420, arm=620, leg=100, arm_w=175, back=210, cushions=2,
         open=1500),
    dict(code="T-01", name="TEKLİ KOLTUK", W=900, D=850, H=850,
         seat=420, arm=620, leg=100, arm_w=160, back=200, cushions=1),
    dict(code="U-01", name="UZUN KOLTUK", W=2600, D=950, H=850,
         seat=420, arm=620, leg=100, arm_w=190, back=210, cushions=3),
]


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


def txt(value, x, y, h=22, layer="YAZI", align="mc"):
    S.text(value, x, y, h, layer, align)


def tag(x, y, letter, tx, ty):
    S.circle((x, y), 36, "KOLON")
    S.text(letter, x, y, 30, "KOLON")
    S.line((x, y), (tx, ty), "KOLON")


def plan(x, y, m):
    W, D = m["W"], m["D"]
    arm, back = m["arm_w"], m["back"]
    rrect(x, y, x + W, y + D, 45, "DUVAR", lw=30)
    line((x, y + D - back), (x + W, y + D - back), "ICDUVAR", 20)
    line((x + arm, y), (x + arm, y + D - back), "ICDUVAR", 20)
    line((x + W - arm, y), (x + W - arm, y + D - back),
         "ICDUVAR", 20)
    # oturma yastıkları
    ix0, ix1 = x + arm + 15, x + W - arm - 15
    iy0, iy1 = y + 15, y + D - back - 15
    rrect(ix0, iy0, ix1, iy1, 22, "MOBILYA", lw=13)
    n = m["cushions"]
    for i in range(1, n):
        xx = ix0 + (ix1 - ix0) * i / n
        line((xx, iy0), (xx, iy1), "MOBILYA", 9)
    # dikiş / biye
    line((x + arm + 35, y + 35), (x + W - arm - 35, y + 35),
         "MOBILYA", 9)
    # ayak izleri
    for lx, ly in [(70, 70), (W - 70, 70), (70, D - 70),
                   (W - 70, D - 70)]:
        S.circle((x + lx, y + ly), 22, "MOBILYA")
        line((x + lx - 12, y + ly), (x + lx + 12, y + ly), "MOBILYA", 9)
        line((x + lx, y + ly - 12), (x + lx, y + ly + 12), "MOBILYA", 9)


def front(x, y, m):
    W, H = m["W"], m["H"]
    arm, back = m["arm_w"], m["back"]
    leg, seat, armh = m["leg"], m["seat"], m["arm"]
    # ayaklar
    for lx in (80, W - 150, W / 2 - 35 if W > 1200 else -999):
        if lx < 0:
            continue
        S.rect(x + lx, y, x + lx + 70, y + leg, "DUVAR", lw=20)
    # gövde dış hattı
    pts = [
        (x, y + leg), (x, y + armh), (x + arm, y + armh),
        (x + arm, y + H), (x + W - arm, y + H),
        (x + W - arm, y + armh), (x + W, y + armh),
        (x + W, y + leg),
    ]
    S.pline([(px, py) for px, py in pts], "DUVAR", lw=30)
    line((x, y + leg), (x + W, y + leg), "DUVAR", 20)
    # oturma / sırt yastıkları
    line((x + arm, y + seat), (x + W - arm, y + seat),
         "ICDUVAR", 20)
    n = m["cushions"]
    iw = (W - 2 * arm) / n
    for i in range(1, n):
        xx = x + arm + iw * i
        line((xx, y + leg), (xx, y + H), "MOBILYA", 9)
    # yastık üstü hafif kavis (referans: sc16)
    for i in range(n):
        xa = x + arm + iw * i + 15
        xb = x + arm + iw * (i + 1) - 15
        pts = []
        for k in range(7):
            t = k / 6.0
            pts.append((xa + (xb - xa) * t,
                        y + seat + 8 + 14 * math.sin(math.pi * t)))
        S.pline(pts, "MOBILYA", close=False)
    # biye / dikiş
    line((x + arm + 15, y + seat + 12),
         (x + W - arm - 15, y + seat + 12), "MOBILYA", 9)
    line((x + arm + 15, y + H - 18),
         (x + W - arm - 15, y + H - 18), "MOBILYA", 9)
    # kol üstü ve gövde alt çizgisi
    line((x + 15, y + armh - 15), (x + arm - 15, y + armh - 15),
         "MOBILYA", 9)
    line((x + W - arm + 15, y + armh - 15),
         (x + W - 15, y + armh - 15), "MOBILYA", 9)
    line((x + 15, y + leg + 70), (x + W - 15, y + leg + 70),
         "MOBILYA", 9)
    # ölçüler
    S.dim_h(x, x + W, y - 65, y, 20, tick=18)
    S.dim_v(y, y + H, x - 90, x, 20, tick=18)


def side(x, y, m):
    D, H = m["D"], m["H"]
    back = m["back"]
    leg, seat, armh = m["leg"], m["seat"], m["arm"]
    # ayaklar
    for lx in (50, D - 100):
        S.rect(x + lx, y, x + lx + 50, y + leg, "DUVAR", lw=20)
    # yan profil
    pts = [
        (x, y + leg), (x, y + H), (x + back, y + H),
        (x + back, y + armh), (x + D, y + armh),
        (x + D, y + leg),
    ]
    S.pline([(px, py) for px, py in pts], "DUVAR", lw=30)
    line((x, y + leg), (x + D, y + leg), "DUVAR", 20)
    line((x + back, y + seat), (x + D, y + seat), "ICDUVAR", 20)
    line((x + back + 12, y + armh - 14),
         (x + D - 15, y + armh - 14), "MOBILYA", 9)
    line((x + back + 12, y + seat - 12),
         (x + D - 15, y + seat - 12), "MOBILYA", 9)
    S.dim_h(x, x + D, y - 65, y, 20, tick=18)
    # çekyat açık pozisyon
    if m.get("open"):
        op = m["open"]
        line((x, y + seat), (x + op, y + seat), "AKS")
        line((x + op, y), (x + op, y + seat), "AKS")
        line((x, y + leg), (x + op, y + leg), "AKS")
        txt("AÇIK %d" % op, x + op - 20, y + seat + 50, 18, "YAZI", "mr")


def model_panel(px, py, pw, ph, m):
    S.rect(px, py, px + pw, py + ph, "TABLO", lw=9)
    # başlık
    txt("%s  •  %s" % (m["code"], m["name"]), px + 25, py + ph - 55,
        34, "YAZI", "ml")
    txt("%d × %d × %d   |   Oturma %d   |   Kol %d   |   Ayak %d"
        % (m["W"], m["D"], m["H"], m["seat"], m["arm"], m["leg"]),
        px + 25, py + ph - 95, 22, "YAZI", "ml")
    txt("PLAN (üst)   •   ÖN (alt)   •   YAN (sağ)", px + 25,
        py + ph - 127, 16, "YAZI", "ml")
    # plan
    plan(px + 260, py + 1000, m)
    # ön
    front(px + 260, py + 130, m)
    # yan
    if m["code"] == "U-01":
        sx = px + 2920
    elif m["code"] == "Ç-01":
        sx = px + 2300
    elif m["code"] == "T-01":
        sx = px + 1400
    else:
        sx = px + 2700
    side(sx, py + 130, m)
    # panel BOM / üretim notu
    bx = px + 3000
    by = py + 1120
    S.rect(bx, by, bx + 850, by + 760, "TABLO", lw=9)
    txt("MALZEME / AKSESUAR", bx + 15, by + 720, 18, "YAZI", "ml")
    rows = [
        "A  Kumaş          3,5 m",
        "B  Sünger 35D     2,2 m²",
        "C  Kontrplak 18   1,8 m²",
        "D  Ayak           4 ad",
    ]
    if m.get("open"):
        rows.append("E  Mekanizma      1 takım")
    rows.append("F  Fermuar/zımba  1 set")
    yy = by + 630
    for r in rows:
        txt(r, bx + 15, yy, 16, "YAZI", "ml")
        yy -= 105
    # malzeme etiketleri (ön görünüş)
    fx = px + 260
    fy = py + 130
    W = m["W"]
    tag(fx + W * 0.50, fy + 700, "A", fx + W * 0.50, fy + 790)
    tag(fx + W * 0.36, fy + 480, "B", fx + W * 0.36, fy + 520)
    tag(fx + W * 0.55, fy + 230, "C", fx + W * 0.55, fy + 300)
    tag(fx + 55, fy + 50, "D", fx + 95, fy + 70)
    if m.get("open"):
        tag(fx + W * 0.78, fy + 300, "E", fx + W * 0.70, fy + 250)


# --------------------------------------------------------------- pafta ---

S.text("MOBİLYA FABRİKASI", 200, 5770, 55, "YAZI", "ml")
S.text("KOLTUK ÜRETİM KATALOĞU  •  1/10  •  ÖN ÜRETİM PAFTASI",
       200, 5685, 26, "YAZI", "ml")
S.line((200, 5640), (3600, 5640), "YAZI", lw=18)

S.text("A  Kumaş", 4450, 5770, 20, "YAZI", "ml")
S.text("B  Sünger 35D", 4450, 5720, 20, "YAZI", "ml")
S.text("C  Kayın kontrplak iskelet", 5550, 5770, 18, "YAZI", "ml")
S.text("D  Masif ahşap ayak", 5550, 5720, 18, "YAZI", "ml")
S.text("E  Çekyat mekanizması", 7200, 5770, 18, "YAZI", "ml")
S.text("Ölçüler mm; üretim öncesi teyide tabidir.", 7200, 5720, 17,
       "YAZI", "mr")

model_panel(200, 3150, 3900, 2200, MODELS[0])
model_panel(4350, 3150, 3900, 2200, MODELS[1])
model_panel(200, 700, 3900, 2200, MODELS[2])
model_panel(4350, 700, 3900, 2200, MODELS[3])

S.scale_bar(200, 200, 1000, 2, 55)

S.title_block(6420, 100, 180, 55, {
    "proje": "MOBİLYA FABRİKASI",
    "proje_alt": "KOLTUK / ÇEKYAT / TEKLİ / UZUN KOLTUK",
    "pafta": "KOLTUK ÜRETİM KATALOĞU",
    "pafta_no": "M-01",
    "olcek": "1/10",
    "tarih": "10.12.2026",
    "cizen": "—",
    "kontrol": "—",
    "cizim_no": "MOB-KAT-01",
    "not": "Ön üretim şablonu — ölçü, kumaş ve mekanizma teyide tabidir.",
})

path = S.save()
print("OK", path)
