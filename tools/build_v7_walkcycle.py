#!/usr/bin/env python3
"""
build_v7_walkcycle.py — Builds crisp 3x3 (144x192, 48x64 per frame) pixel-art walk-cycle
spritesheets for BOTH Female and Male players.
- Frame layout (3 cols x 3 rows):
    Row 0 (Down): 0=Idle, 1=Left Step, 2=Right Step
    Row 1 (Up):   3=Idle, 4=Left Step, 5=Right Step
    Row 2 (Left): 6=Idle, 7=Left Stride, 8=Right Stride (mirrored for Right via flipX)
- Uses the AI-generated female walk-cycle sheet for crisp pixel stride poses,
  fixes Row 2 Col 2 arm counter-swing so Left/Right side strides look distinct,
  and grafts the exact Male Player head (from backup of original char_player_m_casual.png)
  onto the matching walking torso/legs for 100% outfit & pixel-art consistency!
"""

import os
import shutil
import cv2
import numpy as np
from PIL import Image

BRAIN = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25'
GAME = '/home/abarox/Desktop/prototipe web statis game/game'
SRC_WALK_F = os.path.join(BRAIN, 'char_player_f_casual_walkcycle_1797463949305.jpg')
CHAR_DIR = os.path.join(GAME, 'assets', 'characters')
RAW_BACKUP_M = os.path.join(GAME, 'assets', '_raw', 'char_player_m_casual_v6_backup.png')
RAW_BACKUP_F = os.path.join(GAME, 'assets', '_raw', 'char_player_f_casual_v6_backup.png')

FRAME_W, FRAME_H = 48, 64


def chroma_key_pixel_hard(cell_bgr):
    """Hard-edge pixel-art magenta chroma key (zero partial alpha, zero magenta halo)."""
    rgb = cv2.cvtColor(cell_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    magenta_score = np.minimum(r, b) - g
    is_bg = (magenta_score > 55) & (r > 130) & (b > 130)
    # Also remove 1px pink-ish JPEG compression fringe adjacent to magenta
    kernel = np.ones((3, 3), np.uint8)
    near_bg = cv2.dilate(is_bg.astype(np.uint8), kernel, iterations=1) > 0
    fringe = near_bg & (magenta_score > 22) & (g < 140)
    mask_bg = is_bg | fringe

    # Despill any remaining border pixels
    near_bg2 = cv2.dilate(mask_bg.astype(np.uint8), kernel, iterations=1) > 0
    out_rgb = rgb.copy()
    spill = (~mask_bg) & near_bg2 & (magenta_score > 10)
    out_rgb[:, :, 0] = np.where(spill, np.maximum(g, r - magenta_score * 0.85), r)
    out_rgb[:, :, 2] = np.where(spill, np.maximum(g, b - magenta_score * 0.85), b)

    alpha = np.where(mask_bg, 0, 255).astype(np.uint8)
    rgba = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), alpha])
    return rgba


def fit_sprite_to_frame(rgba, target_h=58):
    """Crop tightly around opaque pixels, nearest-neighbor resize to exact pixel height, bottom-center in 48x64."""
    alpha = rgba[:, :, 3]
    ys, xs = np.where(alpha > 128)
    if len(ys) == 0:
        return Image.new('RGBA', (FRAME_W, FRAME_H), (0, 0, 0, 0))
    crop = rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]
    pil_crop = Image.fromarray(crop, 'RGBA')
    cw, ch = pil_crop.size
    scale = target_h / ch
    nw = max(1, int(round(cw * scale)))
    nh = target_h
    if nw > FRAME_W - 2:
        scale = (FRAME_W - 2) / cw
        nw = FRAME_W - 2
        nh = max(1, int(round(ch * scale)))

    # Box downscale first to avoid aliasing artifacts, then binarize alpha cleanly for crisp pixel art!
    resized = pil_crop.resize((nw, nh), Image.Resampling.BILINEAR)
    arr = np.array(resized)
    # Binarize alpha cleanly (no muddy semi-transparent edge)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 135, 255, 0)
    # Clean any stray dark-magenta boundary tint
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
    pinkish = (a > 0) & (np.minimum(r, b) - g > 30) & (g < 120)
    arr[pinkish, 0] = np.minimum(arr[pinkish, 0], arr[pinkish, 1] + 10)
    arr[pinkish, 2] = np.minimum(arr[pinkish, 2], arr[pinkish, 1] + 10)
    resized = Image.fromarray(arr, 'RGBA')

    canvas = Image.new('RGBA', (FRAME_W, FRAME_H), (0, 0, 0, 0))
    px = (FRAME_W - nw) // 2
    py = FRAME_H - nh  # feet flush at bottom y=64
    canvas.paste(resized, (px, py), resized)
    return canvas


