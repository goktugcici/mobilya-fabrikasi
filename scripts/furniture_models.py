"""Koltuk ailesinin ortak üretim/3D verisi.

Türler: sofa (düz koltuk), puf, corner (L köşe).
"""

MODELS = [
    dict(code="K-01", name="3'LÜ KOLTUK", W=2200, D=900, H=850,
         seat=420, arm=620, leg=100, arm_w=180, back=200, cushions=3),
    dict(code="Ç-01", name="ÇEKYAT", W=2000, D=950, H=850,
         seat=420, arm=620, leg=100, arm_w=175, back=210, cushions=2,
         open=1500, mechanism=True),
    dict(code="T-01", name="TEKLİ KOLTUK", W=900, D=850, H=850,
         seat=420, arm=620, leg=100, arm_w=160, back=200, cushions=1),
    dict(code="U-01", name="UZUN KOLTUK", W=2600, D=950, H=850,
         seat=420, arm=620, leg=100, arm_w=190, back=210, cushions=3),
    dict(code="B-01", name="BERJER", W=850, D=850, H=850,
         seat=420, arm=620, leg=100, arm_w=160, back=200, cushions=1),
    dict(code="P-01", name="PUF", W=600, D=600, H=420,
         seat=420, arm=0, leg=100, arm_w=0, back=0, cushions=1,
         kind="puf"),
    dict(code="L-01", name="L KÖŞE KOLTUK", W=2800, D=2000, H=850,
         seat=420, arm=620, leg=100, arm_w=180, back=200, cushions=3,
         kind="corner", main_d=950, chaise_w=950, chaise_d=1050),
]

BASE_H = 170.0
SEAT_H = 150.0
BACK_CUSHION_H = 330.0
BACK_CUSHION_D = 160.0
ARM_FRAME_H = 350.0


def kind(m):
    return m.get("kind", "sofa")


def dims(m):
    if kind(m) == "puf":
        return dict(seat_d=m["D"] - 20.0,
                    cw=(m["W"] - 20.0) / float(m["cushions"]),
                    back_h=0.0)
    if kind(m) == "corner":
        main_d = m["main_d"]
        return dict(seat_d=main_d - m["back"] - 40.0,
                    cw=(m["W"] - m["arm_w"]) / float(m["cushions"]),
                    back_h=m["H"] - m["leg"] - BASE_H)
    seat_d = m["D"] - m["back"] - 40.0
    cw = (m["W"] - 2.0 * m["arm_w"]) / float(m["cushions"])
    back_h = m["H"] - m["leg"] - BASE_H
    return dict(seat_d=seat_d, cw=cw, back_h=back_h)


