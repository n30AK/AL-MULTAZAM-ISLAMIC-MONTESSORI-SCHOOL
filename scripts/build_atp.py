#!/usr/bin/env python3
"""ATP 32 Pekan — pemetaan Tujuan Pembelajaran per pekan, selaras RPPH."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

GREEN = '0F4D3A'; GOLD = 'C9A227'; LIGHT = 'F4F8F6'; CREAM = 'FDFBF6'; GSOFT = 'E8F2ED'
THIN = Side(style='thin', color='C8D2CC')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

TP_REF = [
    ('NABP.1', 'Nilai Agama & Budi Pekerti', 'Mengenal Allah melalui ciptaan-Nya dan menyebut Asmaul Husna', 'Tauhid'),
    ('NABP.2', 'Nilai Agama & Budi Pekerti', 'Membiasakan adab dan akhlak mulia dalam interaksi sehari-hari', 'Adab & Akhlak'),
    ('NABP.3', 'Nilai Agama & Budi Pekerti', 'Melaksanakan ibadah sederhana: wudhu, sholat, puasa, doa harian', 'Fiqih'),
    ('NABP.4', 'Nilai Agama & Budi Pekerti', 'Mengenal dan meneladani kisah Nabi, sahabat, dan orang saleh', 'Sirah'),
    ('NABP.5', 'Nilai Agama & Budi Pekerti', 'Membaca huruf hijaiyah dan Al-Qur’an secara bertahap', 'Tahsin'),
    ('NABP.6', 'Nilai Agama & Budi Pekerti', 'Menghafal surah pendek dan mencintai Al-Qur’an', 'Tahfidz'),
    ('JD.1', 'Jati Diri', 'Mengenal identitas diri, keluarga, dan lingkungan terdekat', 'Culture'),
    ('JD.2', 'Jati Diri', 'Mengelola emosi dan menunjukkan sikap sabar serta syukur', 'Practical Life'),
    ('JD.3', 'Jati Diri', 'Menunjukkan kemandirian dalam kegiatan harian', 'Practical Life'),
    ('JD.4', 'Jati Diri', 'Berinteraksi sosial dengan adab: berbagi, bergiliran, menolong', 'Practical Life'),
    ('JD.5', 'Jati Diri', 'Mengembangkan motorik kasar dan halus', 'Sensorial & Practical Life'),
    ('DLM.1', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Menyimak, memahami, dan berbicara dalam bahasa Indonesia', 'Language'),
    ('DLM.2', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Mengenal huruf, bunyi, dan menulis tahap awal', 'Language'),
    ('DLM.3', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Menggunakan kosakata dasar Inggris dan Arab', 'Trilingual'),
    ('DLM.4', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Memahami konsep bilangan dan operasi sederhana', 'Math'),
    ('DLM.5', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Mengenal bentuk, ukuran, pola, dan klasifikasi', 'Sensorial & Math'),
    ('DLM.6', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Mengamati dan menyelidiki gejala alam sederhana', 'Culture & Sains'),
    ('DLM.7', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Mengenal lingkungan sosial, budaya, dan sejarah lokal', 'Culture'),
    ('DLM.8', 'Dasar Literasi, Matematika, Sains, Teknologi, Rekayasa, Seni', 'Berekspresi melalui seni musik, gerak, dan rupa', 'Culture & Seni'),
]

# pekan, tema, sub-tema, TP, fokus stars, aktivitas kunci, asesmen
TKA_S1 = [
    ('1–2', 'Diriku & Keluargaku', 'Identitas, nama, anggota keluarga', 'NABP.1, JD.1, DLM.1, DLM.3',
     'Tauhid, Adab', 'Knob cylinder, buku foto keluarga, kosakata anggota keluarga 3 bahasa',
     'Menyebut nama sendiri dan anggota keluarga; BSH bila menyebut tanpa dibantu'),
    ('3–4', 'Masjid & Adab Ibadah', 'Bagian masjid, adab masuk masjid', 'NABP.3, NABP.2, DLM.7, JD.3',
     'Fiqih, Adab', 'Praktik melepas sandal dan merapikan sajadah; fieldtrip masjid; miniatur masjid',
     'Praktik adab masjid dan wudhu dengan bimbingan'),
    ('5–6', 'Hewan Ciptaan Allah', 'Hewan darat, air, udara', 'NABP.1, NABP.4, DLM.6, DLM.5',
     'Tauhid, Sirah', 'Klasifikasi hewan 3 kategori; diorama; fieldtrip kebun binatang',
     'Mengelompokkan hewan berdasarkan tempat hidup'),
    ('7–8', 'Tubuhku & Kebersihan', 'Anggota tubuh dan cara merawat', 'NABP.3, JD.3, DLM.1, DLM.6',
     'Fiqih, Adab', 'Cuci tangan 5 langkah, sikat gigi, poster adab toilet; fieldtrip klinik gigi',
     ' Melakukan cuci tangan mandiri; menyebut 5 anggota tubuh'),
    ('9–10', 'Buah & Makanan Halal', 'Buah lokal, halal dan thayyib', 'NABP.3, NABP.2, DLM.4, DLM.5',
     'Fiqih, Adab', 'Mencuci dan memotong buah, sortir warna-bentuk; fieldtrip pasar buah; kebun mini',
     'Doa sebelum makan; menghitung 1–10 buah dengan benar'),
    ('11–12', 'Kendaraan & Adab Jalan', 'Transportasi darat, laut, udara', 'NABP.2, DLM.3, DLM.7, JD.4, JD.5',
     'Adab, Tauhid', 'Kolase kendaraan, menyusun rel dan jalan; fieldtrip terminal',
     'Menyebut 6 kendaraan 3 bahasa; doa naik kendaraan'),
    ('13–14', 'Cuaca & Alam Semesta', 'Panas, hujan, awan, bintang', 'NABP.1, DLM.6, DLM.1, DLM.8',
     'Tauhid, Adab', 'Eksperimen siklus hujan dalam toples; melukis awan; menyanyi tema cuaca',
     'Menjelaskan urutan hujan dengan bahasa sendiri'),
    ('15–16', 'Lingkungan Sekolahku', 'Adab menuntut ilmu dan berteman', 'NABP.2, NABP.6, NABP.5, JD.4, DLM.2',
     'Adab, Tahfidz', 'Pohon kebaikan kelas; pentas hafalan semester; merapikan rak',
     'Murojaah 5 surah; menyebut aturan kelas dan mematuhinya'),
]

TKA_S2 = [
    ('17–18', 'Tanaman & Berkah Alam', 'Bagian tanaman, menanam', 'NABP.1, DLM.6, DLM.4, JD.3',
     'Tauhid, Adab', 'Kebun mini per anak, kartu pertumbuhan, menyiram tanaman',
     'Menyebut 4 bagian tanaman; menyiram tanpa dibantu'),
    ('19–20', 'Air & Hujan', 'Manfaat air, hemat air', 'NABP.3, NABP.2, DLM.6, DLM.5, JD.5',
     'Fiqih, Adab', 'Eksperimen terapung-tenggelam, menuang air, kampanye hemat air',
     'Menuang tanpa tumpah; membedakan terapung dan tenggelam'),
    ('21–22', 'Pekerjaan & Rezeki Halal', 'Petani, pedagang, guru, dokter', 'NABP.1, NABP.2, DLM.4, DLM.7',
     'Tauhid, Adab', 'Market day mini, main peran berdagang, wawancara pekerja sekolah',
     'Menyebut 6 profesi; berterima kasih kepada pekerja'),
    ('23–24', 'Rumahku & Tetanggaku', 'Adab bertetangga, silaturahmi', 'NABP.2, NABP.4, JD.4, DLM.1, JD.1',
     'Adab, Sirah', 'Berkunjung ke rumah tetangga sekolah; menyusun rumah dari balok',
     'Mengucap salam saat bertamu; berbagi dengan teman'),
    ('25–26', 'Panca Indera & Nikmat Allah', 'Lima indera dan fungsinya', 'NABP.1, NABP.2, DLM.6, DLM.5',
     'Tauhid, Adab', 'Sensory bags, tebak bau dan rasa, eksperimen mata tertutup',
     'Menghubungkan indera dengan fungsinya dengan benar'),
    ('27–28', 'Kisah Nabi & Hewan', 'Nabi Nuh, Nabi Sulaiman, Nabi Yunus', 'NABP.4, NABP.2, JD.2, DLM.8',
     'Sirah, Adab', 'Pentas cerita boneka, kolase kapal Nabi Nuh, menyusun perahu stik',
     'Menceritakan ulang satu kisah Nabi dengan runtut'),
    ('29–30', 'Ramadhan & Amal', 'Puasa, sedekah, tarawih', 'NABP.3, NABP.6, NABP.5, JD.2, DLM.8',
     'Fiqih, Tahfidz', 'Kaleng sedekah kelas, kalender Ramadhan, buka puasa bersama',
     'Menyebut 3 amalan Ramadhan; menambah 2 surah hafalan'),
    ('31–32', 'Idul Fitri & Silaturahmi', 'Maaf-memaafkan, silaturahmi', 'NABP.2, NABP.6, JD.4, DLM.2',
     'Adab, Tahfidz', 'Wisuda mini, pentas tahfidz, kartu ucapan Idul Fitri',
     'Setoran akhir Juz 30; mengucapkan maaf kepada teman'),
]

TKB_S1 = [
    ('1–2', 'Diriku & Silsilahku', 'Identitas, silsilah, cita-cita', 'NABP.1, JD.1, DLM.2, DLM.7',
     'Tauhid, Adab', 'Poster silsilah 3 generasi, pohon cita-cita, menulis nama sendiri',
     'Menulis nama sendiri; menyebut garis keturunan 2 tingkat'),
    ('3–4', 'Adab Menuntut Ilmu', 'Masjid, majelis, adab murid', 'NABP.2, NABP.3, JD.3, DLM.1, JD.2',
     'Adab, Fiqih', 'Menyiapkan alat tulis, mengatur meja belajar, fieldtrip perpustakaan pesantren',
     'Menyiapkan perlengkapan belajar mandiri; adab bertanya'),
    ('5–6', 'Hewan & Klasifikasi', 'Vertebrata, makanan, habitat', 'NABP.1, NABP.4, DLM.5, DLM.6, JD.4',
     'Tauhid, Sirah', 'Klasifikasi 5 kelompok hewan, buku klasifikasi buatan anak, memberi makan hewan sekolah',
     'Mengelompokkan hewan ke 5 kelompok dengan alasan'),
    ('7–8', 'Tubuhku & Kesehatan', 'Organ dalam, gizi, olahraga', 'NABP.3, JD.3, DLM.6, DLM.3',
     'Fiqih, Adab', 'Puzzle organ tubuh, piramida makanan, fieldtrip puskesmas',
     'Menyebut 5 organ dan fungsinya; menyusun menu sehat'),
    ('9–10', 'Makanan Halal & Thayyib', 'Label halal, gizi seimbang', 'NABP.3, NABP.2, DLM.4, DLM.6',
     'Fiqih, Adab', 'Membaca label halal, market day halal, memasak sandwich sehat',
     'Mengidentifikasi logo halal; berhitung harga sederhana'),
    ('11–12', 'Kendaraan & Peta', 'Transportasi dan rute', 'NABP.2, DLM.7, DLM.5, DLM.4, JD.5',
     'Adab, Tauhid', 'Maket kota dengan rambu, menggambar rute rumah–sekolah, arah mata angin',
     'Menggambar rute dan menyebut 4 arah mata angin'),
    ('13–14', 'Alam Semesta & Waktu', 'Tata surya, siang-malam, kalender', 'NABP.1, NABP.3, DLM.6, DLM.4, DLM.3',
     'Tauhid, Fiqih', 'Model tata surya, jam matahari, kalender hijriah kelas',
     'Membaca jam bulat; menyebut urutan waktu sholat'),
    ('15–16', 'Bumi & Benua', 'Peta dunia, laut, gunung', 'NABP.1, NABP.2, NABP.5, DLM.7, DLM.5',
     'Tauhid, Adab', 'Globe papier-mâché, presentasi benua, peta kontinen',
     'Menyebut 5 benua; presentasi singkat di depan kelas'),
]

TKB_S2 = [
    ('17–18', 'Tanaman & Fotosintesis', 'Bagian, fungsi, siklus', 'NABP.1, DLM.6, DLM.2, DLM.4, JD.5',
     'Tauhid, Adab', 'Tiga pot percobaan cahaya & air, laporan pengamatan, mengukur tinggi tanaman',
     'Mencatat hasil pengamatan; menjelaskan kebutuhan tanaman'),
    ('19–20', 'Air & Siklus Hidup', 'Siklus air, ekosistem air', 'NABP.3, NABP.2, DLM.6, DLM.5',
     'Fiqih, Adab', 'Mini water filter, presentasi hasil filtrasi, pembagian air dalam fiqih',
     'Menjelaskan urutan siklus air; menyimpulkan hasil percobaan'),
    ('21–22', 'Profesi & Sedekah', 'Ekonomi sederhana, zakat, sedekah', 'NABP.3, NABP.2, DLM.4, DLM.7, JD.4',
     'Fiqih, Adab', 'Market day dengan penghitungan laba, sedekah kelas, main peran kasir',
     'Menghitung uang kembalian; menyisihkan sebagian untuk sedekah'),
    ('23–24', 'Kampungku & Sejarah', 'Mojokerto, Trowulan, Majapahit', 'NABP.4, NABP.2, DLM.7, DLM.1, JD.1',
     'Adab, Sirah', 'Maket kampung, garis waktu sejarah, fieldtrip Trowulan',
     'Menceritakan satu fakta sejarah lokal; membuat garis waktu'),
    ('25–26', 'Panca Indera & Sains', 'Pengamatan ilmiah', 'NABP.1, NABP.2, DLM.6, DLM.8',
     'Tauhid, Adab', 'Pekan Sains, pameran eksperimen, pencatatan hipotesis sederhana',
     'Menyampaikan dugaan lalu menguji; mempresentasikan hasil'),
    ('27–28', 'Sirah: Ulama & Sahabat', 'Abu Bakar, Umar, Utsman, Ali', 'NABP.4, NABP.2, JD.2, DLM.1',
     'Sirah, Adab', 'Pentas drama sirah, garis waktu tokoh, menulis 3 kalimat kisah',
     'Menceritakan satu kisah sahabat; menulis 3 kalimat'),
    ('29–30', 'Ramadhan & Al-Qur’an', 'Puasa, tarawih, tadarus', 'NABP.3, NABP.6, NABP.5, DLM.8',
     'Fiqih, Tahfidz', 'Buku doa Ramadhan karya anak, tadarus bersama, buka bersama',
     'Menyebut hal yang membatalkan puasa; tadarus mandiri'),
    ('31–32', 'Idul Fitri & Persiapan SD', 'Silaturahmi, kemandirian', 'NABP.2, NABP.6, JD.3, DLM.2',
     'Adab, Tahfidz', 'Wisuda tahfidz, asesmen akhir membaca-menulis-berhitung, pentas akhir',
     'Membaca kata sederhana; menulis 5 kata; berhitung 1–20'),
]

HEADERS = ['Pekan', 'Tema', 'Sub-tema', 'Kode TP', 'Fokus 8 Stars', 'Aktivitas Kunci', 'Indikator Asesmen Pekan']
WIDTHS = [8, 26, 30, 26, 20, 52, 52]


def sheet(wb, title, rows, subtitle):
    ws = wb.create_sheet(title)

    ws.merge_cells('A1:G1')
    c = ws['A1']
    c.value = 'AL-MULTAZAM ISLAMIC MONTESSORI SCHOOL — ALUR TUJUAN PEMBELAJARAN'
    c.font = Font(bold=True, size=13, color=GREEN)
    c.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 26

    ws.merge_cells('A2:G2')
    c = ws['A2']
    c.value = subtitle
    c.font = Font(size=9, italic=True, color='5F7168')
    c.alignment = Alignment(horizontal='center')
    ws.row_dimensions[2].height = 18

    hr = 4
    for i, h in enumerate(HEADERS, 1):
        cell = ws.cell(row=hr, column=i, value=h)
        cell.font = Font(bold=True, size=9.5, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor=GREEN)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[hr].height = 30

    for r, row in enumerate(rows, hr + 1):
        for i, val in enumerate(row, 1):
            cell = ws.cell(row=r, column=i, value=val)
            cell.font = Font(size=9, bold=(i == 1))
            cell.alignment = Alignment(vertical='top', wrap_text=True,
                                       horizontal='center' if i == 1 else 'left')
            cell.border = BORDER
            if (r - hr) % 2 == 0:
                cell.fill = PatternFill('solid', fgColor=LIGHT)
        ws.row_dimensions[r].height = 46

    for i, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'A5'
    ws.auto_filter.ref = f'A{hr}:G{hr + len(rows)}'
    return ws


wb = Workbook()
wb.remove(wb.active)

# ---------------- Sheet 1: Kode TP
ws = wb.create_sheet('Kode TP')
ws.merge_cells('A1:D1')
c = ws['A1']; c.value = 'DAFTAR KODE TUJUAN PEMBELAJARAN (TP) — FASE FONDASI'
c.font = Font(bold=True, size=13, color=GREEN); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[1].height = 26
ws.merge_cells('A2:D2')
c = ws['A2']; c.value = 'Sembilan belas butir TP ini menjadi rujukan seluruh RPPH, program semester, dan instrumen asesmen.'
c.font = Font(size=9, italic=True, color='5F7168'); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[2].height = 18

for i, h in enumerate(['Kode', 'Elemen CP', 'Tujuan Pembelajaran', 'Muatan 8 Stars / Area'], 1):
    cell = ws.cell(row=4, column=i, value=h)
    cell.font = Font(bold=True, size=9.5, color='FFFFFF')
    cell.fill = PatternFill('solid', fgColor=GREEN)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = BORDER
ws.row_dimensions[4].height = 30

for r, row in enumerate(TP_REF, 5):
    for i, val in enumerate(row, 1):
        cell = ws.cell(row=r, column=i, value=val)
        cell.font = Font(size=9, bold=(i == 1))
        cell.alignment = Alignment(vertical='top', wrap_text=True, horizontal='center' if i == 1 else 'left')
        cell.border = BORDER
        if (r - 4) % 2 == 0:
            cell.fill = PatternFill('solid', fgColor=LIGHT)
    ws.row_dimensions[r].height = 30

for i, w in enumerate([10, 42, 74, 28], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = 'A5'

sheet(wb, 'TK A S1', TKA_S1, 'TK A · Semester 1 · Pekan 1–16 · Juli–Desember 2027')
sheet(wb, 'TK A S2', TKA_S2, 'TK A · Semester 2 · Pekan 17–32 · Januari–Juni 2028')
sheet(wb, 'TK B S1', TKB_S1, 'TK B · Semester 1 · Pekan 1–16 · Juli–Desember 2027')
sheet(wb, 'TK B S2', TKB_S2, 'TK B · Semester 2 · Pekan 17–32 · Januari–Juni 2028')

# ---------------- Sheet 6: Rekap ketercapaian TP
ws = wb.create_sheet('Rekap Ketercapaian')
ws.merge_cells('A1:F1')
c = ws['A1']; c.value = 'REKAP KETER CAPAIAN TIAP TP SEPANJANG TAHUN'
c.font = Font(bold=True, size=13, color=GREEN); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[1].height = 26
ws.merge_cells('A2:F2')
c = ws['A2']; c.value = 'Memastikan seluruh 19 TP tercapai minimal dua kali dalam satu tahun ajaran.'
c.font = Font(size=9, italic=True, color='5F7168'); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[2].height = 18

for i, h in enumerate(['Kode TP', 'Tujuan Pembelajaran', 'Pekan di TK A', 'Jumlah (TK A)', 'Pekan di TK B', 'Jumlah (TK B)'], 1):
    cell = ws.cell(row=4, column=i, value=h)
    cell.font = Font(bold=True, size=9.5, color='FFFFFF')
    cell.fill = PatternFill('solid', fgColor=GREEN)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = BORDER
ws.row_dimensions[4].height = 32

def weeks_for(code, data):
    return [row[0] for row in data if code in row[3]]

for r, (code, elem, desc, stars) in enumerate(TP_REF, 5):
    a = weeks_for(code, TKA_S1 + TKA_S2)
    b = weeks_for(code, TKB_S1 + TKB_S2)
    vals = [code, desc, ', '.join(a) if a else '—', len(a), ', '.join(b) if b else '—', len(b)]
    for i, val in enumerate(vals, 1):
        cell = ws.cell(row=r, column=i, value=val)
        cell.font = Font(size=9, bold=(i == 1))
        cell.alignment = Alignment(vertical='top', wrap_text=True,
                                   horizontal='center' if i in (1, 4, 6) else 'left')
        cell.border = BORDER
        if len(a) < 2 or len(b) < 2:
            cell.fill = PatternFill('solid', fgColor='FDF1D8')
        elif (r - 4) % 2 == 0:
            cell.fill = PatternFill('solid', fgColor=LIGHT)
    ws.row_dimensions[r].height = 32

for i, w in enumerate([10, 62, 22, 12, 22, 12], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = 'A5'

wb.save('/home/user/Kurikulum/ATP_32_Pekan_TKA_TKB.xlsx')
print('saved ATP')
