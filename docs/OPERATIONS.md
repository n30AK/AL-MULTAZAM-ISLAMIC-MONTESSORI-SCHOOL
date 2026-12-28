# Operasional Harian

## Rutin
| Waktu | Kegiatan | Menu |
|---|---|---|
| Pagi | Cek kehadiran kelas, catat izin/sakit | Akademik → Kehadiran Murid |
| Pagi | Catat pembayaran SPP yang masuk | Keuangan → Penerimaan Pembayaran |
| Pagi | Verifikasi konfirmasi bayar daring | Keuangan → Konfirmasi Bayar Online |
| Siang | Input setoran hafalan | Akademik → Setoran Tahfidz & Tahsin |
| Sore | Periksa antrean WhatsApp | CMS → Antrean WhatsApp |
| Mingguan | Rekap kantin & stok menipis | Kantin → Ringkasan Kantin |
| Bulanan | Jalankan payroll | HRD → Payroll → "Jalankan periode" |
| Bulanan | Pantau umur piutang | Dashboard → Umur Piutang |
| Akhir semester | Impor nilai, susun narasi, cetak rapor | Akademik → Rapor Kelas |

## Pencadangan
- Otomatis setiap hari oleh penjadwal (folder `backups/`, rotasi 14 berkas).
- Manual: **Sistem & Backup → Unduh basis data** atau `make backup`.
- Simpan salinan di luar server minimal sebulan sekali.

## Bila terjadi masalah
| Gejala | Pemeriksaan |
|---|---|
| Halaman putih | `journalctl -u sims -n 50`; pastikan `sims.db` ada |
| Login ditolak 429 | Tunggu 10 menit, atau hapus baris pada tabel percobaan di memori dengan restart layanan |
| WhatsApp tidak terkirim | Pengaturan → Integrasi; cek driver dan token; lihat kolom galat di Antrean |
| Data hilang setelah deploy | Pastikan `sims.db` tidak tertimpa; pulihkan dari `backups/` |
| Angka laporan terasa salah | Keuangan → Laporan → Neraca Saldo; debit harus sama dengan kredit |

## Pemulihan dari cadangan
```bash
sudo systemctl stop sims
cp /var/backups/sims/sims-YYYYMMDD-HHMM.db /opt/sims/sims/sims.db
sudo chown sims:sims /opt/sims/sims/sims.db
sudo systemctl start sims
```
