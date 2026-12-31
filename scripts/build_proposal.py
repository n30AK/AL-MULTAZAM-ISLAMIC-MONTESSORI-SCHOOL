#!/usr/bin/env python3
# Build proposal docx for Al-Multazam Montessori School Mojokerto
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A)
GOLD  = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68)
INK   = RGBColor(0x22, 0x31, 0x2B)

doc = Document()

# ---- base styles
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10.5)
st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15

for s in doc.sections:
    s.top_margin = Cm(2.4); s.bottom_margin = Cm(2.2)
    s.left_margin = Cm(2.6); s.right_margin = Cm(2.4)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def cell_text(cell, text, bold=False, color=None, size=9.5, align=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    if align: p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def h1(text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run((f'{num}. ' if num else '') + text)
    r.bold = True; r.font.size = Pt(14); r.font.color.rgb = GREEN
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '4'); bottom.set(qn('w:color'), 'C9A227')
    pbdr.append(bottom); pPr.append(pbdr)
    return p


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = GOLD
    return p


def body(text, size=10.5, italic=False, color=None, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.italic = italic; r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    return p


def bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.75 + 0.65 * level)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text); r.font.size = Pt(10)
    return p


def table(headers, rows, widths=None, header_fill='0F4D3A'):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c, header_fill)
        cell_text(c, htxt, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=9)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cell_text(cells[i], str(val), size=9)
            if ri % 2 == 1:
                shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# =========================== COVER ===========================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('PROPOSAL PENDIRIAN SATUAN PENDIDIKAN')
r.bold = True; r.font.size = Pt(12); r.font.color.rgb = GOLD

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(26); r.font.color.rgb = GREEN
r.line_spacing = 1.05

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r = p.add_run('“Where Sholih & Sholihah Begin”')
r.italic = True; r.font.size = Pt(12); r.font.color.rgb = MUTED

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(36)
r = p.add_run('Program: Toddler Class · TPQ Class · Kindergarten')
r.font.size = Pt(11); r.font.color.rgb = INK

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Usulan kepada Pengurus Yayasan Pendidikan Islam (YPI) Al-Multazam Mojokerto')
r.font.size = Pt(10); r.font.color.rgb = MUTED

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('Disusun oleh: Tim Pengembangan Pendidikan\nDivisi Kurikulum & Litbang')
r.font.size = Pt(10.5); r.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Mojokerto, Desember 2026')
r.font.size = Pt(10.5); r.font.color.rgb = MUTED

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# =========================== RINGKASAN EKSEKUTIF ===========================
h1('RINGKASAN EKSEKUTIF')

body('Proposal ini mengusulkan pendirian satuan pendidikan anak usia dini bernama '
     'TK Al-Multazam Islamic Montessori School di bawah naungan Yayasan Pendidikan Islam (YPI) '
     'Al-Multazam Mojokerto — lembaga yang telah berkiprah dalam dunia pendidikan Islam sejak '
     '25 September 1994.')

body('Model yang diusulkan mengadaptasi praktik ALBATA Islamic Montessori School Surabaya '
     '(NPSN 70029052, Akreditasi A) — sekolah Montessori Islam pertama di Surabaya yang telah '
     'melayani lebih dari 19.652 murid terdaftar hingga Juni 2024. Adaptasi dilakukan dengan '
     'tiga penyesuaian penting:', space_after=4)
bullet('Identitas: menggunakan nama dan karakter Al-Multazam, bukan menyalin merek Albata.')
bullet('Kurikulum keislaman: diselaraskan dengan tradisi pesantren salaf-modern Al-Multazam.')
bullet('Harga: disesuaikan dengan daya beli masyarakat Mojokerto, di bawah harga Surabaya.')

body('Tiga hal yang diminta dari Yayasan:', space_after=4)
bullet('Persetujuan pendirian dan penerbitan SK internal Yayasan.')
bullet('Penunjukan lokasi/gedung yang dapat digunakan pada tahap awal.')
bullet('Mandat kepada tim untuk mengurus SK Pendirian dan Izin Operasional ke Dinas Pendidikan Kabupaten Mojokerto.')

body('Estimasi kebutuhan dana tahap awal: Rp103–185 juta (kategori sedang), '
     'atau di bawah Rp50 juta apabila memanfaatkan gedung Yayasan yang telah tersedia. '
     'Estimasi titik balik modal (BEP): bulan ke-14 hingga ke-18.')

