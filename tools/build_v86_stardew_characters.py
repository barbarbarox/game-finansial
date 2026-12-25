#!/usr/bin/env python3
"""
Life Journey v8.6 — True Stardew Valley x Citampi Stories Crisp 2x Pixel Character Builder.

Design Architecture:
- Pure logical pixel grid (16x32 for NPCs, 24x32 for Players & Riders), upscaled EXACT 2x
  via Image.NEAREST -> 32x64 (NPC) and 48x64 (Player/Rider).
- 100% crisp 2x2 pixel blocks (ZERO bilinear blur, ZERO mixels, clean 14-22 color ramps).
- Warm hue-shifted dark outlines (never muddy black everywhere), Stardew-style expressive
  eyes with bright catchlight/sclera, plush curved hairstyles with top specular highlight,
  and authentic anime-portrait color fidelity for every character.
- True hand-drawn 4-frame Idle Breathing + Blink + Micro-Gesture for ALL 28 NPCs (128x64 sheets)
  and 5x3 (240x192) Idle/Breathe/Blink/Left-Walk/Right-Walk sheets for Male & Female Players,
  plus crisp 3x2 (144x128) animated scooter riders.
"""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

GAME = Path("/home/abarox/Desktop/prototipe web statis game/game")
CHAR_DIR = GAME / "assets" / "characters"
NPC_DIR = GAME / "assets" / "npcs"
SCRATCH = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# COLOR PALETTE & HUE-SHIFTED RAMP HELPERS (Stardew x Citampi Warm Palette)
# ─────────────────────────────────────────────────────────────────────────────
def ramp(outline, shadow, mid, light):
    return {"o": outline, "s": shadow, "m": mid, "l": light}


SKINS = {
    "fair": ramp((106, 62, 48), (222, 166, 134), (248, 206, 174), (255, 228, 202)),
    "warm": ramp((98, 56, 40), (210, 152, 114), (242, 194, 156), (252, 218, 186)),
    "tan":  ramp((86, 48, 34), (186, 128, 92),  (220, 168, 126), (238, 194, 154)),
    "deep": ramp((72, 40, 28), (156, 102, 72),  (192, 138, 102), (214, 166, 130)),
}

HAIRS = {
    "espresso": ramp((36, 22, 20),  (62, 40, 34),   (92, 62, 50),   (128, 92, 72)),
    "chestnut": ramp((58, 30, 22),  (102, 58, 40),  (142, 86, 58),  (184, 126, 88)),
    "caramel":  ramp((74, 42, 28),  (128, 78, 50),  (172, 114, 76), (214, 158, 114)),
    "charcoal": ramp((26, 26, 36),  (44, 46, 60),   (68, 72, 90),   (104, 110, 132)),
    "ayah_hair":ramp((26, 26, 36),  (42, 44, 56),   (64, 68, 82),   (126, 132, 146)),
    "black":    ramp((22, 20, 28),  (38, 36, 48),   (56, 56, 72),   (90, 92, 114)),
    "saltpep":  ramp((34, 36, 44),  (68, 72, 84),   (112, 118, 130),(170, 176, 188)),
    "warmbrn":  ramp((52, 30, 22),  (88, 54, 38),   (126, 82, 56),  (164, 116, 84)),
    "auburn":   ramp((68, 28, 22),  (124, 54, 38),  (168, 82, 54),  (208, 122, 86)),
}

CLOTHS = {
    "white":     ramp((76, 80, 96),  (196, 204, 218),(236, 240, 246),(252, 253, 255)),
    "cream":     ramp((92, 74, 58),  (212, 194, 168),(242, 232, 212),(252, 248, 236)),
    "beige":     ramp((94, 72, 52),  (188, 156, 120),(222, 196, 162),(242, 224, 196)),
    "navy":      ramp((26, 34, 56),  (46, 62, 94),   (66, 88, 128),  (98, 122, 166)),
    "slate":     ramp((34, 44, 58),  (64, 80, 102),  (92, 112, 138), (126, 148, 174)),
    "denim":     ramp((28, 38, 64),  (48, 68, 108),  (70, 96, 144),  (102, 130, 178)),
    "charcoal":  ramp((26, 28, 38),  (48, 52, 66),   (72, 78, 96),   (104, 112, 132)),
    "hoodie":    ramp((28, 26, 42),  (54, 50, 74),   (80, 76, 108),  (114, 108, 144)),
    "darktee":   ramp((18, 20, 28),  (32, 34, 46),   (46, 48, 62),   (68, 72, 88)),
    "grey_sma":  ramp((46, 52, 66),  (96, 108, 128), (132, 146, 168),(168, 180, 200)),
    "terracotta":ramp((84, 30, 26),  (156, 62, 52),  (204, 92, 76),  (232, 130, 112)),
    "red":       ramp((88, 22, 26),  (170, 38, 44),  (220, 58, 62),  (246, 104, 104)),
    "blue":      ramp((26, 52, 102), (44, 94, 174),  (66, 134, 224), (116, 174, 246)),
    "skyblue":   ramp((42, 68, 102), (104, 156, 206),(148, 196, 238),(194, 226, 250)),
    "pink":      ramp((106, 52, 68), (206, 132, 152),(240, 176, 194),(252, 212, 224)),
    "rose":      ramp((92, 36, 56),  (166, 78, 108), (208, 112, 144),(236, 156, 182)),
    "coral":     ramp((104, 42, 42), (202, 92, 86),  (242, 128, 118),(254, 170, 160)),
    "sage":      ramp((46, 70, 56),  (112, 148, 120),(152, 186, 156),(192, 218, 194)),
    "emerald":   ramp((22, 60, 44),  (38, 108, 76),  (58, 152, 106), (98, 192, 144)),
    "olive":     ramp((42, 52, 32),  (78, 96, 58),   (112, 134, 84), (148, 170, 116)),
    "orange":    ramp((106, 46, 18), (194, 98, 34),  (238, 136, 52), (254, 178, 98)),
    "batik":     ramp((68, 38, 22),  (124, 74, 42),  (168, 106, 62), (208, 148, 96)),
    "lavender":  ramp((64, 52, 92),  (148, 130, 194),(188, 172, 232),(220, 210, 248)),
    "brown":     ramp((54, 32, 22),  (98, 62, 42),   (138, 92, 64),  (176, 128, 96)),
    "cyan":      ramp((22, 68, 84),  (44, 146, 174), (74, 196, 222), (138, 230, 248)),
    "yellow":    ramp((108, 74, 20), (204, 154, 42), (246, 206, 76), (255, 234, 140)),
}


# ─────────────────────────────────────────────────────────────────────────────
# LOGICAL PIXEL CANVAS (Exact integer grid -> 2x NEAREST upscale)
# ─────────────────────────────────────────────────────────────────────────────
class PxCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x, 0] = rgb[0]
            self.buf[y, x, 1] = rgb[1]
            self.buf[y, x, 2] = rgb[2]
            self.buf[y, x, 3] = 255

    def clear_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x, 3] = 0

    def is_opaque(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y, x, 3] > 0
        return False

    def rect(self, x0, y0, x1, y1, rgb):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, rgb)

    def hline(self, x0, x1, y, rgb):
        for x in range(x0, x1 + 1):
            self.px(x, y, rgb)

    def vline(self, x, y0, y1, rgb):
        for y in range(y0, y1 + 1):
            self.px(x, y, rgb)

    def to_pil_2x(self):
        im = Image.fromarray(self.buf, "RGBA")
        return im.resize((self.w * 2, self.h * 2), Image.Resampling.NEAREST)


