# Riwayat Perubahan SIMS Al-Multazam

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id/1.1.0/).

## [1.8.0] — 2026-12-27

### Diubah — situs publik dibangun ulang dengan rujukan templat Parallo
- **Satu lapisan desain bersama** (`website/assets/situs.css` 25,7 KB + `situs.js` 8,1 KB
  + `logo-al-multazam.svg`) menggantikan gaya tempelan per halaman. Token: hijau
  `#0f4d3a`, emas `#c9a227`, krem `#fdfbf6`, header tetap 74 px, lebar isi 1120 px.
- **6 halaman dibangun ulang**: `index`, `toddler`, `tpq`, `kindergarten`, `biaya`,
  `daftar-online`. Irama tata letak mengikuti Parallo (hero penuh + panel translusen,
  tiga kartu fitur, blok gambar↔teks bergantian, pita aksen, satu ajakan utama per layar).
  Aset templat tidak dipakai karena lisensinya melarang redistribusi; Bootstrap 4 tidak
  disertakan.
- **4 foto AI baru** (tanpa wajah) dalam 3 lebar: 1600/900/600 px, dipakai lewat
  `srcset` + `sizes` dan `preload imagesrcset`.
- **HTML 16 halaman: 2.223 KB → 287 KB (−87 %).** Penyebab utamanya logo base64
  33–221 KB yang ditempel berulang: `brosur.html` 615 KB → 24 KB, `kalender.html`
  309 KB → 14 KB, `formulir.html` 244 KB → 24 KB. Tidak ada lagi `data:image` di HTML.

### Diperbaiki — aksesibilitas
- `skip link` "Lompat ke isi utama" di 16/16 halaman + `assets/poles.css` (cincin fokus
  emas 3 px, target sentuh 44 px di ponsel, `prefers-reduced-motion`, aturan cetak).
- Target sentuh < 36 px di beranda 22 → 0; toddler/tpq/kindergarten/biaya 6–7 → 0.
- Kontras teks < 4.5:1 di beranda 25 → 0; empat halaman program 11–18 → 0
  (hijau tombol WhatsApp digelapkan ke `#0c7038`, tautan footer dinaikkan ke 44 px).
- Navigasi ponsel kini ada di `daftar-online.html` (sebelumnya tidak ada menu sama sekali).
- Luapan horizontal 0 px di 7 lebar uji 360–1440 px; nama sekolah selalu satu baris.

### Catatan
- Generator baru: `scripts/buat_halaman_situs.py`, `scripts/poles_halaman_lain.py`,
  `scripts/siapkan_pages.py`.
- Analisis lengkap: `dokumen/AUDIT_UIUX_SITUS_v1.8.0.md`.
- Tahap 2 (belum): `<h1>` + tata letak A4 untuk `kalender.html` & `formulir.html`.

## [1.7.4] — 2027-01-01

### Diperbaiki
- **Lembar cetak bisa menyisakan halaman nyaris kosong.** Ditemukan dengan mencetak
  ke-20 laporan menjadi PDF A4 lalu mengukur isi tiap halaman: pada *Rekap Pengeluaran*
  blok tanda tangan terdorong ke halaman baru sehingga lahir satu lembar yang hanya
  berisi satu baris kaki laporan, dan pada *Rekap Penjualan Kantin* (248 baris) lembar
  terakhir hanya berisi garis tanda tangan tanpa keterangan apa pun.
  Perbaikan: tanda tangan + kaki laporan dibungkus satu blok `break-inside: avoid`
  sehingga tidak pernah terbelah; blok itu diberi judul **Lembar Pengesahan beserta judul
  laporan**, dan kaki laporan menyebut jumlah baris + tanggal acuan. Jarak vertikal
  dirapatkan (18/26 px → 10/8 px) agar tidak memicu halaman baru.
- Laporan panjang tetap memakai tata letak padat agar tidak menambah halaman.

- **Akun wali yang membuka Pusat Laporan hanya melihat kalimat "Belum ada laporan yang
  boleh Anda akses"** — jalan buntu. Sekarang tampil penjelasan singkat bahwa data anak
  ada di Portal Wali, lengkap dengan tombol **Buka Portal Wali** yang langsung membuka
  data anaknya.

### Ditambahkan
- `tools/cek_cetak_pdf.py`: mencetak 20 laporan ke PDF A4, memeriksa tiap halaman
  (minimal 120 huruf) dan keberadaan tanda tangan; menyimpan gabungan PDF.
  Hasil kini: **20/20 laporan · 38 halaman · 0 halaman kosong · 0 galat JS**.
- `tools/cek_demo_laporan.py`: penjaga tambahan — lembar pengesahan (`.sign-wrap .sign-h`),
  kaki laporan di dalam blok tanda tangan, dan isi lembar > 250 huruf.

### Diperiksa (tanpa perubahan)
- 20 laporan × 8 peran dengan mengklik tombol **Cetak** sungguhan: 75 lembar cetak
  berisi (admin 20 · kepsek 20 · bendahara 10 · akademik 8 · ustadzah 9 · hrd 6 ·
  inventaris 2). Peran tanpa hak diarahkan ke Pusat Laporan — bukan lembar kosong.

## [1.7.3] — 2027-01-01

### Diperbaiki
- **Menu "Rapor Naratif" tampil kosong (0 data).** Penyebabnya bukan kode tampilan, melainkan
  data: dari 41 tabel resource, hanya `report_cards` yang tidak pernah diisi seed, padahal
  modulnya sudah lengkap (form, generator narasi, laporan status rapor per kelas). Seed kini
  menyusun narasi untuk 26 murid kelas Kinder A1 & Kinder B1 pada Semester 1 dengan
  `server._compose_narrative` — sumber teks yang sama dengan tombol *Susun narasi*, jadi
  hasil data contoh = hasil pemakaian nyata. 24 final, 2 draf (agar kolom *Final* dan
  *Belum* pada laporan tidak seragam).
- **Kebocoran rapor draf di layar publik.** `POST /api/public/kiosk/anak` dan `GET /portal`
  mengambil `report_cards` tanpa menyaring status, sehingga narasi yang masih **draf** —
  belum diperiksa ustadzah, masih bisa berubah — bisa dibaca siapa pun di lobi sekolah atau
  oleh wali di portal. Keduanya sekarang hanya menampilkan `final`/`terkirim`.

### Ditambahkan
- `tests/test_ops.py`: 5 pemeriksaan privasi rapor (draf tersembunyi di kiosk, tampil setelah
  final, narasi tidak kosong, portal wali bersih dari draf, seed menyiapkan rapor).
  Total **255 asersi**.
- `tools/cek_demo.py`: penjaga bahwa contoh kiosk di demo membawa narasi rapor final (**41**).
- Judul & bilah demo kini menyebut versi dari satu konstanta `VERSI_SIMS` (tidak lagi ditulis
  tangan di beberapa tempat).

## [1.7.2] — 2027-01-01

