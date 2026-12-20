#!/usr/bin/env python3
"""
build_v7_story_cgs.py — Generates cohesive 16:9 (960x540) Slice-of-Life Anime Visual Novel CGs
AND finishes the 2 quota-blocked anime dialogue portraits (Rian & Coach Tegar) so 100% of
portraits and story scenes are crisp, face-consistent, non-pixel anime art!

Every Story CG composites our real AI-generated Master Anime Character Portraits
(player_m, player_f, ibu, ayah, budi, rani, ustadz_farhan) directly onto rich
painterly 16:9 anime environments with atmospheric lighting, sunbeams, bokeh,
and warm color-grading — guaranteeing ZERO face drift across every scene!
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

GAME = '/home/abarox/Desktop/prototipe web statis game/game'
PORTRAITS = os.path.join(GAME, 'assets', 'portraits')
STORIES_DIR = os.path.join(GAME, 'assets', 'stories')
BRAIN_SCRATCH = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch'
os.makedirs(STORIES_DIR, exist_ok=True)
os.makedirs(BRAIN_SCRATCH, exist_ok=True)

W, H = 960, 540


# ─── Helper: Finish remaining 2 anime portraits (Rian & Coach Tegar) ────────

def create_restyled_anime_portraits():
    """
    Create distinct, crisp anime portraits for Rian (Minimarket) and Coach Tegar (Gym)
    derived cleanly from our studio anime portrait set while image-gen quota resets.
    """
    # 1. Rian (Minimarket Cashier): Friendly young man with neat glasses & royal blue + red minimarket polo
    base_rian = Image.open(os.path.join(PORTRAITS, 'portrait_teman_l.png')).convert('RGBA')
    arr = np.array(base_rian).astype(np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    # Recolor white shirt (lower torso y > 220) to royal-blue minimarket polo (#2858B8)
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    shirt_mask = (a > 128) & (yy > 205) & (r > 185) & (g > 185) & (b > 185) & (np.abs(r - b) < 28)
    # Royal blue polo body
    arr[shirt_mask, 0] = arr[shirt_mask, 0] * 0.22
    arr[shirt_mask, 1] = arr[shirt_mask, 1] * 0.44
    arr[shirt_mask, 2] = np.clip(arr[shirt_mask, 2] * 0.88, 0, 255)
    # Recolor grey tie area into crisp red minimarket chest stripe/collar accent
    tie_mask = (a > 128) & (yy > 200) & (yy < 480) & (xx > 135) & (xx < 235) & (b > r) & (r > 95) & (r < 175)
    arr[tie_mask, 0] = np.clip(arr[tie_mask, 0] * 1.45, 0, 255)
    arr[tie_mask, 1] = arr[tie_mask, 1] * 0.32
    arr[tie_mask, 2] = arr[tie_mask, 2] * 0.30
    # Darken hair slightly to sleek jet-black
    hair_mask = (a > 128) & (yy < 205) & (r < 130) & (g < 105) & (b < 95)
    arr[hair_mask, 0] *= 0.55
    arr[hair_mask, 1] *= 0.58
    arr[hair_mask, 2] *= 0.68
    rian_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    # Add clean thin anime glasses & red collar trim
    draw = ImageDraw.Draw(rian_img)
    # Glasses frames positioned over eyes
    draw.rounded_rectangle([148, 128, 186, 154], radius=5, outline=(36, 40, 56, 235), width=3)
    draw.rounded_rectangle([196, 128, 234, 154], radius=5, outline=(36, 40, 56, 235), width=3)
    draw.line([186, 139, 196, 139], fill=(36, 40, 56, 235), width=3)
    # Subtle glass shine
    draw.line([154, 134, 162, 134], fill=(255, 255, 255, 160), width=2)
    draw.line([202, 134, 210, 134], fill=(255, 255, 255, 160), width=2)
    # Small gold nametag pin on right chest
    draw.rounded_rectangle([216, 290, 252, 308], radius=3, fill=(240, 200, 95, 255), outline=(40, 30, 20, 255), width=2)
    rian_img.save(os.path.join(PORTRAITS, 'portrait_kasir_minimarket.png'), 'PNG', optimize=True)

    # 2. Coach Tegar (Gym Trainer): Athletic charismatic trainer in charcoal-black & orange polo + white towel
    base_coach = Image.open(os.path.join(PORTRAITS, 'portrait_petugas_spbu.png')).convert('RGBA')
    arr = np.array(base_coach).astype(np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    # Recolor red cap & red shirt into sleek athletic charcoal-black & bright sporty orange!
    red_mask = (a > 128) & (r > 130) & (r > g + 35) & (r > b + 35)
    # Cap becomes athletic orange headband/cap -> deep charcoal with orange brim
    cap_red = red_mask & (yy < 140)
    arr[cap_red, 0] = arr[cap_red, 0] * 0.28
    arr[cap_red, 1] = arr[cap_red, 1] * 0.30
    arr[cap_red, 2] = arr[cap_red, 2] * 0.36
    # Shirt red -> athletic dark charcoal (#2A2F3A)
    shirt_red = red_mask & (yy >= 195)
    arr[shirt_red, 0] = arr[shirt_red, 0] * 0.24
    arr[shirt_red, 1] = arr[shirt_red, 1] * 0.27
    arr[shirt_red, 2] = arr[shirt_red, 2] * 0.33
    # Shirt white stripes -> vibrant gym orange (#E87A2E)!
    shirt_white = (a > 128) & (yy > 215) & (yy < 360) & (r > 185) & (g > 180) & (b > 175) & (np.abs(r - b) < 30)
    arr[shirt_white, 0] = np.clip(arr[shirt_white, 0] * 0.98, 0, 255)
    arr[shirt_white, 1] = np.clip(arr[shirt_white, 1] * 0.54, 0, 255)
    arr[shirt_white, 2] = np.clip(arr[shirt_white, 2] * 0.20, 0, 255)
    coach_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    draw = ImageDraw.Draw(coach_img)
    # Drape crisp white gym towel neatly over shoulders
    draw.rounded_rectangle([120, 224, 158, 390], radius=14, fill=(246, 244, 238, 255), outline=(58, 52, 48, 240), width=3)
    draw.rounded_rectangle([226, 224, 264, 378], radius=14, fill=(240, 238, 230, 255), outline=(58, 52, 48, 240), width=3)
    draw.line([124, 362, 154, 362], fill=(232, 122, 46, 255), width=4)
    draw.line([230, 350, 260, 350], fill=(232, 122, 46, 255), width=4)
    # Whistle cord around neck
    draw.line([164, 232, 192, 315, 220, 232], fill=(232, 122, 46, 255), width=3)
    draw.ellipse([184, 308, 200, 324], fill=(210, 220, 230, 255), outline=(45, 50, 60, 255), width=2)
    coach_img.save(os.path.join(PORTRAITS, 'portrait_coach_tegar.png'), 'PNG', optimize=True)
    print("Created anime portraits: Rian (minimarket) & Coach Tegar (gym)")


# ─── Painterly Anime 16:9 Background Primitives ─────────────────────────────

def vertical_gradient(w, h, top_rgb, bot_rgb):
    t = np.linspace(0, 1, h)[:, None, None]
    arr = (1 - t) * np.array(top_rgb, dtype=np.float32) + t * np.array(bot_rgb, dtype=np.float32)
    arr = np.broadcast_to(arr, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


def add_sunbeams(img, origin, rays, color=(255, 240, 190), alpha=55):
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    ox, oy = origin
    for angle_deg, spread_deg, length in rays:
        a1 = math.radians(angle_deg - spread_deg / 2)
        a2 = math.radians(angle_deg + spread_deg / 2)
        p1 = (ox + math.cos(a1) * length, oy + math.sin(a1) * length)
        p2 = (ox + math.cos(a2) * length, oy + math.sin(a2) * length)
        d.polygon([(ox, oy), p1, p2], fill=(*color, alpha))
    overlay = overlay.filter(ImageFilter.GaussianBlur(18))
    return Image.alpha_composite(img.convert('RGBA'), overlay)


def add_bokeh(img, points, color=(255, 245, 210)):
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for x, y, r, a in points:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    overlay = overlay.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(img.convert('RGBA'), overlay)


def add_cinematic_vignette(img, tint=(18, 22, 38), strength=0.32):
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.45) / (H * 0.65)
    dist = np.clip(np.sqrt(nx * nx + ny * ny) - 0.55, 0, 1)
    mask = np.clip(dist * strength * 255, 0, 255).astype(np.uint8)
    vig = Image.new('RGBA', (W, H), (*tint, 0))
    vig.putalpha(Image.fromarray(mask))
    return Image.alpha_composite(img.convert('RGBA'), vig)


def place_anime_char(bg_rgba, portrait_filename, cx, bottom_y, height_px, flip=False, warm_tint=None, brightness=1.0):
    p = Image.open(os.path.join(PORTRAITS, portrait_filename)).convert('RGBA')
    if flip:
        p = p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    scale = height_px / p.height
    nw = max(1, int(round(p.width * scale)))
    p = p.resize((nw, height_px), Image.Resampling.LANCZOS)

    # Color-grade character to match scene lighting seamlessly
    if brightness != 1.0:
        rgb = ImageEnhance.Brightness(p.convert('RGB')).enhance(brightness)
        p = Image.merge('RGBA', (*rgb.split(), p.split()[3]))
    if warm_tint:
        tr, tg, tb, strength = warm_tint
        arr = np.array(p).astype(np.float32)
        arr[:, :, 0] = arr[:, :, 0] * (1 - strength) + tr * strength
        arr[:, :, 1] = arr[:, :, 1] * (1 - strength) + tg * strength
        arr[:, :, 2] = arr[:, :, 2] * (1 - strength) + tb * strength
        p = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')

    # Soft rim/drop shadow behind character for depth separation
    shadow = Image.new('RGBA', p.size, (16, 20, 36, 0))
    alpha = p.split()[3]
    shadow.putalpha(alpha.point(lambda v: int(v * 0.28)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))

    px = int(cx - nw // 2)
    py = int(bottom_y - height_px)
    out = bg_rgba.copy()
    out.alpha_composite(shadow, (px + 4, py + 4))
    out.alpha_composite(p, (px, py))
    return out


def draw_anime_clouds(draw, clouds):
    for cx, cy, sx, sy, col in clouds:
        draw.ellipse([cx - sx, cy - sy * 0.6, cx + sx, cy + sy * 0.5], fill=col)
        draw.ellipse([cx - sx * 0.65, cy - sy, cx + sx * 0.35, cy + sy * 0.2], fill=col)
        draw.ellipse([cx - sx * 0.1, cy - sy * 0.85, cx + sx * 0.75, cy + sy * 0.25], fill=col)


# ─── Environment Painters (16:9 Anime Style) ────────────────────────────────

def bg_morning_bedroom():
    # Warm sunlit Indonesian teen bedroom wall & large window with morning blue sky
    bg = vertical_gradient(W, H, (245, 224, 192), (218, 184, 148)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    # Soft bedroom wall trim & wooden floor
    d.rectangle([0, 390, W, H], fill=(166, 122, 86, 255))
    d.rectangle([0, 384, W, 394], fill=(128, 92, 62, 255))
    # Bookshelf & study desk silhouette on left
    d.rectangle([30, 120, 210, 386], fill=(138, 96, 66, 255), outline=(88, 60, 42, 255), width=3)
    for sy in [175, 235, 295, 345]:
        d.rectangle([42, sy, 198, sy + 10], fill=(108, 74, 48, 255))
        # Colorful books
        colors = [(205, 86, 74), (72, 134, 184), (222, 178, 86), (92, 152, 108), (156, 108, 172)]
        bx = 48
        for i in range(6):
            bw = 18 + (i % 2) * 5
            d.rectangle([bx, sy - 42 + (i % 3) * 4, bx + bw, sy], fill=(*colors[(i + sy) % 5], 255), outline=(65, 45, 35, 255))
            bx += bw + 3
    # Big morning window on right with bright sky & clouds
    wx0, wy0, wx1, wy1 = 560, 48, 900, 310
    sky = vertical_gradient(wx1 - wx0, wy1 - wy0, (98, 178, 245), (255, 238, 196)).convert('RGBA')
    sd = ImageDraw.Draw(sky)
    draw_anime_clouds(sd, [(90, 110, 70, 32, (255, 252, 245, 230)), (240, 80, 85, 36, (255, 250, 240, 220))])
    # Distant rooftop & green tree tips outside window
    sd.ellipse([180, 195, 340, 290], fill=(82, 148, 88, 255))
    sd.polygon([(0, 230), (110, 190), (220, 230)], fill=(196, 108, 72, 255))
    bg.alpha_composite(sky, (wx0, wy0))
    # Window frame & airy white curtains
    d.rectangle([wx0, wy0, wx1, wy1], outline=(118, 84, 58, 255), width=10)
    d.line([(wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1], fill=(118, 84, 58, 255), width=7)
    d.line([wx0, (wy0 + wy1) // 2, wx1, (wy0 + wy1) // 2], fill=(118, 84, 58, 255), width=5)
    # Flowing sunlit curtains
    d.polygon([(wx0 - 15, wy0 - 12), (wx0 + 55, wy0 - 12), (wx0 + 30, wy1 + 45), (wx0 - 25, wy1 + 45)], fill=(255, 248, 236, 210))
    d.polygon([(wx1 - 55, wy0 - 12), (wx1 + 18, wy0 - 12), (wx1 + 25, wy1 + 45), (wx1 - 30, wy1 + 45)], fill=(255, 248, 236, 210))
    # Calendar & warm wall poster
    d.rounded_rectangle([265, 110, 360, 215], radius=6, fill=(252, 246, 234, 255), outline=(140, 106, 82, 255), width=3)
    d.rectangle([265, 110, 360, 142], fill=(214, 92, 72, 255))
    bg = bg.filter(ImageFilter.GaussianBlur(1.4))
    bg = add_sunbeams(bg, (840, 75), [(142, 16, 850), (154, 18, 820), (168, 14, 720)], color=(255, 242, 198), alpha=48)
    bg = add_bokeh(bg, [(680, 160, 14, 75), (610, 220, 10, 65), (510, 260, 18, 50), (420, 310, 12, 55)])
    return bg


def bg_family_dining():
    # Cozy warm Indonesian home kitchen & dining room morning
    bg = vertical_gradient(W, H, (250, 232, 200), (226, 198, 160)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    # Warm tiled backsplash & kitchen cabinet in background
    d.rectangle([0, 235, W, 385], fill=(238, 224, 202, 255))
    d.rectangle([60, 80, 320, 225], fill=(164, 124, 88, 255), outline=(105, 76, 52, 255), width=3)
    # Bright kitchen window right-center
    sky = vertical_gradient(260, 170, (132, 198, 248), (255, 242, 204)).convert('RGBA')
    bg.alpha_composite(sky, (360, 68))
    d.rectangle([360, 68, 620, 238], outline=(124, 88, 58, 255), width=8)
    d.line([490, 68, 490, 238], fill=(124, 88, 58, 255), width=5)
    # Wall clock
    d.ellipse([740, 72, 824, 156], fill=(252, 248, 238, 255), outline=(120, 84, 54, 255), width=5)
    d.line([782, 114, 782, 86], fill=(60, 44, 34, 255), width=4)
    d.line([782, 114, 802, 114], fill=(60, 44, 34, 255), width=3)
    bg = bg.filter(ImageFilter.GaussianBlur(2.0))
    # Foreground warm wooden dining table surface (drawn crisp after placing characters!)
    bg = add_sunbeams(bg, (490, 90), [(105, 22, 500), (78, 18, 520)], color=(255, 244, 206), alpha=42)
    return bg


def draw_dining_table_fg(img):
    d = ImageDraw.Draw(img)
    # Wooden dining table in foreground bottom
    d.polygon([(0, 425), (W, 425), (W, H), (0, H)], fill=(156, 102, 62, 255))
    d.line([0, 425, W, 425], fill=(198, 146, 98, 255), width=6)
    # Warm breakfast plates, tea cups & money envelope on table
    d.ellipse([260, 444, 368, 488], fill=(248, 246, 240, 255), outline=(188, 180, 168, 255), width=3)
    d.ellipse([284, 454, 344, 478], fill=(232, 186, 92, 255))
    d.ellipse([595, 442, 705, 488], fill=(248, 246, 240, 255), outline=(188, 180, 168, 255), width=3)
    d.ellipse([618, 452, 682, 478], fill=(214, 128, 72, 255))
    # Cream envelope (uang saku!) resting prominently at center table
    d.rounded_rectangle([435, 446, 528, 492], radius=4, fill=(252, 244, 222, 255), outline=(176, 142, 82, 255), width=3)
    d.line([437, 450, 481, 472, 526, 450], fill=(196, 160, 96, 255), width=2)
    return img


def bg_sunny_town_street():
    # Vibrant Makoto Shinkai blue morning sky, fluffy clouds, Indonesian town rooftops & sunlit street
    bg = vertical_gradient(W, H, (56, 142, 232), (186, 226, 252)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    draw_anime_clouds(d, [
        (160, 115, 110, 48, (255, 255, 255, 235)),
        (520, 88, 150, 58, (255, 253, 248, 240)),
        (820, 130, 125, 46, (255, 255, 255, 230)),
    ])
    # Distant misty blue hills
    d.polygon([(0, 320), (180, 255), (420, 290), (680, 245), (W, 295), (W, 420), (0, 420)], fill=(124, 168, 206, 255))
    # Indonesian terracotta rooftops & town buildings along street perspective
    buildings = [
        (20, 235, 210, 390, (242, 226, 198), (192, 92, 62)),
        (225, 255, 385, 390, (226, 234, 242), (76, 124, 156)),
        (610, 240, 775, 390, (248, 230, 204), (186, 98, 66)),
        (785, 210, 955, 390, (230, 236, 245), (84, 112, 148)),
    ]
    for x0, y0, x1, y1, wall, roof in buildings:
        d.rectangle([x0, y0, x1, y1], fill=(*wall, 255), outline=(82, 74, 72, 255), width=2)
        d.polygon([(x0 - 12, y0), ((x0 + x1) // 2, y0 - 44), (x1 + 12, y0)], fill=(*roof, 255))
        for wx in range(x0 + 22, x1 - 30, 46):
            d.rectangle([wx, y0 + 26, wx + 28, y0 + 68], fill=(138, 194, 232, 255), outline=(92, 78, 66, 255), width=2)
    # Lush sunlit street trees
    for tx, ty, tr in [(195, 315, 58), (415, 325, 48), (585, 320, 52), (790, 310, 56)]:
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(78, 156, 86, 255))
        d.ellipse([tx - tr * 0.7, ty - tr * 0.9, tx + tr * 0.5, ty + tr * 0.3], fill=(116, 188, 102, 255))
    # Perspective sidewalk & sunlit road
    d.polygon([(0, 385), (W, 385), (W, H), (0, H)], fill=(198, 188, 174, 255))
    d.polygon([(360, 385), (600, 385), (840, H), (120, H)], fill=(96, 108, 128, 255))
    d.line([480, 392, 480, H], fill=(242, 212, 118, 220), width=5)
    bg = bg.filter(ImageFilter.GaussianBlur(1.6))
    bg = add_sunbeams(bg, (120, 40), [(35, 16, 900), (50, 18, 860)], color=(255, 250, 220), alpha=45)
    bg = add_bokeh(bg, [(210, 180, 12, 70), (350, 210, 18, 50), (740, 170, 14, 60)])
    return bg


def bg_school_corridor():
    # Bright Indonesian SMA school hallway / classroom windows looking out to courtyard & red-white flag
    bg = vertical_gradient(W, H, (242, 240, 228), (212, 206, 190)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    # Corridor tiled floor
    d.rectangle([0, 370, W, H], fill=(214, 198, 172, 255))
    # Big sunny classroom/corridor windows along right side
    sky = vertical_gradient(480, 240, (82, 168, 242), (216, 240, 255)).convert('RGBA')
    sd = ImageDraw.Draw(sky)
    draw_anime_clouds(sd, [(130, 80, 80, 32, (255, 255, 255, 230)), (350, 65, 90, 34, (255, 255, 255, 225))])
    # School courtyard trees & Indonesian flag pole outside
    sd.ellipse([260, 145, 450, 260], fill=(78, 150, 84, 255))
    sd.line([190, 75, 190, 240], fill=(210, 215, 220, 255), width=4)
    sd.rectangle([192, 78, 236, 94], fill=(218, 48, 48, 255))
    sd.rectangle([192, 94, 236, 110], fill=(250, 250, 250, 255))
    bg.alpha_composite(sky, (430, 55))
    # Green-trimmed Indonesian school window frames
    d.rectangle([430, 55, 910, 295], outline=(84, 122, 92, 255), width=10)
    for gx in [550, 670, 790]:
        d.line([gx, 55, gx, 295], fill=(84, 122, 92, 255), width=6)
    # Noticeboard & classroom door on left
    d.rectangle([50, 110, 230, 260], fill=(168, 124, 82, 255), outline=(92, 64, 42, 255), width=6)
    for px, py, pw, ph, c in [(72, 130, 48, 58, (252, 248, 230)), (135, 136, 68, 46, (226, 242, 252)), (88, 198, 72, 42, (252, 232, 220))]:
        d.rectangle([px, py, px + pw, py + ph], fill=(*c, 255))
    d.rectangle([275, 120, 385, 370], fill=(116, 148, 118, 255), outline=(72, 96, 76, 255), width=5)
    bg = bg.filter(ImageFilter.GaussianBlur(1.8))
    bg = add_sunbeams(bg, (740, 80), [(135, 18, 700), (150, 16, 680)], color=(255, 248, 212), alpha=50)
    bg = add_bokeh(bg, [(580, 180, 14, 65), (460, 250, 12, 55), (340, 290, 16, 45)])
    return bg


def bg_mosque_dusk():
    # Serene golden-hour / twilight sky over Masjid Al-Harmoni courtyard with warm glowing lanterns!
    bg = vertical_gradient(W, H, (46, 52, 112), (236, 146, 92)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    # Warm golden sunset glow near horizon
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([200, 120, 760, 480], fill=(255, 196, 112, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(45))
    bg = Image.alpha_composite(bg, glow)
    d = ImageDraw.Draw(bg)
    # Crescent moon & soft early stars
    d.ellipse([780, 56, 822, 98], fill=(255, 244, 200, 235))
    d.ellipse([792, 50, 832, 90], fill=(64, 62, 118, 255))
    for sx, sy in [(110, 62), (240, 44), (660, 52), (890, 82), (420, 38)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 248, 224, 210))
    # Elegant Indonesian mosque architecture silhouette (emerald dome, minaret, warm arched veranda)
    d.rectangle([50, 240, 910, 420], fill=(238, 228, 208, 255))
    # Emerald dome + golden crescent finial
    d.pieslice([330, 80, 630, 320], 180, 360, fill=(44, 124, 96, 255), outline=(28, 86, 66, 255), width=4)
    d.line([480, 48, 480, 82], fill=(232, 192, 86, 255), width=4)
    d.ellipse([472, 42, 488, 58], fill=(242, 208, 108, 255))
    # Mosque arched colonnade with warm amber interior glow
    for ax in range(110, 840, 115):
        d.pieslice([ax, 252, ax + 78, 330], 180, 360, fill=(255, 214, 134, 235))
        d.rectangle([ax, 290, ax + 78, 415], fill=(255, 206, 122, 220))
    # Clean tiled courtyard
    d.rectangle([0, 415, W, H], fill=(168, 152, 136, 255))
    bg = bg.filter(ImageFilter.GaussianBlur(1.7))
    # Warm glowing lanterns & evening fireflies
    bg = add_bokeh(bg, [
        (150, 285, 22, 95), (265, 285, 22, 95), (725, 285, 22, 95), (840, 285, 22, 95),
        (120, 380, 6, 150), (850, 355, 5, 160), (760, 420, 6, 135), (195, 430, 5, 145)
    ], color=(255, 228, 132))
    return bg


def bg_graduation_future():
    # Inspiring bright golden-blue afternoon sky, fluttering petals, University & Modern City skyline!
    bg = vertical_gradient(W, H, (68, 146, 232), (255, 222, 172)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    draw_anime_clouds(d, [
        (210, 105, 140, 48, (255, 250, 240, 235)),
        (680, 92, 160, 52, (255, 246, 230, 230)),
    ])
    # Distant modern future skyline (University + Business Tower + Apartments)
    towers = [
        (80, 210, 185, 405, (148, 174, 208)),
        (205, 165, 315, 405, (124, 156, 198)),
        (640, 145, 765, 405, (132, 162, 204)),
        (780, 190, 905, 405, (152, 178, 212)),
    ]
    for x0, y0, x1, y1, col in towers:
        d.rectangle([x0, y0, x1, y1], fill=(*col, 255))
        for wy in range(y0 + 18, y1 - 20, 26):
            for wx in range(x0 + 14, x1 - 18, 24):
                d.rectangle([wx, wy, wx + 14, wy + 16], fill=(248, 238, 204, 215))
    # Sunlit campus plaza & warm trees
    d.rectangle([0, 395, W, H], fill=(224, 208, 184, 255))
    for tx, ty, tr in [(90, 355, 65), (870, 350, 68)]:
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(92, 162, 96, 255))
    bg = bg.filter(ImageFilter.GaussianBlur(1.8))
    bg = add_sunbeams(bg, (480, 120), [(65, 20, 750), (115, 20, 750), (90, 22, 680)], color=(255, 244, 196), alpha=50)
    # Floating golden celebration petals/sparkles
    bg = add_bokeh(bg, [
        (140, 120, 7, 130), (280, 190, 9, 110), (430, 140, 6, 140),
        (590, 170, 8, 125), (740, 130, 7, 135), (830, 230, 9, 115),
        (330, 310, 6, 120), (660, 290, 7, 120)
    ], color=(255, 238, 178))
    return bg


# ─── Compose All 16:9 Story CGs with Exact Master Portrait Face Lock ────────

def generate_all_story_cgs():
    morning_tint = (255, 238, 204, 0.08)
    dusk_tint = (255, 182, 112, 0.16)

    # ── Chapter 0: Prolog (3 scenes, Male & Female player variants!) ──
    for g in ['m', 'f']:
        p_file = f'portrait_player_{g}.png'

        # Scene 1: Morning Bedroom (Player getting ready for final year of SMA)
        s1 = bg_morning_bedroom()
        s1 = place_anime_char(s1, p_file, cx=460, bottom_y=545, height_px=475, warm_tint=morning_tint)
        s1 = add_cinematic_vignette(s1, strength=0.25)
        s1.convert('RGB').save(os.path.join(STORIES_DIR, f'ch0_scene1_room_{g}.png'), 'PNG', optimize=True)

        # Scene 2: Family Breakfast Table (Player + Ibu + Ayah — warm morning moment!)
        s2 = bg_family_dining()
        s2 = place_anime_char(s2, 'portrait_ayah.png', cx=740, bottom_y=495, height_px=410, warm_tint=morning_tint)
        s2 = place_anime_char(s2, 'portrait_ibu.png',  cx=545, bottom_y=505, height_px=415, warm_tint=morning_tint)
        s2 = place_anime_char(s2, p_file,              cx=245, bottom_y=520, height_px=445, warm_tint=morning_tint)
        s2 = draw_dining_table_fg(s2)
        s2 = add_cinematic_vignette(s2, strength=0.26)
        s2.convert('RGB').save(os.path.join(STORIES_DIR, f'ch0_scene2_breakfast_{g}.png'), 'PNG', optimize=True)

        # Scene 3: Stepping out into sunlit Kota Harmoni
        s3 = bg_sunny_town_street()
        s3 = place_anime_char(s3, p_file, cx=390, bottom_y=545, height_px=465, warm_tint=morning_tint)
        s3 = add_cinematic_vignette(s3, strength=0.22)
        s3.convert('RGB').save(os.path.join(STORIES_DIR, f'ch0_scene3_town_{g}.png'), 'PNG', optimize=True)

    # ── Chapter 1: Obrolan di Koridor SMA (2 scenes, M/F variants) ──
    for g in ['m', 'f']:
        p_file = f'portrait_player_{g}.png'
        # Scene 1: Corridor chat with Budi
        c1_1 = bg_school_corridor()
        c1_1 = place_anime_char(c1_1, p_file,                cx=290, bottom_y=545, height_px=460, warm_tint=morning_tint)
        c1_1 = place_anime_char(c1_1, 'portrait_teman_l.png',cx=665, bottom_y=545, height_px=455, warm_tint=morning_tint)
        c1_1 = add_cinematic_vignette(c1_1, strength=0.24)
        c1_1.convert('RGB').save(os.path.join(STORIES_DIR, f'ch1_scene1_corridor_{g}.png'), 'PNG', optimize=True)

        # Scene 2: Future discussion with Budi & Rani
        c1_2 = bg_school_corridor()
        c1_2 = place_anime_char(c1_2, 'portrait_teman_p.png',cx=760, bottom_y=538, height_px=425, warm_tint=morning_tint)
        c1_2 = place_anime_char(c1_2, 'portrait_teman_l.png',cx=535, bottom_y=545, height_px=445, warm_tint=morning_tint)
        c1_2 = place_anime_char(c1_2, p_file,                cx=235, bottom_y=545, height_px=455, warm_tint=morning_tint)
        c1_2 = add_cinematic_vignette(c1_2, strength=0.24)
        c1_2.convert('RGB').save(os.path.join(STORIES_DIR, f'ch1_scene2_future_{g}.png'), 'PNG', optimize=True)

    # ── Chapter 2: Teduh di Senja Hari — Masjid Al-Harmoni (2 scenes, M/F variants) ──
    # Shared atmospheric establishing shot of Masjid at dusk
    c2_1 = bg_mosque_dusk()
    c2_1 = add_cinematic_vignette(c2_1, tint=(24, 18, 36), strength=0.30)
    c2_1.convert('RGB').save(os.path.join(STORIES_DIR, 'ch2_scene1_mosque_dusk.png'), 'PNG', optimize=True)

    for g in ['m', 'f']:
        p_file = f'portrait_player_{g}.png'
        c2_2 = bg_mosque_dusk()
        c2_2 = place_anime_char(c2_2, p_file,                       cx=290, bottom_y=545, height_px=455, warm_tint=dusk_tint)
        c2_2 = place_anime_char(c2_2, 'portrait_ustadz_farhan.png', cx=675, bottom_y=545, height_px=460, warm_tint=dusk_tint)
        c2_2 = add_cinematic_vignette(c2_2, tint=(24, 18, 36), strength=0.28)
        c2_2.convert('RGB').save(os.path.join(STORIES_DIR, f'ch2_scene2_ustadz_{g}.png'), 'PNG', optimize=True)

    # ── Chapter 3: Gerbang Masa Depan — Kelulusan SMA (3 scenes, M/F variants) ──
    for g in ['m', 'f']:
        p_file = f'portrait_player_{g}.png'
        # Scene 1: Graduation celebration with Ibu, Ayah & Budi
        c3_1 = bg_graduation_future()
        c3_1 = place_anime_char(c3_1, 'portrait_ayah.png',    cx=805, bottom_y=535, height_px=415, warm_tint=morning_tint)
        c3_1 = place_anime_char(c3_1, 'portrait_ibu.png',     cx=635, bottom_y=538, height_px=415, warm_tint=morning_tint)
        c3_1 = place_anime_char(c3_1, 'portrait_teman_l.png', cx=185, bottom_y=538, height_px=425, flip=True, warm_tint=morning_tint)
        c3_1 = place_anime_char(c3_1, p_file,                 cx=410, bottom_y=545, height_px=465, warm_tint=morning_tint)
        c3_1 = add_cinematic_vignette(c3_1, strength=0.22)
        c3_1.convert('RGB').save(os.path.join(STORIES_DIR, f'ch3_scene1_graduation_{g}.png'), 'PNG', optimize=True)

        # Scene 2: Stepping into the Future Post-SMA District (University / Office / Housing)
        c3_2 = bg_graduation_future()
        c3_2 = place_anime_char(c3_2, p_file, cx=480, bottom_y=545, height_px=480, warm_tint=morning_tint)
        c3_2 = add_cinematic_vignette(c3_2, strength=0.20)
        c3_2.convert('RGB').save(os.path.join(STORIES_DIR, f'ch3_scene2_newchapter_{g}.png'), 'PNG', optimize=True)

    # Copy default thumbnail alias so ch1_scene1_corridor.png & ch3_scene1_graduation.png also exist
    for alias, src in [
        ('ch1_scene1_corridor.png', 'ch1_scene1_corridor_m.png'),
        ('ch3_scene1_graduation.png', 'ch3_scene1_graduation_m.png'),
    ]:
        Image.open(os.path.join(STORIES_DIR, src)).save(os.path.join(STORIES_DIR, alias), 'PNG', optimize=True)

    # Build a 2x3 contact sheet preview of the 16:9 story CGs
    samples = [
        'ch0_scene1_room_m.png', 'ch0_scene2_breakfast_m.png',
        'ch0_scene3_town_f.png', 'ch1_scene2_future_m.png',
        'ch2_scene2_ustadz_m.png', 'ch3_scene1_graduation_f.png'
    ]
    sheet = Image.new('RGB', (480 * 2, 270 * 3), (12, 18, 30))
    for i, name in enumerate(samples):
        im = Image.open(os.path.join(STORIES_DIR, name)).resize((480, 270), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % 2) * 480, (i // 2) * 270))
    sheet.save(os.path.join(BRAIN_SCRATCH, 'v7_story_cgs_preview.png'))
    print(f"Generated all 16:9 Story CGs in {STORIES_DIR}!")


if __name__ == '__main__':
    create_restyled_anime_portraits()
    generate_all_story_cgs()
