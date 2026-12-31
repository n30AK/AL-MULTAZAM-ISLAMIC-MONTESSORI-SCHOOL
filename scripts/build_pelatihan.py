#!/usr/bin/env python3
"""Modul Pelatihan Montessori 12 Pertemuan untuk Ustadzah Baru"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A); GOLD = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68); INK = RGBColor(0x22, 0x31, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(9.5); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.08
s0 = doc.sections[0]
s0.orientation = WD_ORIENT.LANDSCAPE
s0.page_width, s0.page_height = Cm(29.7), Cm(21.0)
s0.top_margin = Cm(1.4); s0.bottom_margin = Cm(1.2)
s0.left_margin = Cm(1.4); s0.right_margin = Cm(1.2)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8.2):
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.space_before = Pt(0.5)
    r = p.add_run(t); r.bold = b; r.font.size = Pt(sz)
    if col: r.font.color.rgb = col


def h1(t, sz=13):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(sz); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr(); pb = OxmlElement('w:pBdr'); bt = OxmlElement('w:bottom')
    bt.set(qn('w:val'), 'single'); bt.set(qn('w:sz'), '10'); bt.set(qn('w:space'), '3'); bt.set(qn('w:color'), 'C9A227')
    pb.append(bt); pPr.append(pb)


def h2(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(7); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = GOLD


def body(t, sz=9.5, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(t); r.italic = italic; r.font.size = Pt(sz)


def bullet(t, sz=9):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.65)
    p.paragraph_format.space_after = Pt(1)
    p.add_run(t).font.size = Pt(sz)


def table(headers, rows, widths=None, sz=7.9):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A'); ct(c, htxt, True, WHITE, sz)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), sz=sz, b=(i == 0))
            if ri % 2 == 1: shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------- COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(42)
r = p.add_run('MODUL PELATIHAN MONTESSORI'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('12 PERTEMUAN UNTUK USTADZAH BARU')
r.bold = True; r.font.size = Pt(23); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(9)
r = p.add_run('TK Al-Multazam Islamic Montessori School')
r.font.size = Pt(11.5); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(22)
r = p.add_run('“Bukan sekadar teknik mengajar, melainkan cara memandang anak.”')
r.italic = True; r.font.size = Pt(10)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(24)
r = p.add_run('Divisi Kurikulum · YPI Al-Multazam Mojokerto · Draf 1.0 · 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- KERANGKA
h1('A.  KERANGKA PELATIHAN')
body('Pelatihan dirancang untuk ustadzah baru yang belum memiliki sertifikasi Montessori, maupun yang sudah '
     'memilikinya namun perlu menyelaraskan praktik dengan kurikulum 8 Stars sekolah. Seluruh materi '
     'disampaikan dengan pendekatan yang sama seperti anak belajar: praktik langsung, bukan ceramah.')

table(['Aspek', 'Keterangan'], [
    ['Total pertemuan', '12 pertemuan × 90 menit'],
    ['Jadwal', 'Dua pertemuan per pekan selama 6 pekan, dilaksanakan sebelum tahun ajaran dimulai'],
    ['Peserta', 'Ustadzah baru, dan ustadzah lama sebagai penyegaran (wajib mengikuti minimal 4 pertemuan)'],
    ['Fasilitator', 'Kepala Sekolah, ustadzah senior, dan pengasuh pesantren untuk materi keislaman'],
    ['Metode', '20% teori, 60% praktik dengan apparatus, 20% refleksi dan diskusi kasus'],
    ['Syarat lulus', 'Kehadiran minimal 11 dari 12 pertemuan, praktik micro teaching dinilai minimal BSH, dan portofolio tugas lengkap'],
    ['Sertifikat', 'Diterbitkan sekolah; dicatat sebagai bagian pengembangan profesional di berkas SDM'],
], widths=[4.0, 23.2], sz=8.6)

h2('A.1  Peta Kompetensi')
table(['Kompetensi', 'Pertemuan', 'Bukti'], [
    ['Memahami filosofi dan sikap dasar pendidik Montessori', '1, 2', 'Refleksi tertulis'],
    ['Menyiapkan dan merawat lingkungan belajar', '3', 'Checklist ruang kelas'],
    ['Menguasai presentasi apparatus lima area', '4, 5, 6, 7', 'Praktik terbimbing'],
    ['Mengintegrasikan 8 Stars ke dalam kegiatan', '8', 'RPPH yang dibuat sendiri'],
    ['Mengamati, mencatat, dan menilai perkembangan anak', '9', 'Lembar observasi terisi'],
    ['Mengelola kelas dan perilaku tanpa kekerasan', '10, 11', 'Simulasi kasus'],
    ['Mengajar secara utuh dan berkelanjutan', '12', 'Micro teaching dinilai'],
], widths=[10.0, 4.0, 5.2], sz=8.6)

pb()

# ---------------- SESI
h1('B.  RINCIAN 12 PERTEMUAN')

SESI = [
    ('1', 'Siapa Montessori, dan mengapa metode ini ada',
     'Mengenali akar metode dan perbedaannya dengan pendidikan klasikal',
     'Kisah Maria Montessori menangani anak-anak di Roma; prinsip dasar: anak membangun dirinya sendiri; '
     'hubungan metode dengan pandangan Islam tentang fitrah',
     'Diskusi, video pendek, refleksi',
     'Menulis 1 halaman: “Sekolah seperti apa yang saya ingat, dan sekolah seperti apa yang ingin saya bangun”'),
    ('2', 'Peran ustadzah: pendamping, bukan pemberi perintah',
     'Memahami tiga peran ustadzah dan sikap dasar yang harus dimiliki',
     'Pengamat, fasilitator, teladan; konsep “bantuan minimal”; kapan mendekat dan kapan mundur; '
     'bahasa yang menumbuhkan vs mematahkan',
     'Latihan berpasangan: mengubah 10 kalimat larangan menjadi kalimat arahan',
     'Merekam diri sendiri memberi satu instruksi, lalu menilai nada suara'),
    ('3', 'Lingkungan yang disiapkan (prepared environment)',
     'Mampu menata dan merawat ruang kelas Montessori',
     'Rak per area, tinggi jangkauan anak, satu set per alat, estetika dan keteraturan, '
     'alur gerak anak, sudut tenang, keselamatan',
     'Praktik menata satu area kelas bersama-sama',
     'Menyusun denah kelas sendiri beserta alasan penataannya'),
    ('4', 'Area Practical Life',
     'Menguasai presentasi minimal 8 aktivitas practical life',
     'Transferring, pouring, folding, dressing frame, washing, polishing; '
     'urutan kerja kiri ke kanan; kontrol kesalahan; tujuan tidak langsung (konsentrasi, kemandirian)',
     'Praktik apparatus berpasangan, saling menilai',
     'Video praktik 2 menit untuk satu aktivitas'),
    ('5', 'Area Sensorial',
     'Menguasai presentasi pink tower, brown stair, knob cylinder, color box',
     'Isolasi kualitas; tiga tahap presentasi (penamaan, pengenalan, pengingatan); '
     'kontrol kesalahan bawaan alat; hubungan sensorial ke matematika',
     'Praktik apparatus dan latihan tiga tahap',
     'Mempresentasikan satu apparatus kepada fasilitator'),
    ('6', 'Area Language & Trilingual',
     'Menguasai jalur literasi Montessori dan integrasi tiga bahasa',
     'Sandpaper letters, movable alphabet, metal insets; urutan bunyi–huruf–kata–kalimat; '
     'cara memasukkan kosakata Inggris dan Arab tanpa membebani anak',
     'Latihan bunyi huruf dan penyusunan kata',
     'Membuat 20 kartu kosakata tiga bahasa untuk satu tema'),
    ('7', 'Area Math & Culture',
     'Menguasai konsep bilangan konkret hingga abstrak',
     'Number rods, spindle box, golden beads, teen board; nilai tempat; '
     'peta, globe, siklus hidup, garis waktu; menghubungkan Culture dengan tema pekan',
     'Praktik golden beads berpasangan',
     'Menyusun urutan pengenalan bilangan untuk satu semester'),
    ('8', 'Menyatukan 8 Stars ke dalam kegiatan',
     'Mampu memetakan muatan keislaman ke aktivitas harian',
     'Tauhid, adab, fiqih, sirah, tahsin, tahfidz, trilingual, Montessori; '
     'membaca KOSP dan ATP; cara membaca kode TP pada RPPH',
     'Bedah RPPH nyata pekan 1–4',
     'Menyusun 5 RPPH lengkap untuk satu pekan dengan kode TP benar'),
    ('9', 'Observasi, pencatatan, dan asesmen',
     'Mampu mengisi instrumen dengan jujur dan bermakna',
     'Skala BB/MB/BSH/BSB; catatan anekdot; portofolio; kartu setoran tahfidz dan tahsin; '
     'rapor naratif; kesalahan umum dalam menilai',
     'Latihan menilai 3 rekaman video anak',
     'Mengisi 5 lembar observasi harian dari rekaman yang disediakan'),
    ('10', 'Mengelola kelas sehari-hari',
     'Mampu menjalankan alur harian tanpa kebingungan',
     'Alur 07.30–11.00; transisi dengan lagu dan penanda; aturan kelas positif; '
     'mengelola anak baru dan anak yang menangis; menjaga waktu tanpa terburu-buru',
     'Simulasi satu hari penuh tanpa anak',
     'Menyusun skrip transisi untuk 5 momen perpindahan kegiatan'),
    ('11', 'Menangani perilaku tanpa kekerasan',
     'Memiliki respons yang tepat untuk 8 situasi sulit',
     'Berebut, memukul, menolak, menangis, tantrum, bosan, mengganggu, dan melukai diri; '
     'batas tegas antara disiplin dan kekerasan; kapan memanggil Kepala Sekolah',
     'Role play berpasangan dengan skenario kasus nyata',
     'Menulis rencana respons pribadi untuk 5 situasi tersulit'),
    ('12', 'Micro teaching dan evaluasi',
     'Mendemonstrasikan kemampuan mengajar secara utuh',
     'Mengajar 20 menit dengan 3–4 teman sebagai “anak”; dinilai dengan instrumen 12 butir; '
     'umpan balik langsung; rencana pengembangan diri 3 bulan',
     'Praktik dan penilaian',
     'Portofolio lengkap + rencana 90 hari pertama'),
]
table(['No', 'Tema', 'Tujuan Pembelajaran', 'Materi Inti', 'Metode', 'Tugas'],
      SESI, widths=[1.0, 3.6, 4.4, 8.6, 3.6, 5.0], sz=7.6)

pb()

# ---------------- PENILAIAN
h1('C.  INSTRUMEN PENILAIAN PELATIHAN')

h2('C.1  Rubrik Micro Teaching (Pertemuan 12)')
table(['No', 'Aspek yang Dinilai', 'Bobot', 'BSB (4)', 'BSH (3)', 'MB (2)', 'BB (1)'], [
    ['1', 'Pembukaan: salam, doa, kesiapan anak', '10%', '', '', '', ''],
    ['2', 'Kejelasan dan kesabaran instruksi', '15%', '', '', '', ''],
    ['3', 'Presentasi apparatus sesuai prosedur', '20%', '', '', '', ''],
    ['4', 'Memberi ruang anak mencoba, tidak mengambil alih', '20%', '', '', '', ''],
    ['5', 'Bahasa lembut, adab terjaga', '15%', '', '', '', ''],
    ['6', 'Integrasi 8 Stars dalam kegiatan', '10%', '', '', '', ''],
    ['7', 'Penutupan dan refleksi bersama anak', '10%', '', '', '', ''],
], widths=[1.0, 9.0, 2.0, 3.8, 3.8, 3.8, 3.8], sz=8)

h2('C.2  Portofolio Wajib')
for x in ['Refleksi tertulis pertemuan 1.',
          'Denah kelas beserta alasannya.',
          'Video praktik 2 menit untuk satu aktivitas Practical Life.',
          '20 kartu kosakata tiga bahasa.',
          '5 RPPH lengkap satu pekan.',
          '5 lembar observasi harian terisi.',
          'Skrip transisi 5 momen.',
          'Rencana pengembangan diri 90 hari pertama.']:
    bullet(x)

h2('C.3  Tindak Lanjut Setelah Pelatihan')
table(['Waktu', 'Kegiatan', 'Pelaku'], [
    ['Pekan 1–2', 'Pendampingan harian oleh ustadzah senior di kelas', 'Ustadzah senior'],
    ['Pekan 3', 'Observasi kelas pertama dan umpan balik', 'Kepala Sekolah'],
    ['Pekan 4', 'Mengajar penuh satu pekan dengan supervisi', 'Kepala Sekolah'],
    ['Bulan 2', 'Pelatihan lanjutan: kasus nyata dari kelas sendiri', 'Seluruh tim'],
    ['Bulan 6', 'Evaluasi sertifikasi Montessori eksternal', 'Kepala Sekolah'],
], widths=[3.2, 16.0, 7.0], sz=8.6)

h1('D.  ANGGARAN PELATIHAN')
table(['Komponen', 'Estimasi'], [
    ['Konsumsi 12 pertemuan × 6 peserta', 'Rp1.800.000'],
    ['Modul cetak dan alat tulis peserta', 'Rp600.000'],
    ['Honor fasilitator eksternal (2 sesi)', 'Rp1.500.000'],
    ['Pengadaan 1 set apparatus praktik tambahan', 'Rp2.000.000'],
    ['Sertifikat dan dokumentasi', 'Rp400.000'],
    ['TOTAL', 'Rp6.300.000'],
], widths=[14.0, 8.0])
body('Bila apparatus praktik menggunakan inventaris sekolah yang sudah ada, anggaran turun menjadi ± Rp4,3 juta. '
     'Biaya ini sepadan dengan satu ustadzah yang percaya diri sejak hari pertama.', sz=9, italic=True)

doc.save('/home/user/Kurikulum/Modul_Pelatihan_Montessori_12_Pertemuan.docx')
print('saved pelatihan')
