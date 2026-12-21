#!/usr/bin/env python3
"""
build_v83_neighborhood_decor.py — Life Journey v8.3 Neighborhood Decor & Night Decorative Lights.

Creates crisp orthogonal top-down pixel-art props (matching #1D273B outlines)
to enrich the area around Rumah Orang Tua, Masjid Al-Harmoni, and residential lawns:
  - prop_lampu_taman_hias.png   (28x52) — Decorative garden lantern post
  - prop_lampu_pilar_masjid.png (30x58) — Islamic emerald-gold garden pillar lamp
  - prop_lampu_hias_gantung.png (96x54) — Festive warm string-light arch (5 hanging bulbs)
  - prop_pagar_kayu_h.png       (64x26) — Warm wooden residential picket fence
  - prop_kotak_surat.png        (24x40) — Classic home mailbox
  - prop_bunga_taman.png        (52x28) — Stone-edged colorful flowerbed
  - prop_semak_lampu.png        (40x30) — Ornamental bush with fairy lights
  - prop_gazebo_taman.png       (96x80) — Cozy neighborhood gazebo with hanging lantern
  - prop_bangku_taman_hias.png  (56x34) — Ornamental wrought-iron & wood garden bench
"""

from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path('/home/abarox/Desktop/prototipe web statis game/game/assets/props')
QA_PATH = Path('/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch/v83_decor_props_qa.png')

OUT   = (29, 39, 59, 255)
SHAD  = (18, 26, 42, 95)

IRON_DARK = (48, 58, 76, 255)
IRON_MID  = (78, 92, 114, 255)
IRON_HI   = (124, 140, 164, 255)

WOOD_DARK = (104, 66, 40, 255)
WOOD_MID  = (146, 98, 58, 255)
WOOD_LT   = (186, 134, 86, 255)
WOOD_HI   = (216, 168, 116, 255)

ROOF_DARK = (128, 62, 42, 255)
ROOF_MID  = (172, 88, 56, 255)
ROOF_HI   = (204, 116, 76, 255)

GOLD      = (236, 188, 78, 255)
GOLD_LT   = (255, 232, 154, 255)
GLASS     = (252, 244, 206, 255)
EMERALD   = (46, 138, 102, 255)
EMERALD_L = (86, 178, 138, 255)

LEAF_DARK = (54, 112, 66, 255)
LEAF_MID  = (82, 152, 88, 255)
LEAF_HI   = (124, 194, 118, 255)

STONE_D   = (124, 132, 142, 255)
STONE_L   = (176, 184, 194, 255)
SOIL      = (112, 78, 52, 255)

PINK      = (244, 132, 166, 255)
YELLOW    = (252, 214, 92, 255)
LAVENDER  = (188, 148, 236, 255)
CORAL     = (226, 96, 84, 255)
CREAM     = (248, 240, 222, 255)


def r(d, x1, y1, x2, y2, fill=None, outline=None):
    d.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def build_lampu_taman_hias():
    W, H = 28, 52
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([5, 45, 22, 51], fill=SHAD)
    # Base plinth
    r(d, 8, 43, 19, 49, fill=IRON_DARK, outline=OUT)
    r(d, 10, 39, 17, 44, fill=IRON_MID, outline=OUT)
    # Slender wrought-iron pole
    r(d, 12, 18, 15, 40, fill=IRON_DARK, outline=OUT)
    d.line([(13, 19), (13, 39)], fill=IRON_HI)
    # Ornamental curl brackets under lantern
    r(d, 8, 20, 19, 22, fill=IRON_MID, outline=OUT)
    # Lantern glass housing
    r(d, 7, 9, 20, 20, fill=GLASS, outline=OUT)
    r(d, 9, 11, 18, 18, fill=GOLD_LT)
    r(d, 12, 12, 15, 16, fill=(255, 252, 236, 255))  # bulb core
    # Decorative vertical lantern mullions
    d.line([(10, 9), (10, 20)], fill=IRON_DARK)
    d.line([(17, 9), (17, 20)], fill=IRON_DARK)
    # Pointed lantern cap & finial
    r(d, 6, 6, 21, 9, fill=IRON_DARK, outline=OUT)
    r(d, 9, 4, 18, 6, fill=IRON_MID, outline=OUT)
    r(d, 12, 1, 15, 4, fill=GOLD, outline=OUT)
    return im


