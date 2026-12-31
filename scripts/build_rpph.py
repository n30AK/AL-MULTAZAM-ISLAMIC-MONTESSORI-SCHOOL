#!/usr/bin/env python3
"""RPPH 32 pekan TK A & TK B — Al-Multazam Montessori School Mojokerto"""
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

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10)
st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(5)

sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
sec.top_margin = Cm(1.5); sec.bottom_margin = Cm(1.4)
sec.left_margin = Cm(1.5); sec.right_margin = Cm(1.5)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def ct(cell, text, bold=False, color=None, size=8, align=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    if align: p.alignment = align
    r = p.add_run(text)
    r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(14); r.font.color.rgb = GREEN
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '10')
    b.set(qn('w:space'), '3'); b.set(qn('w:color'), 'C9A227')
    pbdr.append(b); pPr.append(pbdr)


def body(text, size=9.5, italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text); r.italic = italic; r.font.size = Pt(size)
    return p


def bullet(text, size=9.5):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text).font.size = Pt(size)


HEADERS = ['Pekan', 'Tema / Sub-tema', 'Fokus 8 Stars', 'Practical Life',
           'Sensorial', 'Language & Math', 'Culture / Projek']
WIDTHS = [1.5, 5.0, 3.6, 4.3, 3.7, 4.0, 4.6]

# ------------------------------------------------------------------ TK A S1
TKA_S1 = [
    ('1–2', 'Diriku & Keluargaku\nIdentitas, nama, anggota keluarga', 'Tauhid: "Aku ciptaan Allah"; Adab: berbakti pada orang tua',
     'Menyisir, memakai sepatu, merapikan tas', 'Knob cylinder; mencocokkan foto keluarga',
     'Kosakata nama keluarga (ID/EN/AR); menghitung anggota keluarga',
     'Buku "Foto Keluargaku"; silsilah sederhana dari kertas'),
    ('3–4', 'Masjid & Adab Ibadah\nBagian masjid, adab masuk', 'Fiqih: adab masjid, wudhu; Adab: adab berbicara di masjid',
     'Melepas-memakai sandal, merapikan sajadah', 'Pink tower; menyusun bentuk kubah',
     'Kosakata masjid, mihrab, mimbar; pola geometri Islam', 'Fieldtrip: masjid terdekat; miniatur masjid dari kardus'),
    ('5–6', 'Hewan Ciptaan Allah\nHewan darat, air, udara', 'Tauhid: Allah Maha Pencipta; Sirah: hewan dalam Al-Qur\'an',
     'Menyendok pakan, menuang air minum hewan', 'Klasifikasi hewan 3 kategori; tekstur bulu/sisik',
     'Nama hewan 3 bahasa; menghitung kaki hewan', 'Fieldtrip: kebun binatang / peternakan; diorama hewan'),
    ('7–8', 'Tubuhku & Kebersihan\nAnggota tubuh & cara merawat', 'Fiqih: adab toilet, wudhu; Adab: menjaga kebersihan',
     'Cuci tangan 5 langkah, menyikat gigi, menyisir', 'Tracing bentuk tubuh; panca indera: raba & cium',
     'Nama anggota tubuh 3 bahasa; konsep kanan-kiri', 'Fieldtrip: klinik gigi; poster "Adab Toilet"'),
    ('9–10', 'Buah & Makanan Halal\nBuah lokal, halal-thayyib', 'Fiqih: makanan halal; Adab: doa sebelum & sesudah makan',
     'Mencuci buah, memotong pisang, menyiapkan meja', 'Sortir buah: warna, bentuk, besar-kecil',
     'Nama buah 3 bahasa; menghitung & mengelompokkan', 'Fieldtrip: pasar buah; kebun mini di sekolah'),
    ('11–12', 'Kendaraan & Adab Jalan\nTransportasi darat, laut, udara', 'Adab: adab di jalan, doa naik kendaraan; Tauhid: nikmat perjalanan',
     'Membuka-menutup tas, memakai helm mainan', 'Menyusun rel & jalan; pola urutan kendaraan',
     'Nama kendaraan 3 bahasa; konsep cepat-lambat', 'Fieldtrip: terminal / museum transportasi; kolase kendaraan'),
    ('13–14', 'Cuaca & Alam Semesta\nPanas, hujan, awan, bintang', 'Tauhid: Allah pengatur alam; Adab: syukur atas hujan',
     'Melipat jas hujan, menuang air, menyapu', 'Eksperimen air & uap; tekstur basah-kering',
     'Kosakata cuaca 3 bahasa; konsep waktu pagi-malam', 'Sains sederhana: siklus hujan dalam toples'),
    ('15–16', 'Lingkungan Sekolahku\nAdab menuntut ilmu & teman', 'Adab: adab menuntut ilmu, adab berteman; Tahfidz: murojaah 5 surah',
     'Merapikan rak, menyapu kelas, menyimpan mainan', 'Geometric cabinet; puzzle kelas',
     'Review huruf hijaiyah & angka 1–10; nama-nama teman',
     'Projek kelas: "Pohon Kebaikan" + pentas hafalan semester'),
]

