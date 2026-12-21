#!/usr/bin/env python3
"""
build_v81_kitchen_assets.py — Life Journey v8.1 Kitchen & Dining Overhaul.

Generates razor-sharp top-down orthogonal pixel-art furniture matching the
exact outline (#1D273B) and palette of home kitchen assets (kompor_counter,
wastafel_dapur, kulkas):
  - Upgraded Rak Piring Dinding (replaces wrong window behind stove!)
  - Matching Rak Bumbu & Peralatan Masak Dinding (above sink)
  - Long Family Dining Table (5x2 tiles = 160x64) with runner & Indonesian dishes
  - 4 True-Orthogonal Dining Chair Directions (Top/Down, Bottom/Up, Left/Right, Right/Left)
    for 6-chair formation (2 facing 2 + 1 facing 1)
  - Cozy kitchen furnishings: Woven Dining Rug, Dispenser Galon, Rice Cooker Cabinet,
    Kitchen Pedal Bin, Sink Mat, Indoor Herb/Plant Pot.
"""

from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path('/home/abarox/Desktop/prototipe web statis game/game/assets/furniture/home')
SCRATCH_QA = Path('/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch/v81_kitchen_sprites_qa.png')

# Core palette harmonized with kompor_counter, wastafel_dapur & kulkas
OUT  = (29, 39, 59, 255)      # #1D273B crisp dark navy pixel outline
SHAD = (20, 28, 44, 95)       # soft floor shadow

WOOD_DARK  = (106, 68, 42, 255)
WOOD_MID   = (145, 96, 58, 255)
WOOD_LIGHT = (182, 128, 82, 255)
WOOD_HI    = (208, 158, 108, 255)

CREAM      = (246, 238, 218, 255)
CREAM_SH   = (222, 210, 186, 255)
CREAM_LINE = (196, 180, 150, 255)

WHITE      = (250, 252, 255, 255)
PLATE_SH   = (204, 216, 230, 255)
MINT       = (140, 204, 166, 255)
MINT_DARK  = (96, 156, 122, 255)
TEAL       = (102, 178, 206, 255)
SKY_GLASS  = (148, 212, 246, 255)
SKY_DEEP   = (84, 158, 212, 255)
CORAL      = (224, 108, 92, 255)
GOLD       = (232, 184, 78, 255)
STEEL      = (166, 178, 192, 255)
STEEL_DARK = (112, 124, 140, 255)


def rect(draw, x1, y1, x2, y2, fill=None, outline=None):
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def build_rak_piring():
    """76x48 crisp 2-tier wall dish rack with stacked ceramic plates, bowls & mugs."""
    W, H = 76, 48
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer wooden cabinet frame (2px crisp outline)
    rect(d, 2, 2, W - 3, H - 3, fill=WOOD_DARK, outline=OUT)
    rect(d, 3, 3, W - 4, H - 4, outline=OUT)
    rect(d, 4, 4, W - 5, H - 5, fill=WOOD_MID)
    # Inner recessed shadow back panel
    rect(d, 7, 7, W - 8, H - 8, fill=(78, 52, 36, 255), outline=OUT)
    # Top cornice highlight
    rect(d, 4, 4, W - 5, 5, fill=WOOD_HI)

    # Middle wooden shelf dividing top & bottom tier
    rect(d, 6, 24, W - 7, 29, fill=WOOD_LIGHT, outline=OUT)
    rect(d, 7, 25, W - 8, 25, fill=WOOD_HI)
    rect(d, 7, 28, W - 8, 28, fill=WOOD_DARK)

    # TOP TIER: 7 upright gleaming white/pastel ceramic plates in slotted rack
    plate_xs = [11, 19, 27, 35, 43, 51, 59]
    for i, px in enumerate(plate_xs):
        col = WHITE if i % 2 == 0 else (232, 246, 252, 255)
        rect(d, px, 9, px + 5, 23, fill=col, outline=OUT)
        rect(d, px + 1, 10, px + 2, 22, fill=WHITE)
        rect(d, px + 4, 10, px + 4, 22, fill=PLATE_SH)
    # Horizontal wire rail holding plates
    rect(d, 8, 17, W - 9, 18, fill=STEEL, outline=None)

    # BOTTOM TIER: Left = 2 stacked bowls, Center = 2 ceramic mugs, Right = small plate stack
    # Stacked bowls (mint & cream)
    rect(d, 10, 34, 24, 39, fill=MINT, outline=OUT)
    rect(d, 11, 35, 23, 36, fill=(182, 232, 198, 255))
    rect(d, 12, 30, 22, 34, fill=CREAM, outline=OUT)
    rect(d, 13, 31, 21, 32, fill=WHITE)

    # Ceramic mugs (coral & sky blue)
    for mx, mcol in [(29, CORAL), (40, TEAL)]:
        rect(d, mx, 32, mx + 7, 39, fill=mcol, outline=OUT)
        rect(d, mx + 1, 33, mx + 2, 38, fill=WHITE)
        rect(d, mx + 7, 34, mx + 9, 37, fill=mcol, outline=OUT)

    # Stacked flat plates (right)
    for py, pcol in [(37, WHITE), (34, PLATE_SH), (31, WHITE)]:
        rect(d, 52, py, 66, py + 3, fill=pcol, outline=OUT)
        rect(d, 54, py + 1, 64, py + 1, fill=WHITE)

    # Bottom wooden lip
    rect(d, 4, H - 7, W - 5, H - 5, fill=WOOD_LIGHT)
    return im


