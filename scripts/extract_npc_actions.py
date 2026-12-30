import os, glob, shutil
from collections import deque
from PIL import Image, ImageOps
import numpy as np

ART_DIR = '/home/abarox/.gemini/antigravity/brain/4d2f9b08-f034-4550-b619-39a74fd29f25'
EXT_DIR = 'hasil generate/ref-npc-sisa'
NPC_DIR = 'game/assets/npcs'
ACT_DIR = 'game/assets/npcs/actions'
os.makedirs(ACT_DIR, exist_ok=True)

BATCH_MAP = [
    ('batch_01', ['npc_budi', 'npc_siti', 'npc_pak_anto'], False),
    ('batch_02', ['npc_ibu', 'npc_ayah', 'npc_coach_tegar'], False),
    ('batch_03', ['npc_bu_ratna', 'npc_pak_hendra', 'npc_kak_nadia'], False),
    ('batch_04', ['npc_ustadz_farhan', 'npc_penjual_kantin', 'npc_kasir_minimarket'], False),
    ('batch_05', ['npc_penjaga_kosmetik', 'npc_petugas_spbu', 'npc_penjaga_game'], False),
    ('batch_06', ['npc_warga_pemuda_trendy', 'npc_warga_hijab_pastel', 'npc_warga_cewek_sporty'], False),
    ('batch_07', ['npc_warga_ojol', 'npc_warga_nenek', 'npc_warga_musisi_indie'], False),
    ('batch_08', ['npc_warga_wanita_karier', 'npc_warga_pekerja', 'npc_warga_mahasiswi'], False),
    ('batch_09', ['npc_warga_ibu_belanja', 'npc_warga_bapak_belanja', 'npc_warga_anak_kampung'], False),
    ('batch_10', ['npc_warga_bapak_peci', 'npc_warga_ibu_mukena', 'npc_warga_pemuda_koko'], False),
    ('batch_11', ['npc_warga_gym_pria', 'npc_warga_gym_wanita', 'npc_warga_remaja_gamer'], False),
    ('batch_12', ['npc_siswa_1', 'npc_siswa_2', 'npc_siswa_3'], True),  # Batch 12 Col 3 faced left -> flip!
    ('batch_13', ['npc_siswa_4', 'npc_siswa_5', 'npc_siswa_6'], False),
]


def find_sheet(batch_name):
    # Check external folder first (in case user generated remaining batches externally!), then artifact dir
    for d in (EXT_DIR, ART_DIR):
        for pat in (f'npc_actions_{batch_name}*.png', f'npc_actions_{batch_name}*.jpg', f'{batch_name}_out*.*'):
            hits = sorted(glob.glob(os.path.join(d, pat)))
            if hits:
                return hits[-1]
    return None


def remove_white_bg_char(img_rgba, bg_thresh=232, sat_thresh=26):
    """Flood-fill outer pure white background only (preserves white shirts/hijabs/eyes/socks!)."""
    arr = np.array(img_rgba.convert('RGBA'), dtype=np.uint8)
    h, w, _ = arr.shape
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    luma = (r + g + b) // 3
    is_bg = (luma >= bg_thresh) & (sat <= sat_thresh)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    out = arr.copy()
    out[:, :, 3] = alpha

    # Clean 1-px bright JPEG fringe adjacent to transparent background
    pad_a = np.pad(alpha == 0, 1, mode='constant', constant_values=True)
    adj_t = pad_a[:-2, 1:-1] | pad_a[2:, 1:-1] | pad_a[1:-1, :-2] | pad_a[1:-1, 2:]
    fringe = (alpha > 0) & adj_t & (luma >= 208) & (sat <= 32)
    out[fringe, 3] = 0
    return Image.fromarray(out, 'RGBA')



def detect_spans(bool_1d, expected_count, min_gap=6):
    """Find exact contiguous foreground spans along an axis; merge tiny hairline gaps < min_gap."""
    n = len(bool_1d)
    spans = []
    i = 0
    while i < n:
        if bool_1d[i]:
            j = i
            while j < n and bool_1d[j]:
                j += 1
            if spans and (i - spans[-1][1]) < min_gap:
                spans[-1] = (spans[-1][0], j)
            else:
                spans.append((i, j))
            i = j
        else:
            i += 1
    # Filter tiny 1-3px JPEG noise specks
    spans = [s for s in spans if (s[1] - s[0]) >= 12]
    if len(spans) == expected_count:
        return spans
    # If two characters merged or split, fallback to evenly divided bounding range of all foreground
    if spans:
        lo, hi = spans[0][0], spans[-1][1]
        step = (hi - lo) / float(expected_count)
        return [(int(round(lo + k * step)), int(round(lo + (k + 1) * step))) for k in range(expected_count)]
    step = n / float(expected_count)
    return [(int(round(k * step)), int(round((k + 1) * step))) for k in range(expected_count)]

