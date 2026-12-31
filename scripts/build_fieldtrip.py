#!/usr/bin/env python3
"""Panduan 17 Fieldtrip — rute, biaya, lembar kerja anak"""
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
s0.left_margin = Cm(1.5); s0.right_margin = Cm(1.3)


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


def table(headers, rows, widths=None, sz=8.2):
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


# ======================= COVER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(44)
r = p.add_run('PANDUAN 17 FIELDTRIP EDUKATIF'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('TK AL-MULTAZAM ISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('Rute · Biaya · Lembar Kerja Anak · Prosedur Keselamatan')
r.font.size = Pt(11); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(28)
r = p.add_run('“Dunia adalah ruang kelas yang Allah bentangkan.”')
r.italic = True; r.font.size = Pt(10)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
r = p.add_run('Divisi Kurikulum · YPI Al-Multazam Mojokerto · 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ======================= PROSEDUR UMUM
h1('A.  PROSEDUR UMUM SETIAP FIELDTRIP')
h2('A.1  Sebelum Berangkat')
table(['No', 'Item', 'Penanggung Jawab', 'Batas Waktu'], [
    ['1', 'Survei lokasi (rute, toilet, tempat duduk, titik kumpul, akses darurat)', 'Koordinator Fieldtrip', 'H-14'],
    ['2', 'Konfirmasi izin/booking ke pengelola lokasi', 'Admin', 'H-10'],
    ['3', 'Surat pemberitahuan & formulir izin orang tua', 'Kepala Sekolah', 'H-7'],
    ['4', 'Penetapan biaya dan pembayaran orang tua', 'Admin', 'H-5'],
    ['5', 'Cek kesehatan anak (demam/batuk tidak diizinkan ikut)', 'Ustadzah kelas', 'H-1'],
    ['6', 'Penyusunan kelompok & penunjukan pendamping', 'Kepala Sekolah', 'H-1'],
    ['7', 'Pengecekan tas P3K, air minum, dan daftar hadir', 'Ustadzah pendamping', 'Hari H, 30 menit sebelum'],
], widths=[1.2, 15.0, 5.5, 4.0])

h2('A.2  Saat Kegiatan')
for x in ['Rasio pendamping minimal 1 orang dewasa : 5 anak. Ustadzah menghitung jumlah anak setiap kali berpindah titik.',
          'Setiap anak memakai tanda pengenal nama sekolah dan nomor kontak.',
          'Lembar kerja anak dibagikan sebelum masuk lokasi, diisi sambil mengamati (bukan dikerjakan di sekolah).',
          'Anak diberi waktu bebas terpimpin 10 menit di akhir kunjungan untuk bertanya.',
          'Tidak ada anak yang dibiarkan berjalan sendiri di luar kelompok.']:
    bullet(x)

h2('A.3  Setelah Kembali')
for x in ['Daftar hadir ditutup dan diarsipkan; laporan singkat ditulis ustadzah pada hari yang sama.',
          'Foto dikirim ke grup orang tua maksimal H+1.',
          'Lembar kerja anak disimpan sebagai bukti portofolio dan dinilai sebagai asesmen DLM/JD terkait.',
          'Evaluasi 15 menit bersama tim: apa yang berjalan baik, apa yang perlu diperbaiki.']:
    bullet(x)

h1('B.  DAFTAR 17 LOKASI FIELDTRIP')
body('Tabel berikut adalah rencana tahunan. Setiap lokasi terhubung dengan pekan tema pada RPPH 32 pekan.', sz=9)

TRIPS = [
    ('1', '3–4', 'Masjid & Adab Ibadah', 'Masjid Agung Al-Falah Mojokerto', '4 km / 15 mnt', 'Rp25.000',
     'Mengamati mihrab, mimbar, tempat wudhu; praktik wudhu; menghitung jumlah kubah dan jendela'),
    ('2', '3–4', 'Adab Menuntut Ilmu', 'Perpustakaan & Museum Pesantren Al-Multazam', '0 km / jalan kaki', 'Rp0',
     'Melihat kitab-kitab, mendengar cerita pendiri pesantren, menggambar satu benda bersejarah'),
    ('3', '5–6', 'Hewan Ciptaan Allah', 'Peternakan mitra Mojoanyar (sapi, kambing, unggas)', '6 km / 20 mnt', 'Rp35.000',
     'Memberi makan, mengamati ciri hewan, mengelompokkan hewan berdasarkan makanan'),
    ('4', '5–6', 'Hewan & Klasifikasi', 'Kebun Binatang Surabaya (KBS)', '52 km / 90 mnt', 'Rp110.000',
     'Lembar kerja klasifikasi 5 kelompok hewan; menggambar satu hewan dan menulis namanya 3 bahasa'),
    ('5', '7–8', 'Tubuhku & Kebersihan', 'Puskesmas Mojoanyar', '5 km / 15 mnt', 'Rp20.000',
     'Mengenal alat pemeriksaan, menyimak penjelasan dokter, mewarnai poster cuci tangan'),
    ('6', '7–8', 'Tubuhku & Kesehatan', 'Klinik gigi mitra Mojokerto', '5 km / 20 mnt', 'Rp30.000',
     'Melihat model gigi, praktik sikat gigi, mengisi lembar "gigi sehat vs gigi sakit"'),
    ('7', '9–10', 'Buah & Makanan Halal', 'Pasar Tanjung Anyar Mojokerto', '3 km / 15 mnt', 'Rp30.000',
     'Membeli 3 buah dengan uang sendiri, menimbang, menghitung kembalian, mengenal label halal'),
    ('8', '11–12', 'Kendaraan & Adab Jalan', 'Terminal Kertajaya Mojokerto', '6 km / 20 mnt', 'Rp25.000',
     'Mengamati jenis kendaraan, menghitung, latihan menyeberang aman, doa naik kendaraan'),
    ('9', '11–12', 'Kendaraan & Peta', 'Stasiun Mojokerto', '4 km / 15 mnt', 'Rp25.000',
     'Melihat jadwal kereta, mengenal loket dan peron, menggambar rute rumah–stasiun'),
    ('10', '13–14', 'Cuaca & Alam Semesta', 'Alun-alun Kota Mojokerto', '3 km / 15 mnt', 'Rp15.000',
     'Mengamati awan, mengukur suhu sederhana, bermain layang-layang kertas, melukis langit'),
    ('11', '17–18', 'Tanaman & Berkah Alam', 'Kebun hortikultura mitra Sooko', '7 km / 20 mnt', 'Rp35.000',
     'Memanen sayur, mengenal bagian tanaman, menanam satu bibit untuk dibawa pulang'),
    ('12', '19–20', 'Air & Siklus Hidup', 'Instalasi PDAM / sumber mata air Mojokerto', '8 km / 25 mnt', 'Rp30.000',
     'Melihat proses penyaringan air, eksperimen filtrasi sederhana, membuat poster hemat air'),
    ('13', '23–24', 'Rumahku & Tetanggaku', 'Rumah tetangga / warga sekitar sekolah', '1 km / jalan kaki', 'Rp10.000',
     'Praktik bertamu: salam, melepas sandi, membawa oleh-oleh, adab duduk, berpamitan'),
    ('14', '23–24', 'Kampungku & Sejarah', 'Museum Majapahit Trowulan', '15 km / 35 mnt', 'Rp40.000',
     'Mengamati artefak, menggambar satu benda kuno, wawancara singkat pemandu'),
    ('15', '23–24', 'Kampungku & Sejarah', 'Situs Bajang Ratu / Gapura Wringin Lawang', '17 km / 40 mnt', 'Rp35.000',
     'Mengamati bentuk gapura, menyusun garis waktu sederhana, melukis situs'),
    ('16', '27–28', 'Kisah Nabi & Hewan', 'Toko buku & alat tulis Mojokerto', '3 km / 15 mnt', 'Rp25.000',
     'Memilih satu buku cerita Nabi dengan uang sendiri, latihan meminta bantuan penjual'),
    ('17', '31–32', 'Idul Fitri & Silaturahmi', 'Kantor Pemadam Kebakaran / Kantor Pos Mojokerto', '4 km / 15 mnt', 'Rp20.000',
     'Mengenal profesi penolong, mencoba helm pemadam, mengirim kartu Idul Fitri ke orang tua'),
]
table(['No', 'Pekan', 'Tema Terkait', 'Lokasi', 'Jarak / Waktu', 'Biaya/Anak', 'Aktivitas & Lembar Kerja'],
      TRIPS, widths=[1.0, 1.5, 4.2, 6.0, 2.8, 2.0, 8.2], sz=7.6)

pb()

# ======================= DETAIL CARDS
h1('C.  RINCIAN PER LOKASI')
body('Setiap lokasi dilengkapi catatan risiko dan lembar kerja yang berbeda. Kartu di bawah dibawa '
     'ustadzah pendamping saat kunjungan.', sz=9, italic=True)

DETAIL = [
    ('1', 'Masjid Agung Al-Falah Mojokerto', 'Jl. Gajah Mada, Mojokerto',
     'Izin pengurus masjid H-7. Datang di luar waktu sholat berjamaah.', 'Lantai licin saat wudhu; awasi anak di area keran.',
     'LK-01: menggambar mihrab · menulis 3 nama benda di masjid · praktik urutan wudhu'),
    ('2', 'Perpustakaan & Museum Pesantren Al-Multazam', 'Kepuhanyar, Mojoanyar',
     'Koordinasi dengan pengurus pesantren. Jumlah anak dibatasi 15 per kunjungan.', 'Buku dan kitab tua mudah rusak; aturan "lihat, jangan pegang".',
     'LK-02: mewarnai kitab · menulis nama pendiri pesantren · satu pertanyaan untuk pengurus'),
    ('3', 'Peternakan mitra Mojoanyar', 'Desa Mojoanyar, Kab. Mojokerto',
     'Konfirmasi pemilik H-7. Pastikan hewan tenang dan kandang bersih.', 'Anak bisa terjatuh atau terinjak; cuci tangan wajib setelah selesai.',
     'LK-03: mengelompokkan hewan berdasarkan makanan · menggambar hewan favorit'),
    ('4', 'Kebun Binatang Surabaya (KBS)', 'Jl. Setail No. 1, Surabaya',
     'Bus pariwisata, berangkat 06.30. Tiket rombongan diajukan H-14.', 'Perjalanan jauh dan keramaian; anak memakai gelang nama dan nomor kontak.',
     'LK-04: tabel klasifikasi 5 kelompok · nama hewan 3 bahasa · denah sederhana rute kunjungan'),
    ('5', 'Puskesmas Mojoanyar', 'Kec. Mojoanyar, Kab. Mojokerto',
     'Surat permohonan kunjungan edukasi H-10. Waktu terbaik pagi sebelum ramai.', 'Bertemu pasien sakit; anak tidak masuk ruang perawatan, cukup ruang tunggu dan ruang edukasi.',
     'LK-05: mewarnai alat kesehatan · urutan 7 langkah cuci tangan'),
    ('6', 'Klinik gigi mitra', 'Kota Mojokerto',
     'Kunjungan edukasi tanpa tindakan medis. Didampingi 1 perawat.', 'Anak takut kursi gigi; diperkenalkan bertahap, tidak dipaksa duduk.',
     'LK-06: membedakan gambar gigi sehat dan sakit · menulis 3 makanan perusak gigi'),
    ('7', 'Pasar Tanjung Anyar', 'Kota Mojokerto',
     'Datang pagi 07.30 saat pasar aktif namun belum terlalu ramai.', 'Keramaian dan bau pasar; anak berpegangan tali kelompok dan memakai masker bila perlu.',
     'LK-07: daftar belanja 3 buah · menulis harga · menghitung kembalian'),
    ('8', 'Terminal Kertajaya', 'Kota Mojokerto',
     'Koordinator terminal diberi tahu H-7. Area terbatas pada ruang tunggu dan area parkir bus.', 'Kendaraan bergerak; anak tetap di area berpagar dan tidak mendekati bus yang menyala.',
     'LK-08: menghitung jenis kendaraan · menggambar rambu lalu lintas'),
    ('9', 'Stasiun Mojokerto', 'Kota Mojokerto',
     'Izin PT KAI H-14. Kegiatan di peron dihindari saat kereta melintas.', 'Kereta cepat dan celah peron; jarak aman 2 meter dari tepi peron, anak berpegangan.',
     'LK-09: membaca jadwal sederhana · menggambar rute rumah ke stasiun'),
    ('10', 'Alun-alun Kota Mojokerto', 'Kota Mojokerto',
     'Tidak perlu izin khusus. Hindari jam siang terik; datang 07.30.', 'Matahari dan dehidrasi; membawa air minum dan topi, durasi maksimal 60 menit.',
     'LK-10: menggambar awan yang terlihat · mencatat cuaca pagi ini'),
    ('11', 'Kebun hortikultura mitra Sooko', 'Kec. Sooko, Kab. Mojokerto',
     'Konfirmasi pemilik H-7. Siapkan bibit untuk dibawa pulang.', 'Tanah dan alat tajam; anak memakai sarung tangan dan hanya memakai sekop anak.',
     'LK-11: bagian tanaman · mengukur tinggi bibit · janji merawat tanaman'),
    ('12', 'Instalasi PDAM / mata air', 'Kab. Mojokerto',
     'Surat izin H-14. Kegiatan pada area demonstrasi, bukan area produksi bertekanan.', 'Area basah dan licin; anak memakai alas kaki anti slip dan tidak menyentuh panel.',
     'LK-12: urutan penyaringan air · poster "hemat air"'),
    ('13', 'Rumah tetangga / warga sekitar', 'Sekitar sekolah',
     'Pemberitahuan kepada tuan rumah H-7. Maksimal 10 anak per rumah.', 'Rumah sempit; kelompok kecil dan durasi singkat (45 menit).',
     'LK-13: urutan adab bertamu · menulis ucapan terima kasih'),
    ('14', 'Museum Majapahit Trowulan', 'Trowulan, Kab. Mojokerto',
     'Tiket rombongan H-10. Pemandu resmi dipesan lebih awal.', 'Artefak tidak boleh disentuh; anak diberi batas tali dan pengawasan ketat.',
     'LK-14: menggambar satu artefak · menulis nama benda · satu fakta yang dipelajari'),
    ('15', 'Situs Bajang Ratu / Wringin Lawang', 'Trowulan, Kab. Mojokerto',
     'Kunjungan digabung dengan lokasi 14 dalam satu perjalanan.', 'Batu berundak dan tidak rata; anak berjalan di jalur yang ditentukan.',
     'LK-15: bentuk gapura · menyusun garis waktu sederhana'),
    ('16', 'Toko buku & alat tulis', 'Kota Mojokerto',
     'Toko diberi tahu H-3. Setiap anak membawa uang maksimal Rp20.000.', 'Uang hilang atau barang tertukar; uang disimpan dalam kantong berlabel nama.',
     'LK-16: menulis judul buku pilihan · menggambar sampul buku'),
    ('17', 'Pemadam kebakaran / Kantor Pos', 'Kota Mojokerto',
     'Surat izin H-10. Kunjungan edukasi tanpa simulasi berbahaya.', 'Peralatan berat; anak hanya melihat dari jarak aman dan tidak memanjat kendaraan tanpa izin.',
     'LK-17: menulis profesi penolong · kartu ucapan Idul Fitri untuk orang tua'),
]
for no, nama, alamat, izin, risiko, lk in DETAIL:
    t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
    rows = [
        ('Lokasi & alamat', f'{nama} — {alamat}'),
        ('Perizinan', izin),
        ('Risiko & mitigasi', risiko),
        ('Lembar kerja anak', lk),
    ]
    for k, v in rows:
        cells = t.add_row().cells
        ct(cells[0], k, True, sz=8); shade(cells[0], 'F4F8F6')
        ct(cells[1], v, sz=8)
        cells[0].width = Cm(3.4); cells[1].width = Cm(23.6)
    # header row marker
    p = doc.paragraphs[-1]
    doc.add_paragraph().paragraph_format.space_after = Pt(0)

pb()

# ======================= TEMPLATE LK
h1('D.  TEMPLATE LEMBAR KERJA ANAK (LK)')
body('Satu lembar kerja per lokasi, dicetak A5 dan dijepit pada papan jalan anak. Format umum berikut '
     'dapat disesuaikan dengan tema lokasi.', sz=9)

t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Judul', 'Lembar Kerja Fieldtrip No. ___ — ________________________'),
    ('Nama anak', ''), ('Kelas', ''), ('Tanggal', ''),
    ('Sebelum berangkat', 'Apa yang aku ingin lihat di sana?  ______________________________'),
    ('Di lokasi — mengamati', 'Aku melihat: 1. ____________ 2. ____________ 3. ____________'),
    ('Di lokasi — menggambar', '(kotak gambar 8 × 8 cm)'),
    ('Di lokasi — menghitung', 'Aku menemukan ____ benda. Aku menghitung sampai angka ____'),
    ('Di lokasi — bertanya', 'Aku bertanya kepada ________________ tentang ________________'),
    ('Setelah pulang', 'Hal yang paling aku sukai: ______________________________'),
    ('Adab hari ini', '☐ memberi salam   ☐ berterima kasih   ☐ menjaga kebersihan   ☐ sabar menunggu'),
    ('Tanda tangan ustadzah', ''),
]:
    cells = t.add_row().cells
    ct(cells[0], k, True, sz=8.5); shade(cells[0], 'F4F8F6'); ct(cells[1], v, sz=8.5)
    cells[0].width = Cm(5.0); cells[1].width = Cm(22.0)

h1('E.  REKAP ANGGARAN FIELDTRIP PER TAHUN')
table(['Kategori', 'Jumlah Lokasi', 'Rata-rata Biaya/Anak', 'Total per Anak'], [
    ['Dalam kota (tanpa transport jauh)', '11 lokasi', 'Rp25.000', 'Rp275.000'],
    ['Luar kota (KBS Surabaya)', '1 lokasi', 'Rp110.000', 'Rp110.000'],
    ['Trowulan (2 lokasi digabung)', '2 lokasi', 'Rp40.000', 'Rp40.000'],
    ['Tanpa biaya (dalam pesantren)', '1 lokasi', 'Rp0', 'Rp0'],
    ['Total 17 lokasi', '15 kegiatan', '—', '± Rp425.000 / anak / tahun'],
], widths=[8.0, 4.0, 5.0, 5.4], sz=8.5)
body('Perkiraan ini sudah termasuk transportasi bersama dan tiket masuk, belum termasuk uang saku anak. '
     'Biaya ditagih per kegiatan, bukan di muka untuk setahun, agar orang tua lebih ringan.', sz=8.5, italic=True)

doc.save('/home/user/Kurikulum/Panduan_17_Fieldtrip.docx')
print('saved fieldtrip')
