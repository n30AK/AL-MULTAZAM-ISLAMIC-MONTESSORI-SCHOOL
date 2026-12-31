# Riwayat Perubahan SIMS Al-Multazam

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id/1.1.0/).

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
