"""Mobilya paftalarını AcCoreConsole ile DWG'ye çevirir."""

import os
import shutil
import signal
import subprocess
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACC = ("/Applications/Autodesk/AutoCAD 2024/AutoCAD 2024.app/Contents/Helpers/"
       "AcCoreConsole.app/Contents/MacOS/AcCoreConsole")
TEMPLATE = ("/Users/goktugcici/Library/Application Support/Autodesk/AutoCAD 2024/"
            "R24.3/local/@en@/Template/Generic 24in x 36in Title Block.dwg")
SHEETS = [
    ("01_koltuk_katalogu.dxf", "01_koltuk_katalogu.dwg", 10),
    ("02_malzeme_aksesuar.dxf", "02_malzeme_aksesuar.dwg", 10),
    ("04_parca_bom.dxf", "04_parca_bom.dwg", 10),
    ("05_cek_yat_mekanizmasi.dxf", "05_cek_yat_mekanizmasi.dwg", 10),
    ("09_yeni_modeller_katalog.dxf", "09_yeni_modeller_katalog.dwg", 10),
]


def convert(dxf_name, dwg_name, scale):
    tmp = tempfile.mkdtemp(prefix="mob_dwg_")
    base = os.path.join(tmp, "base.dwg")
    shutil.copy(TEMPLATE, base)
    dxf = os.path.join(BASE, dxf_name)
    dwg = os.path.join(BASE, dwg_name)
    if os.path.exists(dwg):
        os.remove(dwg)
    scr = os.path.join(tmp, "convert.scr")
    with open(scr, "w", encoding="ascii") as f:
        f.write('(setvar "FILEDIA" 0)\n(setvar "CMDDIA" 0)\n')
        f.write('(command "_.ERASE" "_ALL" "")\n')
        f.write('(command "_.DXFIN" "%s")\n' % dxf.replace("\\", "/"))
        f.write('(setvar "INSUNITS" 4)\n')
        f.write('(setvar "MEASUREMENT" 1)\n')
        f.write('(setvar "LUNITS" 2)\n')
        f.write('(setvar "LUPREC" 2)\n')
        f.write('(setvar "LTSCALE" %.1f)\n' % scale)
        # DWG açıldığında pafta görünsün diye görünümü kaydet
        f.write('(command "_.UCS" "_W")\n')
        f.write('(command "_.PLAN" "_W")\n')
        f.write('(command "_.ZOOM" "_E")\n')
        f.write('(command "_.ZOOM" "0.9x")\n')
        f.write('(command "_.REGEN")\n')
        f.write('(command "_.SAVEAS" "2018" "%s")\n' % dwg.replace("\\", "/"))
        f.write('(command "_.QUIT" "_Y")\n')
    p = subprocess.Popen([ACC, "/i", base, "/s", scr],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        raise RuntimeError("AcCoreConsole zaman aşımı: %s" % dwg_name)
    if not os.path.exists(dwg) or os.path.getsize(dwg) < 2000:
        raise RuntimeError("DWG üretilemedi: %s" % dwg_name)
    with open(dwg, "rb") as f:
        head = f.read(6)
    print("OK", dwg_name, os.path.getsize(dwg), head.decode("ascii", "replace"))
    shutil.rmtree(tmp, ignore_errors=True)


for a, b, s in SHEETS:
    convert(a, b, s)
print("Bitti.")
