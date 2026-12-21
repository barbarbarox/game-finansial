#!/usr/bin/env python3
"""
build_v84_trees_and_school_decor.py — Stardew Valley / Citampi Stories Pixel Trees & School Props.

Rebuilds flat legacy trees/bushes into richly textured, layered 16-bit pixel art
and creates iconic Indonesian high school courtyard props:
  - prop_tree_large.png   (64x96) — Lush multi-cluster Stardew/Citampi shade tree
  - prop_tree_small.png   (64x64) — Compact layered pixel shade tree
  - prop_tree_bunga.png   (64x96) — Blooming pink Tabebuya tropical ornamental tree
  - prop_bush.png         (32x32) — Layered pixel leafy bush with tiny wildflowers
  - prop_tiang_bendera.png (44x88) — Indonesian SMA ceremony flagpole (Merah Putih)
  - prop_papan_sekolah.png (56x44) — Roofed school Mading / announcement board
  - prop_pagar_sekolah.png (64x34) — Classic cream-brick & iron school front fence
"""

from pathlib import Path
import random
from PIL import Image, ImageDraw

OUT_DIR = Path('/home/abarox/Desktop/prototipe web statis game/game/assets/props')
QA_PATH = Path('/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch/v84_trees_and_school_qa.png')

OUT = (26, 36, 52, 255)
SHAD = (18, 28, 42, 92)

# Rich Stardew-inspired bark & canopy palettes
BARK_OUT  = (46, 30, 22, 255)
BARK_DARK = (86, 54, 36, 255)
BARK_MID  = (124, 80, 50, 255)
BARK_HI   = (162, 112, 72, 255)

LEAF_OUT  = (24, 48, 34, 255)
LEAF_SHAD = (38, 86, 50, 255)
LEAF_DARK = (56, 118, 62, 255)
LEAF_MID  = (84, 156, 74, 255)
LEAF_LT   = (124, 192, 88, 255)
LEAF_HI   = (170, 222, 114, 255)

BLOS_DARK = (196, 98, 134, 255)
BLOS_MID  = (238, 146, 178, 255)
BLOS_HI   = (255, 206, 222, 255)


