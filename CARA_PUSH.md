# Cara mengunggah repo ini ke GitHub

Repo sudah **siap dorong**: riwayat lengkap + tag `v1.3.0`/`v1.3.1`, `.gitignore` benar, tanpa
berkas rahasia (`sims.db`, `.env`, unggahan tidak ikut).

Repo tujuan: `https://github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL`
(status saat ini: **kosong**, belum ada satu commit pun).

---

## Pilihan 1 — personal access token (paling cepat, 1 menit)

1. GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens**
   → *Generate new token*.
2. **Repository access:** *Only select repositories* → pilih
   `AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL`.
3. **Permissions → Repository permissions → Contents: Read and write**.
   (Tambahkan *Workflows: Read and write* bila ingin GitHub Actions ikut berjalan.)
4. Salin token, lalu jalankan di folder repo:

```bash
cd repo_almultazam
git remote set-url origin https://<TOKEN>@github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL.git
git push -u origin main
git push origin v1.3.0 v1.3.1
# setelah berhasil, hapus token dari remote:
git remote set-url origin https://github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL.git
```

Cara yang lebih aman (token tidak tersimpan di `.git/config`):
`git -c credential.helper= push https://<TOKEN>@github.com/... main`

## Pilihan 2 — GitHub CLI

```bash
gh auth login                     # ikuti instruksi di peramban
cd repo_almultazam
gh repo set-default n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL
git push -u origin main --tags
```

## Pilihan 3 — dari berkas bundle (tanpa perlu folder ini)

`AL-Multazam_Repo_v1.3.1.bundle` memuat seluruh riwayat commit.

```bash
git clone AL-Multazam_Repo_v1.3.1.bundle al-multazam
cd al-multazam
git remote add origin https://github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL.git
git push -u origin main --tags
```

## Pilihan 4 — unggah lewat peramban (tanpa terminal)

1. Buka `AL-Multazam_Repo_v1.3.1.zip`, ekstrak.
2. Di halaman repo GitHub → **Add file → Upload files**, seret seluruh isi folder.
3. Commit. (Riwayat commit tidak ikut; isi berkas tetap lengkap.)

---

## Setelah berhasil

- **Settings → Actions → General → Workflow permissions**: pilih *Read and write*
  agar CI `sims/.github/workflows/ci.yml` dapat berjalan.
- Tambahkan deskripsi repo: *SIMS + situs + dokumen TK Al-Multazam Islamic Montessori
  School, Mojoanyar, Mojokerto*.
- Jangan menaruh `.env` atau kunci Supabase (`service_role`) di repo mana pun.

## Kalau ingin saya yang mendorong

Kirimkan token fine-grained (Contents: Read and write) — cukup untuk sekali pakai
lalu cabut kembali di GitHub. Tanpa token, saya tidak punya cara mengautentikasi ke
GitHub: tidak ada kredensial tersimpan di lingkungan kerja ini (terbukti:
`git push` → `could not read Username for 'https://github.com'`).