# ─────────────────────────────────────────────────────────────────────────────
# STARDEW x CITAMPI CORE ANATOMY RENDERER (Logical 16x32 / 24x32)
# ─────────────────────────────────────────────────────────────────────────────
def draw_head_front(c, cx, hy, spec, blink=False, gaze=0, smile_boost=False):
    """
    Draw a Stardew Valley x Citampi expressive rounded head (width 10-12px, height 13px).
    cx = horizontal center (8 on 16x32, 12 on 24x32)
    hy = head top Y (2 neutral, 1 inhale)
    """
    sk = SKINS[spec.get("skin", "warm")]
    hr = HAIRS[spec.get("hair_color", "espresso")]
    hair_style = spec.get("hair_style", "short_messy")
    eye_col = spec.get("eye_color", (46, 30, 26))
    blush = spec.get("blush", False)
    hijab = spec.get("hijab", None)       # cloth key or None
    mukena = spec.get("mukena", False)
    cap = spec.get("cap", None)           # cloth key or None
    peci = spec.get("peci", None)         # cloth key or None
    headband = spec.get("headband", None) # cloth key or None
    glasses = spec.get("glasses", False)
    mustache = spec.get("mustache", False)
    beard = spec.get("beard", False)
    hairclip = spec.get("hairclip", None) # cloth key or None

    # 1. Back hair behind head/ears (for long/wavy/bob/ponytail/bun)
    if not hijab and not mukena:
        if hair_style in ("long_wavy", "bob", "ponytail_side", "ponytail_high", "twin_clip"):
            # Wide plush hair silhouette behind neck/shoulders
            top_back = hy + 3
            bot_back = hy + (15 if hair_style == "long_wavy" else 13 if hair_style == "bob" else 12)
            for y in range(top_back, bot_back + 1):
                hw = 5 if y < hy + 12 else (6 if hair_style == "long_wavy" else 5)
                c.px(cx - hw - 1, y, hr["o"])
                c.px(cx + hw, y, hr["o"])
                c.hline(cx - hw, cx + hw - 1, y, hr["s"])
            if hair_style == "long_wavy":
                c.hline(cx - 5, cx + 4, bot_back + 1, hr["o"])
            elif hair_style == "ponytail_side":
                # Cute low side ponytail peeking on viewer-left (character's right)
                c.rect(cx - 7, hy + 10, cx - 5, hy + 14, hr["o"])
                c.rect(cx - 6, hy + 10, cx - 5, hy + 13, hr["m"])
                c.px(cx - 6, hy + 11, hr["l"])
                c.px(cx - 6, hy + 14, hr["s"])
            elif hair_style == "ponytail_high":
                # High sporty ponytail puff on top-right
                c.rect(cx + 3, hy - 1, cx + 6, hy + 3, hr["o"])
                c.rect(cx + 4, hy, cx + 5, hy + 2, hr["m"])
                c.px(cx + 4, hy, hr["l"])
        elif hair_style == "bun":
            # Neat low bun behind head (Ibu)
            c.hline(cx - 3, cx + 2, hy - 1, hr["o"])
            c.hline(cx - 2, cx + 1, hy, hr["m"])
            c.px(cx - 1, hy, hr["l"])
            c.px(cx - 6, hy + 9, hr["o"])
            c.px(cx + 5, hy + 9, hr["o"])

    # 2. Face & Ears (Rounded Stardew/Citampi head shape: x = cx-4..cx+3 interior, width 8px, ears at cx-5, cx+4)
    # Outline around lower face
    c.hline(cx - 3, cx + 2, hy + 12, sk["o"])  # chin bottom outline
    c.px(cx - 4, hy + 11, sk["o"])
    c.px(cx + 3, hy + 11, sk["o"])
    # Side cheeks & ears
    for y in range(hy + 5, hy + 11):
        c.px(cx - 5, y, sk["o"])
        c.px(cx + 4, y, sk["o"])
    # Ears peeking cleanly at y = hy+8..hy+9 (if not covered by hijab/mukena/bob)
    if not hijab and not mukena and hair_style not in ("bob", "long_wavy"):
        c.px(cx - 5, hy + 8, sk["s"])
        c.px(cx - 5, hy + 9, sk["o"])
        c.px(cx - 6, hy + 8, sk["o"])
        c.px(cx + 4, hy + 8, sk["s"])
        c.px(cx + 4, hy + 9, sk["o"])
        c.px(cx + 5, hy + 8, sk["o"])

    # Skin fill inside face (warm lighting from top-left)
    for y in range(hy + 5, hy + 12):
        x0 = cx - 4 if y < hy + 11 else cx - 3
        x1 = cx + 3 if y < hy + 11 else cx + 2
        for x in range(x0, x1 + 1):
            if y == hy + 11:
                col = sk["s"]
            elif x == cx + 3 or (x == cx + 2 and y >= hy + 10):
                col = sk["s"]
            elif y <= hy + 7 and x <= cx:
                col = sk["l"]
            else:
                col = sk["m"]
            c.px(x, y, col)

    # Forehead subtle hair-shadow line
    c.hline(cx - 4, cx + 3, hy + 6, sk["s"])

    # 3. Expressive Stardew x Citampi Eyes (y = hy+8..hy+9) — centered top-left catchlight (ZERO cross-eye!)
    if blink:
        # Warm soft closed eyelids!
        c.hline(cx - 4, cx - 2, hy + 8, sk["s"])
        c.hline(cx + 1, cx + 3, hy + 8, sk["s"])
        c.hline(cx - 3, cx - 2, hy + 9, sk["o"])
        c.hline(cx + 1, cx + 2, hy + 9, sk["o"])
    else:
        # 2x2 soulful eyes: rich pupil + warm iris tint + consistent top-left sparkle catchlight!
        sparkle = (252, 250, 248)
        iris_mid = (
            min(255, int(eye_col[0] * 1.45 + 24)),
            min(255, int(eye_col[1] * 1.45 + 18)),
            min(255, int(eye_col[2] * 1.45 + 18)),
        )
        if gaze < 0:
            # Glancing left: pupil on left pixel, sclera on right pixel of both eyes
            c.px(cx - 3, hy + 8, eye_col)
            c.px(cx - 2, hy + 8, sparkle)
            c.px(cx - 3, hy + 9, iris_mid)
            c.px(cx - 2, hy + 9, (226, 224, 228))
            c.px(cx + 1, hy + 8, eye_col)
            c.px(cx + 2, hy + 8, sparkle)
            c.px(cx + 1, hy + 9, iris_mid)
            c.px(cx + 2, hy + 9, (226, 224, 228))
        elif gaze > 0:
            # Glancing right: sclera on left pixel, pupil on right pixel of both eyes
            c.px(cx - 3, hy + 8, sparkle)
            c.px(cx - 2, hy + 8, eye_col)
            c.px(cx - 3, hy + 9, (226, 224, 228))
            c.px(cx - 2, hy + 9, iris_mid)
            c.px(cx + 1, hy + 8, sparkle)
            c.px(cx + 2, hy + 8, eye_col)
            c.px(cx + 1, hy + 9, (226, 224, 228))
            c.px(cx + 2, hy + 9, iris_mid)
        else:
            # Looking straight ahead: crisp specular glint on top-left corner of EACH eye!
            c.px(cx - 3, hy + 8, sparkle)
            c.px(cx - 2, hy + 8, eye_col)
            c.px(cx - 3, hy + 9, iris_mid)
            c.px(cx - 2, hy + 9, eye_col)
            c.px(cx + 1, hy + 8, sparkle)
            c.px(cx + 2, hy + 8, eye_col)
            c.px(cx + 1, hy + 9, iris_mid)
            c.px(cx + 2, hy + 9, eye_col)
        # Subtle eyebrow hint on elders/males
        if spec.get("eyebrows", False):
            c.hline(cx - 3, cx - 2, hy + 7, hr["s"])
            c.hline(cx + 1, cx + 2, hy + 7, hr["s"])

    # Cute rosy cheek blush
    if blush:
        blush_col = (244, 152, 146)
        c.px(cx - 4, hy + 10, blush_col)
        c.px(cx + 3, hy + 10, blush_col)

    # Mouth / Mustache / Beard
    if mustache:
        m_col = hr["s"] if spec.get("hair_color") != "saltpep" else hr["m"]
        c.hline(cx - 2, cx + 1, hy + 10, hr["o"])
        c.px(cx - 1, hy + 10, m_col)
        c.px(cx, hy + 10, m_col)
    elif beard:
        # Neat light chin beard (Ustadz Farhan)
        c.hline(cx - 2, cx + 1, hy + 11, hr["s"])
        c.px(cx - 1, hy + 10, sk["s"])
        c.px(cx, hy + 10, sk["s"])
    else:
        # Friendly subtle smile (warmer/wider on smile_boost or energetic characters)
        mouth_col = (182, 108, 92) if smile_boost else (196, 128, 108)
        c.px(cx - 1, hy + 10, mouth_col)
        c.px(cx, hy + 10, mouth_col)

    # Glasses (e.g. siswa_4)
    if glasses:
        gl = (40, 48, 68)
        gl_shine = (190, 224, 248)
        c.hline(cx - 4, cx - 1, hy + 7, gl)
        c.hline(cx, cx + 3, hy + 7, gl)
        c.px(cx - 4, hy + 8, gl)
        c.px(cx - 1, hy + 8, gl)
        c.px(cx, hy + 8, gl)
        c.px(cx + 3, hy + 8, gl)
        c.px(cx - 3, hy + 8, gl_shine)
        c.px(cx + 1, hy + 8, gl_shine)

    # 4. Headgear OR Plush Stardew-style Hair Crown & Bangs
    if mukena:
        # Graceful curved white-ivory mukena hood framing the face cleanly!
        mk = CLOTHS["white"]
        # Rounded dome top
        c.hline(cx - 3, cx + 2, hy, mk["o"])
        c.hline(cx - 4, cx + 3, hy + 1, mk["o"])
        c.hline(cx - 3, cx + 2, hy + 1, mk["l"])
        for y in range(hy + 2, hy + 6):
            hw = 5 if y >= hy + 3 else 4
            c.px(cx - hw - 1, y, mk["o"])
            c.px(cx + hw, y, mk["o"])
            c.hline(cx - hw, cx + hw - 1, y, mk["l"] if y <= hy + 3 else mk["m"])
        # Inner forehead lace curve (soft pale lavender-white, bright & graceful!)
        soft_shade = (212, 218, 232)
        c.hline(cx - 3, cx + 2, hy + 5, soft_shade)
        c.hline(cx - 4, cx + 3, hy + 4, mk["l"])
        # Flowing sides framing cheeks softly down into shoulders
        for y in range(hy + 6, hy + 13):
            c.px(cx - 6, y, mk["o"])
            c.px(cx - 5, y, mk["l"] if y < hy + 10 else mk["m"])
            c.px(cx - 4, y, soft_shade if y >= hy + 11 else mk["m"])
            c.px(cx + 5, y, mk["o"])
            c.px(cx + 4, y, soft_shade)
            c.px(cx + 3, y, soft_shade if y >= hy + 11 else mk["m"])
        # Soft chin drape
        c.hline(cx - 4, cx + 3, hy + 12, mk["m"])
        c.hline(cx - 3, cx + 2, hy + 13, soft_shade)
    elif hijab:
        # Curved modern hijab (Ibu Sri sage green, Ibu Belanja dusty rose, Siswa 3 white)
        hj = CLOTHS[hijab]
        # Rounded top dome
        c.hline(cx - 3, cx + 2, hy, hj["o"])
        c.px(cx - 4, hy + 1, hj["o"])
        c.px(cx + 3, hy + 1, hj["o"])
        c.hline(cx - 3, cx + 2, hy + 1, hj["l"])
        for y in range(hy + 2, hy + 6):
            hw = 5 if y >= hy + 3 else 4
            c.px(cx - hw - 1, y, hj["o"])
            c.px(cx + hw, y, hj["o"])
            for x in range(cx - hw, cx + hw):
                col = hj["l"] if (y == hy + 2 and x <= cx + 1) else (hj["s"] if x >= cx + hw - 2 else hj["m"])
                c.px(x, y, col)
        # Soft curved inner rim on forehead
        c.hline(cx - 3, cx + 2, hy + 5, hj["s"])
        # Cheek wraps tapering smoothly to neck/chest drape
        for y in range(hy + 6, hy + 13):
            c.px(cx - 6, y, hj["o"])
            c.px(cx - 5, y, hj["m"])
            c.px(cx + 5, y, hj["o"])
            c.px(cx + 4, y, hj["s"])
            if y >= hy + 11:
                c.px(cx - 4, y, hj["m"])
                c.px(cx + 3, y, hj["s"])
        c.hline(cx - 4, cx + 3, hy + 12, hj["m"])
        c.hline(cx - 3, cx + 2, hy + 13, hj["s"])
        c.hline(cx - 4, cx + 3, hy + 14, hj["o"])
    else:
        # Plush curved hair crown with Stardew specular highlight arc!
        c.hline(cx - 3, cx + 2, hy, hr["o"])
        c.px(cx - 4, hy + 1, hr["o"])
        c.px(cx + 3, hy + 1, hr["o"])
        c.hline(cx - 3, cx + 2, hy + 1, hr["m"])
        c.px(cx - 2, hy + 1, hr["l"])
        c.px(cx - 1, hy + 1, hr["l"])

        for y in range(hy + 2, hy + 6):
            hw = 5 if y >= hy + 3 else 4
            c.px(cx - hw - 1, y, hr["o"])
            c.px(cx + hw, y, hr["o"])
            for x in range(cx - hw, cx + hw):
                if y == hy + 2 and cx - 3 <= x <= cx + 1:
                    col = hr["l"]
                elif y == hy + 3 and x in (cx - 4, cx - 3, cx + 1):
                    col = hr["l"]
                elif x >= cx + hw - 2:
                    col = hr["s"]
                else:
                    col = hr["m"]
                c.px(x, y, col)

        # Hair Bangs / Sideburns tailored per hair_style
        if hair_style in ("short_messy", "spiky"):
            # Textured anime/Stardew spiky bangs
            c.px(cx - 5, hy + 6, hr["o"])
            c.px(cx - 4, hy + 6, hr["s"])
            c.px(cx - 3, hy + 6, hr["m"])
            c.px(cx - 1, hy + 6, hr["m"])
            c.px(cx, hy + 6, hr["s"])
            c.px(cx + 2, hy + 6, hr["m"])
            c.px(cx + 3, hy + 6, hr["s"])
            c.px(cx + 4, hy + 6, hr["o"])
            # Tuft tip
            c.px(cx - 2, hy + 7, hr["s"])
            c.px(cx + 1, hy + 7, hr["s"])
            if hair_style == "spiky":
                c.px(cx - 4, hy, hr["o"])
                c.px(cx + 3, hy, hr["o"])
                c.px(cx - 1, hy - 1, hr["o"])
                c.px(cx, hy, hr["l"])
        elif hair_style in ("short_neat", "elder_parted"):
            # Clean side-parted hair (Ayah, Pak Anto, Pekerja)
            c.px(cx - 5, hy + 6, hr["o"])
            c.px(cx - 4, hy + 6, hr["m"])
            c.px(cx - 3, hy + 6, hr["s"])
            c.px(cx + 2, hy + 6, hr["s"])
            c.px(cx + 3, hy + 6, hr["s"])
            c.px(cx + 4, hy + 6, hr["o"])
            if hair_style == "elder_parted":
                # Subtle silver temple highlights
                c.px(cx - 5, hy + 5, (186, 192, 202))
                c.px(cx + 4, hy + 5, (186, 192, 202))
        elif hair_style in ("ponytail_side", "bob", "long_wavy", "ponytail_high", "twin_clip", "bun"):
            # Soft parted female bangs & side-locks framing cheeks
            c.px(cx - 5, hy + 6, hr["o"])
            c.px(cx - 4, hy + 6, hr["m"])
            c.px(cx - 3, hy + 6, hr["m"])
            c.px(cx - 2, hy + 6, hr["s"])
            c.px(cx + 1, hy + 6, hr["m"])
            c.px(cx + 2, hy + 6, hr["m"])
            c.px(cx + 3, hy + 6, hr["s"])
            c.px(cx + 4, hy + 6, hr["o"])
            c.px(cx - 4, hy + 7, hr["s"])
            c.px(cx + 3, hy + 7, hr["s"])
            if hair_style in ("bob", "long_wavy"):
                for y in range(hy + 7, hy + 11):
                    c.px(cx - 5, y, hr["m"])
                    c.px(cx + 4, y, hr["s"])
        if hairclip:
            hc = CLOTHS[hairclip]
            c.px(cx + 2, hy + 5, hc["l"])
            c.px(cx + 3, hy + 5, hc["m"])

        # Cap (Bang Dodi red cap, Coach Tegar dark-navy cap)
        if cap:
            cp = CLOTHS[cap]
            c.hline(cx - 3, cx + 2, hy - 1, cp["o"])
            c.hline(cx - 4, cx + 3, hy, cp["o"])
            c.hline(cx - 3, cx + 2, hy, cp["l"])
            for y in range(hy + 1, hy + 4):
                c.px(cx - 5, y, cp["o"])
                c.px(cx + 4, y, cp["o"])
                c.hline(cx - 4, cx + 3, y, cp["m"] if y > hy + 1 else cp["l"])
                c.px(cx + 3, y, cp["s"])
            # Curved visor brim
            c.hline(cx - 5, cx + 4, hy + 4, cp["o"])
            c.hline(cx - 4, cx + 3, hy + 4, cp["s"])
            c.hline(cx - 3, cx + 1, hy + 4, cp["m"])
            c.hline(cx - 4, cx + 3, hy + 5, cp["o"])

        # Peci (Ustadz Farhan white peci, Warga Bapak black peci, Pemuda dark peci)
        if peci:
            pc = CLOTHS[peci]
            c.hline(cx - 4, cx + 3, hy - 1, pc["o"])
            for y in range(hy, hy + 4):
                c.px(cx - 5, y, pc["o"])
                c.px(cx + 4, y, pc["o"])
                c.hline(cx - 4, cx + 3, y, pc["l"] if y <= hy + 1 else pc["m"])
                c.px(cx + 3, y, pc["s"])
            c.hline(cx - 4, cx + 3, hy + 4, pc["o"])

        # Sporty headband
        if headband:
            hb = CLOTHS[headband]
            c.hline(cx - 4, cx + 3, hy + 4, hb["m"])
            c.hline(cx - 3, cx, hy + 4, hb["l"])
            c.px(cx + 3, hy + 4, hb["s"])


