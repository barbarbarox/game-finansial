#!/usr/bin/env python3
"""
tools/build_v76_pixel_npcs.py — Rebuild crisp, cohesive, straight-front 32x64 2D RPG pixel-art
sprites for Budi, Rani (npc_siti), Coach Tegar, Ustadz Farhan, and Pak Anto from clean verified
32x64 bases (eliminating the corrupted npc_budi_v6 white-mask/orange-box artifacts completely!).

Also updates:
  - assets/npcs/npc_budi.png
  - assets/npcs/npc_budi_v6.png
  - assets/npcs/npc_sheet_budi_v6.png (96x64 clean 3-frame sheet)
  - assets/npcs/npc_siti.png (Rani)
  - assets/npcs/npc_sheet_friends.png (64x64: frame 0=Budi, frame 1=Rani)
  - assets/npcs/npc_coach_tegar.png
  - assets/npcs/npc_ustadz_farhan.png
  - assets/npcs/npc_pak_anto.png
"""

import os
import numpy as np
from PIL import Image, ImageDraw

NPC_DIR = "/home/abarox/Desktop/prototipe web statis game/game/assets/npcs"
QA_OUT = "/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch/v76_fixed_npcs_qa.png"


def load_npc(name: str) -> np.ndarray:
    return np.array(Image.open(os.path.join(NPC_DIR, f"{name}.png")).convert("RGBA"))


