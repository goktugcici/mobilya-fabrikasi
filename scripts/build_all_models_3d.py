"""Dört koltuk modelinin 3D solid seti: K-01, Ç-01 (kapalı+açık), T-01, U-01."""

import os
import shutil
import signal
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_models import MODELS, dims

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "07_tum_modeller_3d.dwg")
ACC = ("/Applications/Autodesk/AutoCAD 2024/AutoCAD 2024.app/Contents/Helpers/"
       "AcCoreConsole.app/Contents/MacOS/AcCoreConsole")
TEMPLATE = ("/Users/goktugcici/Library/Application Support/Autodesk/AutoCAD 2024/"
            "R24.3/local/@en@/Template/Generic 24in x 36in Title Block.dwg")

LAYERS = {
    "3D-KARKAS": (8, 35),
    "3D-DOSEME": (1, 35),
    "3D-SUNGER": (2, 35),
    "3D-AYAK": (32, 35),
    "3D-PROFIL": (9, 9),
    "YAZI": (7, 18),
}

LEG_H = 100.0
BASE_H = 170.0
SEAT_H = 150.0
ARM_H = 620.0
BACK_CUSHION_H = 330.0
BACK_CUSHION_D = 160.0
SEAT_Z = LEG_H + BASE_H

POSITIONS = {"K-01": 0.0, "Ç-01": 3000.0, "T-01": 5700.0, "U-01": 7300.0}
OPEN_Y = -2300.0


def lisp_head():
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
    return lines


def model_boxes(m, x0):
    """Karkas, sırt paneli, kollar ve ayaklar."""
    W, D, H = m["W"], m["D"], m["H"]
    aw, back = m["arm_w"], m["back"]
    boxes = [
        (x0, 0, LEG_H, x0 + W, D, LEG_H + BASE_H, "3D-KARKAS"),
        (x0, D - back, LEG_H + BASE_H, x0 + W, D, H, "3D-DOSEME"),
        (x0, 0, LEG_H + BASE_H, x0 + aw, D, ARM_H, "3D-DOSEME"),
        (x0 + W - aw, 0, LEG_H + BASE_H, x0 + W, D, ARM_H, "3D-DOSEME"),
        (x0 + 80, 80, 0, x0 + 160, 160, LEG_H, "3D-AYAK"),
        (x0 + W - 160, 80, 0, x0 + W - 80, 160, LEG_H, "3D-AYAK"),
        (x0 + 80, D - 160, 0, x0 + 160, D - 80, LEG_H, "3D-AYAK"),
        (x0 + W - 160, D - 160, 0, x0 + W - 80, D - 80, LEG_H, "3D-AYAK"),
    ]
    return ["(box %.1f %.1f %.1f %.1f %.1f %.1f \"%s\")"
            % (x1, y1, z1, x2, y2, z2, lay)
            for x1, y1, z1, x2, y2, z2, lay in boxes]


def model_cushions(m, x0):
    d = dims(m)
    cw = d["cw"]
    seat_d = d["seat_d"]
    seat_cy = 40.0 + seat_d / 2.0
    back_cy = m["D"] - m["back"] - 80.0
    back_z = SEAT_Z + SEAT_H + 30.0
    lines = []
    for i in range(m["cushions"]):
        cx = x0 + m["arm_w"] + cw * (i + 0.5)
        lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 12 '
                     '"3D-DOSEME" "3D-SUNGER")'
                     % (cx, seat_cy, SEAT_Z, cw, seat_d, SEAT_H))
        lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 10 '
                     '"3D-DOSEME" "3D-SUNGER")'
                     % (cx, back_cy, back_z, cw, BACK_CUSHION_D,
                        BACK_CUSHION_H))
    return lines


def label(x, y, text, height=140, rot=0):
    return ('(setvar "CLAYER" "YAZI")\n'
            '(command "_.TEXT" (list %.1f %.1f 0) %d %d "%s")'
            % (x, y, height, rot, text))