### Diperbaiki
- **Empat tautan menu tidak berfungsi** — dilaporkan pengguna. Di aplikasi server keempatnya
  memang hidup (`/kiosk`, `/ustadzah`, `/rencana` mengembalikan 200; `#sebaran` 1.655 huruf),
  tetapi di **demo satu berkas** tiga tautan bertanda ↗ itu menuju alamat yang tidak ada,
  sehingga tab baru berakhir di halaman galat peramban. Sekarang ketiga halaman **disematkan
  di dalam demo**:
  - klik → lapisan penuh dengan judul + tombol **Tutup ×**, isinya iframe `srcdoc` dari
    halaman asli;
  - data API-nya disuntik: `/api/public/situs`, `/api/public/ustadzah`,
    `/api/public/rencana`, ditambah **3 contoh** `POST /api/public/kiosk/anak`
    (mis. `AM24001` + `2021-03-13` → Hamzah Hidayat, kehadiran 95%, tunggakan Rp 700.000);
  - `POST /api/public/kiosk/kode` menjawab jujur bahwa kode wali butuh server;
  - tautan antarhalaman di dalamnya (`/`, `/kiosk`, `/ustadzah`, `/rencana`) dialihkan lewat
    `postMessage`, jadi tidak ada tab kosong lagi.
- **Data halaman publik disimpan base64.** Sebelumnya HTML halaman disisipkan langsung ke
  `window.__DEMO__`; `</script>` di dalamnya menutup blok skrip lebih awal dan membuat seluruh
  demo gagal dimuat ("Invalid or unexpected token"). Base64 menghilangkan kelas masalah ini.
- **Shim data disisipkan di `<head>`**, bukan sebelum `</body>`, agar `fetch` halaman sudah
  tertambal sebelum skrip halaman berjalan (penyebab "Gagal memuat data" pada halaman
  Ustadzah).

### Ditambahkan
- `tools/cek_demo.py`: pemeriksaan **halaman publik tersemat** (3 halaman), penjaga
  `requestSubmit`, dan penjaga base64 — total **35 pemeriksaan**.

## [1.7.1] — 2027-01-01

### Diperbaiki
- **Demo satu berkas tidak bisa dipakai di iframe ber-sandbox.** Lapisan tiruan API memanggil
  `loginForm.requestSubmit()` untuk masuk otomatis. Di iframe dengan `sandbox="allow-scripts"`
  (panel pratinjau aplikasi, Google Sites, embed pada LMS) peramban memblokir submit formulir —
  `Blocked form submission to '' because the form's frame is sandboxed and the 'allow-forms'
  permission is not set` — sehingga aplikasi tetap terkunci di halaman login dan tampak kosong.
  Sekarang event `submit` dipicu langsung (`dispatchEvent(new Event('submit'))`); handler
  aplikasi sendiri yang memproses masuk, tanpa submit formulir asli.
- **`README.md` menyebut versi 1.7.1** (sebelumnya masih tertulis 1.3.0).

### Ditambahkan
- **`tools/ringkas_demo.py`** — membuat demo versi ringkas: JSON ditulis tanpa spasi dan riwayat
  panjang dipangkas (absensi 6.144→768, asesmen 1.824→384, dsb). Hasil 2,88 MB → **1,33 MB**;
  20 laporan, akuntansi, dokumen, dan portal tetap berfungsi. Berguna untuk pratinjau yang
  menolak berkas besar.
- **`tools/cek_pages.py`** — mensimulasikan GitHub Pages proyek (`/NAMA-REPO/`) dan memastikan
  16 halaman situs sekolah bebas aset 404, serta demo tetap menampilkan 20 kartu laporan.
- **`unggah_pages_*.zip`** — paket siap unggah: situs sekolah di akar repo + `.nojekyll`
  (agar README tidak lagi menjadi halaman depan) + `demo-sims.html` + contoh PDF cetak.

### Catatan situs GitHub Pages
- Ikon situs memakai path **absolut** (`/favicon-16.png`) sehingga 404 di proyek Pages
  (`n30ak.github.io/NAMA-REPO/`); paket di atas sudah mengubahnya menjadi relatif.

## [1.7.0] — 2027-01-01

**Pusat Laporan + tombol Cetak yang benar-benar mencetak.** Sebelumnya menu "Laporan"
hanya berisi satu halaman (laba rugi, neraca saldo, aging) dan tombol "Cetak" di
Dashboard/Akuntansi memanggil `window.print()` tanpa menyiapkan lembar cetak — hasilnya
kertas kosong. Sekarang ada **20 laporan siap cetak** yang bisa dibuka per modul, dan
setiap laporan punya **Cetak / PDF** serta **Ekspor CSV**.

### Ditambahkan
- **`reports.py` — mesin laporan** (registry 20 laporan). Semua laporan mengembalikan
  bentuk seragam: `judul`, `subjudul`, `acuan`, `kolom[]` (`align` + `fmt`:
  `text|num|rp|pct|tgl`), `baris[]`, `ringkas[]`, `total`, `catatan`. Satu mesin cetak di
  antarmuka menangani semuanya, jadi menambah laporan baru cukup menambah satu fungsi.
- **Laporan Akademik (6)** — Daftar Murid per Kelas, Rekap Kehadiran per Kelas (hadir/
  sakit/izin/alpa + persentase), Rekap Setoran Tahfidz, Capaian Asesmen per Kelas
  (BB/MB/BSH/BSB), Status Rapor Naratif (tersusun vs belum), Agenda & Kalender Kegiatan.
- **Laporan Keuangan (6)** — Daftar Tagihan Belum Lunas, Rekap Penerimaan Pembayaran,
  Rekap Pengeluaran, Laba Rugi, Neraca Saldo (D/K), Umur Piutang (aging + kelompok umur).
- **Laporan SDM (3)** — Rekap Payroll (gaji pokok, tunjangan, potongan, diterima),
  Rekap Kehadiran Pegawai (termasuk menit terlambat), Rekap Izin & Cuti.
- **Laporan Operasional & Dokumen (5)** — Stok Barang (tanda "PERLU BELI"), Buku &
  Sirkulasi, Penjualan Kantin, Aset Tetap + nilai buku, Status Sosialisasi Dokumen K1–K14.
- **`GET /api/laporan/daftar`** (katalog terfilter peran) dan **`GET /api/laporan/<kode>`**.
  Hak akses per laporan: bendahara tidak melihat stok/aset, ustadzah tidak melihat payroll,
  HRD melihat payroll & cuti, wali murid ditolak (403), kode tak dikenal → 404.
- **Grup menu "Laporan" di sidebar** — Pusat Laporan + 20 tautan, dikelompokkan per modul
  dengan penghitung, dan halaman **Pusat Laporan** (`#laporan`) berisi kartu + saringan
  modul (Semua/Akademik/Keuangan/SDM/Operasional/Dokumen).

### Diperbaiki
- **Tombol "Cetak" di `#akuntansi` dan `#kesehatan` sekarang bermakna** — masing-masing
  menuju laporan Neraca Saldo dan Status Sosialisasi Dokumen yang punya lembar cetak nyata
  (sebelumnya `window.print()` tanpa `.print-area` → kertas kosong).
- **Tombol "Cetak" di halaman dokumen** mencetak **Lembar Kendali Dokumen**: kop sekolah,
  kode/versi/pemilik/status/tinjau ulang, audiens wajib baca, jumlah bagian, jumlah sudah
  dan belum membaca, daftar bagian/bab, dan blok tanda tangan.
- **Tautan lama `#laporan/keuangan` dan `#laporan/sdm` tetap hidup** — diarahkan ke Pusat
  Laporan dengan saringan modul terkait (tidak ada tautan mati).

