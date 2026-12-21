#!/usr/bin/env python3
"""
Life Journey v8.0 — Pixel World Assets & Dual-District Terrain Plate Builder.

Generates:
 1. 11 crisp 2D pixel urban & vehicle props (cars, scooters, city bus, bus stop shelter,
    parking sign, flower planter, city streetlight) in `game/assets/props/`.
 2. 5 crisp 2D pixel decorative downtown buildings (Kopi Harmoni, Bank Harmoni,
    Harmoni Plaza, Menara Bisnis, Taman Air Mancur) in `game/assets/buildings/`.
 3. 2 dedicated pixel terrain plates:
    - `terrain_plate_hub_v8.png` (46x32 = 1472x1024): Kawasan Awal (with parking bays & East Bus Bay)
    - `terrain_plate_kota_v8.png` (48x32 = 1536x1024): Pusat Kota Harmoni (modern downtown avenues,
      landscaped median, parking lots, fountain plaza & West Bus Bay)
"""
from pathlib import Path
import random
from PIL import Image, ImageDraw

GAME = Path("/home/abarox/Desktop/prototipe web statis game/game")
PROPS_DIR = GAME / "assets" / "props"
BLD_DIR = GAME / "assets" / "buildings"
TERRAIN_DIR = GAME / "assets" / "terrain"
SCRATCH = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch")

PROPS_DIR.mkdir(parents=True, exist_ok=True)
BLD_DIR.mkdir(parents=True, exist_ok=True)
TERRAIN_DIR.mkdir(parents=True, exist_ok=True)
SCRATCH.mkdir(parents=True, exist_ok=True)

OUTLINE = (24, 30, 46, 255)


def rect(d, x0, y0, x1, y1, fill, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def make_car(body_main, body_hi, body_sh, is_suv=False):
    w, h = 64, (38 if is_suv else 36)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Ground shadow
    d.ellipse([4, h - 10, w - 4, h - 1], fill=(16, 22, 34, 115))
    # Lower body chassis
    top_body = 14 if is_suv else 15
    rect(d, 4, top_body, w - 5, h - 8, body_main, OUTLINE)
    # Top body highlight strip
    rect(d, 6, top_body + 2, w - 7, top_body + 5, body_hi)
    # Lower body shade + bumper
    rect(d, 5, h - 13, w - 6, h - 9, body_sh)
    rect(d, 3, h - 14, 7, h - 9, (58, 66, 84, 255), OUTLINE)
    rect(d, w - 8, h - 14, w - 4, h - 9, (58, 66, 84, 255), OUTLINE)
    # Cabin / roof
    cx0 = 12 if is_suv else 15
    cx1 = w - 11 if is_suv else w - 16
    cy0 = 4 if is_suv else 6
    rect(d, cx0, cy0, cx1, top_body + 1, body_main, OUTLINE)
    rect(d, cx0 + 2, cy0 + 2, cx1 - 2, cy0 + 4, body_hi)
    if is_suv:
        # Roof rack bars
        rect(d, cx0 + 3, cy0 - 2, cx1 - 3, cy0, (70, 78, 96, 255))
    # Windows (tinted cyan-slate glass + crisp specular reflection)
    win_l0, win_l1 = cx0 + 3, 30
    win_r0, win_r1 = 33, cx1 - 3
    for wx0, wx1 in ((win_l0, win_l1), (win_r0, win_r1)):
        rect(d, wx0, cy0 + 5, wx1, top_body, (72, 116, 154, 255), (36, 52, 74, 255))
        d.line([(wx0 + 2, cy0 + 7), (wx0 + 6, cy0 + 11)], fill=(178, 224, 248, 255), width=2)
    # Door seam + handle
    d.line([(31, top_body + 1), (31, h - 10)], fill=body_sh, width=1)
    rect(d, 25, top_body + 5, 29, top_body + 6, (220, 228, 240, 255))
    rect(d, 37, top_body + 5, 41, top_body + 6, (220, 228, 240, 255))
    # Headlight (right) & taillight (left)
    rect(d, w - 7, top_body + 3, w - 5, top_body + 8, (255, 244, 176, 255))
    rect(d, 4, top_body + 3, 6, top_body + 8, (238, 72, 72, 255))
    # Wheels with hubcaps
    for wx in (14, w - 24):
        d.ellipse([wx, h - 14, wx + 11, h - 3], fill=(34, 38, 48, 255), outline=OUTLINE)
        d.ellipse([wx + 3, h - 11, wx + 8, h - 6], fill=(192, 200, 214, 255))
    return im


def make_scooter(body_main, body_hi, body_sh):
    w, h = 32, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, h - 7, w - 4, h - 1], fill=(16, 22, 34, 115))
    # Rear & front wheels
    for wx in (5, 20):
        d.ellipse([wx, h - 11, wx + 7, h - 4], fill=(32, 36, 46, 255), outline=OUTLINE)
        d.ellipse([wx + 2, h - 9, wx + 5, h - 6], fill=(176, 184, 198, 255))
    # Main scooter body & leg shield
    rect(d, 6, 13, 19, 19, body_main, OUTLINE)
    rect(d, 7, 14, 18, 15, body_hi)
    rect(d, 19, 10, 25, 19, body_main, OUTLINE)
    rect(d, 20, 11, 23, 18, body_hi)
    # Dark leather seat
    rect(d, 7, 10, 17, 13, (46, 48, 60, 255), OUTLINE)
    # Handlebar + mirror + headlight
    rect(d, 19, 5, 24, 10, body_sh, OUTLINE)
    d.line([(21, 5), (18, 2)], fill=(90, 98, 118, 255), width=1)
    rect(d, 16, 1, 19, 3, (176, 214, 240, 255), OUTLINE)
    rect(d, 24, 7, 26, 10, (255, 246, 180, 255))
    # Kickstand
    d.line([(13, 19), (11, 24)], fill=(60, 68, 84, 255), width=2)
    return im


