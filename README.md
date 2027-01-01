## Isi repositori ini

| Folder | Isi |
|---|---|
| `website/` | 16 halaman situs sekolah (beranda, Toddler, TPQ, Kindergarten, biaya, blog, 3 artikel, formulir PPDB, brosur, kalender, 404). Mandiri: tanpa CDN, gambar tertanam, bisa dibuka langsung dari berkas. |
| `sims/` | **Aplikasi SIMS v1.7.0** — 8 modul (termasuk Dokumen & Kurikulum + Rincian Isi Dokumen), 58 tabel + `sims_meta`, RBAC 8 peran, integrasi WhatsApp & payment gateway, rapor massal, penjadwal, paket deploy (Docker/Nginx/systemd), **250 asersi uji** lulus (6 rangkaian), `db/postgres/` untuk Supabase. |
| `dokumen/` | 17 dokumen resmi (K1–K14 + P1–P3), matriks akses, **dashboard pusat dokumen**, breakdown per dokumen, plus SOP keuangan, panduan go-live, blueprint SIMS, demo SIMS satu berkas. |
| `logo/` | Logo, mark, dan favicon. |
| `scripts/` | Skrip pembangun dokumen (python-docx / openpyxl / reportlab) agar setiap dokumen dapat dibangun ulang. |

**Situs sekolah versi GitHub Pages:** berkas situs ada di akar repo (lihat `.nojekyll`) —
`index.html` adalah beranda, `demo-sims.html` adalah demo SIMS satu berkas yang bisa dicoba
tanpa server, dan `contoh-cetak-laporan.pdf` berisi contoh hasil cetak 20 laporan.
Aplikasi SIMS penuh tetap butuh Python + SQLite, jadi tidak bisa dijalankan di GitHub Pages
(lihat `sims/deploy/GO_LIVE_VPS.md`).

**Mulai cepat:** `cd sims && python3 server.py 8090` → buka `http://localhost:8090`
(login `admin` / `Almultazam2027!`). Basis data Supabase: lihat `sims/db/README.md`.

### Pusat Dokumen (baru, v1.3.6)

| Berkas | Untuk apa |
|---|---|
| `dokumen/Dashboard_Dokumen_Kurikulum.html` | **Pusat dokumen**: 17 kartu. Klik kartu mana pun → **dasbor khusus dokumen itu** (isi per bab, tabel asli, lembar kerja, angka kunci, dokumen terkait). Siap dicetak (Ctrl+P) |
| `dokumen/dasbor/K1.html` … `P3.html` | 17 dasbor terpisah — untuk dibagikan atau dicetak satu dokumen saja |
| `dokumen/Pembanding_Dokumen.html` | **Pembanding & pemeriksa konsistensi**: K2↔K3 (pekan), P3↔K13↔SIMS (biaya), K7↔K14 (anggaran) + daftar temuan |
| `dokumen/Breakdown_Dokumen_K1-K14.md` | Breakdown tiap dokumen (K1–K14, P1–P3) dalam bentuk teks — untuk rapat/akreditasi |
| `dokumen/_struktur_dokumen.json` | Data mentah 261 bagian, dipakai dashboard + SIMS |
| SIMS → Dokumen & Kurikulum → **Dokumen** → klik kode (mis. K1) | Dasbor dokumen **di dalam aplikasi**: bab, KPI, siapa sudah/belum membaca, dokumen terkait. Alamat langsung: `#dok/K1` |
| SIMS → Dokumen & Kurikulum → **Rincian Isi Dokumen** | Versi CRUD 261 bagian (satu login, satu RBAC) |
| SIMS → Dokumen & Kurikulum → **Pemeriksa dokumen** (`#kesehatan`) | Pemeriksaan otomatis: tinjau ulang lewat, belum dibaca, tanpa rincian, pemilik di luar audiens |
| SIMS → Keuangan → **Konsistensi Biaya** (`#biaya`) | Tarif program dibandingkan acuan P3; tarif menyimpang ditolak saat disimpan; tombol *Selaraskan dengan P3* |

Cara memperbarui (setelah dokumen direvisi):

