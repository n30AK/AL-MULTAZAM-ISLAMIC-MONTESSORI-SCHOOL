# Arsitektur SIMS Al-Multazam

## Prinsip
1. **Nol dependensi wajib.** Aplikasi berjalan di atas Python 3 + SQLite. Satu-satunya
   pustaka pihak ketiga (`vendor/segno`) hanya dipakai untuk membuat kode QR dan
   disertakan langsung di repo, sehingga tidak perlu `pip install`.
2. **Basis data sebagai sumber kebenaran.** Semua angka laporan dihitung dari jurnal,
   bukan dari tabel rekap. Tidak ada angka yang diketik dua kali.
3. **Hak akses di server.** Setiap endpoint memeriksa peran pengguna; menu yang
   disembunyikan di antarmuka tetap ditolak di sisi API.

## Lapisan
```
static/ (SPA)  ──fetch JSON──▶  server.py (HTTP + RBAC + validasi)
                                   │
                                   ├── resources.py   manifest 37 tabel: kolom, formulir, hak akses
                                   ├── jobs.py        penjadwal latar (5 tugas)
                                   ├── integrations.py driver WhatsApp & payment gateway
                                   ├── reports        rapor, laba rugi, neraca, umur piutang
                                   └── sims.db        SQLite 53 tabel + 7 view
```

## Alur permintaan
1. `Handler.do_GET/POST` mem-parse rute `/api/<sub>`.
2. `_ctx()` memvalidasi token sesi (tabel `sessions`, berlaku 12 jam).
3. `can_view()` / `can_write()` mencocokkan peran dengan `RES[key]['roles']`.
4. CRUD generik (`create_row`, `update_row`) memakai definisi `fields` di `resources.py`,
   lalu memanggil `after_write()` untuk efek samping.

## Efek samping otomatis (`after_write`)
| Tabel | Efek |
|---|---|
| `payments` | menambah `paid_amount`, memperbarui status tagihan, jurnal kas ↔ piutang |
| `expenses` | jurnal beban ↔ kas saat berstatus dibayar |
| `stock_moves` | menghitung ulang stok barang dari seluruh mutasi |
| `book_loans` | menyesuaikan eksemplar tersedia |
| `canteen_sales` | mengurangi stok, memotong saldo murid, jurnal pendapatan kantin |
| `wallet_txns` | top up → kas ↔ titipan saldo murid |

## Penjadwal
Satu thread daemon di proses server. Setiap tugas mencatat eksekusi ke `job_runs`.
Interval: publish 10 mnt, wa_dispatch 5 mnt, sessions 60 mnt, reminder 12 jam,
dokumen_review 24 jam, dokumen_sosialisasi 7 hari, backup 24 jam. `python3 jobs.py <nama>` menjalankan satu tugas dari CLI.

`dokumen_review` memeriksa `documents.review_on` terhadap tanggal acuan data: dokumen yang jatuh
tempo dalam `settings.dokumen_review_days` hari (bawaan 30) atau sudah lewat dibuatkan pesan
`WA_REVIEW` untuk pemiliknya dan dimasukkan ke `wa_outbox` berstatus `siap`. Anti-duplikat 7 hari
diperiksa lewat `kind='tinjau_dokumen'` + `ref_table='documents'` + `ref_id`.

`dokumen_sosialisasi` menyiapkan permintaan bukti baca: untuk tiap pengguna aktif dihitung dokumen
audiensnya yang belum punya baris `document_reads`, lalu satu pesan digest `WA_SOSIALISASI`
dimasukkan ke `wa_outbox` (`kind='sosialisasi_dokumen'`, `ref_table='users'`, anti-duplikat 7 hari).
Bukti baca dicatat lewat `POST /api/v1/dokumen/{kode}/baca` (idempoten oleh indeks unik
`(document_id, user_id)`), dan ringkasannya dibaca dari `GET /api/v1/dokumen/sosialisasi`.

Tindak lanjut: `POST /api/v1/dokumen/{kode}/tinjau` mencatat baris `document_reviews`, menaikkan
`documents.version` (digit minor), menggeser `documents.review_on`, dan membatalkan baris
`wa_outbox` berstatus `siap` milik dokumen itu — jadi pengingat hanya hidup sampai tinjauan dicatat.

## Kiosk & situs publik
`GET /api/public/situs` mengembalikan identitas sekolah, isi beranda (dari `settings` berawalan
`web_`), pengumuman terbit (`announcements`), agenda mendatang (`events`), program aktif, daftar
ustadzah (`employees`), dan statistik. Halaman `/kiosk` (`static/kiosk.html`) memuatnya tiap 5 menit
dan berganti slide sesuai `web_kiosk_detik`.

`POST /api/public/kiosk/anak` memverifikasi **NIS + tanggal lahir** (`students.nis`, `birth_date`),
lalu mengembalikan ringkasan terbatas: kehadiran bulan berjalan, tagihan belum lunas, rapor terakhir,
tahfidz, pembayaran, dan sebaran asesmen. Tidak ada alamat/NIK/data wali yang dikirim. Pembatas:
5 percobaan per IP per 10 menit (percobaan sukses tidak dihitung), hasil di layar ditutup otomatis
setelah 60 detik.

## Integrasi
Driver dipilih lewat tabel `settings`; kunci dapat ditimpa variabel lingkungan
(`SIMS_WA_TOKEN`, `SIMS_PG_SERVER_KEY`, …) agar tidak tersimpan di basis data.
Mode bawaan adalah `manual`: WhatsApp lewat tautan wa.me, pembayaran lewat rekening
sekolah. Artinya sistem tetap berfungsi penuh tanpa akun pihak ketiga.

## Keamanan
- Kata sandi: PBKDF2-HMAC-SHA256, 120.000 iterasi, garam acak per pengguna.
- Sesi: token 32 byte acak, disimpan di server, kedaluwarsa 12 jam.
- 2FA: TOTP SHA-1 30 detik, jendela ±1 langkah, 6 kode pemulihan sekali pakai.
- Pembatas login: 5 percobaan per akun, 20 per IP, jendela 10 menit.
- Tautan bayar publik: kode HMAC-SHA256 dari nomor tagihan, nama murid disamarkan.
- Webhook gateway: sha512 (Midtrans) atau header token (Xendit).
- Audit: setiap perubahan data, impor, ekspor, dan verifikasi tercatat di `audit_log`.
