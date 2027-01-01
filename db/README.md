# Basis Data SIMS Al-Multazam

Aplikasi ini dapat berjalan dengan **dua basis data**:

| Jalur | Berkas | Dipakai untuk |
|---|---|---|
| **SQLite** (bawaan) | `sims.db` + `schema.sql` + `seed.py` | komputer sekolah, laptop pelatihan, demo satu berkas |
| **PostgreSQL / Supabase** | `db/postgres/*.sql` | server produksi, akses daring, banyak pengguna serentak |

Keduanya memakai **model data yang sama**: 60 tabel, 7 view, nama kolom identik.

> **Sejak v1.6.0 adaptornya ada:** `dbdriver.py` memilih backend dari `SIMS_DB_URL`. Bawaannya
> tetap SQLite (tanpa dependensi), sedangkan PostgreSQL/Supabase diaktifkan dengan
> `pip install "psycopg[binary]"` + `export SIMS_DB_URL='postgresql://…'`. Penerjemahan dialek
> (`?` → `%s`, `GROUP_CONCAT` → `string_agg`, `LIKE` → `ILIKE`, `IFNULL` → `coalesce`,
> `INSERT OR IGNORE` → `ON CONFLICT DO NOTHING`) ada di `dbdriver.translate()` dan diuji di
> `tests/test_dbdriver.py`. Periksa kesiapan sebuah basis data dengan `python3 tools/cek_db.py`.

> **Batasnya (jujur):** jalur PostgreSQL sudah diuji pada tingkat penerjemah SQL + kueri nyata
> yang dijalankan langsung di Supabase (lihat `STATUS_LIVE_KOMERSIAL.md` §8.13), tetapi **belum**
> diuji sebagai aplikasi penuh yang melayani pengguna dari PostgreSQL — server PostgreSQL tidak
> tersedia di lingkungan pengembangan ini. Uji beban dan uji alur penuh tetap perlu dilakukan
> di VPS/Supabase sebelum dipakai produksi.

---

## A. SQLite (bawaan, tanpa instalasi)

```bash
python3 seed.py          # bangun ulang sims.db + data contoh
python3 server.py 8090
```

---

## B. PostgreSQL / Supabase

### Isi folder `db/postgres/`

| Berkas | Isi |
|---|---|
| `01_tables.sql` | 60 tabel: kolom, primary key identity, nilai bawaan |
| `02_constraints.sql` | kunci asing (81 relasi) |
| `03_indexes.sql` | indeks + **30 indeks unik** dari CONSTRAINT UNIQUE (sejak v1.5.1) |
| `04_views.sql` | 7 view, `julianday()` SQLite diganti aritmetika tanggal PostgreSQL |
| `05_sequences.sql` | menyetel urutan identity setelah data masuk |
| `06_rls.sql` | mengaktifkan Row Level Security di semua tabel |
| `07_seed_00_reset.sql` | mengosongkan seluruh tabel data (untuk memuat ulang dari nol) |
| `07_seed_01..10.sql` | **data contoh lengkap 11.734 baris**, idempoten (`on conflict do nothing`) |
| `08_verify.sql` | pemeriksaan setelah pemuatan: jumlah baris, neraca saldo, baris yatim |
| `09`–`13_dokumen_*.sql` | migrasi dokumen kurikulum (K1–K14), rincian bagian, perbaikan, tinjauan, jadwal |
| `14_kiosk_kode.sql` | **v1.5.1** — tabel `kiosk_codes` (kode akses kiosk) + templat `WA_PENGUMUMAN`, tanpa `ON CONFLICT` |
| `15_indeks_unik.sql` | **v1.5.1** — 29 indeks unik yang hilang di cermin PostgreSQL (memperbaiki `42P10` pada rapor massal) |
| `gen_pg.py` | pembangkit berkas di atas dari `sims.db` — jalankan ulang bila skema berubah; sejak v1.5.1 ikut menulis indeks unik |

```bash
python3 db/postgres/gen_pg.py     # bangkitkan ulang seluruh berkas SQL
```

### Cara memasang di proyek Supabase

**Penting:** proyek `dnigifcrdnnzawtqvlwp` **sudah terisi lengkap** (skema + data).
Jangan jalankan `01`–`06` lagi di sana: `02_constraints.sql` akan menolak dengan
`constraint … already exists` — itu wajar, bukan kerusakan. Cukup jalankan
`08_verify.sql` untuk memeriksa keutuhan.

Urutan untuk **proyek baru yang masih kosong**:

| Langkah | Berkas | Bila skema sudah ada |
|---|---|---|
| 1 | `01_tables.sql` | lewati (`create table if not exists` aman, tapi tidak perlu) |
| 2 | `02_constraints.sql` | **lewati** (akan error `already exists`) |
| 3 | `03_indexes.sql` | aman diulang (`if not exists`) |
| 4 | `04_views.sql` | aman diulang (`create or replace`) |
| 5 | `07_seed_00_reset.sql` **hanya** bila ingin menghapus data lama | — |
| 6 | `07_seed_01.sql` … `07_seed_10.sql` | **aman diulang**: idempoten (`on conflict do nothing`) |
| 7 | `05_sequences.sql` | jalankan setelah data masuk |
| 8 | `06_rls.sql` | aktifkan RLS paling akhir |
| 9 | `08_verify.sql` | pemeriksaan angka |

