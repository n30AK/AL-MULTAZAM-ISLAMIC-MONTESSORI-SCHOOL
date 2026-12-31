#!/usr/bin/env python3
"""Buku Panduan Ustadzah — panduan operasional harian"""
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
st.font.name = 'Calibri'; st.font.size = Pt(10.5); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.12
for s in doc.sections:
    s.top_margin = Cm(2.1); s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.4); s.right_margin = Cm(2.2)


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexc); tcPr.append(shd)


def ct(cell, text, bold=False, color=None, size=9):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def h1(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(15); p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(13.5); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '10'); b.set(qn('w:space'), '3'); b.set(qn('w:color'), 'C9A227')
    pbdr.append(b); pPr.append(pbdr)


def h2(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD


def body(t, size=10.5, italic=False, just=True):
    p = doc.add_paragraph()
    if just: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(t); r.italic = italic; r.font.size = Pt(size)


def bullet(t, size=10):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.7); p.paragraph_format.space_after = Pt(2)
    p.add_run(t).font.size = Pt(size)


def quote(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single'); left.set(qn('w:sz'), '18'); left.set(qn('w:space'), '8'); left.set(qn('w:color'), 'C9A227')
    pbdr.append(left); pPr.append(pbdr)
    r = p.add_run(t); r.italic = True; r.font.size = Pt(10)


def table(headers, rows, widths=None, size=8.8):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A')
        ct(c, htxt, bold=True, color=WHITE, size=size)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), size=size, bold=(i == 0))
            if ri % 2 == 1: shade(cells[i], 'F4F8F6')
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------- COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(56)
r = p.add_run('BUKU PANDUAN USTADZAH')
r.bold = True; r.font.size = Pt(12); r.font.color.rgb = GOLD

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(25); r.font.color.rgb = GREEN

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('Pegangan harian dalam mendampingi anak')
r.font.size = Pt(11); r.font.color.rgb = MUTED

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('“Ustadzah bukan pengajar yang menuangkan ilmu ke dalam kepala anak,\n'
              'melainkan pendamping yang menyiapkan lingkungan agar anak tumbuh sendiri.”')
r.italic = True; r.font.size = Pt(10.5); r.font.color.rgb = INK

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run('Divisi Kurikulum · YPI Al-Multazam Mojokerto · 2026')
r.font.size = Pt(9.5); r.font.color.rgb = MUTED

pb()

# ---------------- 1
h1('1.  SELAMAT BERGABUNG')
body('Anda tidak hanya mengajar. Anda adalah orang dewasa pertama di luar keluarga yang dipercaya '
     'menemani anak belajar mengenal Allah, mengenal dirinya, dan mengenal dunia. Tugas ini besar, '
     'dan buku ini disusun agar Anda tidak berjalan sendiri.')
body('Tiga hal yang perlu Anda pegang sejak hari pertama:')
bullet('Anak belajar dari apa yang ia lihat, bukan dari apa yang ia dengar. Keteladanan Anda lebih kuat daripada seribu nasihat.')
bullet('Setiap anak punya waktunya sendiri. Tugas kita menyiapkan lingkungan dan menunggu dengan sabar, bukan menyeragamkan.')
bullet('Anda tidak dituntut sempurna. Anda dituntut hadir, konsisten, dan mau belajar.')

h1('2.  TIGA PERAN USTADZAH')
table(['Peran', 'Wujud Nyata', 'Yang Harus Dihindari'], [
    ['Pengamat', 'Memperhatikan anak bekerja, mencatat apa yang ia pilih, kapan ia fokus, kapan ia berhenti', 'Sibuk sendiri saat anak bekerja'],
    ['Fasilitator', 'Menyiapkan aparatus, memberi contoh sekali, lalu memberi ruang anak mencoba', 'Mengerjakan tugas anak karena ingin cepat rapi'],
    ['Teladan', 'Ucapan lembut, wudhu sebelum kelas, merapikan alat, meminta maaf bila salah', 'Berteriak, mengeluh tentang anak di depan anak'],
], widths=[3.0, 8.6, 4.4])

