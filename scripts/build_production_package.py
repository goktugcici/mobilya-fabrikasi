"""Dört model için BOM, CNC, nesting, kumaş/sünger ve Excel üretim paketi."""

import csv
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_models import MODELS, bom_rows, cnc_rows, cnc_parts, consumption

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_XLSX = os.path.join(BASE, "Mobilya_Uretim_Paketi.xlsx")
NEST_PNG = os.path.join(BASE, "onizleme_nesting.png")
DATE = "10.12.2026"

SHEET_W, SHEET_H = 2100.0, 2800.0
MARGIN, KERF = 15.0, 4.0


# ----------------------------------------------------------- nesting ---

class FR:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h


def intersects(a, b):
    return not (b.x >= a.x + a.w or b.x + b.w <= a.x or
                b.y >= a.y + a.h or b.y + b.h <= a.y)


def split_free(free, used):
    out = []
    for f in free:
        if not intersects(f, used):
            out.append(f)
            continue
        if used.x > f.x:
            out.append(FR(f.x, f.y, used.x - f.x, f.h))
        if used.x + used.w < f.x + f.w:
            out.append(FR(used.x + used.w, f.y,
                          f.x + f.w - used.x - used.w, f.h))
        if used.y > f.y:
            out.append(FR(f.x, f.y, f.w, used.y - f.y))
        if used.y + used.h < f.y + f.h:
            out.append(FR(f.x, used.y + used.h, f.w,
                          f.y + f.h - used.y - used.h))
    # iç içe kalanları ayıkla
    keep = []
    for i, a in enumerate(out):
        inside = False
        for j, b in enumerate(out):
            if i == j:
                continue
            if (a.x >= b.x and a.y >= b.y and
                    a.x + a.w <= b.x + b.w and a.y + a.h <= b.y + b.h):
                inside = True
                break
        if not inside:
            keep.append(a)
    return keep


EPS = 1e-6


def split_rect(f, used):
    """f'den used'u çıkar; kalan dikdörtgenleri döndür."""
    if not intersects(f, used):
        return [f]
    out = []
    if used.x > f.x + EPS:
        out.append(FR(f.x, f.y, used.x - f.x, f.h))
    if used.x + used.w < f.x + f.w - EPS:
        out.append(FR(used.x + used.w, f.y,
                      f.x + f.w - used.x - used.w, f.h))
    if used.y > f.y + EPS:
        out.append(FR(f.x, f.y, f.w, used.y - f.y))
    if used.y + used.h < f.y + f.h - EPS:
        out.append(FR(f.x, used.y + used.h, f.w,
                      f.y + f.h - used.y - used.h))
    return out


def prune(rects):
    keep = []
    for i, a in enumerate(rects):
        if a.w <= EPS or a.h <= EPS:
            continue
        contained = False
        for j, b in enumerate(rects):
            if i == j:
                continue
            if (a.x >= b.x - EPS and a.y >= b.y - EPS and
                    a.x + a.w <= b.x + b.w + EPS and
                    a.y + a.h <= b.y + b.h + EPS and
                    (a.w < b.w - EPS or a.h < b.h - EPS)):
                contained = True
                break
        if not contained:
            keep.append(a)
    return keep


def pack(parts):
    # parts: list of dict(model, part, w, h)
    items = sorted(parts, key=lambda p: max(p["w"], p["h"]) * p["h"],
                   reverse=True)
    boards = []
    free = []
    placements = []

    def new_board():
        boards.append([])
        free.append(FR(MARGIN, MARGIN, SHEET_W - 2 * MARGIN,
                       SHEET_H - 2 * MARGIN))

    for p in items:
        choices = []
        if not free:
            new_board()
        for bi, fr in enumerate(free):
            for rot in (False, True):
                w = p["h"] if rot else p["w"]
                h = p["w"] if rot else p["h"]
                if w + KERF <= fr.w and h + KERF <= fr.h:
                    score = (min(fr.w - w, fr.h - h),
                             (fr.w - w) * (fr.h - h))
                    choices.append((score, bi, fr, w, h, rot))
        if not choices:
            new_board()
            fr = free[-1]
            rot = p["w"] > SHEET_W - 2 * MARGIN
            w = p["h"] if rot else p["w"]
            h = p["w"] if rot else p["h"]
            choices = [((0, 0), len(free) - 1, fr, w, h, rot)]
        _, bi, fr, w, h, rot = min(choices, key=lambda c: c[0])
        x, y = fr.x, fr.y
        used = FR(x, y, w + KERF, h + KERF)
        # yerel free listesini güncelle
        local_used = used
        free.pop(bi)
        free.extend(split_free([fr], local_used))
        # tüm board free listesini tekrar oluşturmak yerine, kullanılan board'u izle
        # basit yaklaşım: her board için ayrı free listesi tutmak gerekir
        # aşağıdaki ikinci geçişte board bazlı paketleme yapılır
        boards[-1].append(dict(model=p["model"], part=p["part"],
                               x=x, y=y, w=p["w"], h=p["h"], rot=rot))
        placements.append(dict(board=len(boards), model=p["model"],
                               part=p["part"], x=x, y=y,
                               w=p["w"], h=p["h"], rot=rot))
    return boards, placements


