# 🛠️ Teknologi yang Digunakan — Life Journey v7 ("Era Kehidupan & Cerita")

> Dokumen ini menjelaskan seluruh teknologi, bahasa pemrograman, arsitektur, sistem domain, pipeline aset, dan pengujian yang digunakan dalam **Life Journey v7** (static web game edukasi kehidupan, kemampuan, relasi & literasi finansial).

---

## 1. Bahasa Pemrograman & Runtime

| Bahasa | Versi | Peran |
|---|---|---|
| **JavaScript** | ES2022 (ES Modules) | Bahasa utama game — domain murni, state store, Phaser scenes, lighting, audio, dan UI DOM |
| **HTML5** | — | Entry point (`index.html`), kontainer canvas 960×540 & overlay UI |
| **CSS3** | — | Sistem desain kustom (`tokens.css` ~3.880 baris), Visual Novel overlay 16:9, anime portraits, modal |
| **Python** | 3.12 | Toolchain pengolahan aset (Pillow, NumPy, OpenCV), audit perspektif furnitur, dan E2E QA via CDP |
| **Node.js** | v24 | Pengujian unit & property-based domain (`.mjs`) |

- **Zero build step & zero bundler:** Berjalan langsung di browser modern sebagai static web app (kompatibel penuh dengan shared hosting biasa, cPanel, GitHub Pages, Netlify, atau Vercel — tanpa database atau backend server).

---

## 2. Framework & Library

- **Phaser 3.80.1** (`vendor/phaser.min.js`, 100% lokal / offline-first, tanpa CDN eksternal):
  - **5 Scene:** `Boot`, `Preload`, `MainMenu`, `CharacterCreate`, `World`
  - **Pixel-art rendering** (`pixelArt: true`, `antialias: false`, `roundPixels: true`, `Phaser.Scale.FIT` 960×540)
  - **Dynamic Lighting Engine (`LightingSystem`):** `RenderTexture` darkness veil dengan radial erase cutouts per lampu jalan & jendela bangunan, additive light halos, dan sistem partikel kunang-kunang malam hari
  - **Walk-Cycle Controller (`PlayerController`):** Spritesheet 3×3 (`48×64`/frame) dengan siklus 4 ketukan (`Left → Idle → Right → Idle`) & snap-to-idle instan
- **Library Produksi Eksternal Lainnya:** ❌ **Tidak ada** (0 npm dependencies di runtime).

---

## 3. Arsitektur 4 Lapisan

```
┌──────────────────────────────────────────────────────────┐
│                LAPISAN UI (DOM Overlay)                  │
│  hud, storyCutscene (16:9 VN), dialogueBox (Anime+Gift), │
│  statusPanel (3 tab), masjidPanel, shopPanel, cashbook,  │
│  budgetPanel, hotbar, backpack, characterCreate, settings│
├──────────────────────────────────────────────────────────┤
│              LAPISAN SCENE & ENGINE (Phaser 3)           │
│  Boot, Preload, MainMenu (+Galeri), CharacterCreate,     │
│  World, MapManager, PlayerController, NPCManager,        │
│  LightingSystem, AudioManager, NavigationGrid            │
├──────────────────────────────────────────────────────────┤
│                 LAPISAN STATE (Pure JS)                  │
│  store.js (pub-sub), schema.js (v4 + auto-migrasi),      │
│  persistence.js (localStorage `lj_save_v4`, maks 512 KB) │
├──────────────────────────────────────────────────────────┤
│              LAPISAN DOMAIN (Pure Functions)             │
│  ledger, accounts, clock, energy, inventory, budget,     │
│  characterStats, affinity, blessing, lifeStage,          │
│  housing, career, story, tutorial, vehicle, events       │
└──────────────────────────────────────────────────────────┘
```

---

## 4. Sistem Domain v7 (20+ Modul Pure Functions)