def make_city_bus():
    w, h = 116, 54
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, h - 12, w - 6, h - 1], fill=(14, 20, 32, 125))
    # Bus main body (Trans-Harmoni Sky Blue + Cream + Warm Gold stripe)
    rect(d, 5, 8, w - 6, h - 9, (46, 112, 196, 255), OUTLINE)
    rect(d, 7, 10, w - 8, 14, (86, 152, 232, 255))
    # Cream upper cabin band
    rect(d, 6, 15, w - 7, 31, (242, 245, 250, 255))
    # Gold express stripe
    rect(d, 6, 31, w - 7, 35, (238, 182, 56, 255))
    rect(d, 6, 35, w - 7, h - 10, (36, 92, 168, 255))
    # Roof AC units
    rect(d, 26, 4, 48, 8, (214, 222, 234, 255), OUTLINE)
    rect(d, 64, 4, 86, 8, (214, 222, 234, 255), OUTLINE)
    # Panoramic windows + folding passenger door
    for wx in (11, 29, 47, 65, 83):
        rect(d, wx, 17, wx + 14, 29, (52, 92, 128, 255), (28, 42, 64, 255))
        d.line([(wx + 2, 19), (wx + 6, 24)], fill=(156, 212, 242, 255), width=2)
    # Front windshield + amber LED route board
    rect(d, w - 16, 14, w - 7, 31, (58, 104, 142, 255), (28, 42, 64, 255))
    rect(d, w - 20, 10, w - 8, 13, (26, 32, 46, 255))
    rect(d, w - 18, 11, w - 10, 12, (255, 206, 72, 255))  # LED text glow
    # Headlight & bumper
    rect(d, w - 8, 36, w - 6, 41, (255, 244, 172, 255))
    rect(d, 5, 36, 7, 41, (236, 68, 68, 255))
    # Wheels
    for wx in (20, w - 34):
        d.ellipse([wx, h - 17, wx + 14, h - 3], fill=(30, 34, 44, 255), outline=OUTLINE)
        d.ellipse([wx + 4, h - 13, wx + 10, h - 7], fill=(198, 206, 220, 255))
    return im


def make_halte_bus():
    w, h = 128, 76
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Platform slab shadow + raised concrete platform
    rect(d, 4, h - 14, w - 4, h - 2, (164, 172, 184, 255), OUTLINE)
    rect(d, 6, h - 12, w - 6, h - 5, (194, 202, 214, 255))
    # Tactile yellow safety strip along front edge
    rect(d, 6, h - 5, w - 6, h - 3, (236, 194, 58, 255))
    # Back glass panels (translucent sky tint)
    rect(d, 14, 22, 98, h - 14, (132, 184, 220, 185), (48, 64, 92, 255))
    for px in (42, 70):
        rect(d, px, 22, px + 3, h - 14, (64, 78, 102, 255))
    # Glass diagonal shine
    for gx in (20, 48, 76):
        d.line([(gx, 28), (gx + 10, 44)], fill=(224, 246, 255, 190), width=2)
    # Route map box inside center panel
    rect(d, 48, 29, 66, 46, (248, 244, 232, 255), (42, 54, 78, 255))
    d.line([(51, 37), (63, 37)], fill=(46, 118, 206, 255), width=2)
    d.ellipse([50, 35, 54, 39], fill=(228, 78, 78, 255))
    d.ellipse([60, 35, 64, 39], fill=(56, 178, 112, 255))
    # Metal support pillars
    for px in (12, 96):
        rect(d, px, 18, px + 5, h - 12, (74, 86, 108, 255), OUTLINE)
    # Sloped shelter roof canopy (blue + gold "HALTE BUS" fascia)
    rect(d, 6, 8, 106, 21, (38, 96, 174, 255), OUTLINE)
    rect(d, 8, 10, 104, 13, (78, 142, 222, 255))
    rect(d, 8, 16, 104, 20, (238, 184, 58, 255))
    # Waiting bench
    rect(d, 22, h - 24, 88, h - 18, (186, 128, 76, 255), OUTLINE)
    rect(d, 24, h - 23, 86, h - 21, (218, 162, 104, 255))
    for lx in (28, 54, 80):
        rect(d, lx, h - 18, lx + 3, h - 12, (56, 66, 84, 255))
    # Standalone Bus Stop Sign Post on right side
    rect(d, 112, 18, 116, h - 10, (124, 134, 152, 255), OUTLINE)
    rect(d, 106, 4, 122, 20, (42, 108, 196, 255), OUTLINE)
    rect(d, 108, 6, 120, 18, (248, 250, 255, 255))
    # Mini bus icon inside sign
    rect(d, 110, 8, 118, 15, (42, 108, 196, 255))
    rect(d, 111, 9, 117, 12, (164, 218, 248, 255))
    rect(d, 111, 15, 113, 17, (38, 44, 58, 255))
    rect(d, 115, 15, 117, 17, (38, 44, 58, 255))
    return im