def pack_simple(parts):
    """Board başına MaxRects; her kullanım tüm serbest dikdörtgenlerden düşülür."""
    items = sorted(parts, key=lambda p: (max(p["w"], p["h"]),
                                         p["w"] * p["h"]), reverse=True)
    boards = []
    for p in items:
        best = None
        for bi, b in enumerate(boards):
            for fr in b["free"]:
                for rot in (False, True):
                    w = p["h"] if rot else p["w"]
                    h = p["w"] if rot else p["h"]
                    if w + KERF <= fr.w + EPS and h + KERF <= fr.h + EPS:
                        score = (min(fr.w - w, fr.h - h),
                                 max(fr.w - w, fr.h - h), bi, fr.y, fr.x)
                        if best is None or score < best[0]:
                            best = (score, bi, fr, w, h, rot)
        if best:
            _, bi, fr, w, h, rot = best
            b = boards[bi]
            used = FR(fr.x, fr.y, w + KERF, h + KERF)
            b["free"] = prune([r for f in b["free"]
                               for r in split_rect(f, used)])
            b["parts"].append(dict(model=p["model"], part=p["part"],
                                   x=fr.x, y=fr.y, w=p["w"], h=p["h"],
                                   rot=rot))
        else:
            b = dict(free=[FR(MARGIN, MARGIN, SHEET_W - 2 * MARGIN,
                              SHEET_H - 2 * MARGIN)], parts=[])
            boards.append(b)
            fr = b["free"][0]
            rot = p["w"] > SHEET_W - 2 * MARGIN
            w = p["h"] if rot else p["w"]
            h = p["w"] if rot else p["h"]
            if w + KERF > fr.w + EPS or h + KERF > fr.h + EPS:
                raise RuntimeError("Parça levhaya sığmıyor: %s %s %dx%d"
                                   % (p["model"], p["part"], p["w"], p["h"]))
            used = FR(fr.x, fr.y, w + KERF, h + KERF)
            b["free"] = prune([r for f in b["free"]
                               for r in split_rect(f, used)])
            b["parts"].append(dict(model=p["model"], part=p["part"],
                                   x=fr.x, y=fr.y, w=p["w"], h=p["h"],
                                   rot=rot))
    return boards