def lum(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def ramp_color(t: float, dark: tuple, mid: tuple, light: tuple) -> tuple:
    """Piecewise linear 3-stop pixel-art color ramp (dark -> mid -> light)."""
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        u = t * 2.0
        return tuple(int(round(dark[i] * (1 - u) + mid[i] * u)) for i in range(3))
    else:
        u = (t - 0.5) * 2.0
        return tuple(int(round(mid[i] * (1 - u) + light[i] * u)) for i in range(3))


def is_outline(r, g, b):
    return r < 52 and g < 44 and b < 48


def is_skin(r, g, b):
    # Warm peach skin pixels in this palette: R strongly > B, warm G
    return (r > 165 and g > 118 and b < 190 and (r - b) > 38 and (r - g) < 80)


def build_budi(base: np.ndarray) -> Image.Image:
    """Budi from clean npc_kasir_minimarket.png -> white SMA short-sleeve shirt, grey tie, slate-grey trousers."""
    arr = base.copy()
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, a = arr[y, x]
            if a < 128 or is_outline(r, g, b):
                continue
            # Torso & short sleeves (y=25..41): turn green vest/shirt into crisp white SMA shirt!
            if 25 <= y <= 41:
                # Keep ALL forearm & hand skin pixels (y >= 32 on outer arm columns x<=8 or x>=23) plus neck V
                if (y >= 32 and (x <= 8 or x >= 23)) or (14 <= x <= 17 and y <= 27 and is_skin(r, g, b)):
                    continue
                if y == 41 and 9 <= x <= 22:
                    # Dark slate belt line
                    arr[y, x, :3] = (54, 62, 78)
                    continue
                # Green vest & short-sleeve upper arm -> crisp white SMA shirt ramp
                t = (lum(r, g, b) - 70) / 140.0
                arr[y, x, :3] = ramp_color(t, (158, 172, 194), (214, 222, 236), (248, 249, 252))
            # Trousers (y=42..59): SMA slate blue-grey trousers (never touch hands at x<=8 or x>=23, y<=47)
            elif 42 <= y <= 59:
                if (x <= 8 or x >= 23) and y <= 48:
                    continue
                t = (lum(r, g, b) - 35) / 115.0
                arr[y, x, :3] = ramp_color(t, (62, 78, 102), (108, 128, 156), (146, 166, 192))

    # Crisp pixel-art SMA school tie, knot, pocket badge & belt buckle
    arr[25, 13, :3] = (242, 244, 248)
    arr[25, 18, :3] = (242, 244, 248)
    arr[26, 14, :3] = (228, 232, 240)
    arr[26, 17, :3] = (228, 232, 240)
    for px in (15, 16):
        arr[26, px, :3] = (86, 100, 122)
        arr[27, px, :3] = (68, 80, 100)
        for py in range(28, 36):
            arr[py, px, :3] = (102, 118, 142) if px == 15 else (76, 90, 112)
    arr[36, 15, :3] = (76, 90, 112)
    arr[36, 16, :3] = (60, 72, 92)
    arr[37, 15, :3] = (54, 66, 84)
    # Small OSIS shield emblem on pocket
    arr[31, 19, :3] = (146, 158, 176)
    arr[31, 20, :3] = (128, 140, 158)
    arr[32, 19, :3] = (96, 112, 136)
    arr[32, 20, :3] = (180, 190, 206)
    arr[33, 19, :3] = (118, 130, 150)
    # Tiny silver belt buckle
    arr[41, 15, :3] = (186, 194, 208)
    arr[41, 16, :3] = (158, 168, 184)
    return Image.fromarray(arr, "RGBA")


def build_rani(base: np.ndarray) -> Image.Image:
    """Rani from clean npc_penjaga_kosmetik.png -> dark brown ponytail + yellow hairclip,
    cream cardigan over white SMA blouse, pleated slate blue-grey skirt, white socks."""
    arr = base.copy()
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, a = arr[y, x]
            if a < 128 or is_outline(r, g, b):
                continue
            # Hair (y=2..26): richer dark chocolate-brown matching portrait_teman_p.png
            if y <= 26 and not is_skin(r, g, b) and not (y >= 24 and 11 <= x <= 21 and lum(r, g, b) > 180):
                if 13 <= y <= 20 and 11 <= x <= 22 and lum(r, g, b) > 165:
                    continue
                if r > g and g > b and lum(r, g, b) < 165:
                    t = (lum(r, g, b) - 45) / 100.0
                    arr[y, x, :3] = ramp_color(t, (40, 32, 32), (68, 56, 52), (104, 88, 80))
            # Upper body (y=25..39): warm cream cardigan sides + crisp white inner blouse center
            elif 25 <= y <= 39:
                if (y >= 34 and (x <= 8 or x >= 23)) or (14 <= x <= 17 and y <= 26 and is_skin(r, g, b)):
                    continue
                t = (lum(r, g, b) - 120) / 120.0
                if 13 <= x <= 18 and y >= 26:
                    arr[y, x, :3] = ramp_color(t, (182, 192, 208), (226, 232, 240), (250, 250, 252))
                else:
                    arr[y, x, :3] = ramp_color(t, (168, 146, 118), (212, 190, 158), (240, 224, 196))
            # Pleated SMA skirt (y=40..51): convert ALL ochre skirt pixels cleanly (9 <= x <= 22)!
            elif 40 <= y <= 51:
                if (x <= 8 or x >= 23) and y <= 48:
                    continue
                if r > b + 16 and g > b + 6 and 9 <= x <= 22:
                    t = (lum(r, g, b) - 85) / 105.0
                    pleat = -0.14 if x in (12, 15, 18) else 0.0
                    arr[y, x, :3] = ramp_color(t + pleat, (68, 84, 110), (112, 130, 158), (154, 172, 198))
            # Socks (y=56..59): crisp white school socks above shoes!
            elif 56 <= y <= 59:
                if 11 <= x <= 20 and lum(r, g, b) > 100:
                    t = (lum(r, g, b) - 120) / 110.0
                    arr[y, x, :3] = ramp_color(t, (186, 194, 210), (228, 234, 244), (250, 250, 252))

    # Signature yellow hairclip on Rani's bangs
    arr[12, 19, :3] = (248, 216, 86)
    arr[12, 20, :3] = (248, 216, 86)
    arr[13, 20, :3] = (214, 168, 48)
    arr[13, 21, :3] = (182, 134, 34)
    for py in range(27, 40):
        arr[py, 13, :3] = (156, 132, 106)
        arr[py, 18, :3] = (156, 132, 106)
    return Image.fromarray(arr, "RGBA")


def build_coach_tegar(base_game: np.ndarray) -> Image.Image:
    """Coach Tegar from clean cap-free npc_penjaga_game.png -> spiky dark hair + orange sport headband,
    slate-navy & vibrant orange athletic track jacket + dark track pants (100% distinct from Bang Dodi!)."""
    arr = base_game.copy()
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, a = arr[y, x]
            if a < 128 or is_outline(r, g, b):
                continue
            # Dark spiky hair (y=2..16)
            if y <= 16 and not is_skin(r, g, b) and lum(r, g, b) < 165:
                t = (lum(r, g, b) - 40) / 90.0
                arr[y, x, :3] = ramp_color(t, (28, 30, 38), (48, 52, 64), (78, 84, 102))
            # Track jacket (y=24..42): slate-navy sleeves & upper chest + vibrant orange V/zipper panel
            elif 24 <= y <= 42:
                if y >= 39 and (x <= 8 or x >= 23):
                    # Keep hands clean
                    continue
                t = (lum(r, g, b) - 100) / 130.0
                if (12 <= x <= 19 and 28 <= y <= 38):
                    arr[y, x, :3] = ramp_color(t, (186, 76, 22), (236, 118, 36), (255, 168, 72))
                else:
                    arr[y, x, :3] = ramp_color(t, (34, 42, 60), (56, 68, 94), (86, 102, 134))
            # Track pants (y=43..59)
            elif 43 <= y <= 59:
                if (x <= 8 or x >= 23) and y <= 47:
                    continue
                t = (lum(r, g, b) - 25) / 85.0
                arr[y, x, :3] = ramp_color(t, (26, 30, 42), (44, 52, 68), (68, 78, 100))

    # Sporty bright orange headband across forehead (y=11..12, x=9..22)
    for px in range(9, 23):
        if arr[11, px, 3] > 200 and not is_outline(*arr[11, px, :3]):
            arr[11, px, :3] = (238, 122, 38)
        if arr[12, px, 3] > 200 and not is_outline(*arr[12, px, :3]):
            arr[12, px, :3] = (196, 86, 24)
    # Zipper line + pant stripe
    for py in range(26, 42):
        arr[py, 15, :3] = (252, 200, 120) if py % 2 == 0 else (210, 130, 50)
    for py in range(44, 58):
        if arr[py, 10, 3] > 200:
            arr[py, 10, :3] = (236, 118, 36)
        if arr[py, 21, 3] > 200:
            arr[py, 21, :3] = (236, 118, 36)
    return Image.fromarray(arr, "RGBA")


def build_ustadz_farhan(base: np.ndarray) -> Image.Image:
    """Ustadz Farhan from clean npc_kasir_minimarket.png -> ivory peci cap with gold trim,
    gentle beard, cream baju koko with gold placket (never touching hand skin at y>=40!), emerald-slate trousers."""
    arr = base.copy()
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, a = arr[y, x]
            if a < 128 or is_outline(r, g, b):
                continue
            # Ivory peci cap along top of head (y=2..9)
            if 2 <= y <= 9:
                t = 1.0 - (y - 2) / 8.0
                if y == 9:
                    arr[y, x, :3] = (212, 174, 86) if x % 2 == 0 else (186, 148, 66)
                else:
                    arr[y, x, :3] = ramp_color(t, (198, 190, 174), (234, 228, 214), (252, 248, 240))
            # Baju koko tunic: long sleeves reach y=39, hands below y=40 on outer arms stay clean skin!
            elif 25 <= y <= 45:
                if (y >= 40 and (x <= 8 or x >= 23)) or (14 <= x <= 17 and y <= 26 and is_skin(r, g, b)):
                    continue
                if 10 <= x <= 21 or y <= 39:
                    t = (lum(r, g, b) - 65) / 145.0
                    arr[y, x, :3] = ramp_color(t, (186, 176, 152), (228, 220, 200), (250, 245, 232))
            # Emerald-slate trousers (y=46..59): never touch hands at x<=8 or x>=23, y<=48
            elif 46 <= y <= 59:
                if (x <= 8 or x >= 23) and y <= 48:
                    continue
                t = (lum(r, g, b) - 35) / 115.0
                arr[y, x, :3] = ramp_color(t, (32, 56, 52), (52, 86, 80), (76, 118, 108))

    for px in (13, 14, 17, 18):
        if arr[25, px, 3] > 200:
            arr[25, px, :3] = (212, 174, 86)
    for py in range(26, 39):
        arr[py, 15, :3] = (214, 178, 92) if py % 3 != 0 else (246, 236, 198)
        arr[py, 16, :3] = (176, 142, 68)
    for px in range(11, 21):
        if arr[45, px, 3] > 200 and not is_outline(*arr[45, px, :3]):
            arr[45, px, :3] = (196, 166, 98)

    beard_pts = [
        (11, 20), (12, 21), (13, 22), (14, 22), (15, 22), (16, 22), (17, 22), (18, 22), (19, 21), (20, 20),
        (13, 21), (18, 21)
    ]
    for bx, by in beard_pts:
        if arr[by, bx, 3] > 200 and not is_outline(*arr[by, bx, :3]):
            sr, sg, sb = arr[by, bx, :3]
            arr[by, bx, :3] = (int(sr * 0.52), int(sg * 0.44), int(sb * 0.38))
    return Image.fromarray(arr, "RGBA")


def build_pak_anto(base: np.ndarray) -> Image.Image:
    """Pak Anto from clean npc_ayah.png -> salt-and-pepper grey hair, slate-blue safari shirt, navy trousers."""
    arr = base.copy()
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, a = arr[y, x]
            if a < 128 or is_outline(r, g, b):
                continue
            # Hair (y=2..17) & mustache (y=19..21): salt-and-pepper slate grey!
            if y <= 17 and not is_skin(r, g, b) and not (12 <= y <= 18 and 10 <= x <= 21 and lum(r, g, b) > 150):
                if lum(r, g, b) < 125:
                    t = (lum(r, g, b) - 20) / 85.0
                    arr[y, x, :3] = ramp_color(t, (66, 72, 82), (108, 116, 130), (156, 164, 178))
            # Safari neighborhood-watch shirt (y=24..41): slate steel-blue
            elif 24 <= y <= 41:
                if is_skin(r, g, b) and (x <= 7 or x >= 24 or (14 <= x <= 17 and y <= 26)):
                    continue
                if g >= r - 10 and g >= b - 10:
                    t = (lum(r, g, b) - 65) / 120.0
                    arr[y, x, :3] = ramp_color(t, (66, 86, 112), (104, 132, 162), (144, 172, 200))
            # Trousers (y=42..59): neat dark charcoal-navy
            elif 42 <= y <= 59:
                if is_skin(r, g, b) and (x <= 6 or x >= 25) and y <= 47:
                    continue
                if y == 42 and 10 <= x <= 21:
                    arr[y, x, :3] = (46, 42, 42)
                else:
                    t = (lum(r, g, b) - 40) / 120.0
                    arr[y, x, :3] = ramp_color(t, (36, 44, 58), (58, 70, 88), (86, 102, 124))

    # Crisp safari chest pockets & center button placket
    for py in range(27, 41):
        if arr[py, 15, 3] > 200:
            arr[py, 15, :3] = (72, 92, 118) if py % 3 != 0 else (210, 218, 230)
    for px in range(10, 14):
        arr[31, px, :3] = (68, 88, 114)
        arr[35, px, :3] = (68, 88, 114)
    for px in range(18, 22):
        arr[31, px, :3] = (68, 88, 114)
        arr[35, px, :3] = (68, 88, 114)
    return Image.fromarray(arr, "RGBA")


def build_clean_3frame_sheet(front: Image.Image) -> Image.Image:
    """Build a crisp, clean 96x64 3-frame spritesheet (down / back-hint / subtle-side)."""
    sheet = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
    # Frame 0: front
    sheet.paste(front, (0, 0))
    # Frame 1: clean shaded back silhouette (hair across back of head, smooth shirt back)
    back = front.copy()
    barr = np.array(back)
    for y in range(11, 23):
        for x in range(8, 24):
            if barr[y, x, 3] > 200 and not is_outline(*barr[y, x, :3]):
                barr[y, x, :3] = (76, 54, 42) if (x + y) % 3 else (96, 70, 54)
    sheet.paste(Image.fromarray(barr, "RGBA"), (32, 0))
    # Frame 2: mirrored clean front for side fallback
    side = front.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet.paste(side, (64, 0))
    return sheet


def main():
    kasir = load_npc("npc_kasir_minimarket")
    kosm = load_npc("npc_penjaga_kosmetik")
    game_op = load_npc("npc_penjaga_game")
    ayah = load_npc("npc_ayah")

    budi = build_budi(kasir)
    rani = build_rani(kosm)
    coach = build_coach_tegar(game_op)
    ustadz = build_ustadz_farhan(kasir)
    pak_anto = build_pak_anto(ayah)

    # Overwrite ALL individual sprites (including corrupted npc_budi_v6.png!)
    budi.save(os.path.join(NPC_DIR, "npc_budi.png"), "PNG", optimize=True)
    budi.save(os.path.join(NPC_DIR, "npc_budi_v6.png"), "PNG", optimize=True)
    build_clean_3frame_sheet(budi).save(os.path.join(NPC_DIR, "npc_sheet_budi_v6.png"), "PNG", optimize=True)
    rani.save(os.path.join(NPC_DIR, "npc_siti.png"), "PNG", optimize=True)
    coach.save(os.path.join(NPC_DIR, "npc_coach_tegar.png"), "PNG", optimize=True)
    ustadz.save(os.path.join(NPC_DIR, "npc_ustadz_farhan.png"), "PNG", optimize=True)
    pak_anto.save(os.path.join(NPC_DIR, "npc_pak_anto.png"), "PNG", optimize=True)

    # Update npc_sheet_friends.png (64x64: frame 0=Budi, frame 1=Rani)
    friends = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    friends.paste(budi, (0, 0))
    friends.paste(rani, (32, 0))
    friends.save(os.path.join(NPC_DIR, "npc_sheet_friends.png"), "PNG", optimize=True)

    # Build 6x2 visual QA sheet (ALL 12 canonical NPCs side-by-side at 6x nearest-neighbor!)
    all_names = [
        ("Budi (NEW)", budi),
        ("Rani (NEW)", rani),
        ("Coach Tegar (NEW)", coach),
        ("Ustadz Farhan (NEW)", ustadz),
        ("Pak Anto (NEW)", pak_anto),
        ("Ibu", Image.open(os.path.join(NPC_DIR, "npc_ibu.png")).convert("RGBA")),
        ("Ayah", Image.open(os.path.join(NPC_DIR, "npc_ayah.png")).convert("RGBA")),
        ("Ibu Sri", Image.open(os.path.join(NPC_DIR, "npc_penjual_kantin.png")).convert("RGBA")),
        ("Rian", Image.open(os.path.join(NPC_DIR, "npc_kasir_minimarket.png")).convert("RGBA")),
        ("Mbak Maya", Image.open(os.path.join(NPC_DIR, "npc_penjaga_kosmetik.png")).convert("RGBA")),
        ("Bang Dodi", Image.open(os.path.join(NPC_DIR, "npc_petugas_spbu.png")).convert("RGBA")),
        ("Kak Riko", Image.open(os.path.join(NPC_DIR, "npc_penjaga_game.png")).convert("RGBA")),
    ]
    sc = 4
    cw, ch = 175, 290
    sheet = Image.new("RGB", (cw * 6, ch * 2), (62, 88, 52))
    d = ImageDraw.Draw(sheet)
    for i, (lbl, im) in enumerate(all_names):
        c, r = i % 6, i // 6
        x0, y0 = c * cw, r * ch
        z = im.resize((32 * sc, 64 * sc), Image.Resampling.NEAREST)
        d.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + ch - 2], outline=(217, 164, 65), width=1)
        sheet.paste(z, (x0 + (cw - z.width) // 2, y0 + 26), z)
        d.rectangle([x0 + 4, y0 + 4, x0 + cw - 4, y0 + 22], fill=(18, 26, 46))
        d.text((x0 + 8, y0 + 8), lbl, fill=(255, 224, 130))
    sheet.save(QA_OUT, "PNG")
    print(f"Rebuilt Budi, Rani, Coach Tegar, Ustadz Farhan, Pak Anto & saved QA: {QA_OUT}")


if __name__ == "__main__":
    main()
