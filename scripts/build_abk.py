#!/usr/bin/env python3
"""Panduan Penanganan Anak Berkebutuhan Khusus — lanjutan Bab VII KOSP"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A); GOLD = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68); INK = RGBColor(0x22, 0x31, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1
for s in doc.sections:
    s.top_margin = Cm(2.1); s.bottom_margin = Cm(1.9)
    s.left_margin = Cm(2.3); s.right_margin = Cm(2.1)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8.6):
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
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
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t); r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = GOLD


def body(t, sz=10, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(t); r.italic = italic; r.font.size = Pt(sz)


def quote(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(5)
    pPr = p._p.get_or_add_pPr(); pb = OxmlElement('w:pBdr'); lf = OxmlElement('w:left')
    lf.set(qn('w:val'), 'single'); lf.set(qn('w:sz'), '18'); lf.set(qn('w:space'), '8'); lf.set(qn('w:color'), 'C9A227')
    pb.append(lf); pPr.append(pb)
    r = p.add_run(t); r.italic = True; r.font.size = Pt(9.8)


def bullet(t, sz=9.6):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def num(t, sz=9.6):
    p = doc.add_paragraph(style='List Number'); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def table(headers, rows, widths=None, sz=8.4):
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
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def pb():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------- COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(46)
r = p.add_run('PANDUAN PENANGANAN'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('ANAK BERKEBUTUHAN KHUSUS')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('Layanan Inklusi TK Al-Multazam Islamic Montessori School')
r.font.size = Pt(11.5); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(26)
r = p.add_run('Lanjutan Bab VII KOSP — Asesmen Perkembangan Anak')
r.font.size = Pt(9.5); r.font.color.rgb = MUTED
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('“Setiap anak adalah amanah. Perbedaan bukan kekurangan,\nmelainkan cara Allah mengajarkan kita bersabar.”')
r.italic = True; r.font.size = Pt(10)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(26)
r = p.add_run('Divisi Kurikulum · YPI Al-Multazam Mojokerto · Draf 1.0 · 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- 1
h1('BAB 1 — PRINSIP DAN BATAS PERAN SEKOLAH')

h2('1.1  Tiga Prinsip Dasar')
table(['Prinsip', 'Penjabaran'], [
    ['Tidak melabeli', 'Sekolah tidak memberi diagnosis dan tidak menyebut anak dengan istilah medis di depan anak, orang tua lain, atau di grup kelas.'],
    ['Tidak menolak tanpa alasan', 'Penolakan hanya dapat dilakukan bila kebutuhan anak melampaui kapasitas layanan sekolah, dan wajib disertai penjelasan tertulis serta alternatif rujukan.'],
    ['Bermitra, bukan menggantikan', 'Sekolah bekerja bersama orang tua dan terapis. Sekolah bukan tempat terapi dan tidak menjanjikan penyembuhan.'],
], widths=[3.4, 13.2])

h2('1.2  Batas Peran yang Harus Dipahami Seluruh Staf')
quote('Ustadzah mengamati dan melaporkan. Ustadzah tidak mendiagnosis. Kalimat “sepertinya anak ini autis” '
      'tidak boleh diucapkan kepada siapa pun selain dalam rapat internal bersama Kepala Sekolah.')

table(['Boleh dilakukan', 'Tidak boleh dilakukan'], [
    ['Mencatat perilaku spesifik dan frekuensinya', 'Menyebut nama gangguan atau diagnosis'],
    ['Menyesuaikan aktivitas dan lingkungan kelas', 'Memaksa anak mengikuti semua kegiatan yang sama'],
    ['Merekomendasikan orang tua berkonsultasi ke profesional', 'Menyarankan terapi atau obat tertentu'],
    ['Berkoordinasi dengan terapis atas izin orang tua', 'Membahas kondisi anak di grup WhatsApp'],
    ['Memberi waktu dan pengulangan tambahan', 'Menurunkan standar sampai anak tidak belajar apa pun'],
], widths=[8.3, 8.3])

h2('1.3  Alur Layanan Inklusi')
table(['Tahap', 'Kegiatan', 'Pelaku', 'Waktu'], [
    ['1. Deteksi', 'Observasi awal saat PPDB dan 4 pekan pertama sekolah', 'Ustadzah kelas', 'Awal tahun'],
    ['2. Pembahasan', 'Rapat kasus internal, menyusun catatan perilaku', 'Kepala Sekolah + ustadzah', 'Maks 1 pekan setelah temuan'],
    ['3. Komunikasi', 'Pertemuan dengan orang tua, menyampaikan temuan tanpa label', 'Kepala Sekolah', 'Maks 1 pekan'],
    ['4. Rujukan', 'Rekomendasi asesmen profesional (psikolog / dokter anak / terapis)', 'Orang tua', 'Sesuai kesiapan keluarga'],
    ['5. RPI', 'Menyusun Rencana Pembelajaran Individual berdasarkan hasil asesmen', 'Kepala Sekolah + ustadzah + orang tua', 'Setelah asesmen diterima'],
    ['6. Pelaksanaan', 'Akomodasi di kelas, pemantauan bulanan', 'Ustadzah kelas', 'Berkelanjutan'],
    ['7. Evaluasi', 'Reviu RPI setiap semester', 'Seluruh tim', 'Per semester'],
], widths=[2.2, 8.2, 4.0, 2.2])

pb()

# ---------------- 2
h1('BAB 2 — DETEKSI DINI: TANDA YANG PERLU DICATAT')
body('Daftar berikut bukan alat diagnosis. Ini adalah pengingat bagi ustadzah tentang perilaku yang perlu '
     'dicatat lebih teliti dan dibahas dengan Kepala Sekolah. Satu tanda tidak berarti apa-apa; yang '
     'bermakna adalah pola yang menetap dan mengganggu kegiatan harian anak.', sz=9.5, italic=True)

h2('2.1  Usia 3–4 Tahun')
table(['Area', 'Tanda yang perlu dicatat'], [
    ['Bahasa', 'Belum mengucapkan kata tunggal yang jelas; tidak merespons saat dipanggil nama; tidak menunjuk benda yang diinginkan'],
    ['Sosial', 'Tidak menunjukkan minat pada anak lain; tidak meniru gerakan sederhana (tepuk, lambaian); tidak melakukan kontak mata sama sekali'],
    ['Motorik', 'Belum bisa berjalan stabil; kesulitan memegang benda kecil; sering jatuh tanpa sebab jelas'],
    ['Regulasi', 'Menangis lebih dari 20 menit tanpa bisa ditenangkan; sangat terganggu oleh suara atau tekstur tertentu'],
    ['Kebiasaan', 'Belum bisa lepas dari popok di siang hari; menolak semua jenis makanan tertentu secara ekstrem'],
], widths=[3.0, 13.6])

h2('2.2  Usia 5–6 Tahun')
table(['Area', 'Tanda yang perlu dicatat'], [
    ['Bahasa', 'Bicara tidak dapat dipahami orang luar; tidak bisa menyusun kalimat 3 kata; tidak memahami instruksi dua langkah'],
    ['Sosial', 'Bermain sendiri secara kaku berulang; tidak memahami giliran; tidak menunjukkan empati sederhana'],
    ['Belajar', 'Tidak mengenal satu pun huruf setelah 6 bulan; tidak bisa menghitung sampai 5; tidak mengingat nama teman'],
    ['Perhatian', 'Tidak dapat bertahan pada satu aktivitas lebih dari 2 menit; terus bergerak tanpa henti; mengganggu kegiatan kelas setiap hari'],
    ['Emosi', 'Ledakan emosi hebat setiap hari; melukai diri sendiri atau teman; sangat sulit menyesuaikan diri dengan perubahan jadwal kecil'],
], widths=[3.0, 13.6])

h2('2.3  Format Catatan Perilaku')
table(['Yang dicatat', 'Contoh yang benar', 'Contoh yang salah'], [
    ['Waktu dan frekuensi', '“Selasa 12 Sep, 4 kali dalam 30 menit”', '“Sering sekali”'],
    ['Peristiwa pemicu', '“Saat diminta bergabung circle time”', '“Tidak mau ikut karena nakal”'],
    ['Perilaku spesifik', '“Menutup telinga dan berteriak selama 2 menit”', '“Marah-marah”'],
    ['Respons yang dicoba', '“Diajak ke area tenang, diberi waktu 3 menit”', '“Sudah dibujuk”'],
    ['Hasil', '“Tenang setelah 3 menit dan mau bergabung”', '“Masih susah”'],
], widths=[3.4, 7.4, 5.8])

pb()

# ---------------- 3
h1('BAB 3 — AKOMODASI DI KELAS MONTESSORI')
body('Keunggulan pendekatan Montessori untuk anak berkebutuhan khusus terletak pada tiga hal: '
     'pembelajaran individual, alat konkret, dan lingkungan yang dapat disesuaikan. Berikut akomodasi '
     'praktis per jenis kebutuhan.')

h2('3.1  Keterlambatan Bicara / Bahasa')
table(['Akomodasi', 'Cara Melakukan'], [
    ['Perbanyak waktu bicara berpasangan', 'Ustadzah duduk berhadapan, satu lawan satu, 5 menit setiap hari, membicarakan benda yang sedang dipegang anak'],
    ['Gunakan kartu bergambar', 'Anak menunjuk gambar untuk menyampaikan keinginan sebelum bisa mengucapkan kata'],
    ['Beri waktu tunggu 5–10 detik', 'Setelah bertanya, tunggu tanpa mengulang. Anak butuh waktu memproses'],
    ['Jangan memaksa mengulang', 'Cukup perluas: anak bilang “air”, ustadzah menjawab “ya, ini air minum”'],
], widths=[6.0, 10.6])

h2('3.2  Autism Spectrum Disorder (ASD)')
table(['Akomodasi', 'Cara Melakukan'], [
    ['Jadwal visual', 'Tempel urutan kegiatan bergambar di dinding; anak menunjuk tahap yang sedang berjalan'],
    ['Transisi bertahap', 'Beri penanda 5 menit sebelum kegiatan berganti, bukan langsung memindahkan'],
    ['Area tenang', 'Sediakan sudut nyaman dengan bantal dan alat sensori; anak boleh memakainya kapan pun tanpa izin'],
    ['Instruksi singkat', 'Satu instruksi satu langkah, dengan bahasa konkret. Hindari kiasan dan sindiran'],
    ['Batasi stimulasi', 'Kurangi suara keras, lampu menyilaukan, dan jumlah anak di sekitar saat anak belajar'],
    ['Minat khusus sebagai pintu masuk', 'Bila anak menyukai kereta, gunakan kereta untuk mengajarkan berhitung dan warna pertama kali'],
], widths=[6.0, 10.6])

h2('3.3  ADHD / Kesulitan Fokus')
table(['Akomodasi', 'Cara Melakukan'], [
    ['Sesi kerja pendek', 'Aktivitas 5–10 menit dengan penyelesaian jelas, lalu beri gerak'],
    ['Posisi duduk', 'Tempatkan dekat ustadzah dan jauh dari pintu atau jendela yang ramai'],
    ['Boleh bergerak', 'Izinkan berdiri sambil bekerja atau membawa alat berat ke meja sebagai “tugas gerak”'],
    ['Tanggung jawab kecil', 'Beri peran: membagikan gelas, memegang pintu, memanggil teman. Anak yang bergerak punya pekerjaan'],
    ['Cek pemahaman', 'Setelah instruksi, minta anak mengulang instruksi dengan bahasanya sendiri'],
], widths=[6.0, 10.6])

h2('3.4  Down Syndrome / Keterlambatan Perkembangan')
table(['Akomodasi', 'Cara Melakukan'], [
    ['Langkah lebih kecil', 'Satu aktivitas dipecah menjadi 3–4 tahap yang ditunjukkan satu per satu'],
    ['Alat lebih besar', 'Gunakan manik, penjepit, dan pegangan yang lebih besar agar sesuai kemampuan tangan'],
    ['Pengulangan lebih banyak', 'Satu keterampilan dilatih selama beberapa pekan, bukan diganti setiap hari'],
    ['Model sebaya', 'Duduk berpasangan dengan anak yang sabar dan mau mencontohkan'],
], widths=[6.0, 10.6])

h2('3.5  Gangguan Sensori')
table(['Akomodasi', 'Cara Melakukan'], [
    ['Kenali pemicu', 'Catat suara, tekstur, cahaya, atau bau yang memicu reaksi negatif'],
    ['Sediakan alat sensori', 'Headphone peredam, kain lembut, bola tekanan, alat kunyah bila diperlukan'],
    ['Tawarkan pilihan tekstur', 'Untuk kegiatan melukis, sediakan pilihan kuas, spons, atau jari; jangan memaksa satu cara'],
    ['Beri peringatan', 'Umumkan kegiatan yang akan berisik (misalnya tepuk bersama) sebelum dimulai'],
], widths=[6.0, 10.6])

pb()

# ---------------- 4
h1('BAB 4 — RENCANA PEMBELAJARAN INDIVIDUAL (RPI)')

h2('4.1  Kapan RPI Dibuat')
for x in ['Anak telah memiliki hasil asesmen dari psikolog atau dokter.',
          'Orang tua telah menandatangani persetujuan tertulis untuk dibuatkannya RPI.',
          'Kepala Sekolah telah membahas kebutuhan anak bersama ustadzah kelas.',
          'RPI tidak dibuat sebelum ada asesmen profesional, kecuali sebagai akomodasi sementara sambil menunggu asesmen.']:
    bullet(x)

h2('4.2  Komponen RPI')
table(['Komponen', 'Isi'], [
    ['Identitas', 'Nama, kelas, tanggal lahir, tanggal RPI dibuat, pihak yang menyusun'],
    ['Profil singkat', 'Kekuatan anak (wajib disebut lebih dulu), kebutuhan, hasil asesmen (bila ada)'],
    ['Tujuan jangka panjang', 'Satu tujuan yang ingin dicapai dalam satu tahun, dirumuskan positif dan terukur'],
    ['Tujuan jangka pendek', 'Dua sampai empat target per semester, spesifik dan dapat diamati'],
    ['Akomodasi', 'Penyesuaian alat, waktu, tempat, cara instruksi, dan bentuk asesmen'],
    ['Metode', 'Pendekatan yang akan dipakai, termasuk peran alat Montessori tertentu'],
    ['Indikator keberhasilan', 'Perilaku yang dapat diamati sebagai tanda target tercapai'],
    ['Pihak terlibat', 'Ustadzah kelas, shadow teacher (bila ada), orang tua, terapis luar'],
    ['Jadwal reviu', 'Setiap semester, atau lebih cepat bila ada perubahan signifikan'],
], widths=[3.6, 13.0])

h2('4.3  Contoh Rumusan Tujuan')
table(['Rumusan yang salah', 'Rumusan yang benar'], [
    ['“Agar anak bisa tenang”', '“Anak dapat duduk mengikuti circle time selama 5 menit tanpa meninggalkan lingkaran, dalam 8 dari 10 kesempatan”'],
    ['“Agar anak bisa bicara”', '“Anak mengucapkan 10 kata benda secara mandiri untuk menyampaikan keinginan dalam satu semester”'],
    ['“Agar anak tidak mengganggu teman”', '“Anak meminta alat dengan kalimat atau isyarat yang disepakati, tanpa merampas, dalam 7 dari 10 kesempatan”'],
    ['“Agar anak fokus”', '“Anak menyelesaikan satu aktivitas Montessori sampai tuntas tanpa berpindah dalam 8 menit, tiga kali dalam sepekan”'],
], widths=[6.5, 10.1])

h2('4.4  Reviu dan Dokumentasi')
for x in ['RPI disimpan dalam berkas terpisah dan bersifat rahasia; hanya diakses tim yang terlibat.',
          'Reviu dilakukan bersama orang tua, bukan sepihak oleh sekolah.',
          'Bila target tidak tercapai, yang direvisi adalah strategi — bukan menyalahkan anak.',
          'Perkembangan anak dilaporkan dalam rapor naratif seperti anak lain, tanpa menyebut diagnosis.']:
    bullet(x)

pb()

# ---------------- 5
h1('BAB 5 — KOMUNIKASI DENGAN ORANG TUA')

h2('5.1  Pertemuan Pertama')
body('Pertemuan ini menentukan apakah orang tua akan bekerja sama atau justru menutup diri. Urutan yang '
     'dianjurkan:')
for i, x in enumerate([
    'Mulai dari kekuatan anak. Sebutkan dua hal konkret yang anak sudah bisa.',
    'Sampaikan pengamatan dengan bahasa perilaku, bukan label: “kami mengamati bahwa…”, bukan “anak ini…”.',
    'Tanyakan lebih dulu: “Apakah di rumah juga demikian?” Beri ruang orang tua bercerita.',
    'Baru sampaikan saran: konsultasi ke profesional, bukan vonis.',
    'Tegaskan bahwa sekolah tetap menerima anak dan akan menyesuaikan kelas sambil menunggu proses.',
    'Tutup dengan kesepakatan tertulis: apa yang dilakukan sekolah, apa yang dilakukan orang tua, kapan bertemu lagi.']):
    num(x)
    if i == 5: pass

h2('5.2  Kalimat yang Perlu Dihindari')
table(['Hindari', 'Gunakan'], [
    ['“Anak Ibu sepertinya autis.”', '“Kami melihat beberapa perilaku yang perlu diperiksa lebih lanjut oleh ahlinya, misalnya …”'],
    ['“Ini sudah parah, harus segera terapi.”', '“Semakin dini didampingi, semakin besar peluang anak berkembang. Kami siap membantu prosesnya.”'],
    ['“Kalau tidak ditangani, dia tidak akan bisa ikut kelas.”', '“Kami ingin memastikan kelas ini cocok untuknya. Mari kita cari penyesuaian yang tepat.”'],
    ['“Anak lain jadi terganggu.”', '“Kami sedang mengatur kelas agar semua anak, termasuk anak Ibu, merasa aman.”'],
], widths=[7.0, 9.6])

h2('5.3  Bila Orang Tua Menolak')
body('Sebagian orang tua belum siap menerima. Itu hak mereka dan harus dihormati.')
for x in ['Jangan memaksa, jangan mengulang pembahasan di setiap pertemuan.',
          'Tetap berikan akomodasi kelas yang memungkinkan, tanpa menunggu asesmen.',
          'Catat setiap komunikasi dan akomodasi yang sudah diberikan.',
          'Buka pintu untuk membicarakannya kembali kapan saja.',
          'Bila perilaku anak membahayakan dirinya atau anak lain, sekolah berhak membatasi kegiatan tertentu dan wajib menyampaikan alasannya secara tertulis.']:
    bullet(x)

pb()

# ---------------- 6
h1('BAB 6 — SUMBER DAYA DAN KEBERLANJUTAN')

h2('6.1  Shadow Teacher (Pendamping Khusus)')
table(['Aspek', 'Ketentuan'], [
    ['Kapan diperlukan', 'Bila anak membutuhkan pendampingan hampir sepanjang hari agar aman dan dapat belajar'],
    ['Siapa yang menyediakan', 'Orang tua, baik secara mandiri maupun melalui lembaga terapi. Sekolah memfasilitasi koordinasi'],
    ['Peran di kelas', 'Mendampingi satu anak, bukan mengajar kelas; mengikuti arahan ustadzah kelas'],
    ['Batas peran', 'Tidak menggantikan ustadzah, tidak menangani anak lain, tidak membuat kebijakan sendiri'],
    ['Evaluasi', 'Setiap semester, untuk menilai apakah anak sudah bisa lebih mandiri'],
], widths=[4.0, 12.6])

h2('6.2  Kapasitas Sekolah')
body('Sekolah menetapkan batas jumlah anak berkebutuhan khusus per kelas agar layanan tetap berkualitas.')
table(['Jumlah kelas', 'Maksimal anak ABK per kelas', 'Catatan'], [
    ['2 rombongan belajar', '2 anak per kelas', 'Tahun pertama layanan inklusi'],
    ['3–4 rombongan belajar', '2–3 anak per kelas', 'Setelah memiliki ustadzah terlatih'],
    ['Di atas 4 rombongan belajar', 'Maksimal 20% dari total murid', 'Perlu ustadzah pendamping khusus'],
], widths=[4.6, 6.0, 6.0])

h2('6.3  Pengembangan Kapasitas Ustadzah')
for x in ['Pelatihan dasar deteksi dini dan penanganan perilaku, minimal 1 kali per semester.',
          'Kunjungan belajar ke sekolah inklusi yang sudah berjalan.',
          'Kolaborasi dengan psikolog atau terapis mitra untuk konsultasi kasus.',
          'Membaca bersama: satu buku tentang pendidikan inklusi per semester.']:
    bullet(x)

h1('BAB 7 — INDIKATOR KEBERHASILAN')
table(['Indikator', 'Target Tahun 1', 'Cara Mengukur'], [
    ['Anak ABK teridentifikasi dan mendapat akomodasi', '100% dari yang teridentifikasi', 'Berkas RPI atau catatan akomodasi'],
    ['Orang tua merasa didengar', 'Minimal 80%', 'Survei singkat setelah pertemuan'],
    ['Ustadzah mampu menerapkan minimal 3 akomodasi', 'Seluruh ustadzah', 'Observasi supervisi'],
    ['Tidak ada pelabelan di depan anak atau orang lain', 'Nol kejadian', 'Laporan insiden'],
    ['Anak ABK menunjukkan kemajuan pada minimal satu target RPI', 'Seluruh anak', 'Reviu RPI semester'],
], widths=[6.6, 4.6, 5.4])

pb()

# ---------------- LAMPIRAN
h1('LAMPIRAN 1 — FORMULIR CATATAN PERILAKU HARIAN')
t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Nama anak', ''), ('Kelas', ''), ('Tanggal', ''), ('Ustadzah pencatat', ''),
    ('Waktu kejadian', ''), ('Frekuensi hari ini', '____ kali'),
    ('Pemicu / situasi sebelum kejadian', ''),
    ('Perilaku yang diamati (uraikan spesifik)', ''),
    ('Respons ustadzah', ''),
    ('Hasil respons', ''),
    ('Tindak lanjut besok', ''),
]:
    cells = t.add_row().cells
    ct(cells[0], k, True, sz=9); shade(cells[0], 'F4F8F6'); ct(cells[1], v, sz=9)
    cells[0].width = Cm(6.2); cells[1].width = Cm(10.4)

h1('LAMPIRAN 2 — FORMULIR RPI (RINGKAS)')
t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Nama anak / kelas', ''), ('Tanggal lahir', ''),
    ('Tanggal RPI dibuat', ''), ('Pihak penyusun', ''),
    ('Kekuatan anak', ''),
    ('Kebutuhan khusus (hasil asesmen)', ''),
    ('Tujuan jangka panjang (1 tahun)', ''),
    ('Tujuan jangka pendek semester ini', '1. \n2. \n3.'),
    ('Akomodasi yang disepakati', ''),
    ('Indikator keberhasilan', ''),
    ('Pihak yang terlibat', ''),
    ('Jadwal reviu', ''),
    ('Tanda tangan orang tua', ''), ('Tanda tangan Kepala Sekolah', ''),
]:
    cells = t.add_row().cells
    ct(cells[0], k, True, sz=9); shade(cells[0], 'F4F8F6'); ct(cells[1], v, sz=9)
    cells[0].width = Cm(6.2); cells[1].width = Cm(10.4)

h1('LAMPIRAN 3 — DAFTAR RUJUKAN PROFESIONAL')
table(['Kebutuhan', 'Profesional yang dituju', 'Catatan'], [
    ['Keterlambatan bicara', 'Dokter anak, terapis wicara', 'Rujukan awal melalui dokter anak'],
    ['Kecurigaan ASD', 'Psikolog klinis anak atau dokter tumbuh kembang', 'Asesmen formal diperlukan'],
    ['Kesulitan fokus / hiperaktif', 'Dokter anak atau psikolog klinis anak', 'Jangan menyimpulkan sendiri dari perilaku kelas'],
    ['Sensori bermasalah', 'Terapis okupasi', 'Banyak praktik di Surabaya dan Sidoarjo'],
    ['Gangguan penglihatan / pendengaran', 'Dokter mata / THT', 'Skrining awal di puskesmas'],
    ['Dukungan keluarga', 'Psikolog keluarga atau konselor', 'Orang tua juga perlu didampingi'],
], widths=[4.6, 6.6, 5.4])
body('Sekolah menyimpan daftar kontak mitra terkini, namun tidak menerima imbalan apa pun dari pihak mana pun '
     'dan tidak mewajibkan orang tua memakai layanan tertentu.', sz=9, italic=True)

doc.save('/home/user/Kurikulum/Panduan_Anak_Berkebutuhan_Khusus.docx')
print('saved ABK')
