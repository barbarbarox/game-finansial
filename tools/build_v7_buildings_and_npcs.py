#!/usr/bin/env python3
"""
build_v7_buildings_and_npcs.py — Creates:
  1. 6 new straight 3/4 cozy pixel-art exterior buildings matching bld_rumah_pemain & bld_sekolah:
     - bld_masjid.png      (224x224 = 7x7 tiles)
     - bld_gym.png         (224x192 = 7x6 tiles)
     - bld_kampus.png      (288x192 = 9x6 tiles)
     - bld_kantor.png      (192x224 = 6x7 tiles)
     - bld_hunian_kos.png  (224x192 = 7x6 tiles)
     - bld_apartemen.png   (224x224 = 7x7 tiles)
  2. 3 new crisp 32x64 pixel-art NPC sprites matching char_player_m_casual & npc_budi_v6:
     - npc_coach_tegar.png
     - npc_ustadz_farhan.png
     - npc_pak_anto.png
  3. Expanded 60x32 (1920x1024) cozy pixel terrain plate (`terrain_plate_hub_v7.png`)
     tiled seamlessly from the native terrain swatches (grass, asphalt, sidewalk, yard)
     with crosswalks, curbs, and clean garden borders!
"""

import os
import random
import numpy as np
from PIL import Image, ImageDraw

GAME = '/home/abarox/Desktop/prototipe web statis game/game'
BLD_DIR = os.path.join(GAME, 'assets', 'buildings')
NPC_DIR = os.path.join(GAME, 'assets', 'npcs')
TERR_DIR = os.path.join(GAME, 'assets', 'terrain')
SWATCH_DIR = os.path.join(TERR_DIR, 'swatches')
SCRATCH = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch'

OUTLINE   = (18, 26, 46, 255)
CREAM_HI  = (251, 246, 234, 255)
CREAM     = (245, 235, 212, 255)
CREAM_SH  = (218, 200, 168, 255)
WOOD_HI   = (202, 152, 102, 255)
WOOD      = (154, 106, 68, 255)
WOOD_DK   = (92, 60, 38, 255)
TERRA_HI  = (216, 114, 78, 255)
TERRA     = (184, 84, 56, 255)
TERRA_DK  = (132, 56, 38, 255)
EMERALD_H = (74, 164, 124, 255)
EMERALD   = (44, 126, 94, 255)
EMERALD_D = (26, 84, 62, 255)
GOLD_HI   = (248, 214, 112, 255)
GOLD      = (217, 164, 65, 255)
GOLD_SH   = (164, 114, 38, 255)
STEEL_HI  = (214, 224, 236, 255)
STEEL     = (148, 162, 182, 255)
STEEL_SH  = (96, 110, 132, 255)
DARK_MT   = (42, 52, 74, 255)
DARK_MT2  = (26, 34, 52, 255)
GLASS_HI  = (204, 238, 252, 255)
GLASS     = (124, 186, 224, 255)
GLASS_SH  = (76, 134, 182, 255)
ORANGE_HI = (248, 164, 76, 255)
ORANGE    = (222, 114, 44, 255)
BLUE_HI   = (114, 168, 226, 255)
BLUE      = (64, 114, 178, 255)
BLUE_DK   = (42, 74, 126, 255)
GREEN_HI  = (132, 184, 114, 255)
GREEN     = (82, 136, 76, 255)
GREEN_DK  = (46, 86, 52, 255)