# ------------------------------------------------------------------ TK A S2
TKA_S2 = [
    ('17–18', 'Tanaman & Berkah Alam\nBagian tanaman, menanam', 'Tauhid: Allah menumbuhkan; Adab: tidak merusak tanaman',
     'Menyiram tanaman, menyekop tanah, menanam biji', 'Sortir biji; tekstur daun & akar',
     'Bagian tanaman 3 bahasa; mengukur tinggi tanaman', 'Projek: kebun mini per anak dengan kartu pertumbuhan'),
    ('19–20', 'Air & Hujan\nManfaat air, hemat air', 'Fiqih: air untuk wudhu; Adab: tidak berlebihan (israf)',
     'Menuang air tanpa tumpah, mengelap meja', 'Bak air & spons; konsep terapung-tenggelam',
     'Kosakata air 3 bahasa; konsep penuh-setengah-kosong', 'Eksperimen terapung; kampanye "Hemat Air"'),
    ('21–22', 'Pekerjaan & Rezeki Halal\nPetani, pedagang, guru, dokter', 'Tauhid: Allah pemberi rezeki; Adab: berterima kasih pada pekerja',
     'Main peran berdagang; menghitung uang mainan', 'Klasifikasi alat kerja; puzzle profesi',
     'Nama profesi 3 bahasa; konsep jual-beli sederhana', 'Market day mini; wawancara satu pekerja di sekolah'),
    ('23–24', 'Rumahku & Tetanggaku\nAdab bertetangga, silaturahmi', 'Adab: adab bertamu, memberi salam; Sirah: Nabi menyayangi tetangga',
     'Mengetuk pintu, melepas sepatu, menyuguhkan air', 'Menyusun rumah dari balok; konsep dalam-luar',
     'Kosakata rumah 3 bahasa; konsep alamat & arah', 'Fieldtrip: berkunjung ke rumah tetangga sekolah'),
    ('25–26', 'Panca Indera & Nikmat Allah\nLima indera & fungsinya', 'Tauhid: nikmat Allah berupa indera; Adab: menjaga lisan & pandangan',
     'Mencuci tangan, merapikan mata & telinga (merawat)', 'Sensory bags; membedakan bau, rasa, tekstur',
     'Nama indera 3 bahasa; konsep kasar-halus, wangi-busuk', 'Eksperimen "Tebak dengan Mata Tertutup"'),
    ('27–28', 'Kisah Nabi & Hewan\nNabi Nuh, Nabi Sulaiman, Nabi Yunus', 'Sirah: 3 kisah Nabi; Adab: sabar & syukur',
     'Menyusun perahu dari stik es krim', 'Tekstur kayu & air; pola gelombang',
     'Menceritakan ulang kisah; kosakata bahtera & laut', 'Pentas cerita boneka; kolase kapal Nabi Nuh'),
    ('29–30', 'Ramadhan & Amal\nPuasa, sedekah, tarawih', 'Fiqih: puasa anak; Tahfidz: Juz 30 intensif; Adab: menahan diri',
     'Menyiapkan menu sahur mainan, merapikan mukena', 'Menghitung tanggal hijriah; kalender Ramadhan',
     'Kosakata Ramadhan 3 bahasa; konsep waktu berbuka', 'Projek: kaleng sedekah kelas; buka puasa bersama'),
    ('31–32', 'Idul Fitri & Silaturahmi\nMaaf-memaafkan, silaturahmi', 'Adab: saling memaafkan; Tahfidz: setoran akhir Juz 30',
     'Memakai baju sendiri, merapikan rumah', 'Pola ketupat & geometri; warna khas Lebaran',
     'Ucapan Idul Fitri 3 bahasa; review angka & huruf',
     'Wisuda mini & pentas tahfidz; rapor kepada orang tua'),
]

