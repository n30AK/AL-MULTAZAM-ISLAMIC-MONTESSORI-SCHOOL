# SIMS Al-Multazam Montessori

Sistem Informasi Manajemen Sekolah untuk **TK Al-Multazam Islamic Montessori School**,
Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto.

Berjalan tanpa dependensi wajib: **Python 3 + SQLite**. Satu-satunya pustaka pihak ketiga
(`vendor/segno`, pembuat kode QR, lisensi BSD) disertakan di dalam repo sehingga tidak ada
`pip install`, tidak ada `node_modules`, dan tidak ada CDN.

**Versi 1.7.4** — lihat [`CHANGELOG.md`](CHANGELOG.md).

---

## Jalankan dalam 30 detik

```bash
cd sims
python3 seed.py          # bangun basis data + data contoh (opsional)
python3 server.py 8090   # nyalakan aplikasi
```

Buka <http://localhost:8090>.

| Username | Peran | Cakupan |
|---|---|---|
| `admin` | Administrator Sistem | semua modul |
| `kepsek` | Kepala Sekolah | semua kecuali akun pengguna |
| `bendahara` | Bendahara | keuangan, inventaris, master |
| `akademik` | Admin Akademik | master, akademik, CRM, CMS |
| `ustadzah` | Ustadzah | akademik, data murid |
| `hrd` | HRD & Umum | kepegawaian, payroll, CRM, CMS |
| `inventaris` | Petugas Inventaris | inventaris, aset, kantin |
| `orangtua` | Orang Tua | portal wali murid |

Kata sandi semua akun: `Almultazam2027!`
Akun `ustadzah` sengaja bertanda *wajib ganti sandi* agar alurnya bisa dicoba.

---

## Modul

- **Master Data** — murid, wali, pegawai, kelas, program, akun pengguna
- **Akademik** — kehadiran, asesmen 19 TP, tahfidz & tahsin, RPPH, rapor naratif, rapor kelas
- **Keuangan & Akuntansi** — COA, tagihan, penerimaan, pengeluaran, anggaran, vendor, jurnal,
  laba rugi, neraca, umur piutang
- **HRD & Payroll** — kehadiran pegawai, cuti, payroll (BPJS + PPh 21), KPI
- **Inventaris & Aset** — stok, mutasi, opname, aset tetap
- **Kantin & Perpustakaan** — penjualan, saldo murid, sirkulasi buku, denda
- **CRM & PPDB** — lead, funnel, aktivitas, kampanye, konversi
- **CMS & Komunikasi** — artikel, halaman, pengumuman berjadwal, agenda, antrean WhatsApp
- **Laporan** — 20 laporan siap cetak (akademik, keuangan, SDM, operasional, dokumen) dengan
  tombol **Cetak / PDF** dan **Ekspor CSV**

## Yang baru di v1.8.0

- **Situs publik dibangun ulang** mengikuti irama tata letak templat Parallo
  (hero penuh + panel translusen, tiga kartu fitur, blok gambar↔teks, pita aksen).
- **HTML 16 halaman: 2.223 KB → 287 KB (−87 %)** — logo base64 33–221 KB per halaman
  diganti satu `assets/logo-al-multazam.svg`.
- **Aksesibilitas:** 16/16 halaman punya *skip link*; target sentuh < 36 px di beranda
  22 → 0; kontras < 4.5:1 di beranda 25 → 0; menu ponsel 9 → 14 halaman.
- 4 foto AI baru (tanpa wajah) dalam 3 lebar responsif + `srcset`/`sizes`.
- Analisis: `dokumen/AUDIT_UIUX_SITUS_v1.8.0.md`; bukti visual
  `UIUX_Situs_Sebelum_Sesudah.html`; paket unggah `unggah_pages_v1.8.0.zip`.

## Yang baru di v1.7.4

- **Lembar cetak diperiksa sampai ke PDF-nya, bukan hanya DOM.** 20 laporan dicetak
  sungguhan (A4 tegak) lalu setiap halaman diukur: tidak ada halaman nyaris kosong dan
  blok tanda tangan selalu ada. Hasil: **20/20 laporan · 38 halaman · 0 halaman kosong**.
- **Blok tanda tangan tidak lagi terpotong antarhalaman.** Dulu tanda tangan dan kaki
  laporan bisa terpisah — pada *Rekap Pengeluaran* malah menyisakan satu lembar berisi
  satu baris kaki laporan saja. Sekarang tanda tangan + kaki laporan jadi satu kesatuan
  (`break-inside: avoid`), dan bila harus pindah halaman ia tampil sebagai
  **Lembar Pengesahan** yang menyebut judul laporan, jumlah baris, dan tanggal acuan.