```bash
python3 scripts/extract_doc_structure.py    # 261 bagian (judul bab/lembar)
python3 scripts/extract_doc_detail.py       # isi nyata: teks, tabel, lembar, angka kunci
python3 scripts/build_dasbor_dokumen.py     # pusat dokumen + 17 dasbor
python3 scripts/build_breakdown_md.py       # breakdown Markdown
python3 scripts/build_pembanding.py         # pembanding antar dokumen + temuan
python3 scripts/gen_biaya_referensi.py      # acuan biaya P3 → sims/db/biaya_referensi.json
```

## TK Al-Multazam Islamic Montessori School — Mojokerto
**Yayasan Pendidikan Islam (YPI) Al-Multazam Mojokerto · Draf 1.0 · Desember 2026**  
**Pembaruan SIMS: Versi 1.7.0 · 1 Januari 2027 (Pusat Laporan — 20 laporan siap cetak)**

---

# PAKET DOKUMEN PENDIRIAN & OPERASIONAL

## A. DOKUMEN KURIKULUM (inti pendidikan)

> **Semua dokumen di bawah tersimpan di folder `dokumen/`** (bukan `Kurikulum/`) dan sudah
> terdaftar di **SIMS → modul Dokumen & Kurikulum**, sehingga setiap peran hanya melihat
> dokumen yang relevan dengan tugasnya. Peta akses per peran: `dokumen/Matriks_Akses_Dokumen.md`.

| # | Berkas | Isi | Untuk siapa |
|---|---|---|---|
| **K1** | `dokumen/KOSP_Kurikulum_Operasional_AlMultazam.docx` | **Dokumen kurikulum resmi** 11 bab + 4 lampiran: dasar hukum, struktur kurikulum, CP–TP, program tahunan & semester, modul ajar, asesmen, pengelolaan kelas, SDM, kemitraan orang tua, evaluasi kurikulum | Kepala Sekolah, Yayasan, pengawas Dinas Pendidikan |
| **K2** | `dokumen/ATP_32_Pekan_TKA_TKB.xlsx` | **Alur Tujuan Pembelajaran per pekan** — 6 lembar: Kode TP (19 butir), TK A S1/S2, TK B S1/S2, Rekap Ketercapaian | Ustadzah, Koordinator Kurikulum |
| **K3** | `RPPH_32_Pekan_TKA_TKB_AlMultazam.docx` | **Rencana harian 32 pekan** TK A & TK B + template RPPH + rubrik BB/MB/BSH/BSB | Ustadzah kelas |
| **K4** | `Modul_Toddler_TPQ_Kindy_AlMultazam.md` | Kerangka modul Toddler (3 tema × 12 pertemuan), TPQ (Tilawati 6 level, Tahfidz 24 bulan), Kindergarten | Ustadzah Toddler & TPQ |
| **K5** | `dokumen/Buku_Panduan_Ustadzah.docx` | **Panduan operasional harian** — rutinitas pagi, presentasi 3 tahap, bahasa yang menumbuhkan, penanganan perilaku, contoh pesan WhatsApp, 30 hari pertama | Ustadzah baru |
| **K6** | `Formulir_Cetak_AlMultazam_Montessori.pdf` | 5 formulir cetak: kartu tahfidz, kartu tahsin, observasi harian, pembiasaan ibadah, rekap kelas | Ustadzah & orang tua |
| **K7** | `dokumen/Inventaris_Aparatus_dan_Anggaran.xlsx` | Daftar 41 apparatus Montessori + media + sarpras, dengan harga dan rekap anggaran **Rp72,5 juta** | Yayasan, bagian sarpras |
| **K8** | `dokumen/Poster_Kalender_Akademik_2027_2028.pdf` | **Poster kalender akademik A3** — 32 pekan tema, tanggal penting, alur harian, agenda orang tua | Ditempel di kelas & ruang tunggu |
| **K9** | `dokumen/Silabus_Ekstrakurikuler_Berenang_Berkuda.docx` | Silabus 10 sesi berenang & 10 sesi berkuda, adab-fiqih, standar keselamatan, rubrik, anggaran | Instruktur & Kepala Sekolah |
| **K10** | `dokumen/Panduan_17_Fieldtrip.docx` | 17 lokasi fieldtrip: rute, jarak, biaya, perizinan, risiko, lembar kerja anak, template LK | Koordinator fieldtrip |
| **K11** | `dokumen/Panduan_Anak_Berkebutuhan_Khusus.docx` | **Panduan ABK** — lanjutan Bab VII KOSP. 7 bab + 3 lampiran: prinsip non-labeling, alur 7 tahap, tanda per usia, akomodasi per kondisi, RPI 9 komponen, kapasitas inklusi, formulir catatan perilaku & RPI | Ustadzah, Kepala Sekolah, orang tua |
| **K12** | `dokumen/Modul_Pelatihan_Montessori_12_Pertemuan.docx` | **Pelatihan ustadzah baru** — 12 sesi × 90 menit selama 6 pekan, peta kompetensi, rincian tiap sesi, rubrik micro teaching 7 aspek, portofolio, anggaran Rp6,3 juta | Kepala Sekolah, calon ustadzah |
| **K13** | `dokumen/Template_Laporan_Keuangan_Sekolah.xlsx` | **Spreadsheet keuangan berformula** — 11 lembar, 817 rumus: daftar siswa, SPP tahunan, penerimaan, pengeluaran, kas harian, rekap & laporan bulanan, anggaran vs realisasi, tunggakan | Bendahara, admin |
| **K14** | `dokumen/Rencana_Bisnis_5_Tahun.docx` | **Rencana bisnis 5 tahun** untuk pengajuan pembiayaan: proyeksi 2027/28–2031/32, 3 grafik, kebutuhan dana Rp180 juta, NPV/IRR/payback, sensitivitas, risiko, peta jalan | Yayasan, bank/mitra pendana |