def build_rak_bumbu():
    """76x48 matching wall spice rack + hanging cooking utensils (above sink)."""
    W, H = 76, 48
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Wooden frame matching rak_piring
    rect(d, 2, 2, W - 3, H - 3, fill=WOOD_DARK, outline=OUT)
    rect(d, 3, 3, W - 4, H - 4, outline=OUT)
    rect(d, 4, 4, W - 5, H - 5, fill=WOOD_MID)
    rect(d, 7, 7, W - 8, H - 8, fill=(84, 58, 40, 255), outline=OUT)
    rect(d, 4, 4, W - 5, 5, fill=WOOD_HI)

    # Top shelf for spice jars & bottles
    rect(d, 6, 23, W - 7, 27, fill=WOOD_LIGHT, outline=OUT)
    rect(d, 7, 24, W - 8, 24, fill=WOOD_HI)

    # 5 colorful spice & sauce jars on top shelf
    jars = [
        (10, 12, 18, 23, (160, 74, 42, 255), GOLD),      # Kecap / saus
        (20, 14, 28, 23, (238, 198, 76, 255), CORAL),    # Minyak / kunyit
        (30, 15, 38, 23, WHITE, MINT),                   # Garam
        (40, 15, 48, 23, (232, 118, 92, 255), CREAM),    # Cabai bubuk
        (50, 13, 58, 23, MINT, WOOD_LIGHT),              # Teh celup
        (60, 14, 66, 23, TEAL, WHITE),                   # Gula
    ]
    for x1, y1, x2, y2, body, lid in jars:
        rect(d, x1, y1, x2, y2, fill=body, outline=OUT)
        rect(d, x1 + 1, y1 - 2, x2 - 1, y1 + 1, fill=lid, outline=OUT)
        rect(d, x1 + 2, y1 + 3, x1 + 3, y2 - 2, fill=WHITE)

    # Lower metal utensil rail + hanging spatula, ladle & kitchen towel
    rect(d, 9, 29, W - 10, 31, fill=STEEL, outline=OUT)
    # Spatula
    rect(d, 15, 30, 17, 36, fill=STEEL_DARK, outline=OUT)
    rect(d, 13, 35, 19, 40, fill=STEEL, outline=OUT)
    # Ladle
    rect(d, 27, 30, 29, 36, fill=STEEL_DARK, outline=OUT)
    rect(d, 25, 36, 31, 40, fill=STEEL, outline=OUT)
    # Clean glasses on right
    for gx in [41, 51, 60]:
        rect(d, gx, 32, gx + 6, 40, fill=SKY_GLASS, outline=OUT)
        rect(d, gx + 1, 33, gx + 2, 39, fill=WHITE)

    return im