# =========================== 1 LATAR BELAKANG ===========================
h1('LATAR BELAKANG', 1)

h2('1.1 Kekuatan yang Sudah Dimiliki Al-Multazam')
body('YPI Al-Multazam bukan lembaga baru. Sejak 1994 pesantren telah membuka lembaga pendidikan '
     'tingkat kanak-kanak, kemudian berkembang menjadi MTs (2003), SMA (2006), serta asrama santri '
     'putra di Sambiroto, Sooko (2012). Program Tahsin, Tahfidz, Madrasah Diniyah, dan pengembangan '
     'bahasa asing telah berjalan mapan. Artinya, fondasi sumber daya manusia, kurikulum keislaman, '
     'dan kepercayaan masyarakat sudah tersedia.')

h2('1.2 Peluang Pasar di Mojokerto')
body('Metode Montessori Islam tumbuh pesat di kota-kota besar karena orang tua muda mencari '
     'pendidikan yang menggabungkan kekuatan akademik dengan pembentukan karakter dan kedekatan '
     'dengan Al-Qur’an. Namun di Mojokerto, belum ada TK Montessori Islam ber-NPSN dan terakreditasi. '
     'Kekosongan ini adalah peluang pertama (first-mover advantage) yang dapat diisi oleh lembaga '
     'yang memiliki kredibilitas pesantren — sesuatu yang tidak dimiliki pesaing pendatang baru.')

h2('1.3 Mengapa Montessori?')
body('Metode Montessori menempatkan anak sebagai pusat pembelajaran melalui pengalaman langsung '
     'dalam lingkungan yang telah disiapkan (prepared environment). Untuk usia dini, pendekatan ini '
     'selaras dengan kebutuhan perkembangan anak dan dengan prinsip pembelajaran PAUD dalam '
     'Kurikulum Merdeka, sehingga dapat diintegrasikan tanpa konflik kurikulum.')

# =========================== 2 VISI MISI ===========================
h1('VISI, MISI, DAN TUJUAN', 2)

h2('Visi')
body('Mencetak generasi bertauhid kuat, berakhlak rabbani, mandiri, dan cerdas sejak usia dini '
     'melalui pendidikan Islam berbasis Montessori yang menyenangkan.', italic=True)

h2('Misi')
for i, m in enumerate([
    'Menanamkan tauhid, adab, fiqih, sirah, tahsin, dan tahfidz sejak usia satu tahun.',
    'Mengembangkan aspek fisik, sosial-emosional, dan intelektual melalui lima area Montessori.',
    'Membiasakan ibadah dan akhlak mulia melalui rutinitas harian yang konsisten.',
    'Memberdayakan orang tua sebagai pendidik utama melalui program tahsin, webinar, dan konsultasi.',
    'Menjadi TK Islam Montessori pertama di Mojokerto yang terakreditasi A.'], 1):
    bullet(f'{m}', 0)

h2('Tujuan Terukur 3 Tahun Pertama')
table(
    ['Indikator', 'Tahun 1', 'Tahun 2', 'Tahun 3'],
    [
        ['Murid Kindergarten', '30 murid', '45 murid', '60 murid'],
        ['Murid Toddler', '20 murid', '30 murid', '40 murid'],
        ['Murid TPQ (termasuk online)', '50 murid', '100 murid', '150 murid'],
        ['Rombongan belajar TK', '2 rombel', '3 rombel', '4 rombel'],
        ['Status akreditasi', 'Pengajuan', 'Terakreditasi', 'Pertahankan A'],
        ['Ustadzah bersertifikat Montessori', '3 orang', '5 orang', '8 orang'],
    ],
    widths=[6.0, 3.4, 3.4, 3.4]
)

# =========================== 3 LEGALITAS ===========================
h1('RENCANA LEGALITAS DAN PENDIRIAN', 3)

body('Jalur yang ditempuh meniru pola Albata, yang membuka TPQ lebih dulu (2019), berkembang '
     'menjadi sekolah Montessori (2021), lalu memperoleh SK Pendirian (31 Maret 2022), '
     'SK Izin Operasional (1 April 2022), dan NPSN 70029052.')