### Alur kerja dokumen kurikulum
```
KOSP (K1)  →  ATP 32 pekan (K2)  →  RPPH harian (K3)  →  Formulir observasi (K6)
   ↑                                                              ↓
   └──────────────  Evaluasi & perbaikan  ←──  Asesmen & rapor ───┘
```

---

## B. DOKUMEN PENDIRIAN & MANAJEMEN

| # | Berkas | Isi |
|---|---|---|
| **P1** | `Blueprint_AL-Multazam_Montessori_Mojokerto.md` | Cetak biru induk: visi, legalitas 8 tahap, program, kurikulum, manajemen, RAB, timeline 12 bulan, risiko |
| **P2** | `Proposal_Pendirian_AlMultazam_Montessori.docx` | Proposal resmi 11 bab untuk diajukan ke Pengasuh & Pengurus Yayasan, lengkap dengan tanda tangan |
| **P3** | `Kit_Rekrutmen_AlMultazam_Montessori.docx` | 3 teks lowongan, template surat lamaran, alur seleksi 5 tahap, instrumen wawancara 10 butir, supervisi 12 butir, orientasi 30 hari |
| **P4** | `dokumen/SOP_Keuangan_dan_Administrasi.docx` | SOP keuangan & administrasi: batas kewenangan, pemisahan tugas, alur penerimaan SPP, pengadaan, kas kecil, payroll, pelaporan, 12 formulir standar |

---

## C. MATERI PEMASARAN

| # | Berkas | Isi |
|---|---|---|
| **M1** | `Brosur_PPDB_AlMultazam_Montessori.pdf` | Brosur 2 halaman A4 siap cetak + QR WhatsApp |
| **M2** | `logo/` | Logo resmi 4 ukuran: `logo_mark_512.png`, `logo_mark_192.png`, `favicon_32.png`, `logo_mark_full.png` |
| **M3** | `website/` | 12 halaman web: `index`, `toddler`, `tpq`, `kindergarten`, `biaya`, `blog`, 3 artikel SEO, `brosur`, `formulir`, `kalender` |
| **M4** | `website/blog.html` + `artikel-1/2/3.html` | **Blog SEO** — 3 artikel panjang (memilih TK Montessori, tahfidz usia 3 tahun, anak & HP) + 3 artikel mendatang, lengkap meta & JSON-LD |
| **M5** | `dokumen/Storyboard_Video_Profil_Sekolah.docx` | **Storyboard video profil 2:30** — 12 scene, shot list 12 item, jadwal produksi 4 hari, anggaran, formulir izin orang tua |
| **M6** | `dokumen/Panduan_GoLive_Website_AlMultazam.docx` | **Panduan go-live** 10 bab: batas peran, checklist 12 langkah, memilih domain, hosting & SSL, unggah, 8 titik pemeriksaan, Search Console, Google Bisnisku, biaya, perawatan | Yayasan, operator situs |
| **M7** | `website/` — paket teknis | `robots.txt`, `sitemap.xml` (12 URL), `site.webmanifest`, `404.html`, `.htaccess`, 6 ikon + favicon, canonical/Open Graph/JSON-LD di seluruh halaman | Operator hosting |

