"""
generate_kampus_terrain.py — Procedural Citampi x Stardew Pixel-Art Terrain Plate
for Distrik Kampus — UNIVERSITAS BAROX (`distrik_kampus`, 96x64 tiles = 3072x2048 px).

Features:
  1. Lush Stardew-style multi-tone campus lawns with organic blade/clover pixel dithering.
  2. Unique Academic Walkways ("Trotoar Unik"):
     - Grand Central Boulevard: warm terracotta + cream sandstone chevron/herringbone pavers
       framed by granite curbs.
     - North Academic Plaza: diamond-inlaid warm sandstone & granite academic tiles with
       a grand circular mosaic compass medallion around the central Tugu Universitas Barox.
     - Riverside Promenade ("Trotoar Berbatu"): textured natural grey-and-sandstone cobble/flagstone
       directly lining BOTH banks of the horizontal rocky river, paired with warm wooden
       timber garden deck pockets!
  3. Horizontal Rocky Campus River ("Sungai Berbatu"):
     - Gently undulating natural shoreline (zero stiff straight lines!)
     - Layered ashlar stone embankment + rounded mossy river cobbles along both banks
     - Crystal aqua-teal-blue depth gradient with visible submerged river pebbles in shallows
     - Subtle horizontal pixel current streaks & shoreline foam flecks
     - Stone culvert arches at West (x=2) and East (x=94) perimeter walls
  4. Expansive, Attractive Campus Parking Lots (West Car Lot & East Motorcycle Lot):
     - Smooth charcoal campus asphalt with crisp white painted car & motorcycle stalls,
       yellow entry markings, zebra crosswalks, and raised stone-curbed landscaped green
       median islands!
  5. South Main Access Avenue with zebra crosswalk in front of the "UNIVERSITAS BAROX" gate
     and a dedicated Bus Lay-by for Halte Bus Universitas Barox.
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw

T = 32
W_TILES = 96
H_TILES = 72
W = W_TILES * T  # 3072
H = H_TILES * T  # 2304

OUT_PATH = 'game/assets/terrain/terrain_plate_kampus_v20.png'


def make_noise_grid(w, h, seed=42):
    rng = np.random.default_rng(seed)
    return rng.random((h, w), dtype=np.float32)


def draw_stardew_grass(arr, noise):
    """Rich multi-tone sunlit campus lawn with 2px pixel-art blade/clover texture."""
    # Coarse 2x2 pixel-art grid so it feels authentically 16-bit crisp at 2.0x zoom
    h2, w2 = H // 2, W // 2
    yy, xx = np.mgrid[0:h2, 0:w2]
    # Gentle organic sunlight patches
    patch = (
        np.sin(xx * 0.025 + np.cos(yy * 0.022) * 1.4) * 0.5 +
        np.cos(yy * 0.031 - xx * 0.017) * 0.5
    )
    n2 = noise[::2, ::2]
    val = patch * 0.35 + n2 * 0.65

    # Palette (Stardew x Citampi bright sunlit campus green)
    # deep: (82, 134, 62), mid: (98, 154, 72), light: (116, 172, 84), bright: (132, 184, 94)
    r = np.full((h2, w2), 98, dtype=np.uint8)
    g = np.full((h2, w2), 154, dtype=np.uint8)
    b = np.full((h2, w2), 72, dtype=np.uint8)

    m_deep = val < 0.28
    m_light = (val >= 0.58) & (val < 0.80)
    m_bright = val >= 0.80

    r[m_deep], g[m_deep], b[m_deep] = 84, 136, 63
    r[m_light], g[m_light], b[m_light] = 114, 169, 82
    r[m_bright], g[m_bright], b[m_bright] = 128, 180, 92

    # Tiny scattered pixel grass tufts & clover blossoms (deterministic)
    tuft = (n2 > 0.968) & ((xx + yy * 3) % 5 == 0)
    r[tuft], g[tuft], b[tuft] = 74, 122, 54
    clover = (n2 > 0.992) & ((xx * 7 + yy * 11) % 13 == 0)
    r[clover], g[clover], b[clover] = 242, 240, 212

    # Upscale 2x with nearest-neighbor for crisp 16-bit texels
    arr[:, :, 0] = np.repeat(np.repeat(r, 2, axis=0), 2, axis=1)
    arr[:, :, 1] = np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)
    arr[:, :, 2] = np.repeat(np.repeat(b, 2, axis=0), 2, axis=1)
    arr[:, :, 3] = 255


def fill_pixel_rect(arr, x0, y0, x1, y1, color):
    x0 = max(0, int(round(x0)))
    y0 = max(0, int(round(y0)))
    x1 = min(W, int(round(x1)))
    y1 = min(H, int(round(y1)))
    if x1 <= x0 or y1 <= y0:
        return
    arr[y0:y1, x0:x1, :3] = color


def draw_asphalt_rect(arr, noise, tx0, ty0, tx1, ty1, curb=True):
    """Crisp dark urban charcoal asphalt with subtle 2px pixel grain & optional stone curb."""
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    sub_n = noise[y0:y1:2, x0:x1:2]
    h2, w2 = sub_n.shape
    base = np.full((h2, w2, 3), [56, 61, 70], dtype=np.uint8)
    base[sub_n < 0.22] = [49, 54, 63]
    base[sub_n > 0.78] = [65, 70, 80]
    base[sub_n > 0.96] = [74, 79, 89]
    up = np.repeat(np.repeat(base, 2, axis=0), 2, axis=1)[:y1 - y0, :x1 - x0]
    arr[y0:y1, x0:x1, :3] = up

    if curb:
        # Crisp grey stone curb framing the asphalt edges
        arr[y0:y0 + 4, x0:x1, :3] = [176, 174, 168]
        arr[y0 + 4:y0 + 6, x0:x1, :3] = [118, 118, 116]
        arr[y1 - 4:y1, x0:x1, :3] = [176, 174, 168]
        arr[y1 - 6:y1 - 4, x0:x1, :3] = [118, 118, 116]


def draw_unique_academic_plaza(arr, noise, tx0, ty0, tx1, ty1):
    """
    Unique Academic Plaza Sandstone & Granite Diamond-Inlaid Pavers!
    Distinctly upscale university architecture (warm cream sandstone tiles framed by
    subtle terracotta-beige accent bands and pixel-grout mortar lines).
    """
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    n = noise[y0:y1, x0:x1]

    # 32x32 tile grid with 16x16 sub-stone coursing & diamond accent every 64px
    gx = xx % 32
    gy = yy % 32
    tx = (xx // 32)
    ty = (yy // 32)

    # Warm cream-sandstone alternating subtle tones
    checker = ((tx + ty) % 2) == 0
    r = np.where(checker, 224, 214).astype(np.int16)
    g = np.where(checker, 212, 200).astype(np.int16)
    b = np.where(checker, 188, 176).astype(np.int16)

    # Subtle 2px weathered stone grain
    grain = ((n[::2, ::2] - 0.5) * 14).astype(np.int16)
    grain_up = np.repeat(np.repeat(grain, 2, axis=0), 2, axis=1)[:y1 - y0, :x1 - x0]
    r = np.clip(r + grain_up, 0, 255)
    g = np.clip(g + grain_up, 0, 255)
    b = np.clip(b + grain_up, 0, 255)

    # Crisp dark-beige mortar joints (32px major + staggered 16px running bond)
    major_joint = (gx < 2) | (gy < 2)
    half_x = ((xx + (ty % 2) * 16) % 32) < 2
    sub_joint = (gy == 16) | (gy == 17) | half_x

    # Highlight bevel right next to mortar joints
    bevel = ((gx == 2) | (gy == 2)) & (~major_joint)
    r[bevel] = np.clip(r[bevel] + 12, 0, 255)
    g[bevel] = np.clip(g[bevel] + 11, 0, 255)
    b[bevel] = np.clip(b[bevel] + 10, 0, 255)

    # Small terracotta diamond accent inlay at every 2x2 tile intersection
    dx = np.minimum(xx % 64, 64 - (xx % 64))
    dy = np.minimum(yy % 64, 64 - (yy % 64))
    diamond = (dx + dy) <= 6
    diamond_edge = ((dx + dy) == 7) | ((dx + dy) == 8)

    r[sub_joint], g[sub_joint], b[sub_joint] = 178, 166, 146
    r[major_joint], g[major_joint], b[major_joint] = 158, 146, 128
    r[diamond_edge], g[diamond_edge], b[diamond_edge] = 148, 122, 102
    r[diamond], g[diamond], b[diamond] = 192, 122, 88

    arr[y0:y1, x0:x1, 0] = r.astype(np.uint8)
    arr[y0:y1, x0:x1, 1] = g.astype(np.uint8)
    arr[y0:y1, x0:x1, 2] = b.astype(np.uint8)


def draw_herringbone_boulevard(arr, noise, tx0, ty0, tx1, ty1):
    """
    Unique Grand Boulevard Herringbone / Terracotta-Brick Walkway!
    Warm terracotta & cream sandstone interlocking brick pattern with wide granite border curbs.
    """
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    n = noise[y0:y1, x0:x1]

    # Outer 18px granite curb + warm brick accent trim on left/right edges
    dist_l = xx - x0
    dist_r = (x1 - 1) - xx
    edge_d = np.minimum(dist_l, dist_r)

    # Interlocking herringbone brick coordinates (16px x 8px bricks)
    bx = (xx - x0) // 2
    by = (yy - y0) // 2
    diag = (bx + by) // 8
    in_h = (diag % 2) == 0
    # Brick border mask
    lx = (bx % 8)
    ly = (by % 8)
    mortar = np.where(in_h, (ly == 0) | ((bx + (by // 8) * 4) % 16 == 0), (lx == 0) | ((by + (bx // 8) * 4) % 16 == 0))

    # Terracotta & warm sandstone alternating herringbone tones
    tone = ((bx // 8 + by // 8) % 3)
    r = np.where(tone == 0, 212, np.where(tone == 1, 224, 198)).astype(np.int16)
    g = np.where(tone == 0, 168, np.where(tone == 1, 196, 134)).astype(np.int16)
    b = np.where(tone == 0, 132, np.where(tone == 1, 164, 102)).astype(np.int16)

    # Subtle noise grain
    gn = ((n - 0.5) * 14).astype(np.int16)
    r = np.clip(r + gn, 0, 255)
    g = np.clip(g + gn, 0, 255)
    b = np.clip(b + gn, 0, 255)

    r[mortar], g[mortar], b[mortar] = 148, 126, 108

    # Terracotta accent stripe 14..24px from edge
    stripe = (edge_d >= 12) & (edge_d < 22)
    r[stripe], g[stripe], b[stripe] = 186, 112, 80
    stripe_line = (edge_d == 12) | (edge_d == 22)
    r[stripe_line], g[stripe_line], b[stripe_line] = 126, 98, 82

    # Crisp cut-granite curb 0..12px from edge (segmented every 32px)
    curb = edge_d < 12
    curb_joint = curb & ((yy % 32) < 2)
    r[curb], g[curb], b[curb] = 196, 192, 182
    r[curb_joint], g[curb_joint], b[curb_joint] = 132, 128, 120
    curb_outer = edge_d < 2
    r[curb_outer], g[curb_outer], b[curb_outer] = 110, 106, 98

    arr[y0:y1, x0:x1, 0] = r.astype(np.uint8)
    arr[y0:y1, x0:x1, 1] = g.astype(np.uint8)
    arr[y0:y1, x0:x1, 2] = b.astype(np.uint8)


def draw_stone_promenade(arr, noise, tx0, ty0, tx1, ty1):
    """
    Unique Rocky-Riverside Cobblestone / Flagstone Promenade ("Trotoar Berbatu")!
    Organic staggered multi-tone natural river-stone & slate flagstones with mossy mortar joints.
    """
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    n = noise[y0:y1, x0:x1]

    # Irregular flagstone coursing (rows of height 14px & 18px alternating)
    row_id = yy // 16
    row_y = yy % 16
    stagger = ((row_id * 17) % 28)
    # Varying stone widths per row
    col_w = np.where((row_id % 2) == 0, 24, 20)
    col_id = (xx + stagger) // col_w
    col_x = (xx + stagger) % col_w

    # Deterministic per-stone color hash (warm river-slate grey, sandstone beige, cool blue-grey, warm tan)
    stone_hash = ((row_id * 73 + col_id * 137) % 7)
    pal_r = np.array([178, 192, 166, 186, 174, 198, 162], dtype=np.int16)
    pal_g = np.array([174, 184, 166, 178, 170, 188, 160], dtype=np.int16)
    pal_b = np.array([164, 168, 160, 162, 158, 170, 154], dtype=np.int16)

    r = pal_r[stone_hash].copy()
    g = pal_g[stone_hash].copy()
    b = pal_b[stone_hash].copy()

    # Crisp 2px pixel stone grain
    gn = ((n[::2, ::2] - 0.5) * 18).astype(np.int16)
    gn_up = np.repeat(np.repeat(gn, 2, axis=0), 2, axis=1)[:y1 - y0, :x1 - x0]
    r = np.clip(r + gn_up, 0, 255)
    g = np.clip(g + gn_up, 0, 255)
    b = np.clip(b + gn_up, 0, 255)

    # Rounded stone corner chamfer + dark mossy mortar joints
    is_mortar = (row_y < 2) | (col_x < 2) | ((row_y == 2) & (col_x == 2)) | ((row_y == 15) & (col_x == 2))
    is_hi = ((row_y == 2) | (col_x == 2)) & (~is_mortar)
    is_sh = ((row_y == 15) | (col_x == (col_w - 1))) & (~is_mortar)

    r[is_hi] = np.clip(r[is_hi] + 18, 0, 255)
    g[is_hi] = np.clip(g[is_hi] + 18, 0, 255)
    b[is_hi] = np.clip(b[is_hi] + 16, 0, 255)

    r[is_sh] = np.clip(r[is_sh] - 18, 0, 255)
    g[is_sh] = np.clip(g[is_sh] - 18, 0, 255)
    b[is_sh] = np.clip(b[is_sh] - 16, 0, 255)

    # Hints of cozy moss in some flagstone mortar joints
    moss = is_mortar & (n > 0.72)
    r[is_mortar], g[is_mortar], b[is_mortar] = 112, 108, 100
    r[moss], g[moss], b[moss] = 92, 126, 74

    # Clean stone curb borders top & bottom
    top_curb = (yy - y0) < 6
    bot_curb = (y1 - 1 - yy) < 6
    r[top_curb], g[top_curb], b[top_curb] = 152, 148, 140
    r[bot_curb], g[bot_curb], b[bot_curb] = 152, 148, 140

    arr[y0:y1, x0:x1, 0] = r.astype(np.uint8)
    arr[y0:y1, x0:x1, 1] = g.astype(np.uint8)
    arr[y0:y1, x0:x1, 2] = b.astype(np.uint8)


def draw_wooden_garden_deck(arr, noise, tx0, ty0, tx1, ty1):
    """Warm timber boardwalk/garden terrace pad ("Taman Kayu") with plank lines & nails."""
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    n = noise[y0:y1, x0:x1]

    plank_id = (yy - y0) // 8
    plank_y = (yy - y0) % 8
    stagger = (plank_id % 2) * 32
    end_joint = ((xx - x0 + stagger) % 64) < 2

    tone = (plank_id * 5 + ((xx - x0 + stagger) // 64) * 3) % 3
    r = np.where(tone == 0, 178, np.where(tone == 1, 166, 186)).astype(np.int16)
    g = np.where(tone == 0, 128, np.where(tone == 1, 118, 136)).astype(np.int16)
    b = np.where(tone == 0, 82, np.where(tone == 1, 74, 88)).astype(np.int16)

    gn = ((n - 0.5) * 12).astype(np.int16)
    r = np.clip(r + gn, 0, 255)
    g = np.clip(g + gn, 0, 255)
    b = np.clip(b + gn, 0, 255)

    seam = (plank_y == 0) | end_joint
    hi = (plank_y == 1) & (~seam)
    r[hi] = np.clip(r[hi] + 16, 0, 255)
    g[hi] = np.clip(g[hi] + 14, 0, 255)
    b[hi] = np.clip(b[hi] + 10, 0, 255)
    r[seam], g[seam], b[seam] = 114, 78, 48

    # Darker timber trim frame around outer 5px
    frame = ((xx - x0) < 5) | ((x1 - 1 - xx) < 5) | ((yy - y0) < 5) | ((y1 - 1 - yy) < 5)
    outer = ((xx - x0) < 2) | ((x1 - 1 - xx) < 2) | ((yy - y0) < 2) | ((y1 - 1 - yy) < 2)
    r[frame], g[frame], b[frame] = 138, 96, 58
    r[outer], g[outer], b[outer] = 88, 60, 36

    arr[y0:y1, x0:x1, 0] = r.astype(np.uint8)
    arr[y0:y1, x0:x1, 1] = g.astype(np.uint8)
    arr[y0:y1, x0:x1, 2] = b.astype(np.uint8)


def draw_rocky_horizontal_river(arr, noise):
    """
    Horizontal Rocky Campus River ("Sungai Berbatu Universitas Barox"):
    Flows west-to-east across y = 36.8 .. 41.4 tiles with organic curving rocky banks,
    stone masonry retaining wall, submerged shallow cobbles, crystal aqua-blue depth
    gradients, subtle foam flecks & horizontal current highlights!
    """
    y_min = int(35.3 * T)
    y_max = int(42.8 * T)
    yy, xx = np.mgrid[y_min:y_max, 0:W]

    # Gentle organic meandering offset (±9px, tapering cleanly near the 3 bridges at x=20.5, 48.0, 75.5)
    xf = xx / float(T)
    bridge_damp = np.ones_like(xf, dtype=np.float32)
    for bx in (20.5, 48.0, 75.5):
        bridge_damp *= (1.0 - 0.80 * np.exp(-((xf - bx) / 3.4) ** 2))

    wiggle_top = (np.sin(xf * 0.24) * 7.5 + np.cos(xf * 0.58) * 3.5) * bridge_damp
    wiggle_bot = (np.sin(xf * 0.22 + 0.9) * 7.5 + np.cos(xf * 0.51 - 0.4) * 3.5) * bridge_damp

    top_bank = 36.8 * T + wiggle_top
    bot_bank = 41.4 * T + wiggle_bot

    # Distance inside river (>0 means inside water)
    d_top = yy - top_bank
    d_bot = bot_bank - yy
    d_edge = np.minimum(d_top, d_bot)

    n = noise[y_min:y_max, :]
    r = arr[y_min:y_max, :, 0].astype(np.int16)
    g = arr[y_min:y_max, :, 1].astype(np.int16)
    b = arr[y_min:y_max, :, 2].astype(np.int16)

    # 1. Outer Stone Coping & Rocky Embankment Rim (-16px .. 0px on top, -14px .. 0px on bottom)
    # Built from chunky rounded river stones & dressed stone blocks!
    stone_block_id = (xx // 18) + (yy // 12) * 53
    st_var = (stone_block_id % 5)
    sr = np.array([152, 166, 138, 158, 144], dtype=np.int16)[st_var]
    sg = np.array([148, 160, 138, 150, 142], dtype=np.int16)[st_var]
    sb = np.array([140, 148, 134, 138, 136], dtype=np.int16)[st_var]
    st_joint = ((xx % 18) < 2) | ((yy % 12) < 2)

    # North masonry embankment face (shows stone wall drop down into the water!)
    north_coping = (d_top >= -14) & (d_top < -4)
    north_wall = (d_top >= -4) & (d_top < 12)
    south_coping = (d_bot >= -14) & (d_bot < 2)

    # Apply north stone coping
    r[north_coping] = sr[north_coping] + 18
    g[north_coping] = sg[north_coping] + 18
    b[north_coping] = sb[north_coping] + 14
    nc_j = north_coping & st_joint
    r[nc_j], g[nc_j], b[nc_j] = 102, 98, 92

    # Apply north vertical rocky wall face dropping into water (darker shaded stone masonry + moss)
    r[north_wall] = sr[north_wall] - 26
    g[north_wall] = sg[north_wall] - 22
    b[north_wall] = sb[north_wall] - 20
    nw_j = north_wall & st_joint
    r[nw_j], g[nw_j], b[nw_j] = 74, 72, 68
    nw_moss = north_wall & (d_top > 4) & (n > 0.62)
    r[nw_moss], g[nw_moss], b[nw_moss] = 76, 114, 70

    # Apply south rocky stone rim
    r[south_coping] = sr[south_coping] + 12
    g[south_coping] = sg[south_coping] + 12
    b[south_coping] = sb[south_coping] + 8
    sc_j = south_coping & st_joint
    r[sc_j], g[sc_j], b[sc_j] = 98, 96, 90

    # 2. River Water Surface (d_top >= 12 and d_bot >= 2)
    in_water = (d_top >= 12) & (d_bot >= 2)
    # Depth gradient from rocky shallows (aqua-emerald) to clear sky-blue mid-channel!
    depth_t = np.clip(np.minimum(d_top - 12, d_bot - 2) / 36.0, 0.0, 1.0)
    # Gentle horizontal wave bands
    wave = np.sin(xx * 0.055 + np.sin(yy * 0.14) * 1.6) * 0.5 + 0.5

    wr = (74 * (1 - depth_t) + 42 * depth_t + wave * 10).astype(np.int16)
    wg = (168 * (1 - depth_t) + 132 * depth_t + wave * 14).astype(np.int16)
    wb = (192 * (1 - depth_t) + 186 * depth_t + wave * 14).astype(np.int16)

    # Visible submerged smooth river pebbles along the shallow rocky edges (depth_t < 0.42)!
    pebble_x = (xx + (yy // 8) * 7) % 14
    pebble_y = yy % 10
    is_pebble = in_water & (depth_t < 0.45) & ((pebble_x - 6) ** 2 + (pebble_y - 5) ** 2 < 11) & (n > 0.35)
    wr[is_pebble] = (wr[is_pebble] * 0.55 + 122 * 0.45).astype(np.int16)
    wg[is_pebble] = (wg[is_pebble] * 0.55 + 148 * 0.45).astype(np.int16)
    wb[is_pebble] = (wb[is_pebble] * 0.55 + 142 * 0.45).astype(np.int16)

    # Soft dark water shadow directly beneath the north stone embankment (0..7px)
    shadow_band = in_water & (d_top >= 12) & (d_top < 19)
    wr[shadow_band] = np.clip(wr[shadow_band] - 22, 0, 255)
    wg[shadow_band] = np.clip(wg[shadow_band] - 24, 0, 255)
    wb[shadow_band] = np.clip(wb[shadow_band] - 20, 0, 255)

    # Crisp shoreline foam sparkles along rocky banks
    foam = in_water & (((d_top >= 12) & (d_top < 15)) | ((d_bot >= 2) & (d_bot < 5))) & (((xx // 4 + yy) % 5) == 0)
    wr[foam], wg[foam], wb[foam] = 224, 248, 255

    # Horizontal pixel-art water flow sheen streaks across the channel
    streak = in_water & (depth_t > 0.28) & ((yy % 11) == 0) & (((xx + yy * 13) % 48) < 12)
    wr[streak], wg[streak], wb[streak] = 132, 206, 232

    r[in_water] = np.clip(wr[in_water], 0, 255)
    g[in_water] = np.clip(wg[in_water], 0, 255)
    b[in_water] = np.clip(wb[in_water], 0, 255)

    arr[y_min:y_max, :, 0] = np.clip(r, 0, 255).astype(np.uint8)
    arr[y_min:y_max, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
    arr[y_min:y_max, :, 2] = np.clip(b, 0, 255).astype(np.uint8)

    # 3. Hand-drawn scattered smooth river rocks & stepping stones nestled along both banks!
    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(2026)
    for rx_tile in np.arange(3.2, 92.8, 1.45):
        # Skip right under the 3 bridges
        if any(abs(rx_tile - bx) < 3.4 for bx in (20.5, 48.0, 75.5)):
            continue
        cx = int(rx_tile * T + rng.integers(-8, 9))
        # North shoreline rocks (hugging stone embankment base)
        if rng.random() < 0.72:
            ny = int(36.8 * T + 12 + rng.integers(-4, 7))
            rw = int(rng.integers(7, 15))
            rh = int(rng.integers(5, 9))
            tone = int(rng.integers(126, 168))
            draw.ellipse([cx - rw, ny - rh, cx + rw, ny + rh], fill=(tone, tone - 2, tone - 6), outline=(74, 72, 68))
            draw.ellipse([cx - rw + 3, ny - rh + 2, cx + rw - 4, ny], fill=(min(255, tone + 28), min(255, tone + 26), min(255, tone + 20)))
            # Tiny white water foam tick under rock
            draw.line([cx - rw + 2, ny + rh + 1, cx + rw - 2, ny + rh + 1], fill=(215, 245, 255), width=2)
        # South shoreline rocks (partially submerged pebbles + mossy cobbles)
        if rng.random() < 0.74:
            sy = int(41.4 * T - 2 + rng.integers(-6, 5))
            rw = int(rng.integers(7, 16))
            rh = int(rng.integers(5, 9))
            tone = int(rng.integers(132, 174))
            draw.ellipse([cx - rw, sy - rh, cx + rw, sy + rh], fill=(tone, tone - 1, tone - 5), outline=(72, 70, 66))
            draw.ellipse([cx - rw + 3, sy - rh + 2, cx + rw - 4, sy], fill=(min(255, tone + 26), min(255, tone + 24), min(255, tone + 18)))
            draw.line([cx - rw + 2, sy - rh - 1, cx + rw - 2, sy - rh - 1], fill=(215, 245, 255), width=2)

    return np.array(img)


def draw_circular_plaza_medallion(img, cx_tile, cy_tile, r_tiles):
    """Draw a majestic inlaid circular academic mosaic medallion around Tugu Universitas Barox."""
    draw = ImageDraw.Draw(img)
    cx, cy = int(cx_tile * T), int(cy_tile * T)
    r_outer = int(r_tiles * T)

    # Outer granite ring
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
                 fill=(182, 174, 158), outline=(120, 114, 102), width=4)
    # Terracotta decorative ring
    r2 = int(r_outer * 0.86)
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2],
                 fill=(196, 128, 92), outline=(138, 92, 68), width=3)
    # Warm cream sandstone inner court
    r3 = int(r_outer * 0.72)
    draw.ellipse([cx - r3, cy - r3, cx + r3, cy + r3],
                 fill=(232, 220, 196), outline=(156, 144, 124), width=3)

    # 8-point subtle academic compass rays inlaid in sandstone
    for i in range(8):
        ang = i * (math.pi / 4.0)
        x_end = cx + int(math.cos(ang) * r3)
        y_end = cy + int(math.sin(ang) * r3)
        draw.line([cx, cy, x_end, y_end], fill=(186, 170, 146), width=3)

    # Inner dark-blue & gold ring surrounding monument base
    r4 = int(r_outer * 0.34)
    draw.ellipse([cx - r4, cy - r4, cx + r4, cy + r4],
                 fill=(66, 92, 128), outline=(218, 178, 86), width=4)
    r5 = int(r_outer * 0.24)
    draw.ellipse([cx - r5, cy - r5, cx + r5, cy + r5],
                 fill=(224, 214, 192), outline=(146, 134, 114), width=2)


def draw_road_and_parking_markings(img):
    """Draw crisp asphalt road markings, zebra crosswalks, and spacious car/motorcycle parking bays."""
    draw = ImageDraw.Draw(img)

    # 1. South Main Access Road (y = 63.2 .. 66.6): yellow dashed centerline + white edge lines
    ry_mid = int(64.9 * T)
    draw.line([0, int(63.45 * T), W, int(63.45 * T)], fill=(235, 236, 232), width=3)
    draw.line([0, int(66.35 * T), W, int(66.35 * T)], fill=(235, 236, 232), width=3)
    for sx in range(12, W - 12, 64):
        if 44 * T <= sx <= 52 * T:
            continue
        draw.rectangle([sx, ry_mid - 3, sx + 34, ry_mid + 3], fill=(242, 200, 74))

    # Zebra crosswalk right in front of UNIVERSITAS BAROX Main Gate (x = 45.0 .. 51.0)
    for zy in range(int(63.55 * T), int(66.25 * T), 14):
        draw.rectangle([int(45.2 * T), zy, int(50.8 * T), zy + 7], fill=(238, 240, 242))

    # Bus stop bay marking at Halte Bus Kampus (x = 16 .. 25)
    draw.rectangle([int(16.2 * T), int(63.3 * T), int(24.8 * T), int(64.35 * T)], outline=(245, 206, 84), width=3)
    for bx in range(int(16.8 * T), int(24.4 * T), 22):
        draw.line([bx, int(63.35 * T), bx + 12, int(64.3 * T)], fill=(245, 206, 84), width=2)

    # 2. WEST CAR PARKING LOT (x = 4.5 .. 41.8, y = 45.8 .. 59.2)
    bay_w = 3.2 * T
    # Top car stalls (y = 46.0 .. 49.0, 8 bays from x=6.0 to x=31.6)
    for i in range(9):
        bx = int(6.0 * T + i * bay_w)
        draw.rectangle([bx - 2, int(46.0 * T), bx + 2, int(49.0 * T)], fill=(234, 236, 238))
    draw.rectangle([int(6.0 * T), int(46.0 * T), int(6.0 * T + 8 * bay_w), int(46.0 * T) + 4], fill=(234, 236, 238))

    # Bottom car stalls (y = 55.8 .. 58.8, 9 bays from x=6.0 to x=34.8)
    for i in range(10):
        bx = int(6.0 * T + i * bay_w)
        draw.rectangle([bx - 2, int(55.8 * T), bx + 2, int(58.8 * T)], fill=(234, 236, 238))
    draw.rectangle([int(6.0 * T), int(58.8 * T) - 4, int(6.0 * T + 9 * bay_w), int(58.8 * T)], fill=(234, 236, 238))

    # Directional arrows in driving lanes
    for ax in (13, 25, 36):
        ay1 = int(50.4 * T)
        draw.line([ax * T - 14, ay1, ax * T + 14, ay1], fill=(210, 214, 220), width=3)
        draw.polygon([(ax * T - 14, ay1), (ax * T - 6, ay1 - 7), (ax * T - 6, ay1 + 7)], fill=(210, 214, 220))
        ay2 = int(54.7 * T)
        draw.line([ax * T - 14, ay2, ax * T + 14, ay2], fill=(210, 214, 220), width=3)
        draw.polygon([(ax * T + 14, ay2), (ax * T + 6, ay2 - 7), (ax * T + 6, ay2 + 7)], fill=(210, 214, 220))

    # Crosswalks connecting West Lot to Central Boulevard
    for zy in range(int(49.6 * T), int(51.3 * T), 10):
        draw.rectangle([int(41.2 * T), zy, int(43.8 * T), zy + 5], fill=(238, 240, 242))
    for zy in range(int(54.0 * T), int(55.7 * T), 10):
        draw.rectangle([int(41.2 * T), zy, int(43.8 * T), zy + 5], fill=(238, 240, 242))

    # 3. EAST MOTORCYCLE & STUDENT PARKING LOT (x = 54.2 .. 91.5, y = 45.8 .. 59.2)
    mb_w = 1.5 * T
    # North moto row (16 stalls)
    for i in range(17):
        bx = int(57.5 * T + i * mb_w)
        draw.rectangle([bx - 1, int(46.0 * T), bx + 1, int(48.3 * T)], fill=(232, 236, 240))
    draw.rectangle([int(57.5 * T), int(46.0 * T), int(57.5 * T + 16 * mb_w), int(46.0 * T) + 3], fill=(232, 236, 240))

    # South moto row (16 stalls)
    for i in range(17):
        bx = int(57.5 * T + i * mb_w)
        draw.rectangle([bx - 1, int(56.4 * T), bx + 1, int(58.8 * T)], fill=(232, 236, 240))
    draw.rectangle([int(57.5 * T), int(58.8 * T) - 3, int(57.5 * T + 16 * mb_w), int(58.8 * T)], fill=(232, 236, 240))

    # East VIP / Guest Car Stalls (gold lines)
    for i in range(3):
        bx = int(83.2 * T + i * 3.4 * T)
        draw.rectangle([bx - 2, int(46.0 * T), bx + 2, int(49.0 * T)], fill=(242, 206, 86))
        draw.rectangle([bx - 2, int(55.8 * T), bx + 2, int(58.8 * T)], fill=(242, 206, 86))

    # East crosswalks connecting East Parking to Central Boulevard
    for zy in range(int(49.6 * T), int(51.3 * T), 10):
        draw.rectangle([int(52.2 * T), zy, int(54.8 * T), zy + 5], fill=(238, 240, 242))
    for zy in range(int(54.0 * T), int(55.7 * T), 10):
        draw.rectangle([int(52.2 * T), zy, int(54.8 * T), zy + 5], fill=(238, 240, 242))


def draw_median_island(arr, noise, tx0, ty0, tx1, ty1):
    """Raised stone-curbed lush green garden island inside the expansive parking lots."""
    x0, y0 = int(round(tx0 * T)), int(round(ty0 * T))
    x1, y1 = int(round(tx1 * T)), int(round(ty1 * T))
    # Grey stone curb ring
    fill_pixel_rect(arr, x0, y0, x1, y1, [168, 166, 158])
    fill_pixel_rect(arr, x0 + 2, y0 + 2, x1 - 2, y1 - 2, [202, 198, 188])
    # Inner lush campus turf
    ix0, iy0, ix1, iy1 = x0 + 8, y0 + 8, x1 - 8, y1 - 8
    sub_n = noise[iy0:iy1:2, ix0:ix1:2]
    h2, w2 = sub_n.shape
    base = np.full((h2, w2, 3), [96, 156, 72], dtype=np.uint8)
    base[sub_n < 0.25] = [82, 138, 60]
    base[sub_n > 0.72] = [114, 174, 86]
    up = np.repeat(np.repeat(base, 2, axis=0), 2, axis=1)[:iy1 - iy0, :ix1 - ix0]
    arr[iy0:iy1, ix0:ix1, :3] = up


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    noise = make_noise_grid(W, H, seed=19020)

    # 1. Base lush sunlit Stardew x Citampi campus lawn everywhere
    draw_stardew_grass(arr, noise)

    # 2. North Academic Plaza (Unique Sandstone + Terracotta Diamond Pavers!)
    draw_unique_academic_plaza(arr, noise, 3.0, 21.8, 93.0, 33.2)
    # Academic walkways connecting between buildings into the quiet north campus garden
    for wx0, wx1 in [(16.8, 21.2), (33.8, 40.2), (55.8, 62.2), (74.8, 79.2)]:
        draw_unique_academic_plaza(arr, noise, wx0, 15.0, wx1, 22.4)

    # 3. South Front Campus Sidewalk & College-Town Ruko Strip
    draw_unique_academic_plaza(arr, noise, 0.0, 61.0, 96.0, 63.3)
    draw_unique_academic_plaza(arr, noise, 0.0, 66.6, 96.0, 69.2)

    # 4. South Main Access Highway (Asphalt)
    draw_asphalt_rect(arr, noise, 0.0, 63.2, 96.0, 66.6, curb=True)

    # 5. EXPANSIVE CAMPUS PARKING LOTS (West Car Lot & East Motorcycle/VIP Lot)
    draw_asphalt_rect(arr, noise, 4.5, 45.4, 42.0, 59.4, curb=True)
    draw_asphalt_rect(arr, noise, 54.0, 45.4, 91.5, 59.4, curb=True)
    # Clean asphalt driveway connectors crossing boulevard edge into parking gates
    draw_asphalt_rect(arr, noise, 41.2, 49.4, 44.2, 51.6, curb=False)
    draw_asphalt_rect(arr, noise, 41.2, 53.8, 44.2, 56.0, curb=False)
    draw_asphalt_rect(arr, noise, 51.8, 49.4, 54.8, 51.6, curb=False)
    draw_asphalt_rect(arr, noise, 51.8, 53.8, 54.8, 56.0, curb=False)

    # Raised landscaped green median islands inside BOTH parking lots (attractive & shaded!)
    draw_median_island(arr, noise, 7.8, 51.8, 37.2, 53.6)
    draw_median_island(arr, noise, 58.8, 51.8, 86.2, 53.6)

    # 6. Unique Grand Central Herringbone Boulevard (Main Road -> Gate -> Main Bridge -> Academic Plaza!)
    draw_herringbone_boulevard(arr, noise, 44.0, 43.4, 52.0, 63.3)
    draw_herringbone_boulevard(arr, noise, 44.8, 30.6, 51.2, 34.4)

    # 7. Riverside Cobblestone / Flagstone Promenade ("Trotoar Berbatu") directly along BOTH banks!
    draw_stone_promenade(arr, noise, 2.5, 33.0, 93.5, 37.0)
    draw_stone_promenade(arr, noise, 2.5, 41.2, 93.5, 45.0)

    # West & East bridge approach walkways seamlessly linking Promenade <-> Academic Plaza & Parking
    draw_herringbone_boulevard(arr, noise, 18.8, 31.8, 22.2, 34.0)
    draw_herringbone_boulevard(arr, noise, 18.8, 44.2, 22.2, 45.8)
    draw_herringbone_boulevard(arr, noise, 73.8, 31.8, 77.2, 34.0)
    draw_herringbone_boulevard(arr, noise, 73.8, 44.2, 77.2, 45.8)

    # 8. Warm Wooden Timber Garden Decks ("Taman Kayu") nestled cleanly along the stone promenade!
    draw_wooden_garden_deck(arr, noise, 8.2, 33.2, 15.2, 35.9)
    draw_wooden_garden_deck(arr, noise, 29.5, 33.2, 37.5, 35.9)
    draw_wooden_garden_deck(arr, noise, 58.5, 33.2, 66.5, 35.9)
    draw_wooden_garden_deck(arr, noise, 80.8, 33.2, 87.8, 35.9)
    # South bank timber decks (cozy wooden lounge decks beside rocky river promenade!)
    draw_wooden_garden_deck(arr, noise, 8.8, 42.2, 15.2, 44.7)
    draw_wooden_garden_deck(arr, noise, 29.5, 42.2, 37.0, 44.7)
    draw_wooden_garden_deck(arr, noise, 59.0, 42.2, 66.5, 44.7)
    draw_wooden_garden_deck(arr, noise, 80.8, 42.2, 87.2, 44.7)

    # 9. Horizontal Rocky River ("Sungai Berbatu") flowing cleanly west-to-east!
    arr = draw_rocky_horizontal_river(arr, noise)

    # 10. Draw Central Circular Academic Medallion & Crisp Asphalt Road/Parking Markings
    img = Image.fromarray(arr)
    draw_circular_plaza_medallion(img, 48.0, 27.6, 3.6)
    draw_road_and_parking_markings(img)

    # Save full crisp PNG terrain plate
    img.save(OUT_PATH, optimize=True)
    sz = os.path.getsize(OUT_PATH) / 1024.0
    print(f'Generated {OUT_PATH} ({img.size[0]}x{img.size[1]}, {sz:.1f} KB)')

    # Also save a 50% preview for quick visual QA
    prev = img.resize((W // 2, H // 2), Image.Resampling.LANCZOS)
    prev.save('/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch/kampus_terrain_preview.png')


if __name__ == '__main__':
    main()