def new_px(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save_2x(img_half, path):
    full = img_half.resize((img_half.width * 2, img_half.height * 2), Image.Resampling.NEAREST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    full.save(path, 'PNG', optimize=True)
    print(f"Saved {os.path.basename(path)}: {full.size}")


def draw_tile_roof(d, x0, y0, x1, y1, hi, mid, dk):
    """Draw cozy Indonesian terracotta/sloped pixel roof tiles matching bld_rumah_pemain."""
    d.polygon([(x0 + 8, y0), (x1 - 8, y0), (x1, y1), (x0, y1)], fill=mid, outline=OUTLINE)
    for ry in range(y0 + 3, y1 - 1, 4):
        frac = (ry - y0) / max(1, (y1 - y0))
        lx = int(x0 + 8 * (1 - frac)) + 2
        rx = int(x1 - 8 * (1 - frac)) - 2
        d.line([lx, ry, rx, ry], fill=dk)
        for tx in range(lx + (ry % 4), rx - 2, 5):
            d.line([tx, ry - 2, tx + 2, ry - 2], fill=hi)
    # Ridge cap
    d.rectangle([x0 + 8, y0, x1 - 8, y0 + 2], fill=hi, outline=OUTLINE)
    d.line([x0, y1, x1, y1], fill=OUTLINE)


# ─── 1. SIX NEW EXTERIOR BUILDINGS ─────────────────────────────────────────

def build_masjid():
    # 224x224 -> half 112x112
    im = new_px(112, 112); d = ImageDraw.Draw(im)
    # Small twin minarets on left & right back
    for mx in [10, 92]:
        d.rectangle([mx, 22, mx + 10, 62], fill=CREAM, outline=OUTLINE)
        d.pieslice([mx - 1, 12, mx + 11, 26], 180, 360, fill=EMERALD, outline=OUTLINE)
        d.line([mx + 5, 7, mx + 5, 13], fill=GOLD_HI)
        d.point((mx + 5, 6), fill=GOLD_HI)
        d.rectangle([mx + 3, 28, mx + 7, 36], fill=EMERALD_D, outline=GOLD)

    # Main emerald dome centered on roof
    d.pieslice([30, 8, 82, 56], 180, 360, fill=EMERALD, outline=OUTLINE)
    d.pieslice([36, 12, 68, 44], 195, 290, fill=EMERALD_H)
    d.rectangle([32, 30, 80, 36], fill=GOLD, outline=OUTLINE)
    # Golden crescent finial atop dome
    d.line([56, 2, 56, 10], fill=GOLD_HI)
    d.ellipse([53, 1, 59, 6], fill=GOLD_HI, outline=GOLD_SH)

    # Lower tiered Indonesian green limasan roof
    draw_tile_roof(d, 8, 36, 104, 58, EMERALD_H, EMERALD, EMERALD_D)

    # Main cream mosque facade + arched veranda (serambi)
    d.rectangle([10, 58, 102, 104], fill=CREAM, outline=OUTLINE)
    d.rectangle([10, 58, 102, 63], fill=GOLD, outline=OUTLINE)
    # Tiled porch floor
    d.rectangle([8, 99, 104, 109], fill=CREAM_SH, outline=OUTLINE)
    for tx in range(14, 102, 8):
        d.line([tx, 100, tx, 108], fill=STEEL)
    # 3 graceful Islamic arches (left window, center grand wood doorway, right window)
    # Center entrance arch
    d.pieslice([43, 66, 69, 90], 180, 360, fill=EMERALD_D, outline=GOLD)
    d.rectangle([43, 78, 69, 102], fill=WOOD, outline=OUTLINE)
    d.line([56, 78, 56, 102], fill=WOOD_DK)
    d.rectangle([46, 82, 54, 96], fill=WOOD_HI, outline=WOOD_DK)
    d.rectangle([58, 82, 66, 96], fill=WOOD_HI, outline=WOOD_DK)
    # Side arched windows
    for wx in [17, 77]:
        d.pieslice([wx, 68, wx + 18, 84], 180, 360, fill=GLASS, outline=GOLD)
        d.rectangle([wx, 76, wx + 18, 94], fill=GLASS, outline=OUTLINE)
        d.line([wx + 9, 70, wx + 9, 94], fill=GOLD)
        d.line([wx + 1, 84, wx + 17, 84], fill=GOLD)
    # Decorative potted greenery at entrance corners
    for px in [11, 94]:
        d.rectangle([px, 95, px + 7, 101], fill=TERRA, outline=OUTLINE)
        d.ellipse([px - 1, 89, px + 8, 96], fill=GREEN, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_masjid.png'))


def build_gym():
    # 224x192 -> half 112x96
    im = new_px(112, 96); d = ImageDraw.Draw(im)
    # Sleek flat modern gym roof with athletic orange stripe
    d.rectangle([6, 8, 106, 26], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([8, 10, 104, 19], fill=STEEL_SH)
    d.rectangle([6, 23, 106, 28], fill=ORANGE, outline=OUTLINE)
    # Rooftop barbell sign emblem
    d.rectangle([34, 4, 78, 22], fill=DARK_MT2, outline=ORANGE_HI)
    # Barbell icon inside sign
    d.line([43, 13, 69, 13], fill=STEEL_HI, width=2)
    d.rectangle([40, 8, 44, 18], fill=ORANGE_HI, outline=OUTLINE)
    d.rectangle([68, 8, 72, 18], fill=ORANGE_HI, outline=OUTLINE)
    d.rectangle([45, 10, 48, 16], fill=STEEL_HI)
    d.rectangle([64, 10, 67, 16], fill=STEEL_HI)

    # Facade walls (modern charcoal & light concrete)
    d.rectangle([8, 28, 104, 88], fill=STEEL_HI, outline=OUTLINE)
    d.rectangle([8, 28, 104, 40], fill=DARK_MT, outline=OUTLINE)
    d.line([8, 40, 104, 40], fill=ORANGE_HI)
    # Large panoramic gym windows left & right showing silhouettes of gym gear!
    for wx in [14, 70]:
        d.rectangle([wx, 45, wx + 28, 78], fill=GLASS, outline=DARK_MT2)
        d.rectangle([wx + 2, 47, wx + 26, 76], fill=GLASS_HI)
        d.line([wx + 4, 49, wx + 12, 57], fill=CREAM_HI)
        d.rectangle([wx + 5, 65, wx + 23, 76], fill=GLASS_SH)
        d.line([wx + 14, 45, wx + 14, 78], fill=DARK_MT)
    # Center glass sliding entrance door
    d.rectangle([46, 48, 66, 88], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([48, 52, 55, 86], fill=GLASS_SH, outline=OUTLINE)
    d.rectangle([57, 52, 64, 86], fill=GLASS_SH, outline=OUTLINE)
    d.rectangle([44, 44, 68, 50], fill=ORANGE, outline=OUTLINE)
    # Concrete entrance steps
    d.rectangle([6, 86, 106, 93], fill=STEEL, outline=OUTLINE)
    d.rectangle([44, 88, 68, 93], fill=CREAM_SH, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_gym.png'))


def build_kampus():
    # Universitas Harmoni (288x192 -> half 144x96)
    im = new_px(144, 96); d = ImageDraw.Draw(im)
    # Classical collegiate roof + triangular pediment
    draw_tile_roof(d, 6, 14, 138, 34, BLUE_HI, BLUE, BLUE_DK)
    d.polygon([(46, 28), (72, 6), (98, 28)], fill=CREAM_HI, outline=OUTLINE)
    d.polygon([(52, 26), (72, 11), (92, 26)], fill=BLUE_DK, outline=GOLD)
    # Clock emblem in pediment
    d.ellipse([67, 16, 77, 26], fill=GOLD_HI, outline=OUTLINE)
    d.point((72, 21), fill=OUTLINE)

    # Grand university cream stone facade
    d.rectangle([8, 34, 136, 88], fill=CREAM, outline=OUTLINE)
    d.rectangle([8, 34, 136, 39], fill=BLUE_DK, outline=OUTLINE)
    # 4 stately classical columns flanking entrance
    for cx in [46, 56, 84, 94]:
        d.rectangle([cx, 38, cx + 5, 88], fill=CREAM_HI, outline=OUTLINE)
        d.rectangle([cx - 1, 38, cx + 6, 41], fill=GOLD, outline=OUTLINE)
    # Grand double wooden university doors
    d.rectangle([63, 56, 81, 88], fill=WOOD_DK, outline=OUTLINE)
    d.rectangle([65, 58, 71, 86], fill=WOOD, outline=GOLD)
    d.rectangle([73, 58, 79, 86], fill=WOOD, outline=GOLD)
    d.pieslice([63, 46, 81, 62], 180, 360, fill=GLASS_HI, outline=GOLD)
    # Academic wing windows (2 floors left & right)
    for wx in [14, 28, 106, 120]:
        for wy in [43, 64]:
            d.rectangle([wx, wy, wx + 10, wy + 15], fill=GLASS, outline=BLUE_DK)
            d.line([wx + 5, wy, wx + 5, wy + 15], fill=CREAM_HI)
            d.line([wx, wy + 7, wx + 10, wy + 7], fill=CREAM_HI)
    # Wide campus marble stairs
    d.rectangle([6, 86, 138, 93], fill=STEEL_HI, outline=OUTLINE)
    d.rectangle([54, 88, 90, 93], fill=CREAM_HI, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_kampus.png'))


def build_kantor():
    # Gedung Perkantoran Harmoni (192x224 -> half 96x112)
    im = new_px(96, 112); d = ImageDraw.Draw(im)
    # Modern corporate tower crown + rooftop antenna
    d.line([48, 2, 48, 12], fill=STEEL_HI)
    d.point((48, 2), fill=ORANGE_HI)
    d.rectangle([16, 10, 80, 18], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([10, 16, 86, 104], fill=STEEL_SH, outline=OUTLINE)
    d.rectangle([12, 18, 84, 24], fill=BLUE_DK, outline=OUTLINE)
    # 4 floors of sleek blue glass office curtain-wall windows!
    for wy in [27, 43, 59]:
        for wx in [15, 32, 49, 66]:
            d.rectangle([wx, wy, wx + 14, wy + 12], fill=GLASS, outline=DARK_MT2)
            d.rectangle([wx + 2, wy + 2, wx + 12, wy + 6], fill=GLASS_HI)
    # Corporate ground lobby canopy
    d.rectangle([12, 76, 84, 104], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([28, 74, 68, 81], fill=BLUE, outline=GOLD)
    d.rectangle([34, 81, 62, 104], fill=GLASS_HI, outline=OUTLINE)
    d.line([48, 81, 48, 104], fill=DARK_MT2)
    # Side lobby glass panes
    d.rectangle([16, 82, 30, 99], fill=GLASS_SH, outline=OUTLINE)
    d.rectangle([66, 82, 80, 99], fill=GLASS_SH, outline=OUTLINE)
    d.rectangle([8, 102, 88, 109], fill=STEEL, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_kantor.png'))


def build_hunian_kos():
    # Rumah Kos Harmoni (224x192 -> half 112x96) — Cozy 2-story Indonesian boarding house!
    im = new_px(112, 96); d = ImageDraw.Draw(im)
    draw_tile_roof(d, 6, 6, 106, 28, TERRA_HI, TERRA, TERRA_DK)
    d.rectangle([8, 28, 104, 88], fill=CREAM, outline=OUTLINE)
    # 2nd floor balcony & iron railing
    d.rectangle([10, 48, 102, 54], fill=WOOD, outline=OUTLINE)
    d.rectangle([10, 42, 102, 48], fill=CREAM_SH, outline=DARK_MT)
    for rx in range(14, 100, 6):
        d.line([rx, 43, rx, 48], fill=DARK_MT)
    # 3 upstairs kos room doors/windows
    for kx in [16, 48, 80]:
        d.rectangle([kx, 31, kx + 16, 46], fill=GLASS, outline=WOOD_DK)
        d.line([kx + 8, 31, kx + 8, 46], fill=WOOD_DK)
    # Ground floor rooms + cozy wooden entrance gate
    for wx in [15, 79]:
        d.rectangle([wx, 60, wx + 18, 76], fill=GLASS, outline=WOOD_DK)
        d.line([wx + 9, 60, wx + 9, 76], fill=WOOD_DK)
    # Center entrance arch with warm signboard
    d.rectangle([44, 58, 68, 88], fill=WOOD, outline=OUTLINE)
    d.rectangle([42, 54, 70, 60], fill=GREEN, outline=GOLD)
    d.rectangle([48, 63, 64, 86], fill=WOOD_HI, outline=WOOD_DK)
    d.point((61, 75), fill=GOLD_HI)
    d.rectangle([6, 86, 106, 93], fill=CREAM_SH, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_hunian_kos.png'))


def build_apartemen():
    # Apartemen Studio Harmoni (224x224 -> half 112x112) — Upscale modern residential tower!
    im = new_px(112, 112); d = ImageDraw.Draw(im)
    # Modern warm cream & terracotta-accent rooftop penthouse
    d.rectangle([12, 8, 100, 18], fill=WOOD_DK, outline=OUTLINE)
    d.rectangle([8, 16, 104, 104], fill=CREAM_HI, outline=OUTLINE)
    d.rectangle([8, 16, 104, 22], fill=GOLD, outline=OUTLINE)
    # 3 residential floors with warm balconies + greenery!
    for fy in [26, 46, 66]:
        for bx in [14, 44, 74]:
            d.rectangle([bx, fy, bx + 24, fy + 14], fill=GLASS, outline=WOOD_DK)
            d.rectangle([bx + 2, fy + 2, bx + 22, fy + 6], fill=GLASS_HI)
            # Balcony balustrade
            d.rectangle([bx - 1, fy + 10, bx + 25, fy + 16], fill=CREAM_SH, outline=OUTLINE)
            d.line([bx, fy + 11, bx + 24, fy + 11], fill=GOLD)
            # Little balcony plant
            d.ellipse([bx + 2, fy + 7, bx + 7, fy + 11], fill=GREEN)
    # Luxury ground lobby
    d.rectangle([10, 84, 102, 104], fill=DARK_MT, outline=OUTLINE)
    d.rectangle([38, 82, 74, 88], fill=GOLD, outline=OUTLINE)
    d.rectangle([44, 88, 68, 104], fill=GLASS_HI, outline=OUTLINE)
    d.line([56, 88, 56, 104], fill=DARK_MT2)
    d.rectangle([8, 102, 104, 109], fill=STEEL_HI, outline=OUTLINE)
    save_2x(im, os.path.join(BLD_DIR, 'bld_apartemen.png'))


# ─── 2. THREE NEW PIXEL NPC SPRITES (32x64 matching player proportions!) ───

def build_pixel_npcs():
    # Base proportions from original char_player_m_casual_v6_backup.png (32x64 frame 0)
    backup_m = os.path.join(GAME, 'assets', '_raw', 'char_player_m_casual_v6_backup.png')
    base = Image.open(backup_m).convert('RGBA').crop((0, 0, 32, 64))

    def recolor_npc(out_name, hair_c, shirt_c, shirt_accent, pants_c, hat_mode=None):
        arr = np.array(base).copy()
        h, w = arr.shape[:2]
        for y in range(h):
            for x in range(w):
                if arr[y, x, 3] < 128:
                    continue
                r, g, b = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])
                # Skip crisp dark outlines
                if r < 42 and g < 36 and b < 42:
                    continue
                # Hair zone (y < 14 or side hair y < 19, dark brown)
                if y < 17 and r < 115 and g < 90 and b < 75:
                    arr[y, x, :3] = hair_c
                # Green backpack straps on chest (y 26..42, greenish) -> blend into shirt!
                elif 26 <= y <= 42 and g > r and g > b:
                    arr[y, x, :3] = shirt_accent
                # Cream shirt (y 26..42, bright warm cream; NEVER touch face y < 26!)
                elif 26 <= y <= 42 and r > 175 and g > 165 and b > 130:
                    arr[y, x, :3] = shirt_c
                # Navy jeans (y 42..58, dark blue)
                elif 42 <= y <= 58 and b > r + 10:
                    arr[y, x, :3] = pants_c

        im = Image.fromarray(arr, 'RGBA')
        d = ImageDraw.Draw(im)
        if hat_mode == 'peci':
            # Clean ivory peci cap on Ustadz Farhan's head (top y=1..9)
            d.rounded_rectangle([8, 1, 23, 9], radius=2, fill=CREAM_HI, outline=OUTLINE)
            d.line([9, 7, 22, 7], fill=GOLD)
            # Subtle gold baju koko vertical trim on chest (y=28..41)
            d.line([15, 28, 15, 41], fill=GOLD)
            d.line([16, 28, 16, 41], fill=GOLD_HI)
        elif hat_mode == 'coach':
            # Sporty orange-red sweatband across forehead (no cap!) & athletic jersey chest stripe
            d.rectangle([8, 9, 23, 11], fill=ORANGE, outline=OUTLINE)
            d.line([9, 10, 22, 10], fill=ORANGE_HI)
            d.rectangle([10, 28, 21, 33], fill=ORANGE, outline=OUTLINE)
        elif hat_mode == 'elder':
            # Safari pockets & neat collar on Pak Anto (y=28..41)
            d.rectangle([10, 32, 14, 37], fill=STEEL_SH, outline=OUTLINE)
            d.rectangle([17, 32, 21, 37], fill=STEEL_SH, outline=OUTLINE)
            d.line([15, 28, 15, 41], fill=DARK_MT)
            # Subtle silver mustache at mouth y=20
            d.line([13, 20, 18, 20], fill=(95, 95, 105, 255))

        dst = os.path.join(NPC_DIR, out_name)
        im.save(dst, 'PNG', optimize=True)
        print(f"Saved NPC pixel sprite: {out_name} {im.size}")

    recolor_npc('npc_coach_tegar.png',   hair_c=(36, 36, 44),   shirt_c=(48, 58, 76),   shirt_accent=(232, 122, 46), pants_c=(32, 36, 48),  hat_mode='coach')
    recolor_npc('npc_ustadz_farhan.png', hair_c=(44, 38, 36),   shirt_c=(246, 240, 222), shirt_accent=(230, 216, 184), pants_c=(42, 68, 62), hat_mode='peci')
    recolor_npc('npc_pak_anto.png',      hair_c=(92, 96, 104),  shirt_c=(112, 134, 158), shirt_accent=(86, 106, 128), pants_c=(48, 56, 70),  hat_mode='elder')


# ─── 3. EXPANDED 60x32 (1920x1024) TOWN TERRAIN PLATE ───────────────────────

def tile_swatch(swatch_img, w, h):
    sw, sh = swatch_img.size
    out = Image.new('RGB', (w, h))
    for y in range(0, h, sh):
        for x in range(0, w, sw):
            out.paste(swatch_img, (x, y))
    return out


def build_expanded_terrain_plate():
    ts = 32
    W_TILES, H_TILES = 60, 32
    W, H = W_TILES * ts, H_TILES * ts

    sw_grass = Image.open(os.path.join(SWATCH_DIR, 'swatch_grass.png')).convert('RGB')
    sw_asph  = Image.open(os.path.join(SWATCH_DIR, 'swatch_asphalt.png')).convert('RGB')
    sw_side  = Image.open(os.path.join(SWATCH_DIR, 'swatch_sidewalk.png')).convert('RGB')
    sw_yard  = Image.open(os.path.join(SWATCH_DIR, 'swatch_yard.png')).convert('RGB')

    plate = tile_swatch(sw_grass, W, H)

    def paste_rect(sw, tx, ty, tw, th):
        patch = tile_swatch(sw, tw * ts, th * ts)
        plate.paste(patch, (tx * ts, ty * ts))

    # 1. Building Yards / Plazas (6 clean town districts!)
    paste_rect(sw_yard,  2,  3, 16, 10)  # West-North: SMA Negeri 1
    paste_rect(sw_yard,  2, 19, 17, 10)  # West-South: Rumah Pemain & Masjid Al-Harmoni
    paste_rect(sw_yard, 23,  3, 16, 10)  # Center-North: Minimarket & Toko Kosmetik
    paste_rect(sw_yard, 23, 18, 16, 13)  # Center-South: SPBU, Gym Harmoni & Game Center
    paste_rect(sw_yard, 43,  3, 16, 10)  # East-North: Universitas Harmoni & Gedung Kantor
    paste_rect(sw_yard, 43, 19, 16, 10)  # East-South: Rumah Kos & Apartemen Studio

    # 2. Sidewalks (clean stone curbs bordering every road!)
    paste_rect(sw_side,  0, 14, 60, 4)   # Horizontal boulevard sidewalk band
    paste_rect(sw_side, 19,  0,  4, 32)  # West vertical avenue sidewalk band
    paste_rect(sw_side, 39,  0,  4, 32)  # East vertical avenue sidewalk band

    # 3. Asphalt Roads
    paste_rect(sw_asph,  0, 15, 60, 2)   # Main East-West Boulevard (y=15..16)
    paste_rect(sw_asph, 20,  0,  2, 32)  # West North-South Avenue (x=20..21)
    paste_rect(sw_asph, 40,  0,  2, 32)  # East North-South Avenue (x=40..41)

    d = ImageDraw.Draw(plate)

    # 4. Road dashed cream centerlines & crisp zebra crossings at BOTH intersections!
    # Horizontal road dashes
    for x in range(12, W - 24, 48):
        # Skip intersection boxes (x=19..22 tiles & x=39..42 tiles)
        tx = x // ts
        if (19 <= tx <= 22) or (39 <= tx <= 42):
            continue
        d.rectangle([x, 16 * ts - 2, x + 24, 16 * ts + 2], fill=(240, 228, 192))

    # Vertical road dashes
    for ave_x in [21 * ts, 41 * ts]:
        for y in range(12, H - 24, 48):
            ty = y // ts
            if 14 <= ty <= 17:
                continue
            d.rectangle([ave_x - 2, y, ave_x + 2, y + 24], fill=(240, 228, 192))

    # Zebra crosswalks at West Intersection (x=20..22, y=15..17) and East Intersection (x=40..42, y=15..17)
    for ix in [20, 40]:
        # Left & right crosswalks
        for cx in [ix * ts - 18, (ix + 2) * ts + 4]:
            for sy in range(15 * ts + 4, 17 * ts - 4, 10):
                d.rectangle([cx, sy, cx + 14, sy + 5], fill=(242, 236, 218))
        # Top & bottom crosswalks
        for cy in [15 * ts - 18, 17 * ts + 4]:
            for sx in range(ix * ts + 4, (ix + 2) * ts - 4, 10):
                d.rectangle([sx, cy, sx + 5, cy + 14], fill=(242, 236, 218))

    # 5. Subtle sidewalk curb outlines & warm stone walkway tiles into Masjid / Post-SMA Plaza
    for y_curb in [14 * ts, 15 * ts, 17 * ts, 18 * ts]:
        d.line([0, y_curb, W, y_curb], fill=(56, 66, 86), width=2)
    for x_curb in [19 * ts, 20 * ts, 22 * ts, 23 * ts, 39 * ts, 40 * ts, 42 * ts, 43 * ts]:
        d.line([x_curb, 0, x_curb, H], fill=(56, 66, 86), width=2)

    # Decorative stone walkway connecting Rumah & Masjid & East Plaza!
    d.rectangle([43 * ts, 11 * ts, 59 * ts, 13 * ts], fill=(176, 168, 154), outline=(126, 118, 106), width=2)
    d.rectangle([43 * ts, 26 * ts, 59 * ts, 28 * ts], fill=(176, 168, 154), outline=(126, 118, 106), width=2)

    # Save BOTH as terrain_plate_hub_v7.png and terrain_plate_hub.png
    out_v7 = os.path.join(TERR_DIR, 'terrain_plate_hub_v7.png')
    plate.save(out_v7, 'PNG', optimize=True)
    print(f"Saved expanded town terrain plate: {out_v7} ({plate.size})")
    return plate


def build_qa_sheet():
    blds = ['bld_masjid.png', 'bld_gym.png', 'bld_kampus.png', 'bld_kantor.png', 'bld_hunian_kos.png', 'bld_apartemen.png']
    sheet = Image.new('RGB', (3 * 300, 2 * 240 + 120), (32, 46, 62))
    d = ImageDraw.Draw(sheet)
    for i, bn in enumerate(blds):
        im = Image.open(os.path.join(BLD_DIR, bn)).convert('RGBA')
        x0 = (i % 3) * 300
        y0 = (i // 3) * 240
        d.rectangle([x0, y0, x0 + 299, y0 + 239], outline=(70, 90, 120))
        sheet.paste(im, (x0 + (300 - im.width) // 2, y0 + 220 - im.height), im)
        d.text((x0 + 10, y0 + 224), bn, fill=(245, 232, 198))

    # Bottom row: 3 new pixel NPCs zoomed 1.5x
    for i, nn in enumerate(['npc_coach_tegar.png', 'npc_ustadz_farhan.png', 'npc_pak_anto.png']):
        im = Image.open(os.path.join(NPC_DIR, nn)).convert('RGBA')
        big = im.resize((48, 96), Image.Resampling.NEAREST)
        x0 = 40 + i * 260
        sheet.paste(big, (x0, 490), big)
        d.text((x0 + 60, 530), nn, fill=(245, 232, 198))

    out = os.path.join(SCRATCH, 'v7_buildings_npcs_qa.png')
    sheet.save(out)
    print("Saved buildings & NPCs QA sheet:", out)


if __name__ == '__main__':
    build_masjid()
    build_gym()
    build_kampus()
    build_kantor()
    build_hunian_kos()
    build_apartemen()
    build_pixel_npcs()
    build_expanded_terrain_plate()
    build_qa_sheet()
