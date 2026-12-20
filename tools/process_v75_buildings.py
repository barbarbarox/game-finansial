#!/usr/bin/env python3
"""
tools/process_v75_buildings.py — Extract, chroma-key, despill, and pixel-fit all 7 AI-generated
2D pixel-art RPG buildings into assets/buildings/ matching exact grid footprints of town_hub.
"""

import os
import numpy as np
from collections import deque
from PIL import Image, ImageDraw

BRAIN = "/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25"
OUT_DIR = "/home/abarox/Desktop/prototipe web statis game/game/assets/buildings"
QA_PATH = os.path.join(BRAIN, "scratch/v75_buildings_qa.png")
os.makedirs(os.path.dirname(QA_PATH), exist_ok=True)


def chroma_key_magenta(im_rgb: Image.Image) -> Image.Image:
    """Border-connected + near-magenta floodfill with aggressive despill for JPEG magenta sheets."""
    rgba = np.array(im_rgb.convert("RGBA"))
    r = rgba[:, :, 0].astype(np.int16)
    g = rgba[:, :, 1].astype(np.int16)
    b = rgba[:, :, 2].astype(np.int16)

    # Pure / JPEG-compressed magenta detector: strong R & B, low G
    is_mag = (r > 165) & (b > 165) & (g < 115) & ((r - g) > 75) & ((b - g) > 75)
    # Also catch slightly darker/lighter magenta anti-alias fringes connected to background
    is_soft_mag = (r > 130) & (b > 130) & (g < 135) & ((r - g) > 45) & ((b - g) > 45)

    H, W = is_mag.shape
    bg = np.zeros((H, W), dtype=bool)
    q = deque()

    # Seed from all 4 borders
    for x in range(W):
        if is_soft_mag[0, x]:
            bg[0, x] = True
            q.append((0, x))
        if is_soft_mag[H - 1, x]:
            bg[H - 1, x] = True
            q.append((H - 1, x))
    for y in range(H):
        if is_soft_mag[y, 0] and not bg[y, 0]:
            bg[y, 0] = True
            q.append((y, 0))
        if is_soft_mag[y, W - 1] and not bg[y, W - 1]:
            bg[y, W - 1] = True
            q.append((y, W - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and not bg[ny, nx]:
                if is_soft_mag[ny, nx]:
                    bg[ny, nx] = True
                    q.append((ny, nx))

    # Also remove any enclosed pure magenta pockets (e.g. under SPBU canopy arches or between pillars!)
    enclosed_mag = is_mag & (~bg)
    bg = bg | enclosed_mag

    # Dilate background by 1px into any remaining pinkish fringe pixels
    padded = np.pad(bg, 1, mode='constant', constant_values=False)
    neighbor_bg = (
        padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:] |
        padded[:-2, :-2]  | padded[:-2, 2:]  | padded[2:, :-2]  | padded[2:, 2:]
    )
    pink_fringe = neighbor_bg & (~bg) & (r > g + 22) & (b > g + 22)
    bg = bg | pink_fringe

    out = rgba.copy()
    out[bg, 3] = 0

    # Despill 1px border of surviving opaque pixels next to transparent bg
    padded2 = np.pad(bg, 1, mode='constant', constant_values=False)
    edge = (padded2[:-2, 1:-1] | padded2[2:, 1:-1] | padded2[1:-1, :-2] | padded2[1:-1, 2:]) & (~bg)
    er = out[:, :, 0].astype(np.int16)
    eg = out[:, :, 1].astype(np.int16)
    eb = out[:, :, 2].astype(np.int16)
    # Any edge pixel with strong magenta cast -> neutralize toward dark outline or neutral gray
    cast = edge & ((er - eg) > 18) & ((eb - eg) > 18)
    # Pull R & B down toward G for neutral dark edge
    avg = np.clip(eg, 18, 90).astype(np.uint8)
    out[cast, 0] = np.minimum(out[cast, 0], avg[cast] + 15)
    out[cast, 2] = np.minimum(out[cast, 2], avg[cast] + 15)

    return Image.fromarray(out, "RGBA")


def crop_tight(im: Image.Image) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    return im.crop(bbox)


def fit_bottom_center(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Scale preserving aspect ratio to fit neatly within (target_w, target_h), anchored at bottom-center."""
    cw, ch = im.size
    # Use slight margin only on top if needed; fill width/height crisply
    scale = min(target_w / cw, target_h / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))

    # LANCZOS downscale first on RGB and alpha separately to avoid dark/magenta premult halos,
    # then crisp alpha threshold so pixel art edges stay sharp & clean!
    arr = np.array(im)
    alpha = Image.fromarray(arr[:, :, 3]).resize((nw, nh), Image.Resampling.LANCZOS)
    # Premultiply-safe color resize using PIL RGBA LANCZOS
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    rarr = np.array(resized)
    aarr = np.array(alpha)
    # Crisp pixel-art alpha cutoff (>= 135 opaque, < 135 transparent)
    rarr[:, :, 3] = np.where(aarr >= 135, 255, 0).astype(np.uint8)
    clean = Image.fromarray(rarr, "RGBA")

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    px = (target_w - nw) // 2
    py = target_h - nh  # bottom-anchored on ground!
    canvas.paste(clean, (px, py), clean)
    return canvas


def find_vertical_split(keyed_full: Image.Image) -> int:
    """Find the center of the widest completely transparent vertical gap in the middle 40%-65% of the sheet."""
    arr = np.array(keyed_full)
    alpha = arr[:, :, 3]
    H, W = alpha.shape
    col_has_ink = (alpha > 10).any(axis=0)
    lo, hi = int(W * 0.35), int(W * 0.70)
    best_start, best_len = W // 2, 0
    cur_start, cur_len = None, 0
    for x in range(lo, hi):
        if not col_has_ink[x]:
            if cur_start is None:
                cur_start = x
                cur_len = 1
            else:
                cur_len += 1
            if cur_len > best_len:
                best_len = cur_len
                best_start = cur_start
        else:
            cur_start = None
            cur_len = 0
    if best_len > 0:
        return best_start + best_len // 2
    return W // 2


def process_pair(src_filename: str, left_name: str, left_size: tuple, right_name: str, right_size: tuple):
    im = Image.open(os.path.join(BRAIN, src_filename)).convert("RGB")
    full_keyed = chroma_key_magenta(im)
    W, H = full_keyed.size
    split_x = find_vertical_split(full_keyed)
    left_keyed = crop_tight(full_keyed.crop((0, 0, split_x, H)))
    right_keyed = crop_tight(full_keyed.crop((split_x, 0, W, H)))

    left_final = fit_bottom_center(left_keyed, *left_size)
    right_final = fit_bottom_center(right_keyed, *right_size)

    left_final.save(os.path.join(OUT_DIR, left_name), "PNG", optimize=True)
    right_final.save(os.path.join(OUT_DIR, right_name), "PNG", optimize=True)
    print(f"Saved {left_name} {left_final.size} (split_x={split_x}, raw crop {left_keyed.size})")
    print(f"Saved {right_name} {right_final.size} (split_x={split_x}, raw crop {right_keyed.size})")
    return (left_name, left_final), (right_name, right_final)


def process_single(src_filename: str, out_name: str, out_size: tuple):
    im = Image.open(os.path.join(BRAIN, src_filename)).convert("RGB")
    keyed = crop_tight(chroma_key_magenta(im))
    final = fit_bottom_center(keyed, *out_size)
    final.save(os.path.join(OUT_DIR, out_name), "PNG", optimize=True)
    print(f"Saved {out_name} {final.size} (raw crop {keyed.size})")
    return (out_name, final)


def main():
    items = []
    items.extend(process_pair(
        "masjid_and_gym_sheet_1797494187670.jpg",
        "bld_masjid.png", (224, 224),
        "bld_gym.png", (224, 192),
    ))
    items.extend(process_pair(
        "district_buildings_sheet_1797494188587.jpg",
        "bld_kampus.png", (288, 192),
        "bld_kantor.png", (192, 224),
    ))
    items.extend(process_pair(
        "indonesian_residential_buildings_sheet_v3_1797494384483.jpg",
        "bld_hunian_kos.png", (224, 192),
        "bld_apartemen.png", (224, 224),
    ))
    items.append(process_single(
        "bld_spbu_harmoni_1797494199586.jpg",
        "bld_spbu.png", (320, 160),
    ))

    # Also include bld_minimarket.png side-by-side in QA sheet to verify 100% style unity!
    ref_mini = Image.open(os.path.join(OUT_DIR, "bld_minimarket.png")).convert("RGBA")
    items.append(("REF: bld_minimarket.png", ref_mini))

    # Build 4x2 QA sheet on cozy grass-green background so any leftover magenta pixels jump out immediately
    cell_w, cell_h = 340, 260
    sheet = Image.new("RGBA", (cell_w * 4, cell_h * 2), (74, 107, 62, 255))
    d = ImageDraw.Draw(sheet)
    for idx, (label, img) in enumerate(items):
        col = idx % 4
        row = idx // 4
        x0 = col * cell_w
        y0 = row * cell_h
        d.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4], outline=(217, 164, 65, 255), width=1)
        px = x0 + (cell_w - img.width) // 2
        py = y0 + cell_h - 14 - img.height
        sheet.paste(img, (px, py), img)
        d.rectangle([x0 + 8, y0 + 8, x0 + 230, y0 + 26], fill=(18, 26, 46, 230))
        d.text((x0 + 14, y0 + 12), f"{label} ({img.width}x{img.height})", fill=(247, 238, 218, 255))

    sheet.save(QA_PATH, "PNG")
    print(f"Saved QA contact sheet: {QA_PATH}")


if __name__ == "__main__":
    main()
