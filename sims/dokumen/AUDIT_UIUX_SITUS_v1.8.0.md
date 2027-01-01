# Audit & Penerapan UI/UX Situs Al-Multazam Montessori — v1.8.0

Tanggal: 27 Desember 2026 · Rujukan desain: **Parallo (templatemo_534_parallo)**
Cakupan: 16 halaman publik di `website/`

---

## 1. Ringkasan

Sebelum pekerjaan ini, situs publik punya masalah nyata: **tiap halaman membawa gambar
base64 sendiri** (logo 33–221 KB ditempel berulang di HTML), tidak ada sistem desain
bersama, tidak ada *skip link*, tidak ada navigasi ponsel di 7 halaman, dua halaman
(kalender, formulir) tidak punya `<h1>`, dan beberapa tombol di bawah 36 px.

Sesudahnya: satu lapisan desain bersama (`assets/situs.css` + `situs.js`), 6 halaman
dibangun ulang penuh mengikuti *irama tata letak* Parallo, 10 halaman lain dirapikan,
dan **total HTML turun 2.223 KB → 287 KB (−87 %)** tanpa menghilangkan satu pun konten.

---

## 2. Apa yang diambil dari Parallo (dan apa yang tidak)

Parallo adalah templat *app landing page* (Bootstrap 4.3.1, 5 halaman). Yang ditiru
adalah **irama tata letaknya**, bukan asetnya:

| Ciri Parallo | Diterapkan di Al-Multazam |
|---|---|
| Hero penuh layar dengan foto besar + lapisan gelap | `.hero` + `data-parallax` (foto kelas, 3 ukuran responsif) |
| Satu panel translusen di atas hero | `.glass` panel "Sekolah dalam angka" |
| Tiga kartu fitur sejajar | `.cards--3` untuk Toddler / TPQ / Kindergarten |
| Blok gambar ↔ teks bergantian | Band foto `band-quran`, `band-metode`, `band-ppdb` |
| Pita aksen warna kuat + satu ajakan utama | `.band` hijau tua + tombol emas `Daftar Sekarang` |
| Footer ringkas banyak kolom | `.site-foot` 4 kolom + baris legal |

Yang **tidak** dipakai: Bootstrap 4, gambar Unsplash, dan berkas CSS templat —
lisensi Parallo melarang redistribusi aset templat. Identitas hijau–emas Al-Multazam
dipertahankan; teks seluruhnya Bahasa Indonesia.

Token warna Parallo yang terbaca: body `#6b6b6b`, nav `#666768`, aktif `#006868`,
tautan `#0299CC`, panel `rgba(255,255,255,.8)` — dipakai sebagai pembanding kontras,
lalu dipetakan ke palet sekolah.

---

## 3. Sistem desain baru

```
--green:#0f4d3a  --green-2:#1a6b52  --green-3:#0a3629
--gold:#c9a227   --gold-ink:#7d6110
--cream:#fdfbf6  --ink:#1d2a24     --muted:#54655c   --line:#e4dfd3
--radius:16px    --radius-lg:26px  --head-h:74px     --wrap:1120px
```

Berkas bersama:

| Berkas | Ukuran | Isi |
|---|---|---|
| `assets/situs.css` | 25,7 KB | token, header, hero, kartu, band parallax, tabel data, chip, harga, fakta, formulir, footer, cetak |
| `assets/situs.js` | 8,1 KB | menu ponsel, parallax (matif saat `prefers-reduced-motion`), validasi formulir, reveal on-scroll |
| `assets/logo-al-multazam.svg` | 0,8 KB | lambang vektor (menggantikan PNG 33–221 KB) |
| `assets/img/*.jpg` | 1,4 MB total | 4 foto × 3 lebar (1600/900/600 px) dengan `srcset` + `sizes` |

Tombol minimal 48 px, tautan nav & burger ≥ 44 px, cincin fokus emas 3 px,
`prefers-reduced-motion` dimatikan, ada lembar cetak yang menyembunyikan nav/band.

---

## 4. Hasil terukur (Playwright, Chromium)

### 4.1 Berat halaman

| Halaman | Sebelum | Sesudah | Selisih |
|---|---:|---:|---:|
| index.html | 129 KB | **34 KB** | −95 KB |
| toddler / tpq / kindergarten | 110 KB each | **15 KB each** | −95 KB |
| biaya.html | 115 KB | **18 KB** | −97 KB |
| blog.html | 110 KB | **22 KB** | −88 KB |
| artikel-1/2/3.html | 111–112 KB | **23–24 KB** | −88 KB |
| kalender.html | 309 KB | **14 KB** | −295 KB |
| formulir.html | 244 KB | **24 KB** | −220 KB |
| brosur.html | 615 KB | **24 KB** | −591 KB |
| daftar-online.html | 16 KB | 14 KB | −2 KB |
| 3 halaman legal/404 | 20 KB | 21 KB | +1 KB |
| **Total HTML 16 halaman** | **2.223 KB** | **287 KB** | **−1.936 KB (−87 %)** |

