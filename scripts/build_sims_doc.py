#!/usr/bin/env python3
"""Blueprint SIMS Al-Multazam Montessori"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A); GOLD = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68); INK = RGBColor(0x22, 0x31, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF); RED = RGBColor(0xA8, 0x3A, 0x22)

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1
for s in doc.sections:
    s.top_margin = Cm(2.0); s.bottom_margin = Cm(1.8)
    s.left_margin = Cm(2.2); s.right_margin = Cm(2.0)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8.6, align=None):
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1.2); p.paragraph_format.space_before = Pt(1.2)
    if align: p.alignment = align
    r = p.add_run(t); r.bold = b; r.font.size = Pt(sz)
    if col: r.font.color.rgb = col


def h1(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(13); p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(13); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr(); pb = OxmlElement('w:pBdr'); bt = OxmlElement('w:bottom')
    bt.set(qn('w:val'), 'single'); bt.set(qn('w:sz'), '10'); bt.set(qn('w:space'), '3'); bt.set(qn('w:color'), 'C9A227')
    pb.append(bt); pPr.append(pb)


def h2(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = GOLD


def body(t, sz=10, italic=False, color=None):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(t); r.italic = italic; r.font.size = Pt(sz)
    if color: r.font.color.rgb = color


def bullet(t, sz=9.6):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def note(t, kind='info'):
    tbl = doc.add_table(rows=1, cols=1); tbl.style = 'Table Grid'
    c = tbl.rows[0].cells[0]
    shade(c, 'FDF3E3' if kind == 'warn' else 'EDF5F1')
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(('⚠  ' if kind == 'warn' else 'ℹ  ') + t)
    r.font.size = Pt(9); r.bold = (kind == 'warn')
    r.font.color.rgb = RED if kind == 'warn' else GREEN
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def table(headers, rows, widths=None, sz=8.4):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A'); ct(c, htxt, True, WHITE, sz, WD_ALIGN_PARAGRAPH.CENTER)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), sz=sz, b=(i == 0))
            if ri % 2 == 1: shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def code(t):
    for line in t.strip('\n').split('\n'):
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Consolas'; r.font.size = Pt(8.2)
        r.font.color.rgb = RGBColor(0x24, 0x3B, 0x32)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------- COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('BLUEPRINT SISTEM INFORMASI MANAJEMEN SEKOLAH')
r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('SIMS AL-MULTAZAM MONTESSORI')
r.bold = True; r.font.size = Pt(26); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(8)
r = p.add_run('versi 1.0 — kelas enterprise')
r.font.size = Pt(12); r.font.color.rgb = MUTED
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ERP · CRM · CMS · Akuntansi · HRD & Payroll · Inventaris · Master Data')
r.font.size = Pt(10.5); r.font.color.rgb = INK
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(16)
r = p.add_run('Disertai aplikasi yang sudah berjalan, bukan hanya rancangan')
r.font.size = Pt(9.5); r.italic = True; r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(26)
r = p.add_run('Yayasan Pendidikan Islam Al-Multazam Mojokerto\nDraf 1.0 · Desember 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- 1
h1('1.  RINGKASAN')
body('SIMS Al-Multazam adalah sistem informasi manajemen sekolah yang menyatukan tujuh fungsi '
     'utama dalam satu basis data: akademik, keuangan dan akuntansi, kepegawaian dan penggajian, '
     'inventaris dan aset, hubungan calon murid (PPDB), manajemen konten, serta master data.')
body('Berbeda dari kebanyakan SIMS yang dijual sebagai lisensi bulanan, sistem ini dirancang untuk '
     'dimiliki sendiri oleh yayasan. Seluruh data berada di server yayasan, tidak bergantung pada '
     'vendor, dan tidak berkaitan dengan biaya berlangganan per murid.')

h2('1.1  Status saat ini')
table(['Bagian', 'Status'], [
    ['Aplikasi inti', 'Berjalan — server + antarmuka web, dapat diakses melalui peramban'],
    ['Basis data', '53 tabel + 7 view, terisi data contoh realistis (96 murid, 14 pegawai, '
                     '24 judul buku, 14 produk kantin, 3 bulan transaksi)'],
    ['Modul', 'Master Data, Akademik, Keuangan, HRD & Payroll, Inventaris, CRM, CMS, '
              'Perpustakaan, Kantin & Saldo — seluruhnya aktif'],
    ['Hak akses', '8 peran dengan pembatasan menu dan operasi di sisi server'],
    ['Akuntansi', 'Double-entry, jurnal otomatis dari transaksi, neraca saldo seimbang'],
    ['Laporan', 'Laba rugi, neraca saldo, umur piutang, rekap payroll, rekap kehadiran'],
    ['Portal wali murid', 'Kehadiran anak, tunggakan, kuitansi, hafalan, capaian, pengumuman'],
    ['Cetak & ekspor', 'Kuitansi dan tagihan siap cetak, ekspor CSV seluruh tabel'],
    ['Tata kelola', 'Pengaturan identitas, audit log, backup basis data, pembatas login'],
], widths=[4.0, 11.4], sz=8.8)

h2('1.2  Prinsip perancangan')
for x in ['Satu sumber kebenaran. Setiap murid, pegawai, dan rupiah hanya tercatat di satu tempat, '
          'lalu dipakai ulang oleh modul lain.',
          'Transaksi menghasilkan jurnal. Petugas mencatat pembayaran, sistem membuat jurnalnya. '
          'Bendahara tidak perlu menjurnal ulang secara manual.',
          'Hak akses ditegakkan di server, bukan hanya disembunyikan di tampilan.',
          'Dapat dijalankan tanpa internet cepat dan tanpa langganan.',
          'Setiap perubahan tercatat (audit log) sehingga dapat ditelusuri.']:
    bullet(x)

pb()

# ---------------- 2
h1('2.  ARSITEKTUR')
h2('2.1  Lapisan sistem')
code("""
   ┌──────────────────────────────────────────────────────────────┐
   │  PERAMBAN  (HTML + CSS + JavaScript, tanpa framework)        │
   │  Dashboard · Tabel · Formulir · Laporan                      │
   └───────────────────────────┬──────────────────────────────────┘
                               │  HTTP / JSON  (Bearer token)
   ┌───────────────────────────▼──────────────────────────────────┐
   │  SERVER APLIKASI  (Python 3, pustaka standar)                │
   │  Routing · Autentikasi · RBAC · Validasi · Mesin resource    │
   │  Mesin jurnal · Agregasi dashboard · Laporan                 │
   └───────────────────────────┬──────────────────────────────────┘
                               │  SQL
   ┌───────────────────────────▼──────────────────────────────────┐
   │  BASIS DATA  (SQLite — 53 tabel, 7 view)                     │
   │  Master · Akademik · Keuangan · SDM · Inventaris · CRM · CMS │
   └──────────────────────────────────────────────────────────────┘
