#!/usr/bin/env python3
"""
Life Journey v7.7 — Build 6 distinct crisp 32x64 straight-front pixel-art
ambient SMA student NPC sprites (`npc_siswa_1..6.png`) matching our verified
v7.6 pixel NPC art style (`npc_budi.png` & `npc_siti.png`).
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

NPCS_DIR = Path("/home/abarox/Desktop/prototipe web statis game/game/assets/npcs")
SCRATCH = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def load_rgba(name: str) -> np.ndarray:
    return np.array(Image.open(NPCS_DIR / name).convert("RGBA"), dtype=np.uint8)


def recolor_region(arr, y0, y1, x0, x1, mask_fn, tint_rgb, strength=0.72):
    out = arr.copy()
    sub = out[y0:y1, x0:x1]
    a = sub[:, :, 3] > 20
    r = sub[:, :, 0].astype(np.float32)
    g = sub[:, :, 1].astype(np.float32)
    b = sub[:, :, 2].astype(np.float32)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    m = a & mask_fn(r, g, b, lum)
    tr, tg, tb = tint_rgb
    nr = np.clip((r * (1 - strength)) + (tr * np.clip(lum * 1.45, 0.28, 1.12)) * strength, 0, 255)
    ng = np.clip((g * (1 - strength)) + (tg * np.clip(lum * 1.45, 0.28, 1.12)) * strength, 0, 255)
    nb = np.clip((b * (1 - strength)) + (tb * np.clip(lum * 1.45, 0.28, 1.12)) * strength, 0, 255)
    sub[:, :, 0] = np.where(m, nr, sub[:, :, 0]).astype(np.uint8)
    sub[:, :, 1] = np.where(m, ng, sub[:, :, 1]).astype(np.uint8)
    sub[:, :, 2] = np.where(m, nb, sub[:, :, 2]).astype(np.uint8)
    out[y0:y1, x0:x1] = sub
    return out


def make_students():
    budi = load_rgba("npc_budi.png")
    rani = load_rgba("npc_siti.png")

    # 1. npc_siswa_1: Male SMA student — chestnut hair, crisp white SMA shirt & navy tie
    s1 = budi.copy()
    s1 = recolor_region(s1, 4, 24, 6, 26, lambda r, g, b, l: (l < 0.36) & (r < 110), (112, 74, 48), 0.78)
    for y in range(28, 39):
        for x in (15, 16):
            if s1[y, x, 3] > 20:
                s1[y, x, :3] = (52, 74, 118) if y % 2 == 0 else (40, 58, 96)

    # 2. npc_siswa_2: Female SMA student — jet-black hair (cleanly remove yellow clip), white SMA blouse, grey tie & pleated skirt
    s2 = rani.copy()
    s2 = recolor_region(s2, 4, 26, 4, 27, lambda r, g, b, l: (l < 0.45) | ((r > 175) & (g > 135) & (b < 120)), (32, 36, 50), 0.90)
    # Remove any warm clip pixel on right bangs (y=10..15, x=17..23)
    for y in range(10, 16):
        for x in range(16, 24):
            r, g, b, a = s2[y, x]
            if a > 20 and r > 140 and g > 110 and b < 110:
                s2[y, x, :3] = (34, 38, 52)
    s2 = recolor_region(s2, 26, 42, 9, 23, lambda r, g, b, l: (l > 0.48) & ((r - b) > 8), (242, 246, 252), 0.88)
    for y in range(28, 37):
        if s2[y, 15, 3] > 20:
            s2[y, 15, :3] = (100, 112, 134)
        if s2[y, 16, 3] > 20:
            s2[y, 16, :3] = (86, 98, 120)
    s2 = recolor_region(s2, 41, 53, 8, 24, lambda r, g, b, l: l < 0.65, (112, 124, 144), 0.72)

    # 3. npc_siswa_3: Hijabi SMA student — clean rounded white jilbab (ZERO stray ponytail or black hair!), white long-sleeve blouse, long grey skirt
    s3 = s2.copy()
    # Erase entire upper head hair/ponytail region cleanly (y=2..26, x=0..31) EXCEPT face skin/eyes (y=13..23, x=11..20)
    for y in range(2, 27):
        for x in range(0, 32):
            if not (13 <= y <= 23 and 12 <= x <= 19):
                s3[y, x, :] = 0
    # Draw smooth rounded white jilbab with dark slate outline around head (y=4..26, x=8..24)
    for y in range(4, 27):
        for x in range(8, 25):
            dx = (x - 16.0) / 8.0
            dy = (y - 16.0) / 11.5
            dist = dx * dx + dy * dy
            in_face = (14 <= y <= 23) and (12 <= x <= 19)
            if in_face:
                continue
            if dist <= 1.0:
                is_outline = dist > 0.78
                is_shadow = (not is_outline) and (x <= 10 or x >= 22 or y <= 6 or y >= 24)
                s3[y, x, 3] = 255
                if is_outline:
                    s3[y, x, :3] = (72, 82, 102)
                elif is_shadow:
                    s3[y, x, :3] = (212, 220, 234)
                else:
                    s3[y, x, :3] = (246, 249, 254)
    # Clean hijab drape over chest (y=25..34)
    for y in range(25, 35):
        half = 6 if y < 30 else max(2, 6 - (y - 29))
        for x in range(16 - half, 17 + half):
            s3[y, x, 3] = 255
            border = (y == 34 or x == 16 - half or x == 16 + half)
            s3[y, x, :3] = (176, 186, 206) if border else (246, 249, 254)
    # White long sleeves covering arms cleanly (y=27..41, x=7..10 and x=22..25)
    for y in range(27, 40):
        for x in list(range(7, 11)) + list(range(22, 26)):
            if s3[y, x, 3] > 20:
                s3[y, x, :3] = (232, 238, 248) if (x in (7, 25)) else (246, 248, 252)
    # Long grey skirt down to ankles (y=41..58)
    for y in range(41, 58):
        for x in range(10, 22):
            s3[y, x, 3] = 255
            if x in (10, 21):
                s3[y, x, :3] = (62, 72, 90)
            elif x in (13, 16, 19):
                s3[y, x, :3] = (88, 100, 120)
            else:
                s3[y, x, :3] = (118, 130, 152)

    # 4. npc_siswa_4: Studious male SMA student — tidy dark-navy cardigan vest (soft V-neck) + crisp glasses right across eyes (y=15..17)
    s4 = budi.copy()
    s4 = recolor_region(s4, 4, 22, 6, 26, lambda r, g, b, l: l < 0.35, (86, 58, 42), 0.72)
    # Soft V-neck navy sweater vest over white shirt (leaving collar + tie visible!)
    for y in range(28, 40):
        for x in range(10, 22):
            if s4[y, x, 3] > 20:
                v_open = (y < 33 and abs(x - 15.5) <= max(1.0, 3.2 - (y - 28) * 0.55))
                if not v_open:
                    edge = (x in (10, 21) or y == 39)
                    s4[y, x, :3] = (34, 48, 78) if edge else (48, 66, 104)
    # Crisp thin dark rim glasses directly over eye row (y=15..17)
    for x in range(11, 21):
        s4[15, x, :3] = (36, 42, 58)
    for x in (11, 15, 16, 20):
        s4[16, x, :3] = (36, 42, 58)
    for x in (12, 13, 14, 17, 18, 19):
        s4[17, x, :3] = (52, 60, 80)

    # 5. npc_siswa_5: Cheerful female SMA student — warm brown hair, pink hairclip only (remove yellow!), pastel sky-blue cardigan
    s5 = rani.copy()
    # First remove yellow hairclip cleanly
    for y in range(10, 16):
        for x in range(16, 24):
            r, g, b, a = s5[y, x]
            if a > 20 and r > 150 and g > 110 and b < 110:
                s5[y, x, :3] = (78, 46, 32)
    s5 = recolor_region(s5, 4, 26, 4, 27, lambda r, g, b, l: l < 0.42, (124, 68, 46), 0.68)
    # Soft pink ribbon/clip on left bangs
    for y in (12, 13):
        for x in (11, 12, 13):
            if s5[y, x, 3] > 20:
                s5[y, x, :3] = (234, 118, 154)
    # Pastel blue cardigan over white SMA blouse
    s5 = recolor_region(s5, 26, 42, 9, 23, lambda r, g, b, l: (l > 0.50) & ((r - b) > 10), (156, 188, 224), 0.78)

    # 6. npc_siswa_6: Cool male SMA student — olive open jacket over white SMA shirt & grey tie
    s6 = budi.copy()
    s6 = recolor_region(s6, 4, 22, 7, 25, lambda r, g, b, l: l < 0.35, (58, 46, 38), 0.65)
    for y in range(27, 41):
        for x in range(10, 22):
            if s6[y, x, 3] > 20 and not (14 <= x <= 17):
                edge = (x in (10, 13, 18, 21) or y == 40)
                s6[y, x, :3] = (64, 92, 72) if edge else (88, 122, 94)

    students = [
        ("npc_siswa_1.png", s1),
        ("npc_siswa_2.png", s2),
        ("npc_siswa_3.png", s3),
        ("npc_siswa_4.png", s4),
        ("npc_siswa_5.png", s5),
        ("npc_siswa_6.png", s6),
    ]

    scale = 4
    pad = 16
    cell_w, cell_h = 32 * scale, 64 * scale
    qa = Image.new("RGB", (len(students) * (cell_w + pad) + pad, cell_h + 44), (30, 38, 56))
    draw = ImageDraw.Draw(qa)

    for idx, (fname, arr) in enumerate(students):
        im = Image.fromarray(arr, mode="RGBA")
        im.save(NPCS_DIR / fname, format="PNG", optimize=True)
        x = pad + idx * (cell_w + pad)
        y = 12
        draw.rectangle((x, y, x + cell_w, y + cell_h), fill=(48, 58, 82), outline=(88, 102, 134))
        zoomed = im.resize((cell_w, cell_h), Image.Resampling.NEAREST)
        qa.paste(zoomed, (x, y), zoomed)
        draw.text((x + 6, y + cell_h + 6), fname.replace(".png", ""), fill=(235, 240, 250))

    qa_path = SCRATCH / "v77_school_students_qa.png"
    qa.save(qa_path, format="PNG")
    print("Rebuilt all 6 school student sprites + QA sheet!")


if __name__ == "__main__":
    make_students()
