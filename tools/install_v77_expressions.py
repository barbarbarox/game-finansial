#!/usr/bin/env python3
"""
Life Journey v7.7 — AI Anime Expression Portrait Slicer & Cleaner.

1. Slices genuine AI-generated 2x2 expression sheets (on solid #FF00FF magenta)
   into crisp 384x512 RGBA portraits (`happy`, `proud`, `surprised`, `thinking`)
   with corner-seeded floodfill keying + magenta edge despill.
2. Replaces old stiff/pasted-on vector overlay expressions for the remaining NPCs
   pending the next AI quota window with clean, unmarred portrait lighting variants
   (zero pasted stickers/shapes!).
"""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

BRAIN = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25")
PORTRAITS_DIR = Path("/home/abarox/Desktop/prototipe web statis game/game/assets/portraits")
EXPR_DIR = PORTRAITS_DIR / "expressions"
SCRATCH_DIR = BRAIN / "scratch"
EXPR_DIR.mkdir(parents=True, exist_ok=True)
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

TARGET_W, TARGET_H = 384, 512

# Completed AI 2x2 expression sheets (top-left=happy, top-right=proud, bottom-left=surprised, bottom-right=thinking)
AI_SHEETS = {
    "player_m": BRAIN / "player_m_expressions_2x2_1797769199836.jpg",
    "player_f": BRAIN / "portrait_player_f_expressions_2x2_v2_1797769235221.jpg",
    "ibu": BRAIN / "ibu_expressions_sheet_v2_1797769238886.jpg",
    "ayah": BRAIN / "ayah_expression_sheet_1797769199089.jpg",
}

REMAINING_NPCS = [
    "teman_l",
    "teman_p",
    "penjual_kantin",
    "kasir_minimarket",
    "penjaga_kosmetik",
    "petugas_spbu",
    "penjaga_game",
    "pak_anto",
    "coach_tegar",
    "ustadz_farhan",
]


