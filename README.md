# Life Journey v7 — Era Kehidupan & Cerita

Game web statis simulasi kehidupan, pengembangan kemampuan, relasi karakter, dan literasi finansial (**SMA Kelas 12 → Kehidupan Mandiri Pasca-SMA**).

## Fitur Utama Life Journey v7
1. **Menu Utama Sinematik & Galeri Cerita (16:9):** Latar senja-malam Kota Harmoni dengan kunang-kunang, preview lanjutan save detail (Nama, Umur, Tahap, Hari/Bulan), serta **Galeri Cerita** untuk menonton ulang cutscene anime yang sudah terbuka.
2. **Pembuatan Karakter Anime:** Preview portrait anime live, identitas awal **Umur 17 Tahun · Kelas 12 SMA**, pilihan Minat & Bakat Awal (+6 stat awal), dan orang tua tetap **Ayah & Ibu**.
3. **Visual Novel Cutscene 16:9 Anime (Non-Pixel):** 4 bab cerita penuh layar (`ch0_prolog`, `ch1_sekolah`, `ch2_masjid`, `ch3_kelulusan`) dengan efek Ken Burns, crossfade multi-gambar, pilihan bercabang berhadiah stat/keakraban, riwayat dialog, dan konsistensi wajah karakter 100%.
4. **Dialog Portrait Anime, Variasi Percakapan & Sistem Keakraban + Hadiah Item:**
   - Seluruh 12 NPC menggunakan portrait bergaya **anime** beresolusi tinggi dengan nama kanonis konsisten.
   - Semua NPC dimulai dari **Tahap 3 (Kenalan · 30/100 XP)**.
   - Tingkatkan keakraban lewat tombol **💬 Ngobrol** (sapaan sesuai waktu + topik bervariasi) dan **🎁 Beri Item** langsung dari tas inventaris (+30 XP item favorit, +15 XP item umum), lengkap dengan milestone cerita karakter di Tahap 5/7/9.
5. **Animasi Walk-Cycle Pixel-Art Sejati:** Sprite karakter 3×3 (`48×64` per frame) dengan urutan 4 ketukan (`Langkah Kiri → Idle → Langkah Kanan → Idle`) di 4 arah, dan langsung kembali ke pose diam saat berhenti.
6. **Status Karakter, Umur & 6 Kemampuan:** `Kekuatan`, `Kecerdasan`, `Komunikasi`, `Kerja Tim`, `Penampilan`, dan `Finansial` — dengan banyak lokasi multi-stat (Sekolah, Perpustakaan > Belajar di Rumah, Gym Harmoni, Game Center, Toko Kosmetik).
7. **Masjid Al-Harmoni & Sistem Doa/Berkah Harian:**
   - **Doa Kelancaran Ilmu & Ikhtiar:** Peningkatan stat **2× lipat selama 3 kali percobaan** aktivitas latihan.
   - **Doa Kelancaran Rezeki:** Sesampainya di Rumah, orang tua memberi rezeki tambahan (**Rp50.000 – Rp120.000**) yang otomatis tercatat di Buku Kas Double-Entry.
   - **Doa Ketenangan Hati & Syukur:** Pulihkan +20 Energi & +2 Literasi Finansial.
8. **Peta Kota Harmoni Diperluas (60×32) & Pencahayaan Malam Dinamis:**
   - 13 peta penuh (1 Hub Kota + 12 Interior: Rumah, SMA, Mini Mart, Toko Kosmetik, SPBU, Game Center, **Masjid Al-Harmoni**, **Gym Harmoni**, serta Distrik Timur Pasca-SMA: **Universitas Harmoni**, **Gedung Perkantoran**, **Rumah Kos**, **Apartemen Studio**).
   - Saat sore/malam tiba, langit gelap alami, lampu jalan benar-benar menerangi trotoar & jalanan di sekitarnya, jendela bangunan menyala hangat, dan **kunang-kunang** berpendar lembut di luar ruangan.
9. **Tahap Kehidupan Pasca-SMA (Umur 18+), Karier, Kuliah Sambilan & Sewa Hunian:**
   - Bangunan Distrik Timur bisa dijelajahi jalanannya sejak awal, tetapi pintunya dibatasi dengan pesan `"Tempat ini bisa diakses jika kamu sudah selesai SMA."`
   - Setelah lulus SMA (Umur 18), status SMA menentukan jalur **Kuliah (Beasiswa/Reguler) + Kerja Sambilan** atau **Karier Penuh Waktu** (kemampuan terus naik saat bekerja!), serta sistem sewa hunian bulanan (**Kos Sederhana** vs **Kos Eksklusif AC** vs **Apartemen Studio Harmoni**) dengan fasilitas dan bonus energi/stat berbeda.
10. **Arsitektur Audio BGM Per Lokasi:** Siap pakai via `AudioManager` + `data/audio.config.json` (tinggal letakkan file `.mp3` di `assets/audio/` tanpa ubah kode).
11. **Akuntansi Double-Entry & Keamanan Web (OWASP):** Pembukuan Debit=Kredit integer rupiah, zero `innerHTML` pada data dinamis, CSP ketat, dan save schema `v4` (`lj_save_v4`) dengan migrasi otomatis dari v1/v2/v3.

## Cara Menjalankan Game

Tidak memerlukan database, backend, atau build tools (100% static web app — bisa langsung dideploy ke shared hosting biasa / GitHub Pages / Netlify / Vercel):

```bash
cd game
python3 -m http.server 3845
```

Buka browser ke `http://127.0.0.1:3845/`.

### Menjalankan Pengujian Otomatis
- **Uji Domain v7 (Stats, Affinity, Gift, Masjid, Post-SMA, Housing, Ledger, Save v4):** `node tests/v7_domain_test.mjs`
- **Uji Invarian Inventaris (500 kasus):** `node tests/inventory_property_test.mjs`
- **Uji E2E Browser Lengkap v7 (Headless Chrome + Screenshot QA):** `python3 tools/test_v7_e2e.py`