def keep_main_char(img_rgba):
    arr = np.array(img_rgba)
    mask = arr[:, :, 3] > 0
    h, w = mask.shape
    vis = np.zeros((h, w), dtype=bool)
    comps = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not vis[y, x]:
                comp = []
                q = deque([(y, x)])
                vis[y, x] = True
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for ny in range(max(0, cy - 1), min(h, cy + 2)):
                        for nx in range(max(0, cx - 1), min(w, cx + 2)):
                            if not vis[ny, nx] and mask[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                comps.append(comp)
    if not comps:
        return img_rgba
    max_sz = max(len(c) for c in comps)
    keep = np.zeros((h, w), dtype=bool)
    for c in comps:
        if len(c) >= max(24, int(max_sz * 0.04)):
            for cy, cx in c:
                keep[cy, cx] = True
    out = arr.copy()
    out[~keep, 3] = 0
    return Image.fromarray(out, 'RGBA')


def fit_sprite_to_frame(clean_img, target_h, bottom_y=63, max_w=46):
    bb = clean_img.getbbox()
    if not bb:
        return Image.new('RGBA', (48, 64), (0, 0, 0, 0))
    crop = clean_img.crop(bb)
    cw, ch = crop.size
    scale = min(target_h / max(1, ch), max_w / max(1, cw))
    nw = max(1, round(cw * scale))
    nh = max(1, round(ch * scale))
    res = crop.resize((nw, nh), Image.Resampling.LANCZOS)
    arr = np.array(res)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 120, 255, 0)
    spr = Image.fromarray(arr, 'RGBA')
    frame = Image.new('RGBA', (48, 64), (0, 0, 0, 0))
    px = (48 - nw) // 2
    py = max(0, bottom_y - nh)
    frame.paste(spr, (px, py), spr)
    return frame


def synthesize_side_passing(side_frame):
    """Build a crisp neutral side-profile passing frame (legs brought cleanly under torso, +1px grounded bob)."""
    arr = np.array(side_frame.convert('RGBA'))
    alpha = arr[:, :, 3] > 0
    ys, xs = np.where(alpha)
    if len(ys) == 0:
        return side_frame.copy()
    top_y, bot_y = int(ys.min()), int(ys.max())
    ch = bot_y - top_y + 1
    hip_y = top_y + int(round(ch * 0.77))
    cx = int(round((xs.min() + xs.max()) / 2.0))
    out = np.zeros_like(arr)
    # Upper body dips 1px downward in passing stance (authentic RPG walk bob!)
    for y in range(top_y, hip_y):
        ny = min(63, y + 1)
        out[ny, :, :] = arr[y, :, :]
    # Pull extended stride legs horizontally 55% toward torso center cx so passing stance looks crisp & centered!
    for y in range(hip_y, bot_y + 1):
        for x in range(48):
            if arr[y, x, 3] == 0:
                continue
            nx = int(round(cx + (x - cx) * 0.45))
            nx = max(0, min(47, nx))
            # Prefer darker outline / solid pixels when compressing
            if out[y, nx, 3] == 0 or (int(arr[y, x, 0]) + int(arr[y, x, 1]) + int(arr[y, x, 2])) < (int(out[y, nx, 0]) + int(out[y, nx, 1]) + int(out[y, nx, 2])):
                out[y, nx] = arr[y, x]
    # Close any 1-px vertical seam at hip_y
    if hip_y > 0 and hip_y + 1 < 64:
        for x in range(48):
            if out[hip_y, x, 3] == 0 and out[hip_y - 1, x, 3] > 0 and out[hip_y + 1, x, 3] > 0:
                out[hip_y, x] = out[hip_y - 1, x]
    return Image.fromarray(out, 'RGBA')


def get_standing_height(npc_id):
    p = os.path.join(NPC_DIR, f'{npc_id}.png')
    if not os.path.exists(p):
        return 54
    im = Image.open(p).convert('RGBA').crop((0, 0, 48, 64))
    bb = im.getbbox()
    return (bb[3] - bb[1]) if bb else 54


