"""K-01 3'lü koltuk parça geometrisi — 3D ve BOM paftaları ortak kullanır."""

# Katmanlar: ad -> (ACI renk, çizgi kalınlığı)
LAYERS = {
    "3D-KARKAS": (8, 35),
    "3D-DOSEME": (1, 35),
    "3D-SUNGER": (2, 35),
    "3D-AYAK": (32, 35),
}

# x1, y1, z1, x2, y2, z2, katman, parça no
BOXES = [
    # ayaklar
    (80, 80, 0, 160, 160, 100, "3D-AYAK", 7),
    (2040, 80, 0, 2120, 160, 100, "3D-AYAK", 7),
    (80, 740, 0, 160, 820, 100, "3D-AYAK", 7),
    (2040, 740, 0, 2120, 820, 100, "3D-AYAK", 7),
    # taban karkası
    (0, 0, 100, 2200, 900, 270, "3D-KARKAS", 1),
    # sırt paneli
    (0, 700, 270, 2200, 900, 850, "3D-DOSEME", 2),
    # kollar
    (0, 0, 270, 180, 900, 620, "3D-DOSEME", 3),
    (2020, 0, 270, 2200, 900, 620, "3D-DOSEME", 4),
]

# oturma yastıkları
W_INNER = 2200 - 2 * 180
CW = W_INNER / 3.0
for i in range(3):
    x1 = 180 + i * CW
    x2 = 180 + (i + 1) * CW
    BOXES.append((x1, 40, 270, x2, 700, 420, "3D-SUNGER", 5))

# sırt yastıkları
for i in range(3):
    x1 = 180 + i * CW
    x2 = 180 + (i + 1) * CW
    BOXES.append((x1, 540, 450, x2, 700, 780, "3D-SUNGER", 6))

PARTS = [
    (1, "Taban karkası", "2200 × 900 × 170", "Kayın kontrplak 18 mm", 1),
    (2, "Sırt paneli", "2200 × 200 × 580", "Kontrplak + döşeme", 1),
    (3, "Sol kol", "180 × 900 × 350", "Kontrplak + sünger + kumaş", 1),
    (4, "Sağ kol", "180 × 900 × 350", "Kontrplak + sünger + kumaş", 1),
    (5, "Oturma süngeri", "613 × 660 × 150", "35D sünger + kumaş", 3),
    (6, "Sırt yastığı", "613 × 160 × 330", "28D sünger + kumaş", 3),
    (7, "Ayak", "80 × 80 × 100", "Masif ahşap", 4),
    (8, "Sarf", "Kuşak / astar / fermuar", "Nonwoven, lastik, fermuar", 1),
]

CNC = [
    (1, "Taban kontrplak", "2200 × 900", 1),
    (2, "Sırt kontrplak", "2200 × 580", 1),
    (3, "Kol yan profili", "900 × 350", 2),
    (4, "Kol ön/arka profili", "180 × 350", 4),
    (5, "Kuşak yatağı", "2200 × 80", 2),
]