- **20 laporan × 8 peran disisir dengan mengklik tombol Cetak.** 75 lembar cetak berisi
  (admin 20, kepsek 20, bendahara 10, akademik 8, ustadzah 9, hrd 6, inventaris 2),
  semuanya dengan kop sekolah, baris data, dan dua tanda tangan; peran yang tidak berhak
  diarahkan ke Pusat Laporan (bukan lembar kosong).
- **Akun wali tidak lagi menemui jalan buntu** di Pusat Laporan: ada penjelasan + tombol
  *Buka Portal Wali* yang langsung menuju data anaknya.
- Alat baru `tools/cek_cetak_pdf.py` — penjaga tetap untuk hal di atas.

## Yang baru di v1.7.3

- **Menu "Rapor Naratif" tidak lagi kosong.** Data contoh ternyata tidak pernah mengisi
  tabel `report_cards`, sehingga menu itu menampilkan *0 data* dan terlihat rusak. Kini
  seed menyusun narasi untuk **26 murid** (Kinder A1 & B1, Semester 1) memakai penulis
  narasi yang sama dengan tombol *Susun narasi* di aplikasi — 24 berstatus **final**, 2
  sengaja dibiarkan **draf** agar status di laporan terlihat apa adanya.
- **Rapor draf tidak lagi tampil di tempat umum.** Layar kiosk di lobi dan portal wali
  sebelumnya menampilkan rapor apa pun statusnya, termasuk draf yang belum diperiksa
  ustadzah. Sekarang keduanya hanya menampilkan rapor `final`/`terkirim`.
- `tests/test_ops.py` menambah **5 pemeriksaan privasi rapor** (total **255 asersi**):
  draf tersembunyi di kiosk, tampil setelah difinalkan, narasi tidak kosong, portal wali
  tidak membocorkan draf, dan seed menyiapkan rapor.
- Kartu kiosk untuk `AM24001` kini menampilkan rapor final 585 huruf — ikut tersemat di demo.

## Yang baru di v1.7.2

- **Menu Kiosk, Halaman Ustadzah, dan Halaman Rencana Sekolah kini berfungsi di demo satu
  berkas.** Sebelumnya ketiganya bertanda ↗ dan menuju `/kiosk`, `/ustadzah`, `/rencana` —
  alamat server yang tidak ada di berkas tunggal, sehingga tab baru kosong. Sekarang ketiga
  halaman **disematkan di dalam demo** (dibuka pada lapisan penuh + tombol Tutup) lengkap
  dengan datanya: papan pengumuman & jam kiosk, profil 14 ustadzah, dan rencana sekolah
  2027/2028.
- **Pencarian anak di kiosk ikut bekerja tanpa server** — contoh NIS `AM24001` dengan
  tanggal lahir `2021-03-13` menampilkan kehadiran bulan ini, tunggakan, dan tagihan.
  Kode wali (6 angka) tetap butuh server, dan demo menjelaskannya.
- Data halaman publik disimpan **base64** agar `</script>` di dalam HTML tidak merusak berkas.
- `tools/cek_demo.py` menambah pemeriksaan: halaman publik tersemat + masuk otomatis
  aman-sandbox (total **35 pemeriksaan**).

## Yang baru di v1.7.1

- **Demo satu berkas bisa dibuka di dalam iframe ber-sandbox** — sebelumnya masuk-otomatis
  memakai `form.requestSubmit()`, yang **diblokir peramban** pada iframe
  `sandbox="allow-scripts"` (`Blocked form submission … allow-forms`), sehingga demo tampak
  kosong/terkunci di halaman login. Sekarang event `submit` dipicu langsung
  (`dispatchEvent`), jadi demo berjalan di panel pratinjau, Google Sites, atau mana pun.
- **`tools/ringkas_demo.py`** — versi ringkas demo (2,88 MB → 1,33 MB) untuk pratinjau yang
  membatasi ukuran berkas; 20 laporan tetap utuh, hanya riwayat panjang dipangkas.
- **`tools/cek_pages.py`** — menguji situs sekolah di jalur proyek GitHub Pages
  (`/NAMA-REPO/`) supaya tidak ada aset 404; situs kini memakai path relatif.
- Berkas `.nojekyll` + halaman situs siap unggah di akar repo (paket `unggah_pages_*.zip`).

## Yang baru di v1.7.0