def nesting_png(boards, path):
    n = len(boards)
    cols = 2 if n > 1 else 1
    rows = int(math.ceil(n / float(cols)))
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 6.2 * rows))
    if n == 1:
        axes = [axes]
    else:
        axes = axes.flatten()
    colors = {"K-01": "#4e79a7", "Ç-01": "#f28e2b",
              "T-01": "#59a14f", "U-01": "#b07aa1",
              "B-01": "#e15759", "P-01": "#76b7b2", "L-01": "#9c755f"}
    for i, b in enumerate(boards):
        ax = axes[i]
        ax.set_xlim(-50, SHEET_W + 50)
        ax.set_ylim(-50, SHEET_H + 50)
        ax.set_aspect("equal")
        ax.add_patch(Rectangle((0, 0), SHEET_W, SHEET_H,
                               fill=False, lw=1.5))
        for p in b["parts"]:
            ew, eh = ((p["h"], p["w"]) if p["rot"] else (p["w"], p["h"]))
            ax.add_patch(Rectangle((p["x"], p["y"]), ew, eh,
                                   facecolor=colors.get(p["model"], "#ccc"),
                                   edgecolor="#333", alpha=0.6, lw=0.7))
            if ew > 300 and eh > 140:
                ax.text(p["x"] + ew / 2, p["y"] + eh / 2,
                        "%s\n%s" % (p["model"], p["part"]),
                        ha="center", va="center", fontsize=6)
        ax.set_title("Levha %d  •  %2.0f%%" %
                     (i + 1, 100.0 * sum(p["w"] * p["h"] for p in b["parts"]) /
                      (SHEET_W * SHEET_H)), fontsize=9)
        ax.axis("off")
    for j in range(n, len(axes)):
        axes[j].axis("off")
    fig.savefig(path, dpi=170, facecolor="white", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------- veri ---

bom = []
for m in MODELS:
    for i, row in enumerate(bom_rows(m), 1):
        code, name, size, mat, qty, unit = row
        bom.append(dict(model=code, code="%s-%02d" % (code, i),
                        part=name, size=size, material=mat,
                        qty=qty, unit=unit))

cnc = []
for m in MODELS:
    for code, name, w, h, qty in cnc_parts(m):
        for k in range(qty):
            cnc.append(dict(model=code, part=name, w=w, h=h,
                            material="Kayın kontrplak 18 mm",
                            qty=1))

boards = pack_simple(cnc)
nesting_png(boards, NEST_PNG)

cons = []
for m in MODELS:
    fab, foam = consumption(m)
    cons.append(dict(model=m["code"], fabric=fab, foam=foam))

# --------------------------------------------------- donanım / maliyet ---

PRICES = dict(plywood_m2=700.0, fabric_m2=450.0, foam_kg=600.0,
              leg=120.0, mechanism=2500.0, consumable=600.0,
              edge_m=25.0, labor_h=450.0)
LABOR_H = {"K-01": 6.0, "Ç-01": 8.0, "T-01": 4.0, "U-01": 7.0,
           "B-01": 4.0, "P-01": 2.0, "L-01": 10.0}
FIRE = 1.15


def hardware_rows(m):
    leg_qty = 6 if m.get("kind") == "corner" else 4
    rows = [
        ("Ayak masif 80×80×100", leg_qty, "adet"),
        ("Keçe / glide", leg_qty, "adet"),
        ("Kuşak (nonwoven 80 mm)", round(5 * m["W"] / 1000.0, 2), "m"),
        ("Fermuar 60 cm", 2 * m["cushions"], "adet"),
        ("Zımba teli J-16", 1, "kutu"),
        ("Kumaş yapıştırıcı", 0.5, "kg"),
        ("Vida / bağlantı seti", 1, "set"),
        ("Astar nonwoven", round(m["W"] * m["D"] / 1e6 * 1.2, 2), "m²"),
    ]
    if m.get("mechanism"):
        rows.append(("Click-clack mekanizma", 1, "takım"))
    return rows


hardware = []
for m in MODELS:
    for name, qty, unit in hardware_rows(m):
        hardware.append(dict(model=m["code"], part=name, qty=qty, unit=unit))

edge = []
for m in MODELS:
    length = 0.0
    for _, _, w, h, qty in cnc_parts(m):
        length += 2 * (w + h) * qty / 1000.0
    edge.append(dict(model=m["code"], meters=round(length * 1.1, 2)))

costs = []
for m in MODELS:
    cons_m = next(x for x in cons if x["model"] == m["code"])
    edge_m = next(x for x in edge if x["model"] == m["code"])["meters"]
    ply_area = (sum(w * h * qty for _, _, w, h, qty in cnc_parts(m))
                / 1e6 * FIRE)
    c = dict(model=m["code"],
             plywood=ply_area * PRICES["plywood_m2"],
             fabric=cons_m["fabric"] * PRICES["fabric_m2"],
             foam=cons_m["foam"] * PRICES["foam_kg"],
             edge=edge_m * PRICES["edge_m"],
             leg=(6 if m.get("kind") == "corner" else 4) * PRICES["leg"],
             consumable=PRICES["consumable"],
             mechanism=PRICES["mechanism"] if m.get("mechanism") else 0.0)
    c["subtotal"] = sum(c[k] for k in
                        ("plywood", "fabric", "foam", "edge", "leg",
                         "consumable", "mechanism"))
    c["labor"] = LABOR_H[m["code"]] * PRICES["labor_h"]
    c["overhead"] = c["subtotal"] * 0.10
    c["total"] = c["subtotal"] + c["labor"] + c["overhead"]
    costs.append(c)

util = [100.0 * sum(p["w"] * p["h"] for p in b["parts"]) /
        (SHEET_W * SHEET_H) for b in boards]


# ------------------------------------------------------------- Excel ---

wb = openpyxl.Workbook()
thin = Side(style="thin", color="B0B0B0")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
head_fill = PatternFill("solid", fgColor="1F3864")
head_font = Font(color="FFFFFF", bold=True, size=10)
title_font = Font(bold=True, size=16, color="1F3864")
sub_font = Font(size=10, color="555555")
alt_fill = PatternFill("solid", fgColor="F2F2F2")


def sheet(name):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    return ws


def header(ws, row, values, widths=None):
    for c, v in enumerate(values, 1):
        cell = ws.cell(row=row, column=c, value=v)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal="center", vertical="center",
                                   wrap_text=True)
        cell.border = border
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = title_font
    if sub:
        ws["A2"] = sub
        ws["A2"].font = sub_font
    ws.row_dimensions[1].height = 24