### Rincian lembar cetak
- Kop sekolah (nama, alamat, telepon, surel) + garis ganda, judul laporan, subjudul,
  baris meta (acuan data, jumlah baris, tanggal & petugas pencetak).
- Tabel ringkasan angka kunci, lalu tabel data dengan kepala berulang tiap halaman
  (`display:table-header-group`), baris zebra, angka rata kanan `tabular-nums`,
  dan satu baris TOTAL.
- Blok tanda tangan dua kolom (mis. Bendahara & Kepala Sekolah, sesuai modul) + footer.
- Kolom dibaca dari definisi laporan, jadi tabel 9 kolom otomatis memakai varian `padat`.
- `@page A4 portrait, margin 13/12 mm`; hanya `.print-area` yang tampil saat mencetak.

### Pengujian
- **Rangkaian uji baru `laporan`** (26 asersi): katalog 20 laporan, filter peran
  (bendahara/ustadzah/HRD/wali), 20 laporan tersusun tanpa galat, semua kolom ada di setiap
  baris, **neraca saldo debit = kredit**, laba rugi = pendapatan − beban, neraca saldo sama
  dengan `/api/finance/trial-balance`, sisa tagihan = total − dibayar, total aging = total
  tagihan, payroll: diterima = gaji + tunjangan − potongan, kehadiran: H+S+I+A = hari.
  Total seluruh rangkaian: **250 asersi, 0 gagal**.
- **`tools/cek_laporan.py`** (peramban, server hidup): 20 item sidebar, 20 kartu, saringan
  modul, 10 laporan diuji klik **Cetak** (memeriksa kop/kolom/baris/ringkas/tanda tangan/
  total di `.print-area`), mode cetak (`#app` tersembunyi, `.print-area` tampil), unduhan CSV.
- **`tools/cek_demo_laporan.py`** (demo satu berkas): 20 laporan dirender + 20 lembar cetak
  terbentuk, tanpa galat JS.
- **`tools/cek_demo.py`** diperluas: 30 pemeriksaan (katalog 20 laporan, 13 laporan kunci
  berisi baris, 20 laporan tanpa galat, label v1.7, tanpa CDN).
- **`Contoh_Hasil_Cetak_Laporan.pdf`** (10 halaman) dihasilkan langsung dari tombol
  **Cetak / PDF** pada 8 laporan — bukti hasil cetak, bukan tangkapan layar.

## [1.6.1] — 2027-01-01

Demo satu berkas (`SIMS_AlMultazam_Demo.html`) disusulkan ke rilis terakhir — sebelumnya masih
berhenti di v1.3, sehingga halaman baru tampil kosong.

### Diperbaiki
- **`export_static.py` mengekspor fitur v1.4–v1.6.** Lapisan tiruan API (`shim`) menambah rute:
  `finance/journals` + `finance/journal?id=` + `finance/biaya` (halaman **Akuntansi**),
  `situs/pengaturan` (**CMS website**, simpan dijawab "demo statis"), `announcements/sebaran`
  (**Sebaran pengumuman**), `dokumen/kesehatan` + `dokumen/sosialisasi` + `dokumen/tinjauan` +
  `dokumen/pengingat` + `dokumen/<kode>` (**perpustakaan dokumen K1–K14**, kini lengkap dengan
  bukti baca, riwayat tinjauan, dan rincian per bab), serta `health` yang menyebut backend.
- **Rincian dokumen di demo mengikuti bentuk server** (`dokumen`, `bagian`, `dibaca`, `audiens`,
  `belum_baca`, `terkait`, `tinjauan`, `ringkas`) — sebelumnya halaman `#dok/K1` gagal dirender
  karena `d.ringkas` tidak ada.
- Label versi demo menjadi **SIMS v1.6**; teks bilah bawah tidak lagi menyisakan kotak gelap
  (`<code>` di atas latar hijau).

### Ditambahkan
- **`tools/cek_demo.py`** — memeriksa hasil ekspor: 11 rute tiruan, 5 kelompok data yang
  dibekukan, 0 temuan pemeriksa dokumen, label versi, dan **tidak ada aset luar/CDN**
  (supaya demo tetap aman dibuka luring/lampiran surel).
- **`make demo`** — ekspor demo + pemeriksaan otomatis dalam satu perintah.

### Pengujian
- Demo hasil ekspor diuji di peramban: `#akuntansi` (118 baris teks), `#situs`, `#sebaran`,
  `#kesehatan` (42 baris, 0 temuan), `#sosialisasi`, `#tinjauan`, `#biaya`, `#dok/K1` (180 baris,
  60 bab), `#portal` — tanpa galat JavaScript. `tools/cek_demo.py`: **19 lulus, 0 gagal**.

## [1.6.0] — 2027-01-01

Rilis "dua arah yang selama ini menggantung": SIMS bisa dijalankan di atas PostgreSQL/Supabase,
dan pemeriksa dokumen K1–K14 **bersih tanpa temuan**.

### Ditambahkan
- **`dbdriver.py` — lapisan basis data SQLite *atau* PostgreSQL.** Selama ini `server.py` memanggil
  `sqlite3` langsung, jadi pernyataan di `db/README.md` ("cukup mengganti lapisan koneksi") belum
  ada wujudnya. Kini `q()`/`x()`/`conn()` menuju satu modul:
  * bawaan tetap **SQLite**, tanpa dependensi baru — perilaku tidak berubah sama sekali;
  * bila `SIMS_DB_URL` (atau `DATABASE_URL`) berisi URL `postgresql://…` **dan** `psycopg`
    terpasang, SIMS memakai PostgreSQL/Supabase;
  * `translate()` menerjemahkan dialek SQLite yang dipakai aplikasi: `?` → `%s`,
    `GROUP_CONCAT(x, ', ')` → `string_agg(x, ', ')`, `LIKE` → `ILIKE` (menjaga sifat tidak peka
    huruf besar/kecil milik SQLite), `IFNULL` → `coalesce`, `datetime('now')`/`date('now')` →
    `now()`/`current_date`, `INSERT OR IGNORE` → `ON CONFLICT DO NOTHING`; `INSERT OR REPLACE`
    ditolak dengan pesan jelas, bukan diterjemahkan diam-diam salah;
  * `last_id()` menyamakan `lastrowid` (SQLite) dengan `lastval()` (PostgreSQL) sehingga jurnal
    dan penyisipan berantai tetap dapat id-nya.
- **`tools/cek_db.py`** — pemeriksa backend sebelum dipakai sungguhan: versi PostgreSQL,
  20 tabel/view penting, 7 kueri aplikasi yang sudah diterjemahkan, dan 6 indeks unik yang
  dibutuhkan `ON CONFLICT` (termasuk `report_cards(student_id, term_id)`).
- **`GET /api/health`** kini menyebut `db.backend` (`sqlite`/`postgres`) dan menyamarkan sandi
  pada URL (`//***@`) — berguna untuk healthcheck nginx/VPS.
- **Rangkaian uji baru `db`** (`tests/test_dbdriver.py`, 26 asersi) yang berjalan tanpa server
  maupun PostgreSQL.

