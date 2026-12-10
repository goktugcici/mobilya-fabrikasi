"""Ç-01 click-clack mekanizmasının 3D solid link/pin modeli (kapalı + açık)."""

import os
import shutil
import signal
import subprocess
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "06_mekanizma_3d.dwg")
ACC = ("/Applications/Autodesk/AutoCAD 2024/AutoCAD 2024.app/Contents/Helpers/"
       "AcCoreConsole.app/Contents/MacOS/AcCoreConsole")
TEMPLATE = ("/Users/goktugcici/Library/Application Support/Autodesk/AutoCAD 2024/"
            "R24.3/local/@en@/Template/Generic 24in x 36in Title Block.dwg")

LAYERS = [
    ("MEK-SABIT", 8, 30),
    ("MEK-LINK", 1, 30),
    ("MEK-PIM", 4, 30),
    ("MEK-YAZI", 7, 18),
]


def lisp():
    L = [
        '(setvar "CMDECHO" 0)',
        '(setvar "OSMODE" 0)',
        '(setvar "3DOSMODE" 0)',
        '(setvar "INSUNITS" 4)',
        '(setvar "MEASUREMENT" 1)',
        '(setvar "LUNITS" 2)',
        '(setvar "LUPREC" 2)',
        '(setvar "TILEMODE" 1)',
        '(command "_.UCS" "_W")',
        '(command "_.ERASE" "_ALL" "")',
        '(defun mk-layer (n c lw)',
        '  (if (not (tblsearch "LAYER" n))',
        '    (entmake (list (cons 0 "LAYER") (cons 100 "AcDbSymbolTableRecord")',
        '      (cons 100 "AcDbLayerTableRecord") (cons 2 n) (cons 70 0)',
        '      (cons 62 c) (cons 6 "Continuous") (cons 370 lw)))))',
    ]
    for name, color, lw in LAYERS:
        L.append('(mk-layer "%s" %d %d)' % (name, color, lw))
    L += [
        '(defun bar (x0 y1 z1 y2 z2 w th lay / dy dz L p)',
        '  (setq dy (- y2 y1) dz (- z2 z1))',
        '  (setq L (sqrt (+ (* dy dy) (* dz dz))))',
        '  (command "_.UCS" "_3" (list x0 y1 z1) (list x0 y2 z2)',
        '    (list x0 (+ y1 (- (/ dz L))) (+ z1 (/ dy L))))',
        '  (setvar "CLAYER" lay)',
        '  (command "_.RECTANG" (list 0 (- (/ w 2.0))) (list L (/ w 2.0)))',
        '  (command "_.EXTRUDE" (entlast) "" th)',
        '  (setq p (entlast))',
        '  (command "_.UCS" "_W")',
        '  p)',
        '(defun pin (x0 y z length r lay)',
        '  (command "_.UCS" "_3" (list x0 y z) (list x0 (+ y 1) z)',
        '    (list x0 y (+ z 1)))',
        '  (setvar "CLAYER" lay)',
        '  (command "_.CYLINDER" (list 0 0 0) r length)',
        '  (setq p (entlast))',
        '  (command "_.UCS" "_W")',
        '  p)',
        '(defun both-at (x0 y1 z1 y2 z2 w th lay)',
        '  (bar x0 y1 z1 y2 z2 w th lay)',
        '  (bar (+ x0 1850) y1 z1 y2 z2 w th lay))',
        '(defun pins (pts x0 x1)',
        '  (foreach p pts',
        '    (pin x0 (car p) (cadr p) (- x1 x0) 8 "MEK-PIM")))',
    ]

    # KAPALI
    L += [
        '(both-at 0 50 100 900 100 30 25 "MEK-SABIT")',
        '(both-at 0 100 420 650 420 42 25 "MEK-LINK")',
        '(both-at 0 650 420 650 850 52 25 "MEK-LINK")',
        '(both-at 0 100 100 100 420 26 25 "MEK-LINK")',
        '(both-at 0 800 100 600 420 26 25 "MEK-LINK")',
        '(both-at 0 600 420 650 420 24 25 "MEK-LINK")',
        '(pins (list (list 100 100) (list 100 420) (list 600 420)',
        '             (list 650 420) (list 650 850) (list 800 100)) 0 1900)',
    ]
    # AÇIK
    L += [
        '(both-at 3000 50 100 900 100 30 25 "MEK-SABIT")',
        '(both-at 3000 0 420 650 420 42 25 "MEK-LINK")',
        '(both-at 3000 650 420 1500 420 52 25 "MEK-LINK")',
        '(both-at 3000 650 480 1500 480 40 25 "MEK-LINK")',
        '(both-at 3000 100 100 100 420 26 25 "MEK-LINK")',
        '(both-at 3000 800 100 700 420 26 25 "MEK-LINK")',
        '(both-at 3000 700 420 650 420 24 25 "MEK-LINK")',
        '(pins (list (list 100 100) (list 100 420) (list 650 420)',
        '             (list 700 420) (list 800 100) (list 1500 420)) 3000 4900)',
    ]
    L += [
        '(setvar "CLAYER" "MEK-YAZI")',
        '(command "_.TEXT" (list 0 -220 0) 90 0 "KAPALI")',
        '(command "_.TEXT" (list 3000 -220 0) 90 0 "ACIK")',
        '(command "_.UCS" "_W")',
        '(command "_.VPOINT" "1,-1,1")',
        '(vl-catch-all-apply \'(lambda () (command "_.VSCURRENT" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "SHADEMODE" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "TARGET" (list 2450.0 450.0 425.0))))',
        '(vl-catch-all-apply \'(lambda () (setvar "VIEWSIZE" 6200.0)))',
        '(setvar "ISOLINES" 4)',
        '(setvar "DISPSILH" 1)',
        '(setvar "FACETRES" 10)',
        '(setvar "GRIDMODE" 0)',
        '(setvar "UCSICON" 0)',
        '(command "_.REGEN")',
        '(command "_.ZOOM" "_E")',
        '(command "_.ZOOM" "0.9x")',
        '(princ)',
    ]
    return "\n".join(L) + "\n"