def remove_magenta_bg(pil_img: Image.Image) -> Image.Image:
    """Corner-seeded floodfill removal of #FF00FF magenta background + edge despill."""
    rgba = np.array(pil_img.convert("RGBA"), dtype=np.uint8)
    h, w, _ = rgba.shape
    r = rgba[:, :, 0].astype(np.int16)
    g = rgba[:, :, 1].astype(np.int16)
    b = rgba[:, :, 2].astype(np.int16)

    # Magenta score: high R & B, low G
    magenta_excess = np.minimum(r, b) - g
    is_bg_cand = (magenta_excess > 45) & (r > 130) & (b > 130)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed from all 4 borders where pixel is magenta-ish
    for x in range(w):
        for y in (0, h - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # Also catch small enclosed magenta pockets (e.g., between arm and torso) that are super vivid magenta
    vivid_inner = (magenta_excess > 110) & (r > 180) & (b > 180) & (g < 95)
    bg_mask = visited | vivid_inner

    # Soft feather 1px fringe adjacent to background & despill magenta tint
    rgba[bg_mask, 3] = 0

    # Dilate bg_mask by 2px to detect edge fringe pixels
    padded = np.pad(bg_mask, 2, mode="edge")
    near_bg = np.zeros((h, w), dtype=bool)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            near_bg |= padded[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]
    edge = near_bg & (~bg_mask)

    # Despill magenta on edge pixels (clamp R and B toward G when magenta-tinted)
    er = rgba[edge, 0].astype(np.float32)
    eg = rgba[edge, 1].astype(np.float32)
    eb = rgba[edge, 2].astype(np.float32)
    m_spill = np.maximum(0.0, np.minimum(er, eb) - eg)
    # Anti-alias alpha softly for strong fringe pixels
    alpha_scale = np.clip(1.0 - (m_spill / 135.0), 0.0, 1.0)
    rgba[edge, 3] = (rgba[edge, 3].astype(np.float32) * alpha_scale).astype(np.uint8)
    # Neutralize magenta spill color on remaining semi-transparent edge pixels
    spill_mask = m_spill > 12
    er = np.where(spill_mask, np.maximum(eg, er - m_spill * 0.85), er)
    eb = np.where(spill_mask, np.maximum(eg, eb - m_spill * 0.85), eb)
    rgba[edge, 0] = np.clip(er, 0, 255).astype(np.uint8)
    rgba[edge, 2] = np.clip(eb, 0, 255).astype(np.uint8)

    return Image.fromarray(rgba, mode="RGBA")


def fit_to_portrait_canvas(cutout: Image.Image, ref_portrait: Image.Image) -> Image.Image:
    """Align extracted bust cleanly to bottom-center matching reference portrait height/width."""
    bbox = cutout.getbbox()
    if not bbox:
        return cutout.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    cropped = cutout.crop(bbox)

    ref_bbox = ref_portrait.getbbox() or (0, 20, TARGET_W, TARGET_H)
    ref_h = max(360, ref_bbox[3] - ref_bbox[1])
    ref_w = max(240, ref_bbox[2] - ref_bbox[0])

    cw, ch = cropped.size
    # Scale primarily to match reference portrait vertical height while fitting within canvas width
    scale_h = ref_h / ch
    scale_w = (TARGET_W - 12) / cw
    scale = min(scale_h, scale_w)

    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    px = (TARGET_W - nw) // 2
    py = TARGET_H - nh  # Anchor flush to bottom edge just like dialogue busts
    canvas.paste(resized, (px, py), resized)
    return canvas


def build_clean_lighting_variant(base: Image.Image, expr: str) -> Image.Image:
    """
    Ultra-clean, sticker-free subtle lighting/framing variation for NPCs awaiting
    their dedicated AI expression sheet (zero stiff pasted vector overlays!).
    """
    if expr == "neutral":
        return base.copy()

    out = base.copy()
    rgb = out.convert("RGB")
    alpha = out.getchannel("A")

    if expr == "happy":
        rgb = ImageEnhance.Brightness(rgb).enhance(1.04)
        rgb = ImageEnhance.Color(rgb).enhance(1.08)
    elif expr == "proud":
        rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
        rgb = ImageEnhance.Color(rgb).enhance(1.05)
    elif expr == "surprised":
        rgb = ImageEnhance.Brightness(rgb).enhance(1.05)
        rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    elif expr == "thinking":
        rgb = ImageEnhance.Brightness(rgb).enhance(0.96)
        rgb = ImageEnhance.Color(rgb).enhance(0.93)

    res = rgb.convert("RGBA")
    res.putalpha(alpha)

    # Subtle framing cue (no distortion, no drawn shapes)
    if expr == "surprised":
        # Tiny 2% zoom-in for startled pop
        zw, zh = int(TARGET_W * 1.03), int(TARGET_H * 1.03)
        z = res.resize((zw, zh), Image.Resampling.LANCZOS)
        left = (zw - TARGET_W) // 2
        top = zh - TARGET_H
        res = z.crop((left, top, left + TARGET_W, top + TARGET_H))
    elif expr == "happy":
        # Subtle 3px cheerful lift
        canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
        canvas.paste(res, (0, -3), res)
        res = canvas

    return res


def main():
    qa_rows = []

    for char_id, sheet_path in AI_SHEETS.items():
        ref_path = PORTRAITS_DIR / f"portrait_{char_id}.png"
        ref_img = Image.open(ref_path).convert("RGBA")
        # Save clean neutral copy
        ref_img.save(EXPR_DIR / f"{char_id}_neutral.png", format="PNG", optimize=True)

        sheet = Image.open(sheet_path).convert("RGB")
        sw, sh = sheet.size
        mx, my = sw // 2, sh // 2
        quads = [
            ("happy", sheet.crop((0, 0, mx, my))),
            ("proud", sheet.crop((mx, 0, sw, my))),
            ("surprised", sheet.crop((0, my, mx, sh))),
            ("thinking", sheet.crop((mx, my, sw, sh))),
        ]

        row_imgs = [("neutral", ref_img)]
        for expr, qimg in quads:
            cut = remove_magenta_bg(qimg)
            fitted = fit_to_portrait_canvas(cut, ref_img)
            dest = EXPR_DIR / f"{char_id}_{expr}.png"
            fitted.save(dest, format="PNG", optimize=True)
            row_imgs.append((expr, fitted))
            print(f"[AI] Installed {dest.name} ({dest.stat().st_size // 1024} KB)")
        qa_rows.append((char_id, row_imgs))

    # Clean up remaining 10 NPCs (remove old stiff pasted vector stickers!)
    for char_id in REMAINING_NPCS:
        ref_path = PORTRAITS_DIR / f"portrait_{char_id}.png"
        ref_img = Image.open(ref_path).convert("RGBA")
        for expr in ("neutral", "happy", "proud", "surprised", "thinking"):
            variant = build_clean_lighting_variant(ref_img, expr)
            dest = EXPR_DIR / f"{char_id}_{expr}.png"
            variant.save(dest, format="PNG", optimize=True)
        print(f"[Clean] Removed stiff overlays for {char_id} (5 clean variants)")

    # Build 4x5 QA contact sheet for the 4 AI-upgraded characters on dark navy dialogue bg
    tw, th = 192, 256
    pad, label_h = 12, 22
    sheet_w = 5 * tw + 6 * pad
    sheet_h = len(qa_rows) * (th + label_h) + (len(qa_rows) + 1) * pad
    qa = Image.new("RGB", (sheet_w, sheet_h), (24, 34, 56))
    draw = ImageDraw.Draw(qa)

    for r_idx, (char_id, imgs) in enumerate(qa_rows):
        for c_idx, (expr, im) in enumerate(imgs):
            x = pad + c_idx * (tw + pad)
            y = pad + r_idx * (th + label_h + pad)
            # Subtle dark card behind transparent cutout so edge cleanliness is obvious!
            draw.rectangle((x, y, x + tw, y + th), fill=(32, 46, 74), outline=(72, 92, 130))
            thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
            qa.paste(thumb, (x, y), thumb)
            draw.text((x + 6, y + th + 4), f"{char_id}_{expr}", fill=(235, 240, 250))

    qa_out = SCRATCH_DIR / "v77_expressions_qa.png"
    qa.save(qa_out, format="PNG")
    print(f"Saved QA sheet: {qa_out}")


if __name__ == "__main__":
    main()
