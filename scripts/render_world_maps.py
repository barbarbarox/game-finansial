"""
render_world_maps.py — Render crisp, real full-world map images for the HarmoniOS
Landscape Zoomable World Map app (v19.0).
Includes ONLY real terrain, roads, water, buildings & street/park props — ZERO NPCs & ZERO animals!
"""
import os, json
from PIL import Image

os.makedirs('game/assets/maps', exist_ok=True)

MAPS = [
    ('town_hub', 'game/data/maps/town_hub.layout.json', 'game/assets/terrain/terrain_plate_kampung_v10.png', 'game/assets/maps/worldmap_town_hub.webp', 1.0),
    ('kota_pusat', 'game/data/maps/kota_pusat.layout.json', 'game/assets/terrain/terrain_plate_kota_v17.png', 'game/assets/maps/worldmap_kota_pusat.webp', 0.75),
    ('distrik_kampus', 'game/data/maps/distrik_kampus.layout.json', 'game/assets/terrain/terrain_plate_kampus_v20.png', 'game/assets/maps/worldmap_distrik_kampus.webp', 0.72),
]

for map_id, layout_path, fallback_plate, out_path, out_scale in MAPS:
    layout = json.load(open(layout_path))
    ts = layout.get('world', {}).get('tileSize', 32)
    w_px = layout['world']['widthTiles'] * ts
    h_px = layout['world']['heightTiles'] * ts

    plate_id = layout.get('terrain', {}).get('assetId', '')
    plate_path = f'game/assets/terrain/{plate_id}.png' if plate_id else fallback_plate
    if not os.path.exists(plate_path):
        plate_path = fallback_plate

    canvas = Image.open(plate_path).convert('RGBA')
    if canvas.size != (w_px, h_px):
        canvas = canvas.resize((w_px, h_px), Image.Resampling.NEAREST)

    draw_items = []

    # 1. All buildings (NO NPCs!)
    for o in layout.get('objects', []):
        aid = o.get('assetId', '')
        p = f'game/assets/buildings/{aid}.png'
        if not os.path.exists(p):
            p = f'game/assets/props/{aid}.png'
        if os.path.exists(p):
            x = o['x'] * ts
            y = o['y'] * ts
            draw_items.append((y, x, y, p))

    # 2. All static map props & decorations (NO animals/critters/NPCs!)
    for pr in layout.get('props', []):
        aid = pr.get('assetId', '')
        if aid.startswith('critter_') or aid.startswith('npc_'):
            continue
        p = f'game/assets/props/{aid}.png'
        if not os.path.exists(p):
            p = f'game/assets/buildings/{aid}.png'
        if os.path.exists(p):
            x = (pr['x'] + 0.5) * ts
            y = (pr['y'] + 1.0) * ts
            is_floor = bool(
                pr.get('floorLayer') or
                aid in (
                    'prop_tangga_trotoar', 'prop_dermaga_danau', 'prop_teratai_danau',
                    'prop_jembatan_kampus_utama', 'prop_jembatan_kayu_batu',
                    'prop_batu_sungai_1', 'prop_batu_sungai_2', 'prop_batu_alang_danau'
                )
            )
            is_hfence = aid in (
                'prop_pagar_parkir_h', 'prop_pagar_sambung',
                'prop_pagar_taman_kota', 'prop_pagar_danau', 'prop_pagar_kayu_panjang',
                'prop_pagar_batu_h', 'prop_pagar_sungai_batu'
            )
            is_canopy = aid in ('prop_kanopi_parkir', 'prop_gerbang_unibarox')
            depth = -150 if is_floor else (y + 32 if is_canopy else (y - 14 if is_hfence else y))
            draw_items.append((depth, x, y, p))

    draw_items.sort(key=lambda it: it[0])
    cache = {}
    for depth, cx, by, p in draw_items:
        if p not in cache:
            cache[p] = Image.open(p).convert('RGBA')
        im = cache[p]
        canvas.paste(im, (int(round(cx - im.width / 2)), int(round(by - im.height))), im)

    final_rgb = canvas.convert('RGB')
    if out_scale != 1.0:
        nw = int(round(final_rgb.width * out_scale))
        nh = int(round(final_rgb.height * out_scale))
        final_rgb = final_rgb.resize((nw, nh), Image.Resampling.LANCZOS)

    final_rgb.save(out_path, format='WEBP', quality=86, method=5)
    sz_kb = os.path.getsize(out_path) / 1024.0
    print(f'Rendered {map_id} -> {out_path} ({final_rgb.size[0]}x{final_rgb.size[1]}, {sz_kb:.1f} KB, {len(draw_items)} buildings+props, 0 NPCs, 0 animals)')