tmp = tempfile.mkdtemp(prefix="mek3d_")
base = os.path.join(tmp, "base.dwg")
shutil.copy(TEMPLATE, base)
lisp_path = os.path.join(tmp, "mek.lsp")
with open(lisp_path, "w", encoding="utf-8") as f:
    f.write(lisp())
if os.path.exists(OUT):
    os.remove(OUT)
scr = os.path.join(tmp, "mek.scr")
with open(scr, "w", encoding="ascii") as f:
    f.write('(setvar "FILEDIA" 0)\n')
    f.write('(setvar "SECURELOAD" 0)\n')
    f.write('(load "%s")\n' % lisp_path.replace("\\", "/"))
    f.write('(command "_.SAVEAS" "2018" "%s")\n' % OUT.replace("\\", "/"))
    f.write('(command "_.QUIT" "_Y")\n')

p = subprocess.Popen([ACC, "/i", base, "/s", scr],
                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, text=True, start_new_session=True)
try:
    out, _ = p.communicate(timeout=180)
except subprocess.TimeoutExpired:
    os.killpg(p.pid, signal.SIGKILL)
    out, _ = p.communicate()
    open("/tmp/mek3d.log", "w").write(out or "")
    raise RuntimeError("3D mekanizma zaman aşımı; /tmp/mek3d.log")

open("/tmp/mek3d.log", "w").write(out or "")
if not os.path.exists(OUT) or os.path.getsize(OUT) < 2000:
    open("/tmp/mek3d.log", "w").write(out or "")
    raise RuntimeError("3D mekanizma üretilemedi; /tmp/mek3d.log")
print("OK", OUT, os.path.getsize(OUT))
shutil.rmtree(tmp, ignore_errors=True)
