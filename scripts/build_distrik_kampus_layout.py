"""
build_distrik_kampus_layout.py — Deterministic layout generator for
Distrik Kampus — UNIVERSITAS BAROX (`game/data/maps/distrik_kampus.layout.json`).

Generates a 96x72 tile (3072x2304 px) Citampi x Stardew University Campus with:
  - Stone Perimeter Walls (Pagar Batu Kampus) on all 4 borders
  - Monumental "UNIVERSITAS BAROX" Main Entrance Gate + Pos Satpam Kampus
  - Halte Bus Universitas Barox + South College-Town Ruko Mahasiswa
  - Expansive West Car Parking Lot & East Student Motorcycle/VIP Parking Lot with Canopies & Green Medians
  - Horizontal Rocky Campus River ("Sungai Berbatu") with 3 Arched Bridges, Cobblestone Promenade,
    Wooden Decks, Flowering Pergolas, Gazebos, Multi-Angle Benches, Mossy River Boulders,
    Swimming Swans & Ducks (`riverZones`) + Natural River Ripples & Night Fireflies
  - Grand Academic Plaza with Circular Mosaic Medallion, Tugu Universitas Barox, Flagpoles &
    5 Majestic Orthographic Campus Buildings (Fakultas Sains, Perpustakaan, Rektorat/Universitas,
    Student Center & Kantin, Auditorium)!
"""
import json
import os

OUT_PATH = 'game/data/maps/distrik_kampus.layout.json'