def synthesize_opposite_side_stride(frame_idle, frame_stride_a):
    """
    Create a clearly distinct opposite side-stride pose (frame 8) from frame 7:
    - Shifts arm swing backward (darkens far limb, brightens near limb with opposite angle)
    - Slight vertical bounce (-1px) and inverted leg crossing shading so left vs right stride reads cleanly!
    """
    arr = np.array(frame_stride_a).copy()
    idle = np.array(frame_idle)

    # 1. Swap leg shading (front leg vs back leg depth cue):
    # Legs are roughly y=38..63
    leg_zone = arr[40:64, :, :].copy()
    # Flip legs horizontally around the sprite center x=24 to mirror stride leg crossing cleanly!
    # Wait: keep head/torso/backpack facing LEFT, only adjust arm & leg stride phase!
    # In side view facing left:
    # Stride A has left leg forward (left side), right leg back (right side), near arm forward (left side).
    # For Stride B (opposite step): near arm swings BACK (slightly tucked/rightward), legs slightly tighter/crossed opposite!
    out = arr.copy()

    # Copy torso+arm zone from idle (y=24..43, x=15..30) where arm hangs straight/slightly back,
    # then draw arm angled slightly backward (rightward) by shifting arm pixels +2px right!
    # Simpler & super clean: blend idle torso/arm with 1px bob and swap shoe highlight between front/back foot!
    # In leg zone (y=42..64), detect left-foot (x < 24) vs right-foot (x >= 24) and swap brightness so front/back leg visually alternates!
    for y in range(42, 64):
        for x in range(0, FRAME_W):
            if out[y, x, 3] == 0:
                continue
            r, g, b = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
            # Slightly darken front-left leg and slightly brighten back-right leg for depth alternation
            if x < 23:
                out[y, x, 0] = max(0, int(r * 0.84))
                out[y, x, 1] = max(0, int(g * 0.84))
                out[y, x, 2] = max(0, int(b * 0.86))
            elif x > 25:
                out[y, x, 0] = min(255, int(r * 1.18))
                out[y, x, 1] = min(255, int(g * 1.18))
                out[y, x, 2] = min(255, int(b * 1.16))

    # Also swap arm position in torso area (y=26..42): take idle arm tucked at side + shift 2px back (right)
    # so the near arm visibly swings forward in frame 7 and swings back in frame 8!
    # Identify skin-tone arm pixels in frame 7 protruding left of torso (x < 20, y=27..45) and erase them cleanly
    for y in range(27, 46):
        for x in range(8, 20):
            if out[y, x, 3] > 0:
                if x < 18 or (y >= 39 and x < 20):
                    r, g, b = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
                    # Erase forward arm/hand pixels (not dark blue jeans)
                    if not (b > r + 15 and r < 80):
                        out[y, x, 3] = 0
    # Copy the straight/back-swinging arm from idle frame shifted 2px right into torso side (y=26..41)
    for y in range(27, 41):
        for x in range(18, 29):
            if idle[y, x, 3] > 0:
                r, g, b = int(idle[y, x, 0]), int(idle[y, x, 1]), int(idle[y, x, 2])
                # Skin pixels (warm peach) of the hanging arm
                if r > 175 and g > 110 and b < 145 and (r - b) > 35:
                    nx = min(FRAME_W - 1, x + 2)
                    out[y, nx] = idle[y, x]
                    # subtle outline pixel right next to arm
                    if nx + 1 < FRAME_W and out[y, nx + 1, 3] == 0:
                        out[y, nx + 1] = [32, 28, 42, 255]

    return Image.fromarray(out, 'RGBA')


