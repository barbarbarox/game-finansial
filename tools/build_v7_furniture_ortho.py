#!/usr/bin/env python3
"""
build_v7_furniture_ortho.py — Rebuilds ALL isometric/misaligned furniture into crisp 2D RPG
3/4 Top-Down Straight Orthographic pixel art (facing straight south/front or strict cardinal
sides, NEVER 45-degree diagonal), cleans magenta outline fringes across all existing assets,
and generates all new interior furniture for Gym, Masjid, Hunian (Kos/Apartemen), Kampus, and Kantor!

Every sprite uses the native Life Journey cozy pixel-art style:
  - Crisp 2px dark-navy (#121A2E) exterior outline
  - Clean 3/4 top surface + straight vertical front face (horizontal top/bottom edges!)
  - Rich pixel shading, wood grain, glass highlights, zero partial alpha, zero magenta fringe.
"""

import os
import glob
import numpy as np
from PIL import Image, ImageDraw

GAME = '/home/abarox/Desktop/prototipe web statis game/game'
FURN = os.path.join(GAME, 'assets', 'furniture')
SCRATCH = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch'
os.makedirs(SCRATCH, exist_ok=True)

# Native cozy RPG palette
OUTLINE   = (18, 26, 46, 255)
CREAM_HI  = (251, 246, 234, 255)
CREAM     = (247, 238, 218, 255)
CREAM_SH  = (224, 206, 174, 255)
CREAM_DK  = (188, 168, 136, 255)
WOOD_HI   = (208, 168, 124, 255)
WOOD      = (166, 118, 78, 255)
WOOD_SH   = (124, 82, 52, 255)
WOOD_DK   = (84, 54, 36, 255)
STEEL_HI  = (216, 224, 234, 255)
STEEL     = (158, 168, 184, 255)
STEEL_SH  = (106, 118, 136, 255)
DARK_MT   = (46, 56, 78, 255)
DARK_MT2  = (30, 38, 56, 255)
GLASS_HI  = (214, 242, 252, 255)
GLASS     = (148, 206, 232, 255)
GLASS_SH  = (98, 158, 196, 255)
GOLD_HI   = (246, 212, 116, 255)
GOLD      = (217, 164, 65, 255)
GOLD_SH   = (168, 116, 42, 255)
GREEN_HI  = (146, 192, 132, 255)
GREEN     = (88, 146, 92, 255)
GREEN_DK  = (48, 96, 62, 255)
EMERALD   = (42, 122, 92, 255)
EMERALD_D = (26, 82, 62, 255)
RED_HI    = (228, 108, 88, 255)
RED       = (192, 76, 60, 255)
RED_DK    = (142, 48, 42, 255)
BLUE_HI   = (112, 168, 226, 255)
BLUE      = (64, 116, 182, 255)
BLUE_DK   = (40, 72, 124, 255)
PINK_HI   = (248, 214, 226, 255)
PINK      = (226, 168, 192, 255)
PINK_SH   = (186, 124, 152, 255)
PURPLE_HI = (168, 114, 228, 255)
PURPLE    = (102, 58, 168, 255)
PURPLE_DK = (52, 30, 92, 255)
CYAN_GLOW = (94, 236, 246, 255)
ORANGE_HI = (248, 162, 78, 255)
ORANGE    = (222, 114, 46, 255)


def new_px(w, h):
    """Create a 1x pixel canvas (designed at half-res then 2x nearest-upscaled for chunky authentic RPG pixels!)."""
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save_px(img_half, rel_path, scale=2):
    """Upscale crisp pixel canvas by integer nearest-neighbor and save."""
    full = img_half.resize((img_half.width * scale, img_half.height * scale), Image.Resampling.NEAREST)
    dst = os.path.join(FURN, rel_path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    full.save(dst, 'PNG', optimize=True)
    # Also update matching _v4 or _v6 copy if present so old references never show stale isometric art!
    base, ext = os.path.splitext(dst)
    for suf in ['_v4', '_v6']:
        alt = f'{base}{suf}{ext}'
        if os.path.exists(alt):
            full.save(alt, 'PNG', optimize=True)
    return dst


def box_34(d, x0, y0, x1, y1, top_h, top_c, front_c, sh_c=None, outline=OUTLINE):
    """Draw a crisp straight 3/4 orthographic box: top face + straight vertical front face + 1px outline."""
    d.rectangle([x0, y0, x1, y1], fill=front_c, outline=outline)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + top_h], fill=top_c)
    d.line([x0 + 1, y0 + top_h + 1, x1 - 1, y0 + top_h + 1], fill=outline)
    if sh_c:
        d.rectangle([x0 + 1, y1 - 2, x1 - 1, y1 - 1], fill=sh_c)


# ═══════════════════════════════════════════════════════════════════════════
# PART 1: HOME FURNITURE (Straight 3/4 Orthographic Fixes)
# ═══════════════════════════════════════════════════════════════════════════

