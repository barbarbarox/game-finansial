#!/usr/bin/env python3
"""
build_v84_ambient_citizens.py — 10 Stardew Valley / Citampi Stories Pixel Citizen NPCs.

Uses the EXACT 32x64 Stardew pixel proportions and base rig from `build_v78_stardew_npcs.py`
so every decorative citizen matches the player and canonical NPCs seamlessly in gameplay!
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

GAME = Path("/home/abarox/Desktop/prototipe web statis game/game")
NPC_DIR = GAME / "assets" / "npcs"
SCRATCH = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch")

sys.path.insert(0, str(GAME / "tools"))
from build_v78_stardew_npcs import (
    extract_stardew_base, tint_region, is_hair, is_shirt, is_pants,
    draw_rect, draw_skirt, add_long_sleeves
)


def add_peci(arr):
    """Crisp black Indonesian peci/songkok sitting cleanly on top of head."""
    draw_rect(arr, 4, 9, 9, 23, (34, 38, 48), (18, 22, 30), only_opaque=False)
    draw_rect(arr, 3, 5, 10, 22, (46, 52, 66), (18, 22, 30), only_opaque=False)
    draw_rect(arr, 4, 6, 11, 21, (62, 68, 84), None, only_opaque=False)


def add_hijab(arr, main_rgb, shade_rgb, out_rgb):
    """Neat softly-rounded Stardew-style hijab wrapping head & shoulders cleanly."""
    # Rounded top crown
    draw_rect(arr, 4, 11, 8, 24, main_rgb, out_rgb, only_opaque=False)
    draw_rect(arr, 3, 5, 10, 22, main_rgb, out_rgb, only_opaque=False)
    draw_rect(arr, 5, 10, 9, 23, main_rgb, None, only_opaque=False)
    for y in range(10, 25):
        for x in (7, 8, 9, 22, 23, 24):
            arr[y, x, :3] = out_rgb if x in (7, 24) else (shade_rgb if x in (8, 23) else main_rgb)
            arr[y, x, 3] = 255
    # Draping chest veil
    draw_rect(arr, 23, 30, 9, 23, main_rgb, shade_rgb, only_opaque=True)


def add_mukena(arr):
    """Clean white Indonesian prayer mukena covering head, shoulders & full body."""
    WHITE = (246, 249, 254)
    SHADE = (212, 222, 236)
    OUT = (72, 86, 108)
    LACE = (182, 214, 224)
    add_hijab(arr, WHITE, SHADE, OUT)
    # Full white flowing mukena cloak over torso & arms
    for y in range(23, 45):
        xl = max(5, 8 - (y - 23) // 6)
        xr = min(27, 24 + (y - 23) // 6)
        for x in range(xl, xr):
            arr[y, x, 3] = 255
            if x in (xl, xr - 1) or y == 44:
                arr[y, x, :3] = OUT
            elif y == 43:
                arr[y, x, :3] = LACE
            elif x in (xl + 1, xr - 2) or (x in (14, 17) and y > 28):
                arr[y, x, :3] = SHADE
            else:
                arr[y, x, :3] = WHITE
    # White mukena lower skirt to ankles
    draw_skirt(arr, 44, 59, 8, 24, WHITE, SHADE, OUT, socks=False)


def add_sarung(arr, base_rgb, stripe_rgb, out_rgb):
    """Traditional Indonesian sarung with subtle woven horizontal/plaid lines."""
    for y in range(41, 58):
        for x in range(9, 23):
            arr[y, x, 3] = 255
            if x in (9, 22) or y == 57:
                arr[y, x, :3] = out_rgb
            elif y in (45, 51, 55) or x in (13, 18):
                arr[y, x, :3] = stripe_rgb
            else:
                arr[y, x, :3] = base_rgb


def build_all():
    base_m = extract_stardew_base("char_player_m_casual.png")
    base_f = extract_stardew_base("char_player_f_casual.png")

    citizens = {}

    # 1. Bapak Peci & Baju Koko (Ibadah di Masjid)
    c = base_m.copy()
    c = tint_region(c, 22, 43, 5, 27, is_shirt, (246, 248, 252), 0.92, 1.15)
    add_long_sleeves(c, (238, 242, 248), (196, 206, 220))
    draw_rect(c, 24, 34, 15, 17, (206, 214, 226), None, only_opaque=True)  # koko placket
    add_sarung(c, (54, 126, 94), (36, 92, 68), (24, 48, 40))
    add_peci(c)
    citizens['npc_warga_bapak_peci'] = c

    # 2. Ibu Mukena (Ibadah di Masjid)
    c = base_f.copy()
    add_mukena(c)
    citizens['npc_warga_ibu_mukena'] = c

    # 3. Pemuda Koko Biru Muda & Peci (Ibadah di Masjid / Santai Taman)
    c = base_m.copy()
    c = tint_region(c, 22, 43, 5, 27, is_shirt, (164, 206, 238), 0.88, 1.32)
    add_long_sleeves(c, (152, 194, 228), (112, 152, 188))
    c = tint_region(c, 40, 60, 8, 24, is_pants, (44, 52, 68), 0.90, 1.25)
    add_peci(c)
    citizens['npc_warga_pemuda_koko'] = c

    # 4. Ibu Belanja (Hijab Rose & Tunik Pastel - Mini Mart / Jalanan)
    c = base_f.copy()
    c = tint_region(c, 22, 44, 5, 27, is_shirt, (244, 210, 218), 0.88, 1.30)
    add_long_sleeves(c, (238, 198, 208), (194, 148, 162))
    draw_skirt(c, 41, 58, 8, 24, (98, 76, 96), (72, 54, 72), (42, 30, 44), socks=False)
    add_hijab(c, (204, 114, 136), (162, 82, 104), (82, 38, 52))
    citizens['npc_warga_ibu_belanja'] = c

    # 5. Bapak Belanja (Kemeja Cokelat Hangat - Mini Mart / SPBU)
    c = base_m.copy()
    c = tint_region(c, 3, 21, 6, 26, is_hair, (74, 72, 76), 0.65, 1.15)  # salt-pepper hair
    c = tint_region(c, 22, 43, 5, 27, is_shirt, (212, 164, 114), 0.88, 1.32)
    c = tint_region(c, 40, 60, 8, 24, is_pants, (76, 68, 58), 0.88, 1.25)
    citizens['npc_warga_bapak_belanja'] = c

    # 6. Pria Gym (Sporty Biru-Cyan & Celana Training - Gym / Game Center)
    c = base_m.copy()
    c = tint_region(c, 22, 42, 5, 27, is_shirt, (46, 152, 222), 0.92, 1.35)
    draw_rect(c, 28, 31, 10, 22, (242, 248, 255), None, only_opaque=True)  # athletic stripe
    c = tint_region(c, 40, 60, 8, 24, is_pants, (40, 46, 60), 0.92, 1.20)
    citizens['npc_warga_gym_pria'] = c

    # 7. Wanita Gym (Sporty Coral Pastel - Gym / Kosmetik)
    c = base_f.copy()
    c = tint_region(c, 22, 42, 5, 27, is_shirt, (236, 116, 106), 0.90, 1.35)
    c = tint_region(c, 40, 60, 8, 24, is_pants, (48, 54, 72), 0.90, 1.22)
    citizens['npc_warga_gym_wanita'] = c

    # 8. Remaja Gamer (Hoodie Merah-Hitam - Game Center)
    c = base_m.copy()
    c = tint_region(c, 3, 21, 6, 26, is_hair, (56, 42, 34), 0.80, 1.20)
    c = tint_region(c, 22, 43, 5, 27, is_shirt, (206, 64, 68), 0.90, 1.32)
    add_long_sleeves(c, (192, 54, 60), (138, 36, 42))
    draw_rect(c, 24, 28, 11, 21, (48, 48, 56), None, only_opaque=True)  # hoodie collar
    c = tint_region(c, 40, 60, 8, 24, is_pants, (52, 62, 82), 0.88, 1.25)
    citizens['npc_warga_remaja_gamer'] = c

    # 9. Mahasiswi Kasual (Blus Lavender & Rok Navy - Kosmetik / Mini Mart / Jalanan)
    c = base_f.copy()
    c = tint_region(c, 22, 42, 5, 27, is_shirt, (198, 174, 236), 0.90, 1.32)
    add_long_sleeves(c, (186, 160, 226), (144, 120, 184))
    draw_skirt(c, 41, 53, 8, 24, (64, 78, 114), (46, 58, 88), (28, 36, 56), socks=True)
    citizens['npc_warga_mahasiswi'] = c

    # 10. Pekerja Kantoran (Kemeja Putih & Celana Abu - Halte Bus / SPBU / Jalanan)
    c = base_m.copy()
    c = tint_region(c, 22, 42, 5, 27, is_shirt, (238, 242, 248), 0.90, 1.20)
    draw_rect(c, 25, 36, 15, 17, (58, 92, 158), None, only_opaque=True)  # neat blue tie
    c = tint_region(c, 40, 60, 8, 24, is_pants, (76, 82, 94), 0.90, 1.22)
    citizens['npc_warga_pekerja'] = c

    # Save all 10 citizen PNGs + QA sheet
    W, H = 760, 220
    sheet = Image.new("RGBA", (W, H), (36, 46, 64, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (name, arr) in enumerate(citizens.items()):
        im = Image.fromarray(arr, "RGBA")
        im.save(NPC_DIR / f"{name}.png")
        big = im.resize((64, 128), Image.NEAREST)
        x = 12 + idx * 74
        draw.rectangle([x, 16, x + 66, 146], fill=(112, 148, 102, 255), outline=(224, 234, 244, 255))
        sheet.alpha_composite(big, (x + 1, 17))
        short = name.replace("npc_warga_", "")
        draw.text((x, 154), short[:10], fill=(242, 246, 252, 255))
        if len(short) > 10:
            draw.text((x, 168), short[10:], fill=(200, 214, 232, 255))

    qa = SCRATCH / "v84_ambient_citizens_qa.png"
    sheet.save(qa)
    print(f"Generated {len(citizens)} Stardew/Citampi pixel citizens -> {qa}")


if __name__ == "__main__":
    build_all()
