#!/usr/bin/env python3
"""
tools/build_v75_expressions.py — Generate 5 calibrated anime dialogue expressions
(neutral, happy, proud, surprised, thinking) for all 14 characters in assets/portraits/expressions/.

Uses per-character calibrated facial landmarks, seamless skin-tone sampling & blending,
4x supersampled anti-aliased anime linework, and produces a full 14x5 visual QA contact sheet.
"""

import os
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

PDIR = "/home/abarox/Desktop/prototipe web statis game/game/assets/portraits"
OUT_DIR = os.path.join(PDIR, "expressions")
QA_DIR = "/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25/scratch"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)

# Calibrated exact landmarks on 384x512 portraits (from v75_face_calib_grid.png):
# lx, ly: left eye center | rx, ry: right eye center | mx, my: mouth center
# mw: mouth half-width | ew: eye half-width | eh: eye half-height | cheek_y | side: emote side
# mustache: protect area above mouth (e.g. Ayah, Pak Anto)
LANDMARKS = {
    "ayah":             dict(lx=137, ly=134, rx=193, ry=134, mx=164, my=191, mw=16, ew=14, eh=10, cheek_y=156, side="right", ex=252, ey=74,  mustache=True),
    "coach_tegar":      dict(lx=154, ly=135, rx=200, ry=135, mx=178, my=173, mw=17, ew=13, eh=11, cheek_y=154, side="right", ex=252, ey=78,  mustache=False),
    "ibu":              dict(lx=155, ly=135, rx=202, ry=135, mx=180, my=178, mw=15, ew=13, eh=11, cheek_y=155, side="right", ex=252, ey=78,  mustache=False),
    "kasir_minimarket": dict(lx=148, ly=136, rx=198, ry=136, mx=174, my=176, mw=16, ew=13, eh=11, cheek_y=156, side="right", ex=250, ey=74,  mustache=False),
    "pak_anto":         dict(lx=146, ly=128, rx=198, ry=128, mx=172, my=181, mw=15, ew=13, eh=10, cheek_y=150, side="right", ex=250, ey=70,  mustache=True),
    "penjaga_game":     dict(lx=138, ly=142, rx=188, ry=142, mx=162, my=188, mw=15, ew=15, eh=15, cheek_y=162, side="right", ex=246, ey=78,  mustache=False),
    "penjaga_kosmetik": dict(lx=154, ly=133, rx=198, ry=133, mx=176, my=176, mw=14, ew=14, eh=13, cheek_y=154, side="right", ex=254, ey=74,  mustache=False),
    "penjual_kantin":   dict(lx=154, ly=131, rx=200, ry=131, mx=177, my=176, mw=15, ew=14, eh=12, cheek_y=152, side="right", ex=254, ey=72,  mustache=False),
    "petugas_spbu":     dict(lx=154, ly=135, rx=200, ry=135, mx=178, my=173, mw=17, ew=14, eh=13, cheek_y=154, side="right", ex=254, ey=78,  mustache=False),
    "player_f":         dict(lx=195, ly=167, rx=248, ry=167, mx=223, my=212, mw=15, ew=17, eh=17, cheek_y=190, side="left",  ex=114, ey=96,  mustache=False),
    "player_m":         dict(lx=192, ly=167, rx=242, ry=167, mx=217, my=214, mw=15, ew=16, eh=16, cheek_y=190, side="left",  ex=114, ey=96,  mustache=False),
    "teman_l":          dict(lx=148, ly=136, rx=198, ry=136, mx=174, my=176, mw=16, ew=15, eh=15, cheek_y=156, side="right", ex=250, ey=74,  mustache=False),
    "teman_p":          dict(lx=148, ly=149, rx=198, ry=149, mx=173, my=188, mw=15, ew=16, eh=16, cheek_y=170, side="right", ex=250, ey=82,  mustache=False),
    "ustadz_farhan":    dict(lx=142, ly=162, rx=200, ry=162, mx=171, my=216, mw=18, ew=16, eh=14, cheek_y=186, side="right", ex=262, ey=90,  mustache=False),
}


