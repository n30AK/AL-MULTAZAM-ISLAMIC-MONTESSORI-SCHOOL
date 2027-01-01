# GO-LIVE KOMERSIAL — VPS + domain sekolah

Panduan ini adalah jalur terpendek dari repo menjadi **situs dan SIMS yang hidup di internet**.
Semua perintah dijalankan **di server** (bukan di komputer Anda), kecuali bagian 1.

> **Batas peran.** Yang tidak bisa dilakukan otomatis: membeli domain, membuat akun VPS, memverifikasi
> kepemilikan domain, menyetujui syarat payment gateway, dan mendaftar WhatsApp Business API.
> Itu semua butuh akun dan pembayaran atas nama sekolah. Sisanya sudah disiapkan di folder ini.

---

## 0. Yang perlu disiapkan (belanja dulu, 1 hari)

| Kebutuhan | Rekomendasi | Perkiraan biaya |
|---|---|---|
| Domain | `almultazammontessori.sch.id` (atau `.com`) | Rp150–250 rb/tahun |
| VPS | 2 vCPU / 2 GB RAM / 40 GB SSD, Ubuntu 24.04 LTS, region Singapura | Rp80–150 rb/bulan |
| Cadangan | Supabase free tier (sudah aktif) atau VPS terpisah | Rp0 |
| WhatsApp | mulai dengan `wa.me` (manual), naik ke Fonnte/Wablas bila perlu | Rp0–150 rb/bulan |
| Payment gateway | Midtrans (butuh NIB/akta yayasan) atau Xendit | biaya per transaksi |

---

## 1. DNS — di panel tempat Anda membeli domain

| Tipe | Nama | Nilai | TTL |
|---|---|---|---|
| A | `@` | `IP_VPS` | 300 |
| A | `www` | `IP_VPS` | 300 |
| A | `sims` | `IP_VPS` | 300 |
| CNAME | `_dmarc` | `v=DMARC1; p=none; rua=mailto:almultazammojokerto@gmail.com` (bila memakai surel) | 3600 |

Cek dari komputer Anda: `dig +short almultazammontessori.sch.id` → harus keluar IP VPS (butuh 5–30 menit).

---

## 2. Menyiapkan server (sekali saja)

```bash
ssh root@IP_VPS

# --- pengguna aplikasi (bukan root)
adduser --disabled-password --gecos "" sims
usermod -aG sudo sims

# --- paket dasar
apt update && apt -y upgrade
apt -y install python3 python3-venv nginx certbot python3-certbot-nginx \
              git ufw fail2ban rsync curl unzip

# --- firewall: hanya 22, 80, 443
ufw allow OpenSSH && ufw allow 'Nginx Full' && ufw --force enable

# --- fail2ban untuk SSH
systemctl enable --now fail2ban

# --- folder situs
mkdir -p /var/www/almultazam /var/www/certbot /opt/sims /var/lib/sims /var/backups/sims
chown -R sims:sims /opt/sims /var/lib/sims /var/backups/sims
chown -R www-data:www-data /var/www/almultazam
```

---

## 3. Situs statis (5 menit)

Dari komputer Anda, unggah isi folder `website/`:

```bash
rsync -avz --delete website/ sims@IP_VPS:/var/www/almultazam/
```

Di server:

```bash
sudo cp /opt/sims/deploy/nginx-situs.conf /etc/nginx/sites-available/almultazam
sudo ln -sf /etc/nginx/sites-available/almultazam /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d almultazammontessori.sch.id -d www.almultazammontessori.sch.id
```

> Bila memakai domain lain: `sed -i 's/almultazammontessori\.sch\.id/DOMAIN-ANDA/g'` pada berkas
> konfigurasi, sitemap.xml, dan tautan kanonik halaman.

Uji: buka `https://almultazammontessori.sch.id` — harus tanpa peringatan sertifikat.
Lalu daftarkan ke Google Search Console (Domain property) dan kirim `sitemap.xml`.

---

## 4. SIMS (15 menit)

```bash
sudo -u sims git clone https://github.com/n30AK/AL-MULTAZAM-ISLAMIC-MONTESSORI-SCHOOL.git /opt/sims-repo
rsync -a --exclude '.git' /opt/sims-repo/sims/ /opt/sims/
cd /opt/sims

# --- konfigurasi rahasia (TIDAK ikut repo)
cp .env.example .env
chmod 600 .env
nano .env      # isi DATABASE_URL, SUPABASE_SERVICE_ROLE_KEY, WA_DRIVER, PG_DRIVER
```

Isi minimal untuk produksi:

```
SIMS_PORT=8090
DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres

> **Basis data Supabase:** setelah kredensial diisi, muat skema + data mengikuti urutan di
> `sims/db/README.md`. Untuk perpustakaan dokumen jalankan `09_dokumen_kurikulum.sql` lalu
> `10_dokumen_rincian.sql` (keduanya idempoten) → 17 dokumen + 261 bagian rincian isi.
SUPABASE_SERVICE_ROLE_KEY=<service_role key — rahasia, hanya di server>
WA_DRIVER=manual
PG_DRIVER=manual
```

Lalu:

```bash
sudo python3 deploy/preflight.py          # harus 0 FAIL sebelum lanjut
sudo cp deploy/sims.service /etc/systemd/system/sims.service
sudo systemctl daemon-reload && sudo systemctl enable --now sims
sudo systemctl status sims --no-pager | head -12

sudo cp deploy/nginx-sims.conf /etc/nginx/sites-available/sims
sudo ln -sf /etc/nginx/sites-available/sims /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d sims.almultazammontessori.sch.id
```