def draw_body_front(c, cx, ty, spec, leg_pose=0, gesture=0):
    """
    Draw Stardew x Citampi torso, relaxed arms, hands, pants/skirt/sarung, shoes!
    ty = torso top Y (15 neutral, 14 inhale) — NOTE: legs stay anchored at y=24..31 ALWAYS!
    leg_pose: 0 = standing idle, 1 = left step forward, 2 = right step forward
    gesture: 0 = neutral, 1 = subtle micro-gesture (hand shift / warm poise)
    """
    sk = SKINS[spec.get("skin", "warm")]
    top = CLOTHS[spec.get("top", "white")]
    bot = CLOTHS[spec.get("bottom", "denim")]
    shoe = CLOTHS[spec.get("shoe", "brown")]
    jacket = CLOTHS[spec["jacket"]] if spec.get("jacket") else None
    apron = CLOTHS[spec["apron"]] if spec.get("apron") else None
    tie = CLOTHS[spec["tie"]] if spec.get("tie") else None
    long_sleeve = spec.get("long_sleeve", False)
    skirt = spec.get("skirt", False)
    long_skirt = spec.get("long_skirt", False)
    sarung = spec.get("sarung", False)
    shorts = spec.get("shorts", False)
    mukena = spec.get("mukena", False)
    backpack_straps = spec.get("backpack_straps", False)
    headphones = spec.get("headphones", False)
    yoke = CLOTHS[spec["yoke"]] if spec.get("yoke") else None
    batik_stripe = spec.get("batik_stripe", False)
    belt = spec.get("belt", False)
    osis_badge = spec.get("osis_badge", False)
    tote_bag = spec.get("tote_bag", False)

    # ── 1. LEGS & SHOES (ALWAYS anchored at y=23..31 so feet never float when breathing!) ──
    ly = 23  # hip/waist anchor
    if mukena:
        # Flowing full-length white mukena robe down to ankles!
        mk = CLOTHS["white"]
        for y in range(ty + 1, 30):
            hw = 4 if y < 22 else 5
            c.px(cx - hw - 1, y, mk["o"])
            c.px(cx + hw, y, mk["o"])
            for x in range(cx - hw, cx + hw):
                col = mk["l"] if x <= cx - 1 else (mk["s"] if x >= cx + hw - 2 else mk["m"])
                c.px(x, y, col)
        # Soft vertical fold creases
        c.vline(cx - 2, ty + 4, 28, mk["s"])
        c.vline(cx + 1, ty + 4, 28, mk["s"])
        c.hline(cx - 5, cx + 4, 29, mk["o"])
        # Neat slippers peeking at bottom
        c.hline(cx - 3, cx - 1, 30, shoe["m"])
        c.hline(cx, cx + 2, 30, shoe["s"])
        c.hline(cx - 3, cx + 2, 31, shoe["o"])
        return

    # Legs / Skirt / Sarung
    if sarung:
        # Crisp Indonesian plaid sarung (emerald / dark)
        for y in range(ly, 30):
            c.px(cx - 4, y, bot["o"])
            c.px(cx + 3, y, bot["o"])
            for x in range(cx - 3, cx + 3):
                is_plaid = (y in (25, 28)) or (x in (cx - 1, cx + 1))
                col = bot["s"] if is_plaid else (bot["l"] if x <= cx - 2 else bot["m"])
                c.px(x, y, col)
        c.hline(cx - 4, cx + 3, 29, bot["o"])
        # Sandals
        c.hline(cx - 3, cx - 1, 30, shoe["m"])
        c.hline(cx, cx + 2, 30, shoe["s"])
        c.hline(cx - 3, cx + 2, 31, shoe["o"])
    elif long_skirt:
        for y in range(ly, 30):
            hw = 4 if y >= 25 else 3
            c.px(cx - hw - 1, y, bot["o"])
            c.px(cx + hw, y, bot["o"])
            for x in range(cx - hw, cx + hw):
                col = bot["s"] if (x in (cx - 1, cx + hw - 1)) else (bot["l"] if x <= cx - 2 else bot["m"])
                c.px(x, y, col)
        c.hline(cx - 4, cx + 3, 29, bot["o"])
        c.hline(cx - 3, cx - 1, 30, shoe["m"])
        c.hline(cx, cx + 2, 30, shoe["s"])
        c.hline(cx - 3, cx + 2, 31, shoe["o"])
    elif skirt:
        # Pleated skirt (y=23..26) + skin legs (27) + white socks (28..29) + shoes (30..31)
        for y in range(ly, 27):
            hw = 4 if y >= 25 else 3
            c.px(cx - hw - 1, y, bot["o"])
            c.px(cx + hw, y, bot["o"])
            for x in range(cx - hw, cx + hw):
                col = bot["s"] if x in (cx - 2, cx, cx + 2) else (bot["l"] if x < cx else bot["m"])
                c.px(x, y, col)
        c.hline(cx - 4, cx + 3, 26, bot["o"])
        # Legs + white socks
        sock = CLOTHS["white"]
        for sx0 in (cx - 3, cx + 1):
            c.px(sx0 - 1, 27, sk["o"])
            c.px(sx0, 27, sk["m"])
            c.px(sx0 + 1, 27, sk["s"])
            c.px(sx0 + 2, 27, sk["o"])
            for sy in (28, 29):
                c.px(sx0 - 1, sy, sock["o"])
                c.px(sx0, sy, sock["l"])
                c.px(sx0 + 1, sy, sock["m"])
                c.px(sx0 + 2, sy, sock["o"])
        # Shoes
        c.hline(cx - 4, cx - 1, 30, shoe["m"])
        c.px(cx - 3, 30, shoe["l"])
        c.hline(cx, cx + 3, 30, shoe["s"])
        c.hline(cx - 4, cx - 1, 31, shoe["o"])
        c.hline(cx, cx + 3, 31, shoe["o"])
    else:
        # Trousers or Athletic Shorts with true walking stride support!
        l_shift = -1 if leg_pose == 1 else (1 if leg_pose == 2 else 0)
        r_shift = -1 if leg_pose == 2 else (1 if leg_pose == 1 else 0)
        # Waist band
        c.px(cx - 4, ly, bot["o"])
        c.hline(cx - 3, cx + 2, ly, bot["s"])
        c.px(cx + 3, ly, bot["o"])
        # Left leg (cx-3..cx-1) and Right leg (cx..cx+2)
        for side, (lx0, shift) in enumerate([(cx - 3, l_shift), (cx, r_shift)]):
            end_y = 29 + (0 if shift >= 0 else -1)
            for y in range(ly + 1, end_y + 1):
                is_skin = shorts and y >= 27
                pal = sk if is_skin else bot
                c.px(lx0 - 1 if side == 0 else lx0 + 3, y, pal["o"])
                for dx in range(3):
                    x = lx0 + dx
                    if shift > 0:
                        col = pal["s"]
                    elif dx == 0 and side == 0:
                        col = pal["l"]
                    elif dx == 2:
                        col = pal["s"]
                    else:
                        col = pal["m"]
                    c.px(x, y, col)
            # Center seam
            c.vline(cx - 1, ly + 2, 28, bot["o"])
            # Shoe at foot bottom
            sy = 30 + (0 if shift >= 0 else -1)
            c.px(lx0 - 1, sy, shoe["o"])
            c.px(lx0, sy, shoe["l"] if shift <= 0 else shoe["s"])
            c.px(lx0 + 1, sy, shoe["m"] if shift <= 0 else shoe["s"])
            c.px(lx0 + 2, sy, shoe["s"])
            c.px(lx0 + 3, sy, shoe["o"])
            c.hline(lx0 - 1, lx0 + 3, sy + 1, shoe["o"])

    # ── 2. TORSO (y = ty..23 — extends slightly from ty so chest rises smoothly on inhale!) ──
    torso_bot = 23
    # Neck shadow
    c.hline(cx - 2, cx + 1, ty, sk["s"])
    c.px(cx - 1, ty, sk["m"])
    c.px(cx, ty, sk["m"])

    # Main shirt body (width 8px: cx-4..cx+3)
    for y in range(ty + 1, torso_bot + 1):
        c.px(cx - 4, y, top["o"])
        c.px(cx + 3, y, top["o"])
        for x in range(cx - 3, cx + 3):
            if y == torso_bot:
                col = top["s"]
            elif x <= cx - 1:
                col = top["l"] if y <= ty + 3 else top["m"]
            elif x == cx + 2:
                col = top["s"]
            else:
                col = top["m"]
            c.px(x, y, col)

    # Collar detail
    c.px(cx - 2, ty + 1, top["l"])
    c.px(cx + 1, ty + 1, top["l"])
    c.hline(cx - 1, cx, ty + 1, sk["s"])

    # Sporty upper-chest yoke (SPBU white stripe, Coach Tegar orange shoulders)
    if yoke:
        for y in range(ty + 1, ty + 4):
            for x in range(cx - 3, cx + 3):
                c.px(x, y, yoke["l"] if x < cx else yoke["m"])

    # Batik vertical center placket (Ayah)
    if batik_stripe:
        bt = CLOTHS["batik"]
        for y in range(ty + 1, torso_bot + 1):
            c.px(cx - 1, y, bt["m"] if y % 2 == 0 else bt["l"])
            c.px(cx, y, bt["s"] if y % 2 == 0 else bt["m"])

    # Tie (Budi grey, Rian red, Pekerja blue)
    if tie:
        for y in range(ty + 2, torso_bot):
            c.px(cx - 1, y, tie["m"])
            c.px(cx, y, tie["s"])
        c.px(cx - 1, ty + 2, tie["l"])

    # OSIS pocket badge
    if osis_badge:
        c.px(cx + 1, ty + 3, (120, 134, 158))
        c.px(cx + 1, ty + 4, (192, 162, 72))

    # Open Jacket / Cardigan / Blazer / Vest overlay
    if jacket:
        for y in range(ty + 1, torso_bot + 1):
            c.px(cx - 4, y, jacket["o"])
            c.px(cx - 3, y, jacket["l"] if y <= ty + 4 else jacket["m"])
            c.px(cx - 2, y, jacket["m"])
            c.px(cx + 1, y, jacket["m"])
            c.px(cx + 2, y, jacket["s"])
            c.px(cx + 3, y, jacket["o"])
        if spec.get("hoodie_trim"):
            tr = CLOTHS["cyan"]
            c.vline(cx - 2, ty + 3, ty + 6, tr["m"])
            c.vline(cx + 1, ty + 3, ty + 6, tr["s"])

    # Apron overlay (Ibu terracotta, Ibu Sri cream)
    if apron:
        c.px(cx - 2, ty + 1, apron["m"])
        c.px(cx + 1, ty + 1, apron["s"])
        for y in range(ty + 2, torso_bot + 3):
            c.px(cx - 3, y, apron["o"])
            c.px(cx + 2, y, apron["o"])
            for x in range(cx - 2, cx + 2):
                col = apron["l"] if (x == cx - 2 and y < torso_bot) else (apron["s"] if y >= torso_bot + 1 or x == cx + 1 else apron["m"])
                c.px(x, y, col)
        c.hline(cx - 3, cx + 2, torso_bot + 3, apron["o"])

    # Olive Backpack Straps (Players)
    if backpack_straps:
        bp = CLOTHS["olive"]
        for y in range(ty + 1, ty + 6):
            c.px(cx - 3, y, bp["m"])
            c.px(cx + 2, y, bp["s"])

    # Gaming Headphones hanging around neck (Kak Riko)
    if headphones:
        hp = CLOTHS["cyan"]
        c.rect(cx - 3, ty + 1, cx - 2, ty + 2, (28, 32, 44))
        c.px(cx - 2, ty + 2, hp["l"])
        c.rect(cx + 1, ty + 1, cx + 2, ty + 2, (28, 32, 44))
        c.px(cx + 1, ty + 2, hp["l"])

    # Belt / Waist line
    if belt and not apron:
        c.hline(cx - 3, cx + 2, torso_bot, (52, 40, 32))
        c.px(cx - 1, torso_bot, (218, 184, 88))

    # ── 3. RELAXED ARMS & HANDS (Left x=cx-5..cx-4, Right x=cx+3..cx+4) ──
    sleeve_pal = jacket if jacket else (yoke if yoke and not long_sleeve else top)
    arm_l_dy = -1 if leg_pose == 2 else (1 if leg_pose == 1 else 0)
    arm_r_dy = -1 if leg_pose == 1 else (1 if leg_pose == 2 else (-1 if gesture == 1 else 0))

    for side, (ax, ady) in enumerate([(cx - 5, arm_l_dy), (cx + 4, arm_r_dy)]):
        outer_x = ax - 1 if side == 0 else ax + 1
        # Shoulder cap
        c.px(ax, ty + 1, sleeve_pal["o"])
        # Sleeve & forearm
        sleeve_end = ty + (6 if long_sleeve else 3)
        hand_end = min(24, ty + 7 + ady)
        for y in range(ty + 2, hand_end + 1):
            pal = sleeve_pal if y <= sleeve_end else sk
            c.px(outer_x, y, pal["o"])
            col = pal["l"] if (side == 0 and y < hand_end) else (pal["s"] if y == hand_end else pal["m"])
            c.px(ax, y, col)
        c.px(ax, hand_end + 1, sk["o"])

    # Small grocery tote bag on arm (Ibu Belanja)
    if tote_bag:
        bg = CLOTHS["beige"]
        c.rect(cx + 4, 21, cx + 6, 25, bg["o"])
        c.rect(cx + 5, 22, cx + 5, 24, bg["m"])
        c.px(cx + 5, 22, bg["l"])


