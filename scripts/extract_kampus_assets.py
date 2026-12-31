"""
extract_kampus_assets.py — Clean, zero-halo alpha extractor & scaler for all
Distrik Kampus ("Universitas Barox") v20.0 pixel-art sprite sheets.

Preserves internal whites (swans, Satpam white uniform shirt, limestone highlights)
by using border flood-fill + targeted background-hole clearing ONLY for open railings,
pergolas, canopies, and archways!
"""
import os
from collections import deque
import numpy as np
from PIL import Image, ImageOps

BRAIN = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25'
OUT_BLD = 'game/assets/buildings'
OUT_PROP = 'game/assets/props'
OUT_NPC = 'game/assets/npcs'
OUT_NPC_ACT = 'game/assets/npcs/actions'
SCRATCH = f'{BRAIN}/scratch'

os.makedirs(OUT_BLD, exist_ok=True)
os.makedirs(OUT_PROP, exist_ok=True)
os.makedirs(OUT_NPC, exist_ok=True)
os.makedirs(OUT_NPC_ACT, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)


def flood_remove_white_bg(im, tol=28, clear_enclosed_bright=False, enclosed_tol=18, min_hole_px=12, defringe=True):
    """
    Remove pure-white (#FFFFFF) studio background via 4-connected BFS from all border pixels.
    Optionally also clears pure-white enclosed holes (e.g., between wrought-iron bars or pergola slats).
    """
    rgba = np.array(im.convert('RGBA'))
    h, w, _ = rgba.shape
    r, g, b = rgba[:, :, 0].astype(np.int16), rgba[:, :, 1].astype(np.int16), rgba[:, :, 2].astype(np.int16)
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    is_bg_cand = (min_c >= 255 - tol) & ((max_c - min_c) <= 18)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_bg_cand[0, x]:
            bg[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x] and not bg[h - 1, x]:
            bg[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not bg[y, 0]:
            bg[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not bg[y, w - 1]:
            bg[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and is_bg_cand[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    if clear_enclosed_bright:
        # Clear pure-white interior gaps (between iron bars, wooden balusters, pergola beams)
        pure_white = (min_c >= 255 - enclosed_tol) & ((max_c - min_c) <= 10) & (~bg)
        visited = np.zeros((h, w), dtype=bool)
        ys, xs = np.where(pure_white)
        for sy, sx in zip(ys, xs):
            if visited[sy, sx]:
                continue
            comp = []
            cq = deque([(sy, sx)])
            visited[sy, sx] = True
            while cq:
                cy, cx = cq.popleft()
                comp.append((cy, cx))
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and pure_white[ny, nx]:
                        visited[ny, nx] = True
                        cq.append((ny, nx))
            if len(comp) >= min_hole_px:
                for cy, cx in comp:
                    bg[cy, cx] = True

    rgba[bg, 3] = 0

    if defringe:
        # Remove 1px bright semi-white halo directly touching transparent bg
        alpha = rgba[:, :, 3]
        trans = alpha == 0
        # Dilate trans by 1px
        near_bg = np.zeros_like(trans)
        near_bg[1:, :] |= trans[:-1, :]
        near_bg[:-1, :] |= trans[1:, :]
        near_bg[:, 1:] |= trans[:, :-1]
        near_bg[:, :-1] |= trans[:, 1:]
        halo = (~trans) & near_bg & (min_c >= 218) & ((max_c - min_c) <= 22)
        rgba[halo, 3] = 0

    return Image.fromarray(rgba)


def trim_alpha(im, pad=0):
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 20)
    if len(ys) == 0:
        return im
    y0, y1 = max(0, ys.min() - pad), min(arr.shape[0], ys.max() + 1 + pad)
    x0, x1 = max(0, xs.min() - pad), min(arr.shape[1], xs.max() + 1 + pad)
    return im.crop((x0, y0, x1, y1))


def find_bands(mask_1d, min_len=8, gap_merge=6):
    """Find contiguous foreground intervals along 1D boolean projection."""
    idx = np.where(mask_1d)[0]
    if len(idx) == 0:
        return []
    bands = []
    start = idx[0]
    prev = idx[0]
    for v in idx[1:]:
        if v - prev > gap_merge:
            if prev - start + 1 >= min_len:
                bands.append((start, prev + 1))
            start = v
        prev = v
    if prev - start + 1 >= min_len:
        bands.append((start, prev + 1))
    return bands


def resize_fit_width(im, target_w):
    scale = target_w / float(im.width)
    th = max(1, int(round(im.height * scale)))
    return im.resize((int(round(target_w)), th), Image.Resampling.LANCZOS)


def resize_exact(im, tw, th):
    return im.resize((int(round(tw)), int(round(th))), Image.Resampling.LANCZOS)


def place_in_cell(im, cw, ch, pad_bottom=2, max_h_ratio=0.92, max_w_ratio=0.92):
    """Center sprite horizontally & align bottom cleanly inside fixed spritesheet cell."""
    canvas = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    scale = min((cw * max_w_ratio) / max(1, im.width), (ch * max_h_ratio) / max(1, im.height))
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (cw - nw) // 2
    oy = ch - pad_bottom - nh
    canvas.paste(r, (ox, max(0, oy)), r)
    return canvas


def extract_sheet_grid(path, expected_rows, row_counts, tol=26, clear_holes_flags=None):
    """Extract sprites arranged in rows using foreground projections."""
    im = Image.open(path).convert('RGB')
    arr = np.array(im)
    fg = (arr.min(axis=2) < 236) | ((arr.max(axis=2) - arr.min(axis=2)) > 16)
    row_bands = find_bands(fg.any(axis=1), min_len=24, gap_merge=16)
    assert len(row_bands) == expected_rows, f"{path}: expected {expected_rows} rows, got {len(row_bands)}: {row_bands}"
    results = []
    idx_global = 0
    for r_i, (ry0, ry1) in enumerate(row_bands):
        sub_fg = fg[ry0:ry1, :]
        col_bands = find_bands(sub_fg.any(axis=0), min_len=16, gap_merge=14)
        assert len(col_bands) == row_counts[r_i], (
            f"{path} row {r_i}: expected {row_counts[r_i]} items, got {len(col_bands)}: {col_bands}"
        )
        row_items = []
        for cx0, cx1 in col_bands:
            crop = im.crop((max(0, cx0 - 6), max(0, ry0 - 6), min(im.width, cx1 + 6), min(im.height, ry1 + 6)))
            clear_h = False
            if clear_holes_flags and idx_global < len(clear_holes_flags):
                clear_h = clear_holes_flags[idx_global]
            clean = flood_remove_white_bg(crop, tol=tol, clear_enclosed_bright=clear_h, enclosed_tol=22, min_hole_px=8)
            clean = trim_alpha(clean, pad=1)
            row_items.append(clean)
            idx_global += 1
        results.append(row_items)
    return results


def main():
    saved = []

    # ── 1. Campus Buildings: Fakultas Sains & Auditorium ──────────────────────────
    b_rows = extract_sheet_grid(
        f'{BRAIN}/campus_buildings_sprite_sheet_1798678552170.jpg',
        expected_rows=1, row_counts=[2], tol=26
    )
    fak = resize_fit_width(b_rows[0][0], 384)   # Matches bld_kampus_perpus (384x536)!
    aud = resize_fit_width(b_rows[0][1], 400)   # Grand Auditorium flanking east wing!
    fak.save(f'{OUT_BLD}/bld_kampus_fakultas.png')
    aud.save(f'{OUT_BLD}/bld_kampus_auditorium.png')
    saved += [('bld_kampus_fakultas', fak), ('bld_kampus_auditorium', aud)]

    # ── 2. Gate "UNIVERSITAS BAROX" & Pos Satpam ──────────────────────────────────
    g_rows = extract_sheet_grid(
        f'{BRAIN}/universitas_barox_gate_satpam_sheet_1798678551729.jpg',
        expected_rows=2, row_counts=[1, 1], tol=26
    )
    # Gate spans x = 42..54 (12 tiles = 384px wide) with wide open drive-through center!
    gate = resize_fit_width(g_rows[0][0], 416)
    satpam_post = resize_fit_width(g_rows[1][0], 176)
    gate.save(f'{OUT_PROP}/prop_gerbang_unibarox.png')
    satpam_post.save(f'{OUT_PROP}/prop_pos_satpam_kampus.png')
    saved += [('prop_gerbang_unibarox', gate), ('prop_pos_satpam_kampus', satpam_post)]

    # ── 3. Stone Walls, Bridges & Timber Park (7 items across 2 rows: 4 + 3) ──────
    # Clear enclosed white holes for iron fence railings, balustrade & flowering wooden pergola!
    p_rows = extract_sheet_grid(
        f'{BRAIN}/campus_park_architectural_spritesheet_v2_1798678583260.jpg',
        expected_rows=2, row_counts=[4, 3], tol=26,
        clear_holes_flags=[True, True, False, True, False, False, True]
    )
    pagar_h = resize_fit_width(p_rows[0][0], 128)         # 4 tiles wide seamless perimeter wall!
    pagar_v = resize_exact(p_rows[0][1], 36, 128)         # 4 tiles tall seamless vertical wall!
    pagar_sudut = resize_fit_width(p_rows[0][2], 40)      # Corner stone pillar with lamp!
    pagar_sungai = resize_fit_width(p_rows[0][3], 128)    # 4 tiles wide low riverside balustrade!

    # Bridges span the rocky river vertically (y = 28.4 .. 34.6 -> ~200px tall)
    jembatan_utama = resize_exact(p_rows[1][0], 196, 224) # 6 tiles wide x 7 tiles tall grand bridge!
    jembatan_kayu = resize_exact(p_rows[1][1], 136, 204)  # 4.25 tiles wide x 6.4 tiles tall garden footbridge!
    pergola_kayu = resize_fit_width(p_rows[1][2], 148)    # Wooden lakeside viewing deck + flowering pergola!

    for name, img in [
        ('prop_pagar_batu_h', pagar_h),
        ('prop_pagar_batu_v', pagar_v),
        ('prop_pagar_batu_sudut', pagar_sudut),
        ('prop_pagar_sungai_batu', pagar_sungai),
        ('prop_jembatan_kampus_utama', jembatan_utama),
        ('prop_jembatan_kayu_batu', jembatan_kayu),
        ('prop_pergola_kayu', pergola_kayu),
    ]:
        img.save(f'{OUT_PROP}/{name}.png')
        saved.append((name, img))

    # ── 4. Campus Monument, Parking Canopy, Mading, River Rocks & Stone Planter ───
    pr_rows = extract_sheet_grid(
        f'{BRAIN}/campus_props_sheet_ortho_1798678572502.jpg',
        expected_rows=2, row_counts=[3, 3], tol=26,
        clear_holes_flags=[False, True, True, False, False, False]
    )
    tugu = resize_fit_width(pr_rows[0][0], 116)
    kanopi = resize_fit_width(pr_rows[0][1], 192)         # Wide 6-tile shaded parking canopy!
    mading = resize_fit_width(pr_rows[0][2], 84)
    batu_1 = resize_fit_width(pr_rows[1][0], 78)
    batu_2 = resize_fit_width(pr_rows[1][1], 72)
    planter = resize_fit_width(pr_rows[1][2], 74)

    for name, img in [
        ('prop_tugu_unibarox', tugu),
        ('prop_kanopi_parkir', kanopi),
        ('prop_mading_kampus', mading),
        ('prop_batu_sungai_1', batu_1),
        ('prop_batu_sungai_2', batu_2),
        ('prop_planter_kampus', planter),
    ]:
        img.save(f'{OUT_PROP}/{name}.png')
        saved.append((name, img))

    # ── 5. Swans (4 frames), Ducks/Itik (4 frames) & Satpam Kampus NPC ────────────
    # Note: NEVER enable clear_enclosed_bright here so white swan feathers & Satpam white shirt stay 100% opaque!
    w_rows = extract_sheet_grid(
        f'{BRAIN}/sprite_sheet_swan_duck_satpam_v2_1798678583582.jpg',
        expected_rows=3, row_counts=[4, 4, 4], tol=24,
        clear_holes_flags=[False] * 12
    )

    # Swan spritesheet: 4 frames of 40x36 (160x36) so swan looks crisp and graceful on river!
    swan_sheet = Image.new('RGBA', (40 * 4, 36), (0, 0, 0, 0))
    for i, fr in enumerate(w_rows[0]):
        cell = place_in_cell(fr, 40, 36, pad_bottom=3, max_h_ratio=0.88, max_w_ratio=0.90)
        swan_sheet.paste(cell, (i * 40, 0), cell)
    swan_sheet.save(f'{OUT_PROP}/critter_angsa.png')
    saved.append(('critter_angsa', swan_sheet))

    # Duck/Itik spritesheet: 4 frames of 32x28 (128x28) — cute proportional mallard/itik!
    duck_sheet = Image.new('RGBA', (32 * 4, 28), (0, 0, 0, 0))
    for i, fr in enumerate(w_rows[1]):
        cell = place_in_cell(fr, 32, 28, pad_bottom=3, max_h_ratio=0.84, max_w_ratio=0.88)
        duck_sheet.paste(cell, (i * 32, 0), cell)
    duck_sheet.save(f'{OUT_PROP}/critter_itik.png')
    saved.append(('critter_itik', duck_sheet))

    # Satpam Kampus NPC:
    # Base sheet (192x64 = 4x 48x64: idle, breathe, blink, smile/idle) + Action sheet (480x64 = 10x 48x64)!
    sat_front = place_in_cell(w_rows[2][0], 48, 64, pad_bottom=2, max_h_ratio=0.90, max_w_ratio=0.86)
    sat_back  = place_in_cell(w_rows[2][1], 48, 64, pad_bottom=2, max_h_ratio=0.90, max_w_ratio=0.86)
    sat_r1    = place_in_cell(w_rows[2][2], 48, 64, pad_bottom=2, max_h_ratio=0.90, max_w_ratio=0.86)
    sat_r2    = place_in_cell(w_rows[2][3], 48, 64, pad_bottom=2, max_h_ratio=0.90, max_w_ratio=0.86)

    # Subtle 1px breathe frame for idle life — exact 6-frame 288x64 sheet matching all game NPCs!
    sat_breathe = Image.new('RGBA', (48, 64), (0, 0, 0, 0))
    sat_breathe.paste(sat_front, (0, 1), sat_front)
    sat_base = Image.new('RGBA', (48 * 6, 64), (0, 0, 0, 0))
    for i, fr in enumerate([sat_front, sat_breathe, sat_front, sat_front, sat_breathe, sat_front]):
        sat_base.paste(fr, (i * 48, 0), fr)
    sat_base.save(f'{OUT_NPC}/npc_satpam_kampus.png')

    # Action sheet: 0=walkD1, 1=walkD2, 2=walkU1, 3=walkU2, 4=walkR1, 5=walkR2, 6=walkR3, 7=sitF, 8=sitR, 9=sitB
    sat_front_flip = ImageOps.mirror(sat_front)
    sat_back_flip = ImageOps.mirror(sat_back)
    sat_act = Image.new('RGBA', (48 * 10, 64), (0, 0, 0, 0))
    act_frames = [sat_front, sat_front_flip, sat_back, sat_back_flip, sat_r1, sat_r2, sat_r1, sat_front, sat_r1, sat_back]
    for i, fr in enumerate(act_frames):
        sat_act.paste(fr, (i * 48, 0), fr)
    sat_act.save(f'{OUT_NPC_ACT}/npc_satpam_kampus_act.png')
    saved.append(('npc_satpam_kampus', sat_base))

    # Build a dark-checker QA contact sheet to verify 0 white halos & clean transparency!
    qa_w, qa_h = 1400, 920
    qa = Image.new('RGBA', (qa_w, qa_h), (48, 86, 62, 255))
    cx, cy, row_h = 16, 16, 0
    for name, img in saved:
        # Scale down big buildings slightly just for QA preview
        thumb = img.copy()
        if thumb.width > 240 or thumb.height > 240:
            thumb.thumbnail((240, 240), Image.Resampling.LANCZOS)
        if cx + thumb.width + 16 > qa_w:
            cx = 16
            cy += row_h + 18
            row_h = 0
        qa.paste(thumb, (cx, cy), thumb)
        cx += thumb.width + 18
        row_h = max(row_h, thumb.height)
    qa.save(f'{SCRATCH}/v20_kampus_assets_qa.png')
    print(f'Successfully extracted {len(saved)} crisp alpha assets:')
    for name, img in saved:
        print(f'  - {name}: {img.size}')


if __name__ == '__main__':
    main()
