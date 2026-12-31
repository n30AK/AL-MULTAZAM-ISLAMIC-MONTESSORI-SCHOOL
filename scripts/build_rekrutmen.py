#!/usr/bin/env python3
"""Kit Rekrutmen Ustadzah & AE PPDB — Al-Multazam Islamic Montessori School"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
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

for s in doc.sections:
    s.top_margin = Cm(2.2); s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.5); s.right_margin = Cm(2.3)


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexc)
    tcPr.append(shd)


def ct(cell, text, bold=False, color=None, size=9, align=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    if align: p.alignment = align
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '10'); b.set(qn('w:space'), '3'); b.set(qn('w:color'), 'C9A227')
    pbdr.append(b); pPr.append(pbdr)


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = GOLD
    return p


def body(text, size=10.5, italic=False, align_just=True):
    p = doc.add_paragraph()
    if align_just: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text); r.italic = italic; r.font.size = Pt(size)
    return p


def bullet(text, size=10):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text).font.size = Pt(size)


def num(text, size=10):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text).font.size = Pt(size)


def table(headers, rows, widths=None, sizes=9):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A')
        ct(c, htxt, bold=True, color=WHITE, size=sizes)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), size=sizes, bold=(i == 0 and len(headers) > 2))
            if ri % 2 == 1: shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pagebreak():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ================================ COVER ================================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(50)
r = p.add_run('KIT REKRUTMEN TENAGA PENDIDIK & STAF')
r.bold = True; r.font.size = Pt(12); r.font.color.rgb = GOLD

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(26); r.font.color.rgb = GREEN

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('Lowongan · Seleksi · Template Lamaran · Instrumen Wawancara')
r.font.size = Pt(11); r.font.color.rgb = MUTED

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('Diperuntukkan bagi: Kepala Sekolah · Ustadzah Kelas · Admin & Account Executive PPDB')
r.font.size = Pt(10); r.font.color.rgb = INK

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(50)
r = p.add_run('Divisi SDM · YPI Al-Multazam Mojokerto · 2026')
r.font.size = Pt(10); r.font.color.rgb = MUTED

pagebreak()

# ================================ RINGKASAN ================================
h1('GAMBARAN UMUM REKRUTMEN')
body('Sekolah akan membuka tiga posisi inti pada tahap awal. Seluruh rekrutmen dilakukan oleh Kepala '
     'Sekolah bersama Divisi SDM Yayasan, dengan memperhatikan dua hal: kompetensi teknis Montessori '
     'dan Tilawati, serta kesesuaian akhlak dan adab sebagai teladan bagi anak.')

table(
    ['Posisi', 'Jumlah', 'Status', 'Perkiraan Honor', 'Target Masuk'],
    [
        ['Kepala Sekolah', '1 orang', 'Full time', 'Rp3.000.000', 'Bulan 1'],
        ['Ustadzah Kelas', '2 orang', 'Full time', 'Rp2.000.000', 'Bulan 2'],
        ['Admin & AE PPDB', '1 orang', 'Full time', 'Rp1.800.000', 'Bulan 2'],
        ['Operator Dapodik', '1 orang', 'Part time / rangkap', 'Rp700.000', 'Bulan 4'],
    ],
    widths=[4.4, 2.6, 3.4, 3.4, 3.0]
)

h2('Prinsip Seleksi')
for x in ['Akhlak dan adab dinilai lebih dulu, baru kompetensi teknis.',
          'Semua kandidat ustadzah wajib mengikuti tes baca Al-Qur’an (tahsin) langsung.',
          'Kandidat yang belum bersertifikat Montessori tetap diterima bila bersedia mengikuti pelatihan dalam 6 bulan pertama.',
          'Diutamakan alumni Al-Multazam, alumni pondok pesantren, dan kandidat domisili Mojokerto atau sekitarnya.',
          'Setiap kandidat mendapat kepastian hasil maksimal 7 hari kerja setelah wawancara akhir.']:
    bullet(x)

# ================================ LOWONGAN 1 ================================
h1('TEKS LOWONGAN KERJA (SIAP UNGGAH)')

h2('Lowongan 1 — Kepala Sekolah TK Islam Montessori')
body('TK Al-Multazam Islamic Montessori School, sekolah Islam berbasis Montessori di bawah Yayasan '
     'Pendidikan Islam Al-Multazam Mojokerto (berdiri 1994), membuka kesempatan bagi profesional '
     'pendidikan untuk bergabung sebagai Kepala Sekolah.')

body('Kualifikasi:', size=10)
for x in ['Perempuan, usia maksimal 45 tahun, berdomisili di Mojokerto atau sekitarnya.',
          'S1 Pendidikan Anak Usia Dini / Pendidikan Islam / psikologi pendidikan (minimal IPK 3,00).',
          'Pengalaman minimal 3 tahun mengelola TK atau PAUD, diutamakan pernah menjadi kepala sekolah atau wakil.',
          'Memiliki atau bersedia mengikuti sertifikasi Montessori dan Tilawati.',
          'Lancar membaca Al-Qur’an dengan tajwid yang benar.',
          'Menguasai Kurikulum Merdeka PAUD dan administrasi Dapodik.',
          'Mampu memimpin tim kecil, menyusun program kerja, dan berkomunikasi baik dengan orang tua.']:
    bullet(x)

body('Tanggung Jawab Utama:', size=10)
for x in ['Memimpin operasional harian sekolah dan memastikan mutu pembelajaran sesuai 8 Stars Program.',
          'Melakukan supervisi kelas terhadap setiap ustadzah minimal satu kali per bulan.',
          'Menyusun program kerja tahunan, kalender akademik, dan laporan evaluasi semester.',
          'Menjadi penghubung utama dengan Yayasan, Dinas Pendidikan, dan orang tua murid.',
          'Mendampingi proses perizinan, NPSN, Dapodik, dan akreditasi.']:
    bullet(x)

body('Fasilitas: honor pokok, tunjangan jabatan, tunjangan pendidikan anak, pelatihan bersertifikat, '
     'lingkungan kerja berbasis pesantren.', italic=True, size=9.5)

h2('Lowongan 2 — Ustadzah Kelas Montessori (2 Orang)')
body('Kualifikasi:', size=10)
for x in ['Perempuan, usia 22–35 tahun, berdomisili di Mojokerto atau sekitarnya.',
          'S1 PG-PAUD / PAI / Pendidikan Bahasa Arab / jurusan relevan.',
          'Lancar membaca Al-Qur’an (wajib mengikuti tes tahsin).',
          'Menyukai anak, sabar, kreatif, dan bersedia bekerja dalam tim.',
          'Bersedia mengikuti pelatihan Montessori dan Tilawati yang difasilitasi sekolah.',
          'Diutamakan memiliki pengalaman mengajar TK/TPQ atau sertifikat Montessori.']:
    bullet(x)

body('Tanggung Jawab Utama:', size=10)
for x in ['Menyusun dan melaksanakan RPPH harian sesuai tema pekan yang ditetapkan.',
          'Mendampingi anak dalam aktivitas lima area Montessori.',
          'Mengisi kartu setoran tahsin dan tahfidz setiap pertemuan.',
          'Menulis catatan observasi harian anak dan laporan naratif bulanan.',
          'Menjaga adab, kebersihan, dan keamanan kelas.']:
    bullet(x)

h2('Lowongan 3 — Admin & Account Executive PPDB')
body('Kualifikasi:', size=10)
for x in ['Perempuan atau laki-laki, usia 20–35 tahun.',
          'D3/S1 semua jurusan, diutamakan komunikasi, administrasi, atau pemasaran.',
          'Ramah, komunikatif, dan terampil menulis pesan WhatsApp yang sopan dan jelas.',
          'Menguasai Microsoft Office / Google Workspace dan WhatsApp Business.',
          'Mampu membuat konten sederhana untuk Instagram dan TikTok (nilai tambah).',
          'Menyukai dunia pendidikan dan memiliki pemahaman dasar tentang sekolah Islam.']:
    bullet(x)

body('Tanggung Jawab Utama:', size=10)
for x in ['Menjawab calon orang tua melalui WhatsApp dengan respons cepat dan ramah.',
          'Mengatur jadwal sekolah survey dan observasi calon murid.',
          'Mengelola data pendaftaran, brosur, dan pricelist.',
          'Membuat konten media sosial harian bersama tim kurikulum.',
          'Menjadi penghubung antara orang tua dan Kepala Sekolah.']:
    bullet(x)

pagebreak()

# ================================ TEMPLATE SURAT LAMARAN ================================
h1('TEMPLATE SURAT LAMARAN KERJA')
body('Template berikut dapat diberikan kepada pelamar atau dipublikasikan bersama teks lowongan. '
     'Pelamar diharapkan mengirimkan surat lamaran, CV, fotokopi ijazah, dan sertifikat pendukung '
     'dalam satu berkas PDF.', italic=True, size=9.5)

h2('Format A — Lamaran untuk Posisi Ustadzah Kelas')

surat = [
    ('Mojokerto, _________ 2027', None),
    (None, None),
    ('Kepada Yth.\nKepala Sekolah\nTK Al-Multazam Islamic Montessori School\nJl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto', None),
    (None, None),
    ('Assalamu’alaikum warahmatullahi wabarakatuh,', None),
    (None, None),
    ('Dengan hormat,', None),
    ('Berdasarkan informasi lowongan pekerjaan yang saya peroleh dari ______________ mengenai '
     'kebutuhan Ustadzah Kelas di TK Al-Multazam Islamic Montessori School, dengan ini saya mengajukan '
     'diri untuk mengisi posisi tersebut.', None),
    ('Adapun data diri saya sebagai berikut:', None),
]
for line, _ in surat:
    if line is None:
        doc.add_paragraph()
    else:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        for j, seg in enumerate(line.split('\n')):
            r = p.add_run(seg)
            r.font.size = Pt(10.5)
            if j < len(line.split('\n')) - 1:
                r.add_break()

t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [('Nama Lengkap', ''), ('Tempat / Tanggal Lahir', ''), ('Pendidikan Terakhir', ''),
             ('Jurusan', ''), ('Domisili', ''), ('Nomor WhatsApp', ''),
             ('Pengalaman Mengajar', ''), ('Sertifikat yang Dimiliki', '')]:
    cells = t.add_row().cells
    ct(cells[0], k, bold=True, size=9.5); shade(cells[0], 'F4F8F6'); ct(cells[1], v, size=9.5)
for r in t.rows:
    r.cells[0].width = Cm(5.5); r.cells[1].width = Cm(10.5)

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = p.add_run('Sebagai bahan pertimbangan, saya lampirkan CV, fotokopi ijazah terakhir, transkrip nilai, '
              'sertifikat tahsin, serta foto terbaru. Saya memiliki kesungguhan untuk mendidik anak usia dini '
              'berdasarkan Al-Qur’an dan Sunnah, dan bersedia mengikuti seluruh tahapan seleksi serta pelatihan '
              'yang diselenggarakan sekolah.')
r.font.size = Pt(10.5)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = p.add_run('Demikian surat lamaran ini saya sampaikan. Atas perhatian dan kesempatan yang diberikan, '
              'saya mengucapkan terima kasih.')
r.font.size = Pt(10.5)
p = doc.add_paragraph()
r = p.add_run('Wassalamu’alaikum warahmatullahi wabarakatuh.'); r.font.size = Pt(10.5)

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('Hormat saya,\n\n\n\n( ______________________ )\nNama jelas'); r.font.size = Pt(10.5)

h2('Format B — Lamaran untuk Posisi Admin & AE PPDB')
body('Sama dengan Format A, dengan penyesuaian pada baris pembuka: “...mengenai kebutuhan Admin & '
     'Account Executive PPDB..., dengan ini saya mengajukan diri untuk mengisi posisi tersebut.” '
     'Bagian pengalaman mengajar diganti menjadi pengalaman kerja, dan pelamar dianjurkan melampirkan '
     'contoh tulisan atau portofolio konten media sosial bila ada.', size=9.5, italic=True)

pagebreak()

# ================================ ALUR SELEKSI ================================
h1('ALUR SELEKSI')
table(
    ['Tahap', 'Kegiatan', 'Durasi', 'Penilai', 'Keluaran'],
    [
        ['1', 'Seleksi berkas (surat lamaran, CV, ijazah, sertifikat)', '3 hari', 'Divisi SDM', 'Daftar kandidat lolos'],
        ['2', 'Tes baca Al-Qur’an (tahsin & makhraj)', '15 menit/kandidat', 'Ustadzah senior', 'Nilai tahsin 1–5'],
        ['3', 'Wawancara kompetensi & adab', '45 menit/kandidat', 'Kepala Sekolah + SDM', 'Skor wawancara'],
        ['4', 'Micro teaching / simulasi kelas', '20 menit', 'Kepala Sekolah + 1 ustadzah', 'Skor praktik'],
        ['5', 'Wawancara akhir & penawaran', '30 menit', 'Pengurus Yayasan', 'Keputusan & kontrak'],
    ],
    widths=[1.4, 7.2, 3.0, 4.2, 3.6]
)
body('Pengumuman hasil setiap tahap dikirim melalui WhatsApp maksimal 3 hari setelah tahap dilaksanakan. '
     'Kandidat yang tidak lolos tetap mendapat pemberitahuan resmi.', size=9.5, italic=True)

h1('INSTRUMEN WAWANCARA (SKOR 1–5)')
body('Setiap jawaban dinilai dengan skala 1 (kurang) sampai 5 (sangat baik). Nilai minimum lolos adalah '
     'rata-rata 3,5 dengan tidak ada butir bernilai 1 pada aspek akidah dan adab.', size=9.5, italic=True)

table(
    ['No', 'Aspek', 'Pertanyaan Inti', 'Skor'],
    [
        ['1', 'Akidah & motivasi', 'Mengapa Anda ingin mengajar di sekolah Islam Montessori? Apa yang Anda pahami tentang mendidik anak sesuai Qur’an & Sunnah?', ''],
        ['2', 'Adab & keteladanan', 'Ceritakan bagaimana Anda menangani anak yang berbuat salah. Bagaimana Anda menjaga adab di depan anak?', ''],
        ['3', 'Kompetensi PAUD', 'Bagaimana Anda menyusun kegiatan untuk anak yang berbeda tahap perkembangan dalam satu kelas?', ''],
        ['4', 'Pemahaman Montessori', 'Apa yang Anda ketahui tentang prepared environment dan freedom with limits?', ''],
        ['5', 'Tahsin & tahfidz', 'Level Tilawati Anda saat ini? Bagaimana Anda mengajarkan huruf hijaiyah pada anak 4 tahun?', ''],
        ['6', 'Kemandirian & inisiatif', 'Ceritakan satu masalah di kelas sebelumnya dan bagaimana Anda menyelesaikannya.', ''],
        ['7', 'Kolaborasi', 'Bagaimana Anda menanggapi masukan rekan kerja yang berbeda pendapat?', ''],
        ['8', 'Komunikasi orang tua', 'Bagaimana Anda menyampaikan perkembangan anak yang kurang baik kepada orang tua?', ''],
        ['9', 'Kesesuaian nilai', 'Apa pendapat Anda tentang anak yang belum bisa membaca di usia 5 tahun?', ''],
        ['10', 'Komitmen', 'Apakah Anda bersedia mengikuti pelatihan Montessori dan Tilawati minimal 6 bulan ke depan?', ''],
    ],
    widths=[1.0, 3.4, 11.0, 1.6]
)

h2('Penilaian Praktik Mengajar (Micro Teaching)')
table(
    ['Aspek yang Diamati', 'Bobot', 'Catatan'],
    [
        ['Pembukaan dan pengelolaan kelas', '20%', ''],
        ['Kejelasan instruksi dan bahasa yang digunakan', '20%', ''],
        ['Penggunaan alat peraga / aparatus', '20%', ''],
        ['Interaksi dengan anak: hangat, sabar, adab terjaga', '25%', ''],
        ['Penutupan dan refleksi', '15%', ''],
    ],
    widths=[9.0, 2.4, 5.6]
)

pagebreak()

# ================================ ORIENTASI ================================
h1('PROGRAM ORIENTASI 30 HARI PERTAMA')
body('Ustadzah baru tidak langsung dilepas. Selama 30 hari pertama, dilakukan pendampingan terstruktur.')
table(
    ['Pekan', 'Fokus', 'Kegiatan', 'Evaluasi'],
    [
        ['1', 'Pengenalan nilai', 'Membaca panduan sekolah, mengamati kelas, hafal 8 Stars', 'Wawancara lisan'],
        ['2', 'Pendampingan', 'Mendampingi ustadzah senior, menyusun 1 RPPH dengan bimbingan', 'Review RPPH'],
        ['3', 'Praktik terbatas', 'Mengajar 30 menit dengan pendampingan, mengisi kartu setoran', 'Observasi kelas'],
        ['4', 'Praktik penuh', 'Mengajar penuh satu pekan dengan supervisi', 'Instrumen supervisi 12 butir'],
    ],
    widths=[1.6, 3.4, 8.0, 4.0]
)

h1('INSTRUMEN SUPERVISI KELAS (12 BUTIR)')
body('Digunakan Kepala Sekolah satu kali per bulan untuk setiap ustadzah. Skala 1–4.', size=9.5, italic=True)
table(
    ['No', 'Butir Pengamatan', '1', '2', '3', '4'],
    [
        ['1', 'Ustadzah membuka kelas dengan salam dan doa', '', '', '', ''],
        ['2', 'Kelas tertata dan aparatus siap digunakan', '', '', '', ''],
        ['3', 'Ustadzah menggunakan bahasa yang lembut dan jelas', '', '', '', ''],
        ['4', 'Anak diberi kesempatan memilih aktivitas', '', '', '', ''],
        ['5', 'Aparatus digunakan sesuai prosedur Montessori', '', '', '', ''],
        ['6', 'Blok tahsin dan tahfidz terlaksana sesuai jadwal', '', '', '', ''],
        ['7', 'Nilai 8 Stars diintegrasikan dalam kegiatan', '', '', '', ''],
        ['8', 'Ustadzah menangani perilaku anak tanpa kekerasan verbal', '', '', '', ''],
        ['9', 'Anak terlibat aktif, bukan hanya menonton', '', '', '', ''],
        ['10', 'Catatan observasi anak diisi pada hari yang sama', '', '', '', ''],
        ['11', 'Kelas ditutup dengan refleksi dan doa', '', '', '', ''],
        ['12', 'Kebersihan dan keamanan kelas terjaga', '', '', '', ''],
    ],
    widths=[1.0, 11.4, 1.2, 1.2, 1.2, 1.2]
)

h1('POKOK PERJANJIAN KERJA (RINGKAS)')
body('Perjanjian kerja dibuat tertulis dan ditandatangani kedua pihak sebelum hari pertama bekerja. '
     'Poin-poin minimal yang perlu dimuat:', size=9.5)
for x in ['Identitas para pihak dan jabatan yang diemban.',
          'Masa berlaku perjanjian dan ketentuan perpanjangan.',
          'Besaran honor, tunjangan, serta jadwal pembayaran.',
          'Jam kerja, hari libur, dan ketentuan izin.',
          'Kewajiban menjaga adab, kerahasiaan data murid, dan nama baik lembaga.',
          'Ketentuan pakaian kerja (seragam, hijab syar’i) dan atribut.',
          'Sanksi atas pelanggaran, termasuk larangan tindak kekerasan terhadap anak.',
          'Ketentuan pengunduran diri dan pemberitahuan sebelumnya.',
          'Pasal penutup dan tanda tangan di atas meterai.']:
    bullet(x)

h1('CHECKLIST REKRUTMEN')
table(
    ['No', 'Item', 'PIC', 'Selesai'],
    [
        ['1', 'Menyusun dan mempublikasikan teks lowongan', 'Divisi SDM', '☐'],
        ['2', 'Menyiapkan kanal pendaftaran (WhatsApp / email)', 'Admin', '☐'],
        ['3', 'Menyusun jadwal seleksi dan menghubungi pelamar', 'Admin', '☐'],
        ['4', 'Menyiapkan lembar tes tahsin dan penilai', 'Ustadzah senior', '☐'],
        ['5', 'Menyiapkan ruang dan instrumen micro teaching', 'Kepala Sekolah', '☐'],
        ['6', 'Menyiapkan draft perjanjian kerja', 'Divisi SDM', '☐'],
        ['7', 'Menyiapkan paket orientasi 30 hari', 'Kepala Sekolah', '☐'],
        ['8', 'Mengarsipkan seluruh berkas pelamar', 'Admin', '☐'],
    ],
    widths=[1.0, 9.6, 4.2, 2.2]
)

doc.save('/home/user/Kit_Rekrutmen_AlMultazam_Montessori.docx')
print('saved recruitment kit')