def draw_player_back(c, cx, hy, ty, spec, leg_pose=0, hair_sway=0):
    """Crisp 2x pixel art back view of Player M/F with olive backpack & hair/ponytail."""
    sk = SKINS[spec["skin"]]
    hr = HAIRS[spec["hair_color"]]
    top = CLOTHS[spec["top"]]
    jacket = CLOTHS[spec["jacket"]]
    bot = CLOTHS[spec["bottom"]]
    shoe = CLOTHS[spec["shoe"]]
    bp = CLOTHS["olive"]
    is_female = spec["hair_style"] == "ponytail_side"

    # 1. Legs & Shoes (y=23..31)
    l_shift = -1 if leg_pose == 1 else (1 if leg_pose == 2 else 0)
    r_shift = -1 if leg_pose == 2 else (1 if leg_pose == 1 else 0)
    c.px(cx - 4, 23, bot["o"])
    c.hline(cx - 3, cx + 2, 23, bot["s"])
    c.px(cx + 3, 23, bot["o"])
    for side, (lx0, shift) in enumerate([(cx - 3, l_shift), (cx, r_shift)]):
        end_y = 29 + (0 if shift >= 0 else -1)
        for y in range(24, end_y + 1):
            c.px(lx0 - 1 if side == 0 else lx0 + 3, y, bot["o"])
            for dx in range(3):
                col = bot["s"] if shift > 0 or dx == 2 else bot["m"]
                c.px(lx0 + dx, y, col)
        c.vline(cx - 1, 25, 28, bot["o"])
        sy = 30 + (0 if shift >= 0 else -1)
        c.hline(lx0 - 1, lx0 + 3, sy, shoe["s"])
        c.px(lx0, sy, shoe["m"])
        c.px(lx0 - 1, sy, shoe["o"])
        c.px(lx0 + 3, sy, shoe["o"])
        c.hline(lx0 - 1, lx0 + 3, sy + 1, shoe["o"])

    # 2. Jacket/Back Torso + Arms
    for y in range(ty + 1, 24):
        c.px(cx - 4, y, jacket["o"])
        c.px(cx + 3, y, jacket["o"])
        c.hline(cx - 3, cx + 2, y, jacket["m"])
        c.px(cx + 2, y, jacket["s"])

    arm_l_dy = -1 if leg_pose == 2 else (1 if leg_pose == 1 else 0)
    arm_r_dy = -1 if leg_pose == 1 else (1 if leg_pose == 2 else 0)
    for side, (ax, ady) in enumerate([(cx - 5, arm_l_dy), (cx + 4, arm_r_dy)]):
        outer_x = ax - 1 if side == 0 else ax + 1
        c.px(ax, ty + 1, jacket["o"])
        hand_end = min(24, ty + 7 + ady)
        for y in range(ty + 2, hand_end + 1):
            pal = jacket if y <= ty + 6 else sk
            c.px(outer_x, y, pal["o"])
            c.px(ax, y, pal["m"] if side == 0 else pal["s"])
        c.px(ax, hand_end + 1, sk["o"])

    # 3. Olive Backpack (crisp rectangular rounded pack with pocket!)
    c.hline(cx - 3, cx + 2, ty + 1, bp["o"])
    for y in range(ty + 2, ty + 8):
        c.px(cx - 4, y, bp["o"])
        c.px(cx + 3, y, bp["o"])
        for x in range(cx - 3, cx + 3):
            if y == ty + 2:
                col = bp["l"]
            elif y == ty + 5:
                col = bp["o"]  # pocket seam
            elif y >= ty + 6:
                col = bp["s"] if x > cx else bp["m"]
            else:
                col = bp["l"] if x <= cx - 1 else bp["m"]
            c.px(x, y, col)
    c.hline(cx - 3, cx + 2, ty + 8, bp["o"])

    # 4. Back of Head (Full rounded hair dome + ears + female ponytail!)
    c.hline(cx - 3, cx + 2, hy, hr["o"])
    c.px(cx - 4, hy + 1, hr["o"])
    c.px(cx + 3, hy + 1, hr["o"])
    c.hline(cx - 3, cx + 2, hy + 1, hr["m"])
    c.hline(cx - 2, cx, hy + 1, hr["l"])
    for y in range(hy + 2, hy + 12):
        hw = 5 if hy + 3 <= y <= hy + 9 else 4
        c.px(cx - hw - 1, y, hr["o"])
        c.px(cx + hw, y, hr["o"])
        for x in range(cx - hw, cx + hw):
            if y == hy + 2 and cx - 3 <= x <= cx + 1:
                col = hr["l"]
            elif y == hy + 3 and cx - 4 <= x <= cx:
                col = hr["l"]
            elif y >= hy + 10 or x >= cx + hw - 2:
                col = hr["s"]
            else:
                col = hr["m"]
            c.px(x, y, col)
    # Ears peeking
    c.px(cx - 6, hy + 8, sk["o"])
    c.px(cx - 5, hy + 8, sk["s"])
    c.px(cx + 5, hy + 8, sk["o"])
    c.px(cx + 4, hy + 8, sk["s"])
    # Neck below hairline
    c.hline(cx - 3, cx + 2, hy + 12, hr["o"])
    c.hline(cx - 2, cx + 1, hy + 13, sk["s"])
    if is_female:
        # Adorable low ponytail tied with hairband at back-left!
        px0 = cx - 4 + hair_sway
        c.hline(px0, px0 + 2, hy + 10, (214, 92, 92))  # cute red/coral hair tie
        for y in range(hy + 11, hy + 16):
            c.px(px0 - 1, y, hr["o"])
            c.px(px0 + 3, y, hr["o"])
            c.px(px0, y, hr["l"] if y < hy + 13 else hr["m"])
            c.px(px0 + 1, y, hr["m"])
            c.px(px0 + 2, y, hr["s"])
        c.hline(px0, px0 + 2, hy + 16, hr["o"])