def build_home_furniture():
    # 1. Kulkas 2 Pintu (64x96 -> half 32x48) — STRAIGHT FRONT facing south!
    im = new_px(32, 48); d = ImageDraw.Draw(im)
    box_34(d, 4, 3, 27, 45, top_h=6, top_c=CREAM_HI, front_c=CREAM, sh_c=CREAM_DK)
    # Subtle side bevel highlights
    d.line([5, 10, 5, 44], fill=CREAM_HI)
    d.line([26, 10, 26, 44], fill=CREAM_SH)
    # Freezer / Fridge horizontal divider
    d.line([5, 22, 26, 22], fill=OUTLINE)
    d.line([5, 23, 26, 23], fill=CREAM_HI)
    # Handles on left side of both doors (clean metallic)
    d.rectangle([7, 13, 8, 19], fill=STEEL_SH, outline=OUTLINE)
    d.rectangle([7, 26, 8, 36], fill=STEEL_SH, outline=OUTLINE)
    # Cute magnet note on upper door
    d.rectangle([18, 13, 22, 17], fill=BLUE_HI, outline=OUTLINE)
    d.point((20, 14), fill=RED)
    # Feet
    d.rectangle([6, 45, 9, 47], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([22, 45, 25, 47], fill=DARK_MT, outline=OUTLINE)
    save_px(im, 'home/furn_kulkas.png')

    # 2. Kompor & Counter Dapur (96x64 -> half 48x32) — STRAIGHT FRONT!
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 6, 45, 30, top_h=9, top_c=GREEN_HI, front_c=WOOD, sh_c=WOOD_DK)
    # Cabinet doors below
    d.rectangle([5, 18, 16, 27], fill=WOOD_SH, outline=WOOD_DK)
    d.rectangle([18, 18, 29, 27], fill=WOOD_SH, outline=WOOD_DK)
    d.rectangle([32, 18, 42, 27], fill=GREEN, outline=GREEN_DK)
    d.point((14, 22), fill=GOLD); d.point((20, 22), fill=GOLD); d.point((34, 22), fill=GOLD)
    # 2-burner gas stove on left counter
    d.rectangle([5, 7, 27, 15], fill=CREAM, outline=OUTLINE)
    d.rectangle([7, 9, 14, 13], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([17, 9, 24, 13], fill=DARK_MT, outline=OUTLINE)
    d.point((10, 11), fill=BLUE_HI); d.point((20, 11), fill=BLUE_HI)
    d.point((9, 15), fill=DARK_MT); d.point((22, 15), fill=DARK_MT)
    # Rice cooker on right counter
    d.rectangle([33, 4, 42, 13], fill=CREAM_HI, outline=OUTLINE)
    d.rectangle([34, 4, 41, 6], fill=WOOD, outline=OUTLINE)
    d.rectangle([36, 9, 39, 11], fill=RED)
    save_px(im, 'home/furn_kompor_counter.png')

    # 3. Wastafel Dapur (96x64 -> half 48x32) — STRAIGHT FRONT!
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 6, 45, 30, top_h=9, top_c=STEEL_HI, front_c=WOOD, sh_c=WOOD_DK)
    # Steel sink basin
    d.rectangle([7, 8, 26, 14], fill=STEEL_SH, outline=OUTLINE)
    d.rectangle([9, 9, 24, 13], fill=GLASS_SH)
    # Faucet centered behind sink
    d.rectangle([15, 3, 18, 8], fill=STEEL_HI, outline=OUTLINE)
    d.point((16, 9), fill=CYAN_GLOW)
    # Drying tray on right
    d.rectangle([30, 8, 42, 14], fill=STEEL, outline=STEEL_SH)
    for lx in range(32, 41, 2):
        d.line([lx, 9, lx, 13], fill=STEEL_HI)
    # Under-sink cabinets
    d.rectangle([6, 18, 22, 27], fill=WOOD_SH, outline=WOOD_DK)
    d.rectangle([25, 18, 41, 27], fill=WOOD_SH, outline=WOOD_DK)
    d.point((20, 22), fill=GOLD); d.point((27, 22), fill=GOLD)
    save_px(im, 'home/furn_wastafel_dapur.png')

    # 4. Karpet Ruang Tamu (128x96 -> half 64x48) — STRAIGHT FLAT FLOOR RUG!
    im = new_px(64, 48); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 60, 44], fill=CREAM_SH, outline=WOOD_SH)
    d.rectangle([6, 6, 57, 41], fill=CREAM, outline=GOLD)
    d.rectangle([10, 10, 53, 37], fill=(214, 184, 142, 255), outline=RED)
    # Warm Indonesian woven motif center
    d.rectangle([18, 16, 45, 31], fill=CREAM_HI, outline=GOLD_SH)
    d.rectangle([26, 20, 37, 27], fill=RED, outline=GOLD)
    # Tassel fringe on left & right edges
    for ty in range(5, 43, 3):
        d.line([1, ty, 3, ty], fill=CREAM_HI)
        d.line([60, ty, 62, ty], fill=CREAM_HI)
    save_px(im, 'home/furn_karpet_tamu.png')

    # 5. Sofa 3 Dudukan — BACK-FACING variant (faces UP toward the TV!) (128x64 -> half 64x32)
    im = new_px(64, 32); d = ImageDraw.Draw(im)
    # Wooden feet at bottom
    d.rectangle([5, 27, 9, 30], fill=WOOD_DK, outline=OUTLINE)
    d.rectangle([54, 27, 58, 30], fill=WOOD_DK, outline=OUTLINE)
    # Backrest facing viewer (viewer sees back of sofa because sofa faces TV above!)
    box_34(d, 3, 5, 60, 27, top_h=5, top_c=GREEN_HI, front_c=GREEN, sh_c=GREEN_DK)
    # 3 cushion top creases visible along top ridge
    d.line([22, 6, 22, 10], fill=GREEN_DK)
    d.line([41, 6, 41, 10], fill=GREEN_DK)
    # Armrest caps on left & right
    d.rectangle([3, 9, 9, 27], fill=GREEN_HI, outline=OUTLINE)
    d.rectangle([54, 9, 60, 27], fill=GREEN_HI, outline=OUTLINE)
    d.rectangle([4, 15, 8, 26], fill=GREEN)
    d.rectangle([55, 15, 59, 26], fill=GREEN)
    save_px(im, 'home/furn_sofa_3dudukan_back.png')

    # 6. Real Bak Mandi (64x64 -> half 32x32) — replaces mis-labeled dish rack!
    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 4, 29, 29, top_h=12, top_c=CREAM_HI, front_c=(120, 176, 212, 255), sh_c=BLUE_DK)
    # Water inside bak mandi
    d.rectangle([5, 6, 26, 14], fill=GLASS, outline=BLUE)
    d.line([7, 8, 16, 8], fill=GLASS_HI)
    d.line([12, 11, 22, 11], fill=GLASS_HI)
    # Tile lines on front face
    for tx in range(7, 28, 5):
        d.line([tx, 17, tx, 28], fill=BLUE)
    d.line([3, 22, 28, 22], fill=BLUE)
    # Cute plastic gayung (water scoop) resting on rim
    d.rectangle([20, 3, 25, 7], fill=RED_HI, outline=OUTLINE)
    d.line([25, 5, 29, 5], fill=RED_HI)
    save_px(im, 'home/furn_bak_mandi.png')

    # 7. Real Rak Piring Dinding (64x48 -> half 32x24) — replaces mis-labeled window!
    im = new_px(32, 24); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 29, 21], fill=WOOD_SH, outline=OUTLINE)
    d.rectangle([4, 4, 27, 19], fill=WOOD_DK)
    d.rectangle([4, 11, 27, 13], fill=WOOD_HI)
    # Stacked clean white plates & bowls
    for px in range(6, 25, 4):
        d.ellipse([px, 5, px + 3, 10], fill=CREAM_HI, outline=STEEL_SH)
    for bx in [6, 13, 20]:
        d.rectangle([bx, 15, bx + 5, 19], fill=GREEN_HI, outline=OUTLINE)
    save_px(im, 'home/furn_rak_piring.png')
    save_px(im, 'home/furn_rak_piring_dinding_v6.png')

    # 8. Clean Toilet (32x48 -> half 16x24) — Straight front!
    im = new_px(16, 24); d = ImageDraw.Draw(im)
    d.rectangle([3, 2, 12, 10], fill=CREAM_HI, outline=OUTLINE)
    d.rectangle([4, 3, 11, 5], fill=CREAM)
    d.rectangle([10, 4, 11, 5], fill=STEEL)
    d.rounded_rectangle([3, 10, 12, 19], radius=3, fill=CREAM_HI, outline=OUTLINE)
    d.ellipse([5, 12, 10, 17], fill=GLASS_HI, outline=STEEL)
    d.rectangle([5, 19, 10, 22], fill=CREAM_SH, outline=OUTLINE)
    save_px(im, 'home/furn_toilet.png')

    # 9. Wastafel Cermin (64x80 -> half 32x40) — Straight front!
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    # Mirror on wall above
    d.rectangle([7, 2, 24, 19], fill=GLASS_HI, outline=WOOD_DK)
    d.rectangle([9, 4, 22, 17], fill=GLASS)
    d.line([11, 6, 16, 11], fill=CREAM_HI)
    d.line([15, 6, 20, 11], fill=CREAM_HI)
    # Porcelain sink below
    box_34(d, 5, 22, 26, 33, top_h=5, top_c=CREAM_HI, front_c=CREAM, sh_c=CREAM_DK)
    d.rectangle([8, 23, 23, 26], fill=GLASS_SH, outline=STEEL)
    d.rectangle([14, 20, 17, 23], fill=STEEL_HI, outline=OUTLINE)
    d.rectangle([12, 33, 19, 38], fill=CREAM_SH, outline=OUTLINE)
    save_px(im, 'home/furn_wastafel_cermin.png')


