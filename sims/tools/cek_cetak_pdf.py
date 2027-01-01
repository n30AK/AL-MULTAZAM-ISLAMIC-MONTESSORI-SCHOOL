#!/usr/bin/env python3
"""
Periksa lembar cetak 20 laporan benar-benar berisi (bukan lembar kosong).

Untuk setiap laporan: buka di peramban, klik "Cetak / PDF", render A4 seperti
saat dicetak, lalu periksa hasil PDF-nya — jumlah halaman, jumlah huruf di
setiap halaman, dan ada tidaknya blok tanda tangan.

    python3 server.py 8090 &            # server harus hidup
    python3 tools/cek_cetak_pdf.py      # default http://127.0.0.1:8090
    python3 tools/cek_cetak_pdf.py http://127.0.0.1:9000 --gabung hasil.pdf

Butuh playwright (chromium) dan pymupdf.
"""
import asyncio, os, sys

try:
    import pymupdf as fitz
except ImportError:                     # nama lama
    import fitz

from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('http')
        else 'http://127.0.0.1:8090').rstrip('/')
GABUNG = '/home/user/bukti_cetak_20_laporan.pdf'
if '--gabung' in sys.argv:
    GABUNG = sys.argv[sys.argv.index('--gabung') + 1]

KODE = ['murid-kelas', 'kehadiran-kelas', 'tahfidz', 'asesmen-kelas', 'rapor-kelas', 'agenda',
        'tagihan', 'penerimaan', 'pengeluaran', 'laba-rugi', 'neraca-saldo', 'umur-piutang',
        'payroll', 'kehadiran-pegawai', 'cuti', 'stok', 'perpustakaan', 'kantin', 'aset',
        'sosialisasi-dokumen']
MIN_HURUF = 120          # satu halaman di bawah ini dianggap nyaris kosong


async def main():
    gab = fitz.open()
    hasil, gagal = [], []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 1400, 'height': 950})
        galat = []
        pg.on('pageerror', lambda e: galat.append(str(e)))
        await pg.goto(BASE + '/')
        await pg.wait_for_selector('#loginForm', timeout=20000)
        await pg.click('#loginForm button[type="submit"]')
        await pg.wait_for_selector('#app:not(.hidden)', timeout=20000)
        await pg.wait_for_timeout(500)

        for k in KODE:
            await pg.evaluate("h => { location.hash = h; }", '#laporan/' + k)
            await pg.wait_for_timeout(650)
            judul = (await pg.evaluate(
                "() => (document.querySelector('.lap-head h2')||{}).textContent || ''")).strip()
            if not judul:
                gagal.append((k, 'laporan tidak terbuka'))
                continue
            layar = await pg.eval_on_selector_all('.lap-tbl tbody tr', 'e => e.length')
            await pg.evaluate('window.print = () => {}')
            await pg.click('#lapCetak')
            await pg.wait_for_timeout(180)
            await pg.emulate_media(media='print')
            pdf = await pg.pdf(format='A4', print_background=True,
                               margin={'top': '13mm', 'bottom': '13mm',
                                       'left': '12mm', 'right': '12mm'})
            await pg.emulate_media(media='screen')
            dok = fitz.open(stream=pdf, filetype='pdf')
            teks = [len((p.get_text() or '').strip()) for p in dok]
            tipis = [i + 1 for i, n in enumerate(teks) if n < MIN_HURUF]
            semua = '\n'.join(p.get_text() or '' for p in dok)
            ttd = 'Kepala Sekolah' in semua and '____' in semua
            gab.insert_pdf(dok)
            hasil.append({'kode': k, 'judul': judul, 'layar': layar, 'halaman': len(teks),
                          'huruf': teks, 'tipis': tipis, 'ttd': ttd})
            if tipis or not ttd:
                gagal.append((k, f'halaman nyaris kosong {tipis} · tanda tangan {ttd}'))
            print(f"  {'OK ' if not tipis and ttd else 'X  '}{k:<20} {len(teks):>2} hlm · "
                  f"{layar:>4} baris layar · huruf min {min(teks) if teks else 0} · "
                  f"tipis {tipis or '-'}")
        await b.close()

    gab.save(GABUNG)
    total_hlm = sum(x['halaman'] for x in hasil)
    print(f'\n  {len(hasil)}/{len(KODE)} laporan tercetak · {total_hlm} halaman · '
          f'gabungan {os.path.getsize(GABUNG) / 1024:.0f} KB di {GABUNG}')
    print('  galat JS:', galat or 'tidak ada')
    print('HASIL:', f'{len(hasil) - len(gagal)} lulus, {len(gagal)} gagal')
    for g in gagal:
        print('  GAGAL', g)
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