### Proyek Supabase yang sudah berjalan — tambalan v1.5.1

Dua berkas ini **wajib** dijalankan di proyek `dnigifcrdnnzawtqvlwp` (dan proyek mana pun yang
sudah berisi data), dalam urutan ini:

1. **`15_indeks_unik.sql`** — menambahkan 29 indeks unik yang tidak terbawa generator lama.
   Tanpa ini: rapor massal gagal (`ON CONFLICT (student_id, term_id)` → `42P10`), dan keunikan
   NIS / nomor kuitansi / kode akun / kode templat tidak dijaga basis data.
   Berkas ini melaporkan hasil per indeks di tabel `_laporan_indeks_unik`; semua baris harus
   `ok`. Bila ada `gagal` (data ganda), bersihkan duplikatnya lalu jalankan ulang.
2. **`14_kiosk_kode.sql`** — membuat `kiosk_codes` + templat `WA_PENGUMUMAN`.
   Versi pertama gagal di Supabase dengan `42P10 … ON CONFLICT specification` karena
   `message_templates.code` tidak unik di cermin PostgreSQL; versi v1.5.1 tidak lagi memakai
   `ON CONFLICT`.

Periksa hasilnya: `08_verify.sql` menampilkan jumlah baris, neraca saldo
(debit harus sama dengan kredit), piutang, saldo murid, dan penghitung baris yatim
(semua harus 0).

Berkas `07_seed_*.sql` berukuran ± 100 KB per potong; SQL Editor menerimanya.
Bila memakai `psql`:

```bash
for f in db/postgres/0*.sql; do psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$f"; done
```

### Konvensi tipe yang dipakai

| SQLite | PostgreSQL | Alasan |
|---|---|---|
| `INTEGER PRIMARY KEY` | `bigint generated by default as identity` | id tetap bisa diisi eksplisit saat pemulihan data |
| `TEXT` untuk tanggal | tetap `text` format `YYYY-MM-DD` | perilaku aplikasi tidak berubah; perbandingan teks = perbandingan tanggal |
| `TEXT` untuk waktu | tetap `text`, bawaan `to_char(now(), 'YYYY-MM-DD HH24:MI:SS')` | idem |
| uang | `bigint` (rupiah tanpa desimal) | tidak ada pembulatan pecahan |
| `REAL` | `double precision` | hanya dipakai untuk skor KPI |

### Keamanan

- **RLS aktif di semua tabel, tanpa policy.** Kunci `anon`/`publishable` tidak dapat
  membaca maupun menulis apa pun. Yang boleh mengakses adalah *service role key*
  atau koneksi Postgres langsung — dan kunci itu **hanya** disimpan di server,
  tidak pernah di berkas front-end.
- Skema `public` sudah di-`analyze` setelah pemuatan massal.
- Kunci API sementara yang dipakai saat pemuatan data sudah dihapus kembali.

### Yang sudah terpasang di proyek Supabase `dnigifcrdnnzawtqvlwp`

- 4 migrasi skema: tabel, kunci asing + indeks, view, sequence + RLS
- 1 migrasi data: 11.734 baris (murid 96, wali 192, tagihan 384, kuitansi 334,
  kehadiran 6.144, asesmen 1.824, jurnal 42)
- tabel `sims_meta` berisi versi aplikasi, tanggal acuan data, dan catatan asal data

Verifikasi: `select sum(total_debit), sum(total_credit) from v_trial_balance;` → **952.365.900**
(kedua angka sama), `select sum(outstanding) from v_receivable;` → **29.425.000**.

---

## Troubleshooting

| Gejala | Sebab | Tindakan |
|---|---|---|
| `23505 duplicate key value violates unique constraint` saat menjalankan `07_seed_*.sql` | Barisnya **sudah ada** (proyek ini sudah dimuat sebelumnya) | Tidak perlu apa-apa: berkas seed versi ini idempoten, jalankan ulang pun tidak error. Bila memakai berkas lama, jalankan `07_seed_00_reset.sql` lebih dulu. |
| `42P07 relation … already exists` pada `01_tables.sql` | Tabel sudah dibuat | Aman, lanjutkan ke langkah berikutnya. |
| `42710 constraint … already exists` pada `02_constraints.sql` | Kunci asing sudah terpasang | Lewati berkas itu. |
| `permission denied to set parameter "session_replication_role"` | Versi lama berkas seed memakai `set session_replication_role` yang butuh hak superuser | Sudah dihapus dari berkas; pakai berkas terbaru. |
| `23503 insert or update violates foreign key constraint` | Berkas seed dijalankan **tidak berurutan** (`01` → `10`) atau tabel induk kosong | Jalankan berurutan dari `07_seed_01.sql`. |
| Neraca saldo tidak seimbang | Data lama bercampur data baru | Jalankan `07_seed_00_reset.sql` lalu seluruh seed lagi. |

### Memuat ulang dari nol

```sql
-- 1. kosongkan
\i 07_seed_00_reset.sql      -- atau tempel isinya di SQL Editor
-- 2. isi lagi (berurutan)
\i 07_seed_01.sql  …  \i 07_seed_10.sql
-- 3. setel urutan id + pemeriksaan
\i 05_sequences.sql
\i 08_verify.sql
```