""")

h2('2.2  Pilihan teknologi dan alasannya')
table(['Komponen', 'Pilihan', 'Alasan'], [
    ['Server', 'Python 3 pustaka standar', 'Tidak butuh pemasangan paket, tidak ada pembaruan dependensi yang bisa merusak sistem'],
    ['Basis data', 'SQLite (dapat dipindah ke PostgreSQL)', 'Satu berkas, mudah dicadangkan, cukup untuk 2.000 murid'],
    ['Antarmuka', 'HTML/CSS/JavaScript murni', 'Ringan, cepat di ponsel kelas menengah, tanpa proses build'],
    ['Autentikasi', 'Token sesi + PBKDF2-SHA256 (120.000 iterasi)', 'Tidak menyimpan kata sandi, token kedaluwarsa 12 jam'],
    ['Akuntansi', 'Double-entry dengan bagan akun 36 pos', 'Memenuhi standar pelaporan yayasan dan pemeriksaan'],
], widths=[3.0, 6.0, 6.4], sz=8.4)

h2('2.3  Struktur berkas')
code("""
sims/
├── schema.sql      definisi 53 tabel + 7 view
├── seed.py         pengisi data contoh (deterministik)
├── server.py       server API + penyaji halaman
├── resources.py    manifest 26 sumber daya: kolom, formulir, hak akses
├── sims.db         basis data SQLite (dibuat oleh seed.py)
└── static/
    ├── index.html  kerangka aplikasi
    ├── styles.css  tema visual
    └── app.js      logika antarmuka + grafik SVG
""")

h2('2.4  Menjalankan')
code("""
cd sims
python3 seed.py        # membangun basis data + data contoh
python3 server.py 8090 # menjalankan aplikasi di port 8090
# lalu buka http://localhost:8090  —  login: admin / Almultazam2027!
""")
note('Tidak ada langkah pemasangan paket. Perintah di atas berjalan pada Python 3.10 ke atas '
     'di Windows, macOS, maupun Linux.')

pb()

# ---------------- 3
h1('3.  PETA MODUL')
body('Sepuluh modul berikut sudah berjalan penuh, bukan sekadar daftar rencana.')

table(['Modul', 'Isi', 'Pengguna utama'], [
    ['Master Data', 'Murid, orang tua/wali, pegawai, kelas, program, akun pengguna, kalender akademik',
     'Admin, Kepala Sekolah'],
    ['Akademik', 'Kehadiran murid, asesmen 19 TP (BB–BSB), setoran tahfidz & tahsin, RPPH, rapor naratif',
     'Ustadzah, Admin Akademik'],
    ['Keuangan & Akuntansi', 'Bagan akun, tagihan SPP, penerimaan, pengeluaran, anggaran, vendor, '
                             'jurnal, laba rugi, neraca saldo, umur piutang', 'Bendahara'],
    ['HRD & Payroll', 'Data pegawai, kehadiran pegawai, izin & cuti, komponen gaji, proses payroll '
                      'dengan BPJS dan PPh 21, KPI', 'HRD, Kepala Sekolah'],
    ['Inventaris & Aset', '30 jenis barang, mutasi stok masuk/keluar/opname, peringatan stok minimum, '
                          'aset tetap dan nilai buku', 'Petugas Inventaris'],
    ['CRM & PPDB', 'Calon murid, tahapan funnel, aktivitas follow-up, kampanye pemasaran, konversi '
                   'lead menjadi murid', 'Admin PPDB, Kepala Sekolah'],
    ['CMS & Komunikasi', 'Artikel blog, halaman website, pengumuman, agenda & kegiatan, '
                         'outbox WhatsApp', 'Admin, Humas'],
    ['Perpustakaan', '24 judul buku, eksemplar tersedia, peminjaman & pengembalian, denda '
                     'keterlambatan, rekap peminjam teraktif', 'Ustadzah, Admin Akademik'],
    ['Kantin & Saldo', 'Produk kantin, penjualan harian tunai/saldo, top up dan pemakaian '
                       'saldo murid, rekap omzet dan stok menipis', 'Bendahara, Petugas Inventaris'],
    ['Dashboard', '16 indikator utama, 4 grafik, 6 daftar pantau', 'Semua peran'],
], widths=[3.2, 8.6, 3.6], sz=8.4)

h2('3.1  Cakupan yang belum ada')
for x in ['Payment gateway otomatis — konfirmasi bayar daring sudah diterima lewat halaman '
          'publik, tetapi pencocokan dana tetap diverifikasi bendahara.',
          'WhatsApp Business API — pesan disiapkan sistem dan dikirim lewat tautan wa.me, '
          'bukan melalui server WhatsApp.',
          'Aplikasi ponsel khusus orang tua — saat ini orang tua mengakses versi web.',
          'Multi-cabang — skema sudah siap ditambah kolom cabang, belum diaktifkan.',
          'Impor gambar/berkas lain di luar Excel dan CSV.']:
    bullet(x)

pb()

# ---------------- 4
h1('4.  MODEL DATA')
body('32 tabel dikelompokkan dalam tujuh domain. Seluruh nilai uang disimpan sebagai bilangan bulat '
     'rupiah agar tidak ada pembulatan pecahan pada perhitungan akuntansi.')

table(['Domain', 'Tabel', 'Jumlah'], [
    ['Identitas & keamanan', 'settings, users, sessions, audit_log', '4'],
    ['Master akademik', 'academic_years, terms, programs, classes, students, guardians, employees, '
                        'teacher_skills, subjects, learning_objectives', '10'],
    ['Akademik operasional', 'lesson_plans, attendance, assessments, tahfidz_records, report_cards', '5'],
    ['Keuangan', 'accounts, journals, journal_lines, invoices, payments, expenses, vendors, budgets', '8'],
    ['SDM', 'employee_attendance, leave_requests, payroll_components, payrolls, employee_kpi', '5'],
    ['Inventaris', 'item_categories, items, stock_moves, assets', '4'],
    ['CRM & CMS', 'leads, lead_activities, campaigns, posts, pages, announcements, message_templates, '
                  'events, approvals', '9'],
], widths=[3.8, 10.2, 1.4], sz=8.2)

h2('4.1  Relasi kunci')
code("""
programs ──< classes ──< students ──< guardians
                            │
                            ├──< attendance
                            ├──< assessments ──> terms
                            ├──< tahfidz_records
                            ├──< report_cards
                            └──< invoices ──< payments
                                      │
                                      └────→ journals ──< journal_lines ──> accounts

employees ──< payrolls ──< employee_attendance
          └──< leave_requests / employee_kpi / classes.homeroom