table(
    ['No', 'Tahapan', 'Dokumen / Keluaran', 'Instansi', 'Estimasi'],
    [
        ['1', 'Persetujuan internal', 'SK YPI Al-Multazam tentang pendirian TK', 'Yayasan', '2 minggu'],
        ['2', 'Kesiapan lokasi', 'Izin lokasi, PBG, NIB (OSS)', 'DPMPTSP Kab. Mojokerto', '2–4 minggu'],
        ['3', 'Pendirian satuan', 'SK Pendirian Satuan PAUD', 'Dinas Pendidikan Kab. Mojokerto', '2–4 minggu'],
        ['4', 'Izin operasional', 'SK Izin Operasional', 'Dinas Pendidikan Kab. Mojokerto', '1–2 minggu'],
        ['5', 'Identitas nasional', 'NPSN terbit', 'Kemendikdasmen', 'Otomatis pasca-SK'],
        ['6', 'Data pokok', 'Entri Dapodik (satuan, PTK, PD, sarpras)', 'Kemendikdasmen', '2 minggu'],
        ['7', 'Akreditasi', 'Sertifikat BAN-PAUD/PNF (target A)', 'BAN-PAUD/PNF Jawa Timur', '3–6 bulan'],
    ],
    widths=[1.0, 3.3, 5.2, 4.2, 2.5]
)

h2('Catatan Strategis')
body('Program Toddler Class dan TPQ Class adalah pendidikan nonformal sehingga dapat dibuka '
     'lebih awal tanpa menunggu NPSN. Pendapatan dari kedua program ini akan membiayai operasional '
     'sekaligus mengumpulkan bukti kinerja (testimoni, dokumentasi, jumlah murid) yang menjadi '
     'bahan kuat saat mengajukan SK Pendirian dan akreditasi.')

# =========================== 4 PROGRAM ===========================
h1('RANCANGAN PROGRAM', 4)

table(
    ['Aspek', 'Toddler Class', 'TPQ Class', 'Kindergarten'],
    [
        ['Status', 'Nonformal', 'Nonformal', 'Formal (NPSN)'],
        ['Usia', '1–3 tahun', '3–13 tahun', '3–6 tahun'],
        ['Durasi', '60 menit', '60–75 menit', '±3,5 jam/hari'],
        ['Frekuensi', '4x/bulan', '8x/bulan', '5 hari/minggu'],
        ['Rasio', '10 anak : 2 ustadzah', '5 anak : 1 ustadzah', '15 anak : 1–2 ustadzah'],
        ['Format', 'Offline, online, home visit', 'Offline, online, private', 'Offline'],
        ['Biaya usulan', 'Rp450–600 rb/bulan', 'Rp250–400 rb/bulan', 'Rp600–800 rb/bulan'],
    ],
    widths=[3.0, 4.8, 4.4, 4.0]
)

h2('Keunggulan Pembeda')
for x in [
    'Kurikulum disusun berdasarkan Qur’an dan Sunnah dengan pemahaman Salafus Shalih.',
    'Metode Montessori dengan aparatus lengkap lima area, bukan sekadar label.',
    'Tahfidz Juz ‘Amma dan Tahsin metode Tilawati dengan ustadzah bersertifikat.',
    'Trilingual: Bahasa Indonesia, Inggris, dan Arab dasar.',
    'Vertical Grouping Class: kelas campur usia untuk melatih sosial dan kepemimpinan.',
    'Kelas maksimal 15 murid agar setiap anak mendapat perhatian memadai.',
    'Layanan orang tua: CCTV di setiap kelas, Tahsin for Parents, webinar parenting Islam, one-on-one meeting, dan laporan harian.',
    'Bernaung di bawah pesantren berpengalaman lebih dari 30 tahun.']:
    bullet(x)

# =========================== 5 KURIKULUM ===========================
h1('KURIKULUM: 8 STARS PROGRAM', 5)

body('Struktur inti pembelajaran terdiri dari delapan pilar yang wajib dikuasai setiap murid, '
     'disesuaikan dengan tahap usianya, dan diintegrasikan ke dalam Capaian Pembelajaran Fase '
     'Fondasi Kurikulum Merdeka PAUD.')

