#!/usr/bin/env python3
"""
fix_rian_coach_portraits.py — Clean HSV hue-targeted restyle for Rian (Minimarket) &
Coach Tegar (Gym) without touching a single skin pixel!
"""

import os
import cv2
import numpy as np
from PIL import Image

PORTRAITS = '/home/abarox/Desktop/prototipe web statis game/game/assets/portraits'


def make_rian():
    # Base: portrait_teman_l (white shirt + grey tie) -> clean HSV recolor ONLY neutral shirt & tie, untouched face/skin!
    img = Image.open(os.path.join(PORTRAITS, 'portrait_teman_l.png')).convert('RGBA')
    rgba = np.array(img)
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    yy, xx = np.mgrid[0:rgba.shape[0], 0:rgba.shape[1]]

    # 1. Neutral white/light-grey shirt (y > 186..495, very low saturation S < 26, bright V > 185) -> crisp royal blue polo!
    shirt = (alpha > 128) & (yy > 186) & (yy < 495) & (s < 28) & (v > 180)
    hsv[shirt, 0] = 108  # royal blue hue
    hsv[shirt, 1] = np.clip(145 + (255 - v[shirt]) * 0.45, 115, 205)
    hsv[shirt, 2] = np.clip(v[shirt] * 0.84, 70, 235)

    # 2. Grey-blue tie (center x 138..215, y 210..438, bluish grey S 15..95, V 80..185) -> crisp crimson tie!
    tie = (alpha > 128) & (yy > 210) & (yy < 438) & (xx > 136) & (xx < 216) & (h >= 85) & (h <= 130) & (s >= 12) & (s <= 95) & (v >= 75) & (v <= 185)
    hsv[tie, 0] = 2
    hsv[tie, 1] = 195
    hsv[tie, 2] = np.clip(v[tie] * 1.12, 85, 215)

    # 3. Hair (top y < 208, brownish low-val) -> sleek dark espresso-black
    hair = (alpha > 128) & (yy < 206) & (v < 135) & (s < 110)
    hsv[hair, 2] = hsv[hair, 2] * 0.72
    hsv[hair, 1] = hsv[hair, 1] * 0.65

    out_rgb = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)
    out = np.dstack([out_rgb, alpha])
    Image.fromarray(out, 'RGBA').save(os.path.join(PORTRAITS, 'portrait_kasir_minimarket.png'), 'PNG', optimize=True)
    print("Fixed Rian portrait cleanly!")


def make_coach_tegar():
    # Base: portrait_petugas_spbu -> HSV mask ONLY saturated crimson-red fabric (H<=8 or H>=170, S>=115),
    # leaving warm tan skin (H 10..24, S 40..115) 100% UNTOUCHED!
    img = Image.open(os.path.join(PORTRAITS, 'portrait_petugas_spbu.png')).convert('RGBA')
    rgba = np.array(img)
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    yy, xx = np.mgrid[0:rgba.shape[0], 0:rgba.shape[1]]

    # Pure red clothing/cap pixels ONLY (strict hue & high saturation so zero skin/lips touched!)
    red_fabric = (alpha > 128) & ((h <= 7) | (h >= 170)) & (s >= 115) & (v >= 65)
    # Exclude mouth interior (small area y 155..195, x 155..220)
    mouth_box = (yy >= 152) & (yy <= 198) & (xx >= 150) & (xx <= 225)
    red_fabric &= ~mouth_box

    # Shift red cap & shirt to sporty athletic charcoal-teal/navy (#23384C) with vibrant orange chest stripe!
    hsv[red_fabric, 0] = 104  # athletic deep slate-navy
    hsv[red_fabric, 1] = np.clip(s[red_fabric] * 0.42, 35, 95)
    hsv[red_fabric, 2] = np.clip(v[red_fabric] * 0.48, 38, 125)

    # White chest panel on SPBU shirt (y 215..345, very low S < 24, high V > 185) -> vibrant sporty gym orange!
    chest_white = (alpha > 128) & (yy >= 218) & (yy <= 345) & (s < 26) & (v > 180)
    hsv[chest_white, 0] = 13   # energetic athletic orange
    hsv[chest_white, 1] = 195
    hsv[chest_white, 2] = np.clip(v[chest_white] * 0.94, 140, 245)

    out_rgb = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)
    out = np.dstack([out_rgb, alpha])
    Image.fromarray(out, 'RGBA').save(os.path.join(PORTRAITS, 'portrait_coach_tegar.png'), 'PNG', optimize=True)
    print("Fixed Coach Tegar portrait cleanly!")


if __name__ == '__main__':
    make_rian()
    make_coach_tegar()