items ──< stock_moves          assets
leads ──< lead_activities      campaigns
""")

h2('4.2  View pelaporan')
table(['View', 'Kegunaan'], [
    ['v_student_full', 'Data murid lengkap dengan program, kelas, dan wali utama dalam satu baris'],
    ['v_trial_balance', 'Saldo setiap akun: total debit, kredit, dan saldo sesuai posisi normal'],
    ['v_receivable', 'Daftar tagihan belum lunas beserta sisa dan umur tunggakan'],
], widths=[4.0, 11.4], sz=8.6)

pb()

# ---------------- 5
h1('5.  KEAMANAN DAN HAK AKSES')
h2('5.1  Peran dan cakupan menu')
table(['Peran', 'Modul yang dapat dibuka', 'Dapat mengubah'], [
    ['super_admin', 'Seluruh modul', 'Semua data termasuk akun pengguna'],
    ['kepala_sekolah', 'Seluruh modul', 'Data akademik, pengumuman, PPDB, cuti'],
    ['bendahara', 'Dashboard, Keuangan, Inventaris, Master', 'Tagihan, pembayaran, pengeluaran, anggaran'],
    ['akademik', 'Dashboard, Master, Akademik, CRM, CMS', 'Murid, kelas, RPPH, asesmen, agenda'],
    ['ustadzah', 'Dashboard, Akademik, Master', 'Kehadiran, asesmen, tahfidz, RPPH'],
    ['hrd', 'Dashboard, Master, HRD, CRM, CMS, Inventaris', 'Pegawai, payroll, cuti, KPI, konten'],
    ['inventaris', 'Dashboard, Inventaris', 'Barang, mutasi stok, aset'],
    ['orang_tua', 'Dashboard', 'Tidak ada (hanya baca)'],
], widths=[2.8, 6.4, 6.2], sz=8.2)

h2('5.2  Kendali keamanan yang sudah terpasang')
for x in ['Kata sandi disimpan sebagai hash PBKDF2-SHA256, 120.000 iterasi, garam acak per pengguna.',
          'Sesi memakai token 32 bita acak, kedaluwarsa 12 jam, dapat dicabut saat keluar.',
          'Setiap permintaan API memeriksa peran di server — menutup menu di tampilan tidak cukup, '
          'endpoint tetap menolak.',
          'Audit log mencatat siapa, kapan, entitas apa, dan ringkasan perubahan.',
          'Seluruh query memakai parameter terikat (anti SQL injection).',
          'Pemisahan tugas: pencatat penerimaan, penyetuju pengeluaran, dan pembuat laporan adalah '
          'akun berbeda.']:
    bullet(x)

note('Yang belum terpasang dan perlu ditambahkan sebelum dipakai penuh: pembatasan percobaan login '
     '(rate limiting), kunci sesi ke alamat IP, wajib ganti kata sandi saat pertama masuk, dan '
     'verifikasi dua langkah untuk peran administrator.', 'warn')

pb()

# ---------------- 6
h1('6.  ALUR BISNIS UTAMA')

h2('6.1  Dari calon murid menjadi murid')
table(['Tahap', 'Modul', 'Yang terjadi'], [
    ['1. Lead masuk', 'CRM', 'Calon murid dicatat dengan sumber (Instagram, WhatsApp, referral, walk-in, Google, brosur) dan skor prioritas'],
    ['2. Follow-up', 'CRM', 'Setiap kontak dicatat sebagai aktivitas: kanal, ringkasan, hasil, aksi berikutnya'],
    ['3. Konversi', 'CRM → Master', 'Satu klik mengubah lead menjadi murid: NIS dibuat otomatis, wali utama terbentuk'],
    ['4. Penempatan', 'Master', 'Murid dimasukkan ke kelas; kapasitas kelas ikut terpantau'],
], widths=[2.4, 2.6, 10.4], sz=8.4)

h2('6.2  Siklus keuangan bulanan')
table(['Tahap', 'Yang dilakukan', 'Hasil otomatis'], [
    ['Penagihan', 'Bendahara membuat tagihan SPP per periode', 'Nomor tagihan, jatuh tempo, status "belum"'],
    ['Penerimaan', 'Pembayaran dicatat dengan metode tunai/transfer/QRIS/VA', 'Kuitansi bernomor, status tagihan berubah, jurnal terbentuk'],
    ['Pengeluaran', 'Voucher dibuat dan disetujui sesuai batas kewenangan', 'Jurnal beban dan kas terbentuk'],
    ['Tutup buku', 'Bendahara memeriksa neraca saldo', 'Laba rugi, surplus, umur piutang siap'],
], widths=[2.6, 6.0, 6.8], sz=8.4)

code("""
Contoh jurnal otomatis dari satu pembayaran SPP transfer Rp700.000:
   Dr  Bank BSI .................. 700.000
       Cr  Piutang SPP ........... 700.000
dan jurnal pengakuan pendapatan saat penagihan:
   Dr  Piutang SPP ............... 700.000
       Cr  Pendapatan SPP Kindergarten  700.000
