#!/usr/bin/env python3
"""Panduan Go-Live Website Al-Multazam Montessori"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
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


def step(n, t, sz=10):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(5); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.85); p.paragraph_format.first_line_indent = Cm(-0.85)
    r = p.add_run(f'{n}  '); r.bold = True; r.font.size = Pt(sz); r.font.color.rgb = GOLD
    r2 = p.add_run(t); r2.font.size = Pt(sz)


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


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def code(t):
    for line in t.strip('\n').split('\n'):
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Consolas'; r.font.size = Pt(8.4)
        r.font.color.rgb = RGBColor(0x24, 0x3B, 0x32)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------- COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('PANDUAN GO-LIVE WEBSITE'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(22); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('Domain · Hosting · Google Bisnisku · Google Search Console')
r.font.size = Pt(11); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('Paket teknis sudah disiapkan di dalam folder /website\n'
              'Dokumen ini adalah urutan pelaksanaannya.')
r.font.size = Pt(9.5); r.font.color.rgb = INK
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('Draf 1.0 · Desember 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- 0
h1('0.  BACA INI DULU: BATAS PERAN')
body('Ada dua jenis pekerjaan dalam go-live sebuah situs. Yang pertama bersifat teknis dan sudah '
     'diselesaikan. Yang kedua menuntut identitas, pembayaran, dan verifikasi pihak luar — itu hanya '
     'bisa dilakukan oleh yayasan atau orang yang ditunjuk, bukan oleh penyusun dokumen ini.')

h2('Sudah selesai dan siap pakai')
table(['Berkas', 'Fungsi'], [
    ['index.html + 11 halaman lain', 'Seluruh isi situs, mandiri tanpa file eksternal'],
    ['robots.txt', 'Mengatur mesin pencari, menunjuk lokasi sitemap'],
    ['sitemap.xml', 'Daftar 12 halaman untuk Google'],
    ['site.webmanifest + 6 ikon', 'Memungkinkan situs dipasang di layar utama HP'],
    ['favicon.ico / 32 / 16 / apple-touch-icon', 'Ikon tab browser dan iOS'],
    ['404.html', 'Halaman ramah bila alamat salah, dengan tombol WhatsApp'],
    ['.htaccess', 'HTTPS paksa, kompresi, cache, header keamanan (Apache)'],
    ['Canonical, Open Graph, JSON-LD', 'Sudah tertanam di seluruh halaman'],
], widths=[6.4, 9.8], sz=8.6)

h2('Harus dilakukan sendiri — tidak bisa diwakilkan')
table(['Pekerjaan', 'Mengapa tidak bisa dilakukan otomatis'], [
    ['Membeli dan memiliki domain', 'Butuh pembayaran, KTP/badan hukum, dan akses akun registrar'],
    ['Membuka akun hosting', 'Butuh verifikasi identitas dan metode pembayaran'],
    ['Verifikasi Google Search Console', 'Butuh login akun Google milik yayasan'],
    ['Membuat Google Bisnisku', 'Butuh verifikasi alamat (video / kartu pos) dan foto lokasi asli'],
    ['Mengunggah berkas ke server', 'Butuh kredensial FTP/panel hosting'],
    ['Menyetujui isi dan foto', 'Butuh keputusan manusia atas nama lembaga'],
], widths=[5.6, 10.6], sz=8.6)
note('Dokumen ini tidak mengklaim situs sudah online. Situs masih berjalan di lingkungan pratinjau lokal. '
     'Bagian 3 sampai 7 adalah pekerjaan yang menunggu tindakan yayasan.', 'warn')

pb()

# ---------------- 1
h1('1.  CHECKLIST CEPAT')
table(['No', 'Langkah', 'Perkiraan waktu', 'Penanggung jawab'], [
    ['1', 'Putuskan nama domain', '1–2 hari', 'Pengurus yayasan'],
    ['2', 'Beli domain', '1 jam', 'Operator / admin'],
    ['3', 'Buka hosting & pasang SSL', '1 hari', 'Operator'],
    ['4', 'Ganti domain di berkas situs', '1 jam', 'Operator'],
    ['5', 'Unggah seluruh berkas', '1 jam', 'Operator'],
    ['6', 'Uji 8 titik pemeriksaan', '1 jam', 'Operator + kepala sekolah'],
    ['7', 'Daftar Google Search Console', '30 menit', 'Operator'],
    ['8', 'Kirim sitemap & minta indeks', '10 menit', 'Operator'],
    ['9', 'Buat Google Bisnisku', '2–3 hari (menunggu verifikasi)', 'Kepala sekolah'],
    ['10', 'Unggah 10 foto lokasi & program', '1 hari', 'Kepala sekolah'],
    ['11', 'Aktifkan WhatsApp Business', '1 jam', 'Admin'],
    ['12', 'Pasang Analytics (opsional)', '30 menit', 'Operator'],
], widths=[1.2, 6.4, 4.6, 4.0], sz=8.6)
body('Total waktu kalender yang realistis: 10–14 hari kerja, dan sebagian besar habis untuk menunggu '
     'verifikasi Google, bukan untuk pekerjaan teknis.', sz=9, italic=True)

pb()

# ---------------- 2
h1('2.  MEMILIH NAMA DOMAIN')
h2('2.1  Tiga pilihan yang realistis')
table(['Pilihan', 'Contoh', 'Kelebihan', 'Kekurangan', 'Biaya/tahun'], [
    ['Domain .sch.id', 'almultazammontessori.sch.id',
     'Paling kredibel untuk sekolah, dipercaya orang tua',
     'Wajib surat resmi yayasan + rekomendasi Dinas Pendidikan; proses 3–14 hari',
     '± Rp200.000'],
    ['Domain .id umum', 'almultazammontessori.id',
     'Bisa dibeli hari ini, singkat, nasional',
     'Tidak menandakan status sekolah',
     '± Rp250.000'],
    ['Domain .com', 'almultazammontessori.com',
     'Murah, bebas, mudah diingat',
     'Persaingan nama lebih ketat',
     '± Rp180.000'],
], widths=[3.0, 3.4, 3.4, 4.4, 2.0], sz=8.0)

h2('2.2  Rekomendasi')
body('Untuk lembaga pendidikan, .sch.id adalah pilihan terbaik karena langsung memberi sinyal resmi kepada '
     'orang tua dan membantu peringkat pencarian lokal. Namun prosesnya bergantung pada surat dari Dinas '
     'Pendidikan, yang baru bisa terbit setelah NPSN keluar.')
body('Karena itu urutan yang disarankan:')
step('a.', 'Beli almultazammontessori.id sekarang sebagai alamat resmi yang langsung bisa dipakai.')
step('b.', 'Setelah NPSN terbit, ajukan almultazammontessori.sch.id dan arahkan domain .id ke sana dengan '
           'pengalihan permanen (301), sehingga tautan lama tetap hidup.')
note('Hindari tanda hubung berlebih dan angka. "almultazammontessori" tanpa pemisah paling mudah '
     'diucapkan lewat telepon dan diketik ulang oleh orang tua.')

h2('2.3  Registrar yang lazim dipakai di Indonesia')
table(['Registrar', 'Catatan'], [
    ['Rumahweb', 'Registrar .id resmi, panel mudah, dukungan bahasa Indonesia'],
    ['Niagahoster', 'Sering ada paket domain + hosting, cocok bila sekalian sewa hosting'],
    ['IDwebhost', 'Alternatif lokal dengan harga kompetitif'],
    ['Cloudflare Registrar', 'Harga kulakan tanpa markup, tapi butuh kartu kredit/kredit internasional'],
], widths=[4.4, 11.8], sz=8.6)
note('Penting: daftarkan domain atas nama yayasan, bukan atas nama pribadi operator. Bila operator '
     'berganti, domain tetap milik lembaga. Simpan email pemulihan di akun resmi yayasan.', 'warn')

pb()

# ---------------- 3
h1('3.  HOSTING DAN SSL')
h2('3.1  Dua jalur')
table(['Jalur', 'Cocok untuk', 'Biaya', 'Cara unggah'], [
    ['Shared hosting cPanel', 'Pemula, butuh email @domain sekaligus, dukungan lokal',
     'Rp300.000 – 700.000 / tahun', 'File Manager: unggah ZIP lalu Extract'],
    ['Cloudflare Pages', 'Situs statis seperti ini, gratis, HTTPS otomatis',
     'Gratis', 'Hubungkan repositori Git atau unggah folder lewat dasbor'],
    ['Netlify / Vercel', 'Sama seperti di atas, alternatif', 'Gratis untuk skala ini',
     'Seret-lepas folder ke dasbor'],
], widths=[3.6, 5.0, 3.4, 4.2], sz=8.4)

h2('3.2  Rekomendasi praktis')
body('Situs ini seluruhnya statis — tanpa basis data, tanpa PHP. Cloudflare Pages atau Netlify akan '
     'menjalankannya gratis, cepat, dan otomatis memberi sertifikat HTTPS. Pilih shared hosting cPanel '
     'hanya bila yayasan juga membutuhkan email @almultazammontessori.id dan lebih nyaman dengan panel '
     'berbahasa Indonesia.')
note('Bila memakai Cloudflare Pages atau Netlify, berkas .htaccess tidak berpengaruh karena bukan server '
     'Apache. Pengalihan HTTPS tetap berjalan otomatis. Untuk aturan cache dan header keamanan, gunakan '
     'menu _headers pada Netlify atau Rules pada Cloudflare.')

h2('3.3  Setelah hosting aktif')
step('1.', 'Arahkan domain ke hosting: ganti nameserver, atau tambahkan record A/CNAME sesuai petunjuk hosting.')
step('2.', 'Tunggu propagasi DNS 1–24 jam. Selama masa ini situs bisa belum terbuka dari semua jaringan.')
step('3.', 'Aktifkan SSL. Di cPanel gunakan AutoSSL (Let\'s Encrypt, gratis). Di Cloudflare aktifkan '
           'Universal SSL dan mode Full (strict) setelah sertifikat origin terpasang.')
step('4.', 'Pastikan http:// otomatis berubah menjadi https:// dan www dialihkan ke tanpa-www.')

pb()

# ---------------- 4
h1('4.  MENYESUAIKAN DAN MENGUNGGAH BERKAS')
h2('4.1  Ganti domain placeholder')
body('Seluruh berkas saat ini memakai domain contoh https://almultazammontessori.sch.id. Domain ini harus '
     'diganti dengan domain yang benar-benar dibeli, pada tiga tempat:')

table(['Berkas', 'Yang diganti'], [
    ['Seluruh 12 halaman .html', 'Tautan canonical, og:url, dan blok JSON-LD'],
    ['sitemap.xml', 'Alamat <loc> pada 12 entri'],
    ['robots.txt', 'Baris Sitemap:'],
], widths=[6.0, 10.2], sz=8.6)

body('Cara termudah: minta operator menjalankan penggantian teks menyeluruh (find and replace) dari '
     'alamat lama ke alamat baru di seluruh folder. Bila memakai skrip pembangun yang sama, cukup ubah '
     'satu baris DOMAIN di scripts/build_golive.py lalu jalankan ulang — semua berkas ikut diperbarui.', sz=9)

h2('4.2  Unggah')
step('1.', 'Buat satu berkas ZIP dari isi folder website, bukan folder website-nya.')
step('2.', 'Masuk cPanel → File Manager → public_html.')
step('3.', 'Unggah ZIP, klik kanan, pilih Extract.')
step('4.', 'Pastikan index.html berada langsung di dalam public_html, bukan di dalam subfolder.')
step('5.', 'Hapus berkas ZIP setelah ekstraksi.')
step('6.', 'Aktifkan opsi "Show Hidden Files" dan pastikan .htaccess benar-benar terunggah — berkas '
           'berawalan titik sering terlewat.')

h2('4.3  Delapan titik pemeriksaan sebelum diumumkan')
table(['No', 'Yang diperiksa', 'Cara memeriksa', 'Standar lulus'], [
    ['1', 'Halaman utama terbuka', 'Ketik domain di browser', 'Muncul, lambang sekolah tampil'],
    ['2', 'HTTPS aktif', 'Lihat ikon gembok', 'Tidak ada peringatan keamanan'],
    ['3', 'WhatsApp berfungsi', 'Klik tombol di HP', 'Membuka obrolan ke 0856-7300-519'],
    ['4', 'Semua menu terbuka', 'Coba ke-12 halaman', 'Tidak ada halaman 404'],
    ['5', 'Sitemap terbaca', 'Buka /sitemap.xml', 'Tampil sebagai daftar URL'],
    ['6', 'robots.txt terbaca', 'Buka /robots.txt', 'Tampil sebagai teks biasa'],
    ['7', 'Halaman 404', 'Buka /halaman-ngawur', 'Muncul halaman 404 berhias, bukan galat server'],
    ['8', 'Tampilan HP', 'Buka di ponsel', 'Tidak ada teks terpotong atau geser ke samping'],
], widths=[1.2, 4.0, 5.4, 5.6], sz=8.2)

pb()

# ---------------- 5
h1('5.  GOOGLE SEARCH CONSOLE')
body('Search Console memberi tahu apakah situs sudah terbaca Google, kata kunci apa yang mendatangkan '
     'pengunjung, dan bila ada halaman bermasalah. Gratis dan wajib dipasang.')

h2('5.1  Langkah')
step('1.', 'Buka search.google.com/search-console dengan akun Google resmi yayasan — bukan akun pribadi '
           'yang bisa hilang.')
step('2.', 'Pilih jenis properti "Domain" (bukan "URL prefix"). Jenis ini mencakup http, https, dan www '
           'sekaligus.')
step('3.', 'Google memberi satu nilai TXT untuk DNS. Masuk ke pengelola DNS domain, tambahkan record TXT '
           'dengan nama @ dan nilai tersebut. Tunggu 10–30 menit lalu klik Verifikasi.')
step('4.', 'Alternatif tanpa akses DNS: unduh berkas HTML verifikasi dari Google, unggah ke public_html, '
           'lalu klik Verifikasi.')
step('5.', 'Setelah terverifikasi, buka menu Sitemaps, isi "sitemap.xml", klik Kirim.')
step('6.', 'Buka menu URL Inspection, tempel alamat halaman utama, klik Request Indexing.')
step('7.', 'Ulangi permintaan indeks untuk halaman program dan biaya — dua halaman yang paling dicari '
           'orang tua.')

h2('5.2  Yang wajar terjadi')
table(['Waktu', 'Kondisi normal'], [
    ['Hari 1–3', 'Status "URL is on Google" bisa belum muncul; ini normal'],
    ['Minggu 1', 'Halaman mulai terindeks, impresi masih sangat sedikit'],
    ['Minggu 2–4', 'Pencarian nama sekolah mulai menghasilkan klik'],
    ['Bulan 2–3', 'Kata kunci seperti "TK Montessori Mojokerto" mulai masuk'],
    ['Bulan 4–6', 'Posisi stabil, lalu naik bila blog diisi rutin'],
], widths=[3.4, 12.8], sz=8.6)

h2('5.3  Kesalahan yang sering terjadi')
for x in ['Mengirim sitemap padahal domain di dalamnya masih alamat placeholder — Google akan menolak '
          'seluruh entri.',
          'Memakai properti "URL prefix" lalu bingung karena http dan www dianggap situs berbeda.',
          'Memverifikasi dengan akun pribadi guru yang kemudian lupa kata sandi.',
          'Menunggu indeks tanpa mencari tahu kenapa; periksa menu Pages untuk melihat alasan penolakan.']:
    bullet(x)

pb()

# ---------------- 6
h1('6.  GOOGLE BISNISKU (GOOGLE BUSINESS PROFILE)')
body('Ini bukan situs, melainkan kartu identitas sekolah di Google Maps dan hasil pencarian. Bagi sekolah '
     'di kota kabupaten, sumber murid baru paling besar justru datang dari sini — orang tua mencari '
     '"TK dekat saya" lalu menghubungi lewat tombol telepon atau rute.')
note('Google Bisnisku membutuhkan alamat fisik yang bisa diverifikasi. Bila sekolah belum memiliki '
     'bangunan siap, tunggu sampai tempatnya ada. Verifikasi dengan video menuntut perekaman lokasi, '
     'papan nama, dan peralatan di dalam ruangan secara nyata.', 'warn')

h2('6.1  Langkah')
step('1.', 'Buka business.google.com, masuk dengan akun Google resmi yayasan.')
step('2.', 'Isi nama usaha: TK Al-Multazam Islamic Montessori School. Gunakan nama yang sama persis '
           'dengan yang tertulis di papan nama dan di situs.')
step('3.', 'Kategori utama: Preschool. Kategori tambahan: Islamic school, Day care center, '
           'Religious school.')
step('4.', 'Alamat: Jl. Raya Kepuhanyar No. 24, Mojoanyar, Kabupaten Mojokerto, Jawa Timur 61364. '
           'Geser pin peta tepat di atas gerbang sekolah.')
step('5.', 'Tandai area layanan: Mojokerto, Mojoanyar, Sooko, Puri, Trowulan.')
step('6.', 'Nomor telepon: +62 856-7300-519. Situs: alamat domain yang sudah dibeli.')
step('7.', 'Jam buka: Senin–Jumat 07.15–11.30. Bila ada kelas sore, tambahkan sebagai jam khusus.')
step('8.', 'Verifikasi. Pilih video bila tersedia — siapkan rekaman berurutan: papan nama, jalan sekitar, '
           'gedung, ruang kelas berisi apparatus, dan bukti kepemilikan seperti surat yayasan.')
step('9.', 'Setelah terverifikasi, unggah foto (bagian 6.2) dan tulis deskripsi (bagian 6.3).')

h2('6.2  Sepuluh foto yang wajib ada')
table(['No', 'Foto', 'Catatan'], [
    ['1', 'Papan nama sekolah', 'Terbaca jelas, siang hari'],
    ['2', 'Tampak depan gedung', 'Menunjukkan akses masuk'],
    ['3', 'Ruang kelas Kindergarten', 'Rak apparatus tertata, bukan ruang kosong'],
    ['4', 'Area Practical Life', 'Sendok, tuang, menjahit — memperlihatkan metode'],
    ['5', 'Rak Sensorial', 'Menunjukkan kelengkapan alat'],
    ['6', 'Ruang Toddler', 'Lantai empuk, aman, rendah'],
    ['7', 'Kelas TPQ / area mengaji', 'Menunjukkan program unggulan'],
    ['8', 'Halaman bermain', 'Menunjukkan keamanan dan kebersihan'],
    ['9', 'Wajah ustadzah saat mendampingi', 'Dengan izin tertulis orang tua/wali'],
    ['10', 'Logo sekolah', 'Untuk foto profil'],
], widths=[1.2, 6.2, 8.8], sz=8.2)
note('Jangan memakai foto stok anak bule atau gambar hasil kecerdasan buatan. Orang tua langsung '
     'mengenali, dan kepercayaan justru rusak. Wajah murid hanya boleh diunggah dengan izin tertulis.')

pb()

h2('6.3  Deskripsi resmi (750 karakter, siap tempel)')
note('TK Al-Multazam Islamic Montessori School adalah taman kanak-kanak Islam dengan metode Montessori '
     'di Mojokerto, di bawah naungan Pondok Pesantren Al-Multazam yang berdiri sejak 1994. Kami menerima '
     'anak usia 1 sampai 6 tahun melalui tiga program: Toddler Class, TPQ Class, dan Kindergarten. '
     'Setiap kelas diampu maksimal 15 murid dengan satu hingga dua ustadzah, memakai apparatus Montessori '
     'lima area dan kurikulum 8 Stars: Tauhid, Adab, Fiqih, Sirah, Tahsin, Tahfidz, Trilingual, dan '
     'Montessori. Kegiatan berlangsung Senin sampai Jumat pukul 07.15 sampai 11.30, dilengkapi '
     'ekstrakurikuler berenang dan berkuda serta 17 kegiatan fieldtrip. Pendaftaran murid baru dibuka '
     'setiap tahun ajaran. Silakan hubungi kami melalui WhatsApp untuk informasi biaya dan jadwal '
     'kunjungan sekolah.')

h2('6.4  Setelah kartu terbit')
for x in ['Unggah 1–2 foto baru setiap bulan. Kartu yang aktif dipercaya lebih tinggi oleh Google.',
          'Tulis satu "Postingan" setiap pekan: agenda, prestasi, atau pengumuman PPDB.',
          'Minta ulasan kepada orang tua setelah kegiatan besar. Balas setiap ulasan dalam 2×24 jam, '
          'termasuk yang bernada negatif — balasan sopan terbaca oleh calon orang tua lain.',
          'Isi kolom tanya-jawab dengan lima pertanyaan yang paling sering masuk WhatsApp.',
          'Periksa menu Kinerja sebulan sekali: berapa panggilan, permintaan rute, dan kunjungan situs.']:
    bullet(x)

h1('7.  WHATSAPP BUSINESS DAN EMAIL')
h2('7.1  WhatsApp Business')
step('1.', 'Pasang aplikasi WhatsApp Business dengan nomor 0856-7300-519, atau nomor terpisah bila nomor '
           'itu sudah dipakai pribadi.')
step('2.', 'Isi profil: nama TK Al-Multazam Montessori, kategori Pendidikan, alamat, jam operasional, '
           'situs.')
step('3.', 'Buat katalog berisi tiga paket: biaya Toddler, biaya Kindergarten, biaya TPQ.')
step('4.', 'Siapkan lima balasan cepat untuk pertanyaan yang paling sering muncul.')
step('5.', 'Aktifkan label: Pendaftar Baru, Sudah Survei, Daftar, Selesai.')

h2('7.2  Email resmi')
body('Email almultazammojokerto@gmail.com sebaiknya diganti dengan alamat berdomain sendiri, misalnya '
     'info@almultazammontessori.id, agar terlihat setara dengan lembaga lain. Dua pilihan:')
table(['Pilihan', 'Biaya', 'Catatan'], [
    ['Email bawaan hosting cPanel', 'Termasuk paket hosting', 'Cukup untuk 3–5 akun, mudah disiapkan'],
    ['Google Workspace', '± Rp100.000 / pengguna / bulan', 'Gmail penuh, Drive, Kalender, rapi untuk tim'],
    ['Zoho Mail', 'Gratis untuk 5 pengguna (paket ringan)', 'Alternatif hemat, panel agak berbeda'],
], widths=[4.6, 4.2, 7.4], sz=8.6)

pb()

# ---------------- 8
h1('8.  PERKIRAAN BIAYA TAHUN PERTAMA')
table(['Pos', 'Estimasi', 'Keterangan'], [
    ['Domain .id (tahun 1)', 'Rp 250.000', 'Naik bila memilih .sch.id'],
    ['Hosting atau Cloudflare Pages', 'Rp 0 – 700.000', 'Nol bila memakai paket gratis'],
    ['SSL', 'Rp 0', 'Let\'s Encrypt / Cloudflare'],
    ['Email berdomain', 'Rp 0 – 1.200.000', 'Tergantung pilihan'],
    ['Google Bisnisku', 'Rp 0', 'Gratis'],
    ['Google Search Console', 'Rp 0', 'Gratis'],
    ['Jasa unggah (bila memakai teknisi)', 'Rp 150.000 – 400.000', 'Bisa dikerjakan sendiri'],
    ['TOTAL', 'Rp 400.000 – 2.550.000', 'Rata-rata realistis Rp700.000'],
], widths=[6.4, 4.4, 5.4], sz=8.6)
body('Perpanjangan tahun berikutnya hanya domain dan hosting, sekitar Rp250.000 – 950.000 per tahun.', sz=9)

h1('9.  PERAWATAN SETELAH ONLINE')
table(['Rutin', 'Kegiatan'], [
    ['Mingguan', 'Satu postingan Google Bisnisku; balas ulasan dan WhatsApp'],
    ['Bulanan', 'Periksa Kinerja di Search Console dan Google Bisnisku; unggah foto baru'],
    ['Per 3 bulan', 'Perbarui biaya dan jadwal PPDB bila berubah; tambah satu artikel blog'],
    ['Tahunan', 'Perbarui kalender akademik, perpanjang domain, perbarui tahun ajaran di seluruh halaman'],
    ['Bila ada perubahan', 'Ganti nomor telepon atau alamat di situs, Google Bisnisku, dan brosur '
                          'secara bersamaan — data yang berbeda antar kanal membingungkan Google'],
], widths=[3.4, 12.8], sz=8.6)

h1('10.  LAMPIRAN: ISI PAKET TEKNIS')
table(['Berkas', 'Ukuran', 'Isi ringkas'], [
    ['index.html', '126 KB', 'Halaman utama, JSON-LD EducationalOrganization + WebSite'],
    ['11 halaman lain', '108–626 KB', 'Program, biaya, blog, artikel, kalender, brosur, formulir'],
    ['sitemap.xml', '2,3 KB', '12 URL dengan prioritas dan frekuensi'],
    ['robots.txt', '0,3 KB', 'Mengizinkan indeks, menunjuk sitemap'],
    ['site.webmanifest', '0,8 KB', 'Nama, warna, tiga ikon untuk pemasangan di HP'],
    ['404.html', '1,9 KB', 'Halaman galat ramah dengan tombol WhatsApp'],
    ['.htaccess', '1,9 KB', 'HTTPS, www, kompresi, cache, header keamanan'],
    ['icon-512 / 192 / maskable', '217 / 33 / 121 KB', 'Ikon perangkat'],
    ['favicon.ico / 32 / 16 / apple-touch', '6 / 2 / 0,7 / 29 KB', 'Ikon tab dan iOS'],
], widths=[5.4, 3.4, 7.4], sz=8.4)

doc.add_paragraph()
body('Semua berkas berada di folder /website pada ruang kerja proyek. Berkas yang diawali titik '
     '(.htaccess) tidak terlihat di sebagian pengelola berkas — aktifkan tampilan berkas tersembunyi.',
     sz=9, italic=True)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.paragraph_format.space_before = Pt(16)
r = p.add_run('Mojokerto, ................................ 2026\n\n'
              'Disiapkan oleh:                              Diterima oleh:\n\n\n'
              '(………………………………)                    (………………………………)')
r.font.size = Pt(9.5)

doc.save('/home/user/Kurikulum/Panduan_GoLive_Website_AlMultazam.docx')
print('saved golive panduan')