def draw_player_side_left(c, cx, hy, ty, spec, blink=False, stride=0):
    """
    Crisp Stardew Valley side profile facing LEFT! (Mirrored via flipX for Right).
    stride: 0 = idle, 1 = Stride A (near leg forward, near arm back), 2 = Stride B (far leg forward, near arm forward)
    """
    sk = SKINS[spec["skin"]]
    hr = HAIRS[spec["hair_color"]]
    top = CLOTHS[spec["top"]]
    jacket = CLOTHS[spec["jacket"]]
    bot = CLOTHS[spec["bottom"]]
    shoe = CLOTHS[spec["shoe"]]
    bp = CLOTHS["olive"]
    eye_col = spec.get("eye_color", (46, 30, 26))
    is_female = spec["hair_style"] == "ponytail_side"

    # ── 1. FAR ARM (behind torso when swinging forward in stride=1) ──
    if stride == 1:
        # Far arm swinging forward to the left
        c.rect(cx - 6, ty + 4, cx - 4, ty + 7, jacket["o"])
        c.px(cx - 5, ty + 5, jacket["s"])
        c.px(cx - 5, ty + 6, sk["s"])

    # ── 2. LEGS & SHOES (True distinct side stride A vs B!) ──
    if stride == 0:
        # Planted standing side profile
        for y in range(23, 30):
            c.px(cx - 3, y, bot["o"])
            c.px(cx - 2, y, bot["l"])
            c.px(cx - 1, y, bot["m"])
            c.px(cx, y, bot["m"])
            c.px(cx + 1, y, bot["s"])
            c.px(cx + 2, y, bot["o"])
        c.hline(cx - 4, cx + 2, 30, shoe["m"])
        c.px(cx - 4, 30, shoe["o"])
        c.px(cx - 3, 30, shoe["l"])
        c.px(cx + 2, 30, shoe["o"])
        c.hline(cx - 4, cx + 2, 31, shoe["o"])
    else:
        # True scissors stride: Far leg (darker) + Near leg (brighter) with clean stride gap!
        near_fwd = (stride == 1)
        legs = [
            # (is_near, x_foot_offset, y_foot_lift)
            (False, -3 if not near_fwd else 3, 0 if not near_fwd else -1),
            (True,  -3 if near_fwd else 3,     0 if near_fwd else -1),
        ]
        for is_near, fx, lift in legs:
            for step, y in enumerate(range(23, 30 + lift)):
                lx = cx - 1 + int(round(fx * (step / 5.5)))
                c.px(lx - 1, y, bot["o"])
                c.px(lx, y, bot["l"] if is_near else bot["s"])
                c.px(lx + 1, y, bot["m"] if is_near else bot["s"])
                c.px(lx + 2, y, bot["o"])
            sy = 30 + lift
            sx = cx - 1 + fx
            c.px(sx - 2, sy, shoe["o"])
            c.px(sx - 1, sy, shoe["l"] if is_near else shoe["s"])
            c.px(sx, sy, shoe["m"] if is_near else shoe["s"])
            c.px(sx + 1, sy, shoe["s"])
            c.px(sx + 2, sy, shoe["o"])
            c.hline(sx - 2, sx + 2, sy + 1, shoe["o"])

    # ── 3. BACKPACK on right (back side when facing left) ──
    for y in range(ty + 1, ty + 8):
        c.px(cx + 2, y, bp["o"])
        c.px(cx + 3, y, bp["m"] if y < ty + 6 else bp["s"])
        c.px(cx + 4, y, bp["l"] if y <= ty + 3 else bp["m"])
        c.px(cx + 5, y, bp["o"])
    c.hline(cx + 2, cx + 5, ty, bp["o"])
    c.hline(cx + 2, cx + 5, ty + 8, bp["o"])

    # ── 4. TORSO (Side view: cream shirt front on left, jacket covering side/back) ──
    for y in range(ty + 1, 24):
        c.px(cx - 4, y, top["o"])
        c.px(cx - 3, y, top["l"] if y < 21 else top["m"])
        c.px(cx - 2, y, jacket["o"])
        c.px(cx - 1, y, jacket["l"] if y < 20 else jacket["m"])
        c.px(cx, y, jacket["m"])
        c.px(cx + 1, y, jacket["s"])
        c.px(cx + 2, y, jacket["o"])

    # ── 5. NEAR ARM (distinct swing: neutral at center, back in stride 1, forward in stride 2!) ──
    arm_dx = 0 if stride == 0 else (2 if stride == 1 else -2)
    c.px(cx - 1, ty + 1, jacket["o"])
    c.px(cx, ty + 1, jacket["o"])
    for step, y in enumerate(range(ty + 2, ty + 8)):
        ax = cx - 1 + int(round(arm_dx * (step / 5.0)))
        pal = jacket if step <= 3 else sk
        c.px(ax - 1, y, pal["o"])
        c.px(ax, y, pal["l"])
        c.px(ax + 1, y, pal["m"])
        c.px(ax + 2, y, pal["o"])
    end_ax = cx - 1 + arm_dx
    c.hline(end_ax - 1, end_ax + 2, ty + 8, sk["o"])

    # ── 6. SIDE PROFILE HEAD (Cute Stardew nose bump, big side eye, hair volume & ponytail!) ──
    # Back hair & neck
    c.hline(cx - 3, cx + 2, hy, hr["o"])
    c.hline(cx - 4, cx + 3, hy + 1, hr["o"])
    c.hline(cx - 3, cx + 2, hy + 1, hr["m"])
    c.hline(cx - 2, cx, hy + 1, hr["l"])
    # Face interior facing LEFT (nose at cx-5, eye at cx-4..cx-3)
    for y in range(hy + 5, hy + 12):
        c.px(cx - 5, y, sk["o"])
        for x in range(cx - 4, cx + 2):
            c.px(x, y, sk["l"] if x <= cx - 3 else sk["m"])
    # Cute Stardew nose bump facing left at y = hy+9
    c.px(cx - 6, hy + 9, sk["o"])
    c.px(cx - 5, hy + 9, sk["l"])
    # Chin
    c.hline(cx - 4, cx + 1, hy + 12, sk["o"])
    c.hline(cx - 2, cx, hy + 13, sk["s"])
    # Expressive Side Eye (cx-4..cx-3, hy+8..hy+9) — rich iris + bright catchlight!
    if blink:
        c.hline(cx - 4, cx - 3, hy + 8, sk["s"])
        c.hline(cx - 4, cx - 3, hy + 9, sk["o"])
    else:
        iris_mid = (
            min(255, int(eye_col[0] * 1.45 + 24)),
            min(255, int(eye_col[1] * 1.45 + 18)),
            min(255, int(eye_col[2] * 1.45 + 18)),
        )
        c.px(cx - 4, hy + 8, eye_col)
        c.px(cx - 3, hy + 8, (252, 250, 248))
        c.px(cx - 4, hy + 9, eye_col)
        c.px(cx - 3, hy + 9, iris_mid)
    if is_female:
        c.px(cx - 3, hy + 10, (244, 152, 146))  # soft blush

    # Hair crown & side-sweep covering right/back half of head
    for y in range(hy + 2, hy + 6):
        c.px(cx - 5, y, hr["o"])
        c.px(cx + 4, y, hr["o"])
        for x in range(cx - 4, cx + 4):
            if y == hy + 2 and cx - 3 <= x <= cx + 1:
                col = hr["l"]
            elif y == hy + 3 and x in (cx - 3, cx - 2, cx + 1):
                col = hr["l"]
            elif x >= cx + 2:
                col = hr["s"]
            else:
                col = hr["m"]
            c.px(x, y, col)
    # Front bang tuft + back sideburn covering ear/nape
    c.px(cx - 5, hy + 6, hr["o"])
    c.px(cx - 4, hy + 6, hr["m"])
    for y in range(hy + 6, hy + 12):
        c.px(cx, y, hr["o"] if y == hy + 11 else hr["m"])
        c.px(cx + 1, y, hr["m"])
        c.px(cx + 2, y, hr["s"])
        c.px(cx + 3, y, hr["s"] if y < hy + 10 else hr["o"])
        c.px(cx + 4, y, hr["o"] if y < hy + 10 else (0, 0, 0))
        if y >= hy + 10:
            c.clear_px(cx + 4, y)
    # Ear peeking cleanly
    c.px(cx, hy + 8, sk["m"])
    c.px(cx, hy + 9, sk["s"])
    if is_female:
        # Ponytail trailing behind right side of head!
        c.px(cx + 4, hy + 9, (214, 92, 92))
        for y in range(hy + 9, hy + 15):
            c.px(cx + 5, y, hr["m"] if y < hy + 13 else hr["s"])
            c.px(cx + 6, y, hr["o"])
            c.px(cx + 4, y + 1, hr["s"])
        c.px(cx + 5, hy + 15, hr["o"])


