#!/usr/bin/env python3
"""KOSP — Kurikulum Operasional Satuan PAUD TK Al-Multazam Islamic Montessori School"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A)
GOLD = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68)
INK = RGBColor(0x22, 0x31, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10.5)
st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.12

for s in doc.sections:
    s.top_margin = Cm(2.2); s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.4); s.right_margin = Cm(2.2)
USABLE = 16.4


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexc)
    tcPr.append(shd)


def ct(cell, text, bold=False, color=None, size=8.5, align=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    if align: p.alignment = align
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16); p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '10'); b.set(qn('w:space'), '3'); b.set(qn('w:color'), 'C9A227')
    pbdr.append(b); pPr.append(pbdr)


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = GOLD
    return p


def body(text, size=10.5, italic=False, just=True):
    p = doc.add_paragraph()
    if just: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text); r.italic = italic; r.font.size = Pt(size)
    return p


def bullet(text, size=10):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.7); p.paragraph_format.space_after = Pt(2)
    p.add_run(text).font.size = Pt(size)


def table(headers, rows, widths=None, size=8.5, first_bold=True):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A')
        ct(c, htxt, bold=True, color=WHITE, size=size)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), size=size, bold=(first_bold and i == 0))
            if ri % 2 == 1: shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ============================================================ COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(44)
r = p.add_run('DOKUMEN KURIKULUM OPERASIONAL\nSATUAN PENDIDIKAN (KOSP)')
r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(16)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(27); r.font.color.rgb = GREEN

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Tahun Ajaran 2027/2028')
r.font.size = Pt(12); r.font.color.rgb = MUTED; r.bold = True

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Kurikulum Merdeka PAUD  ·  8 Stars Program  ·  Montessori Lima Area')
r.font.size = Pt(10); r.font.color.rgb = INK

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('Disahkan oleh:\nKepala Sekolah                    Ketua Yayasan\n\n\n\n(………………………………)          (………………………………)')
r.font.size = Pt(10)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('Yayasan Pendidikan Islam Al-Multazam Mojokerto\nJl. Raya Kepuhanyar No. 24, Mojoanyar, Kabupaten Mojokerto\nDokumen Draf 1.0 — 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ============================================================ DAFTAR ISI
h1('DAFTAR ISI')
for i, t in enumerate([
    'BAB I  PENDAHULUAN — latar belakang, dasar hukum, karakteristik satuan',
    'BAB II  VISI, MISI, TUJUAN, DAN PROFIL LULUSAN',
    'BAB III  STRUKTUR KURIKULUM — muatan, alokasi waktu, kokurikuler, ekstrakurikuler',
    'BAB IV  CAPAIAN PEMBELAJARAN, TUJUAN PEMBELAJARAN, DAN ALUR (CP–TP–ATP)',
    'BAB V  PROGRAM TAHUNAN DAN PROGRAM SEMESTER',
    'BAB VI  MODUL AJAR DAN RENCANA HARIAN (RPPH)',
    'BAB VII  ASESMEN PERKEMBANGAN ANAK',
    'BAB VIII  PENGELOLAAN KELAS DAN LINGKUNGAN BELAJAR',
    'BAB IX  SUMBER DAYA MANUSIA DAN PENGEMBANGAN PROFESIONAL',
    'BAB X  KEMITRAAN ORANG TUA DAN MASYARAKAT',
    'BAB XI  SUPERVISI, EVALUASI, DAN PENGEMBANGAN KURIKULUM',
    'LAMPIRAN 1  Daftar Aparatus Montessori dan Media Pembelajaran',
    'LAMPIRAN 2  Daftar Buku dan Sumber Belajar',
    'LAMPIRAN 3  Kalender Akademik',
    'LAMPIRAN 4  Format Rapor Naratif',
], 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run(t); r.font.size = Pt(10.5)

pb()

# ============================================================ BAB I
h1('BAB I — PENDAHULUAN')

h2('1.1  Latar Belakang')
body('TK Al-Multazam Islamic Montessori School didirikan sebagai perluasan layanan pendidikan Yayasan '
     'Pendidikan Islam Al-Multazam Mojokerto, yang sejak 25 September 1994 telah menyelenggarakan '
     'pendidikan dari tingkat kanak-kanak hingga menengah. Dokumen Kurikulum Operasional Satuan '
     'Pendidikan (KOSP) ini disusun sebagai acuan operasional seluruh kegiatan pembelajaran pada '
     'tahun ajaran 2027/2028.')
body('Kurikulum yang digunakan menggabungkan tiga kerangka yang saling menguatkan: (a) Kurikulum Merdeka '
     'PAUD dengan Capaian Pembelajaran Fase Fondasi sebagai kerangka resmi nasional; (b) 8 Stars Program '
     'sebagai muatan khas keislaman sekolah; dan (c) metode Montessori sebagai pendekatan pembelajaran. '
     'Ketiganya tidak berdiri sendiri, melainkan dipetakan satu sama lain agar tidak terjadi pengulangan '
     'maupun kekosongan muatan.')
body('Dokumen ini menjadi rujukan wajib bagi seluruh ustadzah dalam menyusun Rencana Pelaksanaan '
     'Pembelajaran Harian (RPPH), melaksanakan asesmen, dan melaporkan perkembangan anak kepada orang tua.')

h2('1.2  Dasar Hukum')
for x in ['Undang-Undang Nomor 20 Tahun 2003 tentang Sistem Pendidikan Nasional.',
          'Peraturan Pemerintah Nomor 57 Tahun 2021 tentang Standar Nasional Pendidikan beserta perubahannya.',
          'Peraturan Menteri Pendidikan, Kebudayaan, Riset, dan Teknologi Nomor 12 Tahun 2024 tentang Kurikulum pada Pendidikan Anak Usia Dini, Jenjang Pendidikan Dasar, dan Jenjang Pendidikan Menengah.',
          'Keputusan Kepala Badan Standar, Kurikulum, dan Asesmen Pendidikan tentang Capaian Pembelajaran pada Pendidikan Anak Usia Dini (versi terbaru yang berlaku).',
          'Peraturan Menteri Pendidikan dan Kebudayaan Nomor 137 Tahun 2014 tentang Standar Nasional Pendidikan Anak Usia Dini.',
          'Pedoman Penilaian Perkembangan Anak Usia Dini yang diterbitkan kementerian.',
          'Anggaran Dasar dan Anggaran Rumah Tangga Yayasan Pendidikan Islam Al-Multazam Mojokerto.',
          'Keputusan Yayasan tentang Pendirian TK Al-Multazam Islamic Montessori School.']:
    bullet(x)
body('Catatan: nomor dan tahun peraturan agar diverifikasi ulang pada saat pengesahan dokumen, '
     'menyesuaikan peraturan yang berlaku pada tahun ajaran berjalan.', size=9, italic=True)

h2('1.3  Karakteristik Satuan Pendidikan')
table(['Aspek', 'Keterangan'], [
    ['Nama satuan', 'TK Al-Multazam Islamic Montessori School'],
    ['Penyelenggara', 'Yayasan Pendidikan Islam (YPI) Al-Multazam Mojokerto'],
    ['Alamat', 'Jl. Raya Kepuhanyar No. 24, Mojoanyar, Kabupaten Mojokerto, Jawa Timur'],
    ['Jenjang', 'PAUD — Taman Kanak-kanak (TK A dan TK B)'],
    ['Status', 'Swasta, dalam proses perizinan Dinas Pendidikan Kabupaten Mojokerto'],
    ['Kurikulum', 'Kurikulum Merdeka PAUD + 8 Stars Program + Montessori lima area'],
    ['Peserta didik', 'Usia 3–6 tahun; minimal 3 tahun 8 bulan pada bulan Juli'],
    ['Layanan tambahan', 'Toddler Class (1–3 tahun) dan TPQ Class (3–13 tahun), nonformal'],
    ['Rombongan belajar', 'Maksimal 15 murid per kelas, pola vertical grouping'],
    ['Waktu belajar', 'Senin–Jumat, 07.30–11.00 WIB (±3,5 jam per hari)'],
    ['Bahasa', 'Bahasa Indonesia sebagai bahasa utama; Inggris dan Arab sebagai bahasa pengantar terbatas'],
], widths=[4.0, 12.4], size=9)

pb()

# ============================================================ BAB II
h1('BAB II — VISI, MISI, TUJUAN, DAN PROFIL LULUSAN')

h2('2.1  Visi')
body('“Mencetak generasi bertauhid kuat, berakhlak rabbani, mandiri, dan cerdas sejak usia dini melalui '
     'pendidikan Islam berbasis Montessori yang menyenangkan.”', italic=True)

h2('2.2  Misi')
for i, m in enumerate([
    'Menanamkan tauhid, adab, fiqih, sirah, tahsin, dan tahfidz sejak usia satu tahun.',
    'Mengembangkan aspek fisik, sosial-emosional, dan intelektual melalui lima area Montessori.',
    'Membiasakan ibadah dan akhlak mulia melalui rutinitas harian yang konsisten.',
    'Memberdayakan orang tua sebagai pendidik utama melalui program tahsin, webinar, dan konsultasi.',
    'Menjadi TK Islam Montessori pertama di Mojokerto yang terakreditasi A.'], 1):
    num_p = doc.add_paragraph(style='List Number')
    num_p.paragraph_format.left_indent = Cm(0.7)
    num_p.paragraph_format.space_after = Pt(2)
    num_p.add_run(m).font.size = Pt(10)

h2('2.3  Tujuan Satuan Pendidikan')
body('Jangka pendek (1 tahun): seluruh murid menunjukkan pembiasaan ibadah harian, mampu membaca '
     'huruf hijaiyah, dan menguasai aktivitas dasar lima area Montessori sesuai tahapnya.')
body('Jangka menengah (3 tahun): sekolah memperoleh akreditasi A, memiliki kurikulum 8 Stars yang '
     'terdokumentasi lengkap, dan meluluskan angkatan pertama dengan capaian tahfidz minimal 20 surah.')
body('Jangka panjang (5 tahun): menjadi rujukan pendidikan anak usia dini berbasis Montessori Islam '
     'di wilayah Mojokerto dan sekitarnya, serta mengembangkan jejaring TPQ daring nasional.')

h2('2.4  Profil Lulusan')
body('Enam dimensi profil lulusan yang menjadi arah seluruh kegiatan pembelajaran:')
table(['Dimensi', 'Indikator Lulusan', 'Muatan Utama'], [
    ['Bertauhid', 'Mengenal Allah melalui ciptaan-Nya, hafal Asmaul Husna, memahami rukun iman dasar', 'Tauhid'],
    ['Beradab', 'Terbiasa salam, berterima kasih, meminta maaf, jujur, dan menghormati orang tua serta guru', 'Adab & Akhlak'],
    ['Beribadah', 'Mampu berwudhu, melaksanakan sholat dengan bacaan, dan berpuasa sesuai kemampuan', 'Fiqih'],
    ['Mandiri', 'Mengurus kebutuhan diri sendiri, membereskan alat, dan menyelesaikan tugas sampai tuntas', 'Practical Life, Jati Diri'],
    ['Literat & Berpikir', 'Mengenal huruf dan bunyi, membaca kata sederhana, berhitung 1–20, mengamati dan bertanya', 'Language, Math, Sains'],
    ['Pencinta Al-Qur’an', 'Membaca tartil level Tilawati 3 dan hafal 20–25 surah pendek', 'Tahsin, Tahfidz'],
], widths=[3.2, 8.6, 4.6], size=9)

pb()

# ============================================================ BAB III
h1('BAB III — STRUKTUR KURIKULUM')

h2('3.1  Kerangka Integrasi Tiga Kurikulum')
body('Struktur kurikulum dibangun dari tiga lapis yang dipetakan secara eksplisit:')
table(['Lapis', 'Kerangka', 'Fungsi', 'Bentuk Operasional'], [
    ['1', 'Capaian Pembelajaran Fase Fondasi (Kurikulum Merdeka PAUD)',
     'Kerangka resmi nasional; menjamin kesetaraan dan legalitas', 'Tiga elemen CP: Nilai Agama & Budi Pekerti, Jati Diri, Dasar Literasi–Matematika–Sains–Teknologi–Rekayasa–Seni'],
    ['2', '8 Stars Program', 'Muatan khas keislaman sekolah', 'Delapan pilar: Tauhid, Adab, Fiqih, Sirah, Tahsin, Tahfidz, Trilingual, Montessori'],
    ['3', 'Metode Montessori', 'Pendekatan dan cara belajar', 'Lima area: Practical Life, Sensorial, Language, Math, Culture; lingkungan yang disiapkan; kemandirian'],
], widths=[1.3, 5.0, 4.2, 5.9], size=8.5)

h2('3.2  Peta Keterkaitan 8 Stars dengan Elemen CP')
table(['Elemen CP Fase Fondasi', 'Diisi oleh muatan'], [
    ['Nilai Agama dan Budi Pekerti', 'Tauhid, Adab & Akhlak, Fiqih, Sirah, Tahsin, Tahfidz'],
    ['Jati Diri', 'Practical Life (kemandirian), aktivitas motorik, pembiasaan adab sosial, Trilingual sebagai identitas'],
    ['Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, dan Seni',
     'Montessori Language, Math, Culture; Trilingual; projek kelas dan eksperimen; kegiatan seni'],
], widths=[6.0, 10.4], size=9)

h2('3.3  Muatan Pembelajaran')
body('Intrakurikuler — seluruh kegiatan terjadwal dalam alur jam harian (lihat tabel 3.4): circle time, '
     'my morning habit, dua blok Montessori time, snack time, class project, dan closing.')
body('Kokurikuler — projek penguatan profil pelajar yang dilaksanakan dua kali per tahun. Projek tidak '
     'berdiri terpisah, melainkan menyatu dengan tema pekan yang sedang berjalan.')
table(['Projek', 'Waktu', 'Tema', 'Produk Akhir'], [
    ['Projek 1', 'Semester 1, pekan 9–12', '“Ciptaan Allah di Sekitarku”', 'Diorama dan buku klasifikasi buatan anak'],
    ['Projek 2', 'Semester 2, pekan 21–24', '“Kampungku dan Sejarahnya”', 'Maket kampung dan pameran mini Trowulan'],
], widths=[2.4, 4.4, 5.0, 4.6], size=9)

body('Ekstrakurikuler — kegiatan pilihan di luar jam inti: berenang dan berkuda (bulanan), serta '
     'fieldtrip edukatif 17 kali per tahun yang terintegrasi dengan tema pekan.')

h2('3.4  Alokasi Waktu Pembelajaran')
table(['Waktu', 'Kegiatan', 'Muatan', 'Menit'], [
    ['07.30 – 07.45', 'Opening & Circle Time', 'Doa, salam, absensi, hafalan, hijaiyah', '15'],
    ['07.45 – 08.30', 'My Morning Habit', 'Wudhu, sholat Dhuha, Tahsin Tilawati, Tahfidz', '45'],
    ['08.30 – 09.15', 'Montessori Time I', 'Practical Life & Sensorial', '45'],
    ['09.15 – 10.00', 'Montessori Time II', 'Language, Math, Culture', '45'],
    ['10.00 – 10.30', 'Snack Time', 'Adab makan, doa, membereskan sendiri', '30'],
    ['10.30 – 10.50', 'Class Project', 'Projek pekan, eksperimen, seni', '20'],
    ['10.50 – 11.00', 'Closing', 'Refleksi, doa penutup, penjemputan', '10'],
    ['', 'Jumlah', '', '210 menit'],
], widths=[3.0, 5.0, 6.4, 2.0], size=9)

h2('3.5  Minggu Efektif')
table(['Komponen', 'Jumlah'], [
    ['Jumlah pekan dalam satu tahun ajaran', '± 42 pekan'],
    ['Pekan tema pembelajaran (32 pekan)', '32 pekan'],
    ['Pekan asesmen tengah dan akhir semester', '4 pekan'],
    ['Pekan libur semester, hari besar, dan jeda', '6 pekan'],
    ['Total minggu efektif pembelajaran', '36 pekan'],
], widths=[11.4, 5.0], size=9)

pb()

# ============================================================ BAB IV
h1('BAB IV — CAPAIAN PEMBELAJARAN, TUJUAN PEMBELAJARAN, DAN ALUR')

h2('4.1  Capaian Pembelajaran Fase Fondasi (Rujukan Resmi)')
body('Tiga elemen CP digunakan sebagai acuan. Rumusan lengkap mengikuti dokumen CP yang diterbitkan '
     'kementerian; berikut ringkasan pokok yang menjadi pegangan ustadzah.')

table(['Elemen', 'Ringkasan Capaian Akhir Fase Fondasi'], [
    ['Nilai Agama dan Budi Pekerti',
     'Anak mengenal dan meyakini Allah melalui ciptaan-Nya, mengenal rukun iman dan dasar agama Islam, '
     'membiasakan akhlak mulia dalam interaksi, serta melaksanakan ibadah sederhana dengan bimbingan.'],
    ['Jati Diri',
     'Anak mengenal identitas diri dan keluarganya, mampu mengelola emosi, menunjukkan kemandirian, '
     'berinteraksi sosial dengan adab, serta berkembang motorik kasar dan halusnya.'],
    ['Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, dan Seni',
     'Anak menyimak dan berbicara dengan baik, mengenal huruf dan bunyi, memahami konsep bilangan, '
     'bentuk, pola dan klasifikasi, mengamati serta menyelidiki lingkungan, dan berekspresi melalui seni.'],
], widths=[5.0, 11.4], size=9)

h2('4.2  Kode Tujuan Pembelajaran (TP)')
body('Setiap tujuan pembelajaran diberi kode agar dapat dirujuk dalam RPPH, program semester, dan '
     'instrumen asesmen. Kode terdiri atas singkatan elemen dan nomor urut.')

h3 = doc.add_paragraph()
r = h3.add_run('NABP — Nilai Agama dan Budi Pekerti'); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = GREEN
table(['Kode', 'Tujuan Pembelajaran', 'Bintang'], [
    ['NABP.1', 'Mengenal Allah melalui ciptaan-Nya dan menyebut Asmaul Husna', 'Tauhid'],
    ['NABP.2', 'Membiasakan adab dan akhlak mulia dalam interaksi sehari-hari', 'Adab & Akhlak'],
    ['NABP.3', 'Melaksanakan ibadah sederhana: wudhu, sholat, puasa, doa harian', 'Fiqih'],
    ['NABP.4', 'Mengenal dan meneladani kisah Nabi, sahabat, dan orang saleh', 'Sirah'],
    ['NABP.5', 'Membaca huruf hijaiyah dan Al-Qur’an secara bertahap', 'Tahsin'],
    ['NABP.6', 'Menghafal surah pendek dan mencintai Al-Qur’an', 'Tahfidz'],
], widths=[2.0, 11.4, 3.0], size=9)

h3 = doc.add_paragraph()
r = h3.add_run('JD — Jati Diri'); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = GREEN
table(['Kode', 'Tujuan Pembelajaran', 'Area'], [
    ['JD.1', 'Mengenal identitas diri, keluarga, dan lingkungan terdekat', 'Culture'],
    ['JD.2', 'Mengelola emosi dan menunjukkan sikap sabar serta syukur', 'Practical Life'],
    ['JD.3', 'Menunjukkan kemandirian dalam kegiatan harian', 'Practical Life'],
    ['JD.4', 'Berinteraksi sosial dengan adab: berbagi, bergiliran, menolong', 'Practical Life'],
    ['JD.5', 'Mengembangkan motorik kasar dan halus', 'Sensorial & Practical Life'],
], widths=[2.0, 11.4, 3.0], size=9)

h3 = doc.add_paragraph()
r = h3.add_run('DLM — Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, dan Seni')
r.bold = True; r.font.size = Pt(10); r.font.color.rgb = GREEN
table(['Kode', 'Tujuan Pembelajaran', 'Area'], [
    ['DLM.1', 'Menyimak, memahami, dan berbicara dalam bahasa Indonesia', 'Language'],
    ['DLM.2', 'Mengenal huruf, bunyi, dan menulis tahap awal', 'Language'],
    ['DLM.3', 'Menggunakan kosakata dasar Inggris dan Arab', 'Trilingual'],
    ['DLM.4', 'Memahami konsep bilangan dan operasi sederhana', 'Math'],
    ['DLM.5', 'Mengenal bentuk, ukuran, pola, dan klasifikasi', 'Sensorial & Math'],
    ['DLM.6', 'Mengamati dan menyelidiki gejala alam sederhana', 'Culture & Sains'],
    ['DLM.7', 'Mengenal lingkungan sosial, budaya, dan sejarah lokal', 'Culture'],
    ['DLM.8', 'Berekspresi melalui seni musik, gerak, dan rupa', 'Culture & Seni'],
], widths=[2.0, 11.4, 3.0], size=9)

h2('4.3  Alur Tujuan Pembelajaran (ATP)')
body('ATP disusun per semester dan dijabarkan pekan demi pekan. Setiap pekan menargetkan dua sampai '
     'empat kode TP sekaligus, sehingga dalam satu tahun seluruh 19 butir TP tercapai. ATP lengkap '
     'per pekan untuk TK A dan TK B tersedia pada dokumen terpisah “ATP 32 Pekan” yang menyertai KOSP ini.')
body('Prinsip penyusunan ATP:', size=10)
for x in ['Sederhana ke kompleks: dari mengenal, meniru, mencoba, hingga mandiri.',
          'Konkret ke abstrak: pengalaman langsung lebih dahulu, simbol dan tulisan kemudian.',
          'Berkelanjutan: setiap TP muncul lebih dari satu kali sepanjang tahun dengan tingkat kesulitan naik.',
          'Terpadu: satu kegiatan dapat mencapai beberapa TP sekaligus, tidak dipisah-pisah per mata pelajaran.',
          'Sesuai tahap anak: TK A lebih banyak pengenalan dan pembiasaan, TK B lebih banyak penerapan dan pemecahan masalah.']:
    bullet(x)

pb()

# ============================================================ BAB V — PROTA
h1('BAB V — PROGRAM TAHUNAN DAN PROGRAM SEMESTER')

h2('5.1  Program Tahunan (Prota)')
body('Program tahunan memuat 32 pekan tema untuk TK A dan TK B, dengan fokus 8 Stars serta projek atau '
     'fieldtrip pendamping. Tema TK A dan TK B berjalan paralel agar dapat dilakukan kegiatan bersama, '
     'namun kedalaman materinya berbeda.')

PROTA = [
    ('1–2', 'Diriku & Keluargaku', 'Diriku & Silsilahku', 'Tauhid, Adab', 'Buku foto keluarga / poster silsilah'),
    ('3–4', 'Masjid & Adab Ibadah', 'Adab Menuntut Ilmu', 'Fiqih, Adab', 'Fieldtrip masjid & perpustakaan'),
    ('5–6', 'Hewan Ciptaan Allah', 'Hewan & Klasifikasi', 'Tauhid, Sirah', 'Fieldtrip kebun binatang / buku klasifikasi'),
    ('7–8', 'Tubuhku & Kebersihan', 'Tubuhku & Kesehatan', 'Fiqih, Adab', 'Fieldtrip klinik gigi / piramida makanan'),
    ('9–10', 'Buah & Makanan Halal', 'Makanan Halal & Thayyib', 'Fiqih, Adab', 'Projek 1 & market day halal'),
    ('11–12', 'Kendaraan & Adab Jalan', 'Kendaraan & Peta', 'Adab, Tauhid', 'Fieldtrip terminal / maket kota'),
    ('13–14', 'Cuaca & Alam Semesta', 'Alam Semesta & Waktu', 'Tauhid, Adab', 'Sains siklus hujan / jam matahari'),
    ('15–16', 'Lingkungan Sekolahku', 'Bumi & Benua', 'Adab, Tahfidz', 'Pentas hafalan & pameran globe'),
    ('17–18', 'Tanaman & Berkah Alam', 'Tanaman & Fotosintesis', 'Tauhid, Adab', 'Kebun mini / eksperimen cahaya'),
    ('19–20', 'Air & Hujan', 'Air & Siklus Hidup', 'Fiqih, Adab', 'Eksperimen terapung / filtrasi air'),
    ('21–22', 'Pekerjaan & Rezeki Halal', 'Profesi & Sedekah', 'Tauhid, Adab', 'Projek 2, market day & sedekah'),
    ('23–24', 'Rumahku & Tetanggaku', 'Kampungku & Sejarah', 'Adab, Sirah', 'Berkunjung tetangga / fieldtrip Trowulan'),
    ('25–26', 'Panca Indera & Nikmat Allah', 'Panca Indera & Sains', 'Tauhid, Adab', 'Pekan sains & pameran eksperimen'),
    ('27–28', 'Kisah Nabi & Hewan', 'Sirah: Ulama & Sahabat', 'Sirah, Adab', 'Pentas cerita / drama sirah'),
    ('29–30', 'Ramadhan & Amal', 'Ramadhan & Al-Qur’an', 'Fiqih, Tahfidz', 'Kaleng sedekah / buku doa Ramadhan'),
    ('31–32', 'Idul Fitri & Silaturahmi', 'Idul Fitri & Persiapan SD', 'Adab, Tahfidz', 'Wisuda tahfidz & pentas akhir'),
]
table(['Pekan', 'Tema TK A', 'Tema TK B', 'Fokus 8 Stars', 'Projek / Fieldtrip'],
      PROTA, widths=[1.4, 3.9, 3.9, 2.5, 4.7], size=8)

h2('5.2  Program Semester (Prosem)')
body('Program semester diturunkan dari prota dengan menambahkan pekan asesmen dan pekan libur, '
     'serta menyelaraskan dengan kalender hijriah untuk tema Ramadhan dan Idul Fitri.')
table(['Semester', 'Periode', 'Pekan Tema', 'Pekan Asesmen', 'Agenda Khusus'], [
    ['1', 'Juli – Desember 2027', 'Pekan 1–16', 'Pekan 9 dan 16', 'Masa Pengenalan Lingkungan Sekolah (2 pekan), Projek 1, pentas hafalan semester, pembagian rapor naratif'],
    ['2', 'Januari – Juni 2028', 'Pekan 17–32', 'Pekan 25 dan 32', 'Pekan Sains, peringatan Isra Mikraj, Ramadhan & buka bersama, Idul Fitri, Projek 2, wisuda tahfidz'],
], widths=[1.6, 3.6, 2.2, 2.6, 6.4], size=8.5)

h2('5.3  Asesmen Semester')
body('Pekan asesmen tidak berisi tema baru. Kegiatan diisi dengan observasi menyeluruh, portofolio, '
     'dan konferensi orang tua. Hasilnya menjadi dasar penyusunan rapor naratif dan perbaikan program '
     'semester berikutnya.')

pb()

# ============================================================ BAB VI
h1('BAB VI — MODUL AJAR DAN RENCANA HARIAN')

h2('6.1  Komponen Modul Ajar')
body('Setiap modul ajar (RPPH) memuat komponen minimal berikut:')
for x in ['Identitas: hari, tanggal, kelas, pekan ke-, nama ustadzah.',
          'Tema dan sub-tema pekan.',
          'Kode TP yang dituju (misalnya NABP.2, JD.3, DLM.5).',
          'Fokus 8 Stars pekan tersebut.',
          'Aktivitas per area Montessori untuk hari itu.',
          'Media, aparatus, dan bahan yang diperlukan.',
          'Rencana asesmen: indikator perilaku yang akan diamati.',
          'Rencana tindak lanjut bagi anak yang belum dan sudah mencapai.']:
    bullet(x)

h2('6.2  Prinsip Penyusunan RPPH')
for x in ['Satu tema pekan dipecah menjadi lima hari dengan aktivitas berbeda, bukan diulang sama.',
          'Setiap hari minimal ada satu aktivitas Practical Life dan satu aktivitas Sensorial.',
          'Blok tahsin dan tahfidz tidak boleh ditiadakan, sekalipun tema pekan bukan tema Al-Qur’an.',
          'Kegiatan dirancang untuk pengalaman langsung; menghindari lembar kerja berlebihan.',
          'Alokasi waktu disesuaikan kondisi anak; bila anak fokus lebih lama pada satu aktivitas, waktu boleh diperpanjang.']:
    bullet(x)

h2('6.3  Alur Penyusunan dan Reviu')
table(['Tahap', 'Pelaksana', 'Waktu', 'Keluaran'], [
    ['Penyusunan RPPH pekanan', 'Ustadzah kelas', 'Setiap Kamis untuk pekan berikutnya', 'Dokumen RPPH 5 hari'],
    ['Reviu dan persetujuan', 'Koordinator Kurikulum', 'Jumat', 'RPPH disetujui atau direvisi'],
    ['Pelaksanaan dan pencatatan', 'Ustadzah kelas', 'Setiap hari', 'Lembar observasi harian terisi'],
    ['Refleksi pekanan', 'Tim kelas', 'Jumat, 30 menit', 'Catatan perbaikan untuk pekan depan'],
    ['Reviu bulanan', 'Kepala Sekolah', 'Akhir bulan', 'Laporan capaian bulanan'],
], widths=[4.2, 3.4, 4.6, 4.2], size=8.5)

h2('6.4  Dokumen Pendamping')
body('KOSP ini disertai tiga dokumen turunan yang wajib digunakan bersamaan: '
     '(a) “RPPH 32 Pekan TK A dan TK B”; (b) “ATP 32 Pekan” berisi pemetaan kode TP per pekan; '
     '(c) “Formulir Cetak” berisi kartu setoran tahfidz, kartu tahsin, lembar observasi harian, '
     'kartu pembiasaan ibadah, dan rekap kelas.')

pb()

# ============================================================ BAB VII
h1('BAB VII — ASESMEN PERKEMBANGAN ANAK')

h2('7.1  Prinsip Asesmen')
for x in ['Autentik: dinilai dari kegiatan nyata anak, bukan dari ujian khusus.',
          'Berkelanjutan: dilakukan setiap hari melalui pengamatan, bukan hanya di akhir semester.',
          'Menyeluruh: mencakup ketiga elemen CP, bukan hanya kemampuan akademik.',
          'Tidak menghakimi: hasil asesmen menggambarkan perkembangan, bukan memberi label pada anak.',
          'Bermakna: hasil asesmen digunakan untuk memperbaiki pembelajaran, bukan sekadar dilaporkan.']:
    bullet(x)

h2('7.2  Bentuk dan Instrumen Asesmen')
table(['Bentuk', 'Instrumen', 'Frekuensi', 'Pelaksana'], [
    ['Observasi', 'Lembar Observasi Harian Anak', 'Harian', 'Ustadzah kelas'],
    ['Catatan anekdot', 'Kolom catatan peristiwa penting', 'Saat kejadian', 'Ustadzah kelas'],
    ['Hasil karya', 'Portofolio fisik dan galeri digital', 'Berkelanjutan', 'Ustadzah kelas'],
    ['Ceklis capaian', 'Lembar capaian 8 Stars dan lima area', 'Bulanan', 'Ustadzah kelas'],
    ['Kartu setoran', 'Kartu tahfidz dan kartu tahsin', 'Setiap pertemuan', 'Ustadzah tahsin'],
    ['Asesmen semester', 'Rekap seluruh instrumen di atas', 'Pekan 9, 16, 25, 32', 'Kepala Sekolah'],
], widths=[3.0, 6.0, 3.4, 4.0], size=8.5)

h2('7.3  Skala Capaian')
table(['Kode', 'Tingkatan', 'Deskripsi'], [
    ['BB', 'Belum Berkembang', 'Anak belum menunjukkan perilaku atau keterampilan meski telah dibantu dan dicontohkan.'],
    ['MB', 'Mulai Berkembang', 'Anak mulai menunjukkan dengan bantuan dan pengingat dari ustadzah.'],
    ['BSH', 'Berkembang Sesuai Harapan', 'Anak menunjukkan secara mandiri tanpa bantuan.'],
    ['BSB', 'Berkembang Sangat Baik', 'Anak menunjukkan secara konsisten dan mampu membantu atau mencontohkan kepada teman.'],
], widths=[1.6, 4.4, 10.4], size=9)

h2('7.4  Pelaporan kepada Orang Tua')
table(['Bentuk Laporan', 'Waktu', 'Isi'], [
    ['Laporan harian', 'Setiap hari via WhatsApp', 'Satu paragraf singkat dan satu foto kegiatan'],
    ['Kartu setoran', 'Setiap pertemuan', 'Capaian tahsin dan tahfidz hari itu'],
    ['Laporan bulanan', 'Akhir bulan', 'Capaian 8 Stars, catatan anekdot, rekomendasi kegiatan di rumah'],
    ['Rapor naratif', 'Akhir semester', 'Uraian perkembangan tiga elemen CP, capaian 8 Stars, rekomendasi'],
    ['Konferensi orang tua', 'Satu kali per semester', 'Pertemuan tatap muka membahas perkembangan anak'],
], widths=[3.6, 3.6, 9.2], size=8.5)

h2('7.5  Tindak Lanjut Hasil Asesmen')
body('Anak dengan capaian MB pada suatu TP diberi pengulangan aktivitas dengan tingkat kesulitan yang '
     'sama pada pekan berikutnya, bukan dinaikkan tingkatnya. Anak dengan capaian BSB diberi aktivitas '
     'pengayaan, misalnya menjadi teman pendamping bagi anak lain atau mengerjakan variasi aktivitas '
     'yang lebih menantang pada area yang sama.')
body('Anak yang menunjukkan hambatan perkembangan dalam dua bulan berturut-turut dibahas dalam rapat '
     'kasus bersama Kepala Sekolah dan orang tua, lalu dirujuk ke layanan profesional bila diperlukan. '
     'Sekolah tidak melakukan diagnosis dan tidak memberi label pada anak.')

h2('7.6  Layanan Inklusi')
body('Sejak tahun kedua, sekolah menerima murid berkebutuhan khusus dengan ketentuan yang disepakati '
     'bersama orang tua, meliputi: hasil asesmen awal oleh psikolog, rencana pembelajaran individual, '
     'penyesuaian aktivitas dan lingkungan, serta komunikasi berkala dengan pendamping terapi anak.')

pb()

# ============================================================ BAB VIII
h1('BAB VIII — PENGELOLAAN KELAS DAN LINGKUNGAN BELAJAR')

h2('8.1  Lingkungan yang Disiapkan (Prepared Environment)')
for x in ['Aparatus tersusun di rak terbuka sesuai tinggi anak dan dikelompokkan per area.',
          'Setiap aparatus hanya ada satu set, untuk melatih kesabaran menunggu giliran.',
          'Aparatus selalu dalam keadaan lengkap dan siap dipakai; diperiksa setiap Jumat.',
          'Bahan yang rusak segera diperbaiki atau disingkirkan, tidak dibiarkan di rak.',
          'Ruangan memiliki area tenang untuk anak yang butuh menenangkan diri.',
          'Pencahayaan cukup, sirkulasi udara baik, dan lantai aman untuk aktivitas duduk di bawah.']:
    bullet(x)

h2('8.2  Pengelompokan dan Rasio')
table(['Kelas', 'Usia', 'Pola', 'Jumlah Murid', 'Ustadzah'], [
    ['TK A', '3–4 tahun', 'Kelompok kecil dengan rotasi area', 'Maks 15', '1–2'],
    ['TK B', '4–6 tahun', 'Vertical grouping bersama TK A pada blok tertentu', 'Maks 15', '1–2'],
], widths=[2.2, 3.0, 6.4, 2.6, 2.2], size=9)

h2('8.3  Aturan Kelas (Ground Rules)')
body('Aturan dibuat singkat, positif, dan dapat dipahami anak. Rumusan yang digunakan sekolah:')
for x in ['Berjalan pelan di dalam kelas.',
          'Berbicara dengan suara lembut.',
          'Mengembalikan alat ke tempatnya setelah dipakai.',
          'Menunggu giliran dan berbagi.',
          'Menjaga tubuh sendiri dan tubuh teman.']:
    bullet(x)

h2('8.4  Rutinitas dan Transisi')
body('Anak usia dini membutuhkan kepastian urutan kegiatan. Seluruh transisi antar kegiatan diberi '
     'penanda: lagu, tepuk, atau bunyi bel lembut. Ustadzah mengumumkan kegiatan berikutnya dua menit '
     'sebelum transisi agar anak dapat menyelesaikan aktivitasnya dengan tuntas.')

h2('8.5  Penanganan Perilaku')
table(['Situasi', 'Tindakan Ustadzah', 'Yang Dihindari'], [
    ['Anak menangis saat ditinggal', 'Mendampingi, memvalidasi perasaan, mengalihkan dengan aktivitas Practical Life', 'Membujuk dengan ancaman atau hadiah berlebihan'],
    ['Anak berebut alat', 'Menunjukkan alat alternatif, melatih kalimat “boleh saya menunggu?”', 'Memisahkan anak sebagai hukuman'],
    ['Anak memukul atau melukai', 'Menghentikan segera, menenangkan, mengajak memperbaiki dan meminta maaf', 'Memarahi di depan teman-temannya'],
    ['Anak menolak kegiatan', 'Mengamati minat, menawarkan pilihan lain yang setara', 'Memaksa atau menakuti'],
    ['Anak bosan dan mengganggu', 'Memberi peran atau tanggung jawab kecil di kelas', 'Mengabaikan berlarut-larut'],
], widths=[3.6, 7.4, 5.4], size=8.5)

pb()

# ============================================================ BAB IX
h1('BAB IX — SUMBER DAYA MANUSIA DAN PENGEMBANGAN PROFESIONAL')

h2('9.1  Kualifikasi Minimum')
table(['Jabatan', 'Kualifikasi', 'Sertifikat Wajib'], [
    ['Kepala Sekolah', 'S1 PAUD/PAI, pengalaman 3 tahun', 'Montessori, Tilawati'],
    ['Ustadzah Kelas', 'S1 PAUD/PAI/jurusan relevan', 'Tilawati; Montessori dalam 6 bulan pertama'],
    ['Ustadzah Tahsin/Tahfidz', 'Lulus Tilawati level 6, hafal Juz 30', 'Tilawati, tahfidz'],
    ['Admin & AE PPDB', 'D3/S1', 'Pelatihan layanan pelanggan internal'],
], widths=[4.0, 7.0, 5.4], size=9)

h2('9.2  Pengembangan Profesional Berkelanjutan')
table(['Kegiatan', 'Frekuensi', 'Peserta'], [
    ['Pelatihan Montessori internal', '1 kali per bulan', 'Seluruh ustadzah'],
    ['Talaqqi dan perbaikan bacaan', '1 kali per pekan', 'Seluruh ustadzah'],
    ['Bedah RPPH dan refleksi pembelajaran', '1 kali per pekan', 'Ustadzah kelas'],
    ['Workshop parenting dan komunikasi orang tua', '1 kali per semester', 'Seluruh staf'],
    ['Sertifikasi eksternal Montessori dan Tilawati', 'Sesuai jadwal lembaga', 'Bertahap sesuai kebutuhan'],
], widths=[7.0, 4.0, 5.4], size=9)

h2('9.3  Supervisi')
body('Kepala Sekolah melakukan supervisi kelas minimal satu kali per bulan untuk setiap ustadzah '
     'menggunakan instrumen 12 butir (tercantum dalam Kit Rekrutmen). Hasil supervisi dibahas secara '
     'pribadi, bukan di depan forum, dan dituangkan dalam rencana perbaikan yang disepakati kedua pihak.')

h1('BAB X — KEMITRAAN ORANG TUA DAN MASYARAKAT')

h2('10.1  Program untuk Orang Tua')
for x in ['Tahsin for Parents — kelas membaca Al-Qur’an gratis bagi wali murid, satu kali per pekan.',
          'Webinar parenting Islam — satu kali per bulan dengan tema bergilir.',
          'Konferensi orang tua — satu kali per semester bersama ustadzah kelas.',
          'Grup diskusi wali murid — wadah bertanya dan berbagi pengalaman asuh.',
          'Kartu Pembiasaan Ibadah Mingguan — menghubungkan pembiasaan sekolah dengan rumah.',
          'Market day dan pentas kelas — melibatkan orang tua dalam kegiatan anak.']:
    bullet(x)

h2('10.2  Keterlibatan Masyarakat')
body('Sekolah menjalin kerja sama dengan masjid dan TPQ di sekitar Mojoanyar dan Sooko untuk kegiatan '
     'fieldtrip dan sosialisasi, dengan puskesmas untuk pemeriksaan kesehatan sederhana, serta dengan '
     'pengelola situs Trowulan untuk kegiatan edukasi sejarah lokal.')

h1('BAB XI — SUPERVISI, EVALUASI, DAN PENGEMBANGAN KURIKULUM')

h2('11.1  Siklus Evaluasi Kurikulum')
table(['Waktu', 'Kegiatan', 'Keluaran'], [
    ['Mingguan', 'Refleksi tim kelas terhadap pelaksanaan RPPH', 'Catatan perbaikan pekan berikutnya'],
    ['Bulanan', 'Rapat kurikulum dan reviu capaian anak', 'Laporan bulanan, penyesuaian aktivitas'],
    ['Akhir semester', 'Evaluasi menyeluruh pelaksanaan KOSP', 'Laporan evaluasi semester, usulan revisi'],
    ['Akhir tahun', 'Reviu KOSP dan penyusunan versi tahun berikutnya', 'KOSP revisi yang disahkan yayasan'],
], widths=[3.0, 7.4, 6.0], size=9)

h2('11.2  Indikator Keberhasilan Kurikulum')
for x in ['Minimal 80% murid mencapai BSH atau BSB pada setiap elemen CP di akhir tahun.',
          'Seluruh murid menyelesaikan Tilawati level 1–2 pada tahun pertama, dan level 3 pada akhir TK B.',
          'Rata-rata capaian hafalan 20–25 surah pendek pada akhir TK B.',
          'Kepuasan orang tua minimal 85% berdasarkan survei semester.',
          'Tidak ada keluhan tertulis terkait perlakuan tidak pantas terhadap anak.']:
    bullet(x)

pb()

# ============================================================ LAMPIRAN 1
h1('LAMPIRAN 1 — DAFTAR APARATUS MONTESSORI DAN MEDIA')
body('Daftar berikut menjadi acuan pengadaan. Rincian jumlah dan anggaran tersedia pada berkas '
     '“Inventaris Aparatus dan Media” dalam bentuk lembar kerja.', size=9.5, italic=True)

AP = [
    ('Practical Life', 'Transferring set (sendok, penjepit, pipet)', 'Melatih koordinasi tangan dan konsentrasi'),
    ('Practical Life', 'Pouring set (pitcher, gelas, jug-to-jug)', 'Melatih kontrol gerak dan ketelitian'),
    ('Practical Life', 'Dressing frame (kancing, resleting, tali, karet)', 'Melatih kemandirian berpakaian'),
    ('Practical Life', 'Folding, sweeping, mopping set', 'Melatih tanggung jawab dan merawat lingkungan'),
    ('Practical Life', 'Washing & polishing set', 'Melatih urutan kerja dan kebersihan'),
    ('Sensorial', 'Knob cylinder, cylinder block', 'Melatih persepsi ukuran dan genggaman'),
    ('Sensorial', 'Pink tower, brown stair, red rods', 'Mengenal dimensi dan urutan'),
    ('Sensorial', 'Color box 1–3, geometric cabinet', 'Mengenal warna dan bentuk geometri'),
    ('Sensorial', 'Sound boxes, fabric box, thermic tablets', 'Melatih indera pendengaran dan perabaan'),
    ('Language', 'Sandpaper letters, movable alphabet', 'Mengenal huruf dan menyusun kata'),
    ('Language', 'Object & picture cards, miniatur hewan', 'Menambah kosakata tiga bahasa'),
    ('Language', 'Metal insets, tracing tray', 'Melatih kesiapan menulis'),
    ('Math', 'Number rods, sandpaper numbers, spindle box', 'Mengenal bilangan dan jumlah'),
    ('Math', 'Golden beads, teen & ten board, stamp game', 'Memahami nilai tempat dan operasi hitung'),
    ('Culture', 'Globe, peta kontinen, bendera', 'Mengenal bumi dan negara'),
    ('Culture', 'Land & water form, siklus hidup', 'Mengenal bentuk alam dan makhluk hidup'),
    ('Culture', 'Time line, kalender, jam model', 'Memahami waktu dan urutan peristiwa'),
    ('Tahsin', 'Mushaf kecil, buku Tilawati 1–6, kartu hijaiyah', 'Pembelajaran baca Al-Qur’an'),
    ('Tahfidz', 'Kartu setoran, papan murojaah, audio murottal', 'Mendukung hafalan dan murojaah'),
    ('Media', 'Proyektor mini, speaker, mikrofon, papan tulis', 'Mendukung circle time dan presentasi anak'),
]
table(['Area', 'Aparatus / Media', 'Fungsi'], AP, widths=[3.2, 7.4, 5.8], size=8)

pb()

# ============================================================ LAMPIRAN 2 & 3
h1('LAMPIRAN 2 — DAFTAR BUKU DAN SUMBER BELAJAR')
table(['Kategori', 'Judul / Jenis', 'Penggunaan'], [
    ['Buku panduan guru', 'Buku Tilawati jilid 1–6 dan panduan pengajarannya', 'Tahsin harian'],
    ['Buku panduan guru', 'Panduan Montessori lima area', 'Pelatihan dan persiapan aktivitas'],
    ['Buku anak', 'Buku cerita 25 Nabi bergambar', 'Sirah dan circle time'],
    ['Buku anak', 'Buku adab dan doa harian bergambar', 'Adab & Fiqih'],
    ['Buku anak', 'Ensiklopedia hewan dan tumbuhan bergambar', 'Tema hewan dan tanaman'],
    ['Buku anak', 'Kamus bergambar tiga bahasa', 'Trilingual'],
    ['Audio', 'Murottal Juz 30 anak dan lagu islami', 'Hafalan dan pembiasaan'],
    ['Media digital', 'Video animasi kisah Nabi dan tata cara ibadah', 'Pengenalan konsep'],
    ['Media lepas', 'Kartu huruf, kartu angka, kartu tema, kartu hijaiyah', 'Aktivitas language dan math'],
], widths=[3.4, 8.0, 5.0], size=8.5)

h1('LAMPIRAN 3 — KALENDER AKADEMIK 2027/2028 (RINGKAS)')
table(['Periode', 'Kegiatan'], [
    ['Pekan 1 (awal Juli)', 'Masa Pengenalan Lingkungan Sekolah, observasi awal, pertemuan orang tua'],
    ['Pekan 2', 'Awal pembelajaran tema. Pembiasaan rutin dan penyesuaian'],
    ['Pekan 9', 'Asesmen tengah semester, market day halal'],
    ['Pekan 12', 'Puncak Projek 1 dan pameran karya'],
    ['Pekan 16', 'Asesmen akhir semester, pentas hafalan, pembagian rapor naratif, libur semester'],
    ['Pekan 17', 'Awal semester 2, penyegaran rutinitas'],
    ['Pekan 25', 'Asesmen tengah semester 2, Pekan Sains'],
    ['Pekan 29–30', 'Tema Ramadhan, buka puasa bersama, kaleng sedekah'],
    ['Pekan 31', 'Tema Idul Fitri dan silaturahmi, libur Idul Fitri menyesuaikan kalender'],
    ['Pekan 32', 'Asesmen akhir tahun, wisuda tahfidz, pentas akhir, pembagian rapor'],
], widths=[4.0, 12.4], size=9)
body('Tanggal pasti hari besar keagamaan dan nasional mengikuti kalender resmi pemerintah dan '
     'ditetapkan dalam kalender akademik terpisah yang disahkan Kepala Sekolah.', size=9, italic=True)

pb()

# ============================================================ LAMPIRAN 4
h1('LAMPIRAN 4 — FORMAT RAPOR NARATIF')
body('Rapor diberikan satu kali per semester. Tidak memuat angka maupun peringkat kelas.', size=9.5, italic=True)

t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Nama anak', ''), ('Kelas', ''), ('Semester / Tahun ajaran', ''), ('Nama ustadzah', ''),
    ('Jumlah kehadiran', ''),
    ('1. Nilai Agama dan Budi Pekerti', 'Uraian naratif 2–3 kalimat + bukti foto/karya'),
    ('   Capaian 8 Stars', 'Tabel capaian per bintang: BB / MB / BSH / BSB'),
    ('2. Jati Diri', 'Uraian naratif tentang kemandirian, emosi, sosial, dan motorik'),
    ('3. Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, dan Seni', 'Uraian naratif capaian bahasa, berhitung, pengamatan, dan seni'),
    ('Capaian Tahsin', 'Level Tilawati yang dikuasai'),
    ('Capaian Tahfidz', 'Daftar surah yang dihafal beserta jumlah ayat'),
    ('Kekuatan anak', 'Dua sampai tiga hal yang menonjol'),
    ('Hal yang perlu didampingi', 'Satu sampai dua hal, disampaikan dengan bahasa positif'),
    ('Rekomendasi untuk orang tua', 'Dua kegiatan konkret yang dapat dilakukan di rumah'),
    ('Catatan ustadzah', ''),
    ('Tanda tangan ustadzah', 'Tanda tangan orang tua'),
]:
    cells = t.add_row().cells
    ct(cells[0], k, bold=True, size=9); shade(cells[0], 'F4F8F6'); ct(cells[1], v, size=9)
for r in t.rows:
    r.cells[0].width = Cm(5.6); r.cells[1].width = Cm(10.8)

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('Dokumen ini merupakan bagian tidak terpisahkan dari RPPH 32 Pekan, ATP 32 Pekan, '
              'dan Formulir Cetak yang telah disusun. Setiap perubahan wajib melalui persetujuan '
              'Kepala Sekolah dan diketahui Yayasan.')
r.italic = True; r.font.size = Pt(9); r.font.color.rgb = MUTED

doc.save('/home/user/Kurikulum/KOSP_Kurikulum_Operasional_AlMultazam.docx')
print('saved KOSP')
