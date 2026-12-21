#!/usr/bin/env python3
"""
Life Journey v7.8 — True Stardew Valley Pixel NPC Builder.

Rebuilds ALL 12 canonical NPCs, ALL 6 ambient school students, and ALL NPC
spritesheets (`npc_sheet_family`, `npc_sheet_friends`, `npc_sheet_vendors`,
`npc_sheet_budi_v6`) using the EXACT Stardew Valley proportions, compact head,
pixel grid, eye style, and warm shading of `char_player_m_casual.png` &
`char_player_f_casual.png` (cropped cleanly to 32x64).

Zero chibi heads anywhere in gameplay!
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

GAME = Path("/home/abarox/Desktop/prototipe web statis game/game")
CHAR_DIR = GAME / "assets" / "characters"
NPC_DIR = GAME / "assets" / "npcs"
SCRATCH = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def extract_stardew_base(filename: str) -> np.ndarray:
    """Extract frame 0 (48x64) -> center crop x=8..40 -> exact 32x64 Stardew sprite."""
    im = Image.open(CHAR_DIR / filename).convert("RGBA")
    f0 = im.crop((8, 0, 40, 64))
    arr = np.array(f0, dtype=np.uint8)
    # Remove olive backpack straps cleanly from shoulders/chest (y=24..41)
    # In player_m/f, backpack straps are olive green (g > r and g > b) around x=8..11 and x=20..23
    for y in range(23, 42):
        for x in range(7, 25):
            r, g, b, a = arr[y, x]
            if a > 20 and g > r + 4 and g > b + 4 and r < 150:
                # Replace olive strap with clean shirt cream/white matching surrounding torso
                arr[y, x, :3] = (232, 224, 206) if (x in (9, 22)) else (244, 238, 224)
    return arr


def tint_region(arr, y0, y1, x0, x1, pred, target_rgb, strength=0.82, lum_boost=1.42):
    """Luminance-preserving pixel recolor inside a bounding box."""
    out = arr.copy()
    sub = out[y0:y1, x0:x1]
    a = sub[:, :, 3] > 20
    r = sub[:, :, 0].astype(np.float32)
    g = sub[:, :, 1].astype(np.float32)
    b = sub[:, :, 2].astype(np.float32)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    m = a & pred(r, g, b, lum)
    tr, tg, tb = target_rgb
    shade = np.clip(lum * lum_boost, 0.25, 1.12)
    nr = np.clip(r * (1 - strength) + tr * shade * strength, 0, 255)
    ng = np.clip(g * (1 - strength) + tg * shade * strength, 0, 255)
    nb = np.clip(b * (1 - strength) + tb * shade * strength, 0, 255)
    sub[:, :, 0] = np.where(m, nr, sub[:, :, 0]).astype(np.uint8)
    sub[:, :, 1] = np.where(m, ng, sub[:, :, 1]).astype(np.uint8)
    sub[:, :, 2] = np.where(m, nb, sub[:, :, 2]).astype(np.uint8)
    out[y0:y1, x0:x1] = sub
    return out


def is_hair(r, g, b, l):
    # Hair in base player sprites is dark warm brown (low lum) — excludes skin (high r & high lum)
    return (l < 0.42) & (~((r > 165) & (g > 120) & (b > 85)))


def is_shirt(r, g, b, l):
    # Light cream/white shirt in torso y=24..42, excluding skin hands/arms
    return (l > 0.56) & ((r - b) < 55)


def is_pants(r, g, b, l):
    # Dark navy jeans y=40..59
    return (b >= r - 8) & (l < 0.52)


def draw_rect(arr, y0, y1, x0, x1, fill_rgb, border_rgb=None, only_opaque=True):
    for y in range(y0, y1):
        for x in range(x0, x1):
            if 0 <= y < 64 and 0 <= x < 32:
                if only_opaque and arr[y, x, 3] < 20:
                    continue
                is_edge = border_rgb is not None and (y in (y0, y1 - 1) or x in (x0, x1 - 1))
                arr[y, x, :3] = border_rgb if is_edge else fill_rgb
                arr[y, x, 3] = 255


def draw_skirt(arr, y0, y1, x0, x1, base_rgb, shade_rgb, outline_rgb, socks=True):
    """Draw a crisp Stardew-style pleated or long skirt + optional white socks."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            arr[y, x, 3] = 255
            if x in (x0, x1 - 1) or y == y1 - 1:
                arr[y, x, :3] = outline_rgb
            elif x in (x0 + 3, 15, 16, x1 - 4):
                arr[y, x, :3] = shade_rgb
            else:
                arr[y, x, :3] = base_rgb
    if socks and y1 <= 54:
        # Show skin legs + clean white socks above shoes (y1..59)
        for y in range(y1, 59):
            for x in (11, 12, 13, 14, 17, 18, 19, 20):
                if arr[y, x, 3] > 20:
                    if y < 55:
                        arr[y, x, :3] = (232, 188, 150) if x in (12, 13, 18, 19) else (196, 148, 114)
                    else:
                        arr[y, x, :3] = (242, 245, 250) if x in (12, 13, 18, 19) else (198, 204, 218)


