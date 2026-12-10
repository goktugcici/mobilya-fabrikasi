"""cadkit.py - küçük DXF çizim yardımcıları.

Tüm çizimler milimetre, 1:1 model uzayında üretilir. Pafta (antet, çerçeve)
1/ölçek oranında büyütülerek yerleştirilir; böylece model uzayı doğrudan
istenen ölçekte bastırılabilir.
"""

import math
import random

import ezdxf
from ezdxf.enums import TextEntityAlignment


ALIGN = {
    "mc": TextEntityAlignment.MIDDLE_CENTER,
    "ml": TextEntityAlignment.MIDDLE_LEFT,
    "mr": TextEntityAlignment.MIDDLE_RIGHT,
    "tc": TextEntityAlignment.TOP_CENTER,
    "bc": TextEntityAlignment.BOTTOM_CENTER,
}

LAYERS = [
    # ad, renk, çizgi tipi, çizgi kalınlığı (1/100 mm)
    ("PAFTA", 7, "Continuous", 35),
    ("DUVAR", 7, "Continuous", 50),
    ("DUVAR-DOLGU", 7, "Continuous", 13),
    ("ICDUVAR", 7, "Continuous", 35),
    ("DOLGU", 7, "Continuous", 13),
    ("KOLON", 1, "Continuous", 50),
    ("AKS", 8, "CENTER", 9),
    ("PENCERE", 4, "Continuous", 25),
    ("KAPI", 7, "Continuous", 18),
    ("MERDIVEN", 7, "Continuous", 18),
    ("MOBILYA", 8, "Continuous", 13),
    ("ARMATUR", 8, "Continuous", 13),
    ("PEYZAJ", 8, "Continuous", 18),
    ("AGAC", 7, "Continuous", 13),
    ("SU", 4, "Continuous", 18),
    ("TARAMA", 8, "Continuous", 9),
    ("OLCU", 7, "Continuous", 9),
    ("YAZI", 7, "Continuous", 18),
    ("REVIZYON", 1, "Continuous", 25),
    ("TABLO", 7, "Continuous", 18),
]


# ---------------------------------------------------------------- geometri ---

def catmull_rom(points, closed=False, samples=16):
    """Düzgün (Catmull-Rom) polyline örnekleri döndürür."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 2:
        return pts
    if closed:
        P = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(samples):
            t = j / float(samples)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(tuple(pts[0] if closed else pts[-1]))
    return out


def offset_polyline(points, dist):
    """Polyline'ı sol normal yönünde kaydırır (yaklaşık)."""
    pts = list(points)
    n = len(pts)
    out = []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        out.append((x + nx * dist, y + ny * dist))
    return out