h1('3.  RUTINITAS PAGI SEBELUM ANAK DATANG')
body('Lima belas menit sebelum bel menentukan kualitas sepanjang hari. Lakukan berurutan:')
table(['Waktu', 'Kegiatan', 'Selesai Bila'], [
    ['07.05', 'Buka jendela, nyalakan lampu, atur suhu ruangan', 'Ruangan terang dan segar'],
    ['07.10', 'Periksa rak: aparatus lengkap, bersih, tersusun per area', 'Tidak ada aparatus yang hilang atau rusak'],
    ['07.15', 'Siapkan bahan hari ini: air, kain, bahan praktik, kartu tema', 'Semua bahan terjangkau anak'],
    ['07.20', 'Baca RPPH hari ini dan kode TP yang dituju', 'Anda hafal urutan kegiatan hari ini'],
    ['07.25', 'Berdiri di pintu, sambut anak dengan salam dan nama', 'Setiap anak disapa dengan namanya'],
], widths=[1.8, 9.0, 5.2])

h1('4.  CARA MEMBERI CONTOH (PRESENTASI TIGA TAHAP)')
body('Montessori menggunakan tiga tahap saat memperkenalkan sesuatu kepada anak. Jangan melompat '
     'ke tahap tiga sebelum anak siap.')
table(['Tahap', 'Nama', 'Yang Anda Lakukan', 'Contoh (mengenal warna merah)'], [
    ['1', 'Penamaan', 'Menunjuk dan menyebut nama benda dengan jelas', '“Ini merah.” (lalu diam, beri waktu)'],
    ['2', 'Pengenalan', 'Meminta anak menunjukkan benda yang disebut', '“Tunjukkan yang merah.”'],
    ['3', 'Pengingatan', 'Menunjuk benda dan bertanya namanya', '“Ini warna apa?”'],
], widths=[1.4, 3.2, 6.6, 5.0])
quote('Bila anak salah pada tahap dua, jangan katakan “salah”. Cukup ulangi tahap satu dengan tenang, '
      'lalu coba lagi di lain waktu. Anak tidak sedang diuji.')

pb()

# ---------------- 5
h1('5.  BAHASA YANG MENUMBUHKAN')
body('Kalimat yang kita pilih membentuk cara anak memandang dirinya. Berlatihlah mengganti kalimat '
     'larangan dengan kalimat arahan.')
table(['Hindari', 'Gunakan'], [
    ['“Jangan berlari!”', '“Kaki kita berjalan pelan di dalam kelas.”'],
    ['“Jangan berantakan!”', '“Setelah dipakai, alatnya kembali ke rak, ya.”'],
    ['“Kamu nakal.”', '“Perbuatan itu melukai teman. Ayo kita perbaiki.”'],
    ['“Cepat, kita terlambat!”', '“Sekarang waktunya bereskan. Lima menit lagi kita berkumpul.”'],
    ['“Kamu hebat, pintar sekali!”', '“Kamu berusaha sampai selesai. Itu yang membuat Bunda bangga.”'],
    ['“Jangan menangis.”', '“Bunda lihat kamu sedih. Boleh cerita?”'],
], widths=[6.0, 10.0])
body('Perhatikan juga pujian. Pujilah usaha dan proses, bukan bakat. Anak yang dipuji karena usaha '
     'akan berani mencoba hal sulit; anak yang dipuji karena “pintar” akan takut gagal.', size=10)

h1('6.  MENGELOLA PERILAKU TANPA KEKERASAN')
body('Tidak ada satu pun situasi yang membenarkan bentakan, cubitan, atau mempermalukan anak di depan '
     'temannya. Bila Anda merasa kehabisan cara, minta bantuan — itu tanda profesional, bukan kelemahan.')
table(['Situasi', 'Langkah 1', 'Langkah 2', 'Langkah 3'], [
    ['Anak menangis saat ditinggal', 'Duduk sejajar, peluk bila mau', 'Validasi: “Bunda tahu kamu sedih.”', 'Arahkan ke aktivitas Practical Life yang sederhana'],
    ['Berebut alat', 'Tenangkan keduanya', 'Ajarkan kalimat: “Boleh saya menunggu?”', 'Sediakan alat alternatif atau ajak bergiliran dengan pengatur waktu'],
    ['Memukul teman', 'Hentikan segera dengan tenang', 'Jauhkan dari situasi, temani menenangkan diri', 'Ajak memperbaiki: meminta maaf dan membantu teman'],
    ['Menolak semua kegiatan', 'Amati apa yang sedang ia rasakan', 'Tawarkan dua pilihan yang setara', 'Bila tetap menolak, biarkan mengamati teman tanpa dipaksa'],
    ['Sangat aktif dan mengganggu', 'Beri peran: membagikan gelas, memegang pintu', 'Arahkan ke aktivitas gerak yang terarah', 'Catat polanya untuk dibahas dengan Kepala Sekolah'],
], widths=[3.6, 3.6, 4.2, 4.6])