def add_long_sleeves(arr, main_rgb, shade_rgb):
    """Cover exposed forearms (y=32..40) with clean long/3-4 sleeves."""
    for y in range(30, 41):
        for x in list(range(6, 11)) + list(range(21, 26)):
            if arr[y, x, 3] > 20:
                arr[y, x, :3] = shade_rgb if x in (6, 10, 21, 25) else main_rgb


def build_all():
    base_m = extract_stardew_base("char_player_m_casual.png")
    base_f = extract_stardew_base("char_player_f_casual.png")

    # ── 1. BUDI (Energetic SMA Boy — crisp putih-abu uniform + OSIS emblem + grey tie) ──
    budi = base_m.copy()
    budi = tint_region(budi, 3, 24, 6, 26, is_hair, (108, 70, 44), 0.70, 1.55)
    budi = tint_region(budi, 24, 42, 7, 25, is_shirt, (244, 247, 252), 0.90, 1.12)
    # Crisp grey SMA collar & tie
    draw_rect(budi, 25, 27, 13, 19, (218, 224, 236), only_opaque=True)
    draw_rect(budi, 26, 39, 15, 17, (112, 124, 146), only_opaque=True)
    budi[38, 15:17, :3] = (82, 94, 114)
    # OSIS pocket badge on right chest
    budi[30:33, 19:21, :3] = (176, 142, 82)
    # Dark belt + slate-grey SMA trousers
    draw_rect(budi, 40, 42, 10, 22, (46, 52, 66), only_opaque=True)
    budi = tint_region(budi, 42, 60, 9, 23, is_pants, (124, 138, 162), 0.88, 1.65)

    # ── 2. RANI (Cheerful SMA Girl — dark hair + yellow hairclip + cream cardigan + slate-blue pleated skirt) ──
    rani = base_f.copy()
    rani = tint_region(rani, 3, 25, 6, 26, is_hair, (46, 36, 34), 0.78, 1.25)
    # Signature bright yellow hairclip on side bangs!
    draw_rect(rani, 11, 13, 19, 22, (248, 206, 62), only_opaque=True)
    # Cream cardigan over crisp white inner SMA blouse
    rani = tint_region(rani, 24, 42, 7, 25, is_shirt, (236, 220, 188), 0.85, 1.08)
    add_long_sleeves(rani, (232, 214, 180), (192, 172, 140))
    draw_rect(rani, 25, 41, 14, 18, (248, 250, 254), only_opaque=True)
    # Pleated slate-blue SMA skirt + white socks
    draw_skirt(rani, 41, 52, 10, 22, (114, 132, 164), (86, 102, 132), (56, 68, 92), socks=True)

    # ── 3. IBU (Warm Indonesian Mother — dark tied bun, cream blouse, terracotta apron, navy long skirt) ──
    ibu = base_f.copy()
    ibu = tint_region(ibu, 3, 24, 6, 26, is_hair, (38, 34, 38), 0.86, 1.18)
    # Rounded hair bun tucked gently at side-back of head
    for y in range(8, 13):
        for x in range(21, 25):
            if (y in (8, 12) and x in (21, 24)):
                continue
            ibu[y, x, :3] = (34, 30, 36) if (x == 24 or y in (8, 12)) else (48, 42, 48)
            ibu[y, x, 3] = 255
    # Cream blouse with 3/4 sleeves
    ibu = tint_region(ibu, 24, 42, 7, 25, is_shirt, (244, 236, 218), 0.85, 1.08)
    add_long_sleeves(ibu, (242, 232, 212), (204, 192, 168))
    # Warm terracotta-red apron bib, straps & skirt overlay
    draw_rect(ibu, 25, 30, 12, 14, (194, 86, 68), only_opaque=True)
    draw_rect(ibu, 25, 30, 18, 20, (194, 86, 68), only_opaque=True)
    draw_rect(ibu, 29, 51, 11, 21, (204, 92, 74), (154, 62, 48), only_opaque=True)
    draw_rect(ibu, 39, 41, 10, 22, (166, 68, 52), only_opaque=True)  # apron tie waist
    # Modest dark navy skirt hem below apron (y=51..58)
    draw_skirt(ibu, 51, 58, 10, 22, (58, 72, 98), (44, 56, 78), (32, 40, 58), socks=False)

    # ── 4. AYAH (Supportive Father — short dark hair w/ grey temples, mustache, navy batik shirt, charcoal pants) ──
    ayah = base_m.copy()
    ayah = tint_region(ayah, 3, 24, 6, 26, is_hair, (42, 44, 50), 0.88, 1.15)
    # Subtle grey hair at temples
    ayah[13:16, 9, :3] = (146, 152, 164)
    ayah[13:16, 22, :3] = (146, 152, 164)
    # Neat mustache right under nose (y=20, x=14..18)
    draw_rect(ayah, 20, 21, 14, 18, (48, 42, 44), only_opaque=True)
    # Navy batik-trim shirt
    ayah = tint_region(ayah, 24, 42, 7, 25, is_shirt, (56, 76, 112), 0.90, 1.05)
    add_long_sleeves(ayah, (54, 72, 108), (38, 52, 82))
    # Warm gold-brown batik placket down center
    for y in range(25, 41):
        ayah[y, 15:17, :3] = (174, 134, 92) if y % 2 == 0 else (126, 92, 62)
    # Dark charcoal trousers
    ayah = tint_region(ayah, 41, 60, 9, 23, is_pants, (74, 72, 78), 0.85, 1.35)

    # ── 5. BU SRI (Ibu Kantin — patterned warm headscarf, yellow-ochre apron over soft cream blouse) ──
    sri = base_f.copy()
    # Warm patterned headscarf / kerudung cap on top of head
    draw_rect(sri, 4, 13, 8, 24, (216, 168, 112), (146, 106, 68), only_opaque=True)
    for y in range(5, 12, 2):
        for x in range(10, 22, 3):
            if sri[y, x, 3] > 20:
                sri[y, x, :3] = (242, 218, 174)
    sri = tint_region(sri, 24, 42, 7, 25, is_shirt, (246, 238, 220), 0.85, 1.08)
    # Golden-ochre kantin apron
    draw_rect(sri, 28, 52, 11, 21, (224, 166, 64), (168, 116, 38), only_opaque=True)
    draw_rect(sri, 25, 29, 12, 14, (206, 148, 52), only_opaque=True)
    draw_rect(sri, 25, 29, 18, 20, (206, 148, 52), only_opaque=True)
    draw_skirt(sri, 52, 58, 10, 22, (108, 76, 56), (82, 56, 40), (56, 38, 28), socks=False)

    # ── 6. RIAN (Kasir Minimarket — crisp blue-red-yellow retail polo uniform + dark navy trousers) ──
    rian = base_m.copy()
    rian = tint_region(rian, 3, 24, 6, 26, is_hair, (44, 40, 48), 0.82, 1.25)
    # Blue minimarket uniform shirt with bright red/yellow chest stripe
    rian = tint_region(rian, 24, 42, 7, 25, is_shirt, (52, 116, 198), 0.92, 1.05)
    draw_rect(rian, 29, 31, 10, 22, (218, 56, 64), only_opaque=True)
    draw_rect(rian, 31, 32, 10, 22, (244, 202, 64), only_opaque=True)
    rian[27:29, 18:21, :3] = (245, 248, 255)  # name tag
    rian = tint_region(rian, 41, 60, 9, 23, is_pants, (48, 58, 84), 0.85, 1.35)

    # ── 7. MBAK MAYA (Beauty Advisor Kosmetik — stylish plum-chestnut hair, pastel rose blazer over white blouse, charcoal skirt) ──
    maya = base_f.copy()
    maya = tint_region(maya, 3, 25, 6, 26, is_hair, (88, 44, 56), 0.78, 1.35)
    maya = tint_region(maya, 24, 42, 7, 25, is_shirt, (238, 152, 178), 0.88, 1.06)
    add_long_sleeves(maya, (234, 146, 174), (192, 104, 134))
    draw_rect(maya, 25, 41, 14, 18, (250, 248, 252), only_opaque=True)  # white inner blouse
    draw_skirt(maya, 41, 53, 10, 22, (62, 66, 86), (46, 50, 68), (34, 36, 52), socks=False)

    # ── 8. BANG DODI (Petugas SPBU — red cap, bright red SPBU uniform w/ white collar & stripe, dark blue work pants) ──
    dodi = base_m.copy()
    # Red SPBU cap on top of head
    draw_rect(dodi, 4, 12, 9, 23, (212, 48, 52), (146, 28, 34), only_opaque=True)
    draw_rect(dodi, 11, 13, 8, 24, (176, 36, 40), only_opaque=False)  # visor
    dodi[7:9, 15:17, :3] = (248, 248, 252)  # emblem on cap
    # Bright red SPBU polo uniform
    dodi = tint_region(dodi, 24, 42, 7, 25, is_shirt, (214, 54, 58), 0.92, 1.05)
    draw_rect(dodi, 25, 27, 12, 20, (244, 246, 250), only_opaque=True)
    draw_rect(dodi, 32, 34, 10, 22, (244, 246, 250), only_opaque=True)
    dodi = tint_region(dodi, 41, 60, 9, 23, is_pants, (44, 62, 96), 0.85, 1.35)

    # ── 9. KAK RIKO (Operator Game Center — dark stylish hair, cyan headphones on neck, dark esports hoodie) ──
    riko = base_m.copy()
    riko = tint_region(riko, 3, 24, 6, 26, is_hair, (42, 42, 64), 0.85, 1.20)
    # Dark esports hoodie with neon cyan trim & logo
    riko = tint_region(riko, 24, 42, 7, 25, is_shirt, (56, 52, 84), 0.92, 1.04)
    add_long_sleeves(riko, (52, 48, 80), (36, 34, 58))
    # Cool cyan headphones resting around neck!
    draw_rect(riko, 24, 28, 11, 13, (62, 214, 224), only_opaque=True)
    draw_rect(riko, 24, 28, 19, 21, (62, 214, 224), only_opaque=True)
    draw_rect(riko, 27, 29, 13, 19, (42, 166, 182), only_opaque=True)
    # Neon magenta/cyan graphic on chest
    draw_rect(riko, 32, 35, 14, 18, (224, 92, 178), only_opaque=True)
    riko = tint_region(riko, 41, 60, 9, 23, is_pants, (46, 48, 62), 0.88, 1.30)

    # ── 10. PAK ANTO (Warga Kota — salt-and-pepper grey hair, steel-blue safari shirt, khaki trousers) ──
    anto = base_m.copy()
    anto = tint_region(anto, 3, 24, 6, 26, is_hair, (132, 138, 148), 0.88, 1.35)
    draw_rect(anto, 20, 21, 14, 18, (116, 122, 134), only_opaque=True)  # grey mustache below nose
    anto = tint_region(anto, 24, 42, 7, 25, is_shirt, (98, 128, 158), 0.88, 1.08)
    # Two safari chest pockets
    draw_rect(anto, 29, 33, 11, 14, (74, 102, 132), only_opaque=True)
    draw_rect(anto, 29, 33, 18, 21, (74, 102, 132), only_opaque=True)
    anto = tint_region(anto, 41, 60, 9, 23, is_pants, (132, 118, 92), 0.85, 1.55)

    # ── 11. COACH TEGAR (Gym Trainer — orange headband, sporty navy+orange track jacket, dark athletic pants) ──
    tegar = base_m.copy()
    tegar = tint_region(tegar, 3, 24, 6, 26, is_hair, (36, 36, 44), 0.86, 1.15)
    # Bright orange sporty forehead headband!
    draw_rect(tegar, 10, 12, 9, 23, (238, 118, 42), (176, 74, 22), only_opaque=True)
    # Sporty navy & orange jacket
    tegar = tint_region(tegar, 24, 42, 7, 25, is_shirt, (42, 58, 92), 0.92, 1.05)
    draw_rect(tegar, 25, 40, 15, 17, (238, 122, 44), only_opaque=True)  # orange zip center
    draw_rect(tegar, 26, 31, 10, 12, (238, 122, 44), only_opaque=True)  # shoulder accent
    draw_rect(tegar, 26, 31, 20, 22, (238, 122, 44), only_opaque=True)
    tegar = tint_region(tegar, 41, 60, 9, 23, is_pants, (42, 46, 58), 0.88, 1.30)
    # Orange side stripes on track pants
    for y in range(42, 57):
        tegar[y, 10, :3] = (232, 118, 42)
        tegar[y, 21, :3] = (232, 118, 42)

    # ── 12. USTADZ FARHAN (Masjid Mentor — white peci cap w/ gold rim, trimmed beard, cream baju koko w/ gold placket, emerald trousers) ──
    ustadz = base_m.copy()
    # Rounded ivory-white peci cap on crown
    draw_rect(ustadz, 3, 11, 9, 23, (244, 244, 248), (156, 162, 178), only_opaque=True)
    draw_rect(ustadz, 9, 11, 9, 23, (212, 178, 96), only_opaque=True)  # subtle gold trim
    # Gentle trimmed beard along chin (y=21..23)
    draw_rect(ustadz, 21, 23, 13, 19, (74, 62, 54), only_opaque=True)
    # Cream baju koko tunic extending down cleanly + long sleeves
    ustadz = tint_region(ustadz, 24, 44, 7, 25, is_shirt, (244, 238, 220), 0.88, 1.08)
    add_long_sleeves(ustadz, (240, 234, 216), (200, 192, 172))
    draw_rect(ustadz, 40, 44, 10, 22, (238, 230, 210), (192, 182, 158), only_opaque=True)
    # Subtle gold embroidery placket on koko chest
    for y in range(25, 38):
        ustadz[y, 15:17, :3] = (206, 172, 94) if y % 2 == 0 else (234, 214, 154)
    # Deep emerald-slate trousers/sarung
    ustadz = tint_region(ustadz, 44, 60, 9, 23, is_pants, (44, 96, 82), 0.88, 1.40)

    # ── 6 AMBIENT SCHOOL STUDENTS (Stardew Valley Proportions — ALL SMA Putih-Abu!) ──
    # s1: Male SMA student — dark hair, navy tie
    s1 = budi.copy()
    s1 = tint_region(s1, 3, 24, 6, 26, is_hair, (42, 42, 52), 0.86, 1.18)
    draw_rect(s1, 26, 39, 15, 17, (56, 82, 134), only_opaque=True)

    # s2: Female SMA student — jet-black hair, crisp white SMA blouse, grey tie & pleated skirt
    s2 = base_f.copy()
    s2 = tint_region(s2, 3, 25, 6, 26, is_hair, (34, 36, 48), 0.88, 1.15)
    s2 = tint_region(s2, 24, 42, 7, 25, is_shirt, (244, 247, 252), 0.90, 1.12)
    draw_rect(s2, 26, 38, 15, 17, (106, 118, 140), only_opaque=True)
    draw_skirt(s2, 41, 52, 10, 22, (118, 130, 152), (88, 100, 122), (56, 66, 86), socks=True)

    # s3: Hijabi SMA student — clean rounded white jilbab + long-sleeve white SMA blouse + long grey skirt
    s3 = s2.copy()
    # Replace hair pixels outside face (y=4..25) with crisp white jilbab
    for y in range(4, 26):
        for x in range(7, 25):
            if s3[y, x, 3] < 20:
                continue
            in_face = (13 <= y <= 21) and (11 <= x <= 20)
            if not in_face:
                edge = (x <= 9 or x >= 22 or y <= 6 or y >= 24)
                s3[y, x, :3] = (206, 214, 228) if edge else (246, 249, 254)
    # Clean jilbab drape over shoulders/chest
    for y in range(23, 33):
        half = 6 if y < 29 else max(2, 6 - (y - 28))
        for x in range(16 - half, 16 + half):
            if s3[y, x, 3] > 20:
                border = (y == 32 or x == 16 - half or x == 16 + half - 1)
                s3[y, x, :3] = (186, 196, 214) if border else (246, 249, 254)
    add_long_sleeves(s3, (244, 247, 252), (206, 214, 228))
    draw_skirt(s3, 41, 58, 10, 22, (116, 128, 150), (88, 100, 120), (58, 68, 86), socks=False)

    # s4: Studious male SMA student — navy V-neck sweater vest + crisp pixel glasses
    s4 = budi.copy()
    s4 = tint_region(s4, 3, 24, 6, 26, is_hair, (84, 56, 38), 0.78, 1.38)
    for y in range(28, 40):
        for x in range(10, 22):
            if s4[y, x, 3] > 20:
                v_open = (y < 32 and abs(x - 15.5) <= max(1.0, 2.8 - (y - 28) * 0.6))
                if not v_open:
                    edge = (x in (10, 21) or y == 39)
                    s4[y, x, :3] = (38, 52, 84) if edge else (52, 72, 114)
    # Crisp thin dark-frame glasses directly across Stardew eyes (y=16..18)
    for x in range(11, 21):
        s4[16, x, :3] = (38, 44, 58)
    for x in (11, 14, 17, 20):
        s4[17, x, :3] = (38, 44, 58)
    for x in (12, 13, 18, 19):
        s4[18, x, :3] = (54, 62, 82)

    # s5: Cheerful female SMA student — warm auburn hair, pink ribbon, pastel-blue cardigan
    s5 = base_f.copy()
    s5 = tint_region(s5, 3, 25, 6, 26, is_hair, (132, 74, 52), 0.72, 1.40)
    draw_rect(s5, 10, 12, 11, 14, (238, 118, 156), only_opaque=True)
    s5 = tint_region(s5, 24, 42, 7, 25, is_shirt, (162, 196, 232), 0.85, 1.08)
    add_long_sleeves(s5, (158, 192, 228), (122, 154, 192))
    draw_rect(s5, 25, 41, 14, 18, (248, 250, 254), only_opaque=True)
    draw_skirt(s5, 41, 52, 10, 22, (112, 126, 152), (84, 98, 122), (56, 66, 86), socks=True)

    # s6: Cool male SMA student — olive varsity jacket open over white SMA shirt & grey tie
    s6 = budi.copy()
    s6 = tint_region(s6, 3, 24, 6, 26, is_hair, (56, 44, 38), 0.78, 1.25)
    for y in range(26, 40):
        for x in range(9, 23):
            if s6[y, x, 3] > 20 and not (14 <= x <= 17):
                edge = (x in (9, 13, 18, 22) or y == 39)
                s6[y, x, :3] = (62, 92, 70) if edge else (86, 122, 94)

    # Save all 18 individual 32x64 sprites + alias files
    singles = [
        ("npc_ibu.png", ibu),
        ("npc_ayah.png", ayah),
        ("npc_budi.png", budi),
        ("npc_budi_v6.png", budi),
        ("npc_siti.png", rani),
        ("npc_penjual_kantin.png", sri),
        ("npc_kasir_minimarket.png", rian),
        ("npc_penjaga_kosmetik.png", maya),
        ("npc_petugas_spbu.png", dodi),
        ("npc_penjaga_game.png", riko),
        ("npc_pak_anto.png", anto),
        ("npc_coach_tegar.png", tegar),
        ("npc_ustadz_farhan.png", ustadz),
        ("npc_siswa_1.png", s1),
        ("npc_siswa_2.png", s2),
        ("npc_siswa_3.png", s3),
        ("npc_siswa_4.png", s4),
        ("npc_siswa_5.png", s5),
        ("npc_siswa_6.png", s6),
    ]
    for fname, arr in singles:
        Image.fromarray(arr, mode="RGBA").save(NPC_DIR / fname, format="PNG", optimize=True)

    # Rebuild composite spritesheets so EVERY loader path uses the Stardew sprites!
    def save_strip(fname, arrs):
        strip = Image.new("RGBA", (32 * len(arrs), 64), (0, 0, 0, 0))
        for i, a in enumerate(arrs):
            strip.paste(Image.fromarray(a, mode="RGBA"), (i * 32, 0))
        strip.save(NPC_DIR / fname, format="PNG", optimize=True)

    save_strip("npc_sheet_family.png", [ibu, ayah])
    save_strip("npc_sheet_friends.png", [budi, rani])
    save_strip("npc_sheet_vendors.png", [sri, rian, maya, dodi, riko])
    save_strip("npc_sheet_budi_v6.png", [budi, budi, budi])

    # Build a crisp 3x7 QA contact sheet comparing Player M/F alongside ALL 18 Stardew NPCs!
    roster = [
        ("player_m", base_m),
        ("player_f", base_f),
        ("ibu", ibu),
        ("ayah", ayah),
        ("budi", budi),
        ("rani", rani),
        ("bu_sri", sri),
        ("rian", rian),
        ("mbak_maya", maya),
        ("bang_dodi", dodi),
        ("kak_riko", riko),
        ("pak_anto", anto),
        ("coach_tegar", tegar),
        ("ustadz_farhan", ustadz),
        ("siswa_1", s1),
        ("siswa_2", s2),
        ("siswa_3", s3),
        ("siswa_4", s4),
        ("siswa_5", s5),
        ("siswa_6", s6),
    ]
    cols = 10
    rows = 2
    scale = 3
    cw, ch = 32 * scale, 64 * scale
    pad, lh = 10, 22
    qa = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + lh + pad) + pad), (24, 32, 50))
    draw = ImageDraw.Draw(qa)
    for idx, (lbl, arr) in enumerate(roster):
        r, c = divmod(idx, cols)
        x = pad + c * (cw + pad)
        y = pad + r * (ch + lh + pad)
        draw.rectangle((x, y, x + cw, y + ch), fill=(40, 52, 76), outline=(78, 96, 130))
        z = Image.fromarray(arr, mode="RGBA").resize((cw, ch), Image.Resampling.NEAREST)
        qa.paste(z, (x, y), z)
        draw.text((x + 4, y + ch + 4), lbl, fill=(235, 240, 250))

    qa_path = SCRATCH / "v78_stardew_all_npcs_qa.png"
    qa.save(qa_path, format="PNG")
    print(f"Rebuilt ALL 18 Stardew NPCs + 4 sheets! Saved QA: {qa_path}")


if __name__ == "__main__":
    build_all()
