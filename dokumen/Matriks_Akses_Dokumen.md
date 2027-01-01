# Matriks Akses Dokumen — SIMS Al-Multazam

Dokumen kurikulum, pendirian, legal, dan komersial **tidak dibagikan lewat folder Drive bersama**.
Semuanya terdaftar di SIMS → modul **Dokumen & Kurikulum**, sehingga:

- hanya peran yang berkepentingan melihat dokumen tertentu;
- setiap pembacaan bisa dicatat (tanda terima/bukti sosialisasi);
- versi dan tanggal tinjau ulang terkendali;
- tidak ada berkas yang "hilang di grup WhatsApp".

---

## 1. Peta akses

Kolom = peran SIMS. Tanda ✓ = boleh melihat. Hanya **Kepala Sekolah, Admin Akademik, dan
Super Admin** yang boleh mengubah data dokumen (versi, status, tanggal tinjau).

| Kode | Dokumen | Kepsek | Akademik | Ustadzah | Bendahara | HRD | Inventaris | Ortu |
|---|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| K1 | KOSP — Kurikulum Operasional | ✓ | ✓ | ✓ | | | | |
| K2 | ATP 32 Pekan TK A & TK B | ✓ | ✓ | ✓ | | | | |
| K3 | RPPH 32 Pekan | | ✓ | ✓ | | | | |
| K4 | Modul Toddler, TPQ, Kindergarten | | ✓ | ✓ | | | | |
| K5 | Buku Panduan Ustadzah | | ✓ | ✓ | | | | |
| K6 | Formulir Cetak (5 formulir) | ✓ | ✓ | ✓ | | | | |
| K7 | Inventaris Aparatus & Anggaran | ✓ | | | | | ✓ | |
| K8 | Poster Kalender Akademik | ✓ | ✓ | ✓ | | | | |
| K9 | Silabus Ekstrakurikuler | ✓ | ✓ | | | | | |
| K10 | Panduan 17 Fieldtrip | ✓ | ✓ | | | | | |
| K11 | Panduan Anak Berkebutuhan Khusus | ✓ | ✓ | ✓ | | | | |
| K12 | Modul Pelatihan Montessori 12 Pertemuan | ✓ | | | | ✓ | | |
| K13 | Template Laporan Keuangan | ✓ | | | ✓ | | | |
| K14 | Rencana Bisnis 5 Tahun | ✓ | | | | | | |
| P1 | Kebijakan Privasi | ✓ | ✓ | | | | | |
| P2 | Syarat dan Ketentuan | ✓ | ✓ | | ✓ | | | |
| P3 | Daftar Biaya & Simulasi 2027/2028 | ✓ | | | ✓ | | | |

Catatan: kolom "Ortu" kosong bukan karena kelalaian — dokumen internal tidak dibuka ke portal
wali. Yang dibagikan ke wali cukup: kalender akademik (K8, versi poster di situs), biaya (P3
dalam bentuk halaman `biaya.html`), serta Kebijakan Privasi (P1 versi web).

## 2. Cara mengelola

| Kebutuhan | Langkah di SIMS |
|---|---|
| Menambah dokumen baru | Dokumen & Kurikulum → **+ Tambah** → isi kode, judul, kategori, audiens, penanggung jawab, lokasi berkas |
| Mengganti versi (mis. KOSP revisi) | Buka dokumen → ubah `versi` (1.0 → 1.1) dan `tanggal tinjau` → simpan |
| Menarik dokumen lama | Ubah `status` menjadi **arsip** (tetap tersimpan, tidak dipakai lagi) |
| Mencatat sosialisasi | Setelah rapat/ pelatihan, isi **Catatan Dokumen Dibaca**: dokumen, pengguna, tanggal, catatan |
| Melihat siapa yang sudah membaca | Kolom **Sudah Dibaca** pada daftar dokumen |
| Mengekspor daftar | Tombol **Ekspor CSV** (untuk lampiran laporan akreditasi) |

## 3. Ritme tinjau ulang yang disarankan

| Dokumen | Siklus | Penanggung jawab |
|---|---|---|
| K1 KOSP, K2 ATP, K3 RPPH, K4 Modul | setiap awal tahun ajaran | Admin Akademik |
| K5 Buku Panduan Ustadzah, K12 Pelatihan | setiap semester | Kepala Sekolah |
| K7 Inventaris, K9 Silabus, K10 Fieldtrip | setiap tahun | Kepala Sekolah / Inventaris |
| K11 Panduan ABK | setiap tahun + saat ada murid baru berkebutuhan khusus | Kepala Sekolah |
| K13, K14, P3 (keuangan & bisnis) | setiap tahun anggaran | Bendahara |
| P1, P2 (legal) | setiap tahun, atau bila regulasi berubah | Kepala Sekolah |

## 4. Yang perlu diputuskan Yayasan (bukan teknis)

1. **Pengesahan** KOSP, biaya 2027/2028 (P3), dan rencana bisnis (K14) sebelum dipublikasikan.
2. **Penunjukan pemilik dokumen** bila berbeda dari tabel di atas.
3. **Kebijakan retensi**: berapa lama versi arsip disimpan (saran: 5 tahun).

## 5. Akses teknis

Modul ini memakai login SIMS yang sama — **tidak ada aplikasi/dashboard kedua**. Peran dan hak
akses diatur di `resources.py` (`ROLE_MODULES` + `roles`/`write_roles` per sumber daya), dan
tabelnya dilindungi RLS di Supabase (aktif di semua tabel, tanpa policy → hanya service role
backend yang dapat membaca/menulis).

---

## Melihat dokumen tanpa login SIMS

Untuk rapat yayasan, akreditasi, atau pengawasan, gunakan
**`dokumen/Dashboard_Dokumen_Kurikulum.html`** — buka dengan peramban (Chrome/Edge/Firefox), lalu:

1. **Klik kartu dokumen** (mis. K1) → terbuka **dasbor khusus dokumen itu**: ringkasan, isi per bab,
   tabel/lembar kerja asli, angka kunci, dan dokumen terkait. Tombol *Cetak / PDF* mencetak dasbor.
   Ingin berbagi satu dokumen saja? Pakai berkas terpisah `dokumen/dasbor/K1.html` … `P3.html`.
2. Pilih peran di menu **Semua peran** untuk melihat dokumen yang menjadi hak peran itu.
3. Ketik kata kunci (mis. "tahfidz", "BAB IV", "tunggakan") untuk mencari sampai ke judul bab.
4. Di dalam dasbor, daftar isi di sisi kiri melompat ke bab tertentu.
5. Tekan **Ctrl+P** untuk mencetak/menyimpan PDF sebagai bukti fisik.

Berkas ini memuat ringkasan isi dokumen (judul bab, potongan teks, tabel, nama lembar, jumlah rumus),
bukan salinan penuh dokumen — salinan penuh tetap di berkas aslinya agar tidak ada versi ganda yang beredar.

Di dalam SIMS, dasbor yang sama tersedia dengan menambahkan data internal: **siapa sudah membaca dan
siapa belum**, riwayat baca, dan pemilik dokumen. Buka lewat menu *Dokumen & Kurikulum → Dokumen*, klik
kode dokumennya (alamat `#dok/K1`).