# Özet
ws = wb.active
ws.title = "Özet"
ws.sheet_view.showGridLines = False
title(ws, "MOBİLYA FABRİKASI — ÜRETİM PAKETİ",
      "K-01 / Ç-01 / T-01 / U-01  •  %s  •  ön üretim" % DATE)
ws.column_dimensions["A"].width = 26
ws.column_dimensions["B"].width = 16
ws.column_dimensions["C"].width = 16
ws.column_dimensions["D"].width = 16
ws.column_dimensions["E"].width = 16
ws.column_dimensions["F"].width = 16
ws.column_dimensions["G"].width = 18
r = 4
ws.cell(r, 1, "MODEL").font = Font(bold=True)
for c, v in enumerate(["Kod", "Ad", "G × D × Y", "Oturma", "Kol", "Ayak"], 2):
    ws.cell(r, c, v).font = Font(bold=True)
r += 1
for m in MODELS:
    vals = [m["code"], m["name"],
            "%d × %d × %d" % (m["W"], m["D"], m["H"]),
            m["seat"], m["arm"], m["leg"]]
    for c, v in enumerate(vals, 1):
        ws.cell(r, c, v)
        ws.cell(r, c).border = border
    r += 1
r += 1
summary = [
    ("BOM satırı", len(bom)),
    ("CNC parça", len(cnc)),
    ("Kontrplak levha", len(boards)),
    ("Ortalama levha verimi", "%.1f%%" % (sum(util) / len(util))),
    ("Toplam kumaş", "%.2f m²" % sum(x["fabric"] for x in cons)),
    ("Toplam sünger", "%.2f kg" % sum(x["foam"] for x in cons)),
    ("Donanım kalemi", len(hardware)),
    ("Toplam ön maliyet", "%.0f TL (%d model)" %
     (sum(c["total"] for c in costs), len(MODELS))),
]
for k, v in summary:
    ws.cell(r, 1, k).font = Font(bold=True)
    ws.cell(r, 2, v)
    r += 1
r += 1
ws.cell(r, 1, "Dosyalar").font = Font(bold=True)
r += 1
for line in ["Mobilya_Uretim_Paketi.xlsx", "bom.csv", "cnc.csv",
             "nesting.csv", "kumas_sunger.csv", "donanim.csv",
             "kenar_bandi.csv", "maliyet.csv", "onizleme_nesting.png"]:
    ws.cell(r, 1, line)
    r += 1
ws.cell(r + 1, 1,
        "Not: Ölçü, kesim payı, damar yönü, mekanizma ve tedarikçi verileri teyide tabidir.").font = sub_font

# BOM
ws = sheet("BOM")
title(ws, "PARÇA LİSTESİ (BOM)", "1 adet / model  •  ölçüler mm")
header(ws, 4, ["Model", "Kod", "Parça", "Ölçü", "Malzeme", "Adet", "Birim"],
       [10, 12, 24, 24, 34, 8, 10])
for i, x in enumerate(bom, 5):
    for c, v in enumerate([x["model"], x["code"], x["part"], x["size"],
                           x["material"], x["qty"], x["unit"]], 1):
        cell = ws.cell(i, c, v)
        cell.border = border
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    if i % 2 == 0:
        for c in range(1, 8):
            ws.cell(i, c).fill = alt_fill
ws.freeze_panes = "A5"