# ------------------------------------------------------------------ TK B S1
TKB_S1 = [
    ('1–2', 'Diriku & Silsilahku\nIdentitas, silsilah, cita-cita', 'Tauhid: asal-usul penciptaan; Adab: berbakti & birrul walidain',
     'Menyusun jadwal pagi mandiri; mengikat tali sepatu', 'Cylinder block; urutan usia keluarga',
     'Menulis nama sendiri; konsep generasi & urutan', 'Projek: poster silsilah 3 generasi + pohon cita-cita'),
    ('3–4', 'Adab Menuntut Ilmu\nMasjid, majelis, adab murid', 'Adab: adab murid & guru; Fiqih: adab masjid lanjutan',
     'Menyiapkan alat tulis, merapikan meja belajar', 'Geometric cabinet lanjutan; simetri',
     'Membaca kata sederhana; kalimat "Saya belajar karena Allah"', 'Fieldtrip: masjid & perpustakaan pesantren'),
    ('5–6', 'Hewan & Klasifikasi\nVertebrata, makanan, habitat', 'Tauhid: keanekaragaman ciptaan; Sirah: hewan dalam sirah',
     'Memberi makan & membersihkan kandang sekolah', 'Klasifikasi lanjutan 5 kelompok; siklus hidup',
     'Nama ilmiah sederhana; menulis 3–5 kata hewan', 'Projek: buku klasifikasi hewan buatan anak'),
    ('7–8', 'Tubuhku & Kesehatan\nOrgan dalam, gizi, olahraga', 'Fiqih: menjaga amanah tubuh; Adab: adab makan & tidur',
     'Menyiapkan bekal sehat; mencuci tangan 7 langkah', 'Model tubuh manusia; puzzle organ',
     'Nama organ 3 bahasa; konsep sehat-sakit', 'Fieldtrip: puskesmas; projek piramida makanan'),
    ('9–10', 'Makanan Halal & Thayyib\nLabel halal, gizi seimbang', 'Fiqih: kriteria halal; Adab: tidak mencela makanan',
     'Memasak sederhana: menyiapkan sandwich sehat', 'Sortir kemasan berlabel; tekstur bahan',
     'Membaca label halal; berhitung harga sederhana', 'Market day halal; cek label di kantin sekolah'),
    ('11–12', 'Kendaraan & Peta\nTransportasi & rute', 'Adab: adab perjalanan; Tauhid: nikmat transportasi',
     'Melipat peta kertas; menyiapkan tas perjalanan', 'Peta & kompas sederhana; arah mata angin',
     'Menggambar rute rumah–sekolah; konsep jarak', 'Projek: maket kota mini dengan jalan & rambu'),
    ('13–14', 'Alam Semesta & Waktu\nTata surya, siang-malam, kalender', 'Tauhid: Allah pengatur waktu; Fiqih: waktu sholat',
     'Mengatur jadwal harian; membaca jam', 'Model tata surya; urutan planet',
     'Nama planet 3 bahasa; jam & konsep waktu', 'Projek: jam matahari; kalender hijriah kelas'),
    ('15–16', 'Bumi & Benua\nPeta dunia, laut, gunung', 'Tauhid: bumi sebagai hamparan; Adab: menjaga bumi',
     'Merapikan alat globe; menyapu kelas', 'Globe & peta; kontinen & samudra',
     'Nama benua 3 bahasa; konsep besar-kecil luas', 'Projek: globe papier-mâché + presentasi benua'),
]

