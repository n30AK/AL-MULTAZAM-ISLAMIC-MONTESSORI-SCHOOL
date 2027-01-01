"""Membuat Contoh_Hasil_Cetak_Laporan.pdf langsung dari tombol Cetak/PDF."""
import asyncio
from playwright.async_api import async_playwright
from pypdf import PdfWriter, PdfReader

BASE = 'http://localhost:8090'
LAP = ['neraca-saldo', 'laba-rugi', 'tagihan', 'umur-piutang',
       'payroll', 'kehadiran-kelas', 'stok', 'sosialisasi-dokumen']


async def main():
    tmp = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page()
        await pg.goto(BASE, wait_until='networkidle')
        await pg.fill('#loginForm input[name=username]', 'admin')
        await pg.fill('#loginForm input[name=password]', 'Almultazam2027!')
        await pg.click('#loginForm button[type=submit]')
        await pg.wait_for_selector('#app:not(.hidden)', timeout=15000)
        await pg.wait_for_timeout(800)
        for k in LAP:
            await pg.goto(f'{BASE}/#laporan/{k}', wait_until='networkidle')
            await pg.wait_for_selector('#lapCetak', timeout=15000)
            await pg.evaluate('window.print = () => {}')
            await pg.click('#lapCetak')
            await pg.wait_for_timeout(400)
            f = f'/tmp/lap_{k}.pdf'
            await pg.pdf(path=f, format='A4', print_background=True,
                         margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
            tmp.append(f)
            print('  pdf', k)
        await b.close()

    w = PdfWriter()
    for f in tmp:
        for page in PdfReader(f).pages:
            w.add_page(page)
    out = '/home/user/Contoh_Hasil_Cetak_Laporan.pdf'
    with open(out, 'wb') as fh:
        w.write(fh)
    print('SELESAI ->', out, len(w.pages), 'halaman')


asyncio.run(main())