- **Pusat Laporan (`#laporan`)** — 20 laporan siap cetak, dikelompokkan per modul dengan
  saringan; grup menu **Laporan** di sidebar menampilkan semuanya.
- **Setiap laporan punya Cetak / PDF** — kop sekolah, judul, periode/acuan data, ringkasan
  angka kunci, tabel dengan kepala berulang, baris TOTAL, dan blok tanda tangan. Tombol
  "Cetak" lama di Dashboard/Akuntansi yang mencetak kertas kosong sudah diganti.
- **Ekspor CSV** per laporan (dipisah `;`, siap dibuka Excel).
- Laporan: murid per kelas, kehadiran per kelas, tahfidz, asesmen, status rapor, agenda,
  tagihan, penerimaan, pengeluaran, laba rugi, neraca saldo, umur piutang, payroll,
  kehadiran pegawai, cuti, stok, perpustakaan, kantin, aset tetap, sosialisasi dokumen.
- Lihat `Contoh_Hasil_Cetak_Laporan.pdf` untuk contoh hasil cetak 8 laporan.

## Yang baru di v1.6.1

- **Demo satu berkas ikut mutakhir** — `make demo` menghasilkan `SIMS_AlMultazam_Demo.html`
  (2,7 MB, tanpa server & internet) yang memuat Akuntansi, CMS website, Sebaran pengumuman,
  dan perpustakaan dokumen K1–K14 lengkap dengan bukti baca & riwayat tinjauan.
- **`tools/cek_demo.py`** memeriksa hasil ekspor (rute tiruan, data, 0 temuan, tanpa CDN).

## Yang baru di v1.6

- **Bisa jalan di PostgreSQL/Supabase** — `dbdriver.py` memilih backend dari `SIMS_DB_URL`
  (`postgresql://…` + `pip install "psycopg[binary]"`), menerjemahkan dialek SQLite yang dipakai
  aplikasi (`?`→`%s`, `GROUP_CONCAT`→`string_agg`, `LIKE`→`ILIKE`, `IFNULL`→`coalesce`,
  `INSERT OR IGNORE`→`ON CONFLICT DO NOTHING`). Tanpa `SIMS_DB_URL`, semuanya tetap SQLite.
- **`tools/cek_db.py`** — periksa backend, tabel, 7 kueri aplikasi, dan 6 indeks unik sebelum
  dipakai; `/api/health` menyebut backend aktif dengan sandi disamarkan.
- **Pemeriksa dokumen K1–K14 bersih: 19 temuan → 0** — data contoh kini memuat 24 bukti baca dan
  2 riwayat tinjau ulang (K3, P3 versi 1.1).

## Yang baru di v1.5.2

- **Neraca di `#akuntansi` lebih jujur** — KPI "Kewajiban + Ekuitas" menyebut laba berjalan,
  dan kartu uji neraca menuliskan `Aset = Kewajiban + Ekuitas + laba` dengan tanda ✓.
  Saldo akun kontra (Prive) tidak lagi dibalik menjadi positif.
- **Keterangan Supabase dikoreksi** — SIMS berjalan di SQLite; proyek Supabase adalah cermin
  pelaporan. Adaptor PostgreSQL belum disertakan (lihat `db/README.md`).

## Yang baru di v1.5.1

- **Migrasi Supabase diperbaiki** — `14_kiosk_kode.sql` tidak lagi memakai `ON CONFLICT`
  (penyebab `42P10`), dan `15_indeks_unik.sql` menambahkan 29 indeks unik yang hilang
  (termasuk `report_cards(student_id, term_id)` yang membuat rapor massal gagal di Supabase).
- **`gen_pg.py`** sekarang ikut menulis indeks unik, jadi instalasi baru tidak kehilangan kunci.

## Yang baru di v1.5

- **Halaman publik `/ustadzah`** — profil 14 ustadzah & tim per unit, pencarian langsung,
  wali kelas, pendidikan, sertifikasi, jumlah setoran tahfidz (`GET /api/public/ustadzah`).
- **Halaman publik `/rencana`** — program & biaya, 5 fokus tahun, agenda tahun ajaran per bulan,
  ringkasan KOSP 11 bab + K14 10 bab (`GET /api/public/rencana`).
- **Pengumuman tersegmentasi + sebar WhatsApp** — halaman `#sebaran` menampilkan sasaran (audiens
  atau kelas), jumlah wali penerima, status pesan, dan tombol *Siarkan WA*
  (`POST /api/v1/announcements/<id>/siarkan`, anti-duplikat 7 hari).
