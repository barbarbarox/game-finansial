#!/usr/bin/env python3
"""
Life Journey v8.0 — Dual-District Exterior Map Builder.

Splits the world cleanly into two distinct exterior maps connected by Halte Bus Trans-Harmoni:
  1. `town_hub.layout.json` (46x32) — Kawasan Awal (Rumah, SMA, Masjid, Mini Mart, Kosmetik,
     SPBU, Gym, Game Center + Parking Lots + Parked Cars/Scooters + East Halte Bus)
  2. `kota_pusat.layout.json` (48x32) — Pusat Kota Harmoni (Universitas, Perkantoran,
     Rumah Kos, Apartemen + 5 Decorative City Landmarks + Parking Lots + West Halte Bus)

Also updates `data/maps/index.json` and the exit doors of `kampus`, `kantor`,
`hunian_kos`, and `apartemen` to return to `kota_pusat`.
"""
import json
from pathlib import Path

MAPS = Path("/home/abarox/Desktop/prototipe web statis game/game/data/maps")


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {path.name}")


def build_town_hub():
    """46x32 Kawasan Awal — Suburban Kota Harmoni Lama."""
    return {
        "version": 4,
        "id": "town_hub",
        "displayName": "Kawasan Awal · Kota Harmoni",
        "type": "exterior",
        "terrain": {
            "mode": "plate",
            "assetId": "terrain_plate_hub_v8"
        },
        "world": {
            "widthTiles": 46,
            "heightTiles": 32,
            "tileSize": 32,
            "spawn": {"x": 6, "y": 27.5},
            "spawns": {
                "default": {"x": 6, "y": 27.5},
                "from_home": {"x": 6, "y": 27.5},
                "from_masjid": {"x": 15, "y": 27.5},
                "from_school": {"x": 9, "y": 11.5},
                "from_minimarket": {"x": 27, "y": 11.2},
                "from_kosmetik": {"x": 35, "y": 11.2},
                "from_spbu": {"x": 27.5, "y": 23.5},
                "from_gym": {"x": 26.5, "y": 30.2},
                "from_gamecenter": {"x": 35.5, "y": 30.2},
                "from_bus": {"x": 41.5, "y": 14.4}
            }
        },
        "ground": [
            {"type": "rumput", "x": 0, "y": 0, "w": 46, "h": 32},
            {"type": "trotoar", "x": 0, "y": 14, "w": 46, "h": 4},
            {"type": "jalan", "x": 0, "y": 15, "w": 46, "h": 2},
            {"type": "trotoar", "x": 19, "y": 0, "w": 4, "h": 32},
            {"type": "jalan", "x": 20, "y": 0, "w": 2, "h": 32}
        ],
        "objects": [
            {
                "id": "obj_sekolah",
                "label": "SMA Negeri 1",
                "assetId": "bld_sekolah",
                "x": 9.5,
                "y": 10.5,
                "layer": "buildings",
                "footprint": {"w": 13, "h": 4},
                "nightLights": [{"dx": -120, "dy": -65}, {"dx": 0, "dy": -65}, {"dx": 120, "dy": -65}]
            },
            {
                "id": "obj_minimarket",
                "label": "Mini Mart Harmoni",
                "assetId": "bld_minimarket",
                "x": 27,
                "y": 10.2,
                "layer": "buildings",
                "footprint": {"w": 8, "h": 3.5},
                "nightLights": [{"dx": -45, "dy": -45}, {"dx": 45, "dy": -45}]
            },
            {
                "id": "obj_kosmetik",
                "label": "Toko Cantik Kosmetik",
                "assetId": "bld_toko_kosmetik",
                "x": 35.2,
                "y": 10.2,
                "layer": "buildings",
                "footprint": {"w": 7, "h": 3.5},
                "nightLights": [{"dx": 0, "dy": -52, "color": "0xFFAED0"}]
            },
            {
                "id": "obj_rumah",
                "label": "Rumah Orang Tua",
                "assetId": "bld_rumah_pemain",
                "x": 5.8,
                "y": 26.5,
                "layer": "buildings",
                "footprint": {"w": 8.5, "h": 4},
                "nightLights": [{"dx": -45, "dy": -56}, {"dx": 45, "dy": -56}]
            },
            {
                "id": "obj_masjid",
                "label": "Masjid Al-Harmoni",
                "assetId": "bld_masjid",
                "x": 15,
                "y": 26.5,
                "layer": "buildings",
                "footprint": {"w": 7, "h": 4},
                "nightLights": [{"dx": -36, "dy": -56, "color": "0xFFE3A0"}, {"dx": 36, "dy": -56, "color": "0xFFE3A0"}]
            },
            {
                "id": "obj_spbu",
                "label": "SPBU Harmoni",
                "assetId": "bld_spbu",
                "x": 27.5,
                "y": 22.8,
                "layer": "buildings",
                "footprint": {"w": 8.5, "h": 3},
                "nightLights": [{"dx": -50, "dy": -46}, {"dx": 50, "dy": -46}]
            },
            {
                "id": "obj_gym",
                "label": "Gym Harmoni",
                "assetId": "bld_gym",
                "x": 26.8,
                "y": 29.4,
                "layer": "buildings",
                "footprint": {"w": 7.5, "h": 3.5},
                "nightLights": [{"dx": 0, "dy": -48, "color": "0xFFD08A"}]
            },
            {
                "id": "obj_game_center",
                "label": "Pixel Arena Game Center",
                "assetId": "bld_game_center",
                "x": 35.5,
                "y": 29.4,
                "layer": "buildings",
                "footprint": {"w": 7.5, "h": 3.5},
                "nightLights": [{"dx": -40, "dy": -50, "color": "0xB388FF"}, {"dx": 40, "dy": -50, "color": "0x64F5E8"}]
            },
            {
                "id": "obj_halte_awal",
                "label": "Halte Bus Trans-Harmoni",
                "assetId": "prop_halte_bus",
                "x": 41.8,
                "y": 13.8,
                "layer": "buildings",
                "footprint": {"w": 3.8, "h": 1.6},
                "nightLights": [{"dx": 0, "dy": -36, "color": "0xBCE6FF"}]
            }
        ],
        "props": [
            # Bus Trans-Harmoni waiting in the East Bus Bay!
            {"assetId": "prop_bus_kota", "x": 41.5, "y": 15.4},

            # Parkiran SMA (x=13..18, y=11..13)
            {"assetId": "prop_papan_parkir", "x": 12.6, "y": 11.2},
            {"assetId": "prop_motor_merah", "x": 13.6, "y": 11.8},
            {"assetId": "prop_motor_biru", "x": 15.1, "y": 11.8},
            {"assetId": "prop_motor_hitam", "x": 16.6, "y": 11.8},

            # Parkiran Mini Mart (x=23..29, y=11..13)
            {"assetId": "prop_papan_parkir", "x": 22.8, "y": 11.2},
            {"assetId": "prop_mobil_putih", "x": 24.4, "y": 11.7},
            {"assetId": "prop_motor_merah", "x": 27.6, "y": 11.8},

            # Parkiran Toko Kosmetik (x=33..38, y=11..13)
            {"assetId": "prop_papan_parkir", "x": 32.6, "y": 11.2},
            {"assetId": "prop_mobil_sedan_merah", "x": 35.0, "y": 11.7},
            {"assetId": "prop_pot_bunga", "x": 31.6, "y": 10.5},
            {"assetId": "prop_pot_bunga", "x": 38.4, "y": 10.5},

            # Parkiran SPBU / Gym / Game Center (x=31..38, y=20..22)
            {"assetId": "prop_papan_parkir", "x": 30.8, "y": 20.2},
            {"assetId": "prop_mobil_suv_biru", "x": 33.2, "y": 20.7},
            {"assetId": "prop_motor_hitam", "x": 36.2, "y": 20.8},
            {"assetId": "prop_motor_biru", "x": 37.3, "y": 20.8},

            # Motor keluarga dekat Rumah & Masjid
            {"assetId": "prop_motor_hitam", "x": 9.8, "y": 25.8},
            {"assetId": "prop_pot_bunga", "x": 11.6, "y": 26.8},
            {"assetId": "prop_pot_bunga", "x": 18.2, "y": 26.8},

            # Streetlamps along main road & intersection (auto-lit at night!)
            {"assetId": "prop_street_lamp", "x": 4, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 11, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 17, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 24, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 31, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 37, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 44, "y": 13.8},
            {"assetId": "prop_street_lamp", "x": 7, "y": 17.8},
            {"assetId": "prop_street_lamp", "x": 15, "y": 17.8},
            {"assetId": "prop_street_lamp", "x": 26, "y": 17.8},
            {"assetId": "prop_street_lamp", "x": 35, "y": 17.8},

            # Benches & greenery
            {"assetId": "prop_bench", "x": 8, "y": 13.9},
            {"assetId": "prop_bench", "x": 28, "y": 13.9},
            {"assetId": "prop_tree_large", "x": 1.5, "y": 3.5},
            {"assetId": "prop_tree_large", "x": 17.5, "y": 4.5},
            {"assetId": "prop_tree_large", "x": 42.5, "y": 5.0},
            {"assetId": "prop_tree_large", "x": 42.5, "y": 24.5},
            {"assetId": "prop_tree_large", "x": 1.5, "y": 29.5},
            {"assetId": "prop_bush", "x": 2.5, "y": 13.8},
            {"assetId": "prop_bush", "x": 13.5, "y": 13.8},
            {"assetId": "prop_bush", "x": 25.5, "y": 13.8},
            {"assetId": "prop_bush", "x": 38.5, "y": 22.0}
        ],
        "interactables": [
            {
                "id": "int_enter_school",
                "type": "door",
                "targetMap": "school",
                "targetSpawn": "from_hub",
                "openingHoursId": "school",
                "x": 8.0, "y": 10.2, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke SMA Negeri 1"
            },
            {
                "id": "int_enter_minimarket",
                "type": "door",
                "targetMap": "minimarket",
                "targetSpawn": "from_hub",
                "openingHoursId": "minimarket",
                "x": 25.5, "y": 9.8, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Mini Mart Harmoni"
            },
            {
                "id": "int_enter_kosmetik",
                "type": "door",
                "targetMap": "toko_kosmetik",
                "targetSpawn": "from_hub",
                "openingHoursId": "toko_kosmetik",
                "x": 33.8, "y": 9.8, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Toko Cantik Kosmetik"
            },
            {
                "id": "int_enter_home",
                "type": "door",
                "targetMap": "home",
                "targetSpawn": "from_hub",
                "openingHoursId": "home",
                "x": 4.3, "y": 26.2, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Rumah Orang Tua"
            },
            {
                "id": "int_enter_masjid",
                "type": "door",
                "targetMap": "masjid",
                "targetSpawn": "from_hub",
                "openingHoursId": "masjid",
                "x": 13.5, "y": 26.2, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Masjid Al-Harmoni"
            },
            {
                "id": "int_enter_spbu",
                "type": "door",
                "targetMap": "spbu",
                "targetSpawn": "from_hub",
                "openingHoursId": "spbu",
                "x": 26.0, "y": 22.5, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke SPBU Harmoni"
            },
            {
                "id": "int_enter_gym",
                "type": "door",
                "targetMap": "gym",
                "targetSpawn": "from_hub",
                "openingHoursId": "gym",
                "x": 25.3, "y": 29.0, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Gym Harmoni"
            },
            {
                "id": "int_enter_game_center",
                "type": "door",
                "targetMap": "game_center",
                "targetSpawn": "from_hub",
                "openingHoursId": "game_center",
                "x": 34.0, "y": 29.0, "w": 3, "h": 1.5,
                "prompt": "Tekan [E] Masuk ke Pixel Arena Game Center"
            },
            {
                "id": "int_halte_awal",
                "type": "bus_stop",
                "originArea": "town_hub",
                "x": 39.8, "y": 13.0, "w": 4.2, "h": 2.2,
                "prompt": "Tekan [E] Halte Bus Trans-Harmoni (Pilih Tujuan)"
            }
        ],
        "colliders": [],
        "npcs": []
    }


