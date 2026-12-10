"""K-01 koltuk: yuvarlatılmış yastık, 12 mm kumaş kabuğu ve sünger çekirdeği ile 3D model."""

import os
import shutil
import signal
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_parts import LAYERS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "03_koltuk_3d.dwg")
ACC = ("/Applications/Autodesk/AutoCAD 2024/AutoCAD 2024.app/Contents/Helpers/"
       "AcCoreConsole.app/Contents/MacOS/AcCoreConsole")
TEMPLATE = ("/Users/goktugcici/Library/Application Support/Autodesk/AutoCAD 2024/"
            "R24.3/local/@en@/Template/Generic 24in x 36in Title Block.dwg")


def lisp_source():
    lines = [
        '(setvar "CMDECHO" 0)',
        '(setvar "OSMODE" 0)',
        '(setvar "3DOSMODE" 0)',
        '(setvar "INSUNITS" 4)',
        '(setvar "MEASUREMENT" 1)',
        '(setvar "LUNITS" 2)',
        '(setvar "LUPREC" 2)',
        '(command "_.UCS" "_W")',
        '(setvar "TILEMODE" 1)',
        '(command "_.ERASE" "_ALL" "")',
        '(defun mk-layer (n c lw)',
        '  (if (not (tblsearch "LAYER" n))',
        '    (entmake (list (cons 0 "LAYER") (cons 100 "AcDbSymbolTableRecord")',
        '      (cons 100 "AcDbLayerTableRecord") (cons 2 n) (cons 70 0)',
        '      (cons 62 c) (cons 6 "Continuous") (cons 370 lw)))))',
    ]
    for name, (color, lw) in LAYERS.items():
        lines.append('(mk-layer "%s" %d %d)' % (name, color, lw))
    lines += [
        '(mk-layer "3D-PROFIL" 9 9)',
        '(defun setlay (e l / d)',
        '  (setq d (entget e))',
        '  (setq d (subst (cons 8 l) (assoc 8 d) d))',
        '  (entmod d) e)',
        '(defun box (x1 y1 z1 x2 y2 z2 lay / )',
        '  (setvar "CLAYER" lay)',
        '  (command "_.BOX" (list x1 y1 z1) (list x2 y2 z2))',
        '  (entlast))',
        '(defun prof (cx cy w d z f / )',
        '  (setvar "CLAYER" "3D-PROFIL")',
        '  (setvar "ELEVATION" z)',
        '  (command "_.RECTANG" "_F" f',
        '    (list (- cx (/ w 2.0)) (- cy (/ d 2.0)))',
        '    (list (+ cx (/ w 2.0)) (+ cy (/ d 2.0))))',
        '  (entlast))',
        '(defun loft3 (p1 p2 p3 / ss)',
        '  (setq ss (ssadd))',
        '  (ssadd p1 ss) (ssadd p2 ss) (ssadd p3 ss)',
        '  (command "_.LOFT" ss "" "")',
        '  (entlast))',
        '(defun subtract (a b)',
        '  (command "_.SUBTRACT" a "" b "") (princ))',
        # yuvarlatılmış dış kabuk + iç boşluk + sünger çekirdeği
        '(defun cushion (cx cy z w d h th layS layF / f f2 f3',
        '   p1 p2 p3 q1 q2 q3 s1 s2 s3 outer inner foam)',
        '  (setq f (max 12.0 (* (min w d) 0.10)))',
        '  (setq f2 (+ f 5.0))',
        '  (setq f3 (max 10.0 (- f 12.0)))',
        '  (setq p1 (prof cx cy w d z f))',
        '  (setq p2 (prof cx cy (+ w 10.0) (+ d 10.0) (+ z (/ h 2.0)) f2))',
        '  (setq p3 (prof cx cy (- w 13.0) (- d 15.0) (+ z h) f3))',
        '  (setq outer (loft3 p1 p2 p3))',
        '  (setlay outer layS)',
        '  (setq q1 (prof cx cy (- w (* 2.0 th)) (- d (* 2.0 th))',
        '              (+ z th) (max 10.0 (- f th))))',
        '  (setq q2 (prof cx cy (- (+ w 10.0) (* 2.0 th))',
        '              (- (+ d 10.0) (* 2.0 th)) (+ z (/ h 2.0))',
        '              (max 10.0 (- f2 th))))',
        '  (setq q3 (prof cx cy (- (- w 13.0) (* 2.0 th))',
        '              (- (- d 15.0) (* 2.0 th)) (- (+ z h) th)',
        '              (max 8.0 (- f3 th))))',
        '  (setq inner (loft3 q1 q2 q3))',
        '  (subtract outer inner)',
        '  (setq s1 (prof cx cy (- w (+ (* 2.0 th) 4.0))',
        '              (- d (+ (* 2.0 th) 4.0)) (+ z th 2.0)',
        '              (max 8.0 (- f th 2.0))))',
        '  (setq s2 (prof cx cy (- (+ w 10.0) (+ (* 2.0 th) 4.0))',
        '              (- (+ d 10.0) (+ (* 2.0 th) 4.0))',
        '              (+ z (/ h 2.0)) (max 8.0 (- f2 th 2.0))))',
        '  (setq s3 (prof cx cy (- (- w 13.0) (+ (* 2.0 th) 4.0))',
        '              (- (- d 15.0) (+ (* 2.0 th) 4.0))',
        '              (- (+ z h) th 2.0) (max 6.0 (- f3 th 2.0))))',
        '  (setq foam (loft3 s1 s2 s3))',
        '  (setlay foam layF)',
        '  (list outer foam))',
    ]

    # taban karkası, sırt paneli, kollar, ayaklar (dikdörtgen)
    boxes = [
        (0, 0, 100, 2200, 900, 270, "3D-KARKAS"),
        (0, 700, 270, 2200, 900, 850, "3D-DOSEME"),
        (0, 0, 270, 180, 900, 620, "3D-DOSEME"),
        (2020, 0, 270, 2200, 900, 620, "3D-DOSEME"),
        (80, 80, 0, 160, 160, 100, "3D-AYAK"),
        (2040, 80, 0, 2120, 160, 100, "3D-AYAK"),
        (80, 740, 0, 160, 820, 100, "3D-AYAK"),
        (2040, 740, 0, 2120, 820, 100, "3D-AYAK"),
    ]
    for x1, y1, z1, x2, y2, z2, layer in boxes:
        lines.append('(box %.1f %.1f %.1f %.1f %.1f %.1f "%s")'
                     % (x1, y1, z1, x2, y2, z2, layer))

    # yuvarlatılmış oturma ve sırt yastıkları
    W_INNER = 2200 - 2 * 180
    CW = W_INNER / 3.0
    for i in range(3):
        cx = 180 + CW * (i + 0.5)
        lines.append('(cushion %.1f 370 270 %.1f 660 150 12 "3D-DOSEME" "3D-SUNGER")'
                     % (cx, CW))
        lines.append('(cushion %.1f 620 450 %.1f 160 330 10 "3D-DOSEME" "3D-SUNGER")'
                     % (cx, CW))

    # kesit detayı: bir oturma yastığı, ön yarısı kesilmiş
    lines += [
        '(setq kp (cushion 2900 370 0 613 660 150 12 "3D-DOSEME" "3D-SUNGER"))',
        '(setq kshell (car kp))',
        '(setq kfoam (cadr kp))',
        '(setq cut1 (box 2520 370 -60 3280 1080 260 "3D-PROFIL"))',
        '(subtract kshell cut1)',
        '(setq cut2 (box 2520 370 -60 3280 1080 260 "3D-PROFIL"))',
        '(subtract kfoam cut2)',
        '(setvar "CLAYER" "YAZI")',
        '(command "_.TEXT" (list 2520 -180 0) 70 0 "KESIT: 12 mm kumas / sunger")',
        '(command "_.UCS" "_W")',
        '(command "_.VPOINT" "1,-1,1")',
        '(vl-catch-all-apply \'(lambda () (command "_.VSCURRENT" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "SHADEMODE" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "TARGET" (list 1600.0 450.0 425.0))))',
        '(vl-catch-all-apply \'(lambda () (setvar "VIEWSIZE" 3800.0)))',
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
    return "\n".join(lines) + "\n"


tmp = tempfile.mkdtemp(prefix="koltuk3d_")
base = os.path.join(tmp, "base.dwg")
shutil.copy(TEMPLATE, base)
lisp = os.path.join(tmp, "model.lsp")
with open(lisp, "w", encoding="utf-8") as f:
    f.write(lisp_source())
if os.path.exists(OUT):
    os.remove(OUT)
scr = os.path.join(tmp, "model.scr")
with open(scr, "w", encoding="ascii") as f:
    f.write('(setvar "FILEDIA" 0)\n')
    f.write('(setvar "SECURELOAD" 0)\n')
    f.write('(load "%s")\n' % lisp.replace("\\", "/"))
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
    open("/tmp/koltuk3d.log", "w").write(out or "")
    raise RuntimeError("AcCoreConsole zaman aşımı; log /tmp/koltuk3d.log")

if not os.path.exists(OUT) or os.path.getsize(OUT) < 2000:
    open("/tmp/koltuk3d.log", "w").write(out or "")
    raise RuntimeError("3D DWG üretilemedi; log /tmp/koltuk3d.log")

with open(OUT, "rb") as f:
    head = f.read(6)
print("OK", OUT, os.path.getsize(OUT), head.decode("ascii", "replace"))
shutil.rmtree(tmp, ignore_errors=True)