def build_meja_makan_panjang():
    """160x64 (5x2 tiles) orthogonal long family dining table with runner & Indonesian meal."""
    W, H = 160, 64
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Soft shadow under table
    rect(d, 8, 56, W - 9, H - 1, fill=SHAD)

    # 4 sturdy wooden table legs (bottom apron & front/back legs)
    # Back legs peeking slightly
    for lx in [10, W - 20]:
        rect(d, lx, 44, lx + 10, 60, fill=WOOD_DARK, outline=OUT)
        rect(d, lx + 2, 46, lx + 5, 58, fill=WOOD_MID)

    # Front table apron (depth lip)
    rect(d, 6, 42, W - 7, 50, fill=WOOD_DARK, outline=OUT)
    rect(d, 8, 43, W - 9, 47, fill=WOOD_MID)

    # Tabletop surface (clean orthogonal rectangle)
    rect(d, 4, 4, W - 5, 44, fill=WOOD_LIGHT, outline=OUT)
    rect(d, 5, 5, W - 6, 43, outline=OUT)
    rect(d, 6, 6, W - 7, 42, fill=WOOD_LIGHT)
    # Wood plank grain & subtle bevel
    rect(d, 6, 6, W - 7, 8, fill=WOOD_HI)
    for py in [16, 26, 36]:
        d.line([(7, py), (W - 8, py)], fill=WOOD_MID, width=1)
    rect(d, 6, 40, W - 7, 42, fill=WOOD_MID)

    # Cream-floral horizontal table runner across center + hanging front tab
    rect(d, 26, 12, W - 27, 36, fill=CREAM, outline=CREAM_LINE)
    rect(d, 28, 14, W - 29, 34, fill=(252, 247, 234, 255))
    # Subtle embroidered pastel motif along runner edges
    for rx in range(32, W - 32, 10):
        d.point((rx, 15), fill=MINT_DARK)
        d.point((rx + 1, 15), fill=CORAL)
        d.point((rx, 33), fill=MINT_DARK)
        d.point((rx + 1, 33), fill=CORAL)
    # Draping runner overhang on front edge
    rect(d, 58, 42, 102, 52, fill=CREAM, outline=OUT)
    rect(d, 60, 43, 100, 50, fill=(250, 243, 226, 255))
    rect(d, 64, 48, 96, 49, fill=MINT)

    # Center homestyle Indonesian dishes on the runner!
    # 1. Center warm serving bowl / nasi & lauk
    d.ellipse([66, 15, 94, 33], fill=CREAM_SH, outline=OUT)
    d.ellipse([69, 17, 91, 30], fill=WHITE, outline=PLATE_SH)
    # Golden fried chicken / lauk + fresh green lalapan garnish inside
    d.ellipse([72, 19, 82, 27], fill=(214, 134, 58, 255), outline=WOOD_DARK)
    d.ellipse([80, 20, 89, 28], fill=(198, 114, 48, 255), outline=WOOD_DARK)
    d.ellipse([75, 23, 81, 28], fill=MINT_DARK)

    # 2. Left side: Teapot + 2 tea glasses
    d.ellipse([36, 16, 52, 30], fill=TEAL, outline=OUT)
    rect(d, 41, 13, 47, 17, fill=WHITE, outline=OUT)
    rect(d, 51, 19, 55, 25, fill=TEAL, outline=OUT)  # spout/handle
    for gx, gy in [(55, 16), (55, 26)]:
        rect(d, gx, gy, gx + 6, gy + 7, fill=SKY_GLASS, outline=OUT)
        rect(d, gx + 1, gy + 3, gx + 5, gy + 6, fill=(210, 146, 74, 255))  # warm tea

    # 3. Right side: Fruit bowl (pisang & jeruk) + side sambal/plate
    d.ellipse([104, 16, 124, 32], fill=WOOD_DARK, outline=OUT)
    d.ellipse([106, 18, 122, 30], fill=WOOD_MID)
    d.ellipse([108, 19, 115, 26], fill=GOLD, outline=OUT)       # jeruk/pisang
    d.ellipse([114, 20, 121, 27], fill=(242, 146, 54, 255), outline=OUT)
    d.ellipse([110, 23, 117, 29], fill=MINT, outline=OUT)

    # 4. Individual dinner plates at the 4 main place settings (subtle & tidy)
    for px, py in [(34, 7), (112, 7), (34, 34), (112, 34)]:
        d.ellipse([px, py, px + 14, py + 8], fill=WHITE, outline=OUT)
        d.ellipse([px + 3, py + 2, px + 11, py + 6], fill=CREAM)

    # 5. End place settings (left & right heads of table)
    for px in [11, W - 25]:
        d.ellipse([px, 19, px + 13, 29], fill=WHITE, outline=OUT)
        d.ellipse([px + 3, 21, px + 10, 27], fill=CREAM)

    return im


