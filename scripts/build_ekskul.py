#!/usr/bin/env python3
"""Silabus Ekstrakurikuler Berenang & Berkuda"""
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
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1

sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
sec.top_margin = Cm(1.6); sec.bottom_margin = Cm(1.5)
sec.left_margin = Cm(1.6); sec.right_margin = Cm(1.4)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8.6):
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    r = p.add_run(t); r.bold = b; r.font.size = Pt(sz)
    if col: r.font.color.rgb = col


def h1(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(13.5); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr(); pb = OxmlElement('w:pBdr'); bt = OxmlElement('w:bottom')
    bt.set(qn('w:val'), 'single'); bt.set(qn('w:sz'), '10'); bt.set(qn('w:space'), '3'); bt.set(qn('w:color'), 'C9A227')
    pb.append(bt); pPr.append(pb)


def h2(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD


def body(t, sz=10, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(t); r.italic = italic; r.font.size = Pt(sz)


def bullet(t, sz=9.5):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def table(headers, rows, widths=None, sz=8.5):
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


# ================= COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(48)
r = p.add_run('SILABUS EKSTRAKURIKULER'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('BERENANG & BERK UDA'.replace('BERK UDA', 'BERKUDA'))
r.bold = True; r.font.size = Pt(28); r.font.color.rgb = GREEN

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('TK Al-Multazam Islamic Montessori School — Tahun Ajaran 2027/2028')
r.font.size = Pt(11); r.font.color.rgb = MUTED

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('“Badan yang kuat menopang jiwa yang semangat beribadah.”')
r.italic = True; r.font.size = Pt(10)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(34)
r = p.add_run('Divisi Kurikulum & Kesiswaan · YPI Al-Multazam Mojokerto')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ================= A. UMUM
h1('A.  KETENTUAN UMUM EKSTRAKURIKULER')
table(['Aspek', 'Berenang', 'Berkuda'], [
    ['Peserta', 'TK B (usia 5–6 tahun), atas izin tertulis orang tua', 'TK B (usia 5–6 tahun), tinggi minimal 105 cm'],
    ['Frekuensi', '1 kali per bulan (Sabtu), 10 sesi per tahun', '1 kali per bulan (Sabtu), 10 sesi per tahun'],
    ['Durasi', '90 menit (60 menit air + 30 menit persiapan & penutup)', '90 menit (45 menit berkuda + 45 menit perawatan kuda)'],
    ['Lokasi', 'Kolam renang mitra di wilayah Mojokerto', 'Stable mitra di wilayah Mojokerto'],
    ['Rasio', '1 instruktur : 5 anak, ditambah 1 ustadzah pendamping', '1 instruktur : 1 anak, ditambah 1 ustadzah pendamping'],
    ['Biaya', 'Rp150.000 per anak per sesi (termasuk sewa kolam & instruktur)', 'Rp200.000 per anak per sesi (termasuk instruktur & kuda)'],
    ['Pakaian', 'Swimwear syar’i: menutup aurat, lengan & kaki panjang, tidak ketat', 'Pakaian olahraga tertutup, helm, sepatu bot'],
    ['Penilaian', 'Rubrik 4 skala pada akhir semester', 'Rubrik 4 skala pada akhir semester'],
], widths=[3.2, 12.0, 12.0], sz=8.5)

h2('Prinsip Penyelenggaraan')
for x in ['Keselamatan lebih utama daripada target capaian. Satu anak yang berisiko berarti sesi dihentikan.',
          'Tidak ada paksaan. Anak yang menolak masuk air atau mendekati kuda didampingi bertahap, tidak dipaksa.',
          'Adab mendahului keterampilan: anak diajarkan menjaga aurat, kebersihan, dan memperlakukan hewan dengan kasih sayang.',
          'Orang tua wajib menandatangani surat izin dan mengisi formulir kondisi kesehatan sebelum sesi pertama.',
          'Setiap sesi didokumentasikan dengan foto untuk laporan kepada orang tua (dengan izin).']:
    bullet(x)

pb()

# ================= B. BERENANG
h1('B.  SILABUS BERENANG — 10 SESI')

table(['Sesi', 'Tema', 'Tujuan Pembelajaran', 'Aktivitas', 'Indikator Capaian'], [
    ['1', 'Kenal air', 'Menghilangkan rasa takut pada air', 'Duduk di tepi, menciprat air, masuk bertahap, menyanyi bersama di kolam dangkal', 'Mau masuk kolam tanpa menangis'],
    ['2', 'Bernapas', 'Mengatur napas di air', 'Menarik napas, meniup gelembung, celupkan wajah 3 detik', 'Meniup gelembung 5 kali berturut-turut'],
    ['3', 'Mengapung', 'Mengapung telungkup dengan bantuan', 'Pegang pelampung, mengapung dengan didampingi instruktur', 'Mengapung 5 detik dengan bantuan'],
    ['4', 'Meluncur', 'Meluncur dari dinding kolam', 'Posisi badan lurus, menolak dinding, meluncur ke instruktur', 'Meluncur 2 meter'],
    ['5', 'Gerak kaki', 'Menendang dengan benar', 'Pegang papan pelampung, tendangan gaya bebas', 'Menendang 5 meter dengan papan'],
    ['6', 'Gerak tangan', 'Mengayuh gaya bebas', 'Latihan ayunan tangan di tepi, lalu di air dengan papan', 'Gerakan tangan benar saat berpasangan'],
    ['7', 'Koordinasi', 'Menggabungkan tangan dan kaki', 'Berenang gaya bebas 5 meter didampingi', 'Berenang 5 meter tanpa berhenti'],
    ['8', 'Pernapasan gaya bebas', 'Mengambil napas saat berenang', 'Latihan menoleh mengambil napas setiap 3 kayuhan', 'Mengambil napas 3 kali berturut-turut'],
    ['9', 'Keselamatan air', 'Mengenali bahaya dan cara meminta tolong', 'Simulasi jatuh, kembali ke tepi, berteriak minta tolong', 'Mencapai tepi kolam dari jarak 2 meter'],
    ['10', 'Asesmen & syukur', 'Mendemonstrasikan capaian dan doa', 'Demonstrasi berenang 10 meter, doa keluar kolam, refleksi', 'Berenang 10 meter mandiri'],
], widths=[1.3, 3.0, 5.2, 8.7, 5.4], sz=8.2)

h2('Adab dan Fiqih dalam Berenang')
for x in ['Menutup aurat: pakaian renang syar’i, tidak transparan, tidak memperlihatkan bentuk tubuh.',
          'Memisahkan sesi anak laki-laki dan perempuan bila memungkinkan; bila tidak, pengawasan ustadzah diperketat.',
          'Membaca doa sebelum masuk kolam dan bersyukur setelahnya.',
          'Tidak berlebihan dalam bermain air dan tidak menyakiti teman.',
          'Berenang tidak membatalkan puasa, namun tetap diperhatikan kondisi anak saat Ramadhan.']:
    bullet(x)

h2('Standar Keselamatan Berenang')
table(['Komponen', 'Standar Wajib'], [
    ['Kedalaman', 'Maksimal 90 cm untuk kelas pemula; anak tidak berada di area lebih dalam dari tinggi dadanya'],
    ['Pengawasan', 'Tidak ada anak di air tanpa pandangan langsung orang dewasa; ustadzah berdiri di tepi kolam'],
    ['Instruktur', 'Minimal 1 instruktur bersertifikat renang dan 1 penjaga kolam (lifeguard) dari pihak mitra'],
    ['Peralatan', 'Papan pelampung, ban, pelampung lengan; diperiksa sebelum dipakai'],
    ['P3K', 'Kotak P3K di tepi kolam, nomor darurat terpasang, 1 staf terlatih P3K hadir'],
    ['Kondisi anak', 'Anak dengan demam, batuk, luka terbuka, atau sakit kulit tidak diizinkan ikut'],
    ['Cuaca', 'Sesi ditunda bila hujan deras atau petir'],
], widths=[3.4, 23.8], sz=8.5)

pb()

# ================= C. BERKUDA
h1('C.  SILABUS BERKUDA — 10 SESI')

table(['Sesi', 'Tema', 'Tujuan Pembelajaran', 'Aktivitas', 'Indikator Capaian'], [
    ['1', 'Kenal kuda', 'Mengenal kuda dan adab memperlakukan hewan', 'Melihat dari dekat, memberi makan, adab menyentuh dari sisi kiri', 'Mau mendekat dan menyentuh kuda tanpa takut'],
    ['2', 'Merawat kuda', 'Memahami perawatan sebelum & sesudah berkuda', 'Menyikat bulu, membersihkan kuku, memakaikan pelana dengan bantuan', 'Menyikat bulu kuda dengan benar'],
    ['3', 'Menuntun', 'Menuntun kuda berjalan', 'Memegang tali, berjalan di sisi kiri kuda bersama instruktur', 'Menuntun 10 meter dengan pendampingan'],
    ['4', 'Naik & turun', 'Naik kuda dengan aman', 'Naik dari sisi kiri, kaki di sanggurdi, duduk tegak, turun mandiri', 'Naik dan turun dengan bantuan minimal'],
    ['5', 'Posisi duduk', 'Menjaga keseimbangan di atas kuda', 'Duduk tegak, tumit turun, tangan di posisi benar, latihan lepas pegangan 3 detik', 'Duduk seimbang tanpa berpegangan 5 detik'],
    ['6', 'Berjalan (walk)', 'Mengikuti gerakan kuda', 'Kuda berjalan dipandu, anak mengikuti irama dengan duduk rileks', 'Duduk rileks sepanjang putaran arena'],
    ['7', 'Berhenti (halt)', 'Mengendalikan kuda untuk berhenti', 'Latihan menarik tali pelan dan memberi isyarat suara', 'Menghentikan kuda 2 dari 3 percobaan'],
    ['8', 'Mengarahkan (steering)', 'Membelokkan kuda', 'Latihan belok kanan dan kiri mengikuti jalur kerucut', 'Membelok sesuai jalur 3 dari 4 percobaan'],
    ['9', 'Rintangan sederhana', 'Melewati rintangan dasar', 'Melewati garis, kerucut, dan palang rendah', 'Melewati rintangan tanpa berhenti'],
    ['10', 'Asesmen & syukur', 'Mendemonstrasikan seluruh capaian', 'Rutinitas lengkap: grooming, naik, berkuda satu putaran, turun, merawat kuda, doa', 'Melakukan rutinitas dengan mandiri terbimbing'],
], widths=[1.3, 3.0, 5.2, 8.7, 5.4], sz=8.2)

h2('Adab dan Fiqih dalam Berkuda')
for x in ['Berkuda adalah sunnah: disebutkan dalam hadits tentang memanah, berenang, dan berkuda.',
          'Menjaga hewan dari kelelahan, cambuk berlebihan, dan suara keras.',
          'Memberi makan dan minum sebelum maupun sesudah digunakan.',
          'Menutup aurat dan mengenakan pakaian yang aman, tidak berkibar atau tersangkut.',
          'Membaca doa naik kendaraan dan bersyukur atas nikmat kesehatan.']:
    bullet(x)

h2('Standar Keselamatan Berkuda')
table(['Komponen', 'Standar Wajib'], [
    ['Helm', 'Wajib dan tidak dapat dinegosiasikan; diperiksa sebelum naik'],
    ['Sepatu', 'Sepatu bersol pendek dengan tumit kecil, bukan sandal'],
    ['Pendamping', 'Satu instruktur memegang tali kuda selama anak menunggang pada sesi 1–6'],
    ['Kuda', 'Kuda terlatih khusus untuk anak, sudah terbiasa dengan suara dan gerak anak'],
    ['Area', 'Arena berpagar dengan permukaan pasir atau tanah lunak'],
    ['P3K', 'Kotak P3K dan nomor darurat tersedia; staf terlatih P3K hadir'],
    ['Kondisi anak', 'Anak dengan cedera, demam, atau riwayat epilepsi tidak diizinkan berkuda tanpa izin medis'],
], widths=[3.4, 23.8], sz=8.5)

pb()

# ================= D. PENILAIAN
h1('D.  RUBRIK PENILAIAN EKSTRAKURIKULER')
body('Penilaian menggunakan empat skala yang sama dengan asesmen intrakurikuler, agar konsisten dengan rapor.', sz=9.5)
table(['Skala', 'Arti', 'Berenang', 'Berkuda'], [
    ['BB', 'Belum berkembang', 'Belum mau masuk air atau masih menangis', 'Belum mau mendekati kuda'],
    ['MB', 'Mulai berkembang', 'Masuk air dan mengikuti instruksi dengan bantuan penuh', 'Mau dekat dan menyentuh dengan bantuan penuh'],
    ['BSH', 'Berkembang sesuai harapan', 'Melakukan materi sesi secara mandiri', 'Melakukan materi sesi mandiri dengan pendampingan minimal'],
    ['BSB', 'Berkembang sangat baik', 'Menguasai materi dan berani membantu teman yang takut', 'Nyaman, seimbang, dan mau mencontohkan adab kepada teman'],
], widths=[1.8, 6.0, 9.7, 9.7], sz=8.5)

h1('E.  LAPORAN DAN PELAPORAN')
for x in ['Setiap sesi: ustadzah pendamping mengisi lembar kehadiran dan catatan singkat (1–2 kalimat per anak).',
          'Setiap 3 sesi: foto kegiatan dikirim ke orang tua melalui grup kelas.',
          'Akhir semester: capaian rubrik dimasukkan ke rapor naratif pada bagian Jati Diri (motorik dan kemandirian).',
          'Akhir tahun: sertifikat partisipasi diberikan pada acara pentas akhir.',
          'Anak yang berhalangan 3 sesi berturut-turut akan dihubungi orang tuanya untuk konfirmasi.']:
    bullet(x)

h1('F.  ANGGARAN EKSTRAKURIKULER PER TAHUN')
table(['Komponen', 'Berenang (10 sesi)', 'Berkuda (10 sesi)'], [
    ['Sewa kolam / arena + instruktur', 'Rp1.200.000 / sesi', 'Rp1.600.000 / sesi'],
    ['Ustadzah pendamping (2 orang)', 'Rp300.000 / sesi', 'Rp300.000 / sesi'],
    ['Transportasi (bila di luar sekolah)', 'Rp400.000 / sesi', 'Rp400.000 / sesi'],
    ['Konsumsi ringan & P3K', 'Rp150.000 / sesi', 'Rp150.000 / sesi'],
    ['Total per sesi', 'Rp2.050.000', 'Rp2.450.000'],
    ['Biaya per anak (10 peserta)', 'Rp205.000', 'Rp245.000'],
    ['Total per tahun (10 sesi)', 'Rp20.500.000', 'Rp24.500.000'],
], widths=[10.0, 8.6, 8.6], sz=8.5)
body('Catatan: harga di atas adalah estimasi dan perlu dikonfirmasi ulang kepada mitra kolam dan stable saat '
     'penjajakan. Biaya per anak dapat turun bila jumlah peserta lebih dari 10.', sz=9, italic=True)

doc.save('/home/user/Kurikulum/Silabus_Ekstrakurikuler_Berenang_Berkuda.docx')
print('saved ekskul')