table(
    ['No', 'Bintang', 'Isi Pembelajaran', 'Target Kelulusan TK'],
    [
        ['1', 'Tauhid', 'Mengenal Allah melalui ciptaan-Nya, Asmaul Husna, rukun iman', 'Hafal 33 Asmaul Husna'],
        ['2', 'Adab & Akhlak', 'Adab kepada orang tua, guru, teman, dan lingkungan', 'Terbiasa 15 adab harian'],
        ['3', 'Fiqih', 'Wudhu, sholat, puasa, adab makan dan toilet', 'Sholat 5 waktu dengan bacaan'],
        ['4', 'Sirah', 'Kisah Nabi, Sahabat, dan ulama klasik', 'Menceritakan 12 peristiwa sirah'],
        ['5', 'Tahsin', 'Baca Al-Qur’an metode Tilawati level 1–6', 'Lulus Tilawati level 3'],
        ['6', 'Tahfidz', 'Hafalan Juz ‘Amma (Juz 30)', 'Hafal 20–25 surah pendek'],
        ['7', 'Trilingual', 'Bahasa Indonesia, Inggris, Arab dasar', '150 kosakata aktif 3 bahasa'],
        ['8', 'Montessori', 'Practical Life, Sensorial, Math, Language, Culture', 'Menguasai 5 area'],
    ],
    widths=[1.0, 3.2, 7.0, 5.0]
)

h2('Program Unggulan')
for x in ['My Morning Habit — pembiasaan wudhu, sholat Dhuha, dan doa harian.',
          'I Love Al Qur’an — tahfidz dan tahsin terstruktur.',
          'I Can Speak — program percakapan Bahasa Inggris dan Arab.',
          'Ekstrakurikuler berenang dan berkuda.',
          '17 kali fieldtrip edukatif per tahun, termasuk wisata sejarah Trowulan.',
          'Tahsin for Parents — kelas tahsin gratis bagi wali murid.']:
    bullet(x)

# =========================== 6 SDM ===========================
h1('SUMBER DAYA MANUSIA DAN TATA KELOLA', 6)

h2('6.1 Susunan Organisasi')
body('Pembina Yayasan → Pengasuh Pesantren (penasihat kurikulum keislaman) → Kepala Sekolah → '
     'Koordinator Kurikulum & Litbang → Wali Kelas / Ustadzah → Admin & Account Executive PPDB → '
     'Operator Dapodik → Staf Pendukung (cleaning, keamanan).')

h2('6.2 Kebutuhan Personel Awal')
table(
    ['Jabatan', 'Jumlah', 'Kualifikasi', 'Perkiraan Honor'],
    [
        ['Kepala Sekolah', '1', 'S1 PAUD, sertifikat Montessori, pengalaman 3 tahun', 'Rp3.000.000'],
        ['Ustadzah Kelas', '2', 'S1, sertifikat Montessori & Tilawati', 'Rp2.000.000'],
        ['Admin & AE PPDB', '1', 'D3/S1, menguasai WhatsApp Business & konten', 'Rp1.800.000'],
        ['Operator Dapodik', '1', 'Dapat dirangkap Admin', 'Rp700.000'],
        ['Staf Pendukung', '1', 'Part-time', 'Rp700.000'],
    ],
    widths=[4.0, 1.6, 6.8, 4.0]
)
body('Strategi pengembangan SDM: memprioritaskan alumni Al-Multazam dan kerja sama dengan '
     'lembaga sertifikasi Montessori serta Tilawati untuk pelatihan bertahap.', size=9.5)

# =========================== 7 ANGGARAN ===========================
h1('ANGGARAN DAN PROYEKSI KEUANGAN', 7)

h2('7.1 Rencana Anggaran Biaya Tahap Awal')
table(
    ['Komponen', 'Estimasi Biaya'],
    [
        ['Sewa dan renovasi gedung ±180 m²', 'Rp40.000.000 – Rp80.000.000'],
        ['Aparatus Montessori lengkap lima area (2 kelas)', 'Rp25.000.000 – Rp40.000.000'],
        ['Furnitur anak, rak, karpet, playground indoor', 'Rp15.000.000 – Rp25.000.000'],
        ['CCTV, AC, internet, sound system, printer', 'Rp10.000.000 – Rp15.000.000'],
        ['Pengurusan legalitas, SK, NPSN, akreditasi', 'Rp5.000.000 – Rp10.000.000'],
        ['Modul, buku, dan starter kit awal', 'Rp5.000.000 – Rp10.000.000'],
        ['Marketing awal (brosur, spanduk, iklan digital)', 'Rp3.000.000 – Rp5.000.000'],
        ['TOTAL', 'Rp103.000.000 – Rp185.000.000'],
    ],
    widths=[11.0, 6.2]
)
body('Apabila gedung Yayasan yang telah tersedia dapat dimanfaatkan, kebutuhan dana turun '
     'menjadi di bawah Rp50 juta karena komponen terbesar dapat dihilangkan.', size=9.5, italic=True)