def label_mc(cx, cy, z, text, height=130):
    return ('(setvar "CLAYER" "YAZI")\n'
            '(command "_.TEXT" "_J" "_MC" (list %.1f %.1f %.1f) %d 0 "%s")'
            % (cx, cy, z, height, text))


def lisp_body():
    lines = []
    # üst sıra: dört model kapalı
    for m in MODELS:
        if m["code"] not in POSITIONS:
            continue
        x0 = POSITIONS[m["code"]]
        lines += model_boxes(m, x0)
        lines += model_cushions(m, x0)

    # alt sıra: Ç-01 açık (yatak 2000 x 1500)
    cx0 = POSITIONS["Ç-01"]
    W = 2000.0
    Y0 = OPEN_Y
    Y1 = OPEN_Y + 1500.0
    lines += [
        '(box %.1f %.1f %.1f %.1f %.1f %.1f "3D-KARKAS")'
        % (cx0, Y0, SEAT_Z, cx0 + W, Y1, SEAT_Z + SEAT_H),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (cx0 + 80, Y0 + 80, cx0 + 160, Y0 + 160, SEAT_Z),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (cx0 + W - 160, Y0 + 80, cx0 + W - 80, Y0 + 160, SEAT_Z),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (cx0 + 80, Y1 - 160, cx0 + 160, Y1 - 80, SEAT_Z),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (cx0 + W - 160, Y1 - 160, cx0 + W - 80, Y1 - 80, SEAT_Z),
    ]
    bed_w = W / 2.0 - 10.0
    bed_d = 1460.0
    bed_cy = Y0 + 10.0 + bed_d / 2.0
    for i in range(2):
        bcx = cx0 + W / 4.0 + i * W / 2.0
        lines.append('(cushion %.1f %.1f %.1f %.1f %.1f 120 12 '
                     '"3D-DOSEME" "3D-SUNGER")'
                     % (bcx, bed_cy, SEAT_Z + SEAT_H, bed_w, bed_d))
    lines.append(label_mc(cx0 + W / 2.0, OPEN_Y + 750.0, 950,
                          "C-01 ACIK", 150))

    # sol-üst açıklama bloğu (zemine yatık, izometrik görünümde doğal eğik)
    legend = [
        ("MODELLER", 200),
        ("K-01   3'LU KOLTUK   2200x900x850", 140),
        ("C-01   CEKYAT KAPALI 2000x950x850", 140),
        ("C-01   CEKYAT ACIK   2000x1500 yatak", 140),
        ("T-01   TEKLI KOLTUK   900x850x850", 140),
        ("U-01   UZUN KOLTUK   2600x950x850", 140),
    ]
    ly = 700.0
    for text, h in legend:
        lines.append(label(-4800.0, ly, text, h))
        ly -= (h + 130.0)

    lines += [
        '(command "_.UCS" "_W")',
        '(command "_.VPOINT" "1,-1,1")',
        '(vl-catch-all-apply \'(lambda () (command "_.VSCURRENT" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "SHADEMODE" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "TARGET" (list 4950.0 -600.0 420.0))))',
        '(vl-catch-all-apply \'(lambda () (setvar "VIEWSIZE" 13500.0)))',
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
    return lines


def lisp_source():
    return "\n".join(lisp_head() + lisp_body()) + "\n"


tmp = tempfile.mkdtemp(prefix="tum3d_")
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
    out, _ = p.communicate(timeout=420)
except subprocess.TimeoutExpired:
    os.killpg(p.pid, signal.SIGKILL)
    out, _ = p.communicate()
    open("/tmp/tum3d.log", "w").write(out or "")
    raise RuntimeError("AcCoreConsole zaman aşımı; log /tmp/tum3d.log")

open("/tmp/tum3d.log", "w").write(out or "")
if not os.path.exists(OUT) or os.path.getsize(OUT) < 2000:
    raise RuntimeError("3D DWG üretilemedi; log /tmp/tum3d.log")

print("OK", OUT, os.path.getsize(OUT))
shutil.rmtree(tmp, ignore_errors=True)