# ------------------------------------------------------------------ TK B S2
TKB_S2 = [
    ('17–18', 'Tanaman & Fotosintesis\nBagian, fungsi, siklus', 'Tauhid: proses tumbuh sebagai tanda kebesaran; Adab: syukur pangan',
     'Menyemai, memindah tanam, memberi label', 'Siklus hidup tanaman; urutan pertumbuhan',
     'Menulis laporan pengamatan; mengukur cm', 'Projek sains: 3 pot percobaan cahaya & air'),
    ('19–20', 'Air & Siklus Hidup\nSiklus air, ekosistem air', 'Fiqih: pembagian air; Adab: tidak mencemari',
     'Menyaring air sederhana; mengelap peralatan', 'Eksperimen filtrasi; konsep larut-tidak larut',
     'Kosakata sains 3 bahasa; mencatat hasil', 'Projek: mini water filter + presentasi'),
    ('21–22', 'Profesi & Sedekah\nEkonomi sederhana, zakat, sedekah', 'Fiqih: sedekah & zakat fitrah; Adab: amanah dalam kerja',
     'Main peran kasir; menghitung uang kembalian', 'Klasifikasi alat profesi; puzzle ekonomi',
     'Operasi tambah-kurang uang; kosakata profesi', 'Market day & penghitungan laba untuk sedekah kelas'),
    ('23–24', 'Kampungku & Sejarah\nMojokerto, Trowulan, Majapahit', 'Adab: cinta tanah air; Sirah: ulama Nusantara',
     'Merapikan perlengkapan fieldtrip; membawa bekal', 'Peta lokal; artefak & tekstur batu',
     'Menulis cerita pengalaman; garis waktu sejarah', 'Fieldtrip: Trowulan / Museum Majapahit'),
    ('25–26', 'Panca Indera & Sains\nPengamatan ilmiah', 'Tauhid: indera sebagai amanah; Adab: menjaga pandangan & lisan',
     'Menyiapkan alat eksperimen & merapikan', 'Eksperimen 5 indera; pencatatan sensori',
     'Hipotesis sederhana; menulis hasil pengamatan', 'Pekan Sains: pameran eksperimen karya anak'),
    ('27–28', 'Sirah: Ulama & Sahabat\nAbu Bakar, Umar, Utsman, Ali', 'Sirah: Khulafaur Rasyidin; Adab: meneladani kejujuran Umar',
     'Merapikan mushaf; menyiapkan majelis cerita', 'Garis waktu sirah; puzzle tokoh',
     'Menceritakan ulang kisah; menulis 3 kalimat', 'Pentas drama sirah singkat'),
    ('29–30', 'Ramadhan & Al-Qur\'an\nPuasa, tarawih, tadarus', 'Fiqih: puasa & yang membatalkan; Tahfidz: setoran intensif',
     'Menyiapkan sahur; merapikan mukena & sajadah', 'Kalender hijriah; hitung mundur Ramadhan',
     'Tadarus bersama; menulis doa harian', 'Projek: buku doa Ramadhan karya anak; buka bersama'),
    ('31–32', 'Idul Fitri & Persiapan SD\nSilaturahmi, kemandirian', 'Adab: memaafkan & bersilaturahmi; Review seluruh 8 Stars',
     'Menyiapkan diri mandiri: seragam, tas, bekal', 'Review 5 area Montessori secara menyeluruh',
     'Asesmen akhir: membaca, menulis, berhitung', 'Wisuda tahfidz & pentas akhir; rapor + rekomendasi SD'),
]


