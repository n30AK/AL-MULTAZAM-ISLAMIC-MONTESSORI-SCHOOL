#!/usr/bin/env python3
"""Template Laporan Keuangan Sekolah — spreadsheet berformula"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule

GREEN = '0F4D3A'; GOLD = 'C9A227'; LIGHT = 'F4F8F6'; SOFT = 'E8F2ED'; CREAM = 'FDFBF6'
WARN = 'FDE2D8'; INPUT = 'FFF9E6'; BLUE = 'EAF1FB'
THIN = Side(style='thin', color='C8D2CC')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FMT = '#,##0;[Red]-#,##0'

wb = Workbook()
wb.remove(wb.active)


def hdr(ws, row, headers, widths, fill=GREEN, sizes=9.5, height=30):
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = Font(bold=True, size=sizes, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=fill)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[row].height = height
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def title(ws, text, sub, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=text)
    c.font = Font(bold=True, size=13, color=GREEN)
    c.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(size=8.5, italic=True, color='5F7168')
    c.alignment = Alignment(horizontal='center')
    ws.row_dimensions[2].height = 16


# ============================================================ REFERENSI
ref = wb.create_sheet('Referensi')
title(ref, 'DATA REFERENSI', 'Jangan mengubah struktur kolom pada lembar ini.', 4)
BULAN = ['2027-07', '2027-08', '2027-09', '2027-10', '2027-11', '2027-12',
         '2028-01', '2028-02', '2028-03', '2028-04', '2028-05', '2028-06']
LABEL = ['Jul 2027', 'Agu 2027', 'Sep 2027', 'Okt 2027', 'Nov 2027', 'Des 2027',
         'Jan 2028', 'Feb 2028', 'Mar 2028', 'Apr 2028', 'Mei 2028', 'Jun 2028']
hdr(ref, 4, ['Periode', 'Label Bulan', '', ''], [14, 14, 3, 3], height=22)
for i, (p, l) in enumerate(zip(BULAN, LABEL), 5):
    ref.cell(row=i, column=1, value=p).font = Font(size=9)
    ref.cell(row=i, column=2, value=l).font = Font(size=9)

JENIS = ['Uang Pendaftaran', 'Uang Pangkal', 'SPP', 'Fieldtrip', 'Ekstrakurikuler', 'Donasi', 'Lain-lain']
KATEGORI = ['Honor SDM', 'Sewa Gedung', 'Listrik & Air', 'Internet & Telepon', 'Bahan Habis Pakai',
            'Pengadaan Aset', 'Kegiatan & Fieldtrip', 'Marketing', 'Perawatan', 'Transportasi',
            'Konsumsi', 'Lain-lain']
hdr(ref, 4, ['Periode', 'Label Bulan', 'Jenis Penerimaan', 'Kategori Pengeluaran'], [14, 14, 22, 24], height=22)
for i in range(12):
    if i < len(JENIS):
        ref.cell(row=5 + i, column=3, value=JENIS[i]).font = Font(size=9)
    if i < len(KATEGORI):
        ref.cell(row=5 + i, column=4, value=KATEGORI[i]).font = Font(size=9)
for i, k in enumerate(KATEGORI[12:], 17):
    ref.cell(row=i, column=4, value=k).font = Font(size=9)

for i in range(5, 17):
    for j in (1, 2):
        ref.cell(row=i, column=j).fill = PatternFill('solid', fgColor=SOFT)
        ref.cell(row=i, column=j).border = BORDER

# ============================================================ PETUNJUK
pet = wb.create_sheet('Petunjuk')
title(pet, 'TEMPLATE LAPORAN KEUANGAN SEKOLAH', 'TK Al-Multazam Islamic Montessori School — Tahun Ajaran 2027/2028', 6)
pet.column_dimensions['A'].width = 4
pet.column_dimensions['B'].width = 26
pet.column_dimensions['C'].width = 92

rows = [
    ('', ''),
    ('CARA PAKAI', ''),
    ('Langkah 1', 'Isi lembar “Daftar_Siswa” dengan data murid dan besaran SPP masing-masing.'),
    ('Langkah 2', 'Setiap ada pembayaran masuk, catat satu baris di lembar “Penerimaan”. Kolom Periode diisi format 2027-07.'),
    ('Langkah 3', 'Setiap ada pengeluaran, catat satu baris di lembar “Pengeluaran”.'),
    ('Langkah 4', 'Lembar “SPP_Tahunan” dipakai untuk memantau pembayaran per murid sepanjang tahun.'),
    ('Langkah 5', 'Lembar “Rekap_Bulanan” dan “Laporan_Bulanan” terisi otomatis. Jangan mengetik di sel berwarna abu-abu.'),
    ('Langkah 6', 'Lembar “Anggaran_vs_Realisasi” dibandingkan otomatis dengan realisasi.'),
    ('', ''),
    ('WARNA SEL', ''),
    ('Kuning muda', 'Sel yang harus diisi manual (input).'),
    ('Hijau muda', 'Sel yang berisi rumus otomatis. Jangan diubah.'),
    ('Merah muda', 'Peringatan otomatis: tunggakan atau realisasi melebihi anggaran.'),
    ('', ''),
    ('ATURAN PENTING', ''),
    ('1', 'Format Periode wajib 7 karakter: TAHUN-BULAN, contoh 2027-07, 2028-01.'),
    ('2', 'Jumlah uang diisi angka saja, tanpa titik dan tanpa “Rp”.'),
    ('3', 'Jangan menyisipkan baris di tengah tabel; tambahkan di baris kosong paling bawah.'),
    ('4', 'Simpan salinan berkas setiap akhir bulan dengan nama Laporan_Keuangan_2027-07.xlsx.'),
    ('5', 'Data contoh yang ada (bertanda CONTOH) silakan dihapus sebelum dipakai.'),
    ('', ''),
    ('ISI SHEET', ''),
    ('Daftar_Siswa', 'Identitas murid dan besaran SPP'),
    ('SPP_Tahunan', 'Matriks pembayaran SPP 12 bulan per murid'),
    ('Penerimaan', 'Buku kas masuk harian'),
    ('Pengeluaran', 'Buku kas keluar harian'),
    ('Kas_Harian', 'Arus kas dengan saldo berjalan'),
    ('Rekap_Bulanan', 'Ringkasan penerimaan, pengeluaran, dan saldo per bulan'),
    ('Laporan_Bulanan', 'Laporan siap cetak untuk satu bulan terpilih'),
    ('Anggaran_vs_Realisasi', 'Perbandingan anggaran dan realisasi per pos'),
    ('Tunggakan', 'Daftar tunggakan SPP per murid'),
]
r = 3
for a, b in rows:
    ca = pet.cell(row=r, column=2, value=a)
    cb = pet.cell(row=r, column=3, value=b)
    if a in ('CARA PAKAI', 'WARNA SEL', 'ATURAN PENTING', 'ISI SHEET'):
        ca.font = Font(bold=True, size=10, color=GREEN)
        ca.fill = PatternFill('solid', fgColor=SOFT)
        cb.fill = PatternFill('solid', fgColor=SOFT)
        for j in (2, 3):
            pet.cell(row=r, column=j).border = BORDER
    else:
        ca.font = Font(bold=True, size=9)
        cb.font = Font(size=9)
        cb.alignment = Alignment(wrap_text=True, vertical='top')
    r += 1

# ============================================================ DAFTAR SISWA
ds = wb.create_sheet('Daftar_Siswa')
title(ds, 'DAFTAR SISWA', 'Isi data murid. Kolom SPP dipakai untuk menghitung tagihan otomatis.', 9)
hdr(ds, 4, ['No', 'NIS', 'Nama Murid', 'Kelas', 'Program', 'SPP / Bulan', 'Status', 'Tanggal Masuk', 'Catatan'],
    [5, 12, 30, 10, 16, 14, 11, 14, 24])
siswa_sample = [
    (1, '2027001', 'Aisyah Nur Rahma', 'TK A', 'Kindergarten', 700000, 'Aktif', '2027-07-12', 'CONTOH — hapus'),
    (2, '2027002', 'Yusuf Abdillah', 'TK A', 'Kindergarten', 700000, 'Aktif', '2027-07-12', 'CONTOH — hapus'),
    (3, '2027003', 'Khadijah Salma', 'TK B', 'Kindergarten', 800000, 'Aktif', '2027-07-12', 'CONTOH — hapus'),
]
for i, row in enumerate(siswa_sample, 5):
    for j, v in enumerate(row, 1):
        c = ds.cell(row=i, column=j, value=v)
        c.font = Font(size=9)
        c.border = BORDER
        c.fill = PatternFill('solid', fgColor=INPUT)
        if j == 6: c.number_format = FMT
for i in range(8, 60):
    for j in range(1, 10):
        c = ds.cell(row=i, column=j)
        c.border = BORDER
        c.fill = PatternFill('solid', fgColor=INPUT)
        c.font = Font(size=9)
dv_status = DataValidation(type='list', formula1='"Aktif,Nonaktif,Lulus"', allow_blank=True)
ds.add_data_validation(dv_status)
dv_status.add('G5:G59')
dv_prog = DataValidation(type='list', formula1='"Kindergarten,Toddler,TPQ"', allow_blank=True)
ds.add_data_validation(dv_prog)
dv_prog.add('E5:E59')

# ============================================================ SPP TAHUNAN
spp = wb.create_sheet('SPP_Tahunan')
title(spp, 'MATRIKS PEMBAYARAN SPP 12 BULAN', 'Isi nominal yang dibayarkan pada bulan terkait. Kosongkan bila belum dibayar.', 17)
hdr(spp, 4, ['No', 'Nama Murid', 'Kelas', 'SPP/Bln'] + LABEL + ['Total Terbayar', 'Tagihan Setahun', 'Tunggakan'],
    [4, 26, 8, 12] + [11] * 12 + [14, 14, 13], height=34)
for i in range(5, 45):
    spp.cell(row=i, column=1, value=i - 4).font = Font(size=9)
    spp.cell(row=i, column=2, value=f'=IF(Daftar_Siswa!C{i}="","",Daftar_Siswa!C{i})').font = Font(size=9)
    spp.cell(row=i, column=3, value=f'=IF(Daftar_Siswa!D{i}="","",Daftar_Siswa!D{i})').font = Font(size=9)
    c = spp.cell(row=i, column=4, value=f'=IF(Daftar_Siswa!F{i}="","",Daftar_Siswa!F{i})')
    c.font = Font(size=9); c.number_format = FMT
    for j in range(5, 17):
        cc = spp.cell(row=i, column=j)
        cc.fill = PatternFill('solid', fgColor=INPUT); cc.number_format = FMT
    c = spp.cell(row=i, column=17, value=f'=SUM(E{i}:P{i})')
    c.font = Font(size=9, bold=True); c.number_format = FMT
    c.fill = PatternFill('solid', fgColor=SOFT)
    c = spp.cell(row=i, column=18, value=f'=IF(D{i}="",0,D{i}*12)')
    c.font = Font(size=9); c.number_format = FMT
    c.fill = PatternFill('solid', fgColor=SOFT)
    c = spp.cell(row=i, column=19, value=f'=IF(Q{i}="",0,Q{i})')
    c.value = f'=IF(R{i}=0,0,MAX(0,R{i}-Q{i}))'
    c.font = Font(size=9, bold=True); c.number_format = FMT
    c.fill = PatternFill('solid', fgColor=SOFT)
    for j in range(1, 20):
        spp.cell(row=i, column=j).border = BORDER
spp.freeze_panes = 'E5'
spp.conditional_formatting.add('S5:S44',
    CellIsRule(operator='greaterThan', formula=['0'], fill=PatternFill('solid', bgColor=WARN)))

# ============================================================ PENERIMAAN
pen = wb.create_sheet('Penerimaan')
title(pen, 'BUKU PENERIMAAN KAS', 'Catat setiap uang masuk. Satu baris untuk satu transaksi.', 9)
hdr(pen, 4, ['Tanggal', 'No. Kuitansi', 'Nama Siswa / Pihak', 'Jenis', 'Periode', 'Metode', 'Jumlah', 'Keterangan', ''],
    [12, 16, 28, 18, 11, 12, 14, 30, 3])
for i in range(5, 205):
    for j in range(1, 9):
        c = pen.cell(row=i, column=j)
        c.border = BORDER; c.font = Font(size=9)
        c.fill = PatternFill('solid', fgColor=INPUT)
    pen.cell(row=i, column=7).number_format = FMT
sample_pen = [
    ('2027-07-12', 'PDF/07/2027/0001', 'Aisyah Nur Rahma', 'Uang Pendaftaran', '2027-07', 'Transfer', 300000, 'CONTOH'),
    ('2027-07-12', 'SPP/07/2027/0001', 'Aisyah Nur Rahma', 'SPP', '2027-07', 'Transfer', 700000, 'CONTOH'),
    ('2027-07-15', 'SPP/07/2027/0002', 'Yusuf Abdillah', 'SPP', '2027-07', 'Tunai', 700000, 'CONTOH'),
]
for i, row in enumerate(sample_pen, 5):
    for j, v in enumerate(row, 1):
        pen.cell(row=i, column=j, value=v)
dv_jenis = DataValidation(type='list', formula1='=Referensi!$C$5:$C$16', allow_blank=True)
pen.add_data_validation(dv_jenis); dv_jenis.add('D5:D204')
dv_periode = DataValidation(type='list', formula1='=Referensi!$A$5:$A$16', allow_blank=True)
pen.add_data_validation(dv_periode); dv_periode.add('E5:E204')
pen.freeze_panes = 'A5'

# ============================================================ PENGELUARAN
pgl = wb.create_sheet('Pengeluaran')
title(pgl, 'BUKU PENGELUARAN KAS', 'Catat setiap uang keluar. Wajib memiliki bukti. Satu baris untuk satu transaksi.', 9)
hdr(pgl, 4, ['Tanggal', 'No. Bukti', 'Kategori', 'Uraian', 'Periode', 'Jumlah', 'Disetujui', 'Keterangan', ''],
    [12, 16, 20, 34, 11, 14, 16, 26, 3])
for i in range(5, 205):
    for j in range(1, 9):
        c = pgl.cell(row=i, column=j)
        c.border = BORDER; c.font = Font(size=9)
        c.fill = PatternFill('solid', fgColor=INPUT)
    pgl.cell(row=i, column=6).number_format = FMT
sample_pgl = [
    ('2027-07-01', 'B-001/07/2027', 'Honor SDM', 'Honor ustadzah Juli 2027', '2027-07', 12000000, 'Kepala Sekolah', 'CONTOH'),
    ('2027-07-05', 'B-002/07/2027', 'Bahan Habis Pakai', 'Snack dan perlengkapan kelas', '2027-07', 3000000, 'Kepala Sekolah', 'CONTOH'),
]
for i, row in enumerate(sample_pgl, 5):
    for j, v in enumerate(row, 1):
        pgl.cell(row=i, column=j, value=v)
dv_kat = DataValidation(type='list', formula1='=Referensi!$D$5:$D$20', allow_blank=True)
pgl.add_data_validation(dv_kat); dv_kat.add('C5:C204')
dv_periode2 = DataValidation(type='list', formula1='=Referensi!$A$5:$A$16', allow_blank=True)
pgl.add_data_validation(dv_periode2); dv_periode2.add('E5:E204')
pgl.freeze_panes = 'A5'

# ============================================================ KAS HARIAN
kas = wb.create_sheet('Kas_Harian')
title(kas, 'BUKU KAS HARIAN', 'Saldo terisi otomatis. Isi saldo awal pada sel C5.', 6)
kas.column_dimensions['A'].width = 4
kas.cell(row=4, column=2, value='Saldo Awal').font = Font(bold=True, size=10, color=GREEN)
c = kas.cell(row=4, column=3, value=0)
c.fill = PatternFill('solid', fgColor=INPUT); c.number_format = FMT; c.font = Font(size=10, bold=True)
c.border = BORDER
hdr(kas, 6, ['', 'Tanggal', 'Uraian', 'Masuk', 'Keluar', 'Saldo'], [4, 14, 48, 15, 15, 16], height=24)
for i in range(7, 207):
    kas.cell(row=i, column=1).border = BORDER
    kas.cell(row=i, column=2).fill = PatternFill('solid', fgColor=INPUT)
    kas.cell(row=i, column=3).fill = PatternFill('solid', fgColor=INPUT)
    kas.cell(row=i, column=4).fill = PatternFill('solid', fgColor=INPUT)
    kas.cell(row=i, column=5).fill = PatternFill('solid', fgColor=INPUT)
    kas.cell(row=i, column=4).number_format = FMT
    kas.cell(row=i, column=5).number_format = FMT
    if i == 7:
        f = f'=$C$4+D7-E7'
    else:
        f = f'=IF(AND(B{i}="",C{i}=""),"",F{i-1}+D{i}-E{i})'
    c = kas.cell(row=i, column=6, value=f)
    c.number_format = FMT; c.fill = PatternFill('solid', fgColor=SOFT)
    for j in range(1, 7):
        kas.cell(row=i, column=j).border = BORDER
        if kas.cell(row=i, column=j).font.size is None:
            kas.cell(row=i, column=j).font = Font(size=9)
kas.freeze_panes = 'B7'

# ============================================================ REKAP BULANAN
rek = wb.create_sheet('Rekap_Bulanan')
title(rek, 'REKAP BULANAN', 'Seluruh angka terisi otomatis dari lembar Penerimaan dan Pengeluaran.', 7)
hdr(rek, 4, ['Periode', 'Bulan', 'Penerimaan', 'Pengeluaran', 'Selisih', 'Saldo Kumulatif', 'Status'],
    [12, 14, 18, 18, 18, 18, 16])
for i, (p, l) in enumerate(zip(BULAN, LABEL), 5):
    rek.cell(row=i, column=1, value=p).font = Font(size=9)
    rek.cell(row=i, column=2, value=l).font = Font(size=9)
    c = rek.cell(row=i, column=3, value=f'=SUMIFS(Penerimaan!$G$5:$G$204,Penerimaan!$E$5:$E$204,$A{i})')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = rek.cell(row=i, column=4, value=f'=SUMIFS(Pengeluaran!$F$5:$F$204,Pengeluaran!$E$5:$E$204,$A{i})')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = rek.cell(row=i, column=5, value=f'=C{i}-D{i}')
    c.number_format = FMT; c.font = Font(size=9, bold=True); c.fill = PatternFill('solid', fgColor=SOFT)
    if i == 5:
        f = f'=$(C$4)'
        c2 = rek.cell(row=i, column=6, value=f'=E{i}')
    else:
        c2 = rek.cell(row=i, column=6, value=f'=F{i-1}+E{i}')
    c2.number_format = FMT; c2.font = Font(size=9, bold=True); c2.fill = PatternFill('solid', fgColor=SOFT)
    c = rek.cell(row=i, column=7, value=f'=IF(C{i}=0,"—",IF(E{i}>=0,"Surplus","Defisit"))')
    c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    for j in range(1, 8):
        rek.cell(row=i, column=j).border = BORDER

tot = 17
rek.cell(row=tot, column=1, value='TOTAL').font = Font(bold=True, size=10, color='FFFFFF')
rek.cell(row=tot, column=1).fill = PatternFill('solid', fgColor=GREEN)
rek.cell(row=tot, column=2, value='Setahun').font = Font(bold=True, size=10, color='FFFFFF')
rek.cell(row=tot, column=2).fill = PatternFill('solid', fgColor=GREEN)
for col in (3, 4, 5):
    L = get_column_letter(col)
    c = rek.cell(row=tot, column=col, value=f'=SUM({L}5:{L}16)')
    c.font = Font(bold=True, size=10, color='FFFFFF'); c.number_format = FMT
    c.fill = PatternFill('solid', fgColor=GREEN)
rek.cell(row=tot, column=6, value='').fill = PatternFill('solid', fgColor=GREEN)
rek.cell(row=tot, column=7, value='').fill = PatternFill('solid', fgColor=GREEN)
rek.conditional_formatting.add('E5:E16',
    CellIsRule(operator='lessThan', formula=['0'], fill=PatternFill('solid', bgColor=WARN)))

# ============================================================ LAPORAN BULANAN
lap = wb.create_sheet('Laporan_Bulanan')
title(lap, 'LAPORAN KEUANGAN BULANAN', 'Pilih periode pada sel kuning, seluruh laporan menyesuaikan otomatis.', 5)
lap.column_dimensions['A'].width = 4
lap.column_dimensions['B'].width = 30
lap.column_dimensions['C'].width = 20
lap.column_dimensions['D'].width = 18
lap.column_dimensions['E'].width = 22

lap.cell(row=4, column=2, value='Periode Laporan').font = Font(bold=True, size=10, color=GREEN)
c = lap.cell(row=4, column=3, value='2027-07')
c.fill = PatternFill('solid', fgColor=INPUT); c.font = Font(bold=True, size=11)
c.border = BORDER; c.alignment = Alignment(horizontal='center')
dv_lap = DataValidation(type='list', formula1='=Referensi!$A$5:$A$16', allow_blank=False)
lap.add_data_validation(dv_lap); dv_lap.add('C4')

lap.cell(row=6, column=2, value='RINGKASAN').font = Font(bold=True, size=10, color='FFFFFF')
lap.cell(row=6, column=2).fill = PatternFill('solid', fgColor=GREEN)
for j in (3, 4):
    lap.cell(row=6, column=j).fill = PatternFill('solid', fgColor=GREEN)
lap.cell(row=6, column=3, value='Jumlah').font = Font(bold=True, size=9, color='FFFFFF')
lap.cell(row=6, column=3).alignment = Alignment(horizontal='center')

sum_rows = [
    ('Total Penerimaan', f'=SUMIFS(Penerimaan!$G$5:$G$204,Penerimaan!$E$5:$E$204,$C$4)'),
    ('Total Pengeluaran', f'=SUMIFS(Pengeluaran!$F$5:$F$204,Pengeluaran!$E$5:$E$204,$C$4)'),
    ('Selisih (Surplus/Defisit)', '=C7-C8'),
]
r = 7
for label, f in sum_rows:
    lap.cell(row=r, column=2, value=label).font = Font(size=9.5, bold=(r == 9))
    c = lap.cell(row=r, column=3, value=f)
    c.number_format = FMT; c.font = Font(size=9.5, bold=(r == 9))
    c.fill = PatternFill('solid', fgColor=SOFT)
    for j in (2, 3):
        lap.cell(row=r, column=j).border = BORDER
    r += 1

r = 11
lap.cell(row=r, column=2, value='PENERIMAAN PER JENIS').font = Font(bold=True, size=9.5, color=GREEN)
r += 1
lap.cell(row=r, column=2, value='Jenis').font = Font(bold=True, size=9)
lap.cell(row=r, column=3, value='Jumlah').font = Font(bold=True, size=9)
lap.cell(row=r, column=3).alignment = Alignment(horizontal='center')
for j in (2, 3):
    lap.cell(row=r, column=j).fill = PatternFill('solid', fgColor=SOFT)
    lap.cell(row=r, column=j).border = BORDER
for i, jn in enumerate(JENIS):
    rr = r + 1 + i
    lap.cell(row=rr, column=2, value=jn).font = Font(size=9)
    c = lap.cell(row=rr, column=3,
                 value=f'=SUMIFS(Penerimaan!$G$5:$G$204,Penerimaan!$D$5:$D$204,$B{rr},Penerimaan!$E$5:$E$204,$C$4)')
    c.number_format = FMT; c.font = Font(size=9)
    for j in (2, 3):
        lap.cell(row=rr, column=j).border = BORDER

r2 = r + len(JENIS) + 2
lap.cell(row=r2, column=2, value='PENGELUARAN PER KATEGORI').font = Font(bold=True, size=9.5, color=GREEN)
r2 += 1
lap.cell(row=r2, column=2, value='Kategori').font = Font(bold=True, size=9)
lap.cell(row=r2, column=3, value='Jumlah').font = Font(bold=True, size=9)
lap.cell(row=r2, column=3).alignment = Alignment(horizontal='center')
for j in (2, 3):
    lap.cell(row=r2, column=j).fill = PatternFill('solid', fgColor=SOFT)
    lap.cell(row=r2, column=j).border = BORDER
for i, kt in enumerate(KATEGORI):
    rr = r2 + 1 + i
    lap.cell(row=rr, column=2, value=kt).font = Font(size=9)
    c = lap.cell(row=rr, column=3,
                 value=f'=SUMIFS(Pengeluaran!$F$5:$F$204,Pengeluaran!$C$5:$C$204,$B{rr},Pengeluaran!$E$5:$E$204,$C$4)')
    c.number_format = FMT; c.font = Font(size=9)
    for j in (2, 3):
        lap.cell(row=rr, column=j).border = BORDER

# ============================================================ ANGGARAN VS REALISASI
ang = wb.create_sheet('Anggaran_vs_Realisasi')
title(ang, 'ANGGARAN VS REALISASI', 'Isi kolom Anggaran. Realisasi dihitung otomatis dari lembar Pengeluaran sepanjang tahun.', 6)
hdr(ang, 4, ['Kategori', 'Anggaran Setahun', 'Realisasi', 'Selisih', 'Terpakai (%)', 'Status'],
    [26, 18, 18, 18, 14, 18])
ANGGARAN = [
    ('Honor SDM', 168000000), ('Sewa Gedung', 60000000), ('Listrik & Air', 18000000),
    ('Internet & Telepon', 6000000), ('Bahan Habis Pakai', 36000000), ('Pengadaan Aset', 25000000),
    ('Kegiatan & Fieldtrip', 18000000), ('Marketing', 12000000), ('Perawatan', 6000000),
    ('Transportasi', 6000000), ('Konsumsi', 6000000), ('Lain-lain', 5000000),
]
for i, (kt, val) in enumerate(ANGGARAN, 5):
    ang.cell(row=i, column=1, value=kt).font = Font(size=9)
    c = ang.cell(row=i, column=2, value=val)
    c.fill = PatternFill('solid', fgColor=INPUT); c.number_format = FMT; c.font = Font(size=9)
    c = ang.cell(row=i, column=3,
                 value=f'=SUMIFS(Pengeluaran!$F$5:$F$204,Pengeluaran!$C$5:$C$204,$A{i})')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = ang.cell(row=i, column=4, value=f'=B{i}-C{i}')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = ang.cell(row=i, column=5, value=f'=IF(B{i}=0,0,C{i}/B{i})')
    c.number_format = '0%'; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = ang.cell(row=i, column=6, value=f'=IF(E{i}>1,"Melebihi anggaran",IF(E{i}>0.8,"Mendekati batas","Aman"))')
    c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    for j in range(1, 7):
        ang.cell(row=i, column=j).border = BORDER
tr = 5 + len(ANGGARAN)
ang.cell(row=tr, column=1, value='TOTAL').font = Font(bold=True, size=10, color='FFFFFF')
ang.cell(row=tr, column=1).fill = PatternFill('solid', fgColor=GREEN)
for col in (2, 3, 4):
    L = get_column_letter(col)
    c = ang.cell(row=tr, column=col, value=f'=SUM({L}5:{L}{tr-1})')
    c.font = Font(bold=True, size=10, color='FFFFFF'); c.number_format = FMT
    c.fill = PatternFill('solid', fgColor=GREEN)
c = ang.cell(row=tr, column=5, value=f'=IF(B{tr}=0,0,C{tr}/B{tr})')
c.font = Font(bold=True, size=10, color='FFFFFF'); c.number_format = '0%'
c.fill = PatternFill('solid', fgColor=GREEN)
ang.cell(row=tr, column=6).fill = PatternFill('solid', fgColor=GREEN)
ang.conditional_formatting.add(f'E5:E{tr-1}',
    CellIsRule(operator='greaterThan', formula=['1'], fill=PatternFill('solid', bgColor=WARN)))

# ============================================================ TUNGGAKAN
tun = wb.create_sheet('Tunggakan')
title(tun, 'DAFTAR TUNGGAKAN SPP', 'Terisi otomatis dari matriks SPP. Hanya murid aktif yang ditampilkan.', 6)
hdr(tun, 4, ['Nama Murid', 'Kelas', 'Tagihan Setahun', 'Terbayar', 'Tunggakan', 'Status'],
    [30, 10, 18, 18, 18, 20])
for i in range(5, 45):
    tun.cell(row=i, column=1, value=f'=IF(SPP_Tahunan!B{i}="","",SPP_Tahunan!B{i})').font = Font(size=9)
    tun.cell(row=i, column=2, value=f'=IF(SPP_Tahunan!C{i}="","",SPP_Tahunan!C{i})').font = Font(size=9)
    c = tun.cell(row=i, column=3, value=f'=SPP_Tahunan!R{i}')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = tun.cell(row=i, column=4, value=f'=SPP_Tahunan!Q{i}')
    c.number_format = FMT; c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    c = tun.cell(row=i, column=5, value=f'=SPP_Tahunan!S{i}')
    c.number_format = FMT; c.font = Font(size=9, bold=True); c.fill = PatternFill('solid', fgColor=SOFT)
    c = tun.cell(row=i, column=6, value=f'=IF(C{i}=0,"—",IF(E{i}=0,"Lunas","Ada tunggakan"))')
    c.font = Font(size=9); c.fill = PatternFill('solid', fgColor=SOFT)
    for j in range(1, 7):
        tun.cell(row=i, column=j).border = BORDER
tun.conditional_formatting.add('E5:E44',
    CellIsRule(operator='greaterThan', formula=['0'], fill=PatternFill('solid', bgColor=WARN)))

# order sheets
order = ['Petunjuk', 'Daftar_Siswa', 'SPP_Tahunan', 'Penerimaan', 'Pengeluaran',
         'Kas_Harian', 'Rekap_Bulanan', 'Laporan_Bulanan', 'Anggaran_vs_Realisasi', 'Tunggakan', 'Referensi']
wb._sheets = [wb[n] for n in order]
wb.active = 0

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False

wb.save('/home/user/Kurikulum/Template_Laporan_Keuangan_Sekolah.xlsx')
print('saved keuangan')
