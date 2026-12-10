"""Yeni ürün gamı 3D: B-01 berjer, P-01 puf, L-01 L köşe koltuk."""

import os
import shutil
import signal
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_models import MODELS, dims

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "08_yeni_modeller_3d.dwg")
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

MOD = {m["code"]: m for m in MODELS}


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
        '(defun setlay (e l / d)',
        '  (setq d (entget e))',
        '  (setq d (subst (cons 8 l) (assoc 8 d) d))',
        '  (entmod d) e)',
    ]
    return lines


def sofa_lines(m, x0):
    """B-01 berjer: düz koltuk geometrisi."""
    d = dims(m)
    cw, seat_d = d["cw"], d["seat_d"]
    boxes = [
        (x0, 0, LEG_H, x0 + m["W"], m["D"], LEG_H + BASE_H, "3D-KARKAS"),
        (x0, m["D"] - m["back"], LEG_H + BASE_H, x0 + m["W"], m["D"],
         m["H"], "3D-DOSEME"),
        (x0, 0, LEG_H + BASE_H, x0 + m["arm_w"], m["D"], ARM_H, "3D-DOSEME"),
        (x0 + m["W"] - m["arm_w"], 0, LEG_H + BASE_H, x0 + m["W"], m["D"],
         ARM_H, "3D-DOSEME"),
        (x0 + 80, 80, 0, x0 + 160, 160, LEG_H, "3D-AYAK"),
        (x0 + m["W"] - 160, 80, 0, x0 + m["W"] - 80, 160, LEG_H, "3D-AYAK"),
        (x0 + 80, m["D"] - 160, 0, x0 + 160, m["D"] - 80, LEG_H, "3D-AYAK"),
        (x0 + m["W"] - 160, m["D"] - 160, 0, x0 + m["W"] - 80,
         m["D"] - 80, LEG_H, "3D-AYAK"),
    ]
    lines = ['(box %.1f %.1f %.1f %.1f %.1f %.1f "%s")'
             % (x1, y1, z1, x2, y2, z2, lay)
             for x1, y1, z1, x2, y2, z2, lay in boxes]
    cx = x0 + m["arm_w"] + cw / 2.0
    seat_cy = 40.0 + seat_d / 2.0
    back_cy = m["D"] - m["back"] - 80.0
    lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 12 '
                 '"3D-DOSEME" "3D-SUNGER")'
                 % (cx, seat_cy, SEAT_Z, cw, seat_d, SEAT_H))
    lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 10 '
                 '"3D-DOSEME" "3D-SUNGER")'
                 % (cx, back_cy, SEAT_Z + SEAT_H + 30.0, cw,
                    BACK_CUSHION_D, BACK_CUSHION_H))
    return lines


def puf_lines(m, x0):
    lines = [
        '(box %.1f 0 %.1f %.1f %.1f %.1f "3D-KARKAS")'
        % (x0, LEG_H, x0 + m["W"], m["D"], LEG_H + BASE_H),
        '(box %.1f 80 0 %.1f 160 %.1f "3D-AYAK")'
        % (x0 + 80, x0 + 160, LEG_H),
        '(box %.1f 80 0 %.1f 160 %.1f "3D-AYAK")'
        % (x0 + m["W"] - 160, x0 + m["W"] - 80, LEG_H),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (x0 + 80, m["D"] - 160, x0 + 160, m["D"] - 80, LEG_H),
        '(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
        % (x0 + m["W"] - 160, m["D"] - 160, x0 + m["W"] - 80,
           m["D"] - 80, LEG_H),
        '(cushion %.1f %.1f %.1f %.1f %.1f %.1f 12 '
        '"3D-DOSEME" "3D-SUNGER")'
        % (x0 + m["W"] / 2.0, m["D"] / 2.0, SEAT_Z,
           m["W"] - 20.0, m["D"] - 20.0, SEAT_H),
    ]
    return lines