def build_lampu_pilar_masjid():
    W, H = 30, 58
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 51, 25, 57], fill=SHAD)
    # Cream stone pedestal base (matches Masjid pillars)
    r(d, 7, 44, 22, 54, fill=CREAM, outline=OUT)
    r(d, 9, 46, 20, 52, fill=(228, 216, 192, 255))
    r(d, 8, 42, 21, 45, fill=GOLD, outline=OUT)
    # Emerald column shaft
    r(d, 11, 22, 18, 43, fill=EMERALD, outline=OUT)
    r(d, 12, 23, 14, 41, fill=EMERALD_L)
    # Lantern cage
    r(d, 7, 10, 22, 22, fill=GLASS, outline=OUT)
    r(d, 9, 12, 20, 20, fill=GOLD_LT)
    r(d, 13, 13, 16, 18, fill=(255, 254, 240, 255))
    d.line([(11, 10), (11, 22)], fill=GOLD)
    d.line([(18, 10), (18, 22)], fill=GOLD)
    # Mini emerald dome top + golden crescent finial
    r(d, 6, 8, 23, 11, fill=GOLD, outline=OUT)
    d.ellipse([8, 3, 21, 11], fill=EMERALD, outline=OUT)
    d.ellipse([10, 4, 16, 8], fill=EMERALD_L)
    r(d, 14, 0, 15, 4, fill=GOLD, outline=OUT)
    return im


def build_lampu_hias_gantung():
    """96x54 festive warm string lights draped between two wooden garden posts."""
    W, H = 96, 54
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Shadows at post bases
    d.ellipse([3, 47, 17, 53], fill=SHAD)
    d.ellipse([W - 18, 47, W - 4, 53], fill=SHAD)

    # Left & right wooden posts with lantern caps
    for px in [7, W - 14]:
        r(d, px, 10, px + 6, 50, fill=WOOD_MID, outline=OUT)
        r(d, px + 1, 11, px + 3, 49, fill=WOOD_LT)
        r(d, px - 1, 8, px + 7, 11, fill=IRON_DARK, outline=OUT)
        r(d, px + 1, 6, px + 5, 8, fill=GOLD, outline=OUT)

    # Curved catenary wire from x=13..82 (y droops from 13 to 22)
    pts = []
    for x in range(13, 83):
        t = (x - 47.5) / 34.5
        y = int(round(22 - 9 * (t * t)))
        pts.append((x, y))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=OUT, width=2)

    # 5 warm hanging fairy-light bulbs evenly along the curve
    bulb_xs = [22, 35, 48, 61, 74]
    bulb_cols = [GOLD_LT, (255, 214, 176, 255), GOLD_LT, (255, 214, 176, 255), GOLD_LT]
    for bx, col in zip(bulb_xs, bulb_cols):
        t = (bx - 47.5) / 34.5
        by = int(round(22 - 9 * (t * t)))
        # Tiny socket
        r(d, bx - 1, by + 1, bx + 1, by + 3, fill=IRON_DARK, outline=OUT)
        # Glowing glass bulb
        d.ellipse([bx - 3, by + 3, bx + 3, by + 9], fill=col, outline=OUT)
        d.point((bx - 1, by + 5), fill=(255, 255, 255, 255))

    return im


def build_pagar_kayu_h():
    W, H = 64, 26
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r(d, 2, 21, W - 3, 25, fill=SHAD)
    # Two horizontal fence rails
    r(d, 2, 8, W - 3, 12, fill=WOOD_DARK, outline=OUT)
    r(d, 2, 16, W - 3, 20, fill=WOOD_DARK, outline=OUT)
    # 6 tidy vertical pickets with bright top highlights
    for px in range(3, W - 5, 10):
        r(d, px, 3, px + 7, 23, fill=WOOD_MID, outline=OUT)
        r(d, px + 1, 4, px + 6, 6, fill=WOOD_HI)
        r(d, px + 1, 7, px + 4, 21, fill=WOOD_LT)
    return im