# CNC
ws = sheet("CNC")
title(ws, "CNC KESİM LİSTESİ", "18 mm kayın kontrplak  •  kesim payı ve damar yönü teyide tabi")
header(ws, 4, ["Model", "Parça", "En (mm)", "Boy (mm)", "Adet", "Malzeme"],
       [10, 26, 12, 12, 8, 28])
for i, x in enumerate(cnc, 5):
    for c, v in enumerate([x["model"], x["part"], x["w"], x["h"],
                           1, x["material"]], 1):
        cell = ws.cell(i, c, v)
        cell.border = border
    if i % 2 == 0:
        for c in range(1, 7):
            ws.cell(i, c).fill = alt_fill
ws.freeze_panes = "A5"

# Kumaş / sünger
ws = sheet("Kumaş-Sünger")
title(ws, "KUMAŞ ve SÜNGER METRAJI", "1 adet / model  •  %15 dikiş/fire payı dahil")
header(ws, 4, ["Model", "Kumaş (m²)", "Sünger (kg)", "Not"],
       [14, 16, 16, 50])
for i, x in enumerate(cons, 5):
    for c, v in enumerate([x["model"], x["fabric"], x["foam"],
                           "35D oturma + 28D sırt"], 1):
        cell = ws.cell(i, c, v)
        cell.border = border
ws.freeze_panes = "A5"

# Donanım
ws = sheet("Donanım")
title(ws, "DONANIM ve AKSESUAR LİSTESİ",
      "1 adet / model  •  marka ve tedarikçi teyide tabi")
header(ws, 4, ["Model", "Parça", "Adet", "Birim"], [12, 36, 10, 10])
for i, x in enumerate(hardware, 5):
    for c, v in enumerate([x["model"], x["part"], x["qty"], x["unit"]], 1):
        cell = ws.cell(i, c, v)
        cell.border = border
    if i % 2 == 0:
        for c in range(1, 5):
            ws.cell(i, c).fill = alt_fill
ws.freeze_panes = "A5"

# Maliyet
ws = sheet("Maliyet")
title(ws, "ÖN MALİYET TABLOSU",
      "1 adet / model  •  TL  •  KDV hariç  •  fiyat varsayımları teyide tabi")
header(ws, 4, ["Model", "Kontrplak", "Kumaş", "Sünger", "Kenar bandı",
               "Ayak", "Sarf", "Mekanizma", "Ara toplam", "İşçilik",
               "Genel gider", "TOPLAM"],
       [10, 12, 12, 12, 12, 10, 10, 12, 13, 12, 12, 14])
keys = ("plywood", "fabric", "foam", "edge", "leg", "consumable",
        "mechanism", "subtotal", "labor", "overhead", "total")
r = 5
for cst in costs:
    ws.cell(r, 1, cst["model"])
    for j, k in enumerate(keys, 2):
        cell = ws.cell(r, j, round(cst[k], 2))
        cell.number_format = "#,##0"
    for j in range(1, 13):
        ws.cell(r, j).border = border
    ws.cell(r, 12).font = Font(bold=True)
    r += 1
totals = {k: sum(c[k] for c in costs) for k in keys}
ws.cell(r, 1, "TOPLAM").font = Font(bold=True)
for j, k in enumerate(keys, 2):
    cell = ws.cell(r, j, round(totals[k], 2))
    cell.number_format = "#,##0"
    cell.font = Font(bold=True)
    cell.fill = PatternFill("solid", fgColor="DDEBF7")
    cell.border = border
ws.cell(r, 1).fill = PatternFill("solid", fgColor="DDEBF7")
ws.cell(r, 1).border = border
r += 2
ws.cell(r, 1, "Fiyat varsayımları (TL)").font = Font(bold=True)
r += 1
assumptions = [
    ("Kayın kontrplak 18 mm", "%.0f / m²  (fire %d%%)" %
     (PRICES["plywood_m2"], round((FIRE - 1) * 100))),
    ("Kumaş", "%.0f / m²" % PRICES["fabric_m2"]),
    ("Sünger", "%.0f / kg" % PRICES["foam_kg"]),
    ("Kenar bandı", "%.0f / m" % PRICES["edge_m"]),
    ("Ayak", "%.0f / adet" % PRICES["leg"]),
    ("Sarf seti", "%.0f / model" % PRICES["consumable"]),
    ("Click-clack mekanizma", "%.0f / takım" % PRICES["mechanism"]),
    ("İşçilik", "%.0f / saat" % PRICES["labor_h"]),
]
for k, v in assumptions:
    ws.cell(r, 1, k)
    ws.cell(r, 2, v)
    r += 1