def week_table(rows, title):
    h1(title)
    t = doc.add_table(rows=1, cols=len(HEADERS))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(HEADERS):
        c = t.rows[0].cells[i]
        shade(c, '0F4D3A')
        ct(c, htxt, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=8.5)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            ct(cells[i], val, size=7.8, bold=(i == 0))
            if ri % 2 == 1:
                shade(cells[i], 'F4F8F6')
        # theme column bold-ish
    for r in t.rows:
        for i, w in enumerate(WIDTHS):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ================================ COVER ================================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(70)
r = p.add_run('RENCANA PELAKSANAAN PEMBELAJARAN HARIAN (RPPH)')
r.bold = True; r.font.size = Pt(13); r.font.color.rgb = GOLD

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(16)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(30); r.font.color.rgb = GREEN

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r = p.add_run('Pekan 1 – 32  ·  Semester 1 & 2  ·  TK A dan TK B')
r.font.size = Pt(12); r.font.color.rgb = MUTED

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(34)
r = p.add_run('Buku Kerja Ustadzah — Draf 1.0')
r.bold = True; r.font.size = Pt(11)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Divisi Kurikulum & Litbang  ·  YPI Al-Multazam Mojokerto  ·  2026')
r.font.size = Pt(10); r.font.color.rgb = MUTED

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================ CARA PAKAI ================================
h1('CARA MENGGUNAKAN BUKU INI')
body('Setiap baris tabel mewakili satu pekan pembelajaran. Satu pekan terdiri atas lima hari kerja, '
     'dengan tema dan sub-tema yang sama namun aktivitas Montessori yang berbeda setiap hari. '
     'Kolom "Fokus 8 Stars" menunjukkan pilar keislaman yang ditekankan pekan itu, sedangkan tiga '
     'kolom berikutnya berisi aktivitas per area Montessori.')
body('Alur penyusunan RPPH harian oleh ustadzah:')
bullet('Pilih baris pekan sesuai kalender akademik.')
bullet('Pecah tema pekan menjadi lima sub-aktivitas harian (Senin–Jumat).')
bullet('Tentukan satu aktivitas Practical Life, satu Sensorial, satu Language/Math, dan satu Culture per hari.')
bullet('Sisipkan waktu khusus Tahsin dan Tahfidz setiap hari pada blok My Morning Habit.')
bullet('Catat observasi anak pada lembar observasi harian (format di bagian akhir buku).')
body('Setiap akhir pekan, ustadzah menyerahkan RPPH pekan berikutnya kepada Koordinator Kurikulum '
     'untuk direview. Setiap akhir bulan, laporan naratif perkembangan anak dikirim ke orang tua.', italic=True)

h1('STRUKTUR JAM PEMBELAJARAN (BERLAKU UNTUK SEMUA PEKAN)')
t = doc.add_table(rows=1, cols=3); t.style = 'Table Grid'
for i, htxt in enumerate(['Waktu', 'Kegiatan', 'Muatan']):
    shade(t.rows[0].cells[i], '0F4D3A')
    ct(t.rows[0].cells[i], htxt, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=9)
for row in [
    ('07.30 – 07.45', 'Opening & Circle Time', 'Doa, salam, absensi, hafalan surat, hijaiyah'),
    ('07.45 – 08.30', 'My Morning Habit', 'Wudhu, sholat Dhuha, Tahsin Tilawati, Tahfidz'),
    ('08.30 – 09.15', 'Montessori Time I', 'Practical Life & Sensorial'),
    ('09.15 – 10.00', 'Montessori Time II', 'Language, Math, Culture'),
    ('10.00 – 10.30', 'Snack Time', 'Adab makan, doa, membereskan sendiri'),
    ('10.30 – 10.50', 'Class Project', 'Projek pekan / eksperimen / seni'),
    ('10.50 – 11.00', 'Closing', 'Refleksi, doa penutup, penjemputan')]:
    cells = t.add_row().cells
    for i, v in enumerate(row):
        ct(cells[i], v, size=8.5, bold=(i == 0))