### Diperbaiki
- **Pemeriksa dokumen: 19 temuan → 0.** `seed.py` kini mengisi **bukti sosialisasi** yang nyata:
  24 `document_reads` (tiap dokumen punya ≥1 pembaca, cakupan 60% sehingga halaman sosialisasi
  tetap menunjukkan sisa kewajiban), dan **2 `document_reviews`** untuk K3 serta P3 yang jadwal
  tinjau ulangnya sudah lewat — versi naik `1.0 → 1.1`, jadwal berikutnya +12 bulan. Sebelumnya
  halaman pemeriksa selalu melaporkan "17 dokumen belum pernah dibaca" dan 2 tinjauan lewat
  karena basis data contoh tidak punya catatan apa pun.
- Kartu "Bersih — tidak ada temuan" tidak lagi memakan tinggi berlebih; label versi sidebar
  menjadi `SIMS v1.6`.

### Pengujian
- 8 asersi baru di `test_ops.py` (pemeriksa dokumen 0 temuan, setiap dokumen punya rincian &
  pernah dibaca, sisa kewajiban baca masuk akal, riwayat tinjauan ≥ 2, `/health` menyebut backend
  tanpa membocorkan sandi) + 26 asersi `test_dbdriver.py` → total **224 asersi** pada 5 rangkaian.

## [1.5.2] — 2027-01-01

Perbaikan keterbacaan neraca di halaman `#akuntansi` + koreksi keterangan tentang Supabase.

### Diperbaiki
- **KPI "Kewajiban + Ekuitas" tidak lagi membingungkan** — sebelumnya angkanya
  Rp 275,7 jt di samping "Total Aset" Rp 369,9 jt, sehingga terbaca seolah neraca tidak
  seimbang. Kekurangannya sebenarnya **laba berjalan Rp 94,2 jt** yang belum ditutup ke
  ekuitas karena tahun buku masih berjalan. Kini: sub-label menyebut laba berjalan, dan ada
  **kartu uji neraca** yang menuliskan `Aset = Kewajiban + Ekuitas + laba berjalan` dengan
  tanda ✓/✗ beserta nilai selisih bila ada.
- **Saldo pasiva tidak lagi dijumlah sebagai nilai absolut** — `Math.abs()` membuat akun kontra
  seperti *Prive* (bersaldo debit) justru **menambah** kewajiban+ekuitas. Sekarang saldo dipakai
  apa adanya. (Data contoh belum punya akun kontra, jadi angkanya tidak berubah — tetapi
  perhitungannya kini benar untuk akun kontra.)

### Dikoreksi (keterangan yang terlalu jauh)
- **SIMS berjalan di SQLite** (`server.py` memakai `sqlite3`; tidak ada driver PostgreSQL di
  dalam repo). Proyek Supabase adalah **cermin** untuk pelaporan/pemeriksaan, bukan basis data
  operasional. Karena itu v1.5.1 bukan "memperbaiki rapor massal yang selalu gagal", melainkan:
  (a) migrasi `14_kiosk_kode.sql` bisa dijalankan, (b) cermin **menjaga keunikan** NIS, nomor
  kuitansi, kode akun, dan `report_cards(student_id, term_id)`, dan (c) bila kelak adaptor
  PostgreSQL dipakai, `ON CONFLICT` sudah punya indeks rujukan.
- `db/README.md` — kalimat "cukup mengganti lapisan koneksi" diberi catatan bahwa **adaptor
  PostgreSQL belum disertakan**; cermin dipakai lewat SQL Editor/psql, bukan oleh server SIMS.

### Pengujian
- 3 asersi baru (total **190**): `aset = kewajiban + ekuitas + laba berjalan`, neraca saldo
  debit = kredit, dan penjaga akun kontra tidak dibalik tandanya.

## [1.5.1] — 2027-01-01

Perbaikan migrasi Supabase. Ditemukan saat menjalankan `14_kiosk_kode.sql` di SQL Editor:
`ERROR: 42P10: there is no unique or exclusion constraint matching the ON CONFLICT specification`.

### Diperbaiki
- **`14_kiosk_kode.sql` tidak lagi memakai `ON CONFLICT`** — penyisipan templat `WA_PENGUMUMAN`
  kini "insert … where not exists + update", lalu indeks unik dibuat eksplisit. Penyebabnya:
  `message_templates.code` **tidak unik** di cermin PostgreSQL (lihat di bawah).
  Sekalian: `kiosk_codes.id`/`user_id` menjadi `bigint` (sepadan `users.id`), duplikat kode
  dibersihkan sebelum indeks unik, dan berkas aman dijalankan berulang.
- **`15_indeks_unik.sql` (baru)** — menambahkan **29 indeks unik** yang hilang: `students.nis`,
  `users.username`, `employees.nip`, `accounts.code`, `invoices.invoice_no`,
  `payments.receipt_no`, `journal_no`, `voucher_no`, `programs.code`, `subjects.code`,
  `documents.code`, `message_templates.code`, `books.code`, `items.sku`, `assets.asset_no`,
  `leads.reg_no`, `posts.slug`, `pages.slug`, `canteen_*`, `payrolls`, `budgets`,
  `attendance(student_id, date)`, `employee_attendance(employee_id, date)`,
  `document_sections(document_id, seq)`, dan **`report_cards(student_id, term_id)`**.
  Setiap indeks dibuat dalam blok penjaga: bila ada data ganda, indeks itu dilewati (bukan
  menggagalkan seluruh skrip) dan sebabnya dicatat di tabel laporan `_laporan_indeks_unik`.
- **Rapor massal di Supabase** — `INSERT … ON CONFLICT (student_id, term_id)` pada `report_cards`
  sebelumnya pasti gagal (`42P10`) karena kunci uniknya tidak pernah terbawa ke PostgreSQL.
  Dengan `15_indeks_unik.sql`, penyusunan narasi satu kelas dan penyusunan ulang berjalan normal.

### Diubah
- **`gen_pg.py`** — pembangkit SQL PostgreSQL kini juga membaca `pragma index_list` (origin `u`)
  dan menulis `create unique index` untuk setiap CONSTRAINT UNIQUE, jadi instalasi baru tidak
  lagi kehilangan kunci unik. `01_tables.sql`, `02_constraints.sql`, `03_indexes.sql`, dan
  `07_seed_00_reset.sql` dibangkitkan ulang (kini memuat `kiosk_codes`, `documents`,
  `document_sections`, `document_reads`, `document_reviews`, `biaya_referensi`).
- `db/README.md` — bagian **"Proyek Supabase yang sudah berjalan — tambalan v1.5.1"** dengan
  urutan menjalankan `15` lalu `14`, plus cara membaca laporan indeks.

### Pengujian
- 1 asersi baru (total **187**): menyusun narasi rapor dua kali tidak menggandakan baris
  `report_cards` — penjaga bahwa kunci unik tetap ada.

## [1.5.0] — 2027-01-01

Rilis "sekolah terbuka untuk wali": profil ustadzah, rencana sekolah, pengumuman tersegmentasi
sampai ke WhatsApp wali, dan portal wali di layar kiosk tanpa mengetik NIS di tempat umum.