def draw_pixel_cluster(px, W, H, cx, cy, rx, ry, col, rng, rough=0.18):
    """Draw an organic pixelated foliage puff with ragged natural leaf edges."""
    for y in range(max(1, int(cy - ry - 1)), min(H - 1, int(cy + ry + 2))):
        for x in range(max(1, int(cx - rx - 1)), min(W - 1, int(cx + rx + 2))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            dist = dx * dx + dy * dy
            jitter = (rng.random() - 0.5) * rough
            if dist + jitter <= 1.0:
                px[x, y] = col


def add_pixel_outline(im, outline_col):
    """Add crisp 1px dark pixel outline around non-transparent silhouette (4-connected)."""
    W, H = im.size
    src = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(H):
        for x in range(W):
            if src[x, y][3] == 0:
                has_nb = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < W and 0 <= ny < H and src[nx, ny][3] > 200:
                        has_nb = True
                        break
                if has_nb:
                    dst[x, y] = outline_col
    return out


def build_stardew_tree(W=64, H=96, blossom=False, seed=42):
    rng = random.Random(seed)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 1. Soft elliptical ground shadow (added separately after outline)
    cx = W // 2
    trunk_bot = H - 6
    trunk_top = int(H * 0.54) if H >= 80 else int(H * 0.58)

    # 2. Gnarled trunk with root flare & vertical bark grooves
    trunk = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tp = trunk.load()
    td = ImageDraw.Draw(trunk)
    half_w = 5 if H >= 80 else 4
    for y in range(trunk_top, trunk_bot):
        t = (y - trunk_top) / max(1, trunk_bot - trunk_top)
        flare = int(4 * (t ** 2.6)) if H >= 80 else int(3 * (t ** 2.4))
        w_l = half_w + flare
        w_r = half_w + flare
        for x in range(cx - w_l, cx + w_r + 1):
            rel = (x - (cx - w_l)) / max(1, w_l + w_r)
            if rel < 0.22:
                col = BARK_HI if (y + x) % 3 != 0 else BARK_MID
            elif rel < 0.55:
                col = BARK_MID if (y % 4 != 0 or x % 2 == 0) else BARK_DARK
            elif rel < 0.82:
                col = BARK_DARK
            else:
                col = BARK_OUT
            if y < trunk_top + 4:
                col = BARK_DARK  # cast shadow under canopy
            tp[x, y] = col
    # Exposed root bump detail
    td.rectangle([cx - half_w - 3, trunk_bot - 3, cx - 2, trunk_bot - 1], fill=BARK_MID)
    td.rectangle([cx + 2, trunk_bot - 3, cx + half_w + 3, trunk_bot - 1], fill=BARK_DARK)
    trunk = add_pixel_outline(trunk, BARK_OUT)

    # 3. Layered Stardew/Citampi multi-cluster canopy
    can = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cp = can.load()

    if H >= 80:
        # 64x96 grand shade tree
        base_puffs = [
            (cx, 38, 24, 21),
            (cx - 14, 44, 15, 13),
            (cx + 14, 44, 15, 13),
            (cx - 12, 26, 15, 14),
            (cx + 12, 26, 15, 14),
            (cx, 18, 16, 13),
        ]
        mid_puffs = [
            (cx - 12, 39, 12, 9),
            (cx + 11, 39, 12, 9),
            (cx, 33, 18, 13),
            (cx - 10, 23, 12, 10),
            (cx + 10, 24, 12, 10),
            (cx, 16, 13, 9),
        ]
        lt_puffs = [
            (cx - 12, 34, 8, 6),
            (cx + 9, 34, 8, 6),
            (cx - 2, 26, 12, 8),
            (cx - 9, 19, 9, 6),
            (cx + 8, 20, 8, 6),
            (cx - 1, 13, 9, 5),
        ]
        hi_puffs = [
            (cx - 9, 16, 5, 3),
            (cx + 6, 17, 5, 3),
            (cx - 3, 23, 6, 3),
            (cx - 14, 31, 4, 3),
            (cx + 10, 31, 4, 3),
            (cx - 1, 10, 5, 2.5),
        ]
    else:
        # 64x64 compact young tree
        base_puffs = [
            (cx, 25, 19, 15),
            (cx - 11, 30, 11, 10),
            (cx + 11, 30, 11, 10),
            (cx, 15, 13, 10),
        ]
        mid_puffs = [
            (cx - 9, 26, 9, 7),
            (cx + 9, 26, 9, 7),
            (cx, 21, 14, 9),
            (cx, 13, 10, 7),
        ]
        lt_puffs = [
            (cx - 8, 22, 6, 4),
            (cx + 7, 23, 6, 4),
            (cx - 1, 16, 9, 5),
            (cx - 1, 11, 6, 3.5),
        ]
        hi_puffs = [
            (cx - 6, 14, 4, 2.5),
            (cx + 5, 15, 3.5, 2),
            (cx - 2, 9, 4, 2),
        ]

    # Deep underside shadow pass
    for px_, py_, rx, ry in base_puffs:
        draw_pixel_cluster(cp, W, H, px_, py_ + 2, rx, ry, LEAF_SHAD, rng, rough=0.22)
    # Main dark foliage pass
    for px_, py_, rx, ry in base_puffs:
        draw_pixel_cluster(cp, W, H, px_, py_, rx - 1, ry - 1, LEAF_DARK, rng, rough=0.22)
    # Mid lush clusters
    for px_, py_, rx, ry in mid_puffs:
        draw_pixel_cluster(cp, W, H, px_, py_, rx, ry, LEAF_MID, rng, rough=0.20)
    # Sunlit upper-left clusters
    for px_, py_, rx, ry in lt_puffs:
        draw_pixel_cluster(cp, W, H, px_, py_, rx, ry, LEAF_LT, rng, rough=0.18)
    # Golden-green dappled crown highlights
    for px_, py_, rx, ry in hi_puffs:
        draw_pixel_cluster(cp, W, H, px_, py_, rx, ry, LEAF_HI, rng, rough=0.15)

    # Pixel leaf texture stipples (classic Stardew look!)
    for _ in range(95 if H >= 80 else 55):
        sx = rng.randint(8, W - 9)
        sy = rng.randint(8, int(H * 0.56))
        if cp[sx, sy][3] > 200:
            if sy > H * 0.42:
                cp[sx, sy] = LEAF_SHAD
            elif rng.random() < 0.45:
                cp[sx, sy] = LEAF_HI if sy < H * 0.30 else LEAF_LT
            else:
                cp[sx, sy] = LEAF_DARK

    # Optional Indonesian Tabebuya pink blossoms across canopy!
    if blossom:
        for _ in range(34):
            bx = rng.randint(10, W - 11)
            by = rng.randint(10, int(H * 0.50))
            if cp[bx, by][3] > 200:
                for ox, oy, bc in [(0, 0, BLOS_HI), (1, 0, BLOS_MID), (0, 1, BLOS_MID), (-1, 1, BLOS_DARK)]:
                    if 0 <= bx + ox < W and 0 <= by + oy < H and cp[bx + ox, by + oy][3] > 200:
                        cp[bx + ox, by + oy] = bc

    can = add_pixel_outline(can, LEAF_OUT)

    # Compose final: ground shadow -> trunk -> canopy
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    srx = 20 if H >= 80 else 15
    sd.ellipse([cx - srx, trunk_bot - 6, cx + srx, H - 1], fill=SHAD)

    im.alpha_composite(shadow)
    im.alpha_composite(trunk)
    im.alpha_composite(can)
    return im


def build_stardew_bush():
    W, H = 32, 32
    rng = random.Random(77)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(im)
    sd.ellipse([3, 24, 28, 30], fill=SHAD)

    can = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cp = can.load()
    for cx, cy, rx, ry, col in [
        (16, 19, 12, 9, LEAF_SHAD),
        (10, 20, 8, 7, LEAF_DARK),
        (22, 20, 8, 7, LEAF_DARK),
        (16, 16, 10, 8, LEAF_MID),
        (12, 14, 6, 5, LEAF_LT),
        (19, 15, 6, 5, LEAF_LT),
        (13, 12, 4, 2.5, LEAF_HI),
    ]:
        draw_pixel_cluster(cp, W, H, cx, cy, rx, ry, col, rng, rough=0.16)
    # 3 tiny wildflowers
    for fx, fy, fc in [(10, 16, (255, 224, 102, 255)), (17, 13, (255, 168, 198, 255)), (22, 18, (255, 248, 224, 255))]:
        cp[fx, fy] = fc
        cp[fx + 1, fy] = fc
    can = add_pixel_outline(can, LEAF_OUT)
    im.alpha_composite(can)
    return im


def build_tiang_bendera():
    """44x88 Indonesian SMA ceremony flagpole with waving Merah Putih."""
    W, H = 44, 88
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Shadow
    d.ellipse([6, 80, 32, 87], fill=SHAD)
    # 2-tier white ceramic ceremony pedestal
    d.rectangle([8, 75, 29, 84], fill=(224, 228, 236, 255), outline=OUT)
    d.rectangle([10, 76, 27, 79], fill=(248, 250, 255, 255))
    d.rectangle([12, 69, 25, 76], fill=(236, 240, 246, 255), outline=OUT)
    d.rectangle([14, 70, 23, 72], fill=(255, 255, 255, 255))
    # Tall metallic flagpole mast
    d.rectangle([17, 7, 20, 70], fill=(176, 186, 200, 255), outline=OUT)
    d.line([(18, 8), (18, 69)], fill=(242, 246, 252, 255))
    # Golden sphere finial at top
    d.ellipse([15, 2, 22, 9], fill=(242, 194, 72, 255), outline=OUT)
    d.point((17, 4), fill=(255, 246, 196, 255))
    # Crisp waving Sang Saka Merah Putih (top red, bottom white with subtle wave folds)
    for x in range(20, 42):
        wave = 1 if ((x - 20) // 6) % 2 == 1 else 0
        # Red top half
        y_top = 10 + wave
        d.line([(x, y_top), (x, y_top + 6)], fill=(216, 46, 46, 255) if wave == 0 else (188, 34, 38, 255))
        # White bottom half
        d.line([(x, y_top + 7), (x, y_top + 13)], fill=(248, 250, 255, 255) if wave == 0 else (218, 224, 236, 255))
        d.point((x, y_top - 1), fill=OUT)
        d.point((x, y_top + 14), fill=OUT)
    d.line([(42, 10), (42, 24)], fill=OUT)
    return im


def build_papan_sekolah():
    """56x44 roofed school Mading / announcement board."""
    W, H = 56, 44
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 38, W - 7, 43], fill=SHAD)
    # 2 sturdy posts
    d.rectangle([9, 16, 13, 41], fill=BARK_MID, outline=OUT)
    d.rectangle([W - 14, 16, W - 10, 41], fill=BARK_MID, outline=OUT)
    # Corkboard cabinet
    d.rectangle([6, 11, W - 7, 32], fill=(104, 72, 46, 255), outline=OUT)
    d.rectangle([9, 14, W - 10, 29], fill=(220, 194, 152, 255), outline=OUT)
    # Cute pinned school notices (white, sky-blue, yellow, coral)
    d.rectangle([11, 16, 20, 26], fill=(252, 252, 255, 255), outline=OUT)
    d.line([(13, 19), (18, 19)], fill=(90, 110, 140, 255))
    d.line([(13, 22), (18, 22)], fill=(90, 110, 140, 255))
    d.rectangle([22, 16, 33, 27], fill=(252, 236, 146, 255), outline=OUT)
    d.line([(24, 19), (31, 19)], fill=(140, 96, 42, 255))
    d.line([(24, 22), (30, 22)], fill=(140, 96, 42, 255))
    d.rectangle([35, 16, 44, 26], fill=(176, 224, 248, 255), outline=OUT)
    d.line([(37, 19), (42, 19)], fill=(48, 92, 136, 255))
    # Tiny green-tile canopy roof on top (matches SMA roof accent)
    d.polygon([(3, 12), (9, 4), (W - 10, 4), (W - 4, 12)], fill=(184, 90, 56, 255), outline=OUT)
    d.line([(9, 6), (W - 10, 6)], fill=(216, 122, 82, 255))
    return im