def build_kota_pusat():
    """48x32 Pusat Kota Harmoni — Metropolitan Downtown with 4 Post-SMA Buildings, 5 City Landmarks & West Halte Bus."""
    return {
        "version": 4,
        "id": "kota_pusat",
        "displayName": "Pusat Kota Harmoni",
        "type": "exterior",
        "terrain": {
            "mode": "plate",
            "assetId": "terrain_plate_kota_v8"
        },
        "world": {
            "widthTiles": 48,
            "heightTiles": 32,
            "tileSize": 32,
            "spawn": {"x": 4.2, "y": 13.5},
            "spawns": {
                "default": {"x": 4.2, "y": 13.5},
                "from_bus": {"x": 4.2, "y": 13.5},
                "from_kampus": {"x": 8.0, "y": 10.6},
                "from_kantor": {"x": 40.0, "y": 10.6},
                "from_kos": {"x": 8.0, "y": 27.6},
                "from_apartemen": {"x": 40.0, "y": 27.6}
            }
        },
        "ground": [
            {"type": "rumput", "x": 0, "y": 0, "w": 48, "h": 32},
            {"type": "trotoar", "x": 0, "y": 13, "w": 48, "h": 4},
            {"type": "jalan", "x": 0, "y": 14, "w": 48, "h": 2},
            {"type": "trotoar", "x": 14, "y": 0, "w": 4, "h": 32},
            {"type": "jalan", "x": 15, "y": 0, "w": 2, "h": 32},
            {"type": "trotoar", "x": 30, "y": 0, "w": 4, "h": 32},
            {"type": "jalan", "x": 31, "y": 0, "w": 2, "h": 32}
        ],
        "objects": [
            # 4 Enterable Post-SMA Buildings (gated during SMA, unlocked after graduation!)
            {
                "id": "obj_kampus",
                "label": "Universitas Harmoni",
                "assetId": "bld_kampus",
                "postSmaOnly": True,
                "x": 8.0,
                "y": 9.4,
                "layer": "buildings",
                "footprint": {"w": 10, "h": 4},
                "nightLights": [{"dx": -70, "dy": -65}, {"dx": 0, "dy": -75}, {"dx": 70, "dy": -65}]
            },
            {
                "id": "obj_kantor",
                "label": "Gedung Perkantoran Harmoni",
                "assetId": "bld_kantor",
                "postSmaOnly": True,
                "x": 40.0,
                "y": 9.4,
                "layer": "buildings",
                "footprint": {"w": 9, "h": 4},
                "nightLights": [{"dx": -55, "dy": -78, "color": "0xBCE4FF"}, {"dx": 55, "dy": -78, "color": "0xBCE4FF"}]
            },
            {
                "id": "obj_hunian_kos",
                "label": "Rumah Kos Harmoni",
                "assetId": "bld_hunian_kos",
                "postSmaOnly": True,
                "x": 8.0,
                "y": 26.2,
                "layer": "buildings",
                "footprint": {"w": 8.5, "h": 4},
                "nightLights": [{"dx": -45, "dy": -52}, {"dx": 45, "dy": -52}]
            },
            {
                "id": "obj_apartemen",
                "label": "Apartemen Studio Harmoni",
                "assetId": "bld_apartemen",
                "postSmaOnly": True,
                "x": 40.0,
                "y": 26.2,
                "layer": "buildings",
                "footprint": {"w": 8.5, "h": 4},
                "nightLights": [{"dx": -45, "dy": -84}, {"dx": 45, "dy": -84}, {"dx": 0, "dy": -46}]
            },

            # 5 Decorative Metropolitan City Landmarks (Pajangan Khas Kota)
            {
                "id": "obj_dekor_mall",
                "label": "Harmoni Plaza (Landmark Kota)",
                "assetId": "bld_dekor_mall",
                "decorative": True,
                "x": 23.8,
                "y": 9.4,
                "layer": "buildings",
                "footprint": {"w": 10, "h": 4},
                "nightLights": [{"dx": -80, "dy": -60, "color": "0xFFB3D9"}, {"dx": 0, "dy": -80, "color": "0xFFE699"}, {"dx": 80, "dy": -60, "color": "0x80F2D8"}]
            },
            {
                "id": "obj_dekor_taman_air",
                "label": "Taman Air Mancur Kota",
                "assetId": "bld_dekor_taman_air",
                "decorative": True,
                "x": 23.8,
                "y": 21.8,
                "layer": "buildings",
                "footprint": {"w": 4, "h": 2.4},
                "nightLights": [{"dx": 0, "dy": -30, "color": "0x9CEBFF"}]
            },
            {
                "id": "obj_dekor_kafe",
                "label": "Kopi Harmoni Café",
                "assetId": "bld_dekor_kafe",
                "decorative": True,
                "x": 20.6,
                "y": 28.6,
                "layer": "buildings",
                "footprint": {"w": 6.5, "h": 3.5},
                "nightLights": [{"dx": -40, "dy": -42, "color": "0xFFD88A"}, {"dx": 40, "dy": -42, "color": "0xFFD88A"}]
            },
            {
                "id": "obj_dekor_bank",
                "label": "Bank Harmoni",
                "assetId": "bld_dekor_bank",
                "decorative": True,
                "x": 27.6,
                "y": 28.6,
                "layer": "buildings",
                "footprint": {"w": 6.5, "h": 3.5},
                "nightLights": [{"dx": 0, "dy": -60, "color": "0xC2E4FF"}]
            },
            {
                "id": "obj_dekor_menara",
                "label": "Menara Bisnis Harmoni",
                "assetId": "bld_dekor_menara",
                "decorative": True,
                "x": 45.2,
                "y": 9.4,
                "layer": "buildings",
                "footprint": {"w": 4.2, "h": 4},
                "nightLights": [{"dx": 0, "dy": -110, "color": "0x9ED8FF"}]
            },

            # West Halte Bus Pusat Kota!
            {
                "id": "obj_halte_kota",
                "label": "Halte Bus Pusat Kota",
                "assetId": "prop_halte_bus",
                "x": 4.2,
                "y": 12.8,
                "layer": "buildings",
                "footprint": {"w": 3.8, "h": 1.6},
                "nightLights": [{"dx": 0, "dy": -36, "color": "0xBCE6FF"}]
            }
        ],
        "props": [
            # Bus Trans-Harmoni parked in West Bus Bay
            {"assetId": "prop_bus_kota", "x": 4.0, "y": 14.4},

            # Parkiran Universitas (x=8..14, y=10..12)
            {"assetId": "prop_papan_parkir", "x": 7.6, "y": 10.2},
            {"assetId": "prop_mobil_putih", "x": 9.5, "y": 10.8},
            {"assetId": "prop_motor_merah", "x": 12.0, "y": 10.8},
            {"assetId": "prop_motor_biru", "x": 13.1, "y": 10.8},

            # Parkiran Harmoni Plaza (x=18..24, y=10..12)
            {"assetId": "prop_papan_parkir", "x": 17.6, "y": 10.2},
            {"assetId": "prop_mobil_sedan_merah", "x": 19.6, "y": 10.8},
            {"assetId": "prop_mobil_suv_biru", "x": 22.4, "y": 10.8},

            # Parkiran Perkantoran (x=34..40, y=10..12)
            {"assetId": "prop_papan_parkir", "x": 33.6, "y": 10.2},
            {"assetId": "prop_mobil_putih", "x": 35.6, "y": 10.8},
            {"assetId": "prop_mobil_suv_biru", "x": 38.4, "y": 10.8},

            # Parkiran Rumah Kos (x=8..14, y=27..29)
            {"assetId": "prop_papan_parkir", "x": 7.6, "y": 27.2},
            {"assetId": "prop_motor_hitam", "x": 9.2, "y": 27.8},
            {"assetId": "prop_motor_merah", "x": 10.8, "y": 27.8},
            {"assetId": "prop_motor_biru", "x": 12.4, "y": 27.8},

            # Parkiran Apartemen (x=35..41, y=27..29)
            {"assetId": "prop_papan_parkir", "x": 34.6, "y": 27.2},
            {"assetId": "prop_mobil_sedan_merah", "x": 36.8, "y": 27.8},
            {"assetId": "prop_mobil_putih", "x": 39.6, "y": 27.8},

            # Modern City Streetlamps along Grand Boulevard & Parks
            {"assetId": "prop_lampu_jalan_kota", "x": 8, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 13, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 19, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 24, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 29, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 35, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 42, "y": 12.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 8, "y": 16.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 19, "y": 16.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 28, "y": 16.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 36, "y": 16.8},
            {"assetId": "prop_lampu_jalan_kota", "x": 43, "y": 16.8},

            # Urban Planters, Benches & City Park Trees
            {"assetId": "prop_pot_bunga", "x": 19.0, "y": 19.6},
            {"assetId": "prop_pot_bunga", "x": 28.4, "y": 19.6},
            {"assetId": "prop_pot_bunga", "x": 19.0, "y": 22.8},
            {"assetId": "prop_pot_bunga", "x": 28.4, "y": 22.8},
            {"assetId": "prop_bench", "x": 21.0, "y": 18.2},
            {"assetId": "prop_bench", "x": 26.5, "y": 18.2},
            {"assetId": "prop_tree_large", "x": 2.2, "y": 5.0},
            {"assetId": "prop_tree_large", "x": 12.8, "y": 4.2},
            {"assetId": "prop_tree_large", "x": 18.8, "y": 18.4},
            {"assetId": "prop_tree_large", "x": 29.0, "y": 18.4},
            {"assetId": "prop_tree_large", "x": 35.0, "y": 21.0},
            {"assetId": "prop_tree_large", "x": 45.2, "y": 21.0}
        ],
        "interactables": [
            {
                "id": "int_halte_kota",
                "type": "bus_stop",
                "originArea": "kota_pusat",
                "x": 2.0, "y": 12.0, "w": 4.4, "h": 2.2,
                "prompt": "Tekan [E] Halte Bus Trans-Harmoni (Kembali ke Kawasan Awal)"
            },
            {
                "id": "int_enter_kampus",
                "type": "door",
                "targetMap": "kampus",
                "targetSpawn": "from_hub",
                "openingHoursId": "kampus",
                "postSmaOnly": True,
                "x": 6.5, "y": 9.2, "w": 3, "h": 1.6,
                "prompt": "Tekan [E] Masuk ke Universitas Harmoni (Pasca-SMA)"
            },
            {
                "id": "int_enter_kantor",
                "type": "door",
                "targetMap": "kantor",
                "targetSpawn": "from_hub",
                "openingHoursId": "kantor",
                "postSmaOnly": True,
                "x": 38.5, "y": 9.2, "w": 3, "h": 1.6,
                "prompt": "Tekan [E] Masuk ke Gedung Perkantoran Harmoni (Pasca-SMA)"
            },
            {
                "id": "int_enter_kos",
                "type": "door",
                "targetMap": "hunian_kos",
                "targetSpawn": "from_hub",
                "openingHoursId": "hunian_kos",
                "postSmaOnly": True,
                "x": 6.5, "y": 26.0, "w": 3, "h": 1.6,
                "prompt": "Tekan [E] Masuk ke Rumah Kos Harmoni (Pasca-SMA)"
            },
            {
                "id": "int_enter_apartemen",
                "type": "door",
                "targetMap": "apartemen",
                "targetSpawn": "from_hub",
                "openingHoursId": "apartemen",
                "postSmaOnly": True,
                "x": 38.5, "y": 26.0, "w": 3, "h": 1.6,
                "prompt": "Tekan [E] Masuk ke Apartemen Studio Harmoni (Pasca-SMA)"
            }
        ],
        "colliders": [],
        "npcs": []
    }


