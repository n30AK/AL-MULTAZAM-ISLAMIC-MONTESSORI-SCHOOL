import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = 'http://localhost:8090'
KODE = ['neraca-saldo', 'tagihan', 'umur-piutang', 'payroll', 'kehadiran-kelas',
        'sosialisasi-dokumen', 'stok', 'laba-rugi', 'penerimaan', 'aset']


async def main():
    errs = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 1440, 'height': 1000})
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)

        await pg.goto(BASE, wait_until='networkidle')
        await pg.fill('#loginForm input[name=username]', 'admin')
        await pg.fill('#loginForm input[name=password]', 'Almultazam2027!')
        await pg.click('#loginForm button[type=submit]')
        await pg.wait_for_selector('#app:not(.hidden)', timeout=15000)
        await pg.wait_for_timeout(900)

        # ---- nav grup Laporan
        nav = await pg.eval_on_selector_all('.nav-group', 'els => els.map(e => e.querySelector("span")?.textContent||"")')
        print('NAV GRUP:', [n for n in nav if n])
        lap_items = await pg.eval_on_selector_all('[data-nav^="laporan/"]',
                                                  'els => els.map(e => e.dataset.nav + "|" + e.textContent.trim())')
        print('ITEM LAPORAN DI SIDEBAR:', len(lap_items))
        for it in lap_items[:4]:
            print('  ', it)

        # ---- pusat laporan
        await pg.goto(BASE + '/#laporan', wait_until='networkidle')
        await pg.wait_for_selector('.lap-grid', timeout=10000)
        cards = await pg.eval_on_selector_all('.lap-card',
                                              'els => els.map(e => e.dataset.modul + "|" + e.querySelector(".lap-nama").textContent)')
        print('KARTU PUSAT LAPORAN:', len(cards))
        await pg.screenshot(path='/home/user/bukti_v1.7_pusat_laporan.png', full_page=True)

        # filter chip
        await pg.click('.chip-btn[data-modul="Keuangan"]')
        vis = await pg.eval_on_selector_all('.lap-card',
                                            'els => els.filter(e => e.style.display !== "none").length')
        print('FILTER KEUANGAN -> kartu tampil:', vis)

        hasil = []
        for k in KODE:
            await pg.goto(BASE + '/#laporan/' + k, wait_until='networkidle')
            await pg.wait_for_selector('.lap-tbl', timeout=10000)
            baris = await pg.eval_on_selector_all('.lap-tbl tbody tr', 'e => e.length')
            head = await pg.text_content('.lap-head h2')
            # klik Cetak, cegat window.print, ambil isi print-area
            await pg.evaluate('window.__p = 0; window.print = () => { window.__p = 1; }')
            await pg.click('#lapCetak')
            await pg.wait_for_timeout(250)
            info = await pg.evaluate("""() => {
              const a = document.querySelector('#printArea');
              if (!a) return {ada:false};
              return {ada:true, print: window.__p, len: a.innerHTML.length,
                      judul: a.querySelector('.rep-judul')?.textContent || '',
                      kop: a.querySelector('.kop-nama')?.textContent || '',
                      kolom: a.querySelectorAll('table.rep thead th').length,
                      baris: a.querySelectorAll('table.rep tbody tr').length,
                      ringkas: a.querySelectorAll('.rep-ringkas td').length,
                      tanda: a.querySelectorAll('.sign3 > div').length,
                      total: a.querySelectorAll('tr.tot2').length};
            }""")
            hasil.append((k, head, baris, info))
            print(f'  {k:<20} layar={baris:>4} baris | cetak: kop={bool(info.get("kop"))} '
                  f'kolom={info.get("kolom")} baris={info.get("baris")} ringkas={info.get("ringkas")} '
                  f'sign={info.get("tanda")} total={info.get("total")} print={info.get("print")}')

        await pg.goto(BASE + '/#laporan/umur-piutang', wait_until='networkidle')
        await pg.wait_for_selector('.lap-tbl')
        await pg.screenshot(path='/home/user/bukti_v1.7_laporan_aging.png', full_page=True)

        # ---- CSS cetak: sembunyikan layar, tampilkan print-area
        await pg.evaluate('window.print = () => {}')
        await pg.click('#lapCetak')
        await pg.emulate_media(media='print')
        await pg.wait_for_timeout(300)
        vis = await pg.evaluate("""() => {
          const a = document.querySelector('#printArea');
          const cs = getComputedStyle(a);
          return {display: cs.display, w: a.getBoundingClientRect().width,
                  app: getComputedStyle(document.querySelector('#app')).display};
        }""")
        print('MODE CETAK:', vis)
        await pg.screenshot(path='/home/user/bukti_v1.7_lembar_cetak.png', full_page=True)
        await pg.emulate_media(media='screen')

        # ---- ekspor CSV
        await pg.goto(BASE + '/#laporan/tagihan', wait_until='networkidle')
        await pg.wait_for_selector('#lapCsv')
        async with pg.expect_download() as dl:
            await pg.click('#lapCsv')
        d = await dl.value
        print('CSV:', d.suggested_filename)

        # ---- tombol lama: dashbord/akuntansi/dokumen
        for hash_, sel in [('#akuntansi', 'a[href="#laporan/neraca-saldo"]'),
                           ('#kesehatan', 'a[href="#laporan/sosialisasi-dokumen"]'),
                           ('#dok/K1', '#dokCetak')]:
            await pg.goto(BASE + '/' + hash_, wait_until='networkidle')
            await pg.wait_for_selector('#view > *', timeout=15000)
            await pg.wait_for_timeout(700)
            n = await pg.eval_on_selector_all(sel, 'e => e.length')
            print(f'  tombol cetak di {hash_}: {n} sah')
        print('ERROR JS:', errs if errs else 'tidak ada')
        await b.close()

asyncio.run(main())