---

## D. RISET PENDUKUNG

| # | Berkas | Isi |
|---|---|---|
| **R1** | `Laporan_Pendidikan_Informal_Kota_Besar.md` | Riset pendidikan informal di kota besar Indonesia + metode pendidikan karakter |
| **R2** | `Analisis_Model_ALBATA_Islamic_Montessori.md` | Bedah model Albata Surabaya sebagai acuan replikasi |

---

## E. URUTAN MEMBACA YANG DISARANKAN

**Untuk Pengasuh / Pengurus Yayasan:**
P1 Blueprint → P2 Proposal → K1 KOSP (Bab I–III) → K7 Inventaris

**Untuk Kepala Sekolah baru:**
K1 KOSP lengkap → K2 ATP → P3 Kit Rekrutmen → K5 Panduan Ustadzah

**Untuk Ustadzah:**
K5 Panduan Ustadzah → K3 RPPH 32 pekan → K2 ATP (lihat kode TP pekan ini) → K6 Formulir

---

## F. STATUS KELENGKAPAN

### Tahap 1–2 (selesai)
- ✅ Kalender akademik visual 1 lembar (poster A3) — **K8**
- ✅ Silabus ekstrakurikuler berenang & berkuda — **K9**
- ✅ Panduan 17 fieldtrip — **K10**
- ✅ Blog & 3 artikel parenting untuk SEO — **M4**
- ✅ Storyboard video profil sekolah — **M5**
- ✅ SOP keuangan & administrasi yayasan — **P4**

### Tahap 3 (selesai)
- ✅ Panduan penanganan anak berkebutuhan khusus — **K11**
- ✅ Modul pelatihan Montessori 12 pertemuan — **K12**
- ✅ Template laporan keuangan siap pakai — **K13**
- ✅ Rencana bisnis 5 tahun untuk pembiayaan — **K14**
- ✅ Paket teknis situs (siap unggah) — **M7**
- ✅ Panduan go-live langkah demi langkah — **M6**

### Tahap 4 (selesai) — SIMS
- ✅ Blueprint SIMS 14 bab — **S1**
- ✅ Aplikasi SIMS berjalan: 8 modul, 53 tabel, 8 peran, 94 asersi uji — **S2**
- ✅ Dokumentasi operasional, API (OpenAPI), arsitektur, keamanan — **S3**–**S7**
- ✅ Paket repo siap dorong (git, Docker, systemd, Nginx, CI) — **S8**

### ⚠️ Menunggu tindakan yayasan (tidak bisa dikerjakan otomatis)
Agar situs benar-benar online, enam hal berikut menuntut identitas, pembayaran, dan verifikasi pihak luar:

- [ ] Membeli dan mendaftarkan domain atas nama yayasan
- [ ] Membuka akun hosting
- [ ] Mengunggah berkas ke server
- [ ] Memverifikasi Google Search Console dengan akun Google resmi lembaga
- [ ] Membuat & memverifikasi Google Bisnisku di lokasi fisik sekolah
- [ ] Mengaktifkan SSL dan menguji 8 titik pemeriksaan

Seluruh langkah tersebut diuraikan satu per satu di **M6**.

### Yang masih bisa dikerjakan berikutnya
- Surat izin digital & buku penghubung wali kelas di SIMS (rencana v1.4)
- Panduan kemitraan orang tua (pertemuan 12 kali setahun)
- Modul pelatihan lanjutan untuk ustadzah tahun kedua
- Kumpulan 30 lembar kerja anak siap fotokopi
- Panduan pendirian kelas baru (replikasi cabang kedua)
- ~~Portal orang tua pada SIMS~~ ✅ selesai di v1.1
- ~~Integrasi WhatsApp API untuk pengingat SPP otomatis~~ ✅ selesai di v1.3

## G. SISTEM INFORMASI MANAJEMEN SEKOLAH (SIMS)