def build_kursi_atas():
    """32x42 orthogonal dining chair placed ABOVE table, facing DOWN."""
    W, H = 32, 42
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 5, 36, 26, 41, fill=SHAD)
    # Front legs
    rect(d, 6, 28, 10, 39, fill=WOOD_DARK, outline=OUT)
    rect(d, 21, 28, 25, 39, fill=WOOD_DARK, outline=OUT)
    # Seat
    rect(d, 4, 18, 27, 30, fill=WOOD_LIGHT, outline=OUT)
    rect(d, 6, 20, 25, 28, fill=CREAM, outline=CREAM_LINE)  # cozy seat cushion
    rect(d, 5, 29, 26, 31, fill=WOOD_DARK, outline=OUT)
    # Top backrest (visible behind seat)
    rect(d, 5, 2, 26, 19, fill=WOOD_MID, outline=OUT)
    rect(d, 6, 3, 25, 6, fill=WOOD_HI)
    # 3 vertical slats in backrest
    for sx in [9, 14, 19]:
        rect(d, sx, 7, sx + 2, 17, fill=WOOD_LIGHT, outline=WOOD_DARK)
    # Open air gaps between slats
    for gx in [7, 12, 17, 22]:
        rect(d, gx, 8, gx + 1, 16, fill=(0, 0, 0, 0))
    return im


def build_kursi_bawah():
    """32x42 orthogonal dining chair placed BELOW table, facing UP (clean backrest toward viewer)."""
    W, H = 32, 42
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 5, 36, 26, 41, fill=SHAD)
    # Seat peek slightly at top edge (tucked under table)
    rect(d, 5, 14, 26, 20, fill=CREAM_SH, outline=OUT)
    # Back legs going all the way down
    rect(d, 6, 26, 10, 39, fill=WOOD_DARK, outline=OUT)
    rect(d, 21, 26, 25, 39, fill=WOOD_DARK, outline=OUT)
    # Horizontal stretcher bar between legs
    rect(d, 9, 32, 22, 35, fill=WOOD_MID, outline=OUT)
    # Prominent clean wooden backrest facing viewer
    rect(d, 4, 6, 27, 28, fill=WOOD_MID, outline=OUT)
    rect(d, 5, 7, 26, 11, fill=WOOD_HI)
    rect(d, 6, 24, 25, 27, fill=WOOD_DARK)
    # Slatted backrest details
    for sx in [8, 14, 20]:
        rect(d, sx, 12, sx + 3, 23, fill=WOOD_LIGHT, outline=WOOD_DARK)
    return im


def build_kursi_kiri():
    """32x42 orthogonal dining chair placed at LEFT end of table, facing RIGHT."""
    W, H = 32, 42
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 6, 36, 27, 41, fill=SHAD)
    # Legs (back-left & front-right)
    rect(d, 7, 26, 11, 39, fill=WOOD_DARK, outline=OUT)
    rect(d, 22, 27, 26, 39, fill=WOOD_DARK, outline=OUT)
    rect(d, 10, 32, 23, 35, fill=WOOD_MID, outline=OUT)
    # Seat extending to the RIGHT toward table
    rect(d, 8, 19, 27, 28, fill=WOOD_LIGHT, outline=OUT)
    rect(d, 12, 20, 26, 25, fill=CREAM, outline=CREAM_LINE)
    rect(d, 8, 26, 27, 28, fill=WOOD_DARK)
    # Tall backrest on the LEFT side
    rect(d, 6, 3, 12, 27, fill=WOOD_MID, outline=OUT)
    rect(d, 7, 4, 11, 8, fill=WOOD_HI)
    rect(d, 7, 10, 10, 24, fill=WOOD_LIGHT)
    return im


def build_kursi_kanan():
    """32x42 orthogonal dining chair placed at RIGHT end of table, facing LEFT."""
    return build_kursi_kiri().transpose(Image.FLIP_LEFT_RIGHT)


def build_karpet_makan():
    """224x128 warm pastel woven dining area rug."""
    W, H = 224, 128
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    base = (224, 212, 188, 235)
    trim = (154, 184, 162, 245)
    inner = (238, 228, 208, 240)
    border = (116, 138, 124, 255)

    rect(d, 2, 2, W - 3, H - 3, fill=base, outline=border)
    rect(d, 6, 6, W - 7, H - 7, fill=trim, outline=border)
    rect(d, 12, 12, W - 13, H - 13, fill=inner, outline=border)

    # Subtle woven texture stripes
    for y in range(18, H - 18, 6):
        d.line([(16, y), (W - 17, y)], fill=(228, 216, 194, 235), width=1)
    # Decorative corner diamonds
    for cx, cy in [(20, 20), (W - 21, 20), (20, H - 21), (W - 21, H - 21)]:
        rect(d, cx - 3, cy - 3, cx + 3, cy + 3, fill=trim, outline=border)
    # Subtle fringe ticks on left & right edges
    for fy in range(6, H - 6, 4):
        d.line([(0, fy), (2, fy)], fill=CREAM, width=1)
        d.line([(W - 3, fy), (W - 1, fy)], fill=CREAM, width=1)
    return im


