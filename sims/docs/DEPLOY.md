# Panduan Menempatkan SIMS di Server

Tiga jalur yang tersedia. Pilih satu.

## A. Komputer sekolah (paling sederhana)
```bash
cd sims
python3 server.py 8090
```
Buka `http://localhost:8090`. Cocok untuk uji coba dan pelatihan pegawai.
Data berada di `sims/sims.db` — salin berkas itu sebagai pencadangan.

## B. VPS dengan systemd + Nginx (rekomendasi produksi)

**1. Siapkan server** (Ubuntu 22.04/24.04, RAM 1 GB cukup)
```bash
sudo apt update && sudo apt install -y python3 nginx certbot python3-certbot-nginx rsync
sudo adduser --system --group --home /opt/sims sims
```

**2. Salin kode**
```bash
sudo -u sims git clone <URL-REPO-ANDA> /opt/sims
cd /opt/sims && sudo -u sims cp .env.example .env
```

**3. Jalankan skrip deploy**
```bash
sudo ./deploy/deploy.sh
```
Skrip ini menyalin berkas, membuat basis data bila belum ada, memasang unit systemd,
dan memeriksa endpoint `/api/health`.

**4. Pasang domain dan HTTPS**
```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/sims
sudo ln -s /etc/nginx/sites-available/sims /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d sims.almultazam.sch.id
```
Arahkan DNS tipe A `sims.almultazam.sch.id` ke IP VPS lebih dulu.

**5. Pencadangan harian**
```bash
sudo crontab -e
15 1 * * * /opt/sims/deploy/backup.sh >> /var/log/sims-backup.log 2>&1
```

**6. Pembaruan**
```bash
cd /opt/sims && sudo -u sims git pull && sudo systemctl restart sims
```

## C. Docker
```bash
cp .env.example .env        # isi kredensial bila sudah ada
docker compose up -d --build
docker compose logs -f
```
Data tersimpan pada volume `sims-data`; unggahan pada `sims-uploads`.

## Setelah aplikasi hidup
1. Masuk sebagai `admin` lalu **ganti kata sandi** (tombol *Sandi*).
2. Buka **Pengaturan → Verifikasi Dua Langkah**, aktifkan untuk akun admin dan bendahara.
3. Isi **Pengaturan → Rekening Penerimaan** agar halaman bayar publik benar.
4. Buat akun untuk setiap pegawai di **Master Data → Akun Pengguna**, lalu minta mereka
   mengganti sandi saat pertama masuk.
5. Jalankan **Sistem & Backup → Jalankan semua sekarang** untuk memastikan penjadwal bekerja.

## Yang TIDAK dapat dilakukan dari dalam aplikasi
- Pembelian domain dan pengaturan DNS (dilakukan di registrar).
- Penerbitan sertifikat HTTPS (dijalankan `certbot` di server, lihat langkah B4).
- Pendaftaran akun WhatsApp Business API atau payment gateway (dilakukan di penyedia).
- Pembukaan port dan firewall di panel VPS.

## Pemantauan
```bash
systemctl status sims              # status layanan
journalctl -u sims -f              # log langsung
curl -s localhost:8090/api/health  # kesehatan
python3 jobs.py backup             # cadangan manual
python3 jobs.py dokumen_review     # pengingat tinjauan dokumen (WA antrean)
python3 jobs.py dokumen_sosialisasi # permintaan bukti baca dokumen (WA antrean)
sqlite3 sims/sims.db "SELECT name,status,detail FROM job_runs ORDER BY id DESC LIMIT 5"
```