### Ditambahkan
- **Halaman publik profil ustadzah (`/ustadzah`)** — 14 ustadzah & tim, dikelompokkan per unit
  (Akademik, Keuangan, Manajemen, Operasional), kolom pencarian langsung (nama, jabatan, unit,
  pendidikan), kartu memuat nama panggilan, jabatan, tahun bergabung, wali kelas, pendidikan &
  sertifikasi, serta jumlah catatan setoran tahfidz. API: `GET /api/public/ustadzah` — **tanpa**
  NIK, NPWP, rekening, atau gaji.
- **Halaman publik "Rencana Sekolah" (`/rencana`)** — KPI (program aktif, agenda terjadwal, SPP
  terendah, dokumen acuan), tabel **program & biaya** (SPP, uang pangkal, formulir), **5 fokus
  tahun**, **agenda tahun ajaran** dikelompokkan per bulan, serta ringkasan **KOSP** (11 bab +
  4 lampiran) dan **K14** (PAUD/TK, 10 bab). API: `GET /api/public/rencana`.
- **Pengumuman tersegmentasi** — `pengumuman_publik()` kini menyaring audiens `pegawai`
  (hanya `orang_tua`/`semua`/`umum` yang tayang di situs & kiosk) dan menghormati `expire_at`.
  Pengumuman berkelas tampil hanya untuk kelas sasaran.
- **Sebaran pengumuman ke WhatsApp wali (`#sebaran`)** — tabel pengumuman: judul, tanggal terbit,
  sasaran (audiens atau kelas), jumlah **wali penerima** (guardian `is_billing`), status pesan
  (`terkirim` / `di antrean`), tombol **Siarkan WA**. API: `GET /api/v1/announcements/sebaran`
  dan `POST /api/v1/announcements/<id>/siarkan` (super_admin/kepala_sekolah/akademik, dicatat
  sebagai audit `sebar_pengumuman`, anti-duplikat 7 hari per nomor, templat `WA_PENGUMUMAN`).
- **Prioritas pengumuman di kiosk** — pengumuman bertanda *penting/segera/mendesak/wajib/batas
  akhir* dinaikkan ke atas dengan garis emas dan label **PENTING**; bila teks berjalan kosong,
  kiosk memakai judul pengumuman penting sebagai ticker. Slide kiosk bertambah jadi **6**
  (ditambah *Rencana Sekolah Tahun Ini*: 4 fokus + 3 paket biaya).
- **Portal wali di kiosk tanpa mengetik NIS** — wali menekan **Buat kode akses kiosk** di Portal
  Wali (`POST /api/v1/portal/kode`), lalu memasukkan **6 angka** pada tab **Kode wali** di kiosk
  (`POST /api/public/kiosk/kode`). Kode berlaku **5 menit**, **sekali pakai** (hangus setelah
  dipakai, kode lama otomatis dihapus saat kode baru dibuat), dibatasi 10 percobaan per IP per
  10 menit, layar tertutup sendiri setelah 90 detik. Panel kini juga memuat **pengumuman untuk
  wali**. Data yang dikirim tetap terbatas (tanpa telepon wali, alamat, NIK).

### Basis data
- Tabel baru `kiosk_codes` (`code` unik 6 digit, `user_id`, `created_at`, `expires_at`, `used_at`)
  + indeks `ix_kiosk_codes_code`. Migrasi: jalankan blok `kiosk_codes` pada `schema.sql`.
- Templat pesan baru `WA_PENGUMUMAN` di `seed.py`.

### Diubah
- `situs_publik()` memakai `pengumuman_publik()` (sebelumnya query sendiri tanpa filter audiens
  `pegawai`); tambahan `GET /api/public/ustadzah` & `/api/public/rencana` membawa `acuan` tanggal
  data sehingga halaman publik menyebut sumber acuannya.
- Menu **CMS & Komunikasi** menambah sub-menu *Sebaran Pengumuman*, *Halaman Ustadzah*,
  *Halaman Rencana Sekolah*; Portal Wali menambah kartu kode akses kiosk.

### Pengujian
- 21 asersi baru (total **186**): profil ustadzah & rencana, filter audiens publik, hak akses
  sebaran, idempotensi siarkan, siklus kode kiosk (buat → tukar → 410 → kode acak 404 → format
  salah 400 → kode lama hangus), dan pemeriksaan data sensitif kiosk.

## [1.4.0] — 2027-01-01

Rilis "akuntansi terlihat, website bisa diatur, dan kiosk untuk wali murid".

### Ditambahkan
- **Halaman Akuntansi (`#akuntansi`)** — sebelumnya jurnal & neraca hanya ada di API. Kini satu
  halaman berisi: KPI (total aset, kewajiban+ekuitas, pendapatan YTD, laba bersih), **Neraca Saldo**
  lengkap dengan penanda “D = K seimbang”, **Laba Rugi** (pendapatan vs beban), dan **Jurnal Umum**
  dengan tombol *Rincian* per jurnal (baris debit/kredit per akun). Menu baru di modul
  *Keuangan & Akuntansi* + kartu **Pintasan** di dasbor (Akuntansi, Laporan Keuangan, Konsistensi
  Biaya, Rapor Kelas, Pengingat Tinjauan, Sosialisasi Dokumen, Pengaturan, Sistem & Backup).
  API yang dipakai: `GET /api/v1/finance/trial-balance`, `/finance/journals`, `/finance/journal?id=`,
  `/finance/pl`.
- **CMS Pengaturan Website (`#situs`)** — 23 kolom siap sunting: identitas sekolah (7), beranda &
  PPDB, sambutan kepala sekolah, teks berjalan, pengaturan kiosk, dan media sosial, lengkap dengan
  **pratinjau beranda** langsung. API: `GET/PUT /api/v1/situs/pengaturan` (super_admin,
  kepala_sekolah, akademik; dicatat di audit log sebagai `ubah_website`).
- **`GET /api/public/situs`** — data siap pakai untuk situs sekolah & kiosk tanpa login: identitas,
  beranda (hero, CTA, PPDB, jam layanan, teks berjalan, sambutan), pengumuman terbit, agenda
  mendatang, program aktif, daftar ustadzah, dan statistik sekolah.
- **Kiosk layar lobi (`/kiosk`)** — halaman mandiri (tanpa login, `noindex`) untuk TV/tablet lobi:
  jam & tanggal berjalan, teks berjalan (marquee), 5 slide bergilir (Pengumuman, Agenda, Program &
  Biaya, Ustadzah & Tim, Sekolah dalam Angka + sambutan), navigasi tombol ← → / spasi, dan panel
  **Cek Perkembangan Anak**.
- **`POST /api/public/kiosk/anak`** — wali memasukkan **NIS + tanggal lahir** lalu melihat:
  kehadiran bulan berjalan (H/S/I/A), tunggakan beserta rincian tagihan, rapor terakhir (narasi &
  rekap kehadiran), 5 setoran tahfidz terakhir, 3 pembayaran terakhir, dan sebaran asesmen.
  Data sensitif (alamat, NIK, data wali) **tidak** dikirim; hasil menutup sendiri setelah 60 detik.
  Dibatasi **5 percobaan / 10 menit / IP** (percobaan yang berhasil tidak dihitung).
- Uji: **12 asersi baru** (neraca saldo, jurnal + rincian, laba rugi, situs publik tanpa login,
  isi kiosk, pengaturan website GET/PUT, perubahan langsung tayang, NIS keliru 404, data anak,
  tanpa alamat/NIK) → **total 165 asersi lulus** (57+17+31+60).