def build_dispenser_galon():
    """32x64 classic Indonesian water dispenser with blue gallon on top."""
    W, H = 32, 64
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 5, 59, 26, 63, fill=SHAD)
    # Dispenser cabinet body
    rect(d, 5, 25, 26, 61, fill=WHITE, outline=OUT)
    rect(d, 6, 26, 25, 60, fill=CREAM)
    rect(d, 7, 27, 11, 59, fill=WHITE)
    # Recessed faucet niche
    rect(d, 8, 30, 23, 41, fill=(210, 220, 232, 255), outline=OUT)
    # Red (hot) & Blue (cold) taps
    rect(d, 10, 32, 14, 35, fill=CORAL, outline=OUT)
    rect(d, 17, 32, 21, 35, fill=SKY_DEEP, outline=OUT)
    # Drip tray
    rect(d, 8, 40, 23, 42, fill=STEEL_DARK, outline=OUT)
    # Lower storage cabinet door
    rect(d, 8, 45, 23, 58, fill=WHITE, outline=STEEL)
    rect(d, 20, 50, 21, 53, fill=STEEL_DARK)

    # Blue water gallon on top
    rect(d, 7, 4, 24, 25, fill=SKY_GLASS, outline=OUT)
    rect(d, 8, 5, 23, 24, fill=SKY_GLASS)
    rect(d, 8, 12, 23, 24, fill=SKY_DEEP)    # water level!
    rect(d, 10, 6, 12, 22, fill=WHITE)       # glossy vertical highlight
    # Gallon ribs
    for ry in [9, 15, 20]:
        d.line([(8, ry), (23, ry)], fill=(66, 134, 192, 255), width=1)
    # Gallon cap/collar at base
    rect(d, 11, 23, 20, 26, fill=TEAL, outline=OUT)
    return im


def build_kabinet_ricecooker():
    """64x56 kitchen side cabinet with pixel rice cooker (Magic Com), kettle & kerupuk jar."""
    W, H = 64, 56
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 4, 51, W - 5, 55, fill=SHAD)
    # Wooden buffet cabinet matching kompor_counter
    rect(d, 2, 18, W - 3, 52, fill=WOOD_MID, outline=OUT)
    rect(d, 3, 19, W - 4, 27, fill=CREAM, outline=OUT)  # clean counter top
    rect(d, 4, 20, W - 5, 22, fill=WHITE)
    # 2 cabinet doors + brass knobs
    rect(d, 5, 30, 30, 49, fill=WOOD_DARK, outline=OUT)
    rect(d, 6, 31, 29, 48, fill=WOOD_MID)
    rect(d, 26, 38, 28, 40, fill=GOLD)
    rect(d, 33, 30, 58, 49, fill=WOOD_DARK, outline=OUT)
    rect(d, 34, 31, 57, 48, fill=WOOD_MID)
    rect(d, 35, 38, 37, 40, fill=GOLD)

    # Left: Rice cooker (Magic Com)
    rect(d, 8, 7, 28, 22, fill=WHITE, outline=OUT)
    rect(d, 9, 11, 27, 21, fill=CREAM)
    rect(d, 10, 6, 26, 11, fill=CORAL, outline=OUT)  # pastel lid
    rect(d, 15, 4, 21, 7, fill=WHITE, outline=OUT)   # lid handle
    rect(d, 15, 15, 21, 18, fill=MINT, outline=OUT)  # cook indicator LED

    # Center: Electric Kettle
    rect(d, 32, 9, 44, 22, fill=STEEL, outline=OUT)
    rect(d, 34, 10, 37, 21, fill=WHITE)
    rect(d, 43, 11, 46, 18, fill=STEEL_DARK, outline=OUT)  # handle

    # Right: Classic Indonesian Kerupuk Jar!
    rect(d, 49, 8, 59, 22, fill=SKY_GLASS, outline=OUT)
    rect(d, 50, 12, 58, 21, fill=CREAM)  # kerupuk inside
    rect(d, 52, 14, 56, 19, fill=GOLD)
    rect(d, 49, 6, 59, 9, fill=CORAL, outline=OUT)   # red jar lid
    return im