def bom_rows(m):
    code = m["code"]
    d = dims(m)
    k = kind(m)

    if k == "puf":
        rows = [
            (code, "Taban karkası",
             "%d × %d × %d" % (m["W"], m["D"], BASE_H),
             "Kayın kontrplak 18 mm", 1, "adet"),
            (code, "Oturma süngeri",
             "%.0f × %.0f × %.0f" % (d["cw"], d["seat_d"], SEAT_H),
             "35D sünger + kumaş", 1, "adet"),
            (code, "Ayak", "80 × 80 × 100", "Masif ahşap", 4, "adet"),
            (code, "Sarf", "Kuşak / astar / fermuar",
             "Nonwoven, lastik, fermuar", 1, "set"),
        ]
        return rows

    if k == "corner":
        cw2 = m["chaise_w"] - 20.0
        rows = [
            (code, "Ana taban karkası",
             "%d × %d × %d" % (m["W"], m["main_d"], BASE_H),
             "Kayın kontrplak 18 mm", 1, "adet"),
            (code, "Şezlong taban karkası",
             "%d × %d × %d" % (m["chaise_w"], m["chaise_d"], BASE_H),
             "Kayın kontrplak 18 mm", 1, "adet"),
            (code, "Sırt paneli",
             "%d × %d × %d" % (m["W"], m["back"], d["back_h"]),
             "Kontrplak 18 mm + döşeme", 1, "adet"),
            (code, "Sol kol gövdesi",
             "%d × %d × %d" % (m["arm_w"], m["main_d"], ARM_FRAME_H),
             "Kontrplak + sünger + kumaş", 1, "adet"),
            (code, "Oturma süngeri",
             "%.0f × %.0f × %.0f" % (d["cw"], d["seat_d"], SEAT_H),
             "35D sünger + kumaş", m["cushions"], "adet"),
            (code, "Şezlong süngeri",
             "%.0f × %.0f × %.0f" % (cw2, m["chaise_d"] - 20.0, SEAT_H),
             "35D sünger + kumaş", 1, "adet"),
            (code, "Sırt yastığı",
             "%.0f × %.0f × %.0f" % (d["cw"], BACK_CUSHION_D,
                                     BACK_CUSHION_H),
             "28D sünger + kumaş", m["cushions"], "adet"),
            (code, "Ayak", "80 × 80 × 100", "Masif ahşap", 6, "adet"),
            (code, "Sarf", "Kuşak / astar / fermuar",
             "Nonwoven, lastik, fermuar", 1, "set"),
        ]
        return rows

    rows = [
        (code, "Taban karkası",
         "%d × %d × %d" % (m["W"], m["D"], BASE_H),
         "Kayın kontrplak 18 mm", 1, "adet"),
        (code, "Sırt paneli",
         "%d × %d × %d" % (m["W"], m["back"], d["back_h"]),
         "Kontrplak 18 mm + döşeme", 1, "adet"),
        (code, "Kol gövdesi",
         "%d × %d × %d" % (m["arm_w"], m["D"], ARM_FRAME_H),
         "Kontrplak + sünger + kumaş", 2, "adet"),
        (code, "Oturma süngeri",
         "%.0f × %.0f × %.0f" % (d["cw"], d["seat_d"], SEAT_H),
         "35D sünger + kumaş", m["cushions"], "adet"),
        (code, "Sırt yastığı",
         "%.0f × %.0f × %.0f" % (d["cw"], BACK_CUSHION_D,
                                 BACK_CUSHION_H),
         "28D sünger + kumaş", m["cushions"], "adet"),
        (code, "Ayak", "80 × 80 × 100", "Masif ahşap", 4, "adet"),
    ]
    if m.get("mechanism"):
        rows.append((code, "Çekyat mekanizması", "Click-clack",
                     "Çelik / yay", 1, "takım"))
    rows.append((code, "Sarf", "Kuşak / astar / fermuar",
                 "Nonwoven, lastik, fermuar", 1, "set"))
    return rows


def cnc_rows(m):
    d = dims(m)
    k = kind(m)
    if k == "puf":
        return [
            (m["code"], "Taban kontrplak",
             "%d × %d" % (m["W"], m["D"]), 1),
            (m["code"], "Kuşak yatağı", "%d × 80" % m["W"], 2),
        ]
    if k == "corner":
        half = m["W"] // 2
        return [
            (m["code"], "Ana taban (2 parça)",
             "%d × %d" % (half, m["main_d"]), 2),
            (m["code"], "Şezlong taban",
             "%d × %d" % (m["chaise_w"], m["chaise_d"]), 1),
            (m["code"], "Sırt kontrplak (2 parça)",
             "%d × %d" % (half, d["back_h"]), 2),
            (m["code"], "Kol yan profili",
             "%d × %d" % (m["main_d"], ARM_FRAME_H), 1),
            (m["code"], "Şezlong yan profili",
             "%d × %d" % (m["chaise_d"], ARM_FRAME_H), 1),
            (m["code"], "Kol ön/arka profili",
             "%d × %d" % (m["arm_w"], ARM_FRAME_H), 2),
            (m["code"], "Kuşak ana", "%d × 80" % half, 4),
            (m["code"], "Kuşak şezlong",
             "%d × 80" % m["chaise_w"], 2),
        ]
    return [
        (m["code"], "Taban kontrplak", "%d × %d" % (m["W"], m["D"]), 1),
        (m["code"], "Sırt kontrplak",
         "%d × %d" % (m["W"], d["back_h"]), 1),
        (m["code"], "Kol yan profili",
         "%d × %d" % (m["D"], ARM_FRAME_H), 2),
        (m["code"], "Kol ön/arka profili",
         "%d × %d" % (m["arm_w"], ARM_FRAME_H), 4),
        (m["code"], "Kuşak yatağı", "%d × 80" % m["W"], 2),
    ]