- **Portal wali di kiosk tanpa mengetik NIS** — wali membuat **kode 6 angka** di Portal Wali,
  memasukkannya di tab *Kode wali* pada kiosk (berlaku 5 menit, sekali pakai).
- **Kiosk 6 slide** — tambah slide *Rencana Sekolah*, pengumuman *PENTING* dinaikkan ke atas.

## Yang baru di v1.3

- **Rapor massal** — impor nilai bentuk *pivot* (NIS + kolom TP), matriks capaian per kelas,
  narasi otomatis (14 rapor/perintah), rapor naratif siap cetak per murid.
- **Antrean WhatsApp** — halaman antrean dengan status, galat, dan tombol kirim ulang.
- **Adapter WhatsApp** — `manual` (wa.me), `fonnte`, `wablas`, `meta` (Cloud API).
- **Payment gateway** — `manual`, `midtrans`, `xendit`; pembuatan VA/QRIS dan webhook
  `POST /api/public/pg/callback` dengan verifikasi tanda tangan (sha512 / header token).
- **Penjadwal tugas** — pengumuman terjadwal, pengiriman antrean WA, pengingat tagihan,
  pengingat tinjauan dokumen, pencadangan harian berotasi, pembersihan sesi. Riwayat di tabel `job_runs`.
- **Pengingat tinjauan dokumen** — dokumen K1–K14 & P1–P3 yang jatuh tempo dalam 30 hari
  (`settings.dokumen_review_days`) otomatis dibuatkan pesan WhatsApp untuk pemiliknya
  (templat `WA_REVIEW`), anti-duplikat 7 hari, halaman `#tinjauan`.
- **Tindak lanjut tinjauan** — tombol *Tandai ditinjau* pada halaman pengingat dan dasbor dokumen:
  versi naik (1.0 → 1.1), jadwal tinjau ulang bergeser 12 bulan, riwayat tersimpan di
  `document_reviews`, pengingat WA yang belum terkirim dibatalkan otomatis.
- **Sosialisasi dokumen** — halaman `#sosialisasi` dengan cakupan bukti baca per dokumen dan per
  peran, tombol *Saya sudah membaca* (idempoten), dan permintaan baca via WhatsApp per pengguna
  (templat `WA_SOSIALISASI`, anti-duplikat 7 hari, tugas `dokumen_sosialisasi` mingguan).
- **Akuntansi** — halaman `#akuntansi`: neraca saldo (D=K), laba rugi, dan jurnal umum dengan rincian
  baris per akun; menu di modul Keuangan + pintasan di dasbor.
- **CMS website sekolah** — halaman `#situs` untuk mengubah identitas, hero, PPDB, sambutan kepala
  sekolah, teks berjalan, kiosk, dan media sosial; data publik lewat `GET /api/public/situs`.
- **Kiosk layar lobi (`/kiosk`)** — 5 slide bergilir (pengumuman, agenda, program & biaya, ustadzah,
  statistik) + panel **Cek Perkembangan Anak** (NIS + tanggal lahir → kehadiran, tunggakan, rapor,
  tahfidz, pembayaran, asesmen) dengan pembatas 5 percobaan / 10 menit / IP.
- **Kode QR 2FA** dibuat lokal lewat `vendor/segno`.
- **Paket repo & deploy** — Dockerfile, docker-compose, Nginx, systemd, skrip deploy &
  pencadangan, Makefile, CI GitHub Actions, `openapi.yaml`, dokumentasi teknis di `docs/`.
- **Pengujian terisolasi** — `python3 tests/run_all.py` menjalankan **165 asersi** pada basis
  data sementara; basis data asli tidak tersentuh.

## Yang baru di v1.2

Impor Excel/CSV + templat `.xlsx` · WhatsApp wa.me + outbox · halaman bayar publik
`/bayar?inv=…&k=…` dengan unggah bukti transfer · verifikasi dua langkah (TOTP) ·
wajib ganti sandi · perpustakaan · kantin dengan saldo murid terjurnal.

## Yang baru di v1.1

Portal wali murid · profil murid 360° · cetak kuitansi & tagihan · ekspor CSV ·
pengaturan identitas sekolah · audit log · unduh basis data · pembatas percobaan login ·
navigasi ponsel.

---

## Struktur repo