def main():
    objects = []
    props = []
    colliders = []
    portals = []

    def add_obj(oid, label, asset_id, x, y, fw, fh, decorative=True, night_lights=None):
        entry = {
            "id": oid,
            "label": label,
            "assetId": asset_id,
            "decorative": decorative,
            "x": round(x, 2),
            "y": round(y, 2),
            "layer": "buildings",
            "footprint": {"w": round(fw, 2), "h": round(fh, 2)}
        }
        if night_lights:
            entry["nightLights"] = night_lights
        objects.append(entry)

    def add_prop(asset_id, x, y, floor_layer=False, extra=None):
        p = {"assetId": asset_id, "x": round(x, 2), "y": round(y, 2)}
        if floor_layer:
            p["floorLayer"] = True
        if extra:
            p.update(extra)
        props.append(p)

    def add_col(name, x, y, w, h):
        colliders.append({
            "name": name,
            "x": round(x, 2),
            "y": round(y, 2),
            "w": round(w, 2),
            "h": round(h, 2)
        })

    # =========================================================================
    # 1. FIVE MAJESTIC ORTHOGRAPHIC UNIVERSITY BUILDINGS (North Academic Zone)
    # =========================================================================
    # Base line y = 22.6 — full roofs fit inside map (even 682px Rektorat starts at y=1.3!).
    # Ground-floor footprints (fh = 4.4..4.6) block walls cleanly while allowing players to
    # stroll behind buildings through the shaded north campus gardens with smooth fade!
    add_obj(
        "obj_kampus_fakultas", "Fakultas Sains & Teknologi", "bld_kampus_fakultas",
        x=10.5, y=22.6, fw=11.6, fh=4.6, decorative=False,
        night_lights=[
            {"dx": -110, "dy": -120, "color": "0xBFE8FF"},
            {"dx": 0, "dy": -65, "color": "0xFFE6A8"},
            {"dx": 110, "dy": -120, "color": "0xBFE8FF"}
        ]
    )

    add_obj(
        "obj_kampus_perpus", "Perpustakaan Pusat Universitas Barox", "bld_kampus_perpus",
        x=27.5, y=22.6, fw=11.6, fh=4.6, decorative=False,
        night_lights=[
            {"dx": -100, "dy": -150, "color": "0xFFE6A8"},
            {"dx": 0, "dy": -95, "color": "0xFFF0C4"},
            {"dx": 100, "dy": -150, "color": "0xFFE6A8"}
        ]
    )

    add_obj(
        "obj_kampus_rektorat", "Gedung Rektorat Universitas Barox", "bld_kampus",
        x=48.0, y=22.6, fw=14.6, fh=4.8, decorative=False,
        night_lights=[
            {"dx": -135, "dy": -160, "color": "0xFFE49E"},
            {"dx": 0, "dy": -115, "color": "0xFFF2C8"},
            {"dx": 135, "dy": -160, "color": "0xFFE49E"}
        ]
    )

    add_obj(
        "obj_kampus_kantin", "Student Center & Kantin Kampus", "bld_kampus_kantin",
        x=68.5, y=22.6, fw=11.2, fh=4.4, decorative=False,
        night_lights=[
            {"dx": -90, "dy": -75, "color": "0xFFD884"},
            {"dx": 90, "dy": -75, "color": "0xFFD884"}
        ]
    )

    add_obj(
        "obj_kampus_auditorium", "Auditorium Universitas Barox", "bld_kampus_auditorium",
        x=85.5, y=22.6, fw=12.0, fh=4.6, decorative=False,
        night_lights=[
            {"dx": -115, "dy": -110, "color": "0xFFE29E"},
            {"dx": 0, "dy": -75, "color": "0xFFF0C4"},
            {"dx": 115, "dy": -110, "color": "0xFFE29E"}
        ]
    )

    # =========================================================================
    # 2. SOUTH COLLEGE-TOWN RUKO MAHASISWA STRIP (Outside Campus Gate, y=71.9)
    # =========================================================================
    # Uniform height (~200-220px) orthographic shophouses so roofs sit cleanly below the road!
    add_obj("obj_ruko_mhs_w", "Ruko Mahasiswa Barat (Fotokopi, Kafe, Laundry)", "bld_blok_ruko_mahasiswa",
            x=11.0, y=71.9, fw=18.0, fh=6.6, decorative=True,
            night_lights=[{"dx": -160, "dy": -45, "color": "0xD8EEFF"}, {"dx": 0, "dy": -45, "color": "0xFFD988"}, {"dx": 160, "dy": -45, "color": "0xD8EEFF"}])
    add_obj("obj_ruko_buku_w", "Toko Buku Kampus", "bld_ruko_buku",
            x=24.2, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xFFE092"}])
    add_obj("obj_ruko_kopi_w", "Kedai Kopi Pelajar", "bld_ruko_kopi",
            x=30.4, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xFFD884"}])
    add_obj("obj_ruko_apotek_w", "Apotek Kampus", "bld_ruko_apotek",
            x=36.6, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xD4F6FF"}])

    add_obj("obj_ruko_indomart_e", "Minimarket Kampus", "bld_ruko_indomart",
            x=59.4, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xD8F2FF"}])
    add_obj("obj_ruko_bakery_e", "Bakery & Snack Kampus", "bld_ruko_bakery",
            x=65.6, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xFFE49A"}])
    add_obj("obj_ruko_ramen_e", "Kedai Ramen Mahasiswa", "bld_ruko_ramen",
            x=71.8, y=71.9, fw=5.8, fh=6.8, decorative=True,
            night_lights=[{"dx": 0, "dy": -48, "color": "0xFFC878"}])
    add_obj("obj_ruko_mhs_e", "Ruko Mahasiswa Timur (Fotokopi, Kafe, Laundry)", "bld_blok_ruko_mahasiswa",
            x=85.0, y=71.9, fw=18.0, fh=6.6, decorative=True,
            night_lights=[{"dx": -160, "dy": -45, "color": "0xD8EEFF"}, {"dx": 0, "dy": -45, "color": "0xFFD988"}, {"dx": 160, "dy": -45, "color": "0xD8EEFF"}])
    # Solid lower south border so bottom strip frames map cleanly without trapping player
    add_col("col_south_ruko_border", 0, 68.5, 96, 3.5)

    # =========================================================================
    # 3. STONE PERIMETER WALLS ("PAGAR BATU KAMPUS") ON ALL 4 CAMPUS BORDERS
    # =========================================================================
    # North Stone Wall along y = 2.6 (visible behind side buildings & gardens!)
    for wx in range(4, 93, 4):
        if 40 <= wx <= 56:
            continue  # behind towering Rektorat roof
        add_prop("prop_pagar_batu_h", wx + 0.5, 2.2)
    add_prop("prop_pagar_batu_sudut", 1.5, 2.4)
    add_prop("prop_pagar_batu_sudut", 93.5, 2.4)
    add_col("col_wall_north", 0, 0, 96, 3.0)

    # West Stone Perimeter Wall (x = 1.5, y = 4 .. 59, arched gap across river y = 36 .. 42)
    for wy in range(6, 60, 4):
        if 36 <= wy <= 42:
            continue
        add_prop("prop_pagar_batu_v", 1.5, wy)
    add_prop("prop_pagar_batu_sudut", 1.5, 35.6)
    add_prop("prop_pagar_batu_sudut", 1.5, 42.6)
    add_prop("prop_pagar_batu_sudut", 1.5, 60.4)
    add_col("col_wall_west", 0, 0, 2.6, 61.4)

    # East Stone Perimeter Wall (x = 93.5, y = 4 .. 59, arched gap across river y = 36 .. 42)
    for wy in range(6, 60, 4):
        if 36 <= wy <= 42:
            continue
        add_prop("prop_pagar_batu_v", 93.5, wy)
    add_prop("prop_pagar_batu_sudut", 93.5, 35.6)
    add_prop("prop_pagar_batu_sudut", 93.5, 42.6)
    add_prop("prop_pagar_batu_sudut", 93.5, 60.4)
    add_col("col_wall_east", 93.4, 0, 2.6, 61.4)

    # South Campus Front Stone Wall (y = 60.4) flanking UNIVERSITAS BAROX Gate & Pos Satpam!
    for wx in range(4, 37, 4):
        add_prop("prop_pagar_batu_h", wx + 0.5, 60.4)
    add_col("col_wall_south_l", 1.5, 59.8, 36.8, 1.3)

    for wx in range(56, 93, 4):
        add_prop("prop_pagar_batu_h", wx + 0.5, 60.4)
    add_col("col_wall_south_r", 54.5, 59.8, 40.0, 1.3)

    # =========================================================================
    # 4. GRAND ENTRANCE GATE "UNIVERSITAS BAROX" & POS SATPAM KAMPUS
    # =========================================================================
    # Monumental archway at center x = 47.5 (sprite center at 48.0*32)
    add_prop("prop_gerbang_unibarox", 47.5, 60.6)
    # Colliders ONLY on the left & right masonry pillars — center 5.6 tiles wide (45.2..50.8) 100% OPEN!
    add_col("col_gate_pillar_l", 41.5, 59.7, 3.6, 1.5)
    add_col("col_gate_pillar_r", 50.9, 59.7, 3.6, 1.5)

    # Pos Satpam Kampus tucked cleanly on the WEST flank of the Main Gate so its red-white
    # boom barrier arm points naturally right toward the gate entrance lane!
    add_prop("prop_pos_satpam_kampus", 39.2, 60.6)
    add_col("col_pos_satpam", 36.8, 58.6, 4.8, 2.4)

    # Decorative stone flower planters & flagpoles framing the Main Gate Boulevard!
    add_prop("prop_planter_kampus", 42.2, 61.5)
    add_prop("prop_planter_kampus", 52.8, 61.5)
    add_prop("prop_lampu_taman_ganda", 43.2, 57.5)
    add_prop("prop_lampu_taman_ganda", 51.8, 57.5)
    add_prop("prop_lampu_taman_ganda", 43.2, 51.0)
    add_prop("prop_lampu_taman_ganda", 51.8, 51.0)
    add_prop("prop_lampu_taman_ganda", 43.2, 45.2)
    add_prop("prop_lampu_taman_ganda", 51.8, 45.2)

    # Mading Kampus & Peta Kampus on the Grand Boulevard just inside the gate!
    add_prop("prop_mading_kampus", 42.4, 48.0)
    add_col("col_mading_w", 41.4, 47.3, 2.2, 1.0)
    add_prop("prop_mading_kampus", 52.6, 48.0)
    add_col("col_mading_e", 51.6, 47.3, 2.2, 1.0)

    # =========================================================================
    # 5. HALTE BUS UNIVERSITAS BAROX & FRONT AVENUE STREET PROPS
    # =========================================================================
    add_prop("prop_halte_bus", 20.5, 62.1)
    add_col("col_halte_kampus", 18.6, 60.9, 4.0, 1.5)
    add_prop("prop_bus_kota", 20.5, 64.9)
    add_col("col_bus_kampus", 17.8, 63.6, 5.8, 1.8)
    add_prop("prop_bangku_kota", 15.2, 62.1)
    add_col("col_bench_halte", 14.3, 61.4, 2.2, 0.9)
    add_prop("prop_tong_pilah_kota", 24.4, 62.1)
    add_prop("prop_peta_kota_sign", 26.8, 62.1)
    add_prop("prop_vending_machine", 28.8, 62.1)
    add_col("col_vending_halte", 28.3, 61.2, 1.3, 1.1)

    # Streetlights & trees along front south campus sidewalk
    for lx in (6, 12, 33, 59, 67, 75, 83, 90):
        add_prop("prop_lampu_jalan_kota", lx, 62.2)
    for tx in (4.5, 10.0, 32.5, 62.5, 71.5, 80.5, 89.5):
        add_prop("prop_pohon_tabebuya" if int(tx) % 2 == 0 else "prop_pohon_kota", tx, 61.8)
    add_prop("prop_lampu_lalu_lintas", 43.2, 62.6)
    add_prop("prop_lampu_lalu_lintas", 52.0, 62.6)

    # =========================================================================
    # 6. EXPANSIVE & ATTRACTIVE CAMPUS PARKING LOTS (West Cars & East Motos)
    # =========================================================================
    # ── WEST CAR PARKING LOT (x = 4.5 .. 41.8, y = 45.4 .. 59.4) ──
    # 3 Shaded Parking Canopies aligned cleanly over 2-bay car pairs (bays 0-1, 3-4, 6-7)!
    add_prop("prop_kanopi_parkir", 8.7, 49.4)
    add_prop("prop_kanopi_parkir", 18.3, 49.4)
    add_prop("prop_kanopi_parkir", 27.9, 49.4)
    # Parked Cars neatly centered inside their white 3.2-tile stalls beneath the canopies!
    west_north_cars = [
        ("prop_mobil_topdown_1", 7.1, 48.6),
        ("prop_mobil_topdown_2", 10.3, 48.6),
        ("prop_mobil_topdown_3", 16.7, 48.6),
        ("prop_mobil_topdown_1", 19.9, 48.6),
        ("prop_mobil_topdown_2", 26.3, 48.6),
    ]
    for idx, (aid, cx, cy) in enumerate(west_north_cars):
        add_prop(aid, cx, cy)
        add_col(f"col_car_wn_{idx}", cx - 0.6, cy - 2.3, 2.0, 2.7)

    # Campus Bicycle Parking Zone on east end of West North Row!
    add_prop("prop_rak_sepeda_kota", 34.0, 47.4)
    add_col("col_bike_rack_1", 32.8, 46.3, 2.6, 1.3)
    add_prop("prop_rak_sepeda_kota", 37.8, 47.4)
    add_col("col_bike_rack_2", 36.6, 46.3, 2.6, 1.3)
    add_prop("prop_rambu_sepeda_kota", 39.8, 47.3)

    # Parked Cars in West South Row (leaving open stalls for airy realism!)
    west_south_cars = [
        ("prop_mobil_topdown_3", 7.1, 58.2),
        ("prop_mobil_topdown_1", 13.5, 58.2),
        ("prop_mobil_topdown_2", 16.7, 58.2),
        ("prop_mobil_topdown_3", 23.1, 58.2),
        ("prop_mobil_topdown_1", 29.5, 58.2),
        ("prop_mobil_topdown_2", 32.7, 58.2),
    ]
    for idx, (aid, cx, cy) in enumerate(west_south_cars):
        add_prop(aid, cx, cy)
        add_col(f"col_car_ws_{idx}", cx - 0.6, cy - 2.3, 2.0, 2.7)

    # Ticket post & parking sign neatly facing the West Parking entry crosswalk!
    add_prop("prop_pos_parkir", 39.6, 53.6)
    add_col("col_pos_parkir_w", 37.9, 51.6, 3.6, 2.1)
    add_prop("prop_papan_parkir", 40.8, 57.8)

    # West Green Landscaped Median Island (x = 7.8 .. 37.2, y = 51.8 .. 53.6)
    add_col("col_median_west", 7.8, 51.8, 29.4, 1.8)
    for mx in (10.5, 18.5, 26.5, 34.5):
        add_prop("prop_pohon_tabebuya" if int(mx) % 4 == 2 else "prop_pohon_kota", mx, 52.6)
    for lx in (14.5, 22.5, 30.5):
        add_prop("prop_lampu_taman_ganda", lx, 52.5)
    for fx in (12.5, 20.5, 28.5):
        add_prop("prop_planter_kampus", fx, 52.6)

    # ── EAST STUDENT MOTORCYCLE & VIP PARKING LOT (x = 54.2 .. 91.5, y = 45.4 .. 59.4) ──
    # 6 Symmetrical Shaded Parking Canopies covering all 32 student motorcycle bays!
    for kx in (60.6, 68.8, 77.0):
        add_prop("prop_kanopi_parkir", kx, 48.8)
        add_prop("prop_kanopi_parkir", kx, 59.1)

    # Neatly parked colorful student motorcycles (North row — leaving open bays too!)
    moto_colors = ["prop_motor_merah", "prop_motor_biru", "prop_motor_hitam"]
    north_moto_slots = [0, 1, 2, 4, 5, 6, 8, 9, 11, 12, 14]
    for k, slot_i in enumerate(north_moto_slots):
        mx = 58.0 + slot_i * 1.5
        add_prop(moto_colors[k % 3], mx, 47.6)
    add_col("col_moto_row_n", 57.5, 46.2, 23.0, 1.8)

    # South student motorcycle row (leaving eastern bays open for player to park!)
    south_moto_slots = [0, 1, 3, 4, 5, 7, 8, 10, 11, 13]
    for k, slot_i in enumerate(south_moto_slots):
        mx = 58.0 + slot_i * 1.5
        add_prop(moto_colors[(k + 1) % 3], mx, 58.0)
    add_col("col_moto_row_s", 57.5, 56.6, 21.5, 1.8)

    # East VIP / Lecturer Gold-Bay Cars!
    east_vip_cars = [
        ("prop_mobil_topdown_2", 84.4, 48.6),
        ("prop_mobil_topdown_3", 87.8, 48.6),
        ("prop_mobil_topdown_1", 87.8, 58.2),
    ]
    for idx, (aid, cx, cy) in enumerate(east_vip_cars):
        add_prop(aid, cx, cy)
        add_col(f"col_car_evip_{idx}", cx - 0.6, cy - 2.3, 2.0, 2.7)

    # East Parking ticket booth & sign neatly facing the East Parking entry crosswalk!
    add_prop("prop_pos_parkir", 55.6, 53.6)
    add_col("col_pos_parkir_e", 53.9, 51.6, 3.6, 2.1)
    add_prop("prop_papan_parkir", 54.6, 57.8)

    # East Green Landscaped Median Island (x = 58.8 .. 86.2, y = 51.8 .. 53.6)
    add_col("col_median_east", 58.8, 51.8, 27.4, 1.8)
    for mx in (61.5, 69.5, 77.5, 84.5):
        add_prop("prop_pohon_tabebuya" if int(mx) % 4 == 1 else "prop_pohon_kota", mx, 52.6)
    for lx in (65.5, 73.5, 81.0):
        add_prop("prop_lampu_taman_ganda", lx, 52.5)
    add_prop("prop_vending_machine", 67.5, 52.6)
    add_prop("prop_tong_pilah_kota", 75.5, 52.6)
    add_prop("prop_bangku_kota", 71.5, 52.9)

    # =========================================================================
    # 7. HORIZONTAL ROCKY RIVER PARK ("TAMAN KANAL BAROX", y = 33 .. 45)
    # =========================================================================
    # ── 3 BRIDGES (floorLayer = True so player & NPCs walk cleanly OVER planks!) ──
    # Grand Center Main Bridge (6x7 tiles centered at x=48.0, balanced evenly on both banks!)
    add_prop("prop_jembatan_kampus_utama", 47.5, 42.3, floor_layer=True)
    # West Wooden-Stone Garden Footbridge (centered at x=20.5)
    add_prop("prop_jembatan_kayu_batu", 20.0, 42.0, floor_layer=True)
    # East Wooden-Stone Garden Footbridge (centered at x=75.5)
    add_prop("prop_jembatan_kayu_batu", 75.0, 42.0, floor_layer=True)

    # River Water Colliders SPLIT cleanly around the 3 walkable bridge decks!
    # West bridge deck walkable x = 19.0 .. 22.0
    # Center main bridge deck walkable x = 45.4 .. 50.6
    # East bridge deck walkable x = 74.0 .. 77.0
    add_col("col_river_seg_1", 2.0, 36.7, 17.0, 4.9)
    add_col("col_river_seg_2", 22.0, 36.7, 23.4, 4.9)
    add_col("col_river_seg_3", 50.6, 36.7, 23.4, 4.9)
    add_col("col_river_seg_4", 77.0, 36.7, 17.0, 4.9)

    # Bridge side parapet guards (thin colliders along bridge edges so you stay on the deck)
    add_col("col_bridge_w_l", 18.4, 36.4, 0.7, 5.4)
    add_col("col_bridge_w_r", 21.9, 36.4, 0.7, 5.4)
    add_col("col_bridge_c_l", 44.7, 36.4, 0.8, 5.4)
    add_col("col_bridge_c_r", 50.5, 36.4, 0.8, 5.4)
    add_col("col_bridge_e_l", 73.4, 36.4, 0.7, 5.4)
    add_col("col_bridge_e_r", 76.9, 36.4, 0.7, 5.4)

    # ── MOSSY RIVER BOULDERS, WATER LILIES & REEDS INSIDE THE ROCKY RIVER! ──
    boulder_spots = [
        ("prop_batu_sungai_1", 5.8, 37.3),
        ("prop_batu_sungai_2", 11.2, 40.3),
        ("prop_batu_sungai_1", 15.6, 37.4),
        ("prop_batu_sungai_1", 26.2, 37.4),
        ("prop_batu_sungai_2", 34.8, 40.2),
        ("prop_batu_sungai_1", 41.2, 37.5),
        ("prop_batu_sungai_2", 54.4, 40.2),
        ("prop_batu_sungai_1", 62.0, 37.4),
        ("prop_batu_sungai_2", 70.2, 40.3),
        ("prop_batu_sungai_1", 81.5, 37.4),
        ("prop_batu_sungai_2", 86.4, 40.3),
        ("prop_batu_sungai_1", 90.2, 37.4),
    ]
    for aid, bx, by in boulder_spots:
        add_prop(aid, bx, by, floor_layer=True)

    for lx, ly in [(9.5, 39.2), (16.2, 38.0), (29.5, 39.5), (38.0, 38.2), (57.5, 38.4), (66.5, 39.4), (84.8, 39.1)]:
        add_prop("prop_teratai_danau", lx, ly, floor_layer=True)
    for rx, ry in [(4.2, 36.4), (17.2, 36.4), (24.0, 36.4), (42.8, 36.4), (52.4, 36.4), (71.6, 36.4), (78.8, 36.4), (91.2, 36.4)]:
        add_prop("prop_batu_alang_danau", rx, ry, floor_layer=True)

    # ── LOW STONE-AND-WOOD RIVERSIDE BALUSTRADE ALONG BOTH STONE PROMENADES ──
    balustrade_xs = [4.8, 16.0, 25.2, 40.0, 55.2, 69.5, 79.4, 90.2]
    for bx in balustrade_xs:
        add_prop("prop_pagar_sungai_batu", bx, 36.5)
        add_prop("prop_pagar_sungai_batu", bx, 42.0)

    # ── NORTH PROMENADE ("Taman Kayu + Trotoar Berbatu", y = 33.0 .. 36.6) ──
    # 2 Wooden Study Gazebos on the center-west & center-east timber decks!
    add_prop("prop_gazebo_danau", 33.0, 35.2)
    add_col("col_gazebo_n_w", 30.8, 33.4, 4.4, 1.8)
    add_prop("prop_gazebo_danau", 62.0, 35.2)
    add_col("col_gazebo_n_e", 59.8, 33.4, 4.4, 1.8)

    # 2 Flowering Wooden Pergolas on far-west & far-east north timber decks!
    add_prop("prop_pergola_kayu", 11.2, 35.2)
    add_col("col_pergola_n_w", 9.4, 33.5, 3.6, 1.5)
    add_prop("prop_pergola_kayu", 83.8, 35.2)
    add_col("col_pergola_n_e", 82.0, 33.5, 3.6, 1.5)

    # Sittable Wooden Benches along North Promenade facing SOUTH toward the swans!
    north_benches = [
        ("prop_bangku_danau", 7.0, 34.4),
        ("prop_bangku_danau", 16.5, 34.4),
        ("prop_bangku_danau", 26.2, 34.4),
        ("prop_bangku_danau", 40.5, 34.4),
        ("prop_bangku_danau", 54.5, 34.4),
        ("prop_bangku_danau", 69.0, 34.4),
        ("prop_bangku_danau", 79.2, 34.4),
        ("prop_bangku_danau", 89.2, 34.4),
    ]
    for idx, (aid, bx, by) in enumerate(north_benches):
        add_prop(aid, bx, by)
        add_col(f"col_bench_rn_{idx}", bx - 0.7, by - 0.3, 2.2, 0.9)

    # ── SOUTH PROMENADE ("Taman Kayu + Trotoar Berbatu", y = 41.6 .. 45.0) ──
    # 2 Flowering Wooden Pergolas on south-center timber decks!
    add_prop("prop_pergola_kayu", 32.8, 44.0)
    add_col("col_pergola_s_w", 31.0, 42.4, 3.6, 1.4)
    add_prop("prop_pergola_kayu", 62.2, 44.0)
    add_col("col_pergola_s_e", 60.4, 42.4, 3.6, 1.4)

    # Sittable Wooden Benches facing NORTH (_belakang) so player & NPCs look straight at the rocky swan river!
    south_benches = [
        ("prop_bangku_danau_belakang", 11.5, 43.8),
        ("prop_bangku_danau_belakang", 25.8, 43.8),
        ("prop_bangku_danau_belakang", 40.2, 43.8),
        ("prop_bangku_danau_belakang", 54.8, 43.8),
        ("prop_bangku_danau_belakang", 69.2, 43.8),
        ("prop_bangku_danau_belakang", 83.8, 43.8),
    ]
    for idx, (aid, bx, by) in enumerate(south_benches):
        add_prop(aid, bx, by)
        add_col(f"col_bench_rs_{idx}", bx - 0.7, by - 0.3, 2.2, 0.9)

    # Classic Riverside Garden Lamps, Trees, Planters & Sorting Bins along BOTH riverbanks!
    for lx in (5.0, 17.8, 23.2, 38.2, 43.5, 51.5, 56.8, 72.2, 77.8, 90.5):
        add_prop("prop_lampu_taman_klasik", lx, 35.6)
        add_prop("prop_lampu_taman_klasik", lx, 42.6)

    for tx in (4.2, 23.8, 42.2, 52.8, 71.2, 91.2):
        add_prop("prop_pohon_rindang_danau" if int(tx) % 2 == 0 else "prop_pohon_tabebuya", tx, 33.4)
        add_prop("prop_pohon_tabebuya" if int(tx) % 2 == 0 else "prop_pohon_rindang_danau", tx, 44.5)

    for px in (18.0, 22.8, 44.0, 51.0, 72.8, 77.4):
        add_prop("prop_planter_kampus", px, 35.2)
        add_prop("prop_planter_kampus", px, 43.2)

    for bx in (17.2, 43.0, 52.0, 78.2):
        add_prop("prop_tong_pilah_kota", bx, 34.0)
        add_prop("prop_tong_pilah_kota", bx, 44.2)

    # =========================================================================
    # 8. GRAND ACADEMIC PLAZA CENTERPIECE ("TUGU UNIVERSITAS BAROX" & GARDENS)
    # =========================================================================
    add_prop("prop_tugu_unibarox", 47.5, 28.8)
    add_col("col_tugu_unibarox", 46.1, 26.5, 3.8, 2.5)

    # Ceremonial Flagpoles flanking Tugu & Rektorat Plaza!
    add_prop("prop_tiang_bendera", 42.2, 25.0)
    add_prop("prop_tiang_bendera", 52.8, 25.0)

    # 4 Angled Benches framing the Circular Mosaic Medallion!
    add_prop("prop_bangku_kota_kanan", 42.4, 28.4)
    add_col("col_bench_plaza_w", 41.9, 27.3, 1.3, 2.1)
    add_prop("prop_bangku_kota_kiri", 52.6, 28.4)
    add_col("col_bench_plaza_e", 52.1, 27.3, 1.3, 2.1)

    # Additional Academic Plaza benches, shade trees, planters, bike racks & vending machines!
    plaza_benches = [
        ("prop_bangku_kota", 10.0, 25.6),
        ("prop_bangku_kota", 27.0, 25.6),
        ("prop_bangku_kota", 68.0, 25.6),
        ("prop_bangku_kota", 85.0, 25.6),
    ]
    for idx, (aid, bx, by) in enumerate(plaza_benches):
        add_prop(aid, bx, by)
        add_col(f"col_bench_pl_{idx}", bx - 0.7, by - 0.3, 2.2, 0.9)

    for px, py in [
        (5.5, 24.5), (15.5, 24.5), (22.5, 24.5), (32.5, 24.5),
        (63.5, 24.5), (73.5, 24.5), (80.5, 24.5), (90.5, 24.5)
    ]:
        add_prop("prop_planter_kampus", px, py)

    # Shady campus trees in garden pockets between the 5 buildings!
    for tx, ty in [
        (18.5, 19.5), (18.5, 26.8), (36.8, 19.5), (36.8, 26.8),
        (58.8, 19.5), (58.8, 26.8), (76.8, 19.5), (76.8, 26.8),
        (4.5, 29.0), (90.5, 29.0)
    ]:
        add_prop("prop_pohon_tabebuya" if int(tx + ty) % 2 == 0 else "prop_pohon_kota", tx, ty)
        add_col(f"col_ptree_{int(tx)}_{int(ty)}", tx - 0.2, ty - 0.2, 1.4, 0.9)

    # Classic Plaza Lamps along Academic Plaza
    for lx in (8.0, 18.5, 29.5, 39.0, 56.0, 66.0, 76.5, 87.5):
        add_prop("prop_lampu_taman_ganda", lx, 28.8)

    # Student Center vending machine & Perpustakaan bike rack
    add_prop("prop_vending_machine", 62.0, 23.0)
    add_col("col_vending_sc", 61.5, 22.1, 1.3, 1.1)
    add_prop("prop_rak_sepeda_kota", 20.0, 23.2)
    add_col("col_bike_perpus", 18.8, 22.1, 2.6, 1.3)
    add_prop("prop_mading_kampus", 36.8, 23.2)
    add_col("col_mading_plaza", 35.8, 22.4, 2.2, 1.0)

    # Lush forest trees tucked behind the North Perimeter Wall (y = 1.4..8.5)
    for bx in (5.0, 12.0, 18.5, 26.0, 35.0, 60.0, 69.0, 76.5, 84.0, 90.5):
        add_prop("prop_pohon_rindang_danau" if int(bx) % 2 == 0 else "prop_pohon_tabebuya", bx, 6.2)

    # =========================================================================
    # 9. INTERACTABLES (Halte Bus Kampus, Gedung Rektorat -> `kampus`, Info Signs)
    # =========================================================================
    interactables = [
        {
            "id": "bus_stop_kampus",
            "type": "bus_stop",
            "label": "Halte Bus Universitas Barox (Naik Bus)",
            "prompt": "Tekan [E] Naik Bus Trans-Harmoni",
            "x": 18.8,
            "y": 61.8,
            "w": 4.2,
            "h": 1.8,
            "originArea": "distrik_kampus"
        },
        {
            "id": "door_kampus_rektorat",
            "type": "door",
            "label": "Masuk Universitas Barox (Gedung Utama)",
            "prompt": "Tekan [E] Masuk Gedung Utama Universitas Barox",
            "x": 46.2,
            "y": 22.0,
            "w": 3.6,
            "h": 1.6,
            "targetMap": "kampus",
            "targetSpawn": "from_hub",
            "openingHoursId": "kampus",
            "postSmaOnly": True
        },
        {
            "id": "door_kampus_fakultas",
            "type": "door",
            "label": "Masuk Fakultas Sains & Teknologi",
            "prompt": "Tekan [E] Masuk Fakultas Sains & Teknologi (Lab & Ujian UTS/UAS)",
            "x": 9.0,
            "y": 22.0,
            "w": 3.4,
            "h": 1.6,
            "targetMap": "kampus_fakultas",
            "targetSpawn": "from_hub",
            "openingHoursId": "kampus_fakultas",
            "postSmaOnly": True
        },
        {
            "id": "door_kampus_perpus",
            "type": "door",
            "label": "Masuk Perpustakaan Pusat Universitas Barox",
            "prompt": "Tekan [E] Masuk Perpustakaan Pusat (Riset & Skripsi)",
            "x": 26.0,
            "y": 22.0,
            "w": 3.4,
            "h": 1.6,
            "targetMap": "kampus_perpus",
            "targetSpawn": "from_hub",
            "openingHoursId": "kampus_perpus",
            "postSmaOnly": True
        },
        {
            "id": "door_kampus_kantin",
            "type": "door",
            "label": "Masuk Student Center & Kantin Kampus",
            "prompt": "Tekan [E] Masuk Student Center & Kantin (UKM & Koperasi)",
            "x": 67.0,
            "y": 22.0,
            "w": 3.4,
            "h": 1.6,
            "targetMap": "kampus_kantin",
            "targetSpawn": "from_hub",
            "openingHoursId": "kampus_kantin",
            "postSmaOnly": True
        },
        {
            "id": "door_kampus_auditorium",
            "type": "door",
            "label": "Masuk Auditorium Universitas Barox",
            "prompt": "Tekan [E] Masuk Auditorium (Seminar Tamu & Wisuda Sarjana)",
            "x": 84.0,
            "y": 22.0,
            "w": 3.4,
            "h": 1.6,
            "targetMap": "kampus_auditorium",
            "targetSpawn": "from_hub",
            "openingHoursId": "kampus_auditorium",
            "postSmaOnly": True
        },
        {
            "id": "info_pos_satpam",
            "type": "info_sign",
            "label": "Pos Satpam Universitas Barox",
            "prompt": "Tekan [E] Info Pos Satpam Gerbang",
            "x": 38.2,
            "y": 60.8,
            "w": 3.2,
            "h": 1.6,
            "message": "Pos Satpam Universitas Barox: Parkir mobil di sisi kiri, parkir motor mahasiswa & VIP di sisi kanan. Jangan lupa kunci ganda helm!"
        },
        {
            "id": "info_tugu_unibarox",
            "type": "info_sign",
            "label": "Tugu Universitas Barox",
            "prompt": "Tekan [E] Baca Prasasti Tugu",
            "x": 46.2,
            "y": 28.8,
            "w": 3.6,
            "h": 1.5,
            "message": "Prasasti Tugu Universitas Barox: \"Ilmu yang Mandiri, Karakter yang Berintegritas — Melangkah Pasti Menuju Masa Depan.\""
        },
        {
            "id": "info_mading_kampus",
            "type": "info_sign",
            "label": "Mading Informasi Kampus",
            "prompt": "Tekan [E] Baca Mading Kampus",
            "x": 41.2,
            "y": 48.2,
            "w": 2.8,
            "h": 1.5,
            "message": "Mading Universitas Barox: Pendaftaran 3 UKM dibuka di Student Center! Raih IPK ≥ 3,50 saat UAS di Fakultas Sains untuk Beasiswa Penuh Gratis UKT!"
        },
        {
            "id": "info_taman_sungai",
            "type": "info_sign",
            "label": "Plang Taman Sungai Berbatu",
            "prompt": "Tekan [E] Baca Info Taman Sungai",
            "x": 32.0,
            "y": 35.0,
            "w": 3.2,
            "h": 1.4,
            "message": "Taman Sungai Berbatu Universitas Barox: Kawasan konservasi angsa & itik kampus. Silakan duduk santai di bangku kayu dan jaga kebersihan air."
        },
        {
            "id": "info_parkir_barat",
            "type": "info_sign",
            "label": "Papan Parkir Mobil & Sepeda Barat",
            "prompt": "Tekan [E] Info Parkir Barat",
            "x": 39.2,
            "y": 56.8,
            "w": 2.6,
            "h": 1.4,
            "message": "Area Parkir Mobil & Rak Sepeda Mahasiswa Universitas Barox — gratis bagi civitas akademika dengan kartu mahasiswa."
        },
        {
            "id": "info_parkir_timur",
            "type": "info_sign",
            "label": "Papan Parkir Motor Mahasiswa Timur",
            "prompt": "Tekan [E] Info Parkir Timur",
            "x": 54.0,
            "y": 56.8,
            "w": 2.6,
            "h": 1.4,
            "message": "Area Parkir Motor Mahasiswa & Dosen Universitas Barox dilengkapi kanopi teduh dan pos keamanan 24 jam."
        },
        {
            "id": "info_mading_plaza",
            "type": "info_sign",
            "label": "Papan Pengumuman Plaza Akademik",
            "prompt": "Tekan [E] Baca Pengumuman Plaza",
            "x": 35.8,
            "y": 23.0,
            "w": 2.6,
            "h": 1.4,
            "message": "Jadwal Seminar Tamu & Prosesi Wisuda Sarjana digelar di Auditorium Timur. Bimbingan Skripsi Semester 7–8 dilayani Prof. Darmawan!"
        }
    ]

    # Warm night landmark spotlights (Gate Sign, Tugu Torch, 4 Main Bridge Lanterns, Pos Satpam)
    night_lights = [
        {"x": 48.0, "y": 58.6, "radius": 150, "color": "#FFE49E", "intensity": 0.42},
        {"x": 39.2, "y": 59.5, "radius": 105, "color": "#FFE6A8", "intensity": 0.34},
        {"x": 48.0, "y": 25.4, "radius": 145, "color": "#FFD466", "intensity": 0.45},
        {"x": 45.6, "y": 36.2, "radius": 92,  "color": "#FFD984", "intensity": 0.36},
        {"x": 50.4, "y": 36.2, "radius": 92,  "color": "#FFD984", "intensity": 0.36},
        {"x": 45.6, "y": 41.2, "radius": 92,  "color": "#FFD984", "intensity": 0.36},
        {"x": 50.4, "y": 41.2, "radius": 92,  "color": "#FFD984", "intensity": 0.36},
        {"x": 33.5, "y": 34.0, "radius": 110, "color": "#FFD278", "intensity": 0.34},
        {"x": 62.5, "y": 34.0, "radius": 110, "color": "#FFD278", "intensity": 0.34}
    ]

    # =========================================================================
    # 10. ASSEMBLE FINAL `distrik_kampus.layout.json`
    # =========================================================================
    layout = {
        "id": "distrik_kampus",
        "displayName": "Universitas Barox",
        "type": "exterior",
        "version": 20,
        "world": {
            "widthTiles": 96,
            "heightTiles": 72,
            "tileSize": 32,
            "spawn": {"x": 48.0, "y": 62.6},
            "spawns": {
                "default": {"x": 48.0, "y": 62.6},
                "from_bus": {"x": 20.5, "y": 62.8},
                "from_town_hub": {"x": 20.5, "y": 62.8},
                "from_kota_pusat": {"x": 20.5, "y": 62.8},
                "from_kampus": {"x": 48.0, "y": 23.8},
                "from_fakultas": {"x": 10.5, "y": 23.8},
                "from_perpus": {"x": 27.5, "y": 23.8},
                "from_kantin": {"x": 68.5, "y": 23.8},
                "from_auditorium": {"x": 85.5, "y": 23.8},
                "from_gate": {"x": 48.0, "y": 62.6}
            }
        },
        "terrain": {
            "mode": "plate",
            "assetId": "terrain_plate_kampus_v20",
            "width": 3072,
            "height": 2304
        },
        "riverZones": [
            {
                "x0": 3.5,
                "x1": 92.5,
                "y0": 37.3,
                "y1": 40.9,
                "bridges": [20.5, 48.0, 75.5],
                "swans": 4,
                "ducks": 5
            }
        ],
        "meadowFireflyZones": [
            {"x": 4, "y": 32, "w": 88, "h": 14},
            {"x": 16, "y": 14, "w": 64, "h": 16}
        ],
        "objects": objects,
        "props": props,
        "colliders": colliders,
        "interactables": interactables,
        "nightLights": night_lights,
        "npcs": []
    }

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
    print(f'Wrote {OUT_PATH}: {len(objects)} buildings, {len(props)} props, {len(colliders)} colliders, {len(interactables)} interactables')


if __name__ == '__main__':
    main()