def build_pagar_sekolah():
    """64x34 classic Indonesian school low cream-brick wall with dark iron bars."""
    W, H = 64, 34
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 29, W - 3, 33], fill=SHAD)
    # Iron railings upper half
    d.rectangle([2, 6, W - 3, 9], fill=(56, 68, 86, 255), outline=OUT)
    for bx in range(6, W - 4, 8):
        d.rectangle([bx, 4, bx + 2, 19], fill=(68, 82, 102, 255), outline=OUT)
    # Cream concrete lower wall with green school accent trim
    d.rectangle([2, 17, W - 3, 31], fill=(238, 232, 214, 255), outline=OUT)
    d.rectangle([3, 18, W - 4, 21], fill=(104, 146, 114, 255))
    d.line([(3, 26), (W - 4, 26)], fill=(204, 196, 178, 255))
    # End concrete pillar caps
    for px in [1, W - 8]:
        d.rectangle([px, 3, px + 6, 31], fill=(228, 222, 204, 255), outline=OUT)
        d.rectangle([px + 1, 4, px + 5, 7], fill=(250, 246, 234, 255))
    return im


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = [
        ('prop_tree_large.png', build_stardew_tree(64, 96, blossom=False, seed=42)),
        ('prop_tree_small.png', build_stardew_tree(64, 64, blossom=False, seed=88)),
        ('prop_tree_bunga.png', build_stardew_tree(64, 96, blossom=True, seed=123)),
        ('prop_bush.png', build_stardew_bush()),
        ('prop_tiang_bendera.png', build_tiang_bendera()),
        ('prop_papan_sekolah.png', build_papan_sekolah()),
        ('prop_pagar_sekolah.png', build_pagar_sekolah()),
    ]
    for fname, im in items:
        im.save(OUT_DIR / fname)

    # Build 2x magnified QA preview sheet
    W, H = 960, 440
    sheet = Image.new('RGBA', (W, H), (36, 46, 64, 255))
    draw = ImageDraw.Draw(sheet)
    x, y, rh = 16, 16, 0
    for fname, im in items:
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        bw = max(big.width + 24, 130)
        if x + bw > W - 16:
            x = 16
            y += rh + 30
            rh = 0
        draw.rectangle([x, y, x + big.width + 8, y + big.height + 8], fill=(96, 136, 84, 255), outline=(224, 234, 244, 255))
        sheet.alpha_composite(big, (x + 4, y + 4))
        draw.text((x, y + big.height + 10), fname.replace('prop_', '').replace('.png', ''), fill=(244, 248, 254, 255))
        x += bw
        rh = max(rh, big.height + 24)
    sheet.save(QA_PATH)
    print(f'Generated {len(items)} Stardew/Citampi pixel trees & school props -> {QA_PATH}')


if __name__ == '__main__':
    main()