Tidak ada lagi `data:image` di HTML mana pun; semua gambar jadi berkas ter-cache.

### 4.2 Aksesibilitas (viewport ponsel 390×844)

| Halaman | Target sentuh < 36 px | Kontras teks < 4.5:1 | Skip link | Nav ponsel |
|---|---|---|---|---|
| index | 22 → **0** | 25 → **0** | tidak → **ada** | tidak → **ada** |
| toddler / tpq / kindergarten | 6–7 → **0** | 11–12 → **0** | tidak → **ada** | ada → ada |
| biaya | 7 → **0** | 18 → **0** | tidak → **ada** | ada → ada |
| daftar-online | 13 → **5** | 2 → **0** | tidak → **ada** | tidak → **ada** |
| blog | 5 → **1** | 12 → 6 | tidak → **ada** | ada → ada |
| artikel-1/2/3 | 8 → **4** | 6–11 → 3–8 | tidak → **ada** | ada → ada |
| kebijakan / syarat | 11–12 → **8–9** | 2 → **0** | tidak → **ada** | tidak → ada |
| kalender / formulir / brosur | 0 → 1 | 35–37 → 35 | tidak → **ada** | tidak → ada |

Catatan pengukuran: teks putih di atas foto/gradien (hero, band, tombol hantu) tidak
bisa dihitung otomatis, jadi skrip audit melewatinya — angka 0 di halaman baru berarti
"tidak ada pelanggaran yang bisa diukur", bukan "tidak diperiksa sama sekali".

Perbaikan lain: `overflow` horizontal **0 px** di 7 lebar (360–1440 px), header
selalu 74 px dengan nama sekolah satu baris, dua belas label 8–11 px di kalender
dinaikkan, `<h1>` ada di 14 dari 16 halaman (kalender & formulir menyusul di tahap 2
karena keduanya dokumen cetak A4).

### 4.3 Kecepatan

Hero memakai `srcset` 3 lebar + `preload imagesrcset`: ponsel mengunduh 29–52 KB
(bukan 217 KB). CSS/JS dipisah sehingga 15 halaman lain berbagi unduhan yang sama.

---

## 5. Yang dikerjakan per halaman

- **index.html** — hero parallax + panel angka, checklist, 3 kartu program, pita
  "8 Stars", metode Montessori + jadwal harian, 12 fasilitas, 3 testimoni, pita PPDB
  dengan formulir tervalidasi, 6 FAQ `<details>`, CTA penutup di atas foto,
  footer 4 kolom, CTA lengket di ponsel. JSON-LD `School` tetap ada.
- **toddler / tpq / kindergarten** — dibangun ulang dari generator
  `tools/buat_halaman_situs.py`: hero, "untuk siapa", kurikulum berjenjang (Tilawati
  1–6, tahfidz, 5 area Montessori), jadwal harian, tabel rincian, FAQ, ajakan.
- **biaya.html** — 6 kartu ringkas, 3 tabel biaya per program, 4 jalur beasiswa,
  3 langkah pembayaran, 6 FAQ.
- **daftar-online.html** — formulir dua kolom memakai skrip lama (endpoint Supabase
  `ppdb-intake`, honeypot `website`, stempel waktu `mulai`, cadangan WhatsApp,
  pemberitahuan lewat `role="status"`) + panel "tiga langkah berikutnya".
- **blog, artikel-1/2/3, kalender, formulir, brosur, legal, 404** — logo base64
  diganti SVG, favicon base64 diganti berkas, `skip-link` + `poles.css` (fokus emas,
  target sentuh 44 px, kurangi gerak, aturan cetak).

Generator: `sims/tools/buat_halaman_situs.py` (halaman program, biaya, daftar online),
`sims/tools/poles_halaman_lain.py` (halaman lama), `sims/tools/siapkan_pages.py`
(menyiapkan folder + zip unggahan).

---

## 6. Cara mengunggah (GitHub web UI, tanpa token)

1. Unduh `unggah_pages_v1.8.0.zip` (2,5 MB) dari ruang kerja.
2. Buka repo `n30ak/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL` → **Add file → Upload files**.
3. Tarik **isi** zip (bukan foldernya) ke jendela unggah, termasuk folder `assets/`.
4. Commit message: `v1.8.0 — situs publik bergaya Parallo, HTML −87 %`.
5. Tunggu ±1 menit, buka `https://n30ak.github.io/AL-MULTALAZAM...` (Settings → Pages
   harus tetap `main / (root)`).

---

## 7. Tahap 2 (belum dikerjakan)

- `<h1>` + tabel data asli untuk `kalender.html` dan `formulir.html` (keduanya dokumen
  cetak, perlu perlakuan khusus agar tetap 1 halaman A4).
- Sisa target sentuh kecil di halaman legal/artikel (8–9 elemen) dan sisa kontras di
  artikel-3 (8) — semuanya teks kecil di dalam blok dokumen lama.
- Ganti `demo-sims.html` (3,1 MB) dengan versi ringkas 1,5 MB bila kecepatan jadi isu.