```
sims/
├── server.py            API + penyaji halaman (stdlib, satu berkas)
├── dbdriver.py          lapisan basis data: SQLite (bawaan) atau PostgreSQL/Supabase
├── resources.py         manifest 37 resource: kolom, formulir, hak akses
├── jobs.py              penjadwal 5 tugas + CLI  (python3 jobs.py <nama>)
├── integrations.py      driver WhatsApp & payment gateway
├── schema.sql           53 tabel + 7 view + job_runs
├── seed.py              data contoh deterministik
├── export_static.py     ekspor demo satu berkas HTML
├── openapi.yaml         kontrak API (OpenAPI 3.0)
├── static/              index.html · styles.css · app.js · bayar.html · kiosk.html · ustadzah.html · rencana.html
├── vendor/segno/        pustaka kode QR (BSD, disertakan)
├── tests/               run_all.py + 5 rangkaian uji (224 asersi)
├── deploy/              nginx.conf · sims.service · deploy.sh · backup.sh
├── docs/                ARCHITECTURE · DEPLOY · SECURITY · OPERATIONS
├── Dockerfile · docker-compose.yml · Makefile · .env.example
└── sims.db              basis data (tidak di-commit)
```

## Perintah harian

```bash
make run       # jalankan server
make seed      # bangun ulang basis data + data contoh
make test      # 224 asersi pada basis data sementara
make backup    # cadangkan basis data ke backups/
make lint      # periksa sintaks
make docker    # bangun image
```

## API

Kontrak lengkap ada di [`openapi.yaml`](openapi.yaml). Ringkasnya:

```
POST   /api/auth/login              {"username","password","code"} → token
GET    /api/me                      profil + menu + manifest formulir
GET    /api/dashboard               16 indikator + 4 grafik + daftar pantau
GET    /api/r/{resource}            ?q=&page=&size=&sort=&dir=&filter.kolom=
GET|POST|PUT|DELETE /api/r/{resource}[/{id}]
POST   /api/r/leads/{id}/convert    lead → murid (NIS otomatis)
POST   /api/hr/payroll/run          {"period":"2027-10"}
GET    /api/finance/pl | trial-balance | aging
GET    /api/reports/attendance      ?from=&to=
GET    /api/reports/rapor           ?student_id=&term_id=
GET    /api/reports/rapor-kelas     ?class_id=&term_id=
POST   /api/reports/rapor/generate  susun narasi satu kelas
POST   /api/reports/assess-bulk/preview | run     impor nilai pivot
GET    /api/portal                  ringkasan wali murid
GET    /api/paylink?invoice_id=     tautan bayar publik
POST   /api/r/invoices/{id}/charge  buat VA/QRIS lewat gateway
GET    /api/wa/queue | POST /api/wa/dispatch | POST /api/wa/prepare
GET    /api/integrations            status driver (kunci disamarkan)
GET    /api/jobs | POST /api/jobs/run
GET    /api/import/template?resource=  templat .xlsx
POST   /api/import/preview | run
POST   /api/auth/2fa/setup | enable | disable
GET    /api/settings | PUT /api/settings
GET    /api/system | /api/audit
GET    /api/export?resource=&q=&t=  ekspor CSV
GET    /api/backup?t=               unduh basis data
POST   /api/public/pay-request      konfirmasi bayar (tanpa login)
POST   /api/public/pg/callback      webhook payment gateway
```

Semua endpoint kecuali `health`, `/public/*`, dan `login` memerlukan header
`Authorization: Bearer <token>`. Unduhan menerima token lewat `?t=` agar bisa diklik.

## Basis data: SQLite atau PostgreSQL/Supabase

Bawaan aplikasi adalah **SQLite** (nol instalasi). Untuk server produksi tersedia jalur
**PostgreSQL/Supabase** dengan model data identik — 54 tabel, 7 view, nama kolom sama.
SQL siap pakai ada di [`db/postgres/`](db/postgres/README.md):

```
01_tables.sql 02_constraints.sql 03_indexes.sql 04_views.sql
05_sequences.sql 06_rls.sql 07_seed_*.sql (data contoh 11.734 baris)
```

Jalankan berurutan di SQL Editor Supabase, atau:

```bash
for f in db/postgres/0*.sql; do psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$f"; done
```

RLS aktif di semua tabel tanpa policy: kunci `anon` tidak dapat membaca apa pun,
hanya *service role key* (disimpan di server) atau koneksi Postgres langsung.
Rincian konvensi tipe dan keamanan: [`db/README.md`](db/README.md).

## Konfigurasi

Bawaan aplikasi adalah **mode manual**: WhatsApp lewat tautan wa.me, pembayaran lewat
rekening sekolah. Artinya seluruh sistem berfungsi tanpa akun pihak ketiga.