### Catatan
- 18 setting baru berawalan `web_` (hero, PPDB, sambutan, teks berjalan, kiosk, media sosial) —
  dapat diubah dari `#situs` tanpa menyentuh kode.
- Halaman kiosk memuat ulang data tiap 5 menit; bila `web_kiosk_aktif` = 0, teks berjalan
  menampilkan “Kiosk dinonaktifkan sementara dari SIMS”.

## [1.3.14] — 2027-01-01

### Ditambahkan
- **Sosialisasi dokumen (bukti baca).** Halaman **Dokumen & Kurikulum → Sosialisasi Dokumen**
  (`#sosialisasi`, API `GET /api/v1/dokumen/sosialisasi`): 4 KPI (kewajiban baca, sudah dibaca,
  belum membaca, cakupan), panel **Kewajiban baca saya**, tabel cakupan per dokumen (target peran,
  pembaca, bar cakupan, nama yang belum membaca), dan tabel cakupan per peran.
- **`POST /api/v1/dokumen/{kode}/baca`** — mencatat bukti baca seorang pengguna (idempoten, satu
  catatan per dokumen × pengguna lewat indeks unik `document_reads`). Peran di luar audiens dokumen
  ditolak **403**; super admin dikecualikan. Tombol **Saya sudah membaca** tersedia di halaman
  sosialisasi dan di dasbor setiap dokumen.
- **`POST /api/v1/dokumen/sosialisasi/permintaan`** — menyiapkan pesan WhatsApp **per pengguna**
  (bukan per dokumen) berisi daftar dokumen yang belum ia baca, memakai templat baru
  **`WA_SOSIALISASI`** (`{{nama}} {{jumlah}} {{daftar}} {{sekolah}}`), maksimal 6 dokumen per pesan
  (sisanya diringkas “dan N dokumen lain”). Anti-duplikat 7 hari per pengguna; hanya
  super_admin/kepala_sekolah/akademik.
- Tugas penjadwal **`dokumen_sosialisasi`** (setiap **7 hari**, 10080 menit) — `python3 jobs.py
  dokumen_sosialisasi`.
- Uji: **11 asersi baru** (peta sosialisasi, kewajiban = dokumen × peran, bukti baca ustadzah,
  tidak dobel, 403 peran di luar audiens, cakupan naik, K11 tidak lagi “tanpa pembaca”, 403
  bendahara, permintaan baca oleh akademik, antrean WA, tugas penjadwal) →
  **total 153 asersi lulus** (57+17+31+48).

### Catatan
- Tidak ada perubahan skema: fitur ini memakai tabel `document_reads` yang sudah ada sejak v1.3.8,
  jadi Supabase/PostgreSQL tidak perlu migrasi baru.
- Data contoh tetap apa adanya (belum ada catatan baca) — temuan “17 dokumen belum pernah dibaca”
  di Pemeriksa Dokumen kini punya alur penyelesaian, bukan lagi sekadar peringatan.

## [1.3.13] — 2027-01-01

### Ditambahkan
- **`db/postgres/13_dokumen_jadwal_tinjau.sql`** — menyelaraskan `documents.review_on` di
  Supabase/PostgreSQL dengan jadwal data contoh SIMS v1.3.10+ (berkas `09` masih mengisi semua
  dokumen dengan `2027-06-30`, sehingga halaman Pengingat Tinjauan menandai **17 dokumen lewat**).
  Setelah berkas ini dijalankan: **17 dokumen, 7 jatuh tempo** dalam 30 hari (P3, K3, P1, K7, K1, K9,
  K4), **2 sudah lewat** (P3, K3), sisanya 30-06-2028. Idempoten (`is distinct from`), plus kueri
  pemeriksaan yang menampilkan status “lewat N hari / hari ini / N hari lagi”.
- Berkas `12_dokumen_tinjauan.sql` kini merujuk ke berkas `13` dan tidak lagi memuat blok
  penyelarasan yang dikomentari.

### Catatan
- Hasil uji kecocokan: peta 17 baris di berkas `13` dijalankan pada basis data contoh → 7 dokumen
  jatuh tempo, 2 lewat, sama dengan daftar `GET /api/v1/dokumen/pengingat` di aplikasi.

## [1.3.12] — 2027-01-01

### Diperbaiki
- **`db/postgres/12_dokumen_tinjauan.sql` gagal di Supabase/PostgreSQL** dengan
  `ERROR 42883: operator does not exist: text < date`. Kolom `documents.review_on` bertipe **text**
  (sama seperti skema SQLite), sehingga perbandingan `review_on < date '2027-09-30'` tidak sah.
  Kini memakai pola yang sudah dipakai `04_views.sql`: saring dengan regex `^[0-9]{4}-[0-9]{2}-[0-9]{2}$`
  di subquery (`offset 0` sebagai penghalang pengoptimal) lalu bandingkan `review_on::date` dengan
  `settings.data_reference_date`.
- **Kunci asing pada migrasi itu bertipe `integer`**, sedangkan `documents.id`/`users.id` bertipe
  **bigint** — Postgres akan menolak (`incompatible key types`). Semua id kini `bigint`, kolom tanggal
  disimpan sebagai `text` mengikuti konvensi berkas 09/10, dan tabel diberi `enable row level security`.
- Ditambahkan blok `DO` yang **membuang tabel `document_reviews` versi keliru** (bila sempat terbuat
  dengan id `integer`) sebelum membuat ulang, plus komentar tipe di kepala berkas dan blok opsional
  untuk menyelaraskan `documents.review_on` di Postgres dengan jadwal data contoh SIMS.
- Sintaks berkas migrasi diverifikasi dengan parser PostgreSQL (`pglast`): 6 pernyataan, semua lolos.

### Catatan
- Aplikasi SIMS sendiri berjalan di SQLite (`schema.sql`), jadi perbaikan ini hanya menyangkut
  jalur Supabase/PostgreSQL. Tidak ada perubahan perilaku API atau tampilan.

## [1.3.11] — 2027-01-01

### Ditambahkan
- **Tindak lanjut tinjauan dokumen** (`POST /api/v1/dokumen/{kode}/tinjau`): mencatat bahwa dokumen
  sudah ditinjau — versi naik otomatis (1.0 → 1.1), jadwal tinjau ulang bergeser (bawaan **12 bulan**
  dari acuan data, dapat diisi sendiri), catatan rapat tersimpan, dan **audit log** mencatat
  `tinjau_dokumen`. Hak: pemilik dokumen (`owner_role`), kepala sekolah, super admin.
- Tabel **`document_reviews`** (riwayat tinjauan: tanggal, peninjau, versi sebelum/sesudah, jadwal
  berikutnya, catatan) + migrasi Postgres `db/postgres/12_dokumen_tinjauan.sql`.
- `GET /api/v1/dokumen/{kode}/tinjau` (riwayat satu dokumen) dan `GET /api/v1/dokumen/tinjauan`
  (riwayat semua dokumen). Riwayat juga tampil pada paket dasbor dokumen (`tinjauan`, `ringkas.tinjauan`).
- Halaman **Pengingat Tinjauan** kini punya tombol **Tandai ditinjau** per baris dan kartu
  **Riwayat tinjauan terakhir**; dasbor dokumen (`#dok/K1`…) mendapat kartu **Riwayat tinjauan**
  dan tombol **Tandai ditinjau**.
