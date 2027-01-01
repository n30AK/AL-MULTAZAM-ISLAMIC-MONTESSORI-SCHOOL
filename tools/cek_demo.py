#!/usr/bin/env python3
"""
Periksa hasil ekspor demo satu berkas (`python3 export_static.py`).

Memastikan berkas demo benar-benar memuat fitur rilis terakhir — bukan hanya
halaman yang tampak kosong karena endpoint belum ada di lapisan tiruan (shim).

    python3 tools/cek_demo.py [berkas.html]
"""
import os
import sys

BERKAS = sys.argv[1] if len(sys.argv) > 1 else '/home/user/SIMS_AlMultazam_Demo.html'

WAJIB_RUTE = [
    ("akuntansi: jurnal umum", "k === 'journals'"),
    ("akuntansi: rincian jurnal", "k === 'journal'"),
    ("CMS website", "path === 'situs/pengaturan'"),
    ("pengumuman tersegmentasi", "path === 'announcements/sebaran'"),
    ("pemeriksa dokumen", "path === 'dokumen/kesehatan'"),
    ("sosialisasi dokumen", "path === 'dokumen/sosialisasi'"),
    ("pengingat tinjauan", "path === 'dokumen/pengingat'"),
    ("riwayat tinjauan", "path === 'dokumen/tinjauan'"),
    ("rincian dokumen", "D.dok_detail"),
    ("konsistensi biaya", "k === 'biaya'"),
    ("kesehatan server", "path === 'health'"),
    ("katalog laporan", "path === 'laporan/daftar'"),
    ("isi laporan", "path.startsWith('laporan/')"),
    ("mesin cetak laporan", "function cetakLaporan"),
    ("pusat laporan", "function renderLaporanIndex"),
    ("tombol Cetak/PDF", "id=\"lapCetak\""),
    ("ekspor CSV laporan", "function eksporLaporanCsv"),
]

WAJIB_DATA = ['"dok_kesehatan"', '"dok_sosialisasi"', '"journal"', '"situs"', '"sebaran"',
              '"laporan"', '"laporan_daftar"']


def main():
    if not os.path.exists(BERKAS):
        print('GAGAL: berkas demo belum ada — jalankan python3 export_static.py')
        return 1
    isi = open(BERKAS, encoding='utf-8').read()
    ok = gagal = 0
    ukuran = os.path.getsize(BERKAS) / 1024 / 1024
    print(f'berkas : {BERKAS}  ({ukuran:.2f} MB)')

    print('\n== rute tiruan (shim) ==')
    for nama, penanda in WAJIB_RUTE:
        if penanda in isi:
            ok += 1
            print('  OK  ', nama)
        else:
            gagal += 1
            print('  GAGAL', nama, '— penanda tidak ditemukan:', penanda)

    print('\n== data yang dibekukan ==')
    for kunci in WAJIB_DATA:
        if kunci in isi:
            ok += 1
            print('  OK  ', kunci)
        else:
            gagal += 1
            print('  GAGAL', kunci)

    print('\n== pemeriksa dokumen pada demo ==')
    if '"temuan":0' in isi.replace(' ', ''):
        ok += 1
        print('  OK   demo menampilkan 0 temuan dokumen')
    else:
        gagal += 1
        print('  GAGAL demo masih memuat temuan dokumen (>0)')

    print('\n== katalog laporan pada demo ==')
    import json, re as _re
    m = _re.search(r'window\.__DEMO__\s*=\s*(\{.*?\});?\s*</script>', isi, _re.S)
    kode_wajib = ['laba-rugi', 'neraca-saldo', 'umur-piutang', 'tagihan', 'payroll',
                  'kehadiran-kelas', 'tahfidz', 'stok', 'aset', 'kantin',
                  'perpustakaan', 'cuti', 'sosialisasi-dokumen']
    if not m:
        gagal += 1
        print('  GAGAL data demo (window.__DEMO__) tidak terbaca')
    else:
        D = json.loads(m.group(1))
        lap = D.get('laporan') or {}
        daftar = D.get('laporan_daftar') or []
        if len(daftar) >= 20:
            ok += 1
            print(f'  OK   katalog {len(daftar)} laporan')
        else:
            gagal += 1
            print(f'  GAGAL katalog hanya {len(daftar)} laporan')
        kurang = [k for k in kode_wajib if not (lap.get(k) or {}).get('baris')]
        if not kurang:
            ok += 1
            print(f'  OK   {len(kode_wajib)} laporan kunci punya baris data')
        else:
            gagal += 1
            print('  GAGAL laporan tanpa baris:', kurang)
        kosong = [k for k, v in lap.items() if v.get('error')]
        if not kosong:
            ok += 1
            print(f'  OK   {len(lap)} laporan tersusun tanpa galat')
        else:
            gagal += 1
            print('  GAGAL laporan galat:', kosong)

    print('\n== versi & larangan ==')
    if 'SIMS v1.7' in isi:
        ok += 1
        print('  OK   label versi v1.7')
    else:
        gagal += 1
        print('  GAGAL label versi belum v1.7')
    import re
    luar = [m.group(0) for m in re.finditer(
        r'(?:src|href)\s*=\s*["\']https?://[^"\']+'
        r'|@import\s+url\([^)]*https?://'
        r'|fonts\.googleapis\.com', isi)]
    if not luar:
        ok += 1
        print('  OK   tanpa aset luar (CDN) — aman dibuka luring')
    else:
        gagal += 1
        print('  GAGAL ada rujukan aset luar:', luar[:2])

    print(f'\nHASIL {ok} lulus, {gagal} gagal')
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