for r in t.rows:
    for i, w in enumerate([3.2, 5.5, 12.0]):
        r.cells[i].width = Cm(w)

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================ TABLES ================================
week_table(TKA_S1, 'TK A — SEMESTER 1 (PEKAN 1–16)')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
week_table(TKA_S2, 'TK A — SEMESTER 2 (PEKAN 17–32)')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
week_table(TKB_S1, 'TK B — SEMESTER 1 (PEKAN 1–16)')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
week_table(TKB_S2, 'TK B — SEMESTER 2 (PEKAN 17–32)')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================ TEMPLATE ================================
h1('TEMPLATE RPPH HARIAN')
body('Salin format ini untuk setiap hari. Kolom kosong diisi ustadzah sesuai baris pekan yang berlaku.', italic=True)
t = doc.add_table(rows=0, cols=2); t.style = 'Table Grid'
for k, v in [
    ('Hari / Tanggal', ''), ('Kelas', ''), ('Pekan ke-', ''), ('Tema / Sub-tema', ''),
    ('Fokus 8 Stars', ''),
    ('Opening & Circle Time', 'Doa, salam, absensi, hafalan: ______________________'),
    ('My Morning Habit', 'Tahsin Tilawati level ____ ; Tahfidz surah ______________'),
    ('Practical Life', ''),
    ('Sensorial', ''), ('Language & Math', ''), ('Culture', ''),
    ('Class Project', ''),
    ('Observasi anak (catat 3 anak)', '1. ____________ 2. ____________ 3. ____________'),
    ('Catatan khusus / kendala', ''),
    ('Tanda tangan ustadzah', ''), ('Verifikasi Koordinator Kurikulum', '')]:
    cells = t.add_row().cells
    ct(cells[0], k, bold=True, size=9)
    shade(cells[0], 'F4F8F6')
    ct(cells[1], v, size=9)
for r in t.rows:
    r.cells[0].width = Cm(6.0); r.cells[1].width = Cm(20.0)

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================ ASESMEN ================================
h1('INSTRUMEN ASESMEN DAN PELAPORAN')
body('TK Al-Multazam tidak menggunakan nilai angka untuk anak usia dini. Penilaian dilakukan melalui '
     'observasi dan pendokumentasian karya anak, dengan empat tingkatan capaian.')

t = doc.add_table(rows=1, cols=2); t.style = 'Table Grid'
shade(t.rows[0].cells[0], '0F4D3A'); shade(t.rows[0].cells[1], '0F4D3A')
ct(t.rows[0].cells[0], 'Skala Capaian', bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=9)
ct(t.rows[0].cells[1], 'Deskripsi', bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=9)
for k, v in [
    ('BB — Belum Berkembang', 'Anak belum menunjukkan perilaku/keterampilan meski telah dibantu dan dicontohkan.'),
    ('MB — Mulai Berkembang', 'Anak mulai menunjukkan perilaku/keterampilan dengan bantuan dan pengingat ustadzah.'),
    ('BSH — Berkembang Sesuai Harapan', 'Anak menunjukkan perilaku/keterampilan secara mandiri tanpa bantuan.'),
    ('BSB — Berkembang Sangat Baik', 'Anak menunjukkan secara konsisten dan mampu membantu atau mencontohkan kepada teman.')]:
    cells = t.add_row().cells
    ct(cells[0], k, bold=True, size=9); ct(cells[1], v, size=9)
for r in t.rows:
    r.cells[0].width = Cm(7.0); r.cells[1].width = Cm(19.0)

doc.add_paragraph()
body('Aspek yang dinilai setiap bulan: (1) Nilai Agama dan Budi Pekerti melalui 8 Stars; '
     '(2) Jati Diri — kemandirian, sosial-emosional, motorik; (3) Dasar Literasi dan Matematika; '
     '(4) capaian per area Montessori. Setiap anak memiliki portofolio fisik berisi hasil karya '
     'dan galeri digital yang dapat diakses orang tua.')

print('building...')
doc.save('/home/user/RPPH_32_Pekan_TKA_TKB_AlMultazam.docx')
print('saved RPPH')