def update_post_sma_exits():
    targets = {
        "kampus.layout.json": [8, 10.6],
        "kantor.layout.json": [40, 10.6],
        "hunian_kos.layout.json": [8, 27.6],
        "apartemen.layout.json": [40, 27.6],
    }
    for fname, spawn in targets.items():
        p = MAPS / fname
        d = json.loads(p.read_text(encoding="utf-8"))
        for it in d.get("interactables", []):
            if it.get("type") == "exit":
                it["targetMap"] = "kota_pusat"
                it["targetSpawn"] = spawn
                it["prompt"] = "Tekan [E] Keluar ke Pusat Kota Harmoni"
        write_json(p, d)


def update_maps_index():
    p = MAPS / "index.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["version"] = 4
    # Update town_hub displayName and insert kota_pusat right after it
    maps = [m for m in d["maps"] if m["id"] != "kota_pusat"]
    for m in maps:
        if m["id"] == "town_hub":
            m["displayName"] = "Kawasan Awal · Kota Harmoni"
    maps.insert(1, {
        "id": "kota_pusat",
        "displayName": "Pusat Kota Harmoni",
        "type": "exterior",
        "file": "data/maps/kota_pusat.layout.json",
        "openingHoursId": None
    })
    d["maps"] = maps
    write_json(p, d)


def main():
    write_json(MAPS / "town_hub.layout.json", build_town_hub())
    write_json(MAPS / "kota_pusat.layout.json", build_kota_pusat())
    update_post_sma_exits()
    update_maps_index()
    print("Dual-district maps & exits built cleanly!")


if __name__ == "__main__":
    main()
