#!/usr/bin/env python3
"""
process_v7_portraits.py — Spotless chroma-key & despill processor for v7 Anime Portraits.
Removes BOTH border-connected AND enclosed pockets (between arms, hair strands, etc.)
of pure neon magenta (#FF00FF) or neon green (#00FF00), with smooth anti-aliased edges
and color-spill suppression. Outputs crisp 384x512 RGBA PNGs.
"""

import sys
import os
import cv2
import numpy as np
from PIL import Image


def remove_chroma_bg(src_path, dst_path, target_size=(384, 512)):
    img_bgr = cv2.imread(src_path, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"Cannot read {src_path}")

    h, w = img_bgr.shape[:2]
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    # Sample background color from corners
    border_pixels = np.concatenate([
        img_rgb[0:10, 0:10].reshape(-1, 3),
        img_rgb[0:10, w-10:w].reshape(-1, 3),
        img_rgb[h-10:h, 0:10].reshape(-1, 3),
        img_rgb[h-10:h, w-10:w].reshape(-1, 3),
        img_rgb[0:6, w//4:3*w//4].reshape(-1, 3),
    ], axis=0)
    bg_color = np.median(border_pixels, axis=0)

    is_green = (bg_color[1] > bg_color[0] + 40) and (bg_color[1] > bg_color[2] + 40)
    is_magenta = (bg_color[0] > bg_color[1] + 40) and (bg_color[2] > bg_color[1] + 40)

    # Compute perceptual Lab distance + RGB chroma excess
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg_bgr = np.uint8([[[bg_color[2], bg_color[1], bg_color[0]]]])
    bg_lab = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
    dist = np.linalg.norm(lab - bg_lab, axis=2)

    r, g, b = img_rgb[:, :, 0], img_rgb[:, :, 1], img_rgb[:, :, 2]

    # Strong pure-chroma detector (catches BOTH exterior AND enclosed arm/hair pockets safely!)
    if is_magenta:
        chroma_strength = np.minimum(r, b) - g
        pure_bg = (dist < 42) | ((chroma_strength > 85) & (dist < 78))
        soft_bg = (dist < 68) | ((chroma_strength > 50) & (dist < 95))
    elif is_green:
        chroma_strength = g - np.maximum(r, b)
        pure_bg = (dist < 42) | ((chroma_strength > 75) & (dist < 78))
        soft_bg = (dist < 68) | ((chroma_strength > 42) & (dist < 95))
    else:
        pure_bg = dist < 32
        soft_bg = dist < 58

    alpha = np.ones((h, w), dtype=np.float32)
    alpha[pure_bg] = 0.0
    edge_mask = (~pure_bg) & soft_bg
    alpha[edge_mask] = np.clip((dist[edge_mask] - 38.0) / 30.0, 0.0, 1.0)

    alpha_u8 = (alpha * 255).astype(np.uint8)

    # Clean tiny isolated background specks
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg_bin = (alpha_u8 > 25).astype(np.uint8)
    num_fg, fg_labels, stats, _ = cv2.connectedComponentsWithStats(fg_bin, connectivity=8)
    if num_fg > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        max_area = areas.max()
        keep = np.zeros((h, w), dtype=bool)
        for lbl in range(1, num_fg):
            if stats[lbl, cv2.CC_STAT_AREA] >= max(180, max_area * 0.008):
                keep |= (fg_labels == lbl)
        alpha_u8[~keep] = 0

    # Aggressive edge despill so ZERO neon fringe remains on hair/sleeves
    out_rgb = img_rgb.copy()
    dilated_bg = cv2.dilate((alpha_u8 < 40).astype(np.uint8), kernel, iterations=3) > 0
    spill_zone = (alpha_u8 > 0) & ((alpha_u8 < 252) | dilated_bg)

    if is_magenta:
        excess = np.maximum(0.0, np.minimum(r, b) - g)
        out_rgb[:, :, 0] = np.where(spill_zone, np.maximum(g, r - excess * 0.92), r)
        out_rgb[:, :, 2] = np.where(spill_zone, np.maximum(g, b - excess * 0.92), b)
    elif is_green:
        avg_rb = 0.5 * (r + b)
        out_rgb[:, :, 1] = np.where(spill_zone & (g > avg_rb), avg_rb + (g - avg_rb) * 0.12, g)

    rgba = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), alpha_u8])

    # Crop tightly with clean bottom alignment & top headroom
    ys, xs = np.where(alpha_u8 > 25)
    if len(ys) > 0:
        y0, y1 = max(0, ys.min() - int(h * 0.04)), min(h, ys.max() + 1)
        x0, x1 = max(0, xs.min() - int(w * 0.04)), min(w, xs.max() + int(w * 0.04))
        rgba = rgba[y0:y1, x0:x1]

    pil_img = Image.fromarray(rgba, mode='RGBA')

    tw, th = target_size
    pw, ph = pil_img.size
    scale = min((tw * 0.96) / pw, (th * 0.96) / ph)
    nw, nh = max(1, int(round(pw * scale))), max(1, int(round(ph * scale)))
    resized = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    paste_x = (tw - nw) // 2
    paste_y = th - nh
    canvas.paste(resized, (paste_x, paste_y), resized)

    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    canvas.save(dst_path, 'PNG', optimize=True)
    print(f"Saved spotless portrait: {dst_path} ({tw}x{th})")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: process_v7_portraits.py <src> <dst>")
        sys.exit(1)
    remove_chroma_bg(sys.argv[1], sys.argv[2])