| Modul | File | Fungsi Utama |
|---|---|---|
| Akuntansi Double-Entry | `ledger.js`, `accounts.js` | Pembukuan Debit=Kredit (termasuk akun Gaji, Sambilan, Rezeki Masjid, Sewa Hunian, Pendidikan, Gym) |
| Kemampuan Karakter | `characterStats.js` | 6 stat (`kekuatan`, `kecerdasan`, `komunikasi`, `kerjaTim`, `penampilan`, `finansial`), preset minat awal, multi-stat & bonus hunian |
| Keakraban NPC & Hadiah | `affinity.js` | 12 NPC kanonis (mulai Tahap 3 Kenalan), progresi 1–10, sistem `giveItemToNPC` (favorit +30 XP / umum +15 XP), milestone hook cerita |
| Berkah Masjid | `blessing.js` | Doa harian: Boost 2× Stat (3 percobaan), Doa Rezeki (cair Rp50k–Rp120k saat tiba di Rumah), Ketenangan (+20 Energi & +2 Finansial) |
| Tahap Kehidupan | `lifeStage.js` | Umur 17 (SMA) → Kelulusan → Umur 18+ (Pasca-SMA), gerbang akses Distrik Timur |
| Hunian & Sewa | `housing.js` | Rumah Orang Tua vs Kos Sederhana vs Kos Eksklusif AC vs Apartemen Studio Harmoni (fasilitas, recovery tidur & bonus stat) |
| Karier & Kuliah | `career.js` | Kelayakan Beasiswa/Reguler, 3 kerja sambilan kuliah, 5 karier penuh waktu (gaji & pertumbuhan stat berkelanjutan) |
| Registry Cerita | `story.js` | Daftar chapter 16:9 anime (`ch0_prolog` – `ch3_kelulusan`), tracking bab selesai & Galeri Cerita |
| Audio Per Lokasi | `audioManager.js` | Pemutar BGM per lokasi + siang/malam (`data/audio.config.json`), crossfade halus & aman bila file `.mp3` belum diisi |
| Inti Lainnya | `clock.js`, `energy.js`, `inventory.js`, `budget.js`, `tutorial.js`, `vehicle.js`, `missions.js`, `events.js` | Jam 24 jam + jam buka 13 lokasi, energi, hotbar/ransel, anggaran 50/30/20, tutorial T01–T20, motor/bensin |

---

## 5. Aset Visual Hybrid (Pixel Gameplay + Anime Story/Portrait)

- **Gameplay & Peta (Pixel Art 3/4 Straight Orthographic):**
  - 13 peta JSON (`town_hub` 60×32 + 12 interior), terrain plate 1920×1024, 12 bangunan eksterior, seluruh furnitur telah diaudit & distandardisasi ke perspektif 3/4 tegak lurus (bebas miring isometrik & bebas halo magenta).
  - Spritesheet karakter player 3×3 (`144×192`, frame `48×64`) dengan animasi langkah kiri/kanan dan pose diam.
- **Dialog & Cerita (Non-Pixel Gaya Anime):**
  - 14 portrait anime (`384×512` RGBA transparan) di `assets/portraits/`.
  - Ilustrasi cutscene **16:9** (`960×540`) di `assets/stories/` yang mempertahankan konsistensi wajah karakter dari Master Portrait di setiap scene.

---

## 6. Keamanan & Pengujian

- **OWASP Client-Side Security:** CSP ketat di `index.html`, zero `innerHTML` pada data dinamis (`textContent` + DOM API), sanitasi skema `localStorage`.
- **Test Suites:**
  - `node tests/v7_domain_test.mjs` — Validasi semua modul domain v7 & auto-migrasi save v3 → v4.
  - `node tests/inventory_property_test.mjs` — 500 uji properti invarian inventaris.
  - `python3 tools/test_v7_e2e.py` — Simulasi Headless Chrome CDP penuh (MainMenu → CharacterCreate → Prolog 16:9 → Walk-Cycle → Malam/Lampu/Kunang-kunang → Dialog Anime + Gift → Status 3 Tab → Masjid + Rezeki + Gym 2× → Gerbang Pasca-SMA → Kelulusan → Apartemen/Kampus → Verifikasi 0 console/page/network error & Balance Ledger).