def build_tempat_sampah():
    """28x36 lidded kitchen pedal bin."""
    W, H = 28, 36
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 5, 31, 22, 35, fill=SHAD)
    rect(d, 5, 10, 22, 32, fill=STEEL, outline=OUT)
    rect(d, 7, 11, 11, 31, fill=WHITE)
    rect(d, 18, 11, 21, 31, fill=STEEL_DARK)
    # Domed lid
    rect(d, 4, 5, 23, 11, fill=MINT_DARK, outline=OUT)
    rect(d, 6, 6, 21, 8, fill=MINT)
    # Foot pedal
    rect(d, 11, 30, 16, 33, fill=OUT)
    return im


def build_keset_dapur():
    """64x24 cozy kitchen floor mat in front of sink."""
    W, H = 64, 24
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 2, 2, W - 3, H - 3, fill=MINT_DARK, outline=OUT)
    rect(d, 4, 4, W - 5, H - 5, fill=MINT)
    rect(d, 8, 7, W - 9, H - 8, fill=CREAM, outline=MINT_DARK)
    for x in range(12, W - 12, 8):
        d.line([(x, 8), (x, H - 9)], fill=MINT, width=1)
    return im


def build_tanaman_dapur():
    """32x44 terracotta potted kitchen plant."""
    W, H = 32, 44
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    rect(d, 7, 38, 24, 42, fill=SHAD)
    # Terracotta pot
    rect(d, 8, 25, 23, 40, fill=(192, 104, 68, 255), outline=OUT)
    rect(d, 6, 22, 25, 27, fill=(214, 124, 84, 255), outline=OUT)
    rect(d, 9, 28, 12, 39, fill=(226, 146, 104, 255))
    # Lush green leaves
    for lx1, ly1, lx2, ly2, col in [
        (4, 10, 16, 22, (74, 142, 86, 255)),
        (15, 10, 27, 22, (74, 142, 86, 255)),
        (8, 4, 23, 18, (108, 182, 114, 255)),
        (11, 7, 20, 15, (146, 212, 140, 255)),
    ]:
        d.ellipse([lx1, ly1, lx2, ly2], fill=col, outline=OUT)
    return im


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated = []

    rak_piring = build_rak_piring()
    for name in ['furn_rak_piring.png', 'furn_rak_piring_dinding_v6.png', 'furn_rak_piring_v4.png']:
        rak_piring.save(OUT_DIR / name)
    generated.append(('rak_piring', rak_piring))

    items = [
        ('furn_rak_bumbu_dapur.png', build_rak_bumbu()),
        ('furn_meja_makan_panjang.png', build_meja_makan_panjang()),
        ('furn_kursi_makan_atas.png', build_kursi_atas()),
        ('furn_kursi_makan_bawah.png', build_kursi_bawah()),
        ('furn_kursi_makan_kiri_ortho.png', build_kursi_kiri()),
        ('furn_kursi_makan_kanan_ortho.png', build_kursi_kanan()),
        ('furn_karpet_makan.png', build_karpet_makan()),
        ('furn_dispenser_galon.png', build_dispenser_galon()),
        ('furn_kabinet_ricecooker.png', build_kabinet_ricecooker()),
        ('furn_tempat_sampah.png', build_tempat_sampah()),
        ('furn_keset_dapur.png', build_keset_dapur()),
        ('furn_tanaman_dapur.png', build_tanaman_dapur()),
    ]
    for fname, im in items:
        im.save(OUT_DIR / fname)
        generated.append((fname.replace('furn_', '').replace('.png', ''), im))

    # Build 2x magnified QA preview sheet
    W, H = 1040, 560
    sheet = Image.new('RGBA', (W, H), (36, 46, 62, 255))
    draw = ImageDraw.Draw(sheet)
    x, y, row_h = 16, 16, 0
    for lbl, im in generated:
        sc = 2 if im.width <= 160 else 1
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        bw = max(big.width + 24, 120)
        if x + bw > W - 16:
            x = 16
            y += row_h + 32
            row_h = 0
        draw.rectangle([x, y, x + big.width + 8, y + big.height + 8], fill=(152, 168, 160, 255), outline=(220, 230, 240, 255))
        sheet.alpha_composite(big, (x + 4, y + 4))
        draw.text((x, y + big.height + 12), f'{lbl} ({im.width}x{im.height})', fill=(242, 246, 252, 255))
        x += bw
        row_h = max(row_h, big.height + 24)
    sheet.save(SCRATCH_QA)
    print(f'Generated {len(generated)} crisp kitchen sprites -> QA: {SCRATCH_QA}')


if __name__ == '__main__':
    main()