def sample_skin_color(rgba: np.ndarray, cx: int, cy: int, rad: int = 8) -> tuple:
    """Sample median warm skin color from a clean patch near (cx, cy)."""
    H, W = rgba.shape[:2]
    y0, y1 = max(0, cy - rad), min(H, cy + rad)
    x0, x1 = max(0, cx - rad), min(W, cx + rad)
    patch = rgba[y0:y1, x0:x1]
    # Keep bright warm pixels (exclude dark outlines / hair)
    valid = (patch[:, :, 3] > 200) & (patch[:, :, 0] > 150) & (patch[:, :, 1] > 110)
    if valid.sum() < 6:
        valid = patch[:, :, 3] > 200
    pts = patch[valid][:, :3]
    med = np.median(pts, axis=0).astype(int)
    return (int(med[0]), int(med[1]), int(med[2]))


def inpaint_region(rgba: np.ndarray, mask: np.ndarray, radius: int = 5) -> np.ndarray:
    """Seamlessly inpaint RGB inside mask while preserving original alpha channel."""
    rgb = rgba[:, :, :3].copy()
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    inpainted_bgr = cv2.inpaint(bgr, mask.astype(np.uint8) * 255, radius, cv2.INPAINT_TELEA)
    out = rgba.copy()
    out[:, :, :3] = cv2.cvtColor(inpainted_bgr, cv2.COLOR_BGR2RGB)
    return out


def apply_blush(im: Image.Image, lm: dict, strength: float = 0.42) -> Image.Image:
    """Add soft Makoto Shinkai / anime cheek blush + delicate diagonal blush strokes."""
    W, H = im.size
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Soft pink glow ovals under both eyes
    for cx in (lm["lx"] - 4, lm["rx"] + 4):
        cy = lm["cheek_y"]
        d.ellipse([cx - 17, cy - 9, cx + 17, cy + 9], fill=(248, 122, 132, int(255 * strength)))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=6.5))

    # Crisp subtle anime blush lines (4x supersampled)
    lines = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for cx in (lm["lx"] - 4, lm["rx"] + 4):
        cy = lm["cheek_y"]
        for dx in (-7, 0, 7):
            x1, y1 = (cx + dx + 2) * 2, (cy - 3) * 2
            x2, y2 = (cx + dx - 2) * 2, (cy + 4) * 2
            ld.line([x1, y1, x2, y2], fill=(224, 96, 110, int(135 * (strength / 0.42))), width=2)
    lines = lines.resize((W, H), Image.Resampling.LANCZOS)

    # Mask blush strictly to opaque character pixels
    base_alpha = np.array(im)[:, :, 3]
    out = Image.alpha_composite(im, overlay)
    out = Image.alpha_composite(out, lines)
    oarr = np.array(out)
    oarr[:, :, 3] = base_alpha
    return Image.fromarray(oarr, "RGBA")


def draw_aa_overlay(base_im: Image.Image, draw_fn) -> Image.Image:
    """Draw 4x supersampled anti-aliased anime lines/shapes onto base_im."""
    W, H = base_im.size
    S = 4
    hi = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    draw_fn(d, S)
    lo = hi.resize((W, H), Image.Resampling.LANCZOS)
    return Image.alpha_composite(base_im, lo)