- **Pengingat WA yang belum terkirim untuk dokumen itu otomatis dibatalkan** saat tinjauan dicatat,
  sehingga tidak ada pesan basi setelah rapat tinjauan.
- Uji: **8 asersi baru** (riwayat satu/semua dokumen, 403 ustadzah, 422 tanggal lampau, pemilik
  mencatat tinjauan, pembatalan antrean WA, dokumen hilang dari daftar pengingat, riwayat pada
  dasbor) → **total 142 asersi lulus** (57+17+31+37).

### Catatan
- Versi dokumen naik pada digit minor (`1.0 → 1.1`, `1.9 → 1.10`); versi dapat diisi manual lewat
  `versi` bila rilisnya berbeda (mis. 2.0).
- Tanggal tinjau ulang berikutnya wajib **setelah** tanggal acuan sistem (ditolak 422 bila lampau).

## [1.3.10] — 2027-01-01

### Ditambahkan
- **Pengingat tinjauan dokumen otomatis via WhatsApp.** Dokumen K1–K14 dan P1–P3 kini punya
  jadwal tinjau ulang; yang jatuh tempo dalam **30 hari** (`settings.dokumen_review_days`) atau
  sudah lewat otomatis dibuatkan pesan WhatsApp untuk **pemiliknya** (`documents.owner_role`,
  cadangan: kepala sekolah) memakai templat **`WA_REVIEW`** (variabel `{{nama}} {{kode}}
  {{judul}} {{tanggal}} {{waktu}} {{sekolah}}`).
- Halaman **Dokumen & Kurikulum → Pengingat Tinjauan** (`#tinjauan`): 4 KPI (jatuh tempo, sudah
  lewat, sudah diingatkan, siap dikirim), tabel dokumen + status (“lewat 77 hari”, “jatuh tempo
  hari ini”, “14 hari lagi”), penerima beserta peran, dan tombol **Siapkan pengingat WA**.
  API: `GET /api/v1/dokumen/pengingat` (pratinjau, tanpa menulis),
  `POST /api/v1/dokumen/pengingat` (menyiapkan antrean; hanya super_admin/kepala_sekolah/akademik).
- Tugas penjadwal baru **`dokumen_review`** (setiap **24 jam**) di `jobs.py`; juga bisa dipanggil
  manual: `python3 jobs.py dokumen_review`. Pesan masuk `wa_outbox` berstatus `siap` dan dikirim
  oleh `wa_dispatch` (pada driver `manual`, pesan menunggu dikirim tangan dari menu Integrasi).
- **Anti-duplikat**: satu dokumen diingatkan paling banyak sekali per **7 hari** (diperiksa pada
  `wa_outbox` lewat `kind='tinjau_dokumen'`, `ref_table='documents'`, `ref_id`), sehingga penjadwal
  yang berjalan tiap hari tidak membanjiri WhatsApp.
- Data contoh: nomor WhatsApp untuk 8 akun (6281234500000–6281234500007) dan jadwal tinjau ulang
  dokumen yang bervariasi (P3 15-07-2027 lewat, K3 20-09-2027 lewat, P1 30-09-2027 hari ini,
  K7 05-10, K1 14-10, K9 20-10, K4 27-10-2027, sisanya 30-06-2028).
- Uji: **11 asersi baru** pada rangkaian ops (pratinjau, penerima bernomor WA, 403 untuk ustadzah,
  penyiapan oleh akademik, anti-duplikat, masuk antrean WhatsApp, isi pesan, tugas penjadwal
  terdaftar, penanda sudah diingatkan) → **total 134 asersi lulus** (57+17+31+29).

### Catatan
- Jam tulis `wa_outbox` untuk pengingat memakai **tanggal acuan data** (30-09-2027), bukan jam
  dinding, agar jendela anti-duplikat konsisten dengan jadwal tinjau ulang pada data contoh.
- `dokumen_review_days` dapat diubah dari tabel `settings` tanpa menyentuh kode (mis. 60 untuk
  persiapan akreditasi).

## [1.3.9] — 2027-01-01

### Ditambahkan
- **Penjagaan tarif (guard) berbasis dokumen P3.** Tabel `biaya_referensi` diisi dari
  `db/biaya_referensi.json` (dibangkitkan `scripts/gen_biaya_referensi.py` dari berkas
  `Daftar_Biaya_dan_Simulasi_2027_2028.xlsx`). Setiap penyimpanan `programs` (POST/PUT) kini
  diperiksa: tarif yang menyimpang dari P3 **ditolak HTTP 422** beserta rincian selisih.
  Perubahan yang memang disengaja dapat dikirim ulang dengan `_konfirmasi_biaya` + `_alasan`
  (tercatat di audit log).
- Halaman **Keuangan & Akuntansi → Konsistensi Biaya** (`#biaya`): perbandingan SPP/uang pangkal/
  biaya formulir per program (sekarang vs acuan P3) dan tombol **Selaraskan dengan P3**
  (super_admin/kepala_sekolah/bendahara, dicatat di audit log). API: `GET /api/v1/finance/biaya`,
  `POST /api/v1/finance/biaya/selaraskan`.
- Resource **Acuan Biaya (P3)** di modul Dokumen & Kurikulum untuk melihat/mengubah angka acuan.
- Uji: 5 asersi baru (acuan terbaca, KINDY dibandingkan, tarif menyimpang 422, peran ustadzah
  403) → **total 123 asersi lulus** (57+17+31+18). Rangkaian uji kini **dapat dijalankan berulang**
  (dokumen uji dihapus otomatis, payroll idempoten).

### Catatan
- Data contoh `programs` sengaja masih memakai tarif lama (KINDY 700rb, TOD 500rb, TPQ 300rb)
  sehingga halaman Konsistensi Biaya menampilkan **8 angka beda** — ini memperagakan mekanismenya.
  Menekan “Selaraskan dengan P3” sudah diuji: **8 selisih → 0**, tarif menjadi 450/350/400rb,
  dan audit log mencatat `selaraskan_biaya`. Tagihan yang sudah terbit tidak diubah (arsip historis).

## [1.3.8] — 2027-01-01

### Ditambahkan
- **Pemeriksa dokumen** (`#kesehatan`, API `GET /api/v1/dokumen/kesehatan`): memeriksa otomatis
  perpustakaan dokumen — lewat jadwal tinjau ulang, dokumen tanpa rincian bagian, dokumen yang belum
  pernah dibaca, pemilik yang tidak tercantum di audiens, dan nama peran yang tidak dikenal.
  Tombolnya ada di toolbar menu *Dokumen & Kurikulum → Dokumen*.
- `db/postgres/11_dokumen_perbaikan.sql` — perbaikan audiens K5 (pemilik kepala sekolah belum masuk
  audiens) beserta kueri pemeriksaan.

### Diperbaiki
- Data contoh: audiens **K5 Buku Panduan Ustadzah** kini memuat `kepala_sekolah` sehingga pemilik
  dokumen juga termasuk pembaca yang diwajibkan (temuan pemeriksa dokumen).
- Uji bertambah 5 asersi pemeriksa dokumen → **total 118 asersi lulus** (52+17+31+18).