# ─────────────────────────────────────────────────────────────────────────────
# CRISP 2x PIXEL SCOOTER RIDER (3 cols x 2 rows = 144x128, 48x64/frame)
# ─────────────────────────────────────────────────────────────────────────────
def draw_rider_frame(spec, direction, bounce=0):
    """Logical 24x32 crisp 2x pixel retro scooter + matching Player M/F rider."""
    c = PxCanvas(24, 32)
    cx = 12
    sc = CLOTHS["denim"]     # classic retro blue scooter
    sc_tr = CLOTHS["cream"]  # cream footboard/seat trim
    tire = CLOTHS["charcoal"]
    hl = CLOTHS["yellow"]
    by = -bounce  # chassis/rider lifts 1px on engine vibration frame, wheels stay grounded!

    if direction == "down":
        # Rear/front wheel planted at y=25..31
        c.rect(cx - 2, 26, cx + 1, 31, tire["o"])
        c.rect(cx - 1, 27, cx, 30, tire["m"])
        # Rider legs behind shield
        bot = CLOTHS[spec["bottom"]]
        c.rect(cx - 5, 22 + by, cx - 3, 27 + by, bot["o"])
        c.px(cx - 4, 24 + by, bot["m"])
        c.rect(cx + 2, 22 + by, cx + 4, 27 + by, bot["o"])
        c.px(cx + 3, 24 + by, bot["s"])
        # Scooter front shield
        c.hline(cx - 4, cx + 3, 18 + by, sc["o"])
        for y in range(19 + by, 27 + by):
            c.px(cx - 5, y, sc["o"])
            c.px(cx + 4, y, sc["o"])
            c.hline(cx - 4, cx + 3, y, sc["l"] if y < 22 + by else sc["m"])
            c.px(cx + 3, y, sc["s"])
        c.hline(cx - 4, cx + 3, 27 + by, sc["o"])
        # Headlight gleam
        c.rect(cx - 2, 19 + by, cx + 1, 21 + by, sc["o"])
        c.rect(cx - 1, 20 + by, cx, 20 + by, hl["l"] if bounce else hl["m"])
        # Handlebars + side mirrors + hands
        c.hline(cx - 7, cx + 6, 17 + by, tire["o"])
        c.hline(cx - 6, cx + 5, 16 + by, sc["m"])
        c.px(cx - 6, 14 + by, tire["o"])
        c.px(cx - 6, 15 + by, (190, 218, 240))
        c.px(cx + 5, 14 + by, tire["o"])
        c.px(cx + 5, 15 + by, (190, 218, 240))
        sk = SKINS[spec["skin"]]
        c.rect(cx - 6, 16 + by, cx - 5, 17 + by, sk["m"])
        c.rect(cx + 4, 16 + by, cx + 5, 17 + by, sk["s"])
        # Rider upper torso & head
        top = CLOTHS[spec["top"]]
        jk = CLOTHS[spec["jacket"]]
        for y in range(13 + by, 17 + by):
            c.px(cx - 4, y, jk["o"])
            c.px(cx - 3, y, jk["m"])
            c.hline(cx - 2, cx + 1, y, top["l"])
            c.px(cx + 2, y, jk["s"])
            c.px(cx + 3, y, jk["o"])
        draw_head_front(c, cx, 1 + by, spec, blink=False)

    elif direction == "up":
        # Wheel planted
        c.rect(cx - 2, 26, cx + 1, 31, tire["o"])
        c.rect(cx - 1, 27, cx, 30, tire["m"])
        # Rear scooter body + red taillight
        for y in range(19 + by, 27 + by):
            c.px(cx - 5, y, sc["o"])
            c.px(cx + 4, y, sc["o"])
            c.hline(cx - 4, cx + 3, y, sc["m"])
            c.px(cx + 3, y, sc["s"])
        c.hline(cx - 4, cx + 3, 27 + by, sc["o"])
        c.rect(cx - 2, 21 + by, cx + 1, 22 + by, CLOTHS["red"]["m"])
        # Handlebars
        c.hline(cx - 6, cx + 5, 16 + by, tire["o"])
        # Rider back (head + olive backpack!)
        draw_player_back(c, cx, 1 + by, 13 + by, spec, leg_pose=0)
        # Re-stamp scooter rear body cleanly over lower legs
        for y in range(21 + by, 27 + by):
            c.px(cx - 5, y, sc["o"])
            c.px(cx + 4, y, sc["o"])
            c.hline(cx - 4, cx + 3, y, sc["m"])
            c.px(cx + 3, y, sc["s"])
        c.rect(cx - 2, 22 + by, cx + 1, 23 + by, CLOTHS["red"]["l"] if bounce else CLOTHS["red"]["m"])
        c.rect(cx - 2, 27, cx + 1, 31, tire["o"])
        c.rect(cx - 1, 28, cx, 30, tire["m"])

    else:  # left (mirrored via flipX for right)
        # Front wheel (left) & Rear wheel (right) planted on ground y=26..31
        for wx in (cx - 7, cx + 5):
            c.hline(wx - 1, wx + 1, 26, tire["o"])
            c.rect(wx - 2, 27, wx + 2, 30, tire["o"])
            c.rect(wx - 1, 27, wx + 1, 30, tire["m"])
            c.px(wx, 28, (186, 192, 206))  # hubcap
            c.hline(wx - 1, wx + 1, 31, tire["o"])
        # Rider side body sitting slightly higher
        draw_player_side_left(c, cx + 1, 1 + by, 13 + by, spec, blink=False, stride=0)
        # Clear lower walking legs below seat so scooter covers them cleanly
        for y in range(24, 32):
            for x in range(cx - 3, cx + 5):
                if not (cx - 9 <= x <= cx - 5 or cx + 3 <= x <= cx + 7):
                    c.clear_px(x, y)
        # Scooter side chassis & rear fender
        for y in range(22 + by, 27 + by):
            c.hline(cx - 6, cx + 7, y, sc["m"])
            c.px(cx - 7, y, sc["o"])
            c.px(cx + 8, y, sc["o"])
        c.hline(cx - 6, cx + 7, 22 + by, sc["l"])
        c.hline(cx - 6, cx + 7, 27 + by, sc["o"])
        # Front curved leg shield & headlight + handlebar/mirror on left
        for y in range(16 + by, 25 + by):
            c.px(cx - 7, y, sc["o"])
            c.px(cx - 6, y, sc["l"])
            c.px(cx - 5, y, sc["m"])
            c.px(cx - 4, y, sc["o"])
        # Handlebar & mirror + rider arm reaching forward to grip!
        c.rect(cx - 7, 14 + by, cx - 5, 15 + by, tire["o"])
        c.px(cx - 6, 13 + by, (190, 218, 240))
        jk = CLOTHS[spec["jacket"]]
        sk = SKINS[spec["skin"]]
        c.hline(cx - 5, cx - 1, 16 + by, jk["m"])
        c.hline(cx - 5, cx - 1, 17 + by, jk["o"])
        c.px(cx - 5, 16 + by, sk["m"])
        c.px(cx - 8, 17 + by, hl["o"])
        c.px(cx - 7, 17 + by, hl["l"] if bounce else hl["m"])
        c.px(cx - 7, 18 + by, hl["l"])
        # Seat cushion
        c.hline(cx - 1, cx + 6, 21 + by, (64, 44, 34))
        c.hline(cx, cx + 5, 20 + by, (96, 68, 52))
        # Rider leg bent on footboard
        bot = CLOTHS[spec["bottom"]]
        shoe = CLOTHS[spec["shoe"]]
        c.rect(cx - 4, 21 + by, cx - 1, 25 + by, bot["m"])
        c.px(cx - 4, 25 + by, shoe["m"])
        c.px(cx - 3, 25 + by, shoe["o"])
        # Re-stamp wheels cleanly on top
        for wx in (cx - 7, cx + 5):
            c.hline(wx - 1, wx + 1, 26, tire["o"])
            c.rect(wx - 2, 27, wx + 2, 30, tire["o"])
            c.rect(wx - 1, 27, wx + 1, 30, tire["m"])
            c.px(wx, 28, (186, 192, 206))
            c.hline(wx - 1, wx + 1, 31, tire["o"])

    return c.to_pil_2x()


# ─────────────────────────────────────────────────────────────────────────────
# BUILD FULL 5x3 PLAYER SPRITESHEET (240x192, 48x64/frame)
# ─────────────────────────────────────────────────────────────────────────────
def build_player_sheet(spec):
    """
    5 cols x 3 rows (48x64 each -> 240x192 total):
      Row 0 (Down):  0=Idle, 1=Inhale, 2=Blink, 3=WalkLeft, 4=WalkRight
      Row 1 (Up):    5=Idle, 6=Inhale, 7=HairSway, 8=WalkLeft, 9=WalkRight
      Row 2 (Left): 10=Idle, 11=Inhale, 12=Blink, 13=StrideA, 14=StrideB
    """
    sheet = Image.new("RGBA", (48 * 5, 64 * 3), (0, 0, 0, 0))
    cx = 12

    # Row 0: Down
    down_cfg = [
        (2, 15, False, 0),  # 0: Idle
        (1, 14, False, 0),  # 1: Inhale (chest & head rise 1 logical px, feet planted!)
        (2, 15, True,  0),  # 2: Blink
        (1, 14, False, 1),  # 3: Walk Left Step (with 1px natural stride lift)
        (1, 14, False, 2),  # 4: Walk Right Step
    ]
    for col, (hy, ty, blink, lp) in enumerate(down_cfg):
        c = PxCanvas(24, 32)
        draw_body_front(c, cx, ty, spec, leg_pose=lp)
        draw_head_front(c, cx, hy, spec, blink=blink)
        sheet.paste(c.to_pil_2x(), (col * 48, 0))

    # Row 1: Up
    up_cfg = [
        (2, 15, 0, 0),   # 5: Idle Back
        (1, 14, 0, 0),   # 6: Inhale Back
        (2, 15, 0, 1),   # 7: Hair Sway Back
        (1, 14, 1, 0),   # 8: Walk Left Back
        (1, 14, 2, 1),   # 9: Walk Right Back
    ]
    for col, (hy, ty, lp, sway) in enumerate(up_cfg):
        c = PxCanvas(24, 32)
        draw_player_back(c, cx, hy, ty, spec, leg_pose=lp, hair_sway=sway)
        sheet.paste(c.to_pil_2x(), (col * 48, 64))

    # Row 2: Left (mirrored via flipX for Right)
    left_cfg = [
        (2, 15, False, 0),  # 10: Idle Left
        (1, 14, False, 0),  # 11: Inhale Left
        (2, 15, True,  0),  # 12: Blink Left
        (1, 14, False, 1),  # 13: Stride A
        (1, 14, False, 2),  # 14: Stride B (true opposite!)
    ]
    for col, (hy, ty, blink, st) in enumerate(left_cfg):
        c = PxCanvas(24, 32)
        draw_player_side_left(c, cx, hy, ty, spec, blink=blink, stride=st)
        sheet.paste(c.to_pil_2x(), (col * 48, 128))

    return sheet