h2('7.2 Proyeksi Pendapatan Tahun 1 (Konservatif)')
table(
    ['Sumber', 'Jumlah Murid', 'Biaya/Bulan', 'Pendapatan/Bulan', 'Pendapatan/Tahun'],
    [
        ['Kindergarten', '30', 'Rp700.000', 'Rp21.000.000', 'Rp252.000.000'],
        ['Toddler Class', '20', 'Rp500.000', 'Rp10.000.000', 'Rp120.000.000'],
        ['TPQ Class', '50', 'Rp300.000', 'Rp15.000.000', 'Rp180.000.000'],
        ['TOTAL', '100', '—', 'Rp46.000.000', 'Rp552.000.000'],
    ],
    widths=[3.6, 2.6, 2.8, 3.6, 4.2]
)

h2('7.3 Proyeksi Biaya Operasional Bulanan')
table(
    ['Komponen', 'Estimasi'],
    [
        ['Honor tim (5–7 orang)', 'Rp12.000.000'],
        ['Sewa tempat (bila tidak memakai aset Yayasan)', 'Rp5.000.000'],
        ['Listrik, air, internet', 'Rp1.500.000'],
        ['Snack, perlengkapan Montessori, habis pakai', 'Rp3.000.000'],
        ['Marketing dan operasional', 'Rp2.500.000'],
        ['TOTAL', 'Rp24.000.000'],
    ],
    widths=[11.0, 4.0]
)
body('Dengan pendapatan bulanan ±Rp46 juta dan biaya ±Rp24 juta, arus kas positif sekitar '
     'Rp22 juta per bulan pada kondisi stabil. Estimasi titik balik modal investasi awal: '
     'bulan ke-14 hingga ke-18.')

# =========================== 8 TIMELINE ===========================
h1('LINIMASA 12 BULAN', 8)

table(
    ['Bulan', 'Kegiatan Utama', 'Penanggung Jawab'],
    [
        ['1–2', 'SK Yayasan, survei dan penetapan gedung, rekrutmen Kepala Sekolah dan ustadzah, penyusunan modul Toddler dan TPQ', 'Yayasan & Divisi Kurikulum'],
        ['3', 'Pembukaan perdana Toddler Class dan TPQ Class, uji coba kelas, pengumpulan testimoni', 'Kepala Sekolah'],
        ['3–4', 'Pengajuan SK Pendirian dan Izin Operasional ke Dinas Pendidikan', 'Admin & Yayasan'],
        ['5', 'NPSN terbit, entri Dapodik, renovasi gedung, pengadaan aparatus Montessori', 'Operator & Divisi Sarpras'],
        ['6', 'Peluncuran website, pembukaan PPDB Kindergarten, trial class', 'Divisi Marketing'],
        ['7', 'Tahun ajaran baru: Kindergarten resmi dibuka', 'Kepala Sekolah'],
        ['8–12', 'Fieldtrip, Tahsin for Parents, webinar parenting, evaluasi 6 bulan, persiapan akreditasi', 'Seluruh tim'],
    ],
    widths=[1.6, 9.0, 4.6]
)

# =========================== 9 PEMASARAN ===========================
h1('STRATEGI PEMASARAN DAN PPDB', 9)

h2('Posisi Pasar')
body('“TK Islam Montessori pertama di Mojokerto, bernaung di bawah pesantren berpengalaman '
     'sejak 1994.” Posisi ini menggabungkan keunggulan metode modern dengan kredibilitas '
     'lembaga yang telah dipercaya tiga dekade.')

h2('Kanal Pemasaran')
for x in ['Instagram dan TikTok resmi dengan konten keseharian kelas dan parenting Islam.',
          'WhatsApp Business dengan Account Executive yang merespons cepat.',
          'Kerja sama dengan masjid, TPQ, dan PAUD di wilayah Mojoanyar, Sooko, dan Kota Mojokerto.',
          'Liputan media lokal serta pemberitaan milad pesantren.',
          'Program referral wali murid dengan insentif.',]:
    bullet(x)

h2('Alur PPDB')
body('Kontak Account Executive → Appointment sekolah survey → Observasi kesiapan belajar '
     '(bukan tes akademik) → Pengumuman → Daftar ulang. Kuota maksimal 15 murid per kelas '
     'dijadikan dasar komunikasi ketersediaan terbatas.')