def build_kotak_surat():
    W, H = 24, 40
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 34, 18, 39], fill=SHAD)
    # Wooden post
    r(d, 10, 18, 14, 37, fill=WOOD_MID, outline=OUT)
    r(d, 11, 19, 12, 36, fill=WOOD_LT)
    # Mailbox body
    r(d, 3, 7, 20, 20, fill=CORAL, outline=OUT)
    r(d, 4, 8, 19, 11, fill=(244, 134, 120, 255))
    # Mail slot & white label plate
    r(d, 6, 11, 17, 13, fill=OUT)
    r(d, 7, 15, 16, 18, fill=CREAM, outline=OUT)
    # Tiny raised mail flag on side
    r(d, 19, 6, 22, 12, fill=GOLD, outline=OUT)
    return im


def build_bunga_taman():
    W, H = 52, 28
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r(d, 3, 22, W - 4, 27, fill=SHAD)
    # Low stone planter border
    r(d, 2, 10, W - 3, 24, fill=STONE_L, outline=OUT)
    r(d, 3, 18, W - 4, 23, fill=STONE_D)
    # Soil & lush green foliage inside
    r(d, 5, 11, W - 6, 18, fill=SOIL, outline=OUT)
    for lx in range(6, W - 10, 7):
        d.ellipse([lx, 6, lx + 10, 17], fill=LEAF_MID, outline=OUT)
        d.ellipse([lx + 2, 7, lx + 7, 12], fill=LEAF_HI)
    # Vibrant flower clusters (pink, yellow, lavender)
    flowers = [
        (10, 8, PINK), (17, 11, YELLOW), (24, 7, LAVENDER),
        (31, 11, PINK), (38, 8, YELLOW), (43, 11, LAVENDER)
    ]
    for fx, fy, fcol in flowers:
        d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=fcol, outline=OUT)
        d.point((fx, fy), fill=CREAM)
    return im


def build_semak_lampu():
    W, H = 40, 30
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 22, W - 5, 29], fill=SHAD)
    # Rounded manicured bush
    d.ellipse([3, 7, 23, 26], fill=LEAF_DARK, outline=OUT)
    d.ellipse([16, 7, 36, 26], fill=LEAF_DARK, outline=OUT)
    d.ellipse([8, 3, 31, 24], fill=LEAF_MID, outline=OUT)
    d.ellipse([12, 5, 27, 15], fill=LEAF_HI)
    # 5 delicate fairy-light bulbs embedded in foliage
    for bx, by, bc in [(10, 15, GOLD_LT), (17, 9, CREAM), (24, 16, GOLD_LT), (29, 11, (255, 214, 176, 255)), (19, 19, GOLD_LT)]:
        r(d, bx - 1, by - 1, bx + 1, by + 1, fill=bc, outline=OUT)
    return im


