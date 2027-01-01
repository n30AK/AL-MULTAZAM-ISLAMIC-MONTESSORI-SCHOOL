#!/usr/bin/env python3
"""
Lapisan perbaikan untuk halaman yang belum dibangun ulang:
blog, artikel-1..3, halaman legal, dan 404.

Yang dikerjakan (tanpa mengubah tata letak):
  1. favicon 88 KB base64 di dalam HTML  -> berkas /favicon-32.png (halaman jadi jauh lebih ringan)
  2. lambang 33 KB base64 di <img> logo  -> /assets/logo-al-multazam.svg
  3. tautan "Lompat ke isi" + stylesheet poles.css (fokus, target sentuh, kurangi gerak)
  4. atribut alt pada lambang dekoratif

    python3 tools/poles_halaman_lain.py
"""
import os
import re

OUT = '/home/user/website'
HAL = ['blog.html', 'artikel-1.html', 'artikel-2.html', 'artikel-3.html',
       'kebijakan-privasi.html', 'syarat-ketentuan.html', '404.html',
       'kalender.html', 'formulir.html', 'brosur.html']


def poles(nama):
    path = os.path.join(OUT, nama)
    s = open(path, encoding='utf-8').read()
    awal = len(s.encode())

    # 1) favicon base64 -> berkas
    s = re.sub(r'<link rel="icon" href="data:image/png;base64,[A-Za-z0-9+/=]+">',
               '<link rel="icon" href="/favicon.ico" sizes="any">\n'
               '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">', s, count=1)

    # 2) lambang base64 di <img> -> SVG
    s = re.sub(r'(<img[^>]*?src=")data:image/png;base64,[A-Za-z0-9+/=]+(")',
               r'\1/assets/logo-al-multazam.svg\2', s)
    s = s.replace('<img src="/assets/logo-al-multazam.svg" alt="" class="logo-img">',
                  '<img src="/assets/logo-al-multazam.svg" alt="" class="logo-img" width="44" height="44">')

    # 3) lapisan perbaikan + skip link
    if '/assets/poles.css' not in s:
        if '</head>' in s:
            s = s.replace('</head>', '<link rel="stylesheet" href="/assets/poles.css">\n</head>', 1)
        if '<body' in s and 'skip-link' not in s:
            s = re.sub(r'(<body[^>]*>)',
                       r'\1\n<a class="skip-link" href="#isi">Lompat ke isi utama</a>', s, count=1)

    # 4) pastikan ada sasaran #isi (main atau elemen pertama setelah header)
    if 'id="isi"' not in s:
        if '<main' in s:
            s = re.sub(r'<main(?![^>]*id=)', '<main id="isi"', s, count=1)
        elif '</header>' in s:
            s = s.replace('</header>', '</header>\n<span id="isi" tabindex="-1"></span>', 1)
        else:
            s = re.sub(r'(<body[^>]*>)', r'\1\n<span id="isi" tabindex="-1"></span>', s, count=1)

    open(path, 'w', encoding='utf-8').write(s)
    akhir = len(s.encode())
    print(f'  {nama:<26}{awal/1024:7.0f} KB -> {akhir/1024:6.0f} KB')


if __name__ == '__main__':
    print('merapikan halaman lain:')
    for h in HAL:
        poles(h)
