"""Ön maliyet paketinden fiyat teklifi üretir (XLSX)."""

import csv
import os

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from furniture_models import MODELS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COST_CSV = os.path.join(BASE, "maliyet.csv")
OUT = os.path.join(BASE, "Mobilya_Teklif.xlsx")

DATE = "10.12.2026"
QUOTE_NO = "MOB-2026-001"
VALID_DAYS = 15
MARGIN = 0.35          # satış fiyatı = maliyet × (1 + marj)
KDV = 0.20
QTY = {"K-01": 1, "Ç-01": 1, "T-01": 1, "U-01": 1,
       "B-01": 1, "P-01": 1, "L-01": 1}

with open(COST_CSV, encoding="utf-8-sig") as f:
    cost_rows = list(csv.DictReader(f, delimiter=";"))
COST = {r["Model"]: r for r in cost_rows}
TOTAL_COST = float(COST["TOPLAM"]["total"])

wb = openpyxl.Workbook()
thin = Side(style="thin", color="B0B0B0")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
head_fill = PatternFill("solid", fgColor="1F3864")
head_font = Font(color="FFFFFF", bold=True, size=10)
title_font = Font(bold=True, size=18, color="1F3864")
sub_font = Font(size=10, color="555555")
bold = Font(bold=True)
money = "#,##0.00"


def sheet(name):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    return ws


def styled_row(ws, row, values, widths=None, fill=head_fill,
               font=head_font, fmt=None):
    for c, v in enumerate(values, 1):
        cell = ws.cell(row=row, column=c, value=v)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center",
                                   wrap_text=True)
        cell.border = border
        if fmt and isinstance(v, (int, float)):
            cell.number_format = fmt
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w


# ------------------------------------------------------------- Teklif ---

ws = wb.active
ws.title = "Teklif"
ws.sheet_view.showGridLines = False
widths = [6, 10, 44, 8, 16, 8, 16, 18]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

ws["A1"] = "MOBİLYA FABRİKASI"
ws["A1"].font = Font(bold=True, size=12, color="555555")
ws["A3"] = "FİYAT TEKLİFİ"
ws["A3"].font = title_font
ws["A4"] = "Koltuk / çekyat ailesi — ön teklif"
ws["A4"].font = sub_font
ws["A5"] = "Teklif No: %s       Tarih: %s       Geçerlilik: %d gün" % (
    QUOTE_NO, DATE, VALID_DAYS)
ws["A5"].font = sub_font

ws["A7"] = "Sayın / Firma:"
ws["A7"].font = bold
ws["A8"] = "İlgili kişi:"
ws["A8"].font = bold
ws["A9"] = "Adres:"
ws["A9"].font = bold

hdr = 11
styled_row(ws, hdr, ["No", "Model", "Açıklama", "Adet",
                     "Birim Maliyet (TL)", "Kâr %", "Birim Fiyat (TL)",
                     "Toplam (TL)"], widths)

r = hdr + 1
subtotal = 0.0
for i, m in enumerate(MODELS, 1):
    code = m["code"]
    unit_cost = float(COST[code]["total"])
    qty = QTY[code]
    unit_price = unit_cost * (1 + MARGIN)
    line_total = unit_price * qty
    subtotal += line_total
    desc = "%s  •  %d×%d×%d mm" % (m["name"], m["W"], m["D"], m["H"])
    if m.get("mechanism"):
        desc += "  •  click-clack"
    vals = [i, code, desc, qty, unit_cost, MARGIN * 100, unit_price, line_total]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(r, c, v)
        cell.border = border
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        if c in (5, 7, 8):
            cell.number_format = money
    ws.row_dimensions[r].height = 30
    r += 1

kdv = subtotal * KDV
grand = subtotal + kdv

