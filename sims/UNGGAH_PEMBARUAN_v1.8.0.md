# Unggah v1.8.0 — dua zip, dua kegunaan

**Penting dulu:** tidak ada repo GitHub terpisah untuk SIMS. Semua isi (situs, SIMS,
dokumen) ada di **satu repo**: `n30ak/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL`.
Jadi "diunggah pada SIMS" = diunggah ke repo yang sama ini, ke folder `sims/`.

| Zip | Isi | Diunggah ke | Kapan dipakai |
|---|---|---|---|
| `unggah_pages_v1.8.0.zip` (2,5 MB) | 16 halaman situs + `assets/` + `demo-sims.html` + `README.md` — semuanya di akar, tanpa subfolder | **akar repo** | **Ini yang membuat situsmu bisa diklik orang.** Beranda = `index.html` |
| `unggah_github_24_delta_v1.8.0.zip` (2,2 MB) | `website/`, `dokumen/`, `scripts/`, `sims/`, `CHANGELOG.md`, `SIMS_AlMultazam_Demo.html`, `UNGGAH_PEMBARUAN_v1.8.0.md` | **akar repo** (folder-folder) | Menyimpan versi sumber + dokumentasi + SIMS v1.8.0 di dalam repo |

> GitHub **tidak** mengekstrak zip. Ekstrak dulu di komputer, baru tarik berkasnya.

---

## Cara A — situs langsung jadi beranda (disarankan)

Hasilnya: `https://n30ak.github.io/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL/` menampilkan
situs baru (bukan README lagi).

1. Ekstrak `unggah_pages_v1.8.0.zip`.
2. Buka repo → **Add file → Upload files**.
3. Tarik **semua isi hasil ekstrak** ke jendela unggah — pastikan folder **`assets/`**
   ikut (berisi `situs.css`, `situs.js`, `daftar-online.js`, `poles.css`, `logo-al-multazam.svg`,
   dan `img/` berisi 12 foto).
4. Commit message: `v1.8.0 — situs publik bergaya Parallo, HTML -87%`
5. Commit. Tunggu ±1 menit, buka URL di atas.

Lalu (opsional, untuk arsip) unggah dari `unggah_github_24_delta_v1.8.0.zip`:
folder **`dokumen`**, **`scripts`**, folder **`sims`**, serta berkas `CHANGELOG.md` dan
`UNGGAH_PEMBARUAN_v1.8.0.md` — **tanpa** folder `website` (isinya sudah ada di akar).

## Cara B — tetap berfolder `website/`

Kalau kamu ingin struktur repo rapi (beranda tetap README), unggah **seluruh isi**
`unggah_github_24_delta_v1.8.0.zip` (folder `website`, `dokumen`, `scripts`, `sims`).
Situsnya hidup di `https://n30ak.github.io/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL/website/index.html`.
Konsekuensinya: tautan internal situs memakai path absolut `/assets/...`, sehingga
gambar/gaya **tidak** muncul saat dibuka di `/website/`. Cara A yang benar untuk situs.

---

## Yang harus terlihat setelah Cara A

- Beranda: hero foto kelas + panel "Sekolah dalam angka" di atasnya.
- Ponsel: tombol burger membuka 6 tautan + tombol *Daftar Sekarang*.
- `/toddler.html`, `/tpq.html`, `/kindergarten.html`, `/biaya.html` seragam temanya.
- `/daftar-online.html`: formulir dua kolom; *Kirim pendaftaran* menolak isian kosong.
- `/brosur.html`, `/kalender.html`, `/formulir.html` terbuka jauh lebih cepat
  (dulu 615/309/244 KB → sekarang 24/14/24 KB).
- `/demo-sims.html`: demo SIMS v1.8.0.

## Bila ada yang tidak muncul

| Gejala | Sebab | Tindakan |
|---|---|---|
| Halaman polos tanpa gaya | folder `assets/` tidak terunggah | ulangi langkah 3, cek `assets/situs.css` ada di repo |
| Foto hero kosong | `assets/img/` tidak ikut | unggah folder `assets/img` |
| Beranda masih README lama | `index.html` belum ada di akar | pastikan `index.html` terunggah di root, bukan di dalam `website/` |
| 404 saat klik menu | halaman belum terunggah | unggah ulang seluruh isi zip |
| SIMS masih menulis v1.7.4 | folder `sims/` belum diperbarui | unggah `sims/server.py` + `sims/static/index.html` dari zip delta |

## Berkas pendukung

- `dokumen/AUDIT_UIUX_SITUS_v1.8.0.md` — analisis + angka sebelum/sesudah
- `UIUX_Situs_Sebelum_Sesudah.html` — bukti visual berdampingan
- `bukti_uiux/` — tangkapan layar resolusi penuh