""")

h2('6.3  Proses payroll')
body('Payroll dijalankan per periode dengan satu tombol. Sistem menghitung gaji bruto dari komponen '
     'tetap, memotong BPJS Kesehatan 1%, BPJS Ketenagakerjaan 2%, PPh 21 progresif sederhana, dan '
     'potongan ketidakhadiran sebesar 1/25 gaji per hari alpa. Hasilnya jurnal beban gaji dan '
     'pembayaran gaji terbentuk otomatis. Payroll periode yang sama tidak dapat dijalankan dua kali.')

h2('6.4  Siklus inventaris')
body('Stok tidak pernah disunting langsung. Setiap perubahan berasal dari mutasi: masuk (pembelian), '
     'keluar (pemakaian), atau penyesuaian (hasil opname). Stok berjalan selalu merupakan jumlah '
     'seluruh mutasi, sehingga selalu dapat diaudit.')

pb()

# ---------------- 7
h1('7.  DASHBOARD DAN INDIKATOR')
body('Dashboard menampilkan 16 indikator yang dikelompokkan menurut kepentingan pengambil keputusan.')

table(['Indikator', 'Sumber', 'Dipakai oleh'], [
    ['Murid aktif & sebaran per program', 'students, programs', 'Kepala Sekolah'],
    ['Kehadiran hari terakhir (H/S/I/A)', 'attendance', 'Kepala Sekolah, Ustadzah'],
    ['Tren kehadiran 20 hari', 'attendance', 'Kepala Sekolah'],
    ['Piutang SPP & jumlah tagihan', 'v_receivable', 'Bendahara'],
    ['Umur piutang 4 kelompok', 'v_receivable', 'Bendahara'],
    ['Pendapatan, beban, surplus berjalan', 'journals', 'Yayasan'],
    ['Kas dan bank per rekening', 'journals', 'Bendahara'],
    ['Calon murid aktif & tingkat konversi', 'leads', 'Kepala Sekolah'],
    ['Funnel PPDB 8 tahap', 'leads', 'Admin PPDB'],
    ['Pegawai aktif & rasio murid–pegawai', 'employees', 'HRD'],
    ['Payroll periode terakhir', 'payrolls', 'HRD'],
    ['Kehadiran pegawai bulan ini', 'employee_attendance', 'HRD'],
    ['Stok di bawah minimum', 'items', 'Petugas Inventaris'],
    ['Nilai stok & nilai aset tetap', 'items, assets', 'Yayasan'],
    ['Progres asesmen & setoran tahfidz', 'assessments, tahfidz_records', 'Ustadzah'],
    ['Agenda terdekat', 'events', 'Semua peran'],
], widths=[5.6, 5.0, 4.8], sz=8.2)

note('Tanggal acuan dashboard diambil dari tanggal terakhir data kehadiran, bukan tanggal server. '
     'Dengan begitu tampilan tetap bermakna ketika sistem diuji memakai data historis, dan tidak '
     'menampilkan nol hanya karena hari ini belum ada absensi.')

pb()

# ---------------- 8
h1('8.  AKUNTANSI')
h2('8.1  Bagan akun (36 pos)')
table(['Kelompok', 'Akun'], [
    ['Aset', '1000 Kas · 1010 Bank BSI · 1020 Bank Mandiri · 1100 Piutang SPP · 1200 Perlengkapan · '
             '1300 Sewa Dibayar Dimuka · 1500 Peralatan Montessori · 1510 Akumulasi Penyusutan'],
    ['Kewajiban', '2000 Utang Usaha · 2100 Uang Pangkal Diterima Dimuka · 2200 Utang Pajak · 2300 Utang Gaji'],
    ['Ekuitas', '3000 Modal Yayasan · 3100 Surplus Tahun Lalu'],
    ['Pendapatan', '4000 SPP Kindergarten · 4010 SPP Toddler · 4020 SPP TPQ · 4030 Uang Pangkal · '
                   '4040 Pendaftaran · 4050 Ekstrakurikuler · 4060 Fieldtrip · 4090 Donasi'],
    ['Beban SDM', '5000 Honor Ustadzah · 5010 Honor Tenaga Kependidikan · 5020 BPJS'],
    ['Beban operasional', '5100 Sewa · 5110 Listrik & Air · 5120 Internet · 5130 Bahan Habis Pakai · '
                          '5140 Konsumsi · 5200 Pemasaran · 5210 Kegiatan · 5300 Perawatan · '
                          '5310 Transportasi · 5400 Penyusutan · 5900 Lain-lain'],
], widths=[2.8, 12.6], sz=8.2)

h2('8.2  Prinsip yang ditegakkan sistem')
for x in ['Setiap jurnal wajib seimbang. Server menolak penyimpanan bila total debit tidak sama '
          'dengan kredit.',
          'Transaksi dan jurnal terhubung melalui ref_table dan ref_id sehingga dapat ditelusuri '
          'dari laporan ke dokumen sumber.',
          'Jurnal dari transaksi ditandai sumbernya (SPP, PAYROLL, PURCHASE, MANUAL) agar mudah '
          'dipisahkan saat audit.',
          'Laporan laba rugi dan neraca saldo dihitung langsung dari jurnal, bukan dari tabel rekap, '
          'sehingga tidak ada dua angka yang bisa berbeda.']:
    bullet(x)

h1('9.  KESESUAIAN DENGAN DOKUMEN LAIN')
table(['Dokumen', 'Hubungan dengan SIMS'], [
    ['KOSP & ATP 32 pekan', 'Kode TP (NABP, JD, DLM) dipakai apa adanya pada modul asesmen dan RPPH'],
    ['RPPH 32 pekan', 'Struktur pekan, tema, dan kegiatan menjadi isi tabel lesson_plans'],
    ['Formulir cetak (kartu tahfidz, observasi)', 'Menjadi sumber data tahfidz_records dan assessments'],
    ['SOP Keuangan & Administrasi', 'Batas kewenangan dan alur persetujuan menjadi tabel approvals'],
    ['Template Laporan Keuangan (Excel)', 'Bagan akun dan 12 pos anggaran disamakan agar angka dapat dibandingkan'],
    ['Rencana Bisnis 5 Tahun', 'Proyeksi memakai asumsi murid dan harga yang sama dengan master program'],
    ['Website sekolah', 'Artikel blog dan pengumuman di CMS menjadi sumber isi website'],
], widths=[4.6, 10.8], sz=8.4)

pb()

# ---------------- 10
h1('10.  CATATAN KONSISTENSI ANGKA')
note('Ditemukan selisih antara Rencana Bisnis 5 Tahun dan data operasional pada komponen honor SDM. '
     'Rencana bisnis memakai asumsi 8 pegawai dengan honor Rp168 juta per tahun (Rp14 juta/bulan). '
     'Data operasional SIMS memakai 14 pegawai dengan gaji bruto Rp40,9 juta/bulan, atau sekitar '
     'Rp491 juta per tahun. Selisih ini menurunkan surplus Tahun 1 dari Rp182 juta menjadi sekitar '
     'Rp90 juta bila jumlah pegawai tetap 14 orang.', 'warn')

body('Dua jalan keluar yang tersedia:')
table(['Pilihan', 'Konsekuensi'], [
    ['Menyesuaikan rencana bisnis', 'Opex Tahun 1 naik menjadi sekitar Rp520 juta; surplus turun ke '
                                    '±Rp86 juta (14%); payback memanjang ke ±2,2 tahun. Angka tetap jujur '
                                    'dan bisa dipertahankan di depan bank.'],
    ['Menyesuaikan struktur pegawai', 'Bertahap: 8 pegawai pada tahun pertama, naik sesuai jumlah murid. '
                                      'Sesuai dengan rencana bisnis, tetapi beban kerja ustadzah lebih tinggi '
                                      'di awal.'],
], widths=[5.0, 10.4], sz=8.4)
body('Rekomendasi: pilih jalan pertama untuk pengajuan pembiayaan, karena angka yang dapat diuji lebih '
     'berharga daripada angka yang terlihat bagus. SIMS sudah menjadi sumber kebenaran angka operasional; '
     'rencana bisnis sebaiknya mengikuti data ini.', sz=9)

h1('11.  PENYEBARAN DAN OPERASIONAL')
h2('11.1  Pilihan penempatan')
table(['Pilihan', 'Cocok untuk', 'Perkiraan biaya'], [
    ['Komputer sekolah (lokal)', 'Uji coba dan pelatihan pegawai', 'Rp0'],
    ['VPS 2 GB RAM', 'Pemakaian produksi, akses dari luar sekolah', 'Rp70.000 – 150.000/bulan'],
    ['Raspberry Pi di sekolah', 'Biaya bulanan nol, akses hanya di jaringan sekolah', 'Rp700.000 sekali beli'],
    ['Cloud dengan basis data PostgreSQL', 'Bila murid melampaui 2.000 atau multi-cabang', 'Rp300.000+/bulan'],
], widths=[4.6, 6.4, 4.4], sz=8.4)

h2('11.2  Rutinitas pemeliharaan')
table(['Rutin', 'Kegiatan'], [
    ['Harian', 'Backup otomatis sims.db ke folder terpisah, simpan 7 salinan terakhir'],
    ['Mingguan', 'Periksa audit log, tinjau akun yang tidak aktif'],
    ['Bulanan', 'Tutup buku, jalankan payroll, cetak rekap untuk yayasan'],
    ['Tahunan', 'Arsipkan basis data tahun ajaran, perbarui tarif dan kalender akademik'],
], widths=[2.8, 12.6], sz=8.6)

h2('11.3  Peta jalan')
table(['Fase', 'Isi', 'Perkiraan'], [
    ['1.0', 'Delapan modul, dashboard, akuntansi, RBAC, laporan', 'Selesai'],
    ['1.1', 'Portal wali murid, profil 360°, cetak kuitansi, ekspor CSV, audit, backup', 'Selesai'],
    ['1.2', 'Impor Excel, WhatsApp, halaman bayar publik, 2FA, perpustakaan, kantin', 'Selesai'],
    ['1.3', 'Impor nilai rapor massal, antrean & API WhatsApp, payment gateway, 2FA QR, penjadwal, paket deploy', 'Selesai'],
    ['1.4', 'Surat izin digital, buku penghubung wali kelas, penggajian bertahap', '2 bulan'],
    ['2.0', 'Multi-cabang, PostgreSQL, aplikasi ponsel', '6 bulan'],
], widths=[2.8, 9.6, 3.0], sz=8.4)


pb()

# ---------------- 13
h1('12.  PEMBARUAN VERSI 1.1 DAN 1.2')
body('Versi 1.1 menutup celah yang paling sering menghambat pemakaian harian: wali murid belum '
     'bisa melihat apa pun, dokumen tidak bisa dicetak, dan pengelola tidak punya jalan untuk '
     'mencadangkan data. Seluruh butir di bawah sudah berjalan.')

h2('12.1  Portal wali murid')
body('Akun berperan orang_tua kini masuk langsung ke portal, bukan ke dashboard internal. Isinya '
     'per anak: identitas dan kelas, persentase kehadiran, tunggakan beserta tombol cetak tagihan, '
     'lima pembayaran terakhir, enam setoran hafalan terakhir, capaian 19 indikator, pengumuman '
     'sekolah, dan agenda terdekat.')
table(['Aspek', 'Ketentuan'], [
    ['Cakupan data', 'Wali hanya melihat anak yang terhubung ke akunnya (kolom student_id pada tabel users)'],
    ['Yang tidak bisa diakses', 'Dashboard internal, keuangan sekolah, data murid lain, pengaturan, sistem'],
    ['Pratinjau staf', 'Kepala sekolah, admin akademik, dan bendahara dapat melihat pratinjau tiga murid pertama'],
    ['Penegakan', 'Ditolak di server, bukan hanya disembunyikan di menu'],
], widths=[3.8, 11.6], sz=8.6)

h2('12.2  Profil murid 360 derajat')
body('Satu halaman yang menyatukan seluruh riwayat seorang murid: kehadiran, tunggakan, setoran '
     'hafalan, sebaran capaian asesmen, dan tagihan. Dibuka dari tombol "profil" pada tabel murid. '
     'Halaman ini menjadi rujukan saat konferensi orang tua, sehingga ustadzah tidak perlu membuka '
     'lima menu berbeda.')

h2('12.3  Cetak dan ekspor')
table(['Fitur', 'Cara pakai', 'Hasil'], [
    ['Kuitansi pembayaran', 'Tombol "kuitansi" pada baris pembayaran', 'Lembar kuitansi ber-kop sekolah, siap cetak atau simpan PDF'],
    ['Tagihan SPP', 'Tombol "tagihan" pada baris tagihan', 'Lembar tagihan dengan sisa dan instruksi transfer'],
    ['Ekspor CSV', 'Tombol "Ekspor CSV" pada setiap tabel', 'Berkas CSV sesuai hasil pencarian, siap dibuka di Excel'],
    ['Backup basis data', 'Menu Sistem & Backup', 'Berkas .db utuh untuk pencadangan'],
], widths=[3.6, 5.8, 6.0], sz=8.4)
note('Berkas CSV memakai penanda BOM agar huruf beraksen dan tanda baca Indonesia tidak rusak saat '
     'dibuka di Microsoft Excel.')

h2('12.4  Keamanan yang ditambahkan')
table(['Kendali', 'Ketentuan'], [
    ['Pembatas percobaan login', '5 percobaan gagal per akun dan 20 per alamat IP dalam 10 menit; pesan menyebut sisa percobaan'],
    ['Ganti kata sandi mandiri', 'Setiap pengguna dapat mengganti sandi lewat tombol "Sandi"; sandi baru minimal 8 karakter'],
    ['Pencabutan sesi', 'Setelah ganti sandi, seluruh sesi lain milik pengguna tersebut diputus'],
    ['Pembersihan sesi', 'Sesi kedaluwarsa dihapus otomatis setiap kali ada login'],
    ['Audit log', 'Halaman khusus administrator: waktu, pengguna, aksi, entitas, rincian, alamat IP'],
    ['Kunci per akun', 'Penguncian tidak ikut memblokir pengguna lain di jaringan yang sama'],
], widths=[4.2, 11.2], sz=8.4)

h2('12.5  Endpoint baru')
table(['Method', 'Endpoint', 'Fungsi'], [
    ['GET', '/api/portal', 'Ringkasan wali murid'],
    ['GET', '/api/settings', 'Baca identitas sekolah'],
    ['PUT', '/api/settings', 'Simpan pengaturan (admin, kepala sekolah)'],
    ['GET', '/api/system', 'Statistik sistem dan daftar akun'],
    ['GET', '/api/export?resource=&q=&t=', 'Ekspor CSV'],
    ['GET', '/api/backup?t=', 'Unduh basis data'],
    ['POST', '/api/import/preview', 'Pratinjau berkas Excel/CSV'],
    ['POST', '/api/import/run', 'Jalankan impor'],
    ['GET', '/api/import/template?resource=', 'Unduh templat .xlsx'],
    ['POST', '/api/wa/prepare', 'Susun pesan WhatsApp dan catat ke outbox'],
    ['GET', '/api/paylink?invoice_id=', 'Tautan bayar publik untuk satu tagihan'],
    ['GET', '/api/library/summary', 'Ringkasan perpustakaan'],
    ['GET', '/api/canteen/summary', 'Ringkasan kantin'],
    ['POST', '/api/auth/2fa/setup|enable|disable', 'Kelola verifikasi dua langkah'],
    ['POST', '/api/r/payment_requests/{id}/verify', 'Verifikasi konfirmasi bayar daring'],
    ['GET/POST', '/api/public/invoice · /api/public/pay-request', 'Halaman bayar tanpa login'],
    ['POST', '/api/auth/change-password', 'Ganti kata sandi'],
    ['POST', '/api/admin/cleanup-sessions', 'Hapus sesi kedaluwarsa'],
], widths=[2.0, 6.4, 7.0], sz=8.2)

h2('12.6  Hasil pengujian')
body('17 skenario baru diuji otomatis pada versi 1.1 (portal, hak akses wali, ekspor, backup, '
     'pembatas login, ganti sandi, pengaturan, sistem) dan 28 skenario versi 1.0 dijalankan ulang. '
     'Hasil: 45 lulus, 0 gagal. Antarmuka diuji dengan peramban headless pada 9 layar termasuk '
     'tampilan ponsel, tanpa galat konsol.')

h2('12.7  Yang masih terbuka')
for x in ['Butir-butir di bawah ini adalah daftar terbuka pada versi 1.2. Ketiga butir pertama '
          'sudah dikerjakan pada versi 1.3 (lihat bab 13); daftar ini dipertahankan sebagai jejak.',
          'Payment gateway otomatis — SELESAI di v1.3, menunggu kunci merchant sekolah.',
          'WhatsApp Business API resmi — SELESAI di v1.3 (driver meta), menunggu akun Meta sekolah.',
          'Pencadangan terjadwal — SELESAI di v1.3 (tugas harian + skrip cron).',
          'Aplikasi ponsel khusus orang tua (versi web sudah responsif).',
          'Multi-cabang dan pangkalan data PostgreSQL.']:
    bullet(x)

pb()


h2('12.8  Impor data dari Excel')
body('Penambahan murid, buku, atau barang tidak lagi diketik satu per satu. Setiap tabel memiliki '
     'tombol Impor: unggah berkas .xlsx atau .csv, sistem membaca baris judul, mencocokkan nama '
     'kolom dengan formulir, lalu menampilkan pratinjau sebelum apa pun disimpan.')
table(['Langkah', 'Yang dilakukan sistem'], [
    ['Pilih berkas', 'Menerima .xlsx (dibaca langsung tanpa pustaka tambahan) atau .csv dengan pemisah koma, titik koma, maupun tab'],
    ['Pencocokan kolom', 'Judul "Nama Lengkap" maupun "full_name" sama-sama dikenali; kolom asing dilaporkan dan dilewati'],
    ['Terjemahan nilai', 'Nama program, kelas, atau buku diubah menjadi id; angka dan tanggal dinormalkan (15/03/2022 atau 2022-03-15)'],
    ['Pratinjau', 'Enam baris pertama ditampilkan beserta jumlah total baris'],
    ['Eksekusi', 'Baris yang gagal dilaporkan per nomor baris tanpa menghentikan baris lain; hasil dicatat di log impor'],
], widths=[3.8, 11.6], sz=8.4)
body('Tersedia juga tombol "Unduh templat" yang menghasilkan berkas .xlsx berisi judul kolom yang '
     'sudah sesuai formulir, sehingga operator cukup mengisi baris di bawahnya.')

h2('12.9  Notifikasi WhatsApp')
body('Pesan disusun dari templat sekolah dengan placeholder yang diisi otomatis: nama wali, nama '
     'anak, periode, dan nominal. Tersedia pada setiap tagihan ("WA" pengingat) dan setiap '
     'penerimaan ("WA" kuitansi). Tombol Buka WhatsApp membuka aplikasi dengan teks yang sudah '
     'terisi, sehingga petugas hanya menekan kirim. Setiap pesan tercatat di Outbox WhatsApp '
     'beserta waktu, nomor, dan jenisnya.')
note('Pengiriman memakai tautan wa.me, bukan server WhatsApp Business API. Artinya pesan tetap '
     'dikirim dari nomor petugas dan tidak ada biaya per pesan. Bila kelak beralih ke API resmi, '
     'tabel outbox sudah menyediakan tempat pencatatannya.')

h2('12.10  Pembayaran daring dan halaman publik')
body('Bendahara dapat membagikan tautan unik per tagihan. Halaman /bayar menampilkan sisa tagihan, '
     'nomor rekening sekolah, dan formulir konfirmasi berisi nominal, nama pengirim, nomor WhatsApp, '
     'serta unggahan bukti transfer. Halaman ini tidak memerlukan login dan hanya menampilkan satu '
     'tagihan, dengan nama murid disamarkan.')
table(['Kendali', 'Ketentuan'], [
    ['Tautan', 'Memuat kode HMAC dari nomor tagihan; kode salah menghasilkan 404, bukan data'],
    ['Data yang tampil', 'Nama murid disamarkan (Adiba W.), tanpa alamat, tanpa data murid lain'],
    ['Bukti transfer', 'Disimpan di folder unggahan dengan nama acak, maksimal 3 MB, tidak terindeks mesin pencari'],
    ['Verifikasi', 'Bendahara menekan verifikasi; sistem membuat kuitansi resmi, memperbarui tagihan, dan menjurnal otomatis'],
    ['Penolakan', 'Konfirmasi dapat ditolak dengan catatan; riwayatnya tetap tersimpan'],
], widths=[3.6, 11.8], sz=8.4)

h2('12.11  Verifikasi dua langkah (2FA)')
body('Akun administrator dan bendahara dapat mengaktifkan kode 6 digit berbasis waktu (TOTP) yang '
     'kompatibel dengan Google Authenticator, Authy, dan Microsoft Authenticator. Saat aktivasi, '
     'sistem menampilkan kunci rahasia untuk dimasukkan manual serta enam kode pemulihan sekali pakai. '
     'Menonaktifkan 2FA memerlukan kata sandi.')
note('Kunci ditampilkan sebagai teks, bukan kode QR, karena SIMS sengaja tidak memakai pustaka '
     'pihak ketiga. Aplikasi autentikator mana pun dapat menerima kunci yang diketik manual.')

h2('12.12  Perpustakaan dan kantin')
table(['Modul', 'Isi', 'Perilaku otomatis'], [
    ['Perpustakaan', 'Data buku dan eksemplar, peminjaman, pengembalian, denda keterlambatan',
     'Jumlah tersedia berkurang saat dipinjam dan pulih saat dikembalikan; keterlambatan dihitung dari tanggal acuan'],
    ['Kantin & Saldo', 'Produk, penjualan tunai/saldo, top up saldo murid',
     'Stok berkurang, saldo murid terpotong, dan jurnal pendapatan kantin terbentuk pada setiap transaksi'],
], widths=[3.4, 6.6, 5.4], sz=8.4)
body('Keduanya memiliki halaman ringkasan: pustaka menampilkan jumlah judul, peminjaman aktif, '
     'keterlambatan, dan peminjam teraktif; kantin menampilkan omzet hari ini dan bulan berjalan, '
     'saldo murid yang masih dititipkan, produk terlaris, tren 14 hari, serta daftar yang perlu restok.')

h2('12.13  Keamanan dan akun')
table(['Kendali', 'Ketentuan'], [
    ['Wajib ganti sandi', 'Akun dengan kata sandi sementara dipaksa mengganti sandi saat masuk; jendela tidak dapat ditutup'],
    ['Reset sandi oleh admin', 'Administrator menyetel ulang sandi; semua sesi lama akun tersebut diputus'],
    ['Pembatas login', '5 percobaan per akun, 20 per alamat IP, jendela 10 menit'],
    ['Audit', 'Impor, verifikasi pembayaran, reset sandi, dan pengiriman WhatsApp tercatat di audit log'],
], widths=[4.2, 11.2], sz=8.4)

h2('12.14  Dampak pada angka')
body('Penjualan kantin kini dijurnal, sehingga pendapatan tahun berjalan naik dari Rp263,3 juta '
     'menjadi Rp265,6 juta dan surplus dari Rp92,0 juta menjadi Rp94,2 juta. Neraca saldo tetap '
     'seimbang. Saldo titipan murid dicatat sebagai kewajiban (akun 2350), bukan pendapatan, '
     'sehingga uang yang belum dibelanjakan tidak dihitung sebagai omzet.')

h2('12.15  Hasil pengujian versi 1.2')
body('31 skenario baru diuji otomatis: impor CSV dan XLSX, pratinjau kolom, penolakan data tidak '
     'lengkap, peminjaman dan pengembalian buku, penjualan kantin beserta stok dan saldo, jurnal '
     'kantin, halaman bayar publik dan token salah, verifikasi pembayaran, penyusunan pesan '
     'WhatsApp, aktivasi 2FA beserta penolakan kode salah, dan kewajiban ganti sandi. Hasilnya '
     '31 lulus, 0 gagal. Tiga rangkaian uji versi sebelumnya (28 dan 17 skenario) dijalankan ulang '
     'dan tetap lulus, sehingga keseluruhan 76 skenario hijau.')

# ---------------- 13 (v1.3)
# ---------------- 13 (v1.3)
h1('13.  INTEGRASI, PENJADWAL, DAN RAPOR MASSAL (VERSI 1.3)')

body('Versi 1.3 menutup tujuh pekerjaan yang pada versi sebelumnya masih terbuka: impor nilai '
     'rapor massal, pengumuman berjadwal, WhatsApp API resmi, payment gateway, kode QR untuk '
     'verifikasi dua langkah, pencadangan terjadwal, dan paket penempatan di server. '
     'Prinsipnya tetap: sistem harus berfungsi penuh tanpa akun pihak ketiga, dan meningkat '
     'kemampuannya begitu kunci API tersedia.')

h2('13.1  Rapor massal dan matriks capaian')
body('Guru tidak lagi mengisi nilai satu per satu. Berkas Excel bentuk pivot — satu baris per '
     'murid (NIS) dan satu kolom per tujuan pembelajaran — diunggah lewat menu Akademik → Rapor '
     'Kelas. Sistem mempratinjau hasil pemetaan, menandai baris yang gagal beserta alasannya '
     '(misalnya "NIS AM99999 tidak ditemukan"), lalu menyimpan dengan aman: indeks unik '
     '(murid, tujuan pembelajaran, semester) membuat impor ulang memperbarui nilai lama, bukan '
     'menggandakannya.')
body('Setelah nilai masuk, satu perintah menyusun narasi seluruh kelas. Narasi dibangun dari pola '
     'capaian: indikator yang paling sering muncul menjadi kekuatan, yang paling jarang menjadi '
     'saran perbaikan, dan kalimat penutup memuat harapan serta doa. Hasilnya dapat disunting '
     'guru sebelum dicetak. Halaman Rapor Kelas juga menampilkan matriks capaian seluruh murid '
     'sehingga wali kelas melihat sebaran BB, MB, BSH, dan BSB dalam satu layar.')

h2('13.2  Antrean dan driver WhatsApp')
body('Setiap pesan yang disusun sistem (tagihan, kuitansi, pengingat, pengumuman) masuk ke tabel '
     'wa_outbox dengan status siap, terkirim, atau gagal. Halaman CMS → Antrean WhatsApp '
     'menampilkan jumlah per status, pesan yang menunggu, pesan gagal beserta pesan galat, dan '
     'tombol kirim ulang.')
body('Empat driver tersedia dan dapat diganti tanpa mengubah kode lain: manual (membuka tautan '
     'wa.me di peramban petugas), Fonnte, Wablas, dan WhatsApp Cloud API resmi dari Meta. Pada '
     'mode manual, sistem tidak berpura-pura mengirim: pesan tetap di antrean dengan keterangan '
     '"mode manual — n pesan menunggu dikirim tangan".')

h2('13.3  Payment gateway dan webhook')
body('Tagihan dapat dibuatkan nomor Virtual Account atau QRIS lewat Midtrans atau Xendit dari '
     'tombol "Tagih" pada tabel tagihan. Bila gateway belum diaktifkan, sistem menampilkan '
     'instruksi transfer manual ke rekening sekolah — bukan galat.')
body('Webhook publik /api/public/pg/callback memverifikasi tanda tangan sebelum memproses: '
     'sha512 dari order_id + status_code + gross_amount + server_key untuk Midtrans, dan header '
     'x-callback-token untuk Xendit. Permintaan tanpa tanda tangan sah ditolak dengan kode 401. '
     'Callback yang sah membuat kuitansi, memperbarui paid_amount tagihan, dan menjurnal kas — '
     'sama seperti verifikasi manual oleh bendahara.')

h2('13.4  Penjadwal tugas')
body('Lima tugas berjalan di latar belakang dan mencatat setiap eksekusi ke tabel job_runs: '
     'penerbitan pengumuman berjadwal (10 menit), pengiriman antrean WhatsApp (5 menit), '
     'pengingat tagihan jatuh tempo (12 jam), pembersihan sesi kedaluwarsa (60 menit), dan '
     'pencadangan basis data harian dengan rotasi empat belas berkas (24 jam). Administrator '
     'dapat menjalankan semuanya seketika dari menu Sistem & Backup; tombol itu memaksa '
     'eksekusi tanpa menunggu interval.')

h2('13.5  Verifikasi dua langkah dengan kode QR')
body('Kode QR untuk aplikasi autentikator kini dibuat di dalam server memakai pustaka segno yang '
     'disertakan pada folder vendor (lisensi BSD). Tidak ada gambar yang diambil dari internet, '
     'sehingga pendaftaran 2FA tetap berjalan pada jaringan sekolah yang terbatas.')

h2('13.6  Konfigurasi tanpa menyentuh kode')
body('Seluruh kredensial dapat diisi dari menu Pengaturan → Integrasi atau lewat variabel '
     'lingkungan. Variabel lingkungan menang atas basis data, sehingga kunci produksi tidak ikut '
     'tercadang bersama data. Kunci yang ditampilkan di layar selalu disamarkan.')

table(['Variabel', 'Kegunaan'], [
    ['SIMS_WA_DRIVER', 'manual | fonnte | wablas | meta'],
    ['SIMS_WA_TOKEN / SENDER / ENDPOINT', 'token perangkat, nomor pengirim, domain Wablas'],
    ['SIMS_PG_DRIVER / MODE', 'manual | midtrans | xendit; sandbox | production'],
    ['SIMS_PG_SERVER_KEY', 'kunci server gateway (rahasia)'],
    ['SIMS_DB', 'lokasi basis data alternatif'],
], widths=[5.6, 9.8], sz=8.4)

h2('13.7  Paket repo dan penempatan')
body('Folder sims kini berupa repositori git siap dorong ke GitHub/GitLab: dua commit awal dan '
     'tag v1.3.0, berkas .gitignore yang menahan sims.db, unggahan, cadangan, dan .env, '
     'Dockerfile beserta docker-compose, unit systemd, konfigurasi Nginx dengan HTTPS dan '
     'pembatas percobaan login, skrip deploy dan pencadangan, Makefile, kontrak API openapi.yaml, '
     'serta CI GitHub Actions yang menjalankan seluruh uji pada setiap dorongan.')

table(['Berkas', 'Isi'], [
    ['deploy/deploy.sh', 'salin berkas, siapkan basis data, pasang systemd, cek /api/health'],
    ['deploy/backup.sh', 'cadangan SQLite daring + unggahan, rotasi 30 hari, untuk cron'],
    ['deploy/nginx.conf', 'HTTPS, header keamanan, batas 12 permintaan login/menit, batas unggah 8 MB'],
    ['Dockerfile + compose', 'image python:3.12-slim, pengguna non-root, volume data, healthcheck'],
    ['tests/run_all.py', 'basis data sementara, server port acak, 94 asersi'],
    ['docs/DEPLOY.md', 'tiga jalur penempatan dan langkah setelah aplikasi hidup'],
], widths=[4.4, 11.0], sz=8.4)

h2('13.8  Hasil pengujian versi 1.3')
body('Empat rangkaian uji dijalankan pada basis data sementara agar data kerja tidak tersentuh: '
     'inti 28 asersi, portal 17, fitur 31, dan operasional 18 — seluruhnya lulus. Uji operasional '
     'membuktikan antara lain: pengaturan integrasi menolak peran bendahara (403) dan menyamarkan '
     'kunci; tombol jalankan semua memicu kelima tugas dan menghasilkan berkas cadangan; antrean '
     'WhatsApp pada mode manual menyisakan pesan dengan keterangan yang benar; impor pivot '
     'menyimpan 12 nilai dan melaporkan 1 NIS gagal; narasi tersusun untuk 14 murid; matriks '
     'kelas menghitung BB 13, MB 47, BSH 143, BSB 63; kode QR 2FA terbentuk; dan webhook tanpa '
     'tanda tangan ditolak 401.')

h2('13.9  Yang masih memerlukan akun pihak ketiga')
body('Tiga hal tidak dapat diselesaikan dari dalam aplikasi karena memerlukan persetujuan pihak '
     'lain: (1) pengiriman WhatsApp resmi memerlukan akun WhatsApp Business API yang didaftarkan '
     'sekolah ke Meta; (2) penerimaan dana lewat gateway memerlukan akun merchant Midtrans atau '
     'Xendit yang terverifikasi beserta kunci server; (3) domain, DNS, sertifikat HTTPS, dan '
     'pembukaan port dikerjakan di sisi penyedia server. Selama ketiganya belum ada, sistem tetap '
     'berjalan penuh pada mode manual tanpa kehilangan data.')

# ---------------- 14
h1('14.  LAMPIRAN: AKUN DEMO DAN API')
h2('14.1  Akun demo')
table(['Username', 'Peran', 'Yang bisa dilihat'], [
    ['admin', 'Administrator Sistem', 'Seluruh modul dan seluruh operasi'],
    ['kepsek', 'Kepala Sekolah', 'Seluruh modul, tanpa manajemen akun pengguna'],
    ['bendahara', 'Bendahara', 'Keuangan, inventaris, master data'],
    ['akademik', 'Admin Akademik', 'Master data, akademik, CRM, CMS'],
    ['ustadzah', 'Ustadzah', 'Akademik dan data murid kelasnya'],
    ['hrd', 'HRD & Umum', 'Kepegawaian, payroll, CRM, CMS, inventaris'],
    ['inventaris', 'Petugas Inventaris', 'Inventaris dan aset saja'],
    ['orangtua', 'Orang Tua', 'Dashboard ringkas'],
], widths=[2.6, 4.0, 8.8], sz=8.4)
body('Kata sandi seluruh akun demo: Almultazam2027! — wajib diganti sebelum dipakai sungguhan.', sz=9, italic=True)

h2('14.2  Endpoint utama')
table(['Method', 'Endpoint', 'Fungsi'], [
    ['POST', '/api/auth/login', 'Masuk, menghasilkan token'],
    ['POST', '/api/auth/logout', 'Keluar, mencabut token'],
    ['GET', '/api/me', 'Profil, menu, dan manifest formulir sesuai peran'],
    ['GET', '/api/dashboard', 'Seluruh indikator dashboard'],
    ['GET', '/api/r/{resource}', 'Daftar dengan pencarian, filter, urut, dan halaman'],
    ['GET', '/api/r/{resource}/{id}', 'Satu baris'],
    ['POST', '/api/r/{resource}', 'Tambah data'],
    ['PUT', '/api/r/{resource}/{id}', 'Ubah data'],
    ['DELETE', '/api/r/{resource}/{id}', 'Hapus data'],
    ['POST', '/api/r/leads/{id}/convert', 'Ubah calon murid menjadi murid'],
    ['POST', '/api/hr/payroll/run', 'Jalankan payroll satu periode'],
    ['GET', '/api/finance/pl', 'Laba rugi rentang tanggal'],
    ['GET', '/api/finance/trial-balance', 'Neraca saldo'],
    ['GET', '/api/finance/aging', 'Umur piutang'],
    ['GET', '/api/finance/journal?id=', 'Satu jurnal beserta barisnya'],
    ['GET', '/api/hr/payroll?period=', 'Rekap payroll satu periode'],
    ['GET', '/api/reports/attendance', 'Rekap kehadiran per kelas'],
    ['GET', '/api/reports/student?id=', 'Berkas lengkap satu murid'],
    ['GET', '/api/reports/rapor', 'Rapor naratif satu murid (v1.3)'],
    ['GET', '/api/reports/rapor-kelas', 'Matriks capaian satu kelas (v1.3)'],
    ['POST', '/api/reports/rapor/generate', 'Susun narasi rapor satu kelas (v1.3)'],
    ['POST', '/api/reports/assess-bulk/run', 'Impor nilai pivot (v1.3)'],
    ['GET', '/api/wa/queue', 'Antrean WhatsApp (v1.3)'],
    ['POST', '/api/wa/dispatch', 'Kirim antrean memakai driver aktif (v1.3)'],
    ['GET', '/api/integrations', 'Status WhatsApp & gateway, kunci disamarkan (v1.3)'],
    ['GET', '/api/jobs', 'Tugas terjadwal dan riwayatnya (v1.3)'],
    ['POST', '/api/jobs/run', 'Jalankan tugas seketika (v1.3)'],
    ['POST', '/api/r/invoices/{id}/charge', 'Buat VA/QRIS lewat gateway (v1.3)'],
    ['POST', '/api/public/pg/callback', 'Webhook gateway, verifikasi tanda tangan (v1.3)'],
    ['GET', '/api/audit', 'Audit log (khusus administrator)'],
], widths=[2.0, 6.6, 6.8], sz=8.0)

h2('14.3  Data contoh yang terpasang')
table(['Data', 'Jumlah'], [
    ['Murid aktif', '96 (Kindergarten 40, Toddler 20, TPQ 36)'],
    ['Orang tua / wali', '192'], ['Pegawai', '14'], ['Kelas', '7'],
    ['Catatan kehadiran', '6.144'], ['Asesmen TP', '1.824'], ['Setoran tahfidz', '384'],
    ['Tagihan & kuitansi', '384 tagihan, 334 kuitansi'], ['Jurnal', '40+ dengan total debit = kredit'],
    ['Barang inventaris', '30 jenis dengan 80+ mutasi'], ['Calon murid', '64 dengan 130 aktivitas'],
], widths=[4.6, 10.8], sz=8.4)

doc.add_paragraph()
body('Dokumen ini mencatat keadaan sistem yang benar-benar berjalan. Angka pada bagian data contoh '
     'dihasilkan oleh seed.py dan dapat dibangun ulang kapan saja dengan hasil yang sama.', sz=9, italic=True)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.paragraph_format.space_before = Pt(14)
r = p.add_run('Mojokerto, ................................ 2026\n\n'
              'Disusun oleh:                                Disetujui oleh:\n\n\n'
              '(………………………………)                    (………………………………)')
r.font.size = Pt(9.5)

doc.save('/home/user/Blueprint_SIMS_AlMultazam_Montessori.docx')
print('saved blueprint SIMS')
