#!/usr/bin/env python3
"""
Menyiapkan folder `halaman_pages/` yang siap diunggah ke GitHub Pages,
lalu membungkusnya menjadi satu zip untuk tombol "Add file → Upload files".

    python3 tools/siapkan_pages.py

Isi folder hasil:
  - seluruh halaman situs dari /home/user/website (HTML, assets, ikon, sitemap, .htaccess)
  - berkas khusus Pages: demo-sims.html, README.md, contoh-cetak-laporan.pdf
"""
import os
import shutil
import subprocess

SUMBER = '/home/user/website'
TUJUAN = '/home/user/halaman_pages'
KHUSUS = ['demo-sims.html', 'README.md', 'contoh-cetak-laporan.pdf']
ZIP = '/home/user/unggah_pages_v1.8.0.zip'


def bersihkan():
    os.makedirs(TUJUAN, exist_ok=True)
    for nama in os.listdir(TUJUAN):
        if nama in KHUSUS:
            continue
        path = os.path.join(TUJUAN, nama)
        shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)


def salin():
    n = 0
    for nama in sorted(os.listdir(SUMBER)):
        src = os.path.join(SUMBER, nama)
        dst = os.path.join(TUJUAN, nama)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
            n += sum(len(f) for _, _, f in os.walk(dst))
        else:
            shutil.copy2(src, dst)
            n += 1
    return n


def ukur():
    total = 0
    for akar, _, files in os.walk(TUJUAN):
        for f in files:
            total += os.path.getsize(os.path.join(akar, f))
    return total / 1024 / 1024


if __name__ == '__main__':
    bersihkan()
    jml = salin()
    print(f'halaman_pages disiapkan: {jml} berkas, {ukur():.1f} MB')
    if os.path.exists(ZIP):
        os.remove(ZIP)
    subprocess.run(['zip', '-qr', ZIP, '.'], cwd=TUJUAN, check=True)
    print(f'zip: {ZIP} ({os.path.getsize(ZIP)/1024/1024:.1f} MB)')