# ═══════════════════════════════════════════════════════════════════════════
# PART 2: SCHOOL, MINIMARKET, KOSMETIK, SPBU, GAME CENTER (Straight Ortho!)
# ═══════════════════════════════════════════════════════════════════════════

def build_existing_shop_furniture():
    # --- SCHOOL ---
    # Papan Tulis (128x48 -> half 64x24)
    im = new_px(64, 24); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 61, 20], fill=WOOD, outline=OUTLINE)
    d.rectangle([5, 5, 58, 17], fill=GREEN_DK, outline=WOOD_DK)
    # Chalk scribbles
    d.line([9, 8, 24, 8], fill=CREAM_HI); d.line([9, 11, 32, 11], fill=CREAM)
    d.line([40, 8, 52, 8], fill=GOLD_HI); d.line([40, 12, 49, 12], fill=CREAM)
    # Chalk ledge
    d.rectangle([12, 19, 51, 22], fill=WOOD_HI, outline=OUTLINE)
    d.rectangle([20, 18, 25, 20], fill=CREAM_HI)
    d.rectangle([38, 18, 43, 20], fill=RED_HI)
    save_px(im, 'school/furn_papan_tulis.png')

    # Papan Pengumuman (96x48 -> half 48x24)
    im = new_px(48, 24); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 45, 21], fill=WOOD, outline=OUTLINE)
    d.rectangle([4, 4, 43, 19], fill=(198, 152, 98, 255), outline=WOOD_DK)
    for rx, ry, rw, rh, col in [(6, 6, 10, 11, CREAM_HI), (19, 6, 12, 8, BLUE_HI), (33, 6, 8, 11, GOLD_HI), (19, 15, 11, 3, RED_HI)]:
        d.rectangle([rx, ry, rx + rw, ry + rh], fill=col, outline=WOOD_DK)
        d.point((rx + rw // 2, ry + 1), fill=RED)
    save_px(im, 'school/furn_papan_pengumuman.png')

    # Counter Kantin (128x64 -> half 64x32)
    im = new_px(64, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 10, 61, 30, top_h=7, top_c=CREAM_HI, front_c=WOOD, sh_c=WOOD_DK)
    # Glass food showcase on top
    d.rectangle([6, 3, 57, 13], fill=GLASS, outline=OUTLINE)
    d.rectangle([8, 5, 55, 11], fill=GLASS_HI)
    # Trays of warm Indonesian snacks/food inside
    for fx, col in [(10, GOLD), (22, ORANGE), (34, RED_HI), (46, GREEN_HI)]:
        d.rectangle([fx, 8, fx + 8, 11], fill=col, outline=WOOD_DK)
    # Decorative counter stripes
    d.rectangle([5, 20, 58, 27], fill=WOOD_SH, outline=WOOD_DK)
    for px in range(13, 56, 10):
        d.line([px, 20, px, 27], fill=WOOD_DK)
    save_px(im, 'school/furn_counter_kantin.png')
    save_px(im, 'school/furn_counter_kantin_etalase.png')

    # Kulkas Minuman (64x96 -> half 32x48)
    im = new_px(32, 48); d = ImageDraw.Draw(im)
    box_34(d, 4, 3, 27, 46, top_h=5, top_c=STEEL_HI, front_c=STEEL, sh_c=STEEL_SH)
    d.rectangle([6, 10, 25, 36], fill=GLASS_HI, outline=OUTLINE)
    for ry, cols in [(13, [BLUE_HI, RED_HI, GREEN_HI, GOLD_HI]), (20, [ORANGE, BLUE, GREEN, RED]), (27, [CREAM_HI, BLUE_HI, GOLD, ORANGE_HI])]:
        d.line([7, ry + 4, 24, ry + 4], fill=STEEL_SH)
        for i, c in enumerate(cols):
            d.rectangle([8 + i * 4, ry, 10 + i * 4, ry + 3], fill=c)
    d.rectangle([7, 38, 24, 43], fill=DARK_MT, outline=OUTLINE)
    save_px(im, 'school/furn_kulkas_minuman.png')

    # Rak Buku Perpus & Kelas (64x96 -> half 32x48)
    im = new_px(32, 48); d = ImageDraw.Draw(im)
    box_34(d, 2, 2, 29, 46, top_h=5, top_c=WOOD_HI, front_c=WOOD, sh_c=WOOD_DK)
    book_cols = [RED, BLUE, GOLD, GREEN, PURPLE_HI, ORANGE, RED_HI, BLUE_HI]
    for sy in [10, 19, 28, 37]:
        d.rectangle([4, sy, 27, sy + 7], fill=WOOD_DK)
        for i in range(7):
            bx = 5 + i * 3
            bh = 5 + (i + sy) % 2
            d.rectangle([bx, sy + 7 - bh, bx + 2, sy + 6], fill=book_cols[(i + sy) % len(book_cols)])
    save_px(im, 'school/furn_rak_buku_kelas.png')
    save_px(im, 'school/furn_rak_buku_perpus.png')

    # Meja Baca / Meja Guru / Meja Kantin (96x64 -> half 48x32)
    for name, top_c, leg_c, extras in [
        ('school/furn_meja_baca.png', WOOD_HI, WOOD_SH, 'books'),
        ('school/furn_meja_guru.png', WOOD, WOOD_DK, 'teacher'),
        ('school/furn_meja_kantin.png', CREAM_SH, WOOD, 'canteen'),
        ('school/furn_meja_kantin_panjang.png', CREAM_SH, WOOD, 'canteen'),
    ]:
        im = new_px(48, 32); d = ImageDraw.Draw(im)
        # Legs
        d.rectangle([5, 18, 8, 29], fill=leg_c, outline=OUTLINE)
        d.rectangle([39, 18, 42, 29], fill=leg_c, outline=OUTLINE)
        if extras == 'teacher':
            d.rectangle([9, 18, 38, 27], fill=WOOD_SH, outline=OUTLINE)
        box_34(d, 3, 6, 44, 20, top_h=10, top_c=top_c, front_c=WOOD_SH)
        if extras == 'books':
            d.rectangle([9, 8, 17, 14], fill=CREAM_HI, outline=OUTLINE)
            d.rectangle([30, 9, 37, 13], fill=BLUE_HI, outline=OUTLINE)
        elif extras == 'teacher':
            d.rectangle([8, 8, 18, 14], fill=CREAM_HI, outline=OUTLINE)
            d.rectangle([34, 7, 40, 13], fill=RED, outline=OUTLINE)
        elif extras == 'canteen':
            d.rectangle([20, 8, 27, 13], fill=RED_HI, outline=OUTLINE)
        save_px(im, name)

    # Bangku Kantin & Tunggu (96x32 -> half 48x16)
    im = new_px(48, 16); d = ImageDraw.Draw(im)
    d.rectangle([6, 9, 9, 14], fill=WOOD_DK, outline=OUTLINE)
    d.rectangle([38, 9, 41, 14], fill=WOOD_DK, outline=OUTLINE)
    box_34(d, 3, 3, 44, 10, top_h=4, top_c=WOOD_HI, front_c=WOOD)
    save_px(im, 'school/furn_bangku_kantin.png')
    save_px(im, 'school/furn_bangku_tunggu.png')

    # --- MINIMARKET ---
    # Rak Gondola (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 2, 45, 30, top_h=4, top_c=STEEL_HI, front_c=STEEL, sh_c=STEEL_SH)
    prod_cols = [RED_HI, BLUE_HI, GOLD_HI, GREEN_HI, ORANGE_HI, PINK]
    for ry in [8, 15, 22]:
        d.rectangle([4, ry, 43, ry + 5], fill=DARK_MT)
        d.line([4, ry + 5, 43, ry + 5], fill=CREAM_HI)
        for i in range(9):
            px = 5 + i * 4
            d.rectangle([px, ry + 1, px + 3, ry + 4], fill=prod_cols[(i + ry) % len(prod_cols)])
    save_px(im, 'minimarket/furn_rak_gondola.png')

    # Kulkas Minuman Besar (96x96 -> half 48x48)
    im = new_px(48, 48); d = ImageDraw.Draw(im)
    box_34(d, 3, 3, 44, 46, top_h=5, top_c=STEEL_HI, front_c=STEEL, sh_c=STEEL_SH)
    # 2 straight glass doors
    for gx0, gx1 in [(5, 22), (25, 42)]:
        d.rectangle([gx0, 10, gx1, 36], fill=GLASS_HI, outline=OUTLINE)
        for ry in [13, 20, 27]:
            d.line([gx0 + 1, ry + 4, gx1 - 1, ry + 4], fill=STEEL_SH)
            for i in range(4):
                c = prod_cols[(i + ry + gx0) % len(prod_cols)]
                d.rectangle([gx0 + 2 + i * 4, ry, gx0 + 4 + i * 4, ry + 3], fill=c)
    d.rectangle([6, 38, 41, 43], fill=DARK_MT, outline=OUTLINE)
    save_px(im, 'minimarket/furn_kulkas_minuman_besar.png')

    # Kasir Counter Minimarket (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 8, 45, 30, top_h=8, top_c=CREAM_HI, front_c=BLUE, sh_c=BLUE_DK)
    d.rectangle([3, 18, 44, 21], fill=RED_HI)
    # POS register monitor straight on counter
    d.rectangle([28, 3, 39, 11], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([30, 5, 37, 9], fill=CYAN_GLOW)
    d.rectangle([31, 11, 36, 14], fill=STEEL_SH, outline=OUTLINE)
    # Small candy rack on left
    d.rectangle([6, 10, 20, 14], fill=GOLD_HI, outline=OUTLINE)
    save_px(im, 'minimarket/furn_kasir_counter.png')

    # Vertical Minimarket Racks (64x80 -> half 32x40)
    for fname, accent in [
        ('minimarket/furn_rak_alat_tulis.png', BLUE_HI),
        ('minimarket/furn_rak_mie_instan.png', ORANGE_HI),
        ('minimarket/furn_rak_dinding_snack.png', RED_HI),
    ]:
        im = new_px(32, 40); d = ImageDraw.Draw(im)
        box_34(d, 3, 2, 28, 38, top_h=4, top_c=accent, front_c=STEEL, sh_c=STEEL_SH)
        for ry in [8, 16, 24, 31]:
            d.rectangle([5, ry, 26, ry + 5], fill=DARK_MT)
            for i in range(5):
                c = prod_cols[(i + ry) % len(prod_cols)]
                d.rectangle([6 + i * 4, ry + 1, 8 + i * 4, ry + 4], fill=c)
        save_px(im, fname)

    # Rak Roti (64x64 -> half 32x32)
    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 3, 3, 28, 30, top_h=5, top_c=WOOD_HI, front_c=WOOD, sh_c=WOOD_DK)
    for ry in [10, 18]:
        d.rectangle([5, ry, 26, ry + 5], fill=WOOD_DK)
        for bx in [6, 13, 20]:
            d.rounded_rectangle([bx, ry + 1, bx + 5, ry + 4], radius=1, fill=GOLD_HI, outline=WOOD_SH)
    save_px(im, 'minimarket/furn_rak_roti.png')

    # Etalase Makanan Siap Saji (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 10, 45, 30, top_h=6, top_c=STEEL_HI, front_c=RED, sh_c=RED_DK)
    d.rectangle([6, 4, 41, 14], fill=GLASS_HI, outline=OUTLINE)
    for bx in [9, 19, 29]:
        d.rectangle([bx, 8, bx + 7, 12], fill=ORANGE_HI, outline=WOOD_DK)
    save_px(im, 'minimarket/furn_etalase_makanan_siap_saji.png')

    # Keranjang Belanja (32x32 -> half 16x16) — ACTUAL red shopping baskets!
    im = new_px(16, 16); d = ImageDraw.Draw(im)
    d.rectangle([3, 6, 12, 14], fill=RED, outline=OUTLINE)
    d.rectangle([4, 4, 11, 8], fill=RED_HI, outline=OUTLINE)
    d.line([5, 3, 10, 3], fill=STEEL_HI)
    for x in [5, 8, 10]:
        d.line([x, 9, x, 13], fill=RED_DK)
    save_px(im, 'minimarket/furn_keranjang_belanja.png')

    # Mesin Fotokopi (64x64 -> half 32x32) — straight front!
    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 4, 5, 27, 30, top_h=7, top_c=CREAM_HI, front_c=STEEL_HI, sh_c=STEEL_SH)
    d.rectangle([6, 6, 20, 10], fill=STEEL, outline=OUTLINE)
    d.rectangle([22, 6, 26, 9], fill=DARK_MT)
    d.point((24, 7), fill=GREEN_HI)
    d.rectangle([8, 16, 23, 21], fill=CREAM, outline=STEEL_SH)
    d.rectangle([8, 23, 23, 27], fill=CREAM, outline=STEEL_SH)
    save_px(im, 'minimarket/furn_mesin_fotokopi.png')

    # --- KOSMETIK ---
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 10, 45, 30, top_h=6, top_c=PINK_HI, front_c=PINK, sh_c=PINK_SH)
    d.rectangle([5, 4, 42, 14], fill=GLASS_HI, outline=GOLD)
    for i, c in enumerate([PINK, RED_HI, GOLD_HI, PURPLE_HI, CREAM_HI, PINK_HI]):
        d.rectangle([8 + i * 5, 7, 11 + i * 5, 12], fill=c, outline=OUTLINE)
    save_px(im, 'kosmetik/furn_etalase_kaca.png')

    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 3, 9, 28, 30, top_h=7, top_c=CREAM_HI, front_c=PINK, sh_c=PINK_SH)
    d.rectangle([16, 4, 25, 11], fill=CREAM_HI, outline=OUTLINE)
    d.rectangle([18, 6, 23, 9], fill=GLASS)
    d.rectangle([6, 18, 25, 26], fill=PINK_HI, outline=GOLD)
    save_px(im, 'kosmetik/furn_kasir_kecil.png')

    im = new_px(32, 32); d = ImageDraw.Draw(im)
    # Illuminated vanity mirror + table
    d.ellipse([8, 2, 23, 16], fill=GLASS_HI, outline=GOLD)
    d.ellipse([10, 4, 21, 14], fill=GLASS)
    d.point((10, 4), fill=CREAM_HI); d.point((21, 4), fill=CREAM_HI); d.point((10, 14), fill=CREAM_HI); d.point((21, 14), fill=CREAM_HI)
    box_34(d, 4, 16, 27, 26, top_h=5, top_c=CREAM_HI, front_c=PINK_HI, sh_c=PINK_SH)
    d.rectangle([5, 26, 8, 30], fill=CREAM_SH, outline=OUTLINE)
    d.rectangle([23, 26, 26, 30], fill=CREAM_SH, outline=OUTLINE)
    save_px(im, 'kosmetik/furn_meja_cermin.png')

    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 3, 2, 28, 38, top_h=4, top_c=PINK_HI, front_c=CREAM, sh_c=CREAM_DK)
    for ry in [8, 16, 24, 31]:
        d.rectangle([5, ry, 26, ry + 5], fill=PINK_SH)
        for i, c in enumerate([PINK_HI, RED_HI, GOLD_HI, CREAM_HI, PURPLE_HI]):
            d.rectangle([6 + i * 4, ry + 1, 8 + i * 4, ry + 4], fill=c)
    save_px(im, 'kosmetik/furn_rak_dinding_kosmetik.png')

    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 3, 8, 28, 28, top_h=7, top_c=PINK_HI, front_c=PINK, sh_c=PINK_SH)
    d.rectangle([4, 16, 27, 22], fill=PINK_HI, outline=PINK_SH)
    d.rectangle([5, 28, 8, 30], fill=GOLD_SH, outline=OUTLINE)
    d.rectangle([23, 28, 26, 30], fill=GOLD_SH, outline=OUTLINE)
    save_px(im, 'kosmetik/furn_sofa_tunggu.png')

    im = new_px(16, 24); d = ImageDraw.Draw(im)
    box_34(d, 2, 5, 13, 20, top_h=6, top_c=PINK_HI, front_c=PINK, sh_c=PINK_SH)
    d.rectangle([3, 20, 5, 22], fill=GOLD_SH, outline=OUTLINE)
    d.rectangle([10, 20, 12, 22], fill=GOLD_SH, outline=OUTLINE)
    save_px(im, 'kosmetik/furn_kursi_tunggu.png')

    # --- SPBU ---
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 6, 3, 25, 38, top_h=5, top_c=RED_HI, front_c=CREAM_HI, sh_c=STEEL)
    d.rectangle([6, 8, 25, 15], fill=RED, outline=OUTLINE)
    d.rectangle([9, 10, 22, 13], fill=DARK_MT)
    d.line([11, 11, 20, 11], fill=GREEN_HI)
    d.rectangle([6, 26, 25, 37], fill=RED, outline=OUTLINE)
    # Fuel nozzle on right side
    d.line([26, 14, 28, 18, 28, 28, 26, 30], fill=DARK_MT, width=2)
    save_px(im, 'spbu/furn_dispenser_bbm.png')

    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 5, 45, 30, top_h=6, top_c=RED_HI, front_c=CREAM_HI, sh_c=STEEL)
    d.rectangle([5, 12, 42, 21], fill=GLASS_HI, outline=OUTLINE)
    d.rectangle([5, 22, 42, 29], fill=RED, outline=OUTLINE)
    d.rectangle([6, 23, 41, 25], fill=BLUE)
    save_px(im, 'spbu/furn_kiosk_spbu.png')

    im = new_px(32, 32); d = ImageDraw.Draw(im)
    box_34(d, 3, 3, 28, 30, top_h=4, top_c=BLUE, front_c=STEEL, sh_c=STEEL_SH)
    for ry in [9, 16, 23]:
        d.rectangle([5, ry, 26, ry + 5], fill=DARK_MT)
        for i, c in enumerate([GOLD_HI, RED_HI, BLUE_HI, GREEN_HI, ORANGE_HI]):
            d.rectangle([6 + i * 4, ry + 1, 8 + i * 4, ry + 4], fill=c)
    save_px(im, 'spbu/furn_rak_oli.png')

    # Actual SPBU Waiting Bench (64x32 -> half 32x16) — replaces mis-labeled baskets!
    im = new_px(32, 16); d = ImageDraw.Draw(im)
    d.rectangle([4, 9, 7, 14], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([24, 9, 27, 14], fill=DARK_MT, outline=OUTLINE)
    box_34(d, 2, 3, 29, 10, top_h=4, top_c=STEEL_HI, front_c=RED)
    save_px(im, 'spbu/furn_bangku_spbu.png')

    # --- GAME CENTER ---
    for fname, body_c, trim_c, screen_c in [
        ('game_center/furn_arcade_a.png', PURPLE, CYAN_GLOW, (64, 188, 248, 255)),
        ('game_center/furn_arcade_b.png', BLUE_DK, ORANGE_HI, (248, 122, 178, 255)),
    ]:
        im = new_px(32, 48); d = ImageDraw.Draw(im)
        box_34(d, 5, 2, 26, 46, top_h=4, top_c=trim_c, front_c=body_c, sh_c=PURPLE_DK)
        # Marquee header
        d.rectangle([7, 7, 24, 11], fill=trim_c, outline=OUTLINE)
        # Glowing CRT screen straight front!
        d.rectangle([7, 13, 24, 26], fill=DARK_MT2, outline=OUTLINE)
        d.rectangle([9, 15, 22, 24], fill=screen_c)
        d.rectangle([11, 17, 15, 20], fill=GOLD_HI)
        d.rectangle([17, 20, 20, 22], fill=CREAM_HI)
        # Control deck + joystick + buttons
        d.rectangle([5, 27, 26, 32], fill=DARK_MT, outline=OUTLINE)
        d.point((10, 29), fill=RED_HI); d.point((16, 29), fill=GOLD_HI); d.point((19, 29), fill=CYAN_GLOW); d.point((22, 29), fill=GREEN_HI)
        # Coin door
        d.rectangle([11, 35, 20, 42], fill=DARK_MT2, outline=STEEL_SH)
        d.point((14, 38), fill=RED_HI); d.point((17, 38), fill=RED_HI)
        save_px(im, fname)

    # Mesin Capit (64x96 -> half 32x48)
    im = new_px(32, 48); d = ImageDraw.Draw(im)
    box_34(d, 4, 2, 27, 46, top_h=5, top_c=CYAN_GLOW, front_c=BLUE, sh_c=BLUE_DK)
    d.rectangle([6, 9, 25, 28], fill=GLASS_HI, outline=OUTLINE)
    # Claw hanging from top
    d.line([15, 10, 15, 16], fill=STEEL_SH)
    d.line([13, 18, 15, 16, 17, 18], fill=STEEL_SH)
    # Cute plushies at bottom of glass case
    for px, c in [(8, PINK), (13, GOLD_HI), (18, GREEN_HI), (21, RED_HI)]:
        d.ellipse([px, 22, px + 4, 27], fill=c, outline=OUTLINE)
    d.rectangle([6, 30, 25, 44], fill=PINK, outline=OUTLINE)
    d.rectangle([16, 34, 23, 41], fill=DARK_MT2, outline=OUTLINE)
    save_px(im, 'game_center/furn_mesin_capit.png')

    # TV Besar Cinema (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 44, 25], fill=DARK_MT2, outline=OUTLINE)
    d.rectangle([5, 5, 42, 23], fill=BLUE_DK)
    d.rectangle([7, 7, 40, 21], fill=BLUE)
    # Bright action film glow
    d.ellipse([18, 9, 30, 19], fill=CYAN_GLOW)
    d.rectangle([16, 25, 31, 29], fill=DARK_MT, outline=OUTLINE)
    save_px(im, 'game_center/furn_tv_besar.png')

    # Sofa Nonton — straight back-facing facing TV! (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 3, 6, 44, 28, top_h=5, top_c=PURPLE_HI, front_c=PURPLE, sh_c=PURPLE_DK)
    d.rectangle([3, 9, 8, 28], fill=PURPLE_HI, outline=OUTLINE)
    d.rectangle([39, 9, 44, 28], fill=PURPLE_HI, outline=OUTLINE)
    d.line([17, 7, 17, 11], fill=PURPLE_DK); d.line([30, 7, 30, 11], fill=PURPLE_DK)
    save_px(im, 'game_center/furn_sofa_nonton.png')

    # Counter Kafe Game Center (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 8, 45, 30, top_h=8, top_c=WOOD_HI, front_c=DARK_MT, sh_c=DARK_MT2)
    d.line([3, 18, 44, 18], fill=CYAN_GLOW)
    d.rectangle([8, 4, 16, 12], fill=STEEL_HI, outline=OUTLINE)  # espresso machine
    d.rectangle([28, 5, 39, 12], fill=GLASS_HI, outline=OUTLINE) # pastry dome
    save_px(im, 'game_center/furn_counter_kafe.png')


# ═══════════════════════════════════════════════════════════════════════════
# PART 3: NEW v7 INTERIORS (Gym, Masjid, Kos/Apartemen, Kampus, Kantor)
# ═══════════════════════════════════════════════════════════════════════════

def build_new_v7_furniture():
    # --- GYM HARMONI ---
    # Treadmill (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    # Console at top
    box_34(d, 5, 2, 26, 13, top_h=4, top_c=DARK_MT, front_c=DARK_MT2)
    d.rectangle([9, 4, 22, 9], fill=CYAN_GLOW, outline=OUTLINE)
    # Side handlebars
    d.rectangle([5, 12, 8, 24], fill=ORANGE, outline=OUTLINE)
    d.rectangle([23, 12, 26, 24], fill=ORANGE, outline=OUTLINE)
    # Running belt
    d.rectangle([7, 13, 24, 38], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([9, 15, 22, 36], fill=(56, 62, 74, 255))
    for ly in range(18, 35, 4):
        d.line([11, ly, 20, ly], fill=STEEL_SH)
    save_px(im, 'gym/furn_treadmill.png')

    # Bench Press (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    # Upright rack posts
    d.rectangle([7, 4, 10, 20], fill=STEEL_SH, outline=OUTLINE)
    d.rectangle([21, 4, 24, 20], fill=STEEL_SH, outline=OUTLINE)
    # Barbell with orange/black weight plates!
    d.line([2, 10, 29, 10], fill=STEEL_HI, width=2)
    d.rectangle([2, 6, 5, 14], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([26, 6, 29, 14], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([5, 7, 7, 13], fill=ORANGE, outline=OUTLINE)
    d.rectangle([24, 7, 26, 13], fill=ORANGE, outline=OUTLINE)
    # Cushioned bench
    d.rectangle([10, 14, 21, 36], fill=RED, outline=OUTLINE)
    d.rectangle([12, 16, 19, 34], fill=RED_HI)
    save_px(im, 'gym/furn_bench_press.png')

    # Rak Dumbbell (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 6, 45, 29, top_h=5, top_c=DARK_MT, front_c=DARK_MT2)
    for ry in [8, 17]:
        d.line([4, ry + 4, 43, ry + 4], fill=STEEL)
        for dx in range(6, 41, 7):
            d.rectangle([dx, ry, dx + 2, ry + 4], fill=ORANGE, outline=OUTLINE)
            d.rectangle([dx + 4, ry, dx + 6, ry + 4], fill=ORANGE, outline=OUTLINE)
            d.line([dx + 2, ry + 2, dx + 4, ry + 2], fill=STEEL_HI)
    save_px(im, 'gym/furn_rak_dumbbell.png')

    # Matras Gym (64x96 -> half 32x48) — floor decal
    im = new_px(32, 48); d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 3, 28, 44], radius=3, fill=BLUE, outline=BLUE_DK)
    d.rounded_rectangle([5, 5, 26, 42], radius=2, fill=BLUE_HI)
    d.line([7, 12, 24, 12], fill=BLUE); d.line([7, 35, 24, 35], fill=BLUE)
    save_px(im, 'gym/furn_matras_gym.png')

    # Loker Gym (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 2, 2, 29, 38, top_h=4, top_c=STEEL_HI, front_c=STEEL, sh_c=STEEL_SH)
    for lx in [4, 13, 22]:
        d.rectangle([lx, 8, lx + 7, 36], fill=DARK_MT, outline=OUTLINE)
        d.line([lx + 2, 11, lx + 5, 11], fill=ORANGE)
        d.line([lx + 2, 13, lx + 5, 13], fill=ORANGE)
        d.point((lx + 6, 22), fill=GOLD_HI)
    save_px(im, 'gym/furn_loker_gym.png')

    # --- MASJID AL-HARMONI ---
    # Karpet Sajadah Panjang (128x64 -> half 64x32) — floor decal
    im = new_px(64, 32); d = ImageDraw.Draw(im)
    d.rectangle([1, 2, 62, 29], fill=EMERALD, outline=GOLD)
    d.rectangle([3, 4, 60, 27], fill=EMERALD, outline=GOLD_HI)
    # Prayer niche arch motifs repeated cleanly
    for sx in range(6, 56, 14):
        d.rectangle([sx, 6, sx + 10, 25], fill=EMERALD_D, outline=GOLD)
        d.polygon([(sx + 1, 10), (sx + 5, 6), (sx + 9, 10)], fill=GOLD_HI)
    save_px(im, 'masjid/furn_karpet_sajadah.png')

    # Mimbar Masjid (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 5, 4, 26, 37, top_h=6, top_c=WOOD_HI, front_c=WOOD, sh_c=WOOD_DK)
    # Ornate arched brass carving on front
    d.rectangle([8, 12, 23, 33], fill=WOOD_SH, outline=GOLD)
    d.pieslice([10, 14, 21, 24], 180, 360, fill=EMERALD, outline=GOLD_HI)
    d.rectangle([10, 19, 21, 31], fill=EMERALD, outline=GOLD)
    # Sloped book stand on top
    d.rectangle([10, 3, 21, 8], fill=CREAM_HI, outline=GOLD_SH)
    save_px(im, 'masjid/furn_mimbar.png')

    # Rak Al-Quran (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 3, 2, 28, 38, top_h=4, top_c=WOOD_HI, front_c=WOOD, sh_c=WOOD_DK)
    for ry in [8, 17, 26]:
        d.rectangle([5, ry, 26, ry + 7], fill=WOOD_DK)
        for i in range(6):
            c = EMERALD if i % 2 == 0 else GOLD
            d.rectangle([6 + i * 3, ry + 1, 8 + i * 3, ry + 6], fill=c, outline=GOLD_HI)
    save_px(im, 'masjid/furn_rak_alquran.png')

    # Jam Jadwal Shalat Digital (64x48 -> half 32x24) — wall decor
    im = new_px(32, 24); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 29, 21], fill=DARK_MT2, outline=GOLD)
    d.rectangle([4, 4, 27, 19], fill=(16, 28, 24, 255))
    d.rectangle([8, 6, 23, 11], fill=EMERALD_D, outline=GOLD_SH)
    d.line([10, 8, 21, 8], fill=RED_HI)  # digital LED time
    for bx in [6, 11, 16, 21]:
        d.rectangle([bx, 13, bx + 3, 17], fill=GOLD_HI)
    save_px(im, 'masjid/furn_jam_shalat.png')

    # Kotak Amal (32x48 -> half 16x24)
    im = new_px(16, 24); d = ImageDraw.Draw(im)
    box_34(d, 2, 5, 13, 22, top_h=5, top_c=WOOD_HI, front_c=WOOD, sh_c=WOOD_DK)
    d.line([5, 7, 10, 7], fill=OUTLINE)  # coin slot
    d.rectangle([4, 12, 11, 18], fill=EMERALD, outline=GOLD)
    save_px(im, 'masjid/furn_kotak_amal.png')

    # --- KOS / APARTEMEN / KAMPUS / KANTOR ---
    # AC Dinding (64x32 -> half 32x16)
    im = new_px(32, 16); d = ImageDraw.Draw(im)
    box_34(d, 2, 2, 29, 13, top_h=3, top_c=CREAM_HI, front_c=CREAM, sh_c=STEEL)
    d.line([5, 10, 26, 10], fill=DARK_MT)
    d.point((25, 7), fill=CYAN_GLOW)
    save_px(im, 'hunian/furn_ac_dinding.png')

    # Kasur Apartemen Modern (96x112 -> half 48x56)
    im = new_px(48, 56); d = ImageDraw.Draw(im)
    box_34(d, 3, 2, 44, 53, top_h=10, top_c=WOOD_DK, front_c=CREAM_HI, sh_c=STEEL)
    # Two fluffy pillows
    d.rounded_rectangle([6, 12, 22, 20], radius=2, fill=CREAM_HI, outline=STEEL)
    d.rounded_rectangle([25, 12, 41, 20], radius=2, fill=CREAM_HI, outline=STEEL)
    # Modern teal-navy duvet
    d.rectangle([4, 22, 43, 49], fill=BLUE, outline=OUTLINE)
    d.rectangle([5, 22, 42, 26], fill=CREAM)
    d.rectangle([5, 42, 42, 48], fill=BLUE_DK)
    save_px(im, 'hunian/furn_kasur_apartemen.png')

    # Meja Kerja Modern + Laptop (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    d.rectangle([5, 18, 8, 29], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([39, 18, 42, 29], fill=DARK_MT, outline=OUTLINE)
    box_34(d, 3, 7, 44, 20, top_h=9, top_c=CREAM_HI, front_c=STEEL)
    # Open laptop at center
    d.rectangle([16, 4, 31, 11], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([18, 6, 29, 10], fill=CYAN_GLOW)
    d.rectangle([15, 11, 32, 14], fill=STEEL_HI, outline=OUTLINE)
    # Coffee mug
    d.rectangle([36, 9, 40, 13], fill=ORANGE_HI, outline=OUTLINE)
    save_px(im, 'hunian/furn_meja_kerja_modern.png')

    # Podium Kuliah (64x80 -> half 32x40)
    im = new_px(32, 40); d = ImageDraw.Draw(im)
    box_34(d, 5, 5, 26, 37, top_h=6, top_c=WOOD_HI, front_c=WOOD_SH, sh_c=WOOD_DK)
    d.rectangle([8, 14, 23, 28], fill=BLUE_DK, outline=GOLD)
    d.ellipse([13, 18, 18, 23], fill=GOLD_HI)
    d.line([16, 2, 16, 6], fill=DARK_MT)
    save_px(im, 'kampus/furn_podium_kuliah.png')

    # Meja Kantor PC (96x64 -> half 48x32)
    im = new_px(48, 32); d = ImageDraw.Draw(im)
    box_34(d, 2, 8, 45, 29, top_h=9, top_c=CREAM, front_c=WOOD_SH, sh_c=WOOD_DK)
    # Dual office monitor!
    d.rectangle([8, 2, 22, 11], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([10, 4, 20, 9], fill=BLUE_HI)
    d.rectangle([25, 2, 39, 11], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([27, 4, 37, 9], fill=GREEN_HI)
    d.rectangle([14, 12, 33, 15], fill=DARK_MT2)
    save_px(im, 'kantor/furn_meja_kantor_pc.png')


def clean_magenta_halos_globally():
    """Remove any lingering neon-magenta border fringe from untouched existing furniture PNGs."""
    cleaned = 0
    for root, _, files in os.walk(FURN):
        for fn in files:
            if not fn.endswith('.png'):
                continue
            p = os.path.join(root, fn)
            im = Image.open(p).convert('RGBA')
            arr = np.array(im)
            r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
            mag = (a > 0) & (np.minimum(r, b) - g > 55) & (r > 130) & (b > 130)
            if mag.any():
                arr[mag, 3] = 0
                Image.fromarray(arr, 'RGBA').save(p, 'PNG', optimize=True)
                cleaned += 1
    print(f"Cleaned lingering magenta pixels from {cleaned} furniture files.")


def make_verification_sheet():
    samples = [
        'home/furn_kulkas.png', 'home/furn_kompor_counter.png', 'home/furn_wastafel_dapur.png',
        'home/furn_bak_mandi.png', 'home/furn_rak_piring.png', 'home/furn_sofa_3dudukan_back.png',
        'school/furn_papan_tulis.png', 'school/furn_counter_kantin.png', 'school/furn_rak_buku_perpus.png',
        'minimarket/furn_rak_gondola.png', 'minimarket/furn_kulkas_minuman_besar.png', 'minimarket/furn_keranjang_belanja.png',
        'kosmetik/furn_etalase_kaca.png', 'kosmetik/furn_meja_cermin.png', 'spbu/furn_dispenser_bbm.png',
        'spbu/furn_bangku_spbu.png', 'game_center/furn_arcade_a.png', 'game_center/furn_mesin_capit.png',
        'gym/furn_treadmill.png', 'gym/furn_bench_press.png', 'gym/furn_rak_dumbbell.png',
        'masjid/furn_karpet_sajadah.png', 'masjid/furn_mimbar.png', 'hunian/furn_kasur_apartemen.png',
    ]
    cols = 6
    rows = (len(samples) + cols - 1) // cols
    cw, ch = 120, 110
    sheet = Image.new('RGB', (cols * cw, rows * ch), (28, 36, 54))
    draw = ImageDraw.Draw(sheet)
    for i, rel in enumerate(samples):
        im = Image.open(os.path.join(FURN, rel)).convert('RGBA')
        s = min(96 / max(1, im.width), 78 / max(1, im.height))
        rim = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.Resampling.NEAREST)
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=(55, 70, 100))
        sheet.paste(rim, (x0 + (cw - rim.width) // 2, y0 + 6 + (78 - rim.height) // 2), rim)
        draw.text((x0 + 4, y0 + 90), os.path.basename(rel).replace('furn_', '').replace('.png', '')[:17], fill=(235, 224, 198))
    out = os.path.join(SCRATCH, 'v7_fixed_furniture_sheet.png')
    sheet.save(out)
    print("Saved fixed furniture QA sheet:", out)


if __name__ == '__main__':
    build_home_furniture()
    build_existing_shop_furniture()
    build_new_v7_furniture()
    clean_magenta_halos_globally()
    make_verification_sheet()
    print("DONE rebuilding straight 3/4 orthographic furniture & v7 new interior furniture!")
