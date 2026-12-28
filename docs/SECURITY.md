# Keamanan SIMS Al-Multazam

## Yang sudah diterapkan
| Lapisan | Kendali |
|---|---|
| Kata sandi | PBKDF2-HMAC-SHA256, 120.000 iterasi, garam 16 byte per pengguna |
| Sesi | token 32 byte, tersimpan server, kedaluwarsa 12 jam, diputus saat ganti sandi |
| 2FA | TOTP SHA-1/30 detik, jendela ±1, 6 kode pemulihan sekali pakai |
| Pembatas login | 5 percobaan per akun dan 20 per IP dalam 10 menit |
| Otorisasi | diperiksa di setiap endpoint, bukan hanya di antarmuka |
| Tautan bayar | HMAC-SHA256 nomor tagihan; nama murid disamarkan; tanpa data murid lain |
| Webhook | sha512 (Midtrans) / header token (Xendit), selain itu 401 |
| Unggahan | nama acak, maks 3 MB, hanya jpg/png/pdf, `X-Robots-Tag: noindex` |
| Audit | login, CRUD, impor, ekspor, verifikasi, reset sandi, pengiriman WA |
| Basis data | `PRAGMA foreign_keys = ON`, tidak diekspos ke jaringan |

## Kewajiban pengelola
1. **Segera ganti** kata sandi bawaan `Almultazam2027!` pada semua akun nyata.
2. Aktifkan 2FA untuk `admin`, `kepsek`, dan `bendahara`.
3. Simpan `.env` di server dengan izin `600`, jangan pernah commit.
4. Jalankan HTTPS; jangan membuka port 8090 langsung ke internet tanpa Nginx.
5. Uji pemulihan: unduh cadangan, buka di komputer lain, pastikan datanya terbaca.
6. Periksa **Audit Log** minimal sebulan sekali.

## Pelaporan
Temuan keamanan disampaikan ke pengurus yayasan, bukan lewat saluran publik.

## Batasan yang perlu dipahami
- SIMS tidak menangani uang: pembayaran tetap lewat rekening/gateway sekolah.
- Kunci API yang diisi lewat antarmuka tersimpan di tabel `settings`. Untuk produksi,
  gunakan variabel lingkungan agar kunci tidak ikut tercadang di basis data.