**Ganti kata sandi semua akun** sebelum dibuka ke ustadzah/wali:

```
admin, kepsek, bendahara, akademik, ustadzah, hrd, inventaris, orangtua
(lihat docs/ untuk daftar peran; bawaan demo jangan dipakai di produksi)
```

---

## 5. Operasional otomatis

```bash
sudo cp deploy/logrotate-sims.conf /etc/logrotate.d/sims
sudo crontab -e     # tempel isi deploy/backup_cron.txt
sudo /opt/sims/deploy/healthcheck.sh
```

- **Cadangan**: `deploy/backup.sh` → `/var/backups/sims/*.gz`, harian 01.30.
- **Monitoring**: `healthcheck.sh` tiap 15 menit, keluar kode 1 bila ada masalah
  (sambungkan ke Uptime Kuma / healthchecks.io / surel bila ingin notifikasi).
- **Uji restore** (wajib, sekali per 3 bulan): lihat bagian 7.

---

## 6. Membuka pembayaran daring (opsional, 2–7 hari proses)

1. Daftar Midtrans/Xendit atas nama **YPI Al-Multazam** (butuh akta yayasan, NIB, rekening).
2. Ambil **Server Key** + **Client Key** (Midtrans) atau **API Key** (Xendit).
3. Isi `.env`:
   ```
   PG_DRIVER=midtrans
   PG_SERVER_KEY=...
   PG_CLIENT_KEY=...
   PG_IS_PRODUCTION=1
   ```
4. Daftarkan URL notifikasi di dashboard gateway: `https://sims.almultazammontessori.sch.id/api/payment/callback`
5. `sudo systemctl restart sims` lalu **uji 1 transaksi Rp1.000** dan pastikan kuitansi terbit otomatis.
6. Setelah yakin, aktifkan mode produksi (`PG_IS_PRODUCTION=1`) dan umumkan ke wali.

Tanpa langkah ini, SIMS tetap bisa menerima pembayaran **transfer manual + konfirmasi kuitansi**
(mode bawaan), jadi go-live tidak perlu menunggu gateway.

## 7. Uji restore (jangan dilewat)

```bash
# 1. ambil cadangan terbaru
ls -t /var/backups/sims/*.gz | head -1
# 2. uji di salinan, jangan di server hidup
mkdir -p /tmp/restore && cp $(ls -t /var/backups/sims/*.gz | head -1) /tmp/restore/
gunzip -c /tmp/restore/*.gz > /tmp/restore/sims.db
sqlite3 /tmp/restore/sims.db "select count(*) from students;"    # harus sama dengan produksi
# 3. bila memakai Supabase: cadangan diuji dengan create table dari dump di proyek percobaan
rm -rf /tmp/restore
```

---

## 8. Daftar periksa go-live (centang semua)

- [ ] `dig` domain mengarah ke VPS, HTTPS tanpa peringatan (`curl -I https://…` → 200)
- [ ] `deploy/preflight.py` → **0 FAIL**
- [ ] `deploy/healthcheck.sh` → SEMUA BAIK
- [ ] Kata sandi demo sudah diganti; `ustadzah` sudah ganti sandi awal
- [ ] RLS Supabase aktif, `service_role` hanya ada di `.env` server (mode 600)
- [ ] Cadangan harian jalan (cek 2 hari berturut-turut)
- [ ] Uji restore berhasil
- [ ] Sitemap dikirim ke Google Search Console; 6 halaman terindeks dalam 2 pekan
- [ ] Google Bisnisku diperbarui (alamat, jam, foto, tombol WhatsApp)
- [ ] Formulir PPDB daring diuji dari ponsel (kirim 1 pendaftaran percobaan, lalu hapus)
- [ ] Nomor WhatsApp yang dipakai benar dan dipegang admin
- [ ] Kalender akademik & biaya 2027/2028 sudah disahkan Pengurus YPI
- [ ] Kebijakan Privasi & Syarat Ketentuan tertaut di footer situs

---

## 9. Rollback bila ada masalah

```bash
sudo systemctl stop sims                       # hentikan aplikasi
sudo systemctl status nginx                    # situs statis tetap hidup
# surgically: kembalikan versi sebelumnya
cd /opt/sims && git log --oneline -5           # pilih commit stabil
sudo git checkout <commit> && sudo systemctl start sims
# atau pulihkan basis data
gunzip -c /var/backups/sims/sims-YYYYMMDD-HHMM.db.gz > /opt/sims/sims.db
```

Situs statis tidak bergantung pada SIMS: bila aplikasi bermasalah, situs dan pendaftaran via WhatsApp
tetap berjalan.

---

## 10. Perawatan rutin

| Kapan | Kegiatan |
|---|---|
| Harian (otomatis) | cadangan 01.30, healthcheck tiap 15 menit |
| Mingguan | `apt upgrade`, cek `df -h`, baca `/var/log/nginx/sims.error.log` |
| Bulanan | uji restore, tinjau akun pengguna SIMS, tinjau log akses mencurigakan |
| Per semester | `certbot renew --dry-run`, perbarui biaya & kalender, arsipkan rapor |
| Tahunan | perpanjang domain, tinjau Kebijakan Privasi, audit hak akses per peran |