def erase_mouth(rgba: np.ndarray, lm: dict) -> np.ndarray:
    """Cleanly erase existing mouth line/opening using Telea inpainting."""
    H, W = rgba.shape[:2]
    mask = np.zeros((H, W), dtype=np.uint8)
    mx, my, mw = lm["mx"], lm["my"], lm["mw"]
    # For characters with a mustache right above mouth, keep top edge tight!
    top_pad = 5 if lm["mustache"] else 10
    bot_pad = 11
    cv2.ellipse(mask, (mx, my + (2 if lm["mustache"] else 0)), (mw + 4, (top_pad + bot_pad) // 2), 0, 0, 360, 1, -1)
    if lm["mustache"]:
        mask[:my - 5, :] = 0
    return inpaint_region(rgba, mask, radius=6)


def erase_eyes(rgba: np.ndarray, lm: dict) -> np.ndarray:
    """Cleanly erase open eyes (leaving eyebrows intact) so closed happy-arc eyes can be drawn."""
    H, W = rgba.shape[:2]
    mask = np.zeros((H, W), dtype=np.uint8)
    ew, eh = lm["ew"], lm["eh"]
    for ex, ey in ((lm["lx"], lm["ly"]), (lm["rx"], lm["ry"])):
        cv2.ellipse(mask, (ex, ey + 2), (ew + 4, eh + 4), 0, 0, 360, 1, -1)
    res = inpaint_region(rgba, mask, radius=8)
    # Soften slight eyelid patch using median skin tone blend to ensure spotless clean eyelids
    skin = sample_skin_color(rgba, (lm["lx"] + lm["rx"]) // 2, lm["cheek_y"], rad=7)
    blur_mask = cv2.GaussianBlur(mask.astype(np.float32), (11, 11), 0)[:, :, None]
    skin_arr = np.zeros_like(res[:, :, :3], dtype=np.float32)
    skin_arr[:, :, 0] = skin[0]
    skin_arr[:, :, 1] = skin[1]
    skin_arr[:, :, 2] = skin[2]
    blended = res[:, :, :3].astype(np.float32) * (1.0 - blur_mask * 0.65) + skin_arr * (blur_mask * 0.65)
    res[:, :, :3] = np.clip(blended, 0, 255).astype(np.uint8)
    return res


def warp_brows(rgba: np.ndarray, lm: dict, mode: str) -> np.ndarray:
    """Subtle continuous local displacement field on eyebrows (raise for surprised, furrow for thinking)."""
    H, W = rgba.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = np.zeros_like(xs)
    dy = np.zeros_like(ys)

    brow_y = lm["ly"] - lm["eh"] - 8
    ew = lm["ew"] + 4

    for side_idx, (ex, ey) in enumerate(((lm["lx"], brow_y), (lm["rx"], brow_y))):
        dist2 = ((xs - ex) / (ew * 1.15)) ** 2 + ((ys - ey) / 11.0) ** 2
        w = np.exp(-dist2 * 1.4)
        if mode == "surprised":
            # Pull pixels downward from source -> shifts eyebrow UP by ~4.5px!
            dy += 4.5 * w
        elif mode == "thinking":
            # Inner corner tilts DOWN, outer slightly UP -> natural thoughtful/concerned brow!
            # side_idx==0 is left eye (inner is +x), side_idx==1 is right eye (inner is -x)
            inner_sign = 1.0 if side_idx == 0 else -1.0
            rel_x = np.clip((xs - ex) / ew, -1.2, 1.2)
            # Inner part moves DOWN (source dy negative), outer moves slightly UP
            dy += (-3.8 * inner_sign * rel_x - 1.2) * w

    map_x = (xs + dx).astype(np.float32)
    map_y = (ys + dy).astype(np.float32)
    warped = cv2.remap(rgba, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # Keep original alpha cleanly
    warped[:, :, 3] = rgba[:, :, 3]
    return warped


def draw_emote_sparkle(d: ImageDraw.Draw, S: int, x: int, y: int):
    """Crisp anime golden 4-point sparkles for happy/proud expressions."""
    def star(cx, cy, r, fill, outline):
        pts = []
        for i in range(8):
            ang = i * math.pi / 4
            rad = r if i % 2 == 0 else r * 0.28
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        d.polygon(pts, fill=fill, outline=outline)

    star(x * S, y * S, 13 * S, (255, 232, 112, 245), (150, 96, 22, 220))
    star((x + 17) * S, (y + 18) * S, 8 * S, (255, 248, 185, 235), (168, 112, 32, 210))
    star((x - 12) * S, (y + 22) * S, 6 * S, (255, 222, 98, 220), (150, 96, 22, 190))


def draw_emote_surprise(d: ImageDraw.Draw, S: int, x: int, y: int, side: str):
    """Crisp anime surprise burst lines / exclamation mark."""
    sgn = 1 if side == "right" else -1
    # Three crisp golden-coral motion burst rays
    rays = [
        ((x - 4 * sgn, y + 6), (x + 12 * sgn, y - 14)),
        ((x + 2 * sgn, y + 14), (x + 22 * sgn, y + 4)),
        ((x + 0 * sgn, y + 24), (x + 16 * sgn, y + 24)),
    ]
    for (x1, y1), (x2, y2) in rays:
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=(95, 42, 28, 230), width=5 * S)
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=(255, 210, 88, 250), width=3 * S)


def draw_emote_sweatdrop(d: ImageDraw.Draw, S: int, x: int, y: int):
    """Modern glossy translucent blue anime sweatdrop for thinking/concerned expressions."""
    cx, cy = x * S, (y + 16) * S
    r = 9 * S
    top_y = (y - 5) * S
    # Drop silhouette (triangle top + rounded bottom)
    pts = [
        (cx, top_y),
        (cx - r * 0.92, cy + r * 0.1),
        (cx - r * 0.72, cy + r * 0.85),
        (cx, cy + r * 1.1),
        (cx + r * 0.72, cy + r * 0.85),
        (cx + r * 0.92, cy + r * 0.1),
    ]
    d.polygon(pts, fill=(142, 214, 255, 232), outline=(44, 88, 140, 235))
    d.ellipse([cx - r * 0.9, cy - r * 0.55, cx + r * 0.9, cy + r * 1.05],
              fill=(152, 220, 255, 232), outline=(44, 88, 140, 235), width=2 * S)
    # Re-fill upper cone seamlessly
    d.polygon([(cx, top_y + 2 * S), (cx - r * 0.78, cy + 1 * S), (cx + r * 0.78, cy + 1 * S)],
              fill=(152, 220, 255, 235))
    # Specular white shine dot
    d.ellipse([cx - r * 0.45, cy - r * 0.15, cx - r * 0.05, cy + r * 0.35], fill=(255, 255, 255, 240))


def build_expressions_for(name: str, lm: dict):
    src_path = os.path.join(PDIR, f"portrait_{name}.png")
    base_im = Image.open(src_path).convert("RGBA")
    base_rgba = np.array(base_im)
    mx, my, mw = lm["mx"], lm["my"], lm["mw"]
    ex_pos, ey_pos = lm["ex"], lm["ey"]

    results = {}

    # 1. NEUTRAL (exact master portrait)
    results["neutral"] = base_im.copy()

    # 2. HAPPY (warm cheek blush + bright cheerful open D-smile + subtle anime sparkles!)
    arr_h = erase_mouth(base_rgba, lm)
    im_h = Image.fromarray(arr_h, "RGBA")
    im_h = apply_blush(im_h, lm, strength=0.40)

    def draw_happy(d, S):
        # Cheerful open anime D-smile (keep compact & neat for mustache chars)
        w = (mw - 1) if lm["mustache"] else (mw + 1)
        h_drop = 9 if lm["mustache"] else 12
        y_top = (my - 1) if lm["mustache"] else (my - 3)
        # Mouth interior (soft warm rose-brown) + tongue (soft coral-pink) + crisp teeth hint
        bbox = [(mx - w) * S, (y_top - h_drop) * S, (mx + w) * S, (y_top + h_drop) * S]
        d.chord(bbox, start=0, end=180, fill=(198, 92, 96, 245), outline=(72, 42, 36, 255), width=2 * S)
        # Subtle white upper teeth bar
        d.rectangle([(mx - w + 3) * S, (y_top + 1) * S, (mx + w - 3) * S, (y_top + 3.2) * S],
                    fill=(252, 248, 242, 240))
        # Soft pink lower tongue highlight
        tbbox = [(mx - w * 0.65) * S, (y_top + 3.5) * S, (mx + w * 0.65) * S, (y_top + h_drop - 1) * S]
        d.chord(tbbox, start=0, end=180, fill=(238, 138, 142, 230))
        # Crisp dark upper smile curve
        d.line([(mx - w - 1) * S, (y_top + 0.5) * S, (mx + w + 1) * S, (y_top + 0.5) * S],
               fill=(68, 38, 32, 255), width=2 * S)
        draw_emote_sparkle(d, S, ex_pos, ey_pos)

    im_h = draw_aa_overlay(im_h, draw_happy)
    results["happy"] = im_h

    # 3. PROUD / JOYFUL CLOSED EYES (^ ^ smiling curved eyes + blush + joyful smile + sparkles!)
    arr_p = erase_eyes(arr_h, lm)
    im_p = Image.fromarray(arr_p, "RGBA")
    im_p = apply_blush(im_p, lm, strength=0.48)

    def draw_proud(d, S):
        # Curved upward happy anime eyes (^ ^) with crisp thick dark lashes
        ew = lm["ew"]
        for ecx, ecy in ((lm["lx"], lm["ly"]), (lm["rx"], lm["ry"])):
            arc_box = [(ecx - ew) * S, (ecy - 7) * S, (ecx + ew) * S, (ecy + 15) * S]
            d.arc(arc_box, start=200, end=340, fill=(46, 30, 26, 255), width=4 * S)
            # Subtle warm eyelid shadow underneath
            sh_box = [(ecx - ew + 2) * S, (ecy - 4) * S, (ecx + ew - 2) * S, (ecy + 16) * S]
            d.arc(sh_box, start=210, end=330, fill=(138, 86, 72, 110), width=2 * S)
        # Warm beaming smile
        w = (mw - 1) if lm["mustache"] else (mw + 1)
        h_drop = 9 if lm["mustache"] else 11
        y_top = (my - 1) if lm["mustache"] else (my - 3)
        bbox = [(mx - w) * S, (y_top - h_drop) * S, (mx + w) * S, (y_top + h_drop) * S]
        d.chord(bbox, start=0, end=180, fill=(202, 96, 100, 245), outline=(72, 42, 36, 255), width=2 * S)
        d.rectangle([(mx - w + 3) * S, (y_top + 1) * S, (mx + w - 3) * S, (y_top + 3.0) * S],
                    fill=(252, 248, 242, 240))
        d.line([(mx - w - 1) * S, (y_top + 0.5) * S, (mx + w + 1) * S, (y_top + 0.5) * S],
               fill=(68, 38, 32, 255), width=2 * S)
        draw_emote_sparkle(d, S, ex_pos, ey_pos)

    im_p = draw_aa_overlay(im_p, draw_proud)
    results["proud"] = im_p

    # 4. SURPRISED (raised eyebrows + bright eye sparkles + small round 'O' mouth + burst lines!)
    arr_s = warp_brows(base_rgba, lm, "surprised")
    arr_s = erase_mouth(arr_s, lm)
    im_s = Image.fromarray(arr_s, "RGBA")

    def draw_surprised(d, S):
        # Extra crisp specular star glint in each eye
        for ecx, ecy in ((lm["lx"], lm["ly"]), (lm["rx"], lm["ry"])):
            d.ellipse([(ecx - 5) * S, (ecy - 5) * S, (ecx - 1) * S, (ecy - 1) * S], fill=(255, 255, 255, 235))
        # Cute anime surprised 'o' mouth
        rx_m = 6.5
        ry_m = 7.5 if not lm["mustache"] else 5.5
        my_adj = my + (3 if lm["mustache"] else 1)
        d.ellipse([(mx - rx_m) * S, (my_adj - ry_m) * S, (mx + rx_m) * S, (my_adj + ry_m) * S],
                  fill=(186, 86, 92, 245), outline=(66, 36, 32, 255), width=2 * S)
        d.ellipse([(mx - rx_m * 0.55) * S, (my_adj + 0.5) * S, (mx + rx_m * 0.55) * S, (my_adj + ry_m - 1.5) * S],
                  fill=(232, 134, 138, 225))
        draw_emote_surprise(d, S, ex_pos, ey_pos, lm["side"])

    im_s = draw_aa_overlay(im_s, draw_surprised)
    results["surprised"] = im_s

    # 5. THINKING / CONCERNED (furrowed brows + slight serious/flat mouth + subtle cool tone + anime sweatdrop!)
    arr_t = warp_brows(base_rgba, lm, "thinking")
    arr_t = erase_mouth(arr_t, lm)
    im_t = Image.fromarray(arr_t, "RGBA")
    # Very gentle cooler/thoughtful tone (preserve alpha!)
    t_rgb = ImageEnhance.Color(im_t.convert("RGB")).enhance(0.92)
    t_arr = np.array(t_rgb)
    t_out = np.dstack([t_arr, base_rgba[:, :, 3]])
    im_t = Image.fromarray(t_out, "RGBA")

    def draw_thinking(d, S):
        # Small thoughtful/slightly wavy closed mouth
        w = max(8, int(mw * 0.62))
        my_adj = my + (3 if lm["mustache"] else 1)
        pts = [
            ((mx - w) * S, (my_adj + 1.5) * S),
            ((mx - w * 0.35) * S, (my_adj - 0.8) * S),
            ((mx + w * 0.35) * S, (my_adj + 0.6) * S),
            ((mx + w) * S, (my_adj - 0.6) * S),
        ]
        d.line(pts, fill=(76, 44, 38, 245), width=2 * S, joint="curve")
        draw_emote_sweatdrop(d, S, ex_pos, ey_pos)

    im_t = draw_aa_overlay(im_t, draw_thinking)
    results["thinking"] = im_t

    # Save all 5 expression PNGs
    for expr, img in results.items():
        dst = os.path.join(OUT_DIR, f"{name}_{expr}.png")
        img.save(dst, "PNG", optimize=True)

    return results


def main():
    expr_order = ["neutral", "happy", "proud", "surprised", "thinking"]
    names = sorted(LANDMARKS.keys())

    # Generate two crisp QA contact sheets (7 chars each x 5 expressions) so every face is large & clear to inspect!
    cw, ch = 220, 260
    for batch_idx, chunk in enumerate((names[:7], names[7:])):
        sheet = Image.new("RGB", (cw * 5, ch * len(chunk)), (22, 30, 48))
        d = ImageDraw.Draw(sheet)
        for row_i, name in enumerate(chunk):
            res = build_expressions_for(name, LANDMARKS[name])
            for col_i, expr in enumerate(expr_order):
                im = res[expr]
                # Crop upper bust/face region (y=10..330) so facial expressions are HUGE in QA sheet
                crop = im.crop((32, 16, 352, 336)).resize((cw - 8, ch - 28), Image.Resampling.LANCZOS)
                x0, y0 = col_i * cw, row_i * ch
                d.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + ch - 2], outline=(56, 74, 110), width=1)
                sheet.paste(crop, (x0 + 4, y0 + 24), crop)
                d.rectangle([x0 + 4, y0 + 4, x0 + cw - 4, y0 + 22], fill=(14, 20, 36))
                d.text((x0 + 8, y0 + 8), f"{name} [{expr}]", fill=(255, 224, 130))
        qa_path = os.path.join(QA_DIR, f"v75_expressions_qa_{batch_idx + 1}.png")
        sheet.save(qa_path, "PNG")
        print(f"Saved expressions QA sheet {batch_idx + 1}: {qa_path}")

    print(f"TOTAL GENERATED: {len(names) * len(expr_order)} expression portraits in {OUT_DIR}")


if __name__ == "__main__":
    main()
