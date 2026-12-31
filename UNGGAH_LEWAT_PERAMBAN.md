# Unggah repo lewat peramban — 3 kali seret, selesai

Repo GitHub Anda **kosong**, dan peramban GitHub hanya menerima **maksimal 100 berkas
per unggahan**. Karena itu seluruh isi repo (147 berkas) sudah saya pecah menjadi tiga
paket, masing-masing di bawah batas tersebut dan **struktur foldernya utuh**.

| Paket | Isi | Berkas | Ukuran |
|---|---|---|---|
| `unggah_github_1_situs_dan_dokumen.zip` | `README.md`, `.gitignore`, `CARA_PUSH.md`, `UNGGAH_LEWAT_PERAMBAN.md`, `website/`, `logo/` | 33 | 3,4 MB |
| `unggah_github_2_dokumen_dan_skrip.zip` | `dokumen/`, `scripts/` | 50 | 1,8 MB |
| `unggah_github_3_aplikasi_sims.zip` | `sims/` (aplikasi + db/postgres + deploy + uji) | 64 | 0,3 MB |

Total: **147 berkas** (riwayat commit tidak ikut pada cara peramban).

---

## Langkah (sekali per paket, ± 2 menit)

1. Unduh ketiga berkas zip di atas ke komputer Anda.
2. **Ekstrak** paket 1. Akan muncul: `README.md`, `.gitignore`, `CARA_PUSH.md`, folder
   `website/`, folder `logo/`.
3. Buka <https://github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL>.
4. Klik **Add file → Upload files**.
5. Buka folder hasil ekstrak, **pilih semua isinya** (Ctrl+A) lalu **seret** ke kotak unggah.
   > Jangan menyeret bungkus foldernya (`unggah_github_1…/`), seret **isinya**.
   > Kalau folder `website` ikut terseret sebagai folder, struktur akan benar.
6. Tulis pesan commit: `feat: situs sekolah, logo, dan indeks dokumen`
   → **Commit changes**.
7. Ulangi untuk paket 2 (`feat: dokumen yayasan, kurikulum, dan skrip pembangun`)
   dan paket 3 (`feat(sims): aplikasi SIMS v1.3.2 + jalur PostgreSQL/Supabase`).

Setelah ketiga paket masuk, repo berisi:

```
README.md              indeks seluruh berkas
CARA_PUSH.md           panduan ini (juga tersimpan di repo)
website/               13 halaman situs
logo/                  logo & favicon
dokumen/               KOSP, ATP, RPPH, SOP, rencana bisnis, blueprint SIMS, demo
scripts/               pembangkit dokumen
sims/                  aplikasi + db/postgres + deploy + uji + dokumentasi
```

---

## Catatan penting

- **`.gitignore`** ada di paket 1; pastikan ikut terunggah. Isinya menahan `sims.db`,
  `.env`, `uploads/`, `backups/`, `__pycache__` dari repo.
- **Folder tersembunyi** `.github/workflows/ci.yml` (CI untuk SIMS) berada di dalam paket 3
  sebagai `sims/.github/…`. Windows Explorer dan Finder kadang **melewatkan folder
  berawalan titik** saat menyeret. Bila CI tidak ikut, tidak masalah — berkasnya sudah
  ada di repo lokal dan saya bisa tambahkan belakangan lewat token, atau Anda buat manual:
  **Add file → Create new file**, nama `sims/.github/workflows/ci.yml`, tempel isinya.
- **Riwayat commit tidak terbawa** pada cara peramban. Bila nanti Anda ingin riwayatnya
  (termasuk tag `v1.3.0`, `v1.3.1`, dan `v1.3.2`), cukup kirim token fine-grained atau jalankan
  `git push` dari folder `repo_almultazam` — langkahnya ada di `CARA_PUSH.md`.
- **Jangan** mengunggah `sims/sims.db` manual: data contoh sudah dimuat ke Supabase, dan
  berkas itu bisa dibangun ulang dengan `python3 seed.py`.
- Kunci Supabase (`service_role`) **tidak ada** di repo. Taruh hanya di `.env` server.

---


## Catatan tentang SQL manual di Supabase

Proyek Supabase **sudah terisi penuh** (54 tabel + 7 view + 11.734 baris). Bila Anda
menempelkan `07_seed_01.sql` … `07_seed_10.sql` versi lama, PostgreSQL menolak dengan
`23505 duplicate key value violates unique constraint` — bukan kerusakan, hanya karena
barisnya sudah ada.

Berkas seed terbaru (v1.3.2) sudah **idempoten** (`on conflict do nothing`), jadi aman
dijalankan berapa pun kali. Untuk memeriksa keadaan sekarang, jalankan **satu** berkas:
`sims/db/postgres/08_verify.sql`. Untuk memuat ulang dari nol: `07_seed_00_reset.sql`
lalu `07_seed_01.sql` … `07_seed_10.sql`, terakhir `05_sequences.sql`.

Rincian lengkap + tabel troubleshooting: `sims/db/README.md`.

## Status pekerjaan lain

| Target | Status |
|---|---|
| Supabase `dnigifcrdnnzawtqvlwp` | **Selesai & terverifikasi** — 55 tabel (54 + `sims_meta`), 7 view, 73 kunci asing, 67 indeks, 11.734 baris, RLS aktif tanpa policy, 7 migrasi tercatat, urutan id benar. |
| Repo lokal `repo_almultazam` | **Siap** — 147 berkas, riwayat SIMS dipertahankan (subtree), tag `v1.3.0`/`v1.3.1`/`v1.3.2`, tanpa berkas rahasia. |
| GitHub | **Menunggu unggahan Anda** (tidak ada kredensial di lingkungan kerja saya). |
