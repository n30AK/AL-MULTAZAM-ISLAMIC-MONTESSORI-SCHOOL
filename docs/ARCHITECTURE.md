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

`GET /api/public/ustadzah` dan `GET /api/public/rencana` menyajikan dua halaman publik mandiri
(`static/ustadzah.html`, `static/rencana.html`). Keduanya hanya membaca `employees`, `programs`,
`documents` (KOSP `K1`, K14 `K14`), `events`, dan `settings` — tanpa data pribadi pegawai
(NIK/NPWP/rekening/gaji) dan tanpa data murid.

`pengumuman_publik()` menyaring `announcements` berstatus `terbit`, sudah lewat `publish_at`,
belum lewat `expire_at`, dan audiensnya tidak `pegawai`; fungsi ini dipakai bersama oleh
`/api/public/situs` (situs + kiosk) dan panel kiosk. Penyebaran ke WhatsApp memakai
`sebar_pengumuman()`: penerima = guardian `is_billing = 1` pada kelas sasaran (atau seluruh murid
aktif), satu pesan `WA_PENGUMUMAN` per nomor ke `wa_outbox` (`kind='pengumuman'`,
`ref_table='announcements'`), anti-duplikat 7 hari, dan hanya untuk pengumuman berstatus `terbit`.

`POST /api/public/kiosk/anak` memverifikasi **NIS + tanggal lahir** (`students.nis`, `birth_date`),
lalu mengembalikan ringkasan terbatas: kehadiran bulan berjalan, tagihan belum lunas, rapor terakhir,
tahfidz, pembayaran, dan sebaran asesmen. Tidak ada alamat/NIK/data wali yang dikirim. Pembatas:
5 percobaan per IP per 10 menit (percobaan sukses tidak dihitung), hasil di layar ditutup otomatis
setelah 60 detik.

### Kode akses kiosk (portal wali di layar lobi)
Mengetik NIS di layar lobi membuat data anak terlihat siapa pun. Karena itu wali dapat memakai
**kode sekali pakai**: `POST /api/v1/portal/kode` (peran `orang_tua`) membuat 6 digit acak
(`secrets`), menyimpannya di `kiosk_codes` bersama `expires_at` (5 menit) dan menghapus kode lama
milik pengguna yang sama. Kiosk menukarnya lewat `POST /api/public/kiosk/kode`: kode salah format
→ `400`, tidak dikenal → `404`, sudah dipakai/kedaluwarsa → `410`, lebih dari 10 percobaan per IP
per 10 menit → `429`. Setelah dipakai, `used_at` diisi sehingga kode tidak dapat diulang. Payload
diambil dari `parent_overview()` lalu **disterilkan**: hanya `siswa` (tanpa `parent_phone`,
`wa`, `name`, `address`, `nik`), kehadiran, tagihan, pembayaran, tahfidz, asesmen, rapor,
tunggakan, dan wali berupa nama + hubungan.

## Lapisan basis data (v1.6.0)
Aplikasi berbicara ke basis data hanya lewat `dbdriver` (`conn()`, `q()`, `x()`, `last_id()`).
Backend dipilih saat proses dimulai:

| Kondisi | Backend |
|---|---|
| `SIMS_DB_URL` / `DATABASE_URL` berawalan `postgresql://` dan `psycopg` terpasang | PostgreSQL / Supabase |
| selain itu (bawaan) | SQLite pada `SIMS_DB` |

SQL aplikasi ditulis dalam dialek SQLite. Untuk PostgreSQL, `translate()` mengubah:
`?` → `%s` (di luar tanda kutip dan komentar), `GROUP_CONCAT(x, '…')` → `string_agg(x, '…')`
(pemindai kurung seimbang), `LIKE` → `ILIKE` agar pencarian tetap tidak peka huruf besar/kecil
seperti SQLite, `IFNULL` → `coalesce`, `datetime('now')`/`date('now')` → `now()`/`current_date`,
dan `INSERT OR IGNORE` → `ON CONFLICT DO NOTHING`. `INSERT OR REPLACE` **ditolak** dengan pesan
jelas karena PostgreSQL menuntut kunci konflik eksplisit — lebih baik gagal terang-terangan
daripada menimpa baris yang salah.

Karena PostgreSQL tidak mengenal `cursor.lastrowid`, `last_id()` memakai `lastval()` setelah
penyisipan. `post_journal()` — satu-satunya tempat yang memakai koneksi langsung — memanggil
`_sql()` agar perintahnya ikut diterjemahkan.

Pemeriksa kesiapan: `python3 tools/cek_db.py` (versi PostgreSQL, 20 tabel/view, 7 kueri nyata,
6 indeks unik untuk `ON CONFLICT`). `GET /api/health` menyebut backend aktif dengan sandi
pada URL disamarkan menjadi `//***@`.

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