# =========================== 10 RESIKO ===========================
h1('ANALISIS RISIKO DAN MITIGASI', 10)

table(
    ['Risiko', 'Dampak', 'Mitigasi'],
    [
        ['Kekurangan ustadzah bersertifikat Montessori', 'Sedang', 'Pelatihan alumni Al-Multazam, kerja sama lembaga sertifikasi, sertifikasi bertahap'],
        ['Kuota murid tidak terpenuhi', 'Tinggi', 'Membuka TPQ online berskala nasional, harga terjangkau, program referral'],
        ['Proses SK dan akreditasi terlambat', 'Sedang', 'Mulai dari program nonformal, konsultasi awal dengan Dinas Pendidikan'],
        ['Kekaburan identitas dengan Albata', 'Rendah', 'Menegaskan identitas Al-Multazam, meniru model bukan menyalin merek'],
        ['Keterbatasan dana awal', 'Sedang', 'Bertahap: mulai dari aset Yayasan, pendapatan nonformal membiayai formalisasi'],
    ],
    widths=[4.6, 2.0, 8.6]
)

# =========================== 11 PENUTUP ===========================
h1('PENUTUP', 11)

body('Al-Multazam telah membuktikan kemampuan mendidik selama lebih dari tiga dekade. '
     'Pendirian TK Al-Multazam Islamic Montessori School bukanlah memulai dari nol, melainkan '
     'memperluas rentang layanan ke usia yang paling menentukan dalam pembentukan karakter '
     'dan kecintaan terhadap Al-Qur’an.')

body('Dengan metode Montessori yang telah terbukti dan kurikulum keislaman yang menjadi '
     'ciri pesantren, sekolah ini berpotensi menjadi rujukan pendidikan anak usia dini di '
     'Mojokerto dan sekitarnya. Kami mengharapkan persetujuan dan dukungan Yayasan agar '
     'langkah awal dapat segera dimulai.')

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('Mojokerto, ................................ 2026\n\n\n\n')
r.font.size = Pt(10.5)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('Tim Pengembangan Pendidikan\nYPI Al-Multazam Mojokerto')
r.bold = True; r.font.size = Pt(10.5)

# =========================== LAMPIRAN ===========================
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
h1('LAMPIRAN')
h2('Lampiran 1 — Daftar Dokumen yang Perlu Disiapkan')
for x in ['Fotokopi akta pendirian dan AD/ART YPI Al-Multazam.',
          'Susunan pengurus yayasan terbaru dan Kemenkumham.',
          'SK Yayasan tentang pendirian TK Al-Multazam Islamic Montessori School.',
          'Bukti kepemilikan atau surat sewa gedung, serta IMB/PBG.',
          'NIB dan izin lokasi dari OSS.',
          'Data calon Kepala Sekolah dan tenaga pendidik (ijazah, sertifikat).',
          'Program kerja dan kurikulum tahun pertama.',
          'Rencana anggaran biaya dan sumber pendanaan.',
          'Daftar sarana dan prasarana beserta foto.',
          'Surat pernyataan kesanggupan memenuhi standar PAUD.']:
    bullet(x)

h2('Lampiran 2 — Daftar Modul yang Akan Disusun Tim Kurikulum')
for x in ['RPPH/RPPM Kurikulum Merdeka PAUD semester 1 dan 2 untuk TK A dan TK B.',
          'Modul Toddler Class: 12 pertemuan per tema, tiga tema awal.',
          'Modul TPQ Kids dan TPQ Teens: Tilawati level 1–6 dan peta tahfidz 24 bulan.',
          'Panduan penggunaan aparatus Montessori lima area.',
          'Buku aktivitas bergambar: adab, fiqih anak, sirah, hijaiyah.',
          'Format laporan harian, rapor naratif, dan portofolio murid.',
          'Instrumen supervisi kelas dan penilaian kinerja ustadzah.']:
    bullet(x)

h2('Lampiran 3 — Referensi Model')
body('ALBATA Islamic Montessori School, Surabaya. NPSN 70029052. SK Pendirian '
     '421.1/2/A/IP-SP/436.7.15/2022 tanggal 31 Maret 2022; SK Izin Operasional '
     '421.1/3/A/IP-SP/436.7.15/2022 tanggal 1 April 2022; Akreditasi A; luas lahan 180 m². '
     'Website resmi: albata.id', size=9.5)

doc.save('/home/user/Proposal_Pendirian_AlMultazam_Montessori.docx')
print('saved')