r += 1
ws.cell(r, 1, "İşçilik saatleri: K-01 6, Ç-01 8, T-01 4, U-01 7").font = sub_font
ws.freeze_panes = "A5"

# Nesting
ws = sheet("Nesting")
title(ws, "NESTING / LEVHA YERLEŞİMİ",
      "2100 × 2800 mm  •  kenar 15 mm  •  kerf 4 mm  •  döndürme serbest")
r = 4
for bi, b in enumerate(boards, 1):
    ws.cell(r, 1, "Levha %d" % bi).font = Font(bold=True, color="1F3864")
    ws.cell(r, 2, "Verim: %.1f%%" % util[bi - 1])
    r += 1
    header(ws, r, ["Model", "Parça", "X", "Y", "En", "Boy", "Döndü"], None)
    r += 1
    for p in b["parts"]:
        ew, eh = ((p["h"], p["w"]) if p["rot"] else (p["w"], p["h"]))
        for c, v in enumerate([p["model"], p["part"], p["x"], p["y"],
                               ew, eh, "E" if p["rot"] else "H"], 1):
            cell = ws.cell(r, c, v)
            cell.border = border
        r += 1
    r += 1
for i, w in enumerate([14, 26, 10, 10, 10, 10, 8], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A4"

# nesting görseli
try:
    img = XLImage(NEST_PNG)
    img.width = 900
    img.height = int(900 * img.height / float(img.width))
    ws.add_image(img, "I4")
except Exception as e:
    ws.cell(4, 9, "Nesting görseli eklenemedi: %s" % e)

# sayfa ayarları
for ws in wb.worksheets:
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_options.horizontalCentered = True

wb.save(OUT_XLSX)


# ------------------------------------------------------------- CSV ---

def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerows(rows)


write_csv(os.path.join(BASE, "bom.csv"),
          [["Model", "Kod", "Parça", "Ölçü", "Malzeme", "Adet", "Birim"]] +
          [[x["model"], x["code"], x["part"], x["size"], x["material"],
            x["qty"], x["unit"]] for x in bom])
write_csv(os.path.join(BASE, "cnc.csv"),
          [["Model", "Parça", "En", "Boy", "Adet", "Malzeme"]] +
          [[x["model"], x["part"], x["w"], x["h"], 1, x["material"]]
           for x in cnc])
write_csv(os.path.join(BASE, "kumas_sunger.csv"),
          [["Model", "Kumaş m²", "Sünger kg"]] +
          [[x["model"], x["fabric"], x["foam"]] for x in cons])
write_csv(os.path.join(BASE, "donanim.csv"),
          [["Model", "Parça", "Adet", "Birim"]] +
          [[x["model"], x["part"], x["qty"], x["unit"]] for x in hardware])
write_csv(os.path.join(BASE, "kenar_bandi.csv"),
          [["Model", "Kenar bandı m"]] +
          [[x["model"], x["meters"]] for x in edge])
write_csv(os.path.join(BASE, "maliyet.csv"),
          [["Model"] + [k for k in keys]] +
          [[c["model"]] + [round(c[k], 2) for k in keys] for c in costs] +
          [["TOPLAM"] + [round(totals[k], 2) for k in keys]])
write_csv(os.path.join(BASE, "nesting.csv"),
          [["Levha", "Model", "Parça", "X", "Y", "En", "Boy", "Döndü"]] +
          [[bi, p["model"], p["part"], p["x"], p["y"],
            (p["h"] if p["rot"] else p["w"]),
            (p["w"] if p["rot"] else p["h"]),
            "E" if p["rot"] else "H"]
           for bi, b in enumerate(boards, 1) for p in b["parts"]])

print("OK", OUT_XLSX)
print("Levha:", len(boards), "| verim:", [round(u, 1) for u in util])
print("Kumaş:", round(sum(x["fabric"] for x in cons), 2),
      "m² | Sünger:", round(sum(x["foam"] for x in cons), 2), "kg")
print("Ön maliyet:", round(totals["total"]), "TL (%d model, KDV hariç)" % len(MODELS))