def corner_lines(m, x0):
    main_d = m["main_d"]
    ch_w, ch_d = m["chaise_w"], m["chaise_d"]
    d = dims(m)
    cw, seat_d = d["cw"], d["seat_d"]
    ch_x0 = x0 + m["W"] - ch_w
    lines = [
        '(box %d %d %.1f %d %d %.1f "3D-KARKAS")'
        % (x0, ch_d, LEG_H, x0 + m["W"], m["D"], LEG_H + BASE_H),
        '(box %d 0 %.1f %d %d %.1f "3D-KARKAS")'
        % (ch_x0, LEG_H, x0 + m["W"], ch_d, LEG_H + BASE_H),
        '(box %d %d %.1f %d %d %d "3D-DOSEME")'
        % (x0, m["D"] - m["back"], LEG_H + BASE_H, x0 + m["W"], m["D"],
           m["H"]),
        '(box %d %d %.1f %d %d %.1f "3D-DOSEME")'
        % (x0, ch_d, LEG_H + BASE_H, x0 + m["arm_w"], m["D"], ARM_H),
    ]
    legs = [
        (x0 + 80, m["D"] - 160),
        (x0 + m["W"] - 160, m["D"] - 160),
        (x0 + 80, ch_d + 80),
        (ch_x0 + 80, 80),
        (x0 + m["W"] - 160, 80),
        (ch_x0 + 80, ch_d - 160),
    ]
    for lx, ly in legs:
        lines.append('(box %.1f %.1f 0 %.1f %.1f %.1f "3D-AYAK")'
                     % (lx, ly, lx + 80, ly + 80, LEG_H))
    for i in range(m["cushions"]):
        cx = x0 + m["arm_w"] + cw * (i + 0.5)
        lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 12 '
                     '"3D-DOSEME" "3D-SUNGER")'
                     % (cx, ch_d + 40.0 + seat_d / 2.0, SEAT_Z,
                        cw, seat_d, SEAT_H))
        lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 10 '
                     '"3D-DOSEME" "3D-SUNGER")'
                     % (cx, m["D"] - m["back"] - 80.0,
                        SEAT_Z + SEAT_H + 30.0, cw,
                        BACK_CUSHION_D, BACK_CUSHION_H))
    lines.append('(cushion %.1f %.1f %.1f %.1f %.1f %.1f 12 '
                 '"3D-DOSEME" "3D-SUNGER")'
                 % (ch_x0 + ch_w / 2.0, ch_d / 2.0, SEAT_Z,
                    ch_w - 20.0, ch_d - 20.0, SEAT_H))
    return lines


def label(x, y, text, height=140):
    return ('(setvar "CLAYER" "YAZI")\n'
            '(command "_.TEXT" (list %.1f %.1f 0) %d 0 "%s")'
            % (x, y, height, text))


def lisp_body():
    lines = []
    lines += sofa_lines(MOD["B-01"], 0.0)
    lines += puf_lines(MOD["P-01"], 1500.0)
    lines += corner_lines(MOD["L-01"], 2800.0)

    legend = [
        ("YENI MODELLER", 200),
        ("B-01  BERJER   850x850x850", 140),
        ("P-01  PUF      600x600x420", 140),
        ("L-01  L KOSE   2800x2000x850", 140),
    ]
    ly = 900.0
    for text, h in legend:
        lines.append(label(-3400.0, ly, text, h))
        ly -= (h + 140.0)

    lines += [
        '(command "_.UCS" "_W")',
        '(command "_.VPOINT" "1,-1,1")',
        '(vl-catch-all-apply \'(lambda () (command "_.VSCURRENT" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "SHADEMODE" "Conceptual")))',
        '(vl-catch-all-apply \'(lambda () (setvar "TARGET" (list 3000.0 600.0 420.0))))',
        '(vl-catch-all-apply \'(lambda () (setvar "VIEWSIZE" 6000.0)))',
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
    return "\n".join(lisp_head() + lines) + "\n"


tmp = tempfile.mkdtemp(prefix="yeni3d_")
base = os.path.join(tmp, "base.dwg")
shutil.copy(TEMPLATE, base)
lisp = os.path.join(tmp, "model.lsp")
with open(lisp, "w", encoding="utf-8") as f:
    f.write(lisp_body())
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
    open("/tmp/yeni3d.log", "w").write(out or "")
    raise RuntimeError("AcCoreConsole zaman aşımı; log /tmp/yeni3d.log")

open("/tmp/yeni3d.log", "w").write(out or "")
if not os.path.exists(OUT) or os.path.getsize(OUT) < 2000:
    raise RuntimeError("3D DWG üretilemedi; log /tmp/yeni3d.log")

print("OK", OUT, os.path.getsize(OUT))
shutil.rmtree(tmp, ignore_errors=True)
