#!/usr/bin/env python3
"""
Install Life Journey v7.6 genuine AI-generated 16:9 anime story cutscenes
for the Female Protagonist (`*_f.png`) into `game/assets/stories/` at crisp 1280x720 PNG,
and generate a 2x4 visual QA contact sheet.
"""
from pathlib import Path
from PIL import Image, ImageDraw

BRAIN_DIR = Path("/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25")
STORIES_DIR = Path("/home/abarox/Desktop/prototipe web statis game/game/assets/stories")
SCRATCH_DIR = BRAIN_DIR / "scratch"
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

TARGET_W, TARGET_H = 1280, 720

MAPPING = [
    ("ch0_scene1_room_f.png", BRAIN_DIR / "ch0_scene1_room_f_1797748518905.jpg"),
    ("ch0_scene2_breakfast_f.png", BRAIN_DIR / "ch0_scene2_breakfast_f_v2_1797748587728.jpg"),
    ("ch0_scene3_town_f.png", BRAIN_DIR / "ch0_scene3_town_f_v2_1797748563736.jpg"),
    ("ch1_scene1_corridor_f.png", BRAIN_DIR / "ch1_scene1_corridor_f_1797748522021.jpg"),
    ("ch1_scene2_future_f.png", BRAIN_DIR / "ch1_scene2_future_f_1797748851767.jpg"),
    ("ch2_scene2_ustadz_f.png", BRAIN_DIR / "ch2_scene2_ustadz_f_1797748522048.jpg"),
    ("ch3_scene1_graduation_f.png", BRAIN_DIR / "ch3_scene1_graduation_f_1797748732635.jpg"),
    ("ch3_scene2_newchapter_f.png", BRAIN_DIR / "ch3_scene2_newchapter_f_1797748855419.jpg"),
]


def fit_16x9(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    if abs(src_ratio - target_ratio) > 0.005:
        if src_ratio > target_ratio:
            new_w = int(round(src_h * target_ratio))
            left = (src_w - new_w) // 2
            img = img.crop((left, 0, left + new_w, src_h))
        else:
            new_h = int(round(src_w / target_ratio))
            top = (src_h - new_h) // 2
            img = img.crop((0, top, src_w, top + new_h))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def main():
    thumbs = []
    for dest_name, src_path in MAPPING:
        if not src_path.exists():
            raise FileNotFoundError(f"Missing generated source: {src_path}")
        img = Image.open(src_path).convert("RGB")
        out = fit_16x9(img, TARGET_W, TARGET_H)
        dest_path = STORIES_DIR / dest_name
        out.save(dest_path, format="PNG", optimize=True)
        print(f"Installed {dest_name}: {img.size} -> {out.size} ({dest_path.stat().st_size // 1024} KB)")
        thumbs.append((dest_name, out.resize((480, 270), Image.Resampling.LANCZOS)))

    # Build 2x4 QA contact sheet
    cols, rows = 2, 4
    pad, label_h = 16, 26
    sheet_w = cols * 480 + (cols + 1) * pad
    sheet_h = rows * (270 + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 28, 36))
    draw = ImageDraw.Draw(sheet)

    for idx, (name, thumb) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x = pad + c * (480 + pad)
        y = pad + r * (270 + label_h + pad)
        sheet.paste(thumb, (x, y))
        draw.text((x + 6, y + 274), name, fill=(235, 240, 250))

    qa_path = SCRATCH_DIR / "v76_female_story_qa_ai.png"
    sheet.save(qa_path, format="PNG")
    print(f"Saved QA contact sheet: {qa_path}")


if __name__ == "__main__":
    main()