def make_fallback_10frame(npc_id):
    """Temporary 10-frame fallback for any batch waiting on external AI generation."""
    p = os.path.join(NPC_DIR, f'{npc_id}.png')
    f0 = Image.open(p).convert('RGBA').crop((0, 0, 48, 64))
    sheet = Image.new('RGBA', (480, 64), (0, 0, 0, 0))
    arr = np.array(f0)
    ys, xs = np.where(arr[:, :, 3] > 0)
    top_y, bot_y = int(ys.min()), int(ys.max())
    hip_y = top_y + int(round((bot_y - top_y + 1) * 0.76))
    mid_x = int(round((xs.min() + xs.max()) / 2.0))

    def step_frame(left_fwd):
        out = np.zeros_like(arr)
        for y in range(top_y, hip_y):
            out[max(0, y - 1)] = arr[y]
        for y in range(hip_y, bot_y + 1):
            for x in range(48):
                if arr[y, x, 3] == 0:
                    continue
                dy = (-2 if left_fwd else 0) if x < mid_x else (0 if left_fwd else -2)
                ny = max(0, min(63, y + dy))
                out[ny, x] = arr[y, x]
        return Image.fromarray(out, 'RGBA')

    def sit_frame():
        out = np.zeros_like(arr)
        for y in range(hip_y, bot_y + 1):
            out[min(63, y)] = arr[y]
        for y in range(top_y, hip_y + 2):
            out[min(63, y + 5)] = arr[y]
        return Image.fromarray(out, 'RGBA')

    sL = step_frame(True)
    sR = step_frame(False)
    sit = sit_frame()
    frames = [sL, sR, sL, sR, sL, f0, sR, sit, sit, sit]
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * 48, 0))
    return sheet


ai_done = []
fallback_done = []