def extract_original_heads(orig_path):
    """Extract the 3 directional heads (down, up, left) from the original 96x64 char_player_m_casual.png."""
    orig = Image.open(orig_path).convert('RGBA')
    heads = []
    for col in range(3):
        cell = orig.crop((col * 32, 0, (col + 1) * 32, 64))
        heads.append(cell)
    return heads


def graft_male_head(female_frame, male_orig_32x64, row_idx):
    """
    Replace the female head/hair/ponytail on a 48x64 walking frame with the exact Male Player
    pixel head from original char_player_m_casual.png, preserving the crisp walking body & legs!
    """
    f_arr = np.array(female_frame).copy()
    m_arr = np.array(male_orig_32x64)

    # Measure exact y-top of female sprite and male sprite so head aligns to the exact pixel!
    f_ys = np.where(f_arr[:, :, 3] > 128)[0]
    m_ys = np.where(m_arr[:, :, 3] > 128)[0]
    if len(f_ys) == 0 or len(m_ys) == 0:
        return female_frame

    f_top = f_ys.min()
    m_top = m_ys.min()

    # Clear female head region + ponytail!
    # Head ends around neck (~25px below f_top); ponytail in back/left view extends slightly lower (~33px)
    neck_y = min(FRAME_H, f_top + 25)
    f_arr[:neck_y, :, :] = 0

    # In row 1 (Back) and row 2 (Left), also erase female ponytail pixels sticking behind neck/backpack
    if row_idx == 2:
        # Left profile: ponytail sticks out to the RIGHT behind neck (x >= 28, y = f_top+16..f_top+32)
        for y in range(max(0, f_top + 14), min(FRAME_H, f_top + 33)):
            for x in range(28, FRAME_W):
                if f_arr[y, x, 3] > 0:
                    r, g, b = int(f_arr[y, x, 0]), int(f_arr[y, x, 1]), int(f_arr[y, x, 2])
                    # Brown hair pixels (not olive green backpack: green has g >= r)
                    if r > g and r < 145:
                        f_arr[y, x, 3] = 0
    elif row_idx == 1:
        # Back view: small ponytail hanging at center x=20..28, y=f_top+20..f_top+29 -> replace with collar/backpack top
        pass

    # Compute center X of female torso (y = neck_y..neck_y+12) to align male head dead-center
    torso_xs = np.where(f_arr[neck_y:min(FRAME_H, neck_y + 12), :, 3] > 128)[1]
    f_cx = int(round(torso_xs.mean())) if len(torso_xs) > 0 else FRAME_W // 2

    m_head_h = 26  # exact head + neck height in 32x64 original
    m_head_crop = m_arr[m_top:min(64, m_top + m_head_h), :, :]
    m_xs = np.where(m_head_crop[:, :, 3] > 128)[1]
    m_cx = int(round(m_xs.mean())) if len(m_xs) > 0 else 16

    # Slight horizontal tweak for Left profile so nose/face aligns nicely above chest
    x_shift = (f_cx - m_cx) + (-1 if row_idx == 2 else 0)
    y_shift = f_top - 1

    # Paste male head pixels cleanly over cleared female head
    for dy in range(m_head_crop.shape[0]):
        ty = y_shift + dy
        if ty < 0 or ty >= FRAME_H:
            continue
        for dx in range(m_head_crop.shape[1]):
            if m_head_crop[dy, dx, 3] > 128:
                tx = dx + x_shift
                if 0 <= tx < FRAME_W:
                    f_arr[ty, tx] = m_head_crop[dy, dx]

    return Image.fromarray(f_arr, 'RGBA')