h1('7.  MENGISI INSTRUMEN DENGAN JUJUR')
body('Instrumen bukan formalitas. Isian Anda adalah satu-satunya cara orang tua mengetahui '
     'perkembangan anak, dan cara sekolah memperbaiki program.')
for x in ['Isi lembar observasi pada hari yang sama. Ingatan tentang anak cepat kabur.',
          'Tulis peristiwa, bukan penilaian sifat. “Mengambil alat teman tanpa bertanya” lebih berguna daripada “anak nakal”.',
          'Satu catatan anekdot yang baik memuat: apa yang terjadi, apa yang anak lakukan, apa yang anak katakan.',
          'Jangan menaikkan capaian agar orang tua senang. Nilai yang jujur membantu anak lebih cepat.']:
    bullet(x)

pb()

# ---------------- 8
h1('8.  BERKOMUNIKASI DENGAN ORANG TUA')
body('Orang tua menitipkan hal paling berharga dalam hidupnya. Nada pesan Anda menentukan rasa aman mereka.')

h2('Prinsip')
for x in ['Mulai dengan kabar baik. Selalu ada satu hal baik pada setiap anak setiap hari.',
          'Sampaikan satu hal yang perlu didampingi, bukan daftar kesalahan.',
          'Gunakan bahasa kerja sama: “Mari kita bantu bersama”, bukan “Anak Bapak/Ibu bermasalah”.',
          'Jangan membahas anak lain, dan jangan membandingkan anak dengan saudaranya.',
          'Balas pesan orang tua pada jam kerja yang disepakati; di luar itu boleh besok pagi.']:
    bullet(x)

h2('Contoh Pesan WhatsApp')
quote('Laporan harian (pagi):\n'
      '“Assalamu’alaikum Ummi Rina 🌿 Hari ini Aisyah sudah bisa menuang air tanpa tumpah — ia '
      'mengulanginya empat kali sampai benar. Saat snack ia juga mengingatkan temannya berdoa dulu. '
      'Besok kami akan mulai mengenalkan huruf ba. Terima kasih sudah menemani murojaah di rumah.”')
quote('Menyampaikan hal yang perlu didampingi:\n'
      '“Assalamu’alaikum Ummi. Hari ini Yusuf beberapa kali mengambil alat teman tanpa bertanya. '
      'Kami sudah mendampinginya belajar meminta izin, dan ia mau mencoba. Di rumah mungkin bisa '
      'dibiasakan juga kalimat ‘boleh saya pinjam?’. Insya Allah bertahap ya, Ummi.”')
quote('Menolak permintaan yang tidak bisa dipenuhi:\n'
      '“Terima kasih sudah menyampaikan, Ummi. Untuk hal ini kami belum bisa memenuhinya karena '
      '… . Namun ada alternatif yang bisa kami lakukan, yaitu …. Bagaimana menurut Ummi?”')

h1('9.  ADAB DAN ETIKA USTADZAH')
table(['Aspek', 'Ketentuan'], [
    ['Pakaian', 'Menutup aurat, rapi, tidak ketat, warna tidak mencolok, memakai atribut sekolah'],
    ['Lisan', 'Lembut, tidak mengeluh tentang anak atau orang tua di ruang publik'],
    ['Media sosial', 'Tidak mengunggah foto/video murid tanpa izin tertulis orang tua'],
    ['Kerahasiaan', 'Data dan cerita tentang anak tidak dibahas di luar kepentingan pendidikan'],
    ['Keteladanan ibadah', 'Sholat tepat waktu, membaca Al-Qur’an setiap hari, menjaga wudhu'],
    ['Kedisiplinan', 'Hadir 25 menit sebelum jam belajar dimulai'],
    ['Konflik', 'Diselesaikan langsung dengan pihak terkait, bukan lewat grup atau rekan lain'],
], widths=[4.0, 12.0])