> **Versi 1.3** — menutup tujuh pekerjaan yang tersisa: **impor nilai rapor massal**
> (bentuk pivot + matriks capaian kelas + narasi otomatis), **pengumuman berjadwal**,
> **WhatsApp API resmi** (driver manual, Fonnte, Wablas, Meta), **payment gateway**
> (Midtrans/Xendit + webhook bertanda tangan), **kode QR 2FA** lokal, **pencadangan
> terjadwal** berotasi, dan **paket repo/deploy** (git, Docker, systemd, Nginx, CI,
> OpenAPI). Seluruh sistem tetap berfungsi penuh tanpa akun pihak ketiga.
> Versi 1.2 sebelumnya: impor Excel/CSV, WhatsApp wa.me, halaman bayar publik, 2FA,
> wajib ganti sandi, perpustakaan, kantin bersaldo. Versi 1.1: Portal Wali Murid,
> profil 360°, cetak kuitansi/tagihan, ekspor CSV, pengaturan, audit log, backup.
> Dokumentasi: `sims/README.md`, `sims/docs/`, dan bab 12–13 Blueprint.

| # | Berkas | Isi |
|---|---|---|
| **S1** | `Blueprint_SIMS_AlMultazam_Montessori.docx` | **Blueprint SIMS 14 bab** — arsitektur, peta modul, model data 53 tabel, RBAC 8 peran, alur bisnis, dashboard 16 KPI, akuntansi, kesesuaian antar dokumen, penyebaran & peta jalan, integrasi & penjadwal (bab 13) |
| **S2** | `sims/` | **Aplikasi SIMS yang berjalan** — `schema.sql`, `seed.py`, `server.py`, `resources.py`, `jobs.py`, `integrations.py`, `static/`, `vendor/segno` |
| **S3** | `sims/README.md` | Cara menjalankan, akun demo, daftar endpoint, konfigurasi env, aturan akuntansi, pengujian |
| **S4** | `sims/docs/ARCHITECTURE.md` | Lapisan aplikasi, efek samping otomatis, penjadwal, keputusan keamanan |
| **S5** | `sims/docs/DEPLOY.md` | Tiga jalur penempatan: komputer sekolah, VPS + Nginx + HTTPS, Docker |
| **S6** | `sims/docs/SECURITY.md` | Kendali keamanan yang terpasang, kewajiban pengelola, batasan |
| **S7** | `sims/docs/OPERATIONS.md` | Rutinitas harian/bulanan, pencadangan, penanganan masalah, pemulihan |
| **S8** | `SIMS_AlMultazam_Repo_v1.3.zip` | **Repo siap dorong** — git (2 commit + tag v1.3.0), Dockerfile & compose, systemd, Nginx, skrip deploy/backup, Makefile, CI, `openapi.yaml` (versi riwayat: `SIMS_AlMultazam_v1.3.bundle`) |
| **S9** | `SIMS_AlMultazam_Demo.html` | Demo satu berkas tanpa server: seluruh modul, rapor, antrean WA, integrasi, penjadwal |
| **S10** | `sims/tests/` | 4 rangkaian uji, **94 asersi**, berjalan pada basis data sementara |

### Modul yang sudah berjalan

| Modul | Cakupan |
|---|---|
| Master Data | murid, wali, pegawai, kelas, program, akun pengguna |
| Akademik | kehadiran, asesmen 19 TP, tahfidz & tahsin, RPPH, rapor naratif, impor nilai pivot, matriks capaian kelas |
| Keuangan & Akuntansi | COA 36 pos, tagihan, penerimaan, pengeluaran, anggaran, vendor, jurnal, laba rugi, neraca saldo, umur piutang |
| HRD & Payroll | kehadiran pegawai, izin & cuti, payroll (BPJS + PPh 21), KPI |
| Inventaris & Aset | 30 jenis barang, mutasi stok, opname, aset tetap & nilai buku |
| CRM & PPDB | lead, funnel 8 tahap, aktivitas, kampanye, konversi jadi murid |
| CMS & Komunikasi | artikel blog, halaman, pengumuman berjadwal, agenda, antrean WhatsApp |
| Integrasi & Otomasi | driver WhatsApp (manual/Fonnte/Wablas/Meta), payment gateway (Midtrans/Xendit), penjadwal 5 tugas, cadangan harian |
| Dashboard | 16 indikator, 4 grafik, 6 daftar pantau |

### Menjalankan
```
cd sims && python3 seed.py && python3 server.py 8090
login: admin / Almultazam2027!
```

---

---

*Semua dokumen menggunakan identitas yang sama: hijau #0F4D3A, emas #C9A227, tagline "Where Sholih & Sholihah Begin", kontak +62 856-7300-519.*