def build_gazebo_taman():
    """96x80 cozy Indonesian wooden neighborhood gazebo with hanging golden lantern."""
    W, H = 96, 80
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Soft shadow beneath floor deck
    r(d, 6, 70, W - 7, 79, fill=SHAD)

    # Raised wooden deck platform + front step
    r(d, 8, 56, W - 9, 73, fill=WOOD_MID, outline=OUT)
    r(d, 10, 58, W - 11, 68, fill=WOOD_LT)
    r(d, 34, 70, 62, 76, fill=WOOD_HI, outline=OUT)  # entrance step

    # Back railing & built-in wooden bench inside gazebo
    r(d, 12, 46, W - 13, 56, fill=WOOD_DARK, outline=OUT)
    r(d, 14, 48, W - 15, 53, fill=WOOD_MID)
    r(d, 16, 54, W - 17, 61, fill=WOOD_HI, outline=OUT)  # bench seat

    # 4 corner support pillars
    for px in [10, W - 16]:
        r(d, px, 32, px + 6, 71, fill=WOOD_MID, outline=OUT)
        r(d, px + 1, 33, px + 3, 70, fill=WOOD_LT)
    # Side railings
    r(d, 10, 56, 24, 62, fill=WOOD_DARK, outline=OUT)
    r(d, W - 25, 56, W - 11, 62, fill=WOOD_DARK, outline=OUT)

    # Hanging golden lantern right under roof center!
    d.line([(48, 34), (48, 41)], fill=OUT, width=2)
    r(d, 44, 40, 52, 49, fill=GLASS, outline=OUT)
    r(d, 46, 42, 50, 47, fill=GOLD_LT)

    # Tiered Javanese/Indonesian terracotta gazebo roof (joglo-inspired!)
    d.polygon([(4, 35), (18, 15), (W - 19, 15), (W - 5, 35)], fill=ROOF_MID, outline=OUT)
    d.polygon([(18, 16), (48, 3), (W - 19, 16)], fill=ROOF_HI, outline=OUT)
    # Crisp roof tile lines & eaves trim (strictly inside trapezoidal roof edges!)
    for ry, inset in [(21, 16), (26, 12), (31, 8)]:
        d.line([(inset, ry), (W - 1 - inset, ry)], fill=ROOF_DARK, width=1)
    r(d, 4, 33, W - 5, 37, fill=WOOD_DARK, outline=OUT)
    r(d, 45, 0, 51, 5, fill=GOLD, outline=OUT)  # gold roof finial
    return im


def build_bangku_taman_hias():
    W, H = 56, 34
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r(d, 5, 27, W - 6, 33, fill=SHAD)
    # Wrought-iron legs & armrests
    r(d, 5, 11, 9, 30, fill=IRON_DARK, outline=OUT)
    r(d, W - 10, 11, W - 6, 30, fill=IRON_DARK, outline=OUT)
    # Wooden slatted backrest
    r(d, 7, 5, W - 8, 11, fill=WOOD_MID, outline=OUT)
    r(d, 8, 6, W - 9, 8, fill=WOOD_HI)
    r(d, 7, 12, W - 8, 17, fill=WOOD_MID, outline=OUT)
    r(d, 8, 13, W - 9, 15, fill=WOOD_LT)
    # Wooden seat
    r(d, 5, 18, W - 6, 25, fill=WOOD_LT, outline=OUT)
    r(d, 6, 19, W - 7, 21, fill=WOOD_HI)
    r(d, 6, 24, W - 7, 26, fill=WOOD_DARK)
    return im


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = [
        ('prop_lampu_taman_hias.png', build_lampu_taman_hias()),
        ('prop_lampu_pilar_masjid.png', build_lampu_pilar_masjid()),
        ('prop_lampu_hias_gantung.png', build_lampu_hias_gantung()),
        ('prop_pagar_kayu_h.png', build_pagar_kayu_h()),
        ('prop_kotak_surat.png', build_kotak_surat()),
        ('prop_bunga_taman.png', build_bunga_taman()),
        ('prop_semak_lampu.png', build_semak_lampu()),
        ('prop_gazebo_taman.png', build_gazebo_taman()),
        ('prop_bangku_taman_hias.png', build_bangku_taman_hias()),
    ]
    for fname, im in items:
        im.save(OUT_DIR / fname)

    # Magnified 2x QA contact sheet
    W, H = 960, 440
    sheet = Image.new('RGBA', (W, H), (34, 44, 62, 255))
    draw = ImageDraw.Draw(sheet)
    x, y, rh = 16, 16, 0
    for fname, im in items:
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        bw = max(big.width + 24, 130)
        if x + bw > W - 16:
            x = 16
            y += rh + 30
            rh = 0
        draw.rectangle([x, y, x + big.width + 8, y + big.height + 8], fill=(94, 132, 82, 255), outline=(220, 232, 242, 255))
        sheet.alpha_composite(big, (x + 4, y + 4))
        draw.text((x, y + big.height + 10), fname.replace('prop_', '').replace('.png', ''), fill=(244, 248, 252, 255))
        x += bw
        rh = max(rh, big.height + 24)
    sheet.save(QA_PATH)
    print(f'Generated {len(items)} neighborhood decor & night lamp props -> {QA_PATH}')


if __name__ == '__main__':
    main()