Untuk mengaktifkan integrasi, salin `.env.example` → `.env` dan isi:

| Variabel | Nilai |
|---|---|
| `SIMS_WA_DRIVER` | `manual` `fonnte` `wablas` `meta` |
| `SIMS_WA_TOKEN` | token perangkat / akses |
| `SIMS_WA_SENDER` | nomor pengirim atau *phone number id* |
| `SIMS_WA_ENDPOINT` | domain khusus Wablas |
| `SIMS_PG_DRIVER` | `manual` `midtrans` `xendit` |
| `SIMS_PG_MODE` | `sandbox` `production` |
| `SIMS_PG_SERVER_KEY` / `SIMS_PG_CLIENT_KEY` | kunci gateway |
| `SIMS_DB` | lokasi basis data alternatif |
| `DATABASE_URL` | koneksi PostgreSQL/Supabase (opsional) |
| `SUPABASE_URL` / `SUPABASE_ANON_KEY` / `SUPABASE_SERVICE_ROLE_KEY` | akses Supabase; service role hanya di server |

Pengaturan yang sama bisa diisi dari antarmuka **Pengaturan → Integrasi**; variabel
lingkungan menang atas nilai di basis data.

## Menempatkan di server

Tiga jalur (rinciannya di [`docs/DEPLOY.md`](docs/DEPLOY.md)):

1. **Komputer sekolah** — `python3 server.py 8090`.
2. **VPS + Nginx + HTTPS** — `sudo ./deploy/deploy.sh`, lalu `certbot --nginx`.
3. **Docker** — `docker compose up -d --build`.

Pencadangan otomatis: `deploy/backup.sh` (crontab) atau penjadwal internal (harian,
rotasi 14 berkas di `backups/`). Keamanan: [`docs/SECURITY.md`](docs/SECURITY.md).
Operasional harian: [`docs/OPERATIONS.md`](docs/OPERATIONS.md).

## Aturan akuntansi yang ditegakkan

- Setiap jurnal wajib seimbang (debit = kredit); server menolak bila tidak.
- Pembayaran tagihan otomatis: update status tagihan + jurnal kas/piutang + kuitansi.
- Pengeluaran berstatus `dibayar` otomatis dijurnal.
- Penjualan kantin memotong saldo murid dan dijurnal (4070 pendapatan, 2350 titipan).
- Stok barang selalu = jumlah seluruh mutasi (tidak bisa disunting langsung).

## Pengujian

```bash
python3 tests/run_all.py          # semua rangkaian, basis data sementara
python3 tests/run_all.py core ops # pilih rangkaian
```

| Rangkaian | Asersi | Cakupan |
|---|---|---|
| `test_core` | 28 | master data, akademik, keuangan, payroll, RBAC |
| `test_portal` | 17 | portal wali, ekspor CSV, keamanan login |
| `test_features` | 31 | impor, perpustakaan, kantin, bayar daring, 2FA |
| `test_ops` | 18 | integrasi, penjadwal, rapor massal, webhook |

## Sebelum dipakai sungguhan

1. Ganti seluruh kata sandi demo; aktifkan 2FA untuk `admin`, `kepsek`, `bendahara`.
2. Kosongkan data contoh bila perlu — `python3 seed.py` membangun ulang dari nol.
3. Pasang di belakang HTTPS (lihat `deploy/nginx.conf`).
4. Jadwalkan pencadangan otomatis dan **uji pemulihannya**.
5. Isi rekening penerimaan di Pengaturan agar halaman bayar publik benar.

## Batasan yang perlu diketahui

- Sistem **tidak memindahkan uang**; pembayaran tetap lewat rekening/gateway sekolah.
- Driver WhatsApp resmi (Meta Cloud API) memerlukan akun WhatsApp Business yang
  didaftarkan sendiri oleh sekolah; begitu token tersedia, cukup isi pengaturan.
- Midtrans/Xendit memerlukan akun merchant terverifikasi; tanpa kunci, mode `manual` tetap jalan.
- Domain, DNS, sertifikat HTTPS, dan pembukaan port adalah tindakan di sisi server
  pengguna — tidak dapat dilakukan dari dalam aplikasi.
- SQLite cocok untuk satu sekolah (puluhan pengguna bersamaan). Bila suatu saat perlu
  multi-sekolah atau ratusan pengguna serentak, migrasi ke PostgreSQL adalah langkah
  berikutnya; lapisan data sudah terkumpul di `resources.py` sehingga perubahan terpusat.