def make_parking_sign():
    im = Image.new("RGBA", (24, 42), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 36, 18, 41], fill=(16, 22, 34, 100))
    rect(d, 10, 16, 13, 38, (150, 160, 178, 255), OUTLINE)
    rect(d, 4, 2, 19, 17, (38, 104, 196, 255), OUTLINE)
    rect(d, 6, 4, 17, 15, (52, 122, 216, 255))
    # Crisp pixel "P"
    rect(d, 9, 6, 11, 14, (255, 255, 255, 255))
    rect(d, 11, 6, 15, 8, (255, 255, 255, 255))
    rect(d, 11, 10, 15, 11, (255, 255, 255, 255))
    rect(d, 14, 7, 15, 10, (255, 255, 255, 255))
    return im


def make_planter():
    im = Image.new("RGBA", (28, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([3, 23, 25, 29], fill=(16, 22, 34, 95))
    rect(d, 4, 14, 23, 25, (194, 184, 168, 255), OUTLINE)
    rect(d, 3, 12, 24, 16, (218, 208, 192, 255), OUTLINE)
    # Lush bush + pink/gold blooms
    d.ellipse([4, 3, 23, 16], fill=(56, 124, 68, 255), outline=OUTLINE)
    d.ellipse([7, 2, 20, 12], fill=(82, 164, 90, 255))
    for fx, fy, col in [(8, 6, (242, 112, 156, 255)), (16, 5, (250, 206, 78, 255)), (13, 9, (242, 112, 156, 255)), (19, 9, (255, 152, 186, 255))]:
        rect(d, fx, fy, fx + 2, fy + 2, col)
    return im


def make_city_lamp():
    im = Image.new("RGBA", (20, 58), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([5, 52, 15, 57], fill=(14, 20, 32, 110))
    rect(d, 8, 10, 11, 54, (74, 86, 108, 255), OUTLINE)
    rect(d, 6, 48, 13, 54, (54, 64, 84, 255), OUTLINE)
    # Modern double lamp arms
    rect(d, 2, 8, 17, 11, (74, 86, 108, 255), OUTLINE)
    rect(d, 2, 10, 6, 14, (255, 242, 184, 255), OUTLINE)
    rect(d, 13, 10, 17, 14, (255, 242, 184, 255), OUTLINE)
    return im


# ── Decorative City Buildings (Clean 2D Pixel Front Facades matching bld_minimarket style) ──

def draw_window_grid(d, x0, y0, cols, rows, ww, wh, gx, gy, glass_rgb=(112, 174, 218, 255), warm=False):
    for r in range(rows):
        for c in range(cols):
            wx = x0 + c * (ww + gx)
            wy = y0 + r * (wh + gy)
            col = (246, 218, 146, 255) if (warm and (r + c) % 2 == 0) else glass_rgb
            rect(d, wx, wy, wx + ww, wy + wh, col, (36, 48, 72, 255))
            d.line([(wx + 2, wy + 2), (wx + ww - 2, wy + 2)], fill=(224, 244, 255, 190), width=1)
            d.line([(wx + 3, wy + 3), (wx + 6, wy + wh - 3)], fill=(255, 255, 255, 115), width=2)


def make_dekor_kafe():
    w, h = 224, 160
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Base patio step
    rect(d, 8, h - 10, w - 8, h - 2, (162, 148, 132, 255), OUTLINE)
    # Warm brick + cream facade
    rect(d, 14, 34, w - 14, h - 10, (238, 224, 200, 255), OUTLINE)
    rect(d, 14, h - 54, w - 14, h - 10, (176, 108, 78, 255), OUTLINE)
    # Rooftop terracotta parapet + coffee cup emblem
    rect(d, 10, 18, w - 10, 36, (94, 58, 44, 255), OUTLINE)
    rect(d, 14, 22, w - 14, 32, (132, 82, 58, 255))
    # Signboard "KOPI HARMONI" (pixel bar aesthetic)
    rect(d, 46, 8, w - 46, 30, (44, 34, 32, 255), (218, 174, 92, 255))
    rect(d, 52, 13, 66, 25, (238, 198, 114, 255))  # coffee mug icon
    rect(d, 72, 15, w - 54, 19, (248, 236, 212, 255))
    rect(d, 72, 21, w - 72, 24, (218, 174, 92, 255))
    # Upper floor cozy windows
    draw_window_grid(d, 28, 44, 4, 1, 34, 24, 10, 0, warm=True)
    # Striped café awning
    for i in range(12):
        ax0 = 16 + i * 16
        col = (212, 88, 66, 255) if i % 2 == 0 else (248, 240, 224, 255)
        rect(d, ax0, 76, ax0 + 16, 94, col, OUTLINE)
    # Warm glowing ground floor display windows + timber door
    rect(d, 26, 98, 92, h - 16, (246, 216, 148, 255), (56, 38, 28, 255))
    rect(d, 132, 98, 198, h - 16, (246, 216, 148, 255), (56, 38, 28, 255))
    rect(d, 98, 98, 126, h - 10, (112, 72, 46, 255), OUTLINE)
    rect(d, 103, 104, 121, 130, (166, 218, 240, 255), (56, 38, 28, 255))
    return im


def make_dekor_bank():
    w, h = 256, 176
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rect(d, 8, h - 10, w - 8, h - 2, (156, 166, 182, 255), OUTLINE)
    # Stone-cream & navy corporate bank body
    rect(d, 14, 28, w - 14, h - 10, (224, 228, 236, 255), OUTLINE)
    rect(d, 10, 14, w - 10, 32, (34, 56, 96, 255), OUTLINE)
    rect(d, 14, 26, w - 14, 30, (222, 178, 68, 255))  # Gold corporate band
    # Gold emblem plaque on crown
    rect(d, 76, 6, w - 76, 24, (26, 44, 78, 255), (226, 184, 74, 255))
    rect(d, 86, 12, w - 86, 17, (242, 206, 96, 255))
    # 4 Neoclassical stone pillars
    for px in (24, 72, w - 84, w - 36):
        rect(d, px, 34, px + 12, h - 10, (206, 212, 224, 255), (96, 108, 128, 255))
    # Glass office windows
    draw_window_grid(d, 90, 42, 3, 2, 22, 24, 6, 8, glass_rgb=(88, 148, 202, 255))
    # Wide revolving glass entrance + ATM alcove
    rect(d, 96, h - 56, 160, h - 10, (68, 126, 178, 255), OUTLINE)
    rect(d, 124, h - 56, 132, h - 10, (42, 56, 82, 255))
    # ATM blue box on left
    rect(d, 42, h - 46, 66, h - 14, (44, 114, 198, 255), OUTLINE)
    rect(d, 46, h - 40, 62, h - 28, (162, 232, 255, 255))
    return im


def make_dekor_mall():
    w, h = 320, 192
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rect(d, 6, h - 10, w - 6, h - 2, (164, 170, 184, 255), OUTLINE)
    # Main modern plaza wings
    rect(d, 12, 34, w - 12, h - 10, (236, 234, 238, 255), OUTLINE)
    rect(d, 12, 34, w - 12, 46, (68, 78, 108, 255), OUTLINE)
    # Center tall glass atrium tower
    rect(d, 98, 12, 222, h - 10, (78, 138, 198, 255), OUTLINE)
    rect(d, 104, 18, 216, 36, (38, 48, 78, 255), (242, 188, 72, 255))
    rect(d, 116, 24, 204, 30, (255, 218, 112, 255))  # Plaza neon sign bar
    # Curved glass atrium panes
    draw_window_grid(d, 108, 44, 4, 2, 22, 30, 5, 8, glass_rgb=(132, 202, 242, 255))
    # Side wings showcase windows + colorful retail strips
    rect(d, 16, 48, 94, 54, (238, 112, 148, 255))
    rect(d, 226, 48, w - 16, 54, (74, 188, 164, 255))
    draw_window_grid(d, 22, 62, 2, 2, 30, 26, 8, 10, warm=True)
    draw_window_grid(d, 232, 62, 2, 2, 30, 26, 8, 10, warm=True)
    # Grand glass entrance canopy
    rect(d, 112, h - 54, 208, h - 10, (58, 112, 168, 255), OUTLINE)
    rect(d, 104, h - 62, 216, h - 52, (236, 178, 64, 255), OUTLINE)
    return im


def make_dekor_menara():
    w, h = 224, 208
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rect(d, 12, h - 10, w - 12, h - 2, (148, 158, 174, 255), OUTLINE)
    # Rooftop spire & penthouse
    rect(d, 110, 2, 114, 18, (164, 178, 198, 255), OUTLINE)
    rect(d, 64, 14, 160, 30, (52, 70, 104, 255), OUTLINE)
    # Tall modern steel-glass skyscraper body
    rect(d, 22, 28, w - 22, h - 10, (66, 94, 134, 255), OUTLINE)
    rect(d, 26, 32, w - 26, 38, (112, 152, 198, 255))
    # 5 floors of reflective cyan-blue curtain wall windows
    draw_window_grid(d, 34, 44, 5, 4, 26, 20, 6, 8, glass_rgb=(124, 192, 236, 255))
    # Ground floor modern lobby
    rect(d, 34, h - 46, w - 34, h - 10, (44, 62, 94, 255), OUTLINE)
    rect(d, 84, h - 42, 140, h - 10, (168, 222, 248, 255), (34, 46, 70, 255))
    return im


def make_taman_air():
    w, h = 128, 96
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Octagonal stone plaza rim
    d.ellipse([6, 22, w - 6, h - 4], fill=(176, 182, 194, 255), outline=OUTLINE)
    d.ellipse([12, 28, w - 12, h - 10], fill=(214, 218, 226, 255), outline=(104, 114, 132, 255))
    # Sparkling turquoise pool
    d.ellipse([18, 34, w - 18, h - 16], fill=(64, 176, 212, 255), outline=(38, 114, 148, 255))
    d.ellipse([26, 40, w - 26, h - 22], fill=(98, 206, 236, 255))
    # Center stone pedestal & water jets
    rect(d, 54, 28, 74, 62, (204, 210, 222, 255), OUTLINE)
    d.ellipse([42, 26, 86, 40], fill=(224, 228, 236, 255), outline=OUTLINE)
    d.ellipse([48, 29, 80, 37], fill=(122, 224, 248, 255))
    # Sparkling water arc spray
    for x in (52, 60, 64, 68, 76):
        d.line([(64, 28), (x, 12 if x == 64 else 18)], fill=(218, 248, 255, 255), width=2)
    return im


# ── Dual-District Pixel Terrain Plate Generators ────────────────────────────

def draw_grass_base(im, seed=42):
    rng = random.Random(seed)
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.rectangle([0, 0, w, h], fill=(92, 134, 78))
    # Subtle pixel grass tufts & clover tiles
    for ty in range(0, h, 32):
        for tx in range(0, w, 32):
            if (tx // 32 + ty // 32) % 2 == 0:
                d.rectangle([tx, ty, tx + 31, ty + 31], fill=(96, 139, 82))
            for _ in range(4):
                gx = tx + rng.randint(2, 28)
                gy = ty + rng.randint(2, 28)
                d.rectangle([gx, gy, gx + 2, gy + 1], fill=(122, 166, 98))
                d.rectangle([gx + 1, gy + 2, gx + 3, gy + 2], fill=(68, 102, 58))
            if rng.random() < 0.16:
                fx, fy = tx + rng.randint(4, 26), ty + rng.randint(4, 26)
                d.rectangle([fx, fy, fx + 2, fy + 2], fill=(244, 226, 138))


def draw_paved_plaza(d, tx0, ty0, tw, th, base=(178, 182, 190), alt=(170, 174, 184), grout=(142, 148, 160)):
    ts = 32
    x0, y0, x1, y1 = tx0 * ts, ty0 * ts, (tx0 + tw) * ts - 1, (ty0 + th) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=base)
    for ty in range(ty0, ty0 + th):
        for tx in range(tx0, tx0 + tw):
            px, py = tx * ts, ty * ts
            if (tx + ty) % 2 == 1:
                d.rectangle([px, py, px + ts - 1, py + ts - 1], fill=alt)
            d.rectangle([px, py, px + ts - 1, py + ts - 1], outline=grout)


def draw_school_brick_courtyard(d, tx0, ty0, tw, th):
    """Handsome Indonesian school paving-block courtyard with red terracotta brick entrance path."""
    ts = 32
    x0, y0, x1, y1 = tx0 * ts, ty0 * ts, (tx0 + tw) * ts - 1, (ty0 + th) * ts - 1
    # 1. Cream stone outer curb border
    d.rectangle([x0, y0, x1, y1], fill=(214, 208, 194), outline=(138, 132, 120))
    # 2. Inner light warm-gray interlocking paving blocks (lapangan upacara)
    ix0, iy0, ix1, iy1 = x0 + 6, y0 + 6, x1 - 6, y1 - 6
    d.rectangle([ix0, iy0, ix1, iy1], fill=(196, 194, 186), outline=(146, 144, 136))
    for py in range(iy0, iy1, 8):
        row = (py - iy0) // 8
        offset = 8 if row % 2 == 1 else 0
        for px in range(ix0 - offset, ix1, 16):
            bx0, bx1 = max(ix0, px), min(ix1, px + 15)
            by1 = min(iy1, py + 7)
            if bx1 > bx0 and by1 > py:
                shade = (190, 188, 180) if ((px // 16) + row) % 2 == 0 else (202, 200, 192)
                d.rectangle([bx0, py, bx1, by1], fill=shade, outline=(162, 160, 152))

    # 3. Terracotta-red staggered brick entrance walkway leading straight up to SMA front porch (x=7.5..11.5, y=10..13)
    wx0, wy0, wx1, wy1 = int(7.5 * ts), 10 * ts, int(11.5 * ts) - 1, (ty0 + th) * ts - 1
    d.rectangle([wx0 - 4, wy0, wx1 + 4, wy1], fill=(224, 218, 204), outline=(142, 136, 124))
    d.rectangle([wx0, wy0, wx1, wy1], fill=(184, 108, 84))
    for py in range(wy0, wy1, 8):
        row = (py - wy0) // 8
        offset = 8 if row % 2 == 1 else 0
        for px in range(wx0 - offset, wx1, 16):
            bx0, bx1 = max(wx0, px), min(wx1, px + 15)
            by1 = min(wy1, py + 7)
            if bx1 > bx0 and by1 > py:
                bcol = (188, 108, 82) if ((px // 16) + row) % 2 == 0 else (174, 96, 72)
                d.rectangle([bx0, py, bx1, by1], fill=bcol, outline=(132, 72, 54))

    # 4. Crisp white stone ceremony square accent lines around flagpole courtyard (left side)
    fx0, fy0, fx1, fy1 = int(3.2 * ts), int(10.6 * ts), int(7.0 * ts), int(12.6 * ts)
    d.rectangle([fx0, fy0, fx1, fy1], outline=(228, 224, 212), width=2)


def draw_yard(d, tx0, ty0, tw, th, base=(186, 158, 114), fleck=(164, 134, 92)):
    ts = 32
    rng = random.Random(tx0 * 97 + ty0 * 31)
    x0, y0, x1, y1 = tx0 * ts, ty0 * ts, (tx0 + tw) * ts - 1, (ty0 + th) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=base, outline=(136, 110, 74))
    for _ in range(tw * th * 6):
        px = rng.randint(x0 + 3, x1 - 4)
        py = rng.randint(y0 + 3, y1 - 4)
        d.rectangle([px, py, px + 2, py + 2], fill=fleck)


def draw_road_h(d, tx0, ty, tw, lanes=2):
    ts = 32
    x0, x1 = tx0 * ts, (tx0 + tw) * ts - 1
    # Sidewalks above & below road
    draw_paved_plaza(d, tx0, ty - 1, tw, 1, (176, 178, 186), (168, 170, 178), (132, 136, 148))
    draw_paved_plaza(d, tx0, ty + lanes, tw, 1, (176, 178, 186), (168, 170, 178), (132, 136, 148))
    # Asphalt
    y0, y1 = ty * ts, (ty + lanes) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=(50, 58, 74))
    # Curbs
    d.line([(x0, y0), (x1, y0)], fill=(214, 218, 226), width=2)
    d.line([(x0, y1), (x1, y1)], fill=(214, 218, 226), width=2)
    # Dashed lane center markings
    mid_y = (y0 + y1) // 2
    for dx in range(x0 + 8, x1 - 12, 32):
        d.rectangle([dx, mid_y - 2, dx + 16, mid_y + 1], fill=(238, 206, 108))


def draw_road_v(d, tx, ty0, th, lanes=2):
    ts = 32
    y0, y1 = ty0 * ts, (ty0 + th) * ts - 1
    draw_paved_plaza(d, tx - 1, ty0, 1, th, (176, 178, 186), (168, 170, 178), (132, 136, 148))
    draw_paved_plaza(d, tx + lanes, ty0, 1, th, (176, 178, 186), (168, 170, 178), (132, 136, 148))
    x0, x1 = tx * ts, (tx + lanes) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=(50, 58, 74))
    d.line([(x0, y0), (x0, y1)], fill=(214, 218, 226), width=2)
    d.line([(x1, y0), (x1, y1)], fill=(214, 218, 226), width=2)
    mid_x = (x0 + x1) // 2
    for dy in range(y0 + 8, y1 - 12, 32):
        d.rectangle([mid_x - 2, dy, mid_x + 1, dy + 16], fill=(238, 206, 108))


def draw_intersection(d, tx, ty, lanes_x=2, lanes_y=2):
    ts = 32
    x0, y0 = tx * ts, ty * ts
    x1, y1 = (tx + lanes_x) * ts - 1, (ty + lanes_y) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=(50, 58, 74))
    # Crisp white zebra crosswalks on all 4 approaches
    for i in range(4):
        off = 6 + i * 14
        # Top & Bottom crosswalks
        d.rectangle([x0 + off, y0 - 16, x0 + off + 8, y0 - 3], fill=(236, 240, 248))
        d.rectangle([x0 + off, y1 + 3, x0 + off + 8, y1 + 16], fill=(236, 240, 248))
        # Left & Right crosswalks
        d.rectangle([x0 - 16, y0 + off, x0 - 3, y0 + off + 8], fill=(236, 240, 248))
        d.rectangle([x1 + 3, y0 + off, x1 + 16, y0 + off + 8], fill=(236, 240, 248))


def draw_parking_lot(d, tx0, ty0, tw, th, slots=3):
    """Draw realistic dark-grey asphalt parking bay with crisp white parking stall dividers."""
    ts = 32
    x0, y0 = tx0 * ts, ty0 * ts
    x1, y1 = (tx0 + tw) * ts - 1, (ty0 + th) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=(64, 72, 88), outline=(188, 194, 206))
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=(232, 236, 244))
    step = (x1 - x0 - 4) / max(1, slots)
    for i in range(1, slots):
        sx = int(x0 + 2 + i * step)
        d.line([(sx, y0 + 4), (sx, y1 - 8)], fill=(236, 240, 248), width=2)


def draw_bus_bay(d, tx0, ty0, tw=6):
    """Draw a dedicated blue-and-yellow striped Indonesian Trans-Harmoni bus stop bay."""
    ts = 32
    x0, y0 = tx0 * ts, ty0 * ts
    x1, y1 = (tx0 + tw) * ts - 1, (ty0 + 2) * ts - 1
    d.rectangle([x0, y0, x1, y1], fill=(44, 62, 92), outline=(238, 194, 62))
    # Yellow zigzag / hatch border along curb
    for sx in range(x0 + 6, x1 - 10, 18):
        d.rectangle([sx, y0 + 2, sx + 10, y0 + 5], fill=(242, 196, 60))
        d.rectangle([sx, y1 - 5, sx + 10, y1 - 2], fill=(242, 196, 60))


def build_hub_terrain_v8():
    """46x32 Kawasan Awal (Suburban Kota Harmoni Lama) with parking bays & East Halte Bus."""
    im = Image.new("RGB", (46 * 32, 32 * 32))
    draw_grass_base(im, seed=101)
    d = ImageDraw.Draw(im)

    # Yards for buildings
    draw_school_brick_courtyard(d, 2, 3, 16, 10)  # SMA Negeri 1 brick & paving courtyard!
    draw_yard(d, 1, 20, 10, 9)    # Rumah Orang Tua yard
    draw_paved_plaza(d, 11, 20, 8, 9, (196, 208, 194), (186, 200, 184), (144, 162, 144))  # Masjid courtyard
    draw_paved_plaza(d, 23, 3, 16, 10, (186, 184, 180), (178, 176, 172), (148, 146, 142))  # Mini Mart & Kosmetik strip
    draw_paved_plaza(d, 23, 19, 17, 11, (164, 168, 176), (156, 160, 168), (132, 136, 146))  # SPBU, Gym & Game Center

    # Parking lots with painted stalls!
    draw_parking_lot(d, 13, 11, 5, 2, slots=3)   # Parkiran SMA
    draw_parking_lot(d, 23, 11, 6, 2, slots=3)   # Parkiran Mini Mart
    draw_parking_lot(d, 33, 11, 5, 2, slots=3)   # Parkiran Kosmetik
    draw_parking_lot(d, 31, 20, 7, 2, slots=3)   # Parkiran Gym / Game Center

    # Main East-West Boulevard (y=15..16) & North-South Avenue (x=20..21)
    draw_road_h(d, 0, 15, 46, lanes=2)
    draw_road_v(d, 20, 0, 32, lanes=2)
    draw_intersection(d, 20, 15, 2, 2)

    # East Halte Bus Plaza & Bus Bay (x=39..45, y=11..18)
    draw_paved_plaza(d, 39, 11, 6, 4, (194, 200, 212), (186, 192, 204), (146, 154, 168))
    draw_bus_bay(d, 39, 15, tw=6)

    out = TERRAIN_DIR / "terrain_plate_hub_v8.png"
    im.save(out, format="PNG", optimize=True)
    print(f"Saved {out.name} {im.size}")
    return im


def build_kota_pusat_terrain_v8():
    """48x32 Pusat Kota Harmoni (Modern Metropolitan Downtown District)."""
    im = Image.new("RGB", (48 * 32, 32 * 32))
    draw_grass_base(im, seed=202)
    d = ImageDraw.Draw(im)

    # Sleek modern paved granite blocks across downtown
    draw_paved_plaza(d, 1, 2, 46, 28, (186, 192, 202), (178, 184, 196), (150, 156, 170))

    # Green landscaped urban park strips around University, Apartments & Central Fountain Plaza
    draw_grass_base_region = lambda x0, y0, tw, th: d.rectangle(
        [x0 * 32, y0 * 32, (x0 + tw) * 32 - 1, (y0 + th) * 32 - 1],
        fill=(88, 140, 86), outline=(146, 154, 168)
    )
    draw_grass_base_region(2, 2, 12, 10)    # Kampus green lawn
    draw_grass_base_region(18, 19, 12, 10)  # Central Park & Kopi Harmoni terrace
    draw_grass_base_region(34, 19, 12, 10)  # Apartemen garden

    # Painted modern parking lots across Downtown!
    draw_parking_lot(d, 8, 10, 6, 2, slots=3)     # Parkiran Universitas
    draw_parking_lot(d, 18, 10, 6, 2, slots=3)    # Parkiran Harmoni Plaza
    draw_parking_lot(d, 34, 10, 6, 2, slots=3)    # Parkiran Perkantoran
    draw_parking_lot(d, 8, 27, 6, 2, slots=3)     # Parkiran Rumah Kos
    draw_parking_lot(d, 35, 27, 6, 2, slots=3)    # Parkiran Apartemen

    # Main 2-lane East-West Grand Downtown Avenue (y=14..15) + 2 North-South Avenues (x=15..16, x=31..32)
    draw_road_h(d, 0, 14, 48, lanes=2)
    draw_road_v(d, 15, 0, 32, lanes=2)
    draw_road_v(d, 31, 0, 32, lanes=2)
    draw_intersection(d, 15, 14, 2, 2)
    draw_intersection(d, 31, 14, 2, 2)

    # Central Fountain Stone Courtyard (x=21..27, y=19..23)
    draw_paved_plaza(d, 21, 19, 6, 4, (206, 210, 220), (198, 202, 212), (160, 166, 180))

    # West Halte Bus Pusat Kota Platform & Bus Bay (x=1..7, y=11..16)
    draw_paved_plaza(d, 1, 11, 6, 3, (194, 202, 216), (186, 194, 208), (144, 154, 170))
    draw_bus_bay(d, 1, 14, tw=6)

    out = TERRAIN_DIR / "terrain_plate_kota_v8.png"
    im.save(out, format="PNG", optimize=True)
    print(f"Saved {out.name} {im.size}")
    return im


def main():
    props = {
        "prop_mobil_sedan_merah.png": make_car((204, 58, 62, 255), (236, 98, 102, 255), (144, 34, 40, 255), is_suv=False),
        "prop_mobil_suv_biru.png": make_car((52, 104, 184, 255), (92, 148, 224, 255), (34, 68, 126, 255), is_suv=True),
        "prop_mobil_putih.png": make_car((234, 238, 246, 255), (252, 254, 255, 255), (182, 190, 206, 255), is_suv=False),
        "prop_motor_merah.png": make_scooter((208, 56, 62, 255), (240, 100, 104, 255), (144, 34, 40, 255)),
        "prop_motor_biru.png": make_scooter((54, 112, 196, 255), (96, 156, 232, 255), (34, 72, 134, 255)),
        "prop_motor_hitam.png": make_scooter((56, 62, 76, 255), (92, 100, 118, 255), (34, 38, 48, 255)),
        "prop_bus_kota.png": make_city_bus(),
        "prop_halte_bus.png": make_halte_bus(),
        "prop_papan_parkir.png": make_parking_sign(),
        "prop_pot_bunga.png": make_planter(),
        "prop_lampu_jalan_kota.png": make_city_lamp(),
    }
    for fname, im in props.items():
        im.save(PROPS_DIR / fname, format="PNG", optimize=True)
        print(f"Saved prop {fname} {im.size}")

    blds = {
        "bld_dekor_kafe.png": make_dekor_kafe(),
        "bld_dekor_bank.png": make_dekor_bank(),
        "bld_dekor_mall.png": make_dekor_mall(),
        "bld_dekor_menara.png": make_dekor_menara(),
        "bld_dekor_taman_air.png": make_taman_air(),
    }
    for fname, im in blds.items():
        im.save(BLD_DIR / fname, format="PNG", optimize=True)
        print(f"Saved building {fname} {im.size}")

    hub_im = build_hub_terrain_v8()
    kota_im = build_kota_pusat_terrain_v8()

    # Build combined QA sheet of new props + buildings
    qa = Image.new("RGB", (1120, 560), (26, 34, 52))
    qd = ImageDraw.Draw(qa)
    x, y = 16, 16
    for fname, im in props.items():
        z = im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
        if x + z.width + 16 > 1100:
            x = 16
            y += 170
        qa.paste(z, (x, y), z)
        qd.text((x, y + z.height + 4), fname.replace("prop_", "").replace(".png", ""), fill=(230, 238, 250))
        x += max(z.width, 96) + 18

    bx, by = 16, 340
    for fname, im in blds.items():
        s = min(195 / im.width, 175 / im.height)
        z = im.resize((int(im.width * s), int(im.height * s)), Image.Resampling.NEAREST)
        qa.paste(z, (bx, by), z)
        qd.text((bx, by + z.height + 4), fname.replace(".png", ""), fill=(246, 214, 130))
        bx += z.width + 20

    qa.save(SCRATCH / "v8_props_and_buildings_qa.png", format="PNG")
    # Also save scaled previews of both terrain plates
    tqa = Image.new("RGB", (1120, 420), (20, 26, 40))
    td = ImageDraw.Draw(tqa)
    tqa.paste(hub_im.resize((530, 368), Image.Resampling.NEAREST), (16, 16))
    td.text((16, 390), "terrain_plate_hub_v8 (Kawasan Awal 46x32)", fill=(235, 240, 250))
    tqa.paste(kota_im.resize((544, 362), Image.Resampling.NEAREST), (562, 16))
    td.text((562, 390), "terrain_plate_kota_v8 (Pusat Kota 48x32)", fill=(235, 240, 250))
    tqa.save(SCRATCH / "v8_terrains_qa.png", format="PNG")
    print("Saved QA sheets cleanly!")


if __name__ == "__main__":
    main()