def point_in_polygon(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and \
                (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_to_segment(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / L2
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def dist_to_polyline(px, py, pts):
    d = 1e18
    for i in range(len(pts) - 1):
        d = min(d, dist_to_segment(px, py, pts[i][0], pts[i][1],
                                   pts[i + 1][0], pts[i + 1][1]))
    return d


def arc_points(cx, cy, r, a0_deg, a1_deg, n=20):
    a0 = math.radians(a0_deg)
    a1 = math.radians(a1_deg)
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n),
             cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


class Xf:
    """Yerel koordinat -> pafta koordinat dönüşümü (öteleme + dönme + ayna)."""

    def __init__(self, ox=0.0, oy=0.0, rot=0.0, mirror_x=None):
        self.ox, self.oy = float(ox), float(oy)
        self.rot = math.radians(rot)
        self.c, self.s = math.cos(self.rot), math.sin(self.rot)
        self.mirror_x = mirror_x

    def p(self, x, y):
        if self.mirror_x is not None:
            x = self.mirror_x - x
        return (self.ox + x * self.c - y * self.s,
                self.oy + x * self.s + y * self.c)

    def poly(self, pts):
        return [self.p(x, y) for x, y in pts]


# ------------------------------------------------------------------ pafta ---

class Sheet:
    def __init__(self, paper_w, paper_h, scale, path, margin_mm=10):
        self.scale = scale
        self.pw, self.ph = paper_w, paper_h
        self.W, self.H = paper_w * scale, paper_h * scale
        self.margin = margin_mm * scale
        self.path = path

        self.doc = ezdxf.new("R2018", setup=True)
        self.doc.units = ezdxf.units.MM
        self.doc.header["$INSUNITS"] = 4
        self.doc.header["$MEASUREMENT"] = 1
        self.doc.header["$LTSCALE"] = scale
        self.msp = self.doc.modelspace()

        try:
            self.doc.styles.add("ARIAL", font="Arial")
        except TypeError:
            self.doc.styles.add("ARIAL", dxfattribs={"font": "Arial"})
        except Exception:
            pass

        self._make_layers()
        self.frame()

    # -- temel ---------------------------------------------------------

    def _make_layers(self):
        for name, color, lt, lw in LAYERS:
            try:
                lay = self.doc.layers.get(name)
            except Exception:
                lay = None
            if lay is None:
                lay = self.doc.layers.add(name, color=color)
            lay.dxf.color = color
            lay.dxf.linetype = lt
            lay.dxf.lineweight = lw

    def frame(self):
        m = self.margin
        self.rect(m, m, self.W - m, self.H - m, "PAFTA")
        # ince iç çerçeve (2 mm içeride)
        i = 2 * self.scale
        self.rect(m + i, m + i, self.W - m - i, self.H - m - i, "PAFTA")

    def save(self):
        self.doc.saveas(self.path)
        return self.path

    # -- çizim ---------------------------------------------------------

    def line(self, a, b, layer="YAZI", color=None, lw=None):
        e = self.msp.add_line(a, b, dxfattribs={"layer": layer})
        if color is not None:
            e.dxf.color = color
        if lw is not None:
            e.dxf.lineweight = lw
        return e

    def pline(self, pts, layer="YAZI", close=False, color=None, lw=None):
        pts = [(float(x), float(y)) for x, y in pts]
        e = self.msp.add_lwpolyline(pts, close=close,
                                    dxfattribs={"layer": layer})
        if color is not None:
            e.dxf.color = color
        if lw is not None:
            e.dxf.lineweight = lw
        return e

    def rect(self, x1, y1, x2, y2, layer="YAZI", lw=None):
        return self.pline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)],
                          layer, close=True, lw=lw)

    def solid(self, pts, line_layer="DUVAR", fill_layer="DOLGU",
              color=7, outline=True):
        pts = [(float(x), float(y)) for x, y in pts]
        h = self.msp.add_hatch(dxfattribs={"layer": fill_layer})
        h.set_solid_fill(color=color)
        h.paths.add_polyline_path(pts, is_closed=True)
        if outline:
            self.pline(pts, line_layer, close=True)
        return h

    def circle(self, center, r, layer="YAZI", color=None):
        e = self.msp.add_circle(center, r, dxfattribs={"layer": layer})
        if color is not None:
            e.dxf.color = color
        return e

    def ellipse(self, center, rx, ry, layer="YAZI", color=None):
        if rx >= ry:
            major, ratio = (rx, 0), ry / rx
        else:
            major, ratio = (0, ry), rx / ry
        e = self.msp.add_ellipse(center, major_axis=major, ratio=ratio,
                                 dxfattribs={"layer": layer})
        if color is not None:
            e.dxf.color = color
        return e

    def text(self, s, x, y, h, layer="YAZI", align="mc", rot=0, color=None):
        t = self.msp.add_text(s, height=h,
                              dxfattribs={"layer": layer, "style": "ARIAL",
                                          "rotation": rot})
        if color is not None:
            t.dxf.color = color
        t.set_placement((x, y), align=ALIGN[align])
        return t

    def mtext(self, s, x, y, h, width, layer="YAZI", color=None):
        e = self.msp.add_mtext(s, dxfattribs={"layer": layer,
                                             "char_height": h,
                                             "width": width,
                                             "style": "ARIAL"})
        e.set_location((x, y))
        if color is not None:
            e.dxf.color = color
        return e

    # -- ölçülendirme --------------------------------------------------

    def _tick(self, x, y, tick):
        d = tick * 0.5
        self.line((x - d, y - d), (x + d, y + d), "OLCU")

    def dim_h(self, x1, x2, y, base_y, h, text=None, tick=None):
        tick = tick or h * 0.9
        sign = 1 if y > base_y else -1
        self.line((x1, base_y), (x1, y + sign * tick * 0.65), "OLCU")
        self.line((x2, base_y), (x2, y + sign * tick * 0.65), "OLCU")
        self.line((x1, y), (x2, y), "OLCU")
        self._tick(x1, y, tick)
        self._tick(x2, y, tick)
        label = text if text is not None else "%.0f" % abs(x2 - x1)
        self.text(label, (x1 + x2) / 2.0, y - sign * h * 0.95, h, "OLCU")

    def dim_v(self, y1, y2, x, base_x, h, text=None, tick=None):
        tick = tick or h * 0.9
        sign = 1 if x > base_x else -1
        self.line((base_x, y1), (x + sign * tick * 0.65, y1), "OLCU")
        self.line((base_x, y2), (x + sign * tick * 0.65, y2), "OLCU")
        self.line((x, y1), (x, y2), "OLCU")
        self._tick(x, y1, tick)
        self._tick(x, y2, tick)
        label = text if text is not None else "%.0f" % abs(y2 - y1)
        self.text(label, x - sign * h * 0.95, (y1 + y2) / 2.0, h, "OLCU",
                  rot=90)

    # -- semboller -----------------------------------------------------

    def bubble(self, x, y, label, r, h, layer="AKS"):
        self.circle((x, y), r, layer)
        self.text(label, x, y, h, layer)

    def north_arrow(self, x, y, r, layer="TABLO"):
        self.circle((x, y), r, layer)
        tri = [(x, y + r * 0.82), (x - r * 0.28, y - r * 0.55),
               (x + r * 0.28, y - r * 0.55)]
        self.solid(tri, line_layer=layer, fill_layer="DOLGU", color=7)
        self.line((x, y - r * 0.55), (x, y - r * 0.95), layer)
        self.text("K", x, y + r * 1.35, r * 0.55, layer)

    def level_mark(self, x, y, label, h, layer="YAZI"):
        r = h * 0.8
        tri = [(x, y), (x - r, y + r * 1.4), (x + r, y + r * 1.4)]
        self.pline(tri, layer, close=True)
        self.line((x - r * 1.7, y + r * 1.4),
                  (x + r * 1.7, y + r * 1.4), layer)
        self.text(label, x, y + r * 2.2, h, layer)

    def dim_inline_h(self, x1, x2, y, text, h, tick=None):
        tick = tick or h * 0.9
        self.line((x1, y), (x2, y), "OLCU")
        self._tick(x1, y, tick)
        self._tick(x2, y, tick)
        self.text(text, (x1 + x2) / 2.0, y + h, h, "OLCU")

    def dim_inline_v(self, y1, y2, x, text, h, tick=None):
        tick = tick or h * 0.9
        self.line((x, y1), (x, y2), "OLCU")
        self._tick(x, y1, tick)
        self._tick(x, y2, tick)
        self.text(text, x - h, (y1 + y2) / 2.0, h, "OLCU", rot=90)

    def scale_bar(self, x, y, seg, n, h, labels=None):
        for i in range(n):
            x0 = x + i * seg
            x1 = x0 + seg
            if i % 2 == 0:
                self.solid([(x0, y), (x1, y), (x1, y + h), (x0, y + h)],
                           line_layer="TABLO", fill_layer="DOLGU", color=7)
            else:
                self.rect(x0, y, x1, y + h, "TABLO")
        for i in range(n + 1):
            val = i * seg / 1000.0
            txt = ("%.0f" % val) if i < n else ("%.0f m" % val)
            self.text(txt, x + i * seg, y - h * 1.15, h * 0.9, "TABLO")

    def tree(self, x, y, r):
        self.circle((x, y), r * 0.95, "AGAC")
        for k in range(7):
            a = 2 * math.pi * k / 7.0
            self.circle((x + r * 0.75 * math.cos(a),
                         y + r * 0.75 * math.sin(a)), r * 0.33, "AGAC")
        self.circle((x, y), r * 0.18, "AGAC")

    def revision_cloud(self, x1, y1, x2, y2, r, layer="REVIZYON"):
        pts = []
        for x in [x1 + i * 2 * r for i in range(int((x2 - x1) / (2 * r)) + 1)]:
            pts.append((x, y1))
        for y in [y1 + i * 2 * r for i in range(int((y2 - y1) / (2 * r)) + 1)]:
            pts.append((x2, y))
        for x in [x2 - i * 2 * r for i in range(int((x2 - x1) / (2 * r)) + 1)]:
            pts.append((x, y2))
        for y in [y2 - i * 2 * r for i in range(int((y2 - y1) / (2 * r)) + 1)]:
            pts.append((x1, y))
        for (px, py) in pts:
            self.circle((px, py), r, layer)

    def title_block(self, x0, y0, w, h, data):
        """Türkçe antet. w,h ve hücre ölçüleri kağıt mm'si cinsindendir."""
        s = self.scale
        X = lambda v: x0 + v * s
        Y = lambda v: y0 + v * s
        self.rect(x0, y0, x0 + w * s, y0 + h * s, "TABLO")
        self.line((X(32), y0), (X(32), Y(h)), "TABLO")
        self.line((X(110), y0), (X(110), Y(h)), "TABLO")

        # logo hücresi
        self.rect(X(3), Y(30), X(29), Y(50), "TABLO")
        self.text(data.get("logo", "LOGO"), X(16), Y(40), 2.8 * s, "TABLO")
        self.text(data.get("ofis", "PROJE OFİSİ"), X(16), Y(22),
                  2.2 * s, "TABLO")
        self.text("MİMARİ PROJE", X(16), Y(14), 1.9 * s, "TABLO")

        # proje hücresi
        self.text(data.get("proje", "ÖRNEK KONUT SİTESİ"),
                  X(35), Y(h - 9), 4.2 * s, "TABLO", "ml")
        self.text(data.get("proje_alt", "MİMARİ PROJE / ŞABLON"),
                  X(35), Y(h - 15), 2.1 * s, "TABLO", "ml")
        self.text(data.get("pafta", "VAZİYET PLANI"),
                  X(35), Y(11), 3.4 * s, "TABLO", "ml")

        rows = [
            ("PAFTA NO", data.get("pafta_no", "A-01")),
            ("ÖLÇEK", data.get("olcek", "1/200")),
            ("TARİH", data.get("tarih", "10.12.2026")),
            ("ÇİZEN", data.get("cizen", "—")),
            ("KONTROL", data.get("kontrol", "—")),
            ("ÇİZİM NO", data.get("cizim_no", "ORN-VZ-01")),
        ]
        rowh = 8.0
        for i, (lab, val) in enumerate(rows):
            yy = h - (i + 1) * rowh
            if i:
                self.line((X(110), Y(yy)), (X(180), Y(yy)), "TABLO")
            self.text(lab, X(112), Y(yy + rowh / 2), 1.8 * s, "TABLO", "ml")
            self.text(val, X(177), Y(yy + rowh / 2), 2.0 * s, "TABLO", "mr")
        self.line((X(32), Y(7)), (X(180), Y(7)), "TABLO")
        self.text(data.get("not",
                           "Bu pafta örnek/şablon amaçlıdır — uygulama projesi değildir."),
                  X(34), Y(3.5), 1.7 * s, "TABLO", "ml")