def cnc_parts(m):
    d = dims(m)
    k = kind(m)
    if k == "puf":
        return [
            (m["code"], "Taban kontrplak", m["W"], m["D"], 1),
            (m["code"], "Kuşak yatağı", m["W"], 80, 2),
        ]
    if k == "corner":
        half = m["W"] // 2
        return [
            (m["code"], "Ana taban (2 parça)", half, m["main_d"], 2),
            (m["code"], "Şezlong taban", m["chaise_w"], m["chaise_d"], 1),
            (m["code"], "Sırt kontrplak (2 parça)", half, d["back_h"], 2),
            (m["code"], "Kol yan profili", m["main_d"], ARM_FRAME_H, 1),
            (m["code"], "Şezlong yan profili", m["chaise_d"],
             ARM_FRAME_H, 1),
            (m["code"], "Kol ön/arka profili", m["arm_w"],
             ARM_FRAME_H, 2),
            (m["code"], "Kuşak ana", half, 80, 4),
            (m["code"], "Kuşak şezlong", m["chaise_w"], 80, 2),
        ]
    return [
        (m["code"], "Taban kontrplak", m["W"], m["D"], 1),
        (m["code"], "Sırt kontrplak", m["W"], d["back_h"], 1),
        (m["code"], "Kol yan profili", m["D"], ARM_FRAME_H, 2),
        (m["code"], "Kol ön/arka profili", m["arm_w"], ARM_FRAME_H, 4),
        (m["code"], "Kuşak yatağı", m["W"], 80, 2),
    ]


def consumption(m):
    d = dims(m)
    cw, seat_d = d["cw"], d["seat_d"]
    n = m["cushions"]
    k = kind(m)

    if k == "puf":
        seat_area = (2 * cw * seat_d + 2 * (cw + seat_d) * SEAT_H)
        base_area = (2 * (m["W"] + m["D"]) * BASE_H + m["W"] * m["D"])
        fabric = (seat_area + base_area) / 1e6
        fabric = round(fabric * 1.15 + 0.3, 2)
        foam_kg = round(cw * seat_d * SEAT_H / 1e9 * 35.0, 2)
        return fabric, foam_kg

    seat_area = (2 * cw * seat_d + 2 * (cw + seat_d) * SEAT_H) * n
    back_area = (2 * cw * BACK_CUSHION_D +
                 2 * (cw + BACK_CUSHION_D) * BACK_CUSHION_H) * n
    arm_area = 2 * (m["arm_w"] * m["D"] + m["arm_w"] * ARM_FRAME_H +
                    m["D"] * ARM_FRAME_H)
    panel_area = m["W"] * d["back_h"]

    if k == "corner":
        cw2 = m["chaise_w"] - 20.0
        cd2 = m["chaise_d"] - 20.0
        chaise_cushion = (2 * cw2 * cd2 + 2 * (cw2 + cd2) * SEAT_H)
        chaise_side = 2 * m["chaise_d"] * ARM_FRAME_H
        base_cover = (2 * (m["W"] + m["main_d"]) * BASE_H +
                      2 * (m["chaise_w"] + m["chaise_d"]) * BASE_H)
        fabric = (seat_area + chaise_cushion + back_area +
                  arm_area / 2.0 + chaise_side + panel_area +
                  base_cover) / 1e6
        fabric = round(fabric * 1.15 + 0.6, 2)
        seat_vol = cw * seat_d * SEAT_H * n
        chaise_vol = cw2 * cd2 * SEAT_H
        back_vol = cw * BACK_CUSHION_D * BACK_CUSHION_H * n
        foam_kg = round(((seat_vol + chaise_vol) / 1e9) * 35.0 +
                        (back_vol / 1e9) * 28.0, 2)
        return fabric, foam_kg

    fabric = (seat_area + back_area + arm_area + panel_area) / 1e6
    fabric = round(fabric * 1.15 + 0.6, 2)
    seat_vol = cw * seat_d * SEAT_H * n
    back_vol = cw * BACK_CUSHION_D * BACK_CUSHION_H * n
    foam_kg = round((seat_vol / 1e9) * 35.0 + (back_vol / 1e9) * 28.0, 2)
    return fabric, foam_kg