for bname, ids, flip_col3 in BATCH_MAP:
    sheet_path = find_sheet(bname)
    if not sheet_path:
        print(f'[PENDING] {bname}: no AI sheet yet -> keeping 10-frame compatible fallback for {ids}')
        for nid in ids:
            fb = make_fallback_10frame(nid)
            fb.save(os.path.join(ACT_DIR, f'{nid}_act.png'))
            fallback_done.append(nid)
        continue

    print(f'[AI] Extracting {bname} from {os.path.basename(sheet_path)} -> {ids}')
    im = Image.open(sheet_path).convert('RGBA')
    sw, sh = im.size
    full_clean = remove_white_bg_char(im)
    fg = np.array(full_clean)[:, :, 3] > 0
    row_spans = detect_spans(fg.any(axis=1), 3, min_gap=8)

    for row_idx, nid in enumerate(ids):
        stand_h = get_standing_height(nid)
        sit_h = max(44, min(51, stand_h - 4))
        ry0, ry1 = row_spans[row_idx]
        ry0 = max(0, ry0 - 3)
        ry1 = min(sh, ry1 + 3)
        col_spans = detect_spans(fg[ry0:ry1, :].any(axis=0), 7, min_gap=8)
        assert len(col_spans) == 7, f'{bname} row {row_idx} expected 7 sprites, found {len(col_spans)}'

        cols = []
        for col_idx in range(7):
            cx0, cx1 = col_spans[col_idx]
            cx0 = max(0, cx0 - 3)
            cx1 = min(sw, cx1 + 3)
            cell = im.crop((cx0, ry0, cx1, ry1))
            clean = keep_main_char(remove_white_bg_char(cell))
            if flip_col3 and col_idx == 2:
                clean = ImageOps.mirror(clean)
            cols.append(clean)

        # Build 10-frame 480x64 action sheet:
        #  0: WalkDown A, 1: WalkDown B (mirrored A), 2: WalkUp A, 3: WalkUp B (mirrored A),
        #  4: WalkRight A, 5: WalkRight Passing, 6: WalkRight B,
        #  7: SitFront, 8: SitRight, 9: SitBack
        f_down_a = fit_sprite_to_frame(cols[0], stand_h, bottom_y=63)
        f_down_b = ImageOps.mirror(f_down_a)
        f_up_a = fit_sprite_to_frame(cols[1], stand_h, bottom_y=63)
        f_up_b = ImageOps.mirror(f_up_a)
        f_side_a = fit_sprite_to_frame(cols[2], stand_h, bottom_y=63)
        f_side_pass = synthesize_side_passing(f_side_a)
        f_side_b = fit_sprite_to_frame(cols[3], stand_h, bottom_y=63)
        f_sit_front = fit_sprite_to_frame(cols[4], sit_h, bottom_y=63)
        f_sit_side = fit_sprite_to_frame(cols[5], sit_h, bottom_y=63)
        # Check if SitBack (Col 6) is compact/legless (like batch_09): scale cleanly to match seated head height!
        bb_back = cols[6].getbbox()
        bb_front = cols[4].getbbox()
        back_ratio = ((bb_back[3] - bb_back[1]) / max(1, bb_front[3] - bb_front[1])) if (bb_back and bb_front) else 1.0
        sit_back_h = round(sit_h * min(1.0, max(0.78, back_ratio)))
        sit_back_bot = 57 if back_ratio < 0.88 else 63
        f_sit_back = fit_sprite_to_frame(cols[6], sit_back_h, bottom_y=sit_back_bot)

        frames = [
            f_down_a, f_down_b,
            f_up_a, f_up_b,
            f_side_a, f_side_pass, f_side_b,
            f_sit_front, f_sit_side, f_sit_back
        ]
        out_sheet = Image.new('RGBA', (480, 64), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            out_sheet.paste(fr, (i * 48, 0))
        out_sheet.save(os.path.join(ACT_DIR, f'{nid}_act.png'))
        ai_done.append(nid)

# Keep npc_budi_v6_act.png in sync with npc_budi_act.png!
shutil.copyfile(os.path.join(ACT_DIR, 'npc_budi_act.png'), os.path.join(ACT_DIR, 'npc_budi_v6_act.png'))
ai_done.append('npc_budi_v6')

print(f'\nDONE! AI-upgraded 10-frame (480x64) NPC action sheets: {len(ai_done)}/40')
print(f'Remaining pending external AI batches: {len(fallback_done)} ({fallback_done})')

# Render visual QA contact sheet on dark green background (8 diverse NPCs x 10 frames + bench composites!)
sample_ids = [
    'npc_budi', 'npc_siti', 'npc_pak_anto', 'npc_coach_tegar',
    'npc_bu_ratna', 'npc_warga_pemuda_trendy', 'npc_warga_ojol', 'npc_warga_nenek'
]
qa = Image.new('RGBA', (760, 64 * len(sample_ids) + 40), (24, 58, 36, 255))
bk_f = Image.open('game/assets/props/prop_bangku_kota.png').convert('RGBA')
bk_r = Image.open('game/assets/props/prop_bangku_kota_kanan.png').convert('RGBA')
bk_b = Image.open('game/assets/props/prop_bangku_kota_belakang.png').convert('RGBA')

for idx, nid in enumerate(sample_ids):
    y = 16 + idx * 64
    sh_im = Image.open(os.path.join(ACT_DIR, f'{nid}_act.png')).convert('RGBA')
    qa.paste(sh_im, (12, y), sh_im)
    # Composite sample sits on benches on the right side!
    sf = sh_im.crop((7 * 48, 0, 8 * 48, 64))
    sr = sh_im.crop((8 * 48, 0, 9 * 48, 64))
    sb = sh_im.crop((9 * 48, 0, 10 * 48, 64))
    if idx == 0:
        qa.paste(bk_f, (515, y + 18), bk_f)
        qa.paste(sf, (515 + 14, y + 2), sf)
    elif idx == 1:
        qa.paste(bk_r, (530, y + 4), bk_r)
        qa.paste(sr, (530 - 3, y - 6), sr)
    elif idx == 2:
        # Back-facing sit BEHIND backrest!
        qa.paste(sb, (515 + 14, y - 2), sb)
        qa.paste(bk_b, (515, y + 18), bk_b)
    elif idx == 5:
        qa.paste(bk_f, (515, y + 18), bk_f)
        qa.paste(sf, (515 + 2, y + 2), sf)
        qa.paste(Image.open('game/assets/characters/char_player_m_sit.png').crop((0,0,48,64)), (515 + 30, y + 2), Image.open('game/assets/characters/char_player_m_sit.png').crop((0,0,48,64)))
qa.save('/tmp/qa_npc_actions_v18_1.png')
print('Saved QA sheet: /tmp/qa_npc_actions_v18_1.png')