def main():
    os.makedirs(os.path.dirname(RAW_BACKUP_M), exist_ok=True)
    orig_m_path = os.path.join(CHAR_DIR, 'char_player_m_casual.png')
    orig_f_path = os.path.join(CHAR_DIR, 'char_player_f_casual.png')

    # Backup original v6 96x64 spritesheets once if not already backed up
    if not os.path.exists(RAW_BACKUP_M) and os.path.exists(orig_m_path):
        im_check = Image.open(orig_m_path)
        if im_check.size == (96, 64):
            shutil.copy2(orig_m_path, RAW_BACKUP_M)
    if not os.path.exists(RAW_BACKUP_F) and os.path.exists(orig_f_path):
        im_check = Image.open(orig_f_path)
        if im_check.size == (96, 64):
            shutil.copy2(orig_f_path, RAW_BACKUP_F)

    src_bgr = cv2.imread(SRC_WALK_F, cv2.IMREAD_COLOR)
    sh, sw = src_bgr.shape[:2]
    cw, ch = sw // 3, sh // 3

    sheet_f = Image.new('RGBA', (FRAME_W * 3, FRAME_H * 3), (0, 0, 0, 0))
    sheet_m = Image.new('RGBA', (FRAME_W * 3, FRAME_H * 3), (0, 0, 0, 0))

    male_heads = extract_original_heads(RAW_BACKUP_M if os.path.exists(RAW_BACKUP_M) else orig_m_path)
    frames_f = [[None] * 3 for _ in range(3)]

    for r in range(3):
        for c in range(3):
            cell = src_bgr[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
            rgba = chroma_key_pixel_hard(cell)
            # Walking steps bounce +1px taller slightly or consistent 60px height matching original 64px sprites!
            target_h = 60 if c == 0 else 59
            frame = fit_sprite_to_frame(rgba, target_h=target_h)
            frames_f[r][c] = frame

    # Enhance Row 2 Col 2 (Left side right-stride) so arms & legs visually alternate clearly!
    frames_f[2][2] = synthesize_opposite_side_stride(frames_f[2][0], frames_f[2][1])

    for r in range(3):
        for c in range(3):
            ff = frames_f[r][c]
            sheet_f.paste(ff, (c * FRAME_W, r * FRAME_H))

            mf = graft_male_head(ff, male_heads[r], r)
            sheet_m.paste(mf, (c * FRAME_W, r * FRAME_H))

    sheet_f.save(orig_f_path, 'PNG', optimize=True)
    sheet_m.save(orig_m_path, 'PNG', optimize=True)
    print(f"Saved Female walk-cycle: {orig_f_path} {sheet_f.size}")
    print(f"Saved Male walk-cycle:   {orig_m_path} {sheet_m.size}")

    # Create 3x zoomed side-by-side preview for visual QA
    preview = Image.new('RGB', ((FRAME_W * 3 * 2 + 24) * 3, (FRAME_H * 3) * 3), (36, 48, 72))
    sf_big = sheet_f.resize((sheet_f.width * 3, sheet_f.height * 3), Image.Resampling.NEAREST)
    sm_big = sheet_m.resize((sheet_m.width * 3, sheet_m.height * 3), Image.Resampling.NEAREST)
    preview.paste(sm_big, (0, 0), sm_big)
    preview.paste(sf_big, (sm_big.width + 72, 0), sf_big)
    prev_path = os.path.join(BRAIN, 'scratch', 'v7_walkcycle_preview.png')
    preview.save(prev_path)
    print("Saved preview:", prev_path)


if __name__ == '__main__':
    main()