h1('10.  KESELAMATAN DAN P3K DASAR')
body('Keselamatan anak adalah tanggung jawab pertama, di atas target kurikulum.')
for x in ['Menghitung jumlah anak setiap kali berpindah tempat: masuk kelas, keluar kelas, kembali dari fieldtrip.',
          'Tidak meninggalkan kelas tanpa pengganti. Bila harus keluar, panggil rekan terdekat.',
          'Benda tajam, kecil, dan cairan pembersih disimpan di luar jangkauan anak.',
          'Untuk luka ringan: bersihkan dengan air bersih mengalir, tutup dengan plester, catat di buku kejadian.',
          'Untuk luka kepala, mimisan hebat, sesak napas, atau kejang: segera hubungi Kepala Sekolah dan orang tua, jangan menangani sendiri.',
          'Semua kejadian cedera dicatat dan dilaporkan ke orang tua pada hari yang sama, sekecil apa pun.']:
    bullet(x)

pb()

# ---------------- 11
h1('11.  30 HARI PERTAMA ANDA')
table(['Pekan', 'Fokus', 'Target yang Harus Anda Kuasai'], [
    ['1', 'Mengenal', 'Hafal nama semua anak, tahu letak seluruh aparatus, hafal alur jam harian'],
    ['2', 'Mengamati', 'Duduk mengamati ustadzah senior, mencatat cara ia memberi contoh dan menangani situasi'],
    ['3', 'Mencoba', 'Memimpin circle time dan satu presentasi Montessori dengan pendampingan'],
    ['4', 'Bertanggung jawab', 'Menyusun RPPH sendiri, mengisi instrumen lengkap, mengajar penuh dengan supervisi'],
], widths=[1.8, 3.4, 10.8])
body('Pada akhir pekan keempat, Anda akan duduk bersama Kepala Sekolah untuk membahas hasil supervisi. '
     'Datanglah dengan pertanyaan, bukan dengan rasa takut.', size=10)

h1('12.  EVALUASI DIRI MINGGUAN')
body('Isi setiap Jumat sebelum pulang. Cukup lima menit, tetapi dampaknya besar.')
table(['Pertanyaan', 'Jawaban Anda'], [
    ['Anak mana yang paling banyak saya perhatikan minggu ini?', ''],
    ['Anak mana yang justru paling sedikit saya perhatikan?', ''],
    ['Kegiatan mana yang paling berhasil? Mengapa?', ''],
    ['Kegiatan mana yang gagal? Apa yang akan saya ubah?', ''],
    ['Apakah saya bicara lebih banyak daripada anak-anak?', ''],
    ['Apakah ada anak yang saya tangani dengan cara yang tidak saya banggakan?', ''],
    ['Satu hal yang saya syukuri minggu ini', ''],
], widths=[10.0, 6.0])

h1('13.  DOA DAN PEGANGAN')
quote('“Ya Allah, jadikanlah kami pendidik yang sabar, lisan yang lembut, dan teladan yang baik '
      'bagi anak-anak yang Engkau titipkan kepada kami.”')
body('Doa sebelum mengajar:', size=10)
body('رَبِّ زِدْنِي عِلْمًا وَارْزُقْنِي فَهْمًا', size=13, just=False)
body('“Ya Rabb, tambahkanlah ilmu kepadaku dan berilah aku pemahaman.”', size=10)
body('Doa ketika menghadapi kesulitan:', size=10)
body('اللَّهُمَّ لَا سَهْلَ إِلَّا مَا جَعَلْتَهُ سَهْلًا', size=13, just=False)
body('“Ya Allah, tidak ada yang mudah kecuali apa yang Engkau jadikan mudah.”', size=10)

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('Buku ini merupakan bagian dari dokumen kurikulum sekolah, bersama KOSP, ATP 32 Pekan, '
              'RPPH 32 Pekan, dan Formulir Cetak. Bila ada hal yang belum terjawab di sini, tanyakan '
              'kepada Kepala Sekolah — tidak ada pertanyaan yang terlalu kecil.')
r.italic = True; r.font.size = Pt(9); r.font.color.rgb = MUTED

doc.save('/home/user/Kurikulum/Buku_Panduan_Ustadzah.docx')
print('saved panduan')