### Catatan
- Pemeriksa melaporkan 17 dokumen berstatus "lewat jadwal tinjau ulang" karena tanggal tinjau
  (30 Juni 2027) sudah lewat dibanding acuan tanggal sistem (30 September 2027). Ubah tanggal tinjau
  bila memang sudah ditinjau, atau jadwalkan tinjauan.

## [1.3.7] — 2027-01-01

### Ditambahkan
- **Dasbor per dokumen di dalam SIMS.** Menu *Dokumen & Kurikulum → Dokumen*, klik kode dokumen
  (K1…P3) → terbuka dasbor khusus dokumen itu: KPI (jumlah bagian, sudah/belum dibaca, dokumen
  terkait), daftar bab/lembar yang bisa digulir, tabel **siapa belum membaca** dan **riwayat baca**,
  serta dokumen terkait satu kategori. Alamat langsung: `#dok/K1`.
- API `GET /api/v1/dokumen/<kode>` (dan `GET /api/v1/dokumen` untuk seluruh paket) — memakai RBAC
  yang sama dengan resource `documents`; kode tak dikenal → 404.
- Uji baru: K1 60 bagian terbaca, audiens & dokumen terkait terisi, hitungan belum-baca, K13 oleh
  bendahara, ustadzah boleh membuka, kode salah → 404. **Total 113 asersi lulus.**

### Catatan
- Dasbor di SIMS memuat data internal (siapa sudah membaca); berkas HTML mandiri di repo dokumen
  tidak memuat data pribadi sehingga aman dibagikan ke luar.
## [1.3.6] — 2027-01-01

### Ditambahkan
- **Rincian isi tiap dokumen** — tabel `document_sections` (261 bagian) memecah 17 dokumen menjadi
  bab/lembar/sesi nyata: K1 KOSP 60 bagian (BAB I–VII + lampiran), K11 Panduan ABK 33, K14 Rencana
  Bisnis 27, K4 Modul Toddler/TPQ 20, K5 Buku Panduan Ustadzah 14, K6 & K8 & P1 & P2 12,
  K12 & K13 11, K10 9, K9 8, K2 & K3 6, K7 & P3 4. Sumber: `scripts/extract_doc_structure.py`
  yang membaca berkas asli (docx/xlsx/pdf/md), bukan daftar karangan.
- Resource baru `document_sections` — menu **Dokumen & Kurikulum → Rincian Isi Dokumen**;
  hak baca seluruh peran internal, hak tulis super_admin/kepala_sekolah/akademik.
- `db/postgres/10_dokumen_rincian.sql` (idempoten) untuk memuat 261 bagian ke Supabase.
- Di repo dokumen: `Dashboard_Dokumen_Kurikulum.html` (pusat dokumen interaktif, bisa dicetak)
  dan `Breakdown_Dokumen_K1-K14.md` (breakdown per dokumen untuk dibagikan/di-print).

### Catatan
- Keputusan arsitektur: **tidak** membuat aplikasi dashboard terpisah — rincian dokumen hidup di
  dalam modul `dokumen` agar satu login, satu RBAC, satu sumber data. Lihat STATUS_LIVE_KOMERSIAL.md §8.

## [1.3.1] — 2026-12-31

### Ditambahkan
- **Jalur PostgreSQL/Supabase**: `db/postgres/` berisi SQL siap jalan (54 tabel, 75 kunci asing,
  14 indeks, 7 view, RLS) plus `gen_pg.py` yang membangkitkannya dari `sims.db`.
- Proyek Supabase `dnigifcrdnnzawtqvlwp` sudah berisi skema lengkap + 11.734 baris data contoh,
  dengan RLS aktif dan tabel `sims_meta` sebagai penanda versi.

### Diperbaiki
- Berkas seed PostgreSQL kini **idempoten** (`on conflict do nothing`) dan tidak lagi memakai
  `set session_replication_role` — aman dijalankan di SQL Editor Supabase yang sudah berisi data.
  Ditambahkan `07_seed_00_reset.sql` (kosongkan sebelum muat ulang) dan `08_verify.sql`.
- Jurnal saldo awal `JU-2027-07-0001`: total header (250.000.000) tidak sama dengan jumlah
  barisnya (267.510.000). Kini total dihitung dari baris sehingga neraca saldo konsisten
  di SQLite maupun PostgreSQL (952.365.900 D = K).

## [1.3.0] — 2026-12-28

### Ditambahkan
- **Rapor massal**: impor nilai asesmen bentuk pivot (NIS + kolom TP), matriks capaian
  per kelas, penyusunan narasi otomatis, rapor naratif siap cetak.
- **Antrean WhatsApp**: halaman antrean dengan status, percobaan ulang, dan pengiriman massal.
- **Adapter WhatsApp**: driver manual (wa.me), Fonnte, Wablas, dan WhatsApp Cloud API (Meta).
- **Adapter payment gateway**: driver manual, Midtrans, dan Xendit; pembuatan VA/QRIS dan
  webhook `/api/public/pg/callback` dengan verifikasi tanda tangan.
- **Penjadwal tugas**: penerbitan pengumuman terjadwal, pengiriman antrean WhatsApp,
  pengingat tagihan otomatis, pencadangan harian berotasi, pembersihan sesi.
- **Kode QR 2FA** memakai pustaka `vendor/segno` (BSD).
- **Pengaturan integrasi** di antarmuka: driver, kunci API, mode sandbox/production.
- **Paket repo dan deploy**: Dockerfile, docker-compose, nginx, systemd, skrip deploy,
  Makefile, CI GitHub Actions, OpenAPI, dan dokumentasi teknis.
- **Pengujian terisolasi**: `tests/run_all.py` menjalankan 94 asersi pada basis data sementara.

### Diubah
- Nomor dokumen (kuitansi, invoice, voucher) memakai tanggal acuan data, bukan tanggal server.
- `SIMS_DB` dan `SIMS_URL` dapat diatur lewat variabel lingkungan untuk pengujian.

### Diperbaiki
- `payment_requests` dari formulir kini otomatis mengisi `student_id` dan token.
- `ORDER BY` ambigu pada tabel hasil gabungan (saldo murid, outbox).
- Penomoran bulan tidak lagi kehilangan angka nol (`KWT/20279/…` menjadi `KWT/202709/…`).
- Hak akses saldo murid tidak lagi terbuka untuk akun wali.

## [1.2.0] — 2026-12-27
### Ditambahkan
- Impor Excel/CSV dengan templat `.xlsx`, notifikasi WhatsApp (wa.me), halaman bayar publik
  `/bayar` dengan unggah bukti transfer, verifikasi dua langkah (TOTP), kewajiban ganti sandi,
  perpustakaan, dan kantin dengan saldo murid yang terjurnal.

## [1.1.0] — 2026-12-27
### Ditambahkan
- Portal wali murid, profil murid 360°, cetak kuitansi & tagihan, ekspor CSV,
  pengaturan identitas sekolah, audit log, backup basis data, pembatas percobaan login.

## [1.0.0] — 2026-12-26
### Ditambahkan
- Rilis pertama: delapan modul (master data, akademik, keuangan, HRD & payroll, inventaris,
  CRM, CMS, dashboard), RBAC delapan peran, jurnal otomatis, dan laporan keuangan.
