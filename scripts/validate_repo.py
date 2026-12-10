"""Repo içindeki DXF/DWG ve temel çıktıları doğrular (CI için).

DWG'ler AutoCAD olmadan ayrıştırılamaz; yalnızca varlık ve boyut kontrolü
yapılır. DXF'ler ezdxf ile açılıp nesne sayısı kontrol edilir.
"""

import glob
import os
import sys

import ezdxf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = [
    "README.md",
    "Mobilya_Uretim_Paketi.xlsx",
    "Mobilya_Teklif.xlsx",
    "bom.csv",
    "cnc.csv",
    "maliyet.csv",
]
problems = []

for name in REQUIRED:
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        problems.append("eksik dosya: %s" % name)

dxf_files = sorted(glob.glob(os.path.join(ROOT, "*.dxf")))
if not dxf_files:
    problems.append("hiç DXF bulunamadı")

for path in dxf_files:
    name = os.path.basename(path)
    try:
        doc = ezdxf.readfile(path)
        msp = doc.modelspace()
        count = len(msp)
        types = {}
        for e in msp:
            types[e.dxftype()] = types.get(e.dxftype(), 0) + 1
        print("DXF %-40s %4d nesne  %s" % (name, count, types))
        if count == 0:
            problems.append("%s: model uzayı boş" % name)
        if types.get("LINE", 0) + types.get("LWPOLYLINE", 0) == 0:
            problems.append("%s: çizgi/polyline yok" % name)
    except Exception as exc:
        problems.append("%s: okunamadı (%s)" % (name, exc))

dwg_files = sorted(glob.glob(os.path.join(ROOT, "*.dwg")))
if not dwg_files:
    problems.append("hiç DWG bulunamadı")

for path in dwg_files:
    name = os.path.basename(path)
    size = os.path.getsize(path)
    print("DWG %-40s %8d bayt" % (name, size))
    if size < 2000:
        problems.append("%s: dosya çok küçük" % name)

print("")
if problems:
    print("HATALAR:")
    for p in problems:
        print(" -", p)
    sys.exit(1)

print("Doğrulama tamam: %d DXF, %d DWG, %d zorunlu dosya."
      % (len(dxf_files), len(dwg_files), len(REQUIRED)))