# ─────────────────────────────────────────────────────────────────────────────
# BUILD FULL 4-FRAME ANIMATED NPC SPRITESHEET (128x64, 32x64/frame)
# ─────────────────────────────────────────────────────────────────────────────
def build_npc_4frame_sheet(spec):
    """
    4 cols x 1 row (32x64 each -> 128x64 total):
      Frame 0: Neutral Idle
      Frame 1: Inhale (Breathing Up — head & upper torso lift 1 logical px, feet planted!)
      Frame 2: Blink (Relaxed neutral + soft closed eyelids!)
      Frame 3: Lively Micro-Gesture (subtle hand poise / gaze / smile!)
    """
    sheet = Image.new("RGBA", (32 * 4, 64), (0, 0, 0, 0))
    cx = 8
    gaze_dir = spec.get("idle_gaze", 0)

    frames_cfg = [
        (2, 15, False, 0, 0, False),          # Frame 0: Neutral Idle
        (1, 14, False, 0, 0, False),          # Frame 1: Inhale (Breathing!)
        (2, 15, True,  0, 0, False),          # Frame 2: Blink
        (2, 15, False, gaze_dir, 1, True),    # Frame 3: Subtle Micro-Gesture / Warm Smile
    ]
    for idx, (hy, ty, blink, gaze, gest, smile) in enumerate(frames_cfg):
        c = PxCanvas(16, 32)
        draw_body_front(c, cx, ty, spec, leg_pose=0, gesture=gest)
        draw_head_front(c, cx, hy, spec, blink=blink, gaze=gaze, smile_boost=smile)
        sheet.paste(c.to_pil_2x(), (idx * 32, 0))

    return sheet


# ─────────────────────────────────────────────────────────────────────────────
# CHARACTER DEFINITIONS (100% Portrait-Matched!)
# ─────────────────────────────────────────────────────────────────────────────
PLAYER_M_SPEC = {
    "skin": "warm", "hair_color": "espresso", "hair_style": "short_messy",
    "eye_color": (56, 34, 24), "top": "cream", "jacket": "navy",
    "bottom": "denim", "shoe": "brown", "long_sleeve": True,
    "backpack_straps": True, "belt": True,
}

PLAYER_F_SPEC = {
    "skin": "fair", "hair_color": "chestnut", "hair_style": "ponytail_side",
    "eye_color": (74, 42, 28), "blush": True, "top": "cream", "jacket": "beige",
    "bottom": "denim", "shoe": "brown", "long_sleeve": True,
    "backpack_straps": True, "belt": True,
}

NPC_SPECS = {
    # ── 12 Canonical Main NPCs ──
    "npc_ibu": {
        "skin": "fair", "hair_color": "black", "hair_style": "bun",
        "eye_color": (44, 30, 26), "blush": True, "top": "cream",
        "apron": "terracotta", "bottom": "denim", "shoe": "brown",
        "long_sleeve": True, "idle_gaze": 0,
    },
    "npc_ayah": {
        "skin": "tan", "hair_color": "ayah_hair", "hair_style": "elder_parted",
        "eye_color": (38, 28, 24), "mustache": True, "eyebrows": True,
        "top": "navy", "batik_stripe": True, "bottom": "charcoal",
        "shoe": "brown", "long_sleeve": True, "belt": True, "idle_gaze": 0,
    },
    "npc_budi": {
        "skin": "warm", "hair_color": "warmbrn", "hair_style": "spiky",
        "eye_color": (64, 38, 24), "top": "white", "tie": "grey_sma",
        "osis_badge": True, "bottom": "grey_sma", "shoe": "charcoal",
        "belt": True, "idle_gaze": 1,
    },
    "npc_siti": {
        "skin": "fair", "hair_color": "charcoal", "hair_style": "bob",
        "hairclip": "yellow", "eye_color": (52, 34, 30), "blush": True,
        "top": "white", "jacket": "beige", "bottom": "grey_sma",
        "skirt": True, "shoe": "charcoal", "long_sleeve": True, "idle_gaze": -1,
    },
    "npc_penjual_kantin": {
        "skin": "warm", "hair_color": "espresso", "hijab": "sage",
        "eye_color": (50, 32, 24), "blush": True, "top": "batik",
        "apron": "cream", "bottom": "brown", "long_skirt": True,
        "shoe": "brown", "long_sleeve": True, "idle_gaze": 0,
    },
    "npc_kasir_minimarket": {
        "skin": "warm", "hair_color": "espresso", "hair_style": "short_messy",
        "eye_color": (58, 36, 26), "top": "blue", "tie": "red",
        "osis_badge": True, "bottom": "grey_sma", "shoe": "charcoal",
        "belt": True, "idle_gaze": 1,
    },
    "npc_penjaga_kosmetik": {
        "skin": "fair", "hair_color": "caramel", "hair_style": "long_wavy",
        "eye_color": (72, 46, 34), "blush": True, "top": "white",
        "jacket": "pink", "bottom": "charcoal", "long_skirt": True,
        "shoe": "brown", "long_sleeve": True, "idle_gaze": 0,
    },
    "npc_petugas_spbu": {
        "skin": "tan", "hair_color": "black", "hair_style": "short_neat",
        "cap": "red", "eye_color": (42, 28, 24), "top": "red",
        "yoke": "white", "bottom": "navy", "shoe": "charcoal",
        "belt": True, "idle_gaze": 1,
    },
    "npc_penjaga_game": {
        "skin": "fair", "hair_color": "black", "hair_style": "spiky",
        "eye_color": (38, 36, 48), "top": "darktee", "jacket": "hoodie",
        "hoodie_trim": True, "headphones": True, "bottom": "charcoal",
        "shoe": "navy", "long_sleeve": True, "idle_gaze": -1,
    },
    "npc_pak_anto": {
        "skin": "tan", "hair_color": "saltpep", "hair_style": "elder_parted",
        "eye_color": (40, 30, 26), "mustache": True, "eyebrows": True,
        "top": "slate", "osis_badge": True, "bottom": "charcoal",
        "shoe": "brown", "belt": True, "idle_gaze": 1,
    },
    "npc_coach_tegar": {
        "skin": "tan", "hair_color": "espresso", "hair_style": "short_neat",
        "cap": "navy", "eye_color": (48, 30, 22), "eyebrows": True,
        "top": "navy", "yoke": "orange", "bottom": "charcoal",
        "shoe": "orange", "belt": True, "idle_gaze": 0,
    },
    "npc_ustadz_farhan": {
        "skin": "warm", "hair_color": "espresso", "hair_style": "short_neat",
        "peci": "white", "beard": True, "eye_color": (46, 30, 24),
        "top": "cream", "bottom": "charcoal", "shoe": "brown",
        "long_sleeve": True, "idle_gaze": 0,
    },

    # ── 6 Ambient School Students (SMA Putih-Abu Diverse Styles) ──
    "npc_siswa_1": {
        "skin": "warm", "hair_color": "black", "hair_style": "short_messy",
        "eye_color": (40, 28, 26), "top": "white", "tie": "grey_sma",
        "osis_badge": True, "bottom": "grey_sma", "shoe": "charcoal", "belt": True,
    },
    "npc_siswa_2": {
        "skin": "fair", "hair_color": "black", "hair_style": "long_wavy",
        "eye_color": (46, 32, 30), "blush": True, "top": "white",
        "tie": "grey_sma", "bottom": "grey_sma", "skirt": True, "shoe": "charcoal",
    },
    "npc_siswa_3": {
        "skin": "warm", "hair_color": "espresso", "hijab": "white",
        "eye_color": (52, 34, 28), "blush": True, "top": "white",
        "osis_badge": True, "bottom": "grey_sma", "long_skirt": True,
        "shoe": "charcoal", "long_sleeve": True,
    },
    "npc_siswa_4": {
        "skin": "tan", "hair_color": "espresso", "hair_style": "short_neat",
        "glasses": True, "eye_color": (44, 30, 24), "top": "white",
        "jacket": "navy", "bottom": "grey_sma", "shoe": "charcoal", "belt": True,
    },
    "npc_siswa_5": {
        "skin": "fair", "hair_color": "chestnut", "hair_style": "bob",
        "hairclip": "pink", "eye_color": (68, 42, 30), "blush": True,
        "top": "white", "jacket": "skyblue", "bottom": "grey_sma",
        "skirt": True, "shoe": "brown", "long_sleeve": True,
    },
    "npc_siswa_6": {
        "skin": "warm", "hair_color": "warmbrn", "hair_style": "spiky",
        "eye_color": (56, 34, 24), "top": "white", "jacket": "olive",
        "bottom": "grey_sma", "shoe": "brown", "belt": True,
    },

    # ── 10 Time-Scheduled Ambient Citizens (Masjid, Mini Mart, Gym, Arcade, Town) ──
    "npc_warga_bapak_peci": {
        "skin": "tan", "hair_color": "saltpep", "hair_style": "short_neat",
        "peci": "charcoal", "mustache": True, "eye_color": (42, 30, 24),
        "top": "white", "bottom": "emerald", "sarung": True,
        "shoe": "brown", "long_sleeve": True,
    },
    "npc_warga_ibu_mukena": {
        "skin": "fair", "hair_color": "espresso", "mukena": True,
        "eye_color": (46, 30, 26), "blush": True, "top": "white",
        "bottom": "white", "shoe": "brown",
    },
    "npc_warga_pemuda_koko": {
        "skin": "warm", "hair_color": "black", "hair_style": "short_neat",
        "peci": "navy", "eye_color": (44, 30, 26), "top": "skyblue",
        "bottom": "charcoal", "shoe": "brown", "long_sleeve": True,
    },
    "npc_warga_ibu_belanja": {
        "skin": "warm", "hair_color": "espresso", "hijab": "rose",
        "eye_color": (50, 34, 28), "blush": True, "top": "pink",
        "bottom": "charcoal", "long_skirt": True, "shoe": "brown",
        "long_sleeve": True, "tote_bag": True,
    },
    "npc_warga_bapak_belanja": {
        "skin": "tan", "hair_color": "espresso", "hair_style": "short_neat",
        "eyebrows": True, "eye_color": (44, 28, 22), "top": "beige",
        "bottom": "denim", "shoe": "brown", "belt": True,
    },
    "npc_warga_gym_pria": {
        "skin": "tan", "hair_color": "black", "hair_style": "spiky",
        "headband": "red", "eye_color": (42, 28, 24), "top": "blue",
        "yoke": "white", "bottom": "charcoal", "shorts": True, "shoe": "white",
    },
    "npc_warga_gym_wanita": {
        "skin": "fair", "hair_color": "chestnut", "hair_style": "ponytail_high",
        "eye_color": (66, 40, 28), "blush": True, "top": "coral",
        "bottom": "charcoal", "shoe": "white",
    },
    "npc_warga_remaja_gamer": {
        "skin": "warm", "hair_color": "black", "hair_style": "spiky",
        "eye_color": (44, 32, 34), "top": "charcoal", "jacket": "red",
        "bottom": "charcoal", "shoe": "red", "long_sleeve": True,
    },
    "npc_warga_mahasiswi": {
        "skin": "fair", "hair_color": "caramel", "hair_style": "long_wavy",
        "eye_color": (68, 44, 32), "blush": True, "top": "white",
        "jacket": "lavender", "bottom": "navy", "skirt": True,
        "shoe": "brown", "long_sleeve": True,
    },
    "npc_warga_pekerja": {
        "skin": "warm", "hair_color": "charcoal", "hair_style": "short_neat",
        "eye_color": (42, 30, 28), "top": "white", "tie": "blue",
        "bottom": "charcoal", "shoe": "charcoal", "belt": True, "long_sleeve": True,
    },
}


