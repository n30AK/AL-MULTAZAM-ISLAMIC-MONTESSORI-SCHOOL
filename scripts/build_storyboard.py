#!/usr/bin/env python3
"""Storyboard Video Profil Sekolah — 2 menit 30 detik"""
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
s0.top_margin = Cm(1.5); s0.bottom_margin = Cm(1.3)
s0.left_margin = Cm(1.4); s0.right_margin = Cm(1.2)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8):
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


def table(headers, rows, widths=None, sz=7.8):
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
p.paragraph_format.space_before = Pt(46)
r = p.add_run('STORYBOARD VIDEO PROFIL SEKOLAH'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('“Where Sholih & Sholihah Begin”')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('TK Al-Multazam Islamic Montessori School — Durasi 2 menit 30 detik')
r.font.size = Pt(11); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(32)
r = p.add_run('Format: 16:9 · 1080p · Versi 60 detik untuk Instagram Reels & TikTok\n'
              'Bahasa: Indonesia dengan subtitle Inggris')
r.font.size = Pt(9.5)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(28)
r = p.add_run('Dokumen produksi · Draf 1.0 · 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- KONSEP
h1('A.  KONSEP DAN ARAH PRODUKSI')
h2('A.1  Pesan Utama')
body('Satu pesan yang harus diingat penonton setelah menonton: “Di Mojokerto, ada sekolah Islam '
     'Montessori di bawah pesantren yang mendidik anak sejak usia dini dengan Al-Qur’an dan kemandirian.”')
h2('A.2  Nada dan Nuansa')
table(['Aspek', 'Keputusan'], [
    ['Nada', 'Hangat, tenang, jujur. Bukan iklan yang berteriak, tetapi ajakan yang menenangkan.'],
    ['Warna', 'Dominan hijau tua (#0F4D3A) dan krem hangat (#FDFBF6), aksen emas (#C9A227)'],
    ['Kamera', 'Banyak close-up tangan dan wajah anak, sedikit wide shot. Kamera setinggi mata anak.'],
    ['Musik', 'Instrumental lembut: gambus atau piano dengan nuansa nusantara. Tanpa vokal pada 20 detik pertama.'],
    ['Narasi', 'Suara perempuan dewasa, tenang, tempo lambat. Bukan suara iklan yang cepat.'],
    ['Teks di layar', 'Minimal. Hanya kalimat kunci, muncul 2 detik, font tebal sederhana.'],
    ['Yang dihindari', 'Anak yang dipaksa tersenyum ke kamera, musik heboh, klaim berlebihan seperti “terbaik se-Indonesia”.'],
], widths=[3.2, 24.0], sz=8.5)

h2('A.3  Referensi Visual')
for x in ['Gaya dokumenter lembut (bukan sinematik berlebihan) — anak terlihat alami, sesekali ada yang menangis atau malu.',
          'Tangan ustadzah yang membimbing tangan anak, bukan wajah ustadzah yang mendominasi.',
          'Detail tekstur: kayu aparatus, kain, air, pasir, halaman berumput.',
          'Cahaya alami pagi (07.00–09.00) dari jendela kelas.']:
    bullet(x)

pb()

# ---------------- STORYBOARD
h1('B.  STORYBOARD 12 SCENE')
SCENES = [
    ('1', '0:00–0:08', '8"',
     'Fade in. Close-up tangan anak kecil menyentuh permukaan kayu aparatus. Kamera perlahan naik ke wajah anak yang fokus.',
     '“Ada masa dalam hidup anak, ketika rasa ingin tahunya begitu besar…”',
     'AL-MULTAZAM MONTESSORI',
     'Musik mulai: piano lembut, satu nada bertahan'),
    ('2', '0:08–0:18', '10"',
     'Wide shot pagi: anak-anak berbaris memasuki gerbang, ustadzah menyalami satu per satu dengan salam.',
     '“…dan cara kita menyambutnya hari itu, menentukan siapa dirinya nanti.”',
     'Mojokerto · sejak 1994 di bawah Pesantren Al-Multazam',
     'Suara ambience: anak-anak, burung'),
    ('3', '0:18–0:30', '12"',
     'Cut cepat 4 shot: (a) wudhu di keran rendah, (b) anak sholat berjajar, (c) mushaf kecil terbuka, (d) mulut anak membaca.',
     '“Sebelum belajar berhitung, anak-anak kami belajar mengenal Allah. Sebelum belajar membaca, mereka belajar mencintai Al-Qur’an.”',
     'My Morning Habit · Tahfidz · Tahsin',
     'Musik naik perlahan'),
    ('4', '0:30–0:44', '14"',
     'Montessori time. Tiga shot berurutan: pink tower disusun, air dituang dari pitcher, manik-manik emas dihitung.',
     '“Kami tidak menuangkan pelajaran ke kepala anak. Kami menyiapkan ruang, agar anak menemukannya sendiri.”',
     'Metode Montessori · lima area',
     'Suara alami: bunyi kayu, air'),
    ('5', '0:44–0:54', '10"',
     'Ustadzah duduk di lantai, sejajar dengan anak, memberi contoh sekali lalu mundur. Anak mencoba.',
     '“Ustadzah kami bukan yang paling banyak bicara di kelas. Justru sebaliknya.”',
     'Rasio 10 anak : 2 ustadzah',
     'Musik turun, fokus ke narasi'),
    ('6', '0:54–1:06', '12"',
     'Anak menuang air, tumpah. Ia melihat ke kamera. Ustadzah tersenyum, memberi kain. Anak mengelap dan mencoba lagi.',
     '“Di sini, anak boleh salah. Karena dari tumpahan itulah ia belajar berdiri sendiri.”',
     'Kemandirian · Practical Life',
     'Tanpa musik, hanya suara kain dan air'),
    ('7', '1:06–1:18', '12"',
     'Vertical grouping: anak besar membantu anak kecil memakai sepatu. Cut ke dua anak berbagi alat.',
     '“Yang besar belajar memimpin. Yang kecil belajar percaya.”',
     'Kelas campur usia',
     'Musik kembali lembut'),
    ('8', '1:18–1:30', '12"',
     'Fieldtrip: anak-anak di kebun, memegang daun, melihat ke langit. Kamera handheld ringan.',
     '“Belajar tidak selalu di dalam kelas. Kadang di pasar, di masjid, atau di situs sejarah di kota kami sendiri.”',
     '17 fieldtrip setiap tahun',
     'Ambience luar ruang'),
    ('9', '1:30–1:42', '12"',
     'Wawancara singkat 2 orang tua (potongan 6 detik masing-masing), latar kelas blur.',
     'Ibu 1: “Anak saya sekarang minta wudhu sendiri setiap pagi.”\nIbu 2: “Saya merasa tetap ikut mendampingi, walau bekerja.”',
     'Suara orang tua',
     'Musik sangat pelan di bawah dialog'),
    ('10', '1:42–1:54', '12"',
     'Guru-guru berfoto bersama anak-anak di halaman. Kamera pelan mundur memperlihatkan gedung dan logo.',
     '“Kami bukan sekolah yang menjanjikan anak Anda menjadi jenius. Kami menemani Anda membentuk manusia yang utuh.”',
     '8 Stars Program',
     'Musik naik, menghangat'),
    ('11', '1:54–2:14', '20"',
     'Montase cepat: wisuda mini, pentas hafalan, anak memeluk orang tua, tawa di kelas.',
     '“Bertauhid. Beradab. Mandiri. Pencinta Al-Qur’an.”',
     'Tauhid · Adab · Mandiri · Al-Qur’an',
     'Musik mencapai puncak lembut'),
    ('12', '2:14–2:30', '16"',
     'Fade ke layar krem. Logo muncul di tengah. Alamat, nomor WhatsApp, dan akun Instagram muncul di bawah.',
     '“Al-Multazam Montessori. Tempat sholih dan sholihah dimulai.”',
     'Where Sholih & Sholihah Begin\nJl. Raya Kepuhanyar No. 24, Mojoanyar\n+62 856-7300-519\n@almultazam.montessori',
     'Musik menutup, satu nada bertahan lalu hilang'),
]
table(['No', 'Tempo', 'Durasi', 'Visual (Shot)', 'Narasi / Dialog', 'Teks di Layar', 'Audio'],
      SCENES, widths=[1.0, 3.0, 1.4, 8.2, 7.4, 4.2, 2.0], sz=7.4)

pb()

# ---------------- SHOT LIST
h1('C.  SHOT LIST PRODUKSI')
table(['Kode', 'Shot', 'Lokasi', 'Waktu Terbaik', 'Peralatan', 'Catatan'], [
    ['S01', 'Close-up tangan menyentuh aparatus', 'Ruang kelas', '07.45', 'Lensa 50mm, tripod', 'Gunakan cahaya jendela, tanpa flash'],
    ['S02', 'Wide gerbang & penyambutan', 'Halaman depan', '07.15', 'Lensa 24mm, gimbal', 'Siapkan 3 kali take, anak bisa malu'],
    ['S03', 'Wudhu & sholat Dhuha', 'Musholla', '08.00', 'Lensa 35mm, handheld', 'Hindari menampilkan wajah anak secara penuh bila belum ada izin'],
    ['S04', 'Baca mushaf', 'Ruang kelas', '08.20', 'Lensa 85mm, tripod', 'Fokus ke tangan dan mushaf'],
    ['S05', 'Pink tower / pouring', 'Ruang kelas', '08.45', 'Lensa 50mm, tripod rendah', 'Kamera setinggi meja anak'],
    ['S06', 'Ustadzah memberi contoh', 'Ruang kelas', '09.00', 'Lensa 35mm, handheld', 'Ambil dari belakang anak agar tidak mengganggu'],
    ['S07', 'Anak menumpahkan air & mencoba lagi', 'Ruang kelas', '09.15', 'Lensa 50mm, tripod', 'Shot paling penting; tunggu momen alami, jangan disutradarai'],
    ['S08', 'Anak besar membantu anak kecil', 'Ruang kelas', '09.30', 'Lensa 50mm', 'Cari momen spontan, jangan minta anak berakting'],
    ['S09', 'Fieldtrip kebun', 'Lokasi mitra', 'Hari fieldtrip, 08.00', 'Lensa 24-70mm, gimbal', 'Sekaligus ambil foto untuk brosur'],
    ['S10', 'Wawancara orang tua (2 orang)', 'Ruang tenang', 'Siang', 'Lensa 50mm, lapel mic', 'Siapkan 5 pertanyaan, ambil jawaban 20 detik, potong jadi 6 detik'],
    ['S11', 'Foto bersama & bangunan', 'Halaman', '16.00 (golden hour)', 'Lensa 24mm, drone opsional', 'Drone hanya bila ada operator bersertifikat'],
    ['S12', 'Insert detail: logo, papan nama, seragam', 'Area sekolah', 'Pagi', 'Lensa 100mm macro', 'Untuk bumper dan thumbnail'],
], widths=[1.4, 6.0, 3.4, 3.2, 4.0, 9.2], sz=7.8)

pb()

# ---------------- PRODUKSI
h1('D.  RENCANA PRODUKSI')

h2('D.1  Jadwal 4 Hari')
table(['Hari', 'Kegiatan', 'Durasi', 'Keluaran'], [
    ['Hari 1', 'Rapat pra-produksi: finalisasi storyboard, izin orang tua, jadwal talent', '2 jam', 'Storyboard disetujui, 100% izin tertanda'],
    ['Hari 2', 'Pengambilan gambar kelas (S01–S08, S12)', '6 jam', 'Seluruh materi dalam kelas'],
    ['Hari 3', 'Fieldtrip (S09) dan wawancara orang tua (S10)', '5 jam', 'Materi luar ruang dan dialog'],
    ['Hari 4', 'Foto bersama, bangunan, insert logo (S11, S12)', '4 jam', 'Materi penutup dan bumper'],
    ['Hari 5–8', 'Editing, color grading, musik, subtitle', '4 hari', 'Versi kasar (rough cut) untuk reviu'],
    ['Hari 9', 'Reviu Kepala Sekolah dan Yayasan', '1 jam', 'Catatan revisi'],
    ['Hari 10', 'Finalisasi dan ekspor 3 versi', '1 hari', 'Master 2:30, Reels 1:00, Teaser 0:15'],
], widths=[2.0, 10.0, 2.6, 6.6])

h2('D.2  Kebutuhan Talent dan Izin')
for x in ['Anak: 12–15 anak dari TK A dan TK B, dipilih yang sudah terbiasa di sekolah (bukan talent luar).',
          'Orang tua: 2 orang, dipilih dari yang sudah memberikan izin dan komunikatif.',
          'Ustadzah: 3 orang, tampil alami tanpa dialog terskenario.',
          'Izin tertulis orang tua untuk setiap anak yang tampil (format tersedia di bagian E).',
          'Anak yang tidak mendapat izin tetap boleh berada di kelas, namun wajahnya tidak diambil dari dekat.']:
    bullet(x)

h2('D.3  Estimasi Anggaran')
table(['Komponen', 'Estimasi'], [
    ['Videografer lepas (4 hari shooting + editing)', 'Rp4.500.000 – Rp7.000.000'],
    ['Sewa lensa tambahan / gimbal', 'Rp750.000'],
    ['Musik berlisensi bebas royalti', 'Rp500.000'],
    ['Subtitle dan penerjemah', 'Rp400.000'],
    ['Konsumsi tim dan talent selama produksi', 'Rp800.000'],
    ['Cetak izin, properti kecil, dan tak terduga', 'Rp450.000'],
    ['TOTAL', 'Rp7.400.000 – Rp9.900.000'],
], widths=[12.0, 8.0])

pb()

# ---------------- DISTRIBUSI
h1('E.  DISTRIBUSI DAN PEMANFAATAN')
table(['Kanal', 'Versi', 'Penempatan'], [
    ['Website', 'Master 2:30', 'Halaman beranda, di bawah hero (autoplay tanpa suara)'],
    ['YouTube', 'Master 2:30', 'Judul: “TK Islam Montessori di Mojokerto — Al-Multazam Montessori School”'],
    ['Instagram Reels', 'Versi 1:00', 'Potongan scene 3, 5, 7, 10, 12 dengan teks lebih besar'],
    ['TikTok', 'Versi 0:15 teaser', 'Hook: “Anak boleh salah. Karena dari tumpahan itulah ia belajar.”'],
    ['WhatsApp PPDB', 'Versi 1:00', 'Dikirim ke calon orang tua setelah sekolah survey'],
    ['Layar di ruang tunggu', 'Master 2:30 tanpa audio', 'Diputar berulang saat orang tua menunggu'],
], widths=[3.6, 3.6, 12.8])

h1('F.  FORMULIR IZIN ORANG TUA (SIAP CETAK)')
t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Nama anak', ''),
    ('Kelas', ''),
    ('Nama orang tua / wali', ''),
    ('No. WhatsApp', ''),
    ('Izin tampil dalam video', '☐ Ya, wajah anak boleh ditampilkan   ☐ Ya, tetapi hanya dari belakang/tangan   ☐ Tidak'),
    ('Izin tampil di media sosial', '☐ Instagram/TikTok sekolah   ☐ Website   ☐ YouTube   ☐ Media cetak'),
    ('Batas waktu izin', '☐ Selama anak bersekolah   ☐ Hanya untuk video ini'),
    ('Catatan khusus', ''),
    ('Tanda tangan & tanggal', ''),
]:
    cells = t.add_row().cells
    ct(cells[0], k, True, sz=9); shade(cells[0], 'F4F8F6'); ct(cells[1], v, sz=9)
    cells[0].width = Cm(6.0); cells[1].width = Cm(21.0)
body('Izin dapat dicabut kapan saja oleh orang tua dengan pemberitahuan tertulis, dan sekolah wajib '
     'menarik konten terkait dalam waktu 7 hari kerja.', sz=9, italic=True)

h1('G.  CATATAN AKHIR')
for x in ['Video ini menampilkan kondisi nyata, bukan rekonstruksi. Bila sekolah belum beroperasi penuh, tunda produksi.',
          'Jangan menggunakan anak dari sekolah lain sebagai talent — akan merusak kepercayaan.',
          'Simpan seluruh footage mentah minimal 2 tahun untuk pembuatan konten turunan.',
          'Perbarui video setiap 2 tahun atau bila ada perubahan besar (gedung baru, akreditasi).']:
    bullet(x)

doc.save('/home/user/Kurikulum/Storyboard_Video_Profil_Sekolah.docx')
print('saved storyboard')
