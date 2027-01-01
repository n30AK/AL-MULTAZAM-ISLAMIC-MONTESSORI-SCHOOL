"""Periksa demo satu berkas: pusat laporan, 20 laporan, dan lembar cetaknya."""
import asyncio, sys
from playwright.async_api import async_playwright

FILE = sys.argv[1] if len(sys.argv) > 1 else '/home/user/SIMS_AlMultazam_Demo.html'

KODE = ['murid-kelas', 'kehadiran-kelas', 'tahfidz', 'asesmen-kelas', 'rapor-kelas', 'agenda',
        'tagihan', 'penerimaan', 'pengeluaran', 'laba-rugi', 'neraca-saldo', 'umur-piutang',
        'payroll', 'kehadiran-pegawai', 'cuti', 'stok', 'perpustakaan', 'kantin', 'aset',
        'sosialisasi-dokumen']


async def main():
    errs = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 1440, 'height': 980})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + FILE)
        await pg.wait_for_selector('#app:not(.hidden)', timeout=20000)
        await pg.wait_for_timeout(1200)

        items = await pg.eval_on_selector_all('[data-nav^="laporan/"]', 'e => e.length')
        print('item laporan di sidebar:', items)

        await pg.goto('file://' + FILE + '#laporan')
        await pg.wait_for_selector('.lap-grid', timeout=15000)
        kartu = await pg.eval_on_selector_all('.lap-card', 'e => e.length')
        print('kartu pusat laporan:', kartu)

        gagal = []
        for k in KODE:
            await pg.goto('file://' + FILE + '#laporan/' + k)
            try:
                await pg.wait_for_selector('.lap-tbl', timeout=10000)
            except Exception:
                gagal.append(k + ' (tabel tidak muncul)')
                continue
            baris = await pg.eval_on_selector_all('.lap-tbl tbody tr', 'e => e.length')
            await pg.evaluate('window.print = () => { window.__p = 1; }')
            await pg.click('#lapCetak')
            await pg.wait_for_timeout(200)
            info = await pg.evaluate("""() => {
              const a = document.querySelector('#printArea');
              return a ? {kop: !!a.querySelector('.kop-nama'), kolom: a.querySelectorAll('table.rep thead th').length,
                          baris: a.querySelectorAll('table.rep tbody tr').length,
                          sign: a.querySelectorAll('.sign3 > div').length,
                          lembar: !!a.querySelector('.sign-wrap .sign-h'),
                          kaki: !!a.querySelector('.sign-wrap .rep-kaki'),
                          huruf: a.innerText.trim().length} : null;
            }""")
            status = 'OK' if (info and info['kop'] and info['baris'] and info['sign'] == 2
                              and info['lembar'] and info['kaki'] and info['huruf'] > 250) else 'X'
            if status == 'X':
                gagal.append(k)
            print(f"  {status:2} {k:<20} layar={baris:>4} cetak={info}")

        await pg.goto('file://' + FILE + '#laporan/payroll')
        await pg.wait_for_selector('.lap-tbl')
        await pg.screenshot(path='/home/user/bukti_v1.7_demo_laporan_payroll.png', full_page=True)
        print('GAGAL:', gagal or 'tidak ada')
        print('ERROR JS:', errs or 'tidak ada')
        await b.close()

asyncio.run(main())