def build_all():
    CHAR_DIR.mkdir(parents=True, exist_ok=True)
    NPC_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Players (5x3 = 240x192, 48x64 per frame)
    pm = build_player_sheet(PLAYER_M_SPEC)
    pf = build_player_sheet(PLAYER_F_SPEC)
    pm.save(CHAR_DIR / "char_player_m_casual.png")
    pf.save(CHAR_DIR / "char_player_f_casual.png")

    # 2. Riders (3x2 = 144x128, 48x64 per frame: row 0 normal, row 1 idle engine bounce)
    for fn, sp in [("char_rider_m.png", PLAYER_M_SPEC), ("char_rider_f.png", PLAYER_F_SPEC)]:
        rs = Image.new("RGBA", (48 * 3, 64 * 2), (0, 0, 0, 0))
        for row, bounce in enumerate([0, 1]):
            for col, d in enumerate(["down", "up", "left"]):
                rs.paste(draw_rider_frame(sp, d, bounce=bounce), (col * 48, row * 64))
        rs.save(CHAR_DIR / fn)

    # 3. All 28 Individual Animated 4-Frame NPC Spritesheets (128x64, 32x64 per frame)
    npc_frame0 = {}
    for npc_id, spec in NPC_SPECS.items():
        sheet = build_npc_4frame_sheet(spec)
        sheet.save(NPC_DIR / f"{npc_id}.png")
        npc_frame0[npc_id] = sheet.crop((0, 0, 32, 64))

    # Keep npc_budi_v6 synced with npc_budi
    (NPC_DIR / "npc_budi_v6.png").write_bytes((NPC_DIR / "npc_budi.png").read_bytes())

    # 4. Update legacy multi-NPC sheets cleanly using Frame 0 of the new crisp sprites
    def save_strip(filename, keys):
        strip = Image.new("RGBA", (32 * len(keys), 64), (0, 0, 0, 0))
        for i, k in enumerate(keys):
            strip.paste(npc_frame0[k], (i * 32, 0))
        strip.save(NPC_DIR / filename)

    save_strip("npc_sheet_family.png", ["npc_ibu", "npc_ayah"])
    save_strip("npc_sheet_friends.png", ["npc_budi", "npc_siti"])
    save_strip("npc_sheet_vendors.png", [
        "npc_penjual_kantin", "npc_kasir_minimarket", "npc_penjaga_kosmetik",
        "npc_petugas_spbu", "npc_penjaga_game",
    ])
    # npc_sheet_budi_v6: 3 frames (idle, inhale, blink)
    budi_3 = Image.open(NPC_DIR / "npc_budi.png").crop((0, 0, 96, 64))
    budi_3.save(NPC_DIR / "npc_sheet_budi_v6.png")

    # 5. Measure pixel purity & color counts!
    def check_purity(path):
        im = Image.open(path).convert("RGBA")
        w, h = im.size
        px = im.load()
        same = tot = 0
        for y in range(0, h - 1, 2):
            for x in range(0, w - 1, 2):
                a = px[x, y]
                if a[3] > 0:
                    tot += 1
                    if px[x + 1, y] == a and px[x, y + 1] == a and px[x + 1, y + 1] == a:
                        same += 1
        colors = len(set(im.getdata()))
        return (same / tot * 100.0 if tot else 100.0), colors

    pm_p, pm_c = check_purity(CHAR_DIR / "char_player_m_casual.png")
    pf_p, pf_c = check_purity(CHAR_DIR / "char_player_f_casual.png")
    budi_p, budi_c = check_purity(NPC_DIR / "npc_budi.png")
    print(f"BUILT v8.6 STARDEW x CITAMPI CHARACTERS!")
    print(f"  Player M: 2x2_purity={pm_p:.1f}%, colors={pm_c} (was 19.7%, 3088 colors!)")
    print(f"  Player F: 2x2_purity={pf_p:.1f}%, colors={pf_c} (was 0.4%, 4978 colors!)")
    print(f"  NPC Budi: 2x2_purity={budi_p:.1f}%, colors={budi_c} (was 13.6%, 331 colors!)")
    print(f"  Total NPC 4-frame animated spritesheets built: {len(NPC_SPECS)}")

    # 6. Render high-resolution visual QA contact sheet in scratch/
    qa = Image.new("RGBA", (1760, 1460), (242, 234, 214, 255))
    draw = ImageDraw.Draw(qa)
    draw.text((16, 10), "v8.6 PLAYER M & F (5x3: Idle, Inhale, Blink, WalkL, WalkR) + RIDERS (3x2) [2x view]", fill=(20, 20, 35, 255))

    pm2 = pm.resize((pm.width * 2, pm.height * 2), Image.Resampling.NEAREST)
    pf2 = pf.resize((pf.width * 2, pf.height * 2), Image.Resampling.NEAREST)
    rm = Image.open(CHAR_DIR / "char_rider_m.png")
    rf = Image.open(CHAR_DIR / "char_rider_f.png")
    rm2 = rm.resize((rm.width * 2, rm.height * 2), Image.Resampling.NEAREST)
    rf2 = rf.resize((rf.width * 2, rf.height * 2), Image.Resampling.NEAREST)

    qa.alpha_composite(pm2, (16, 36))
    qa.alpha_composite(pf2, (520, 36))
    qa.alpha_composite(rm2, (1030, 36))
    qa.alpha_composite(rf2, (1340, 36))

    # Show 4-frame breathing sequence close-up (3x) for 4 iconic NPCs (Ibu, Budi, Ustadz, Mukena)
    draw.text((1030, 310), "4-FRAME IDLE BREATHING CLOSE-UP (Idle | Inhale | Blink | Micro-Gesture)", fill=(150, 25, 25, 255))
    for i, nid in enumerate(["npc_ibu", "npc_budi", "npc_ustadz_farhan"]):
        im = Image.open(NPC_DIR / f"{nid}.png")
        im2 = im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
        y0 = 335 + i * 140
        draw.rectangle([1030, y0, 1030 + 260, y0 + 132], fill=(224, 214, 192, 255), outline=(170, 160, 140, 255))
        qa.alpha_composite(im2, (1032, y0 + 2))
        draw.text((1300, y0 + 50), nid, fill=(30, 30, 45, 255))

    # Put Stardew reference right beside it for side-by-side quality comparison!
    ref2_path = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/.user_uploaded/media_1797826622420_8474fae2.png")
    if ref2_path.exists():
        r2 = Image.open(ref2_path).convert("RGBA")
        r2s = r2.resize((260, int(r2.height * 260 / r2.width)), Image.Resampling.NEAREST)
        qa.alpha_composite(r2s, (1470, 335))
        draw.text((1470, 335 + r2s.height + 4), "REF: Stardew Valley", fill=(150, 20, 20, 255))

    # Bottom grid: ALL 28 NPCs (Frame 0 + Frame 1 side-by-side at 2x so we inspect every face & breath!)
    draw.text((16, 440), "ALL 28 NEW STARDEW x CITAMPI NPCs (Idle + Inhale frames shown at 2x)", fill=(20, 20, 35, 255))
    cols = 7
    cw, ch = 142, 168
    for idx, npc_id in enumerate(NPC_SPECS.keys()):
        im = Image.open(NPC_DIR / f"{npc_id}.png").crop((0, 0, 64, 64))  # Idle + Inhale side by side
        im2 = im.resize((128, 128), Image.Resampling.NEAREST)
        r, c_i = divmod(idx, cols)
        x = 16 + c_i * cw
        y = 468 + r * ch
        draw.rectangle([x, y, x + 132, y + 134], fill=(224, 214, 192, 255), outline=(170, 160, 140, 255))
        qa.alpha_composite(im2, (x + 2, y + 3))
        draw.text((x + 4, y + 138), npc_id.replace("npc_", "")[:20], fill=(25, 25, 40, 255))

    # Also add bottom-right showcase of Player M & F at 4x
    pm_f0 = pm.crop((0, 0, 48, 64)).resize((48 * 4, 64 * 4), Image.Resampling.NEAREST)
    pf_f0 = pf.crop((0, 0, 48, 64)).resize((48 * 4, 64 * 4), Image.Resampling.NEAREST)
    qa.alpha_composite(pm_f0, (1040, 790))
    qa.alpha_composite(pf_f0, (1260, 790))
    draw.text((1080, 1055), "Player M (4x)", fill=(20, 20, 35, 255))
    draw.text((1300, 1055), "Player F (4x)", fill=(20, 20, 35, 255))

    out_qa = SCRATCH / "v86_characters_qa.png"
    qa.save(out_qa)
    print("Saved visual QA sheet:", out_qa)


if __name__ == "__main__":
    build_all()