r += 1
ws.cell(r, 7, "Ara toplam").font = bold
cell = ws.cell(r, 8, subtotal)
cell.font = bold
cell.number_format = money
cell.border = border
r += 1
ws.cell(r, 7, "KDV %%%d" % round(KDV * 100)).font = bold
cell = ws.cell(r, 8, kdv)
cell.font = bold
cell.number_format = money
cell.border = border
r += 1
ws.cell(r, 7, "GENEL TOPLAM").font = Font(bold=True, size=12)
cell = ws.cell(r, 8, grand)
cell.font = Font(bold=True, size=12)
cell.number_format = money
cell.fill = PatternFill("solid", fgColor="DDEBF7")
cell.border = border

r += 2
ws.cell(r, 1, "Notlar ve koşullar").font = bold
r += 1
notes = [
    "Birim fiyatlar KDV hariçtir; KDV %20 olarak ayrıca eklenmiştir.",
    "Fiyatlar ön maliyet varsayımlarına dayanır (kontrplak 700 TL/m², "
    "kumaş 450 TL/m², sünger 600 TL/kg, işçilik 450 TL/saat).",
    "Kâr marjı %d olarak uygulanmıştır; sipariş adedine göre güncellenebilir."
    % round(MARGIN * 100),
    "Teslim süresi: sipariş onayından itibaren 4–6 hafta.",
    "Ödeme: %50 sipariş avansı, %50 teslimde.",
    "Fiyatlar fabrika teslimidir; nakliye ve montaj hariçtir.",
    "Teklif %d gün geçerlidir." % VALID_DAYS,
]
for line in notes:
    ws.cell(r, 1, "• " + line).font = sub_font
    r += 1

ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=8)
ws.cell(r + 1, 1,
        "Bu teklif ön üretim paketine göre hazırlanmıştır; kesin sipariş "
        "öncesi tedarikçi fiyatları, kumaş ve mekanizma teyidi gerekir."
        ).font = Font(italic=True, size=9, color="AA0000")

# ------------------------------------------------------- Maliyet Özeti ---

ws = sheet("Maliyet Özeti")
ws.sheet_view.showGridLines = False
ws["A1"] = "MALİYET ÖZETİ"
ws["A1"].font = Font(bold=True, size=16, color="1F3864")
ws["A2"] = "1 adet / model  •  TL  •  KDV hariç  •  %s" % DATE
ws["A2"].font = sub_font
keys = ["plywood", "fabric", "foam", "edge", "leg", "consumable",
        "mechanism", "subtotal", "labor", "overhead", "total"]
headers = ["Model", "Kontrplak", "Kumaş", "Sünger", "Kenar bandı", "Ayak",
           "Sarf", "Mekanizma", "Ara toplam", "İşçilik", "Genel gider",
           "TOPLAM"]
styled_row(ws, 4, headers,
           [10, 12, 12, 12, 12, 10, 10, 12, 13, 12, 12, 14])
r = 5
for cr in cost_rows:
    ws.cell(r, 1, cr["Model"])
    for j, k in enumerate(keys, 2):
        cell = ws.cell(r, j, round(float(cr[k]), 2))
        cell.number_format = money
    for j in range(1, 13):
        ws.cell(r, j).border = border
    ws.cell(r, 12).font = bold
    r += 1
r += 1
ws.cell(r, 1, "Kâr marjı: %%%.0f  •  KDV: %%%.0f  •  Genel toplam: %.2f TL"
        % (MARGIN * 100, KDV * 100, grand)).font = sub_font

for s in wb.worksheets:
    s.sheet_properties.pageSetUpPr.fitToPage = True
    s.page_setup.orientation = "landscape"
    s.page_setup.fitToWidth = 1
    s.page_setup.fitToHeight = 0
    s.print_options.horizontalCentered = True

wb.save(OUT)
print("OK", OUT)
print("Maliyet: %.2f TL | Satış (marj %.0f%%): %.2f TL | KDV: %.2f | Genel: %.2f"
      % (TOTAL_COST, MARGIN * 100, subtotal, kdv, grand))
