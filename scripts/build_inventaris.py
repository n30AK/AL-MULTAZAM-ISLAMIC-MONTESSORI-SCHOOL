#!/usr/bin/env python3
"""Inventaris Aparatus Montessori, Media, dan Sarpras + Rekap Anggaran"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

GREEN = '0F4D3A'; LIGHT = 'F4F8F6'; GOLD = 'C9A227'; WARN = 'FDF1D8'
THIN = Side(style='thin', color='C8D2CC')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

# area, item, qty, harga satuan, catatan
APARATUS = [
    ('Practical Life', 'Transferring set — sendok, penjepit, pipet, spons', 4, 85000, 'Satu set per 3–4 anak'),
    ('Practical Life', 'Pouring set — pitcher, gelas, jug-to-jug', 4, 120000, 'Bahan kaca/keramik kecil sesuai Montessori'),
    ('Practical Life', 'Dressing frame — kancing, resleting, tali, karet, gesper', 5, 95000, 'Lima jenis berbeda'),
    ('Practical Life', 'Folding set — kain berbagai ukuran', 2, 65000, ''),
    ('Practical Life', 'Sweeping & mopping set anak (ukuran mini)', 2, 110000, ''),
    ('Practical Life', 'Washing & polishing set — sepatu, cermin, meja', 2, 135000, ''),
    ('Practical Life', 'Apron dan celemek anak', 20, 35000, 'Satu per anak'),
    ('Practical Life', 'Tray, mangkuk, dan wadah sortir (paket)', 6, 75000, ''),
    ('Sensorial', 'Knob cylinder block (4 varian)', 4, 320000, 'Satu set per varian'),
    ('Sensorial', 'Pink tower', 1, 480000, ''),
    ('Sensorial', 'Brown stair', 1, 420000, ''),
    ('Sensorial', 'Red rods', 1, 380000, ''),
    ('Sensorial', 'Color box 1–3', 3, 210000, ''),
    ('Sensorial', 'Geometric cabinet & cards', 1, 650000, ''),
    ('Sensorial', 'Geometric solids', 1, 350000, ''),
    ('Sensorial', 'Sound boxes, fabric box, thermic & baric tablets', 4, 190000, ''),
    ('Sensorial', 'Mystery bag', 1, 85000, ''),
    ('Language', 'Sandpaper letters (huruf kecil & kapital)', 2, 340000, ''),
    ('Language', 'Movable alphabet kayu', 2, 300000, ''),
    ('Language', 'Object & picture cards (paket tema)', 6, 95000, ''),
    ('Language', 'Metal insets & tracing tray', 2, 250000, ''),
    ('Language', 'Miniatur hewan, buah, kendaraan', 3, 220000, ''),
    ('Math', 'Number rods & sandpaper numbers', 1, 390000, ''),
    ('Math', 'Spindle box & cards and counters', 2, 210000, ''),
    ('Math', 'Golden beads lengkap', 1, 890000, 'Item termahal, perlu perawatan'),
    ('Math', 'Teen board & ten board', 2, 280000, ''),
    ('Math', 'Stamp game', 2, 240000, ''),
    ('Culture', 'Globe dunia & globe land-water', 2, 420000, ''),
    ('Culture', 'Peta kontinen (paket 7 benua)', 1, 780000, ''),
    ('Culture', 'Bendera negara (paket)', 1, 180000, ''),
    ('Culture', 'Land & water form tray', 1, 290000, ''),
    ('Culture', 'Siklus hidup hewan & tumbuhan (paket)', 3, 160000, ''),
    ('Culture', 'Time line & jam model', 2, 210000, ''),
    ('Culture', 'Model tata surya', 1, 320000, ''),
    ('Culture', 'Puzzle peta Indonesia', 2, 95000, ''),
    ('Tahsin & Tahfidz', 'Mushaf kecil (30 juz)', 20, 45000, ''),
    ('Tahsin & Tahfidz', 'Buku Tilawati jilid 1–6 (set pengajar)', 3, 180000, ''),
    ('Tahsin & Tahfidz', 'Kartu hijaiyah & kartu murojaah', 4, 65000, ''),
    ('Tahsin & Tahfidz', 'Papan murojaah & spidol', 2, 120000, ''),
    ('Tahsin & Tahfidz', 'Speaker & audio murottal Juz 30', 2, 375000, ''),
]

MEDIA = [
    ('Buku', 'Buku cerita 25 Nabi bergambar (set)', 2, 650000, ''),
    ('Buku', 'Buku adab & doa harian bergambar', 20, 55000, ''),
    ('Buku', 'Ensiklopedia hewan & tumbuhan bergambar', 2, 320000, ''),
    ('Buku', 'Kamus bergambar tiga bahasa', 10, 95000, ''),
    ('Buku', 'Buku panduan Montessori lima area', 2, 280000, 'Untuk pelatihan ustadzah'),
    ('Buku', 'Buku panduan Tilawati & metode pengajaran', 2, 150000, ''),
    ('Media', 'Kartu huruf, kartu angka, kartu tema (set lengkap)', 1, 450000, ''),
    ('Media', 'Papan tulis magnetik + perlengkapan', 2, 425000, ''),
    ('Media', 'Proyektor mini & layar', 1, 1850000, ''),
    ('Media', 'Pemutar audio & mikrofon kelas', 2, 450000, ''),
    ('Media', 'Kotak penyimpanan aktivitas berlabel', 20, 45000, ''),
]

SARPRAS = [
    ('Furnitur', 'Rak aparatus terbuka rendah (per area)', 10, 650000, 'Tinggi menyesuaikan jangkauan anak'),
    ('Furnitur', 'Meja & kursi anak (set)', 16, 385000, ''),
    ('Furnitur', 'Meja & kursi ustadzah', 3, 750000, ''),
    ('Furnitur', 'Karpet area duduk & matras lipat', 4, 450000, ''),
    ('Furnitur', 'Cermin besar setinggi anak', 2, 320000, 'Area praktik merawat diri'),
    ('Furnitur', 'Lemari penyimpanan & arsip', 3, 950000, ''),
    ('Furnitur', 'Rak sepatu & tempat sampah terpilah', 4, 180000, ''),
    ('Elektronik', 'AC ruang kelas (1 PK)', 3, 3200000, ''),
    ('Elektronik', 'CCTV 6 titik + monitor', 1, 4500000, 'Termasuk pemasangan'),
    ('Elektronik', 'Printer, scanner, dan ATK kantor', 1, 2200000, ''),
    ('Elektronik', 'Internet & router', 1, 900000, 'Biaya bulanan terpisah'),
    ('Elektronik', 'Dispenser & perlengkapan dapur snack', 1, 1500000, ''),
    ('Keselamatan', 'Kotak P3K lengkap & APAR', 2, 650000, ''),
    ('Keselamatan', 'Pagar pengaman tangga & sudut meja', 1, 850000, ''),
    ('Kebersihan', 'Perlengkapan kebersihan kelas', 2, 450000, ''),
]

wb = Workbook(); wb.remove(wb.active)


def build_sheet(title, subtitle, rows, cat_col='Area'):
    ws = wb.create_sheet(title)
    ws.merge_cells('A1:F1')
    c = ws['A1']; c.value = subtitle
    c.font = Font(bold=True, size=13, color=GREEN); c.alignment = Alignment(horizontal='center')
    ws.row_dimensions[1].height = 26

    heads = [cat_col, 'Item', 'Qty', 'Harga Satuan (Rp)', 'Subtotal (Rp)', 'Catatan']
    for i, h in enumerate(heads, 1):
        cell = ws.cell(row=3, column=i, value=h)
        cell.font = Font(bold=True, size=9.5, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor=GREEN)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[3].height = 30

    prev_area = None
    start = 4
    for r, row in enumerate(rows, 4):
        area, item, qty, harga, note = row
        vals = [area, item, qty, harga, f'=C{r}*D{r}', note]
        for i, val in enumerate(vals, 1):
            cell = ws.cell(row=r, column=i, value=val)
            cell.font = Font(size=9, bold=(i == 2))
            cell.border = BORDER
            cell.alignment = Alignment(vertical='center', wrap_text=True,
                                       horizontal='center' if i == 3 else ('right' if i in (4, 5) else 'left'))
            cell.number_format = '#,##0'
            if (r - 3) % 2 == 0:
                cell.fill = PatternFill('solid', fgColor=LIGHT)
        ws.row_dimensions[r].height = 26

    total_row = 4 + len(rows)
    ws.cell(row=total_row, column=1, value='TOTAL').font = Font(bold=True, size=10, color=GREEN)
    ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=4)
    tc = ws.cell(row=total_row, column=5, value=f'=SUM(E4:E{total_row-1})')
    tc.font = Font(bold=True, size=10, color=GREEN)
    tc.number_format = '#,##0'
    tc.fill = PatternFill('solid', fgColor='E8F2ED')
    for i in range(1, 7):
        ws.cell(row=total_row, column=i).border = BORDER

    for i, w in enumerate([18, 62, 8, 18, 18, 42], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'A4'
    return total_row


t1 = build_sheet('Aparatus Montessori', 'APARATUS MONTESSORI LIMA AREA — 2 KELAS', APARATUS)
t2 = build_sheet('Media & Buku', 'MEDIA PEMBELAJARAN DAN BUKU SUMBER', MEDIA, 'Kategori')
t3 = build_sheet('Furnitur & Sarpras', 'FURNITUR, ELEKTRONIK, DAN SARANA PENDUKUNG', SARPRAS, 'Kategori')

# ---------------- Rekap
ws = wb.create_sheet('Rekap Anggaran', 0)
ws.merge_cells('A1:D1')
c = ws['A1']; c.value = 'REKAP ANGGARAN PENGADAAN AWAL'
c.font = Font(bold=True, size=14, color=GREEN); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[1].height = 28
ws.merge_cells('A2:D2')
c = ws['A2']; c.value = 'TK Al-Multazam Islamic Montessori School — Tahun Ajaran 2027/2028'
c.font = Font(size=9, italic=True, color='5F7168'); c.alignment = Alignment(horizontal='center')
ws.row_dimensions[2].height = 18

for i, h in enumerate(['Kelompok Pengadaan', 'Jumlah Item', 'Estimasi Biaya (Rp)', 'Keterangan'], 1):
    cell = ws.cell(row=4, column=i, value=h)
    cell.font = Font(bold=True, size=9.5, color='FFFFFF')
    cell.fill = PatternFill('solid', fgColor=GREEN)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = BORDER
ws.row_dimensions[4].height = 30

rekap = [
    ('Aparatus Montessori lima area', 1, t1 - 4,
     f"='Aparatus Montessori'!E{t1}", 'Aset inti pembelajaran; sebagian dapat dibuat sendiri'),
    ('Media pembelajaran & buku', 2, t2 - 4, f"='Media & Buku'!E{t2}", 'Bertahap sesuai tema semester'),
    ('Furnitur, elektronik & sarpras', 3, t3 - 4, f"='Furnitur & Sarpras'!E{t3}", 'Sebagian dapat memanfaatkan aset yayasan'),
]
r = 5
for name, _, count, formula, note in rekap:
    ws.cell(row=r, column=1, value=name).font = Font(size=9.5, bold=True)
    ws.cell(row=r, column=2, value=count).font = Font(size=9.5)
    ws.cell(row=r, column=2).alignment = Alignment(horizontal='center')
    c = ws.cell(row=r, column=3, value=formula)
    c.font = Font(size=9.5); c.number_format = '#,##0'; c.alignment = Alignment(horizontal='right')
    ws.cell(row=r, column=4, value=note).font = Font(size=8.5, italic=True)
    for i in range(1, 5):
        ws.cell(row=r, column=i).border = BORDER
        ws.cell(row=r, column=i).alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[r].height = 32
    r += 1

ws.cell(row=r, column=1, value='TOTAL KESELURUHAN').font = Font(bold=True, size=11, color='FFFFFF')
ws.cell(row=r, column=1).fill = PatternFill('solid', fgColor=GREEN)
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
ws.cell(row=r, column=1).alignment = Alignment(horizontal='center', vertical='center')
tc = ws.cell(row=r, column=3, value=f'=SUM(C5:C{r-1})')
tc.font = Font(bold=True, size=11, color='FFFFFF')
tc.fill = PatternFill('solid', fgColor=GREEN)
tc.number_format = '#,##0'
tc.alignment = Alignment(horizontal='right', vertical='center')
ws.cell(row=r, column=4).value = 'Diluar biaya sewa/renovasi gedung dan honor SDM'
ws.cell(row=r, column=4).font = Font(size=8.5, italic=True, color='FFFFFF')
ws.cell(row=r, column=4).fill = PatternFill('solid', fgColor=GREEN)
ws.row_dimensions[r].height = 30

note_row = r + 2
ws.cell(row=note_row, column=1, value='CATATAN PENGADAAN').font = Font(bold=True, size=10, color=GREEN)
notes = [
    'Harga merupakan estimasi pasar 2026 dan perlu diperbarui saat pengadaan dilakukan.',
    'Aparatus Montessori dapat diproduksi lokal oleh pengrajin kayu untuk menekan biaya hingga 40%.',
    'Prioritaskan pengadaan area Practical Life dan Sensorial pada tahap pertama, karena paling banyak digunakan.',
    'Golden beads dan geometric cabinet sebaiknya dibeli jadi karena presisi ukuran menentukan hasil belajar.',
    'Buku Tilawati dan panduan pengajaran wajib tersedia sebelum tahun ajaran dimulai untuk pelatihan ustadzah.',
    'Sebagian furnitur dan elektronik dapat menggunakan aset Yayasan Al-Multazam yang sudah ada.',
]
for i, n in enumerate(notes, note_row + 1):
    c = ws.cell(row=i, column=1, value='•  ' + n)
    c.font = Font(size=9)
    c.alignment = Alignment(wrap_text=True)
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=4)

for i, w in enumerate([38, 16, 24, 52], 1):
    ws.column_dimensions[get_column_letter(i)].width = w

wb.save('/home/user/Kurikulum/Inventaris_Aparatus_dan_Anggaran.xlsx')
print('saved inventaris')
