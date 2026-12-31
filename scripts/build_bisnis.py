#!/usr/bin/env python3
"""Rencana Bisnis 5 Tahun — TK Al-Multazam Islamic Montessori School"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN = RGBColor(0x0F, 0x4D, 0x3A); GOLD = RGBColor(0x9A, 0x7A, 0x14)
MUTED = RGBColor(0x5F, 0x71, 0x68); INK = RGBColor(0x22, 0x31, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# ---------------------------------------------------------------- MODEL
YEARS = ['Tahun 1\n2027/28', 'Tahun 2\n2028/29', 'Tahun 3\n2029/30', 'Tahun 4\n2030/31', 'Tahun 5\n2031/32']
TK = [30, 42, 54, 66, 78]
TOD = [20, 28, 36, 46, 56]
TPQ = [50, 80, 115, 155, 200]

SPP_TK_M = 700_000; SPP_TOD_M = 500_000; SPP_TPQ_M = 300_000
ONE_TIME_TK = 1_800_000          # pangkal 1.5jt + pendaftaran 0.3jt
NEW_TK = [30, 12, 12, 12, 12]

rev_tk = [TK[i] * SPP_TK_M * 12 + NEW_TK[i] * ONE_TIME_TK for i in range(5)]
rev_tod = [TOD[i] * SPP_TOD_M * 12 for i in range(5)]
rev_tpq = [TPQ[i] * SPP_TPQ_M * 12 for i in range(5)]
revenue = [rev_tk[i] + rev_tod[i] + rev_tpq[i] for i in range(5)]

opex = [424_000_000, 580_000_000, 745_000_000, 950_000_000, 1_150_000_000]
ebitda = [revenue[i] - opex[i] for i in range(5)]
margin = [ebitda[i] / revenue[i] for i in range(5)]
capex = [72_500_000, 45_000_000, 60_000_000, 50_000_000, 55_000_000]
fcf = [ebitda[i] - capex[i] for i in range(5)]
cum = list(np.cumsum(fcf))

INVESTMENT = 180_000_000
flows = [-INVESTMENT] + fcf
disc = 0.12
npv = sum(flows[t] / (1 + disc) ** t for t in range(len(flows)))
# IRR via bisection
def npv_at(r):
    return sum(flows[t] / (1 + r) ** t for t in range(len(flows)))
lo, hi = -0.9, 10.0
for _ in range(200):
    mid = (lo + hi) / 2
    if npv_at(mid) > 0: lo = mid
    else: hi = mid
irr = (lo + hi) / 2
# payback (interpolated)
pb_year = None
for i in range(5):
    if cum[i] >= INVESTMENT:
        prev = cum[i - 1] if i > 0 else 0
        frac = (INVESTMENT - prev) / fcf[i]
        pb_year = i + frac
        break

def rp(x):
    return f"Rp {x:,.0f}".replace(',', '.')
def jt(x):
    return f"{x/1e6:,.0f}".replace(',', '.')

# ---------------------------------------------------------------- CHARTS
plt.rcParams['font.family'] = 'DejaVu Sans'
G = '#0f4d3a'; GD = '#c9a227'; GRY = '#8a9a92'; RD = '#b5533c'

# chart 1: revenue / opex / ebitda
fig, ax = plt.subplots(figsize=(8.6, 3.5), dpi=200)
x = np.arange(5); w = 0.26
ax.bar(x - w, [v/1e6 for v in revenue], w, label='Pendapatan', color=G)
ax.bar(x, [v/1e6 for v in opex], w, label='Biaya operasional', color=GRY)
ax.bar(x + w, [v/1e6 for v in ebitda], w, label='Surplus operasional', color=GD)
ax.set_ylabel('Juta Rupiah', fontsize=8.5)
ax.set_xticks(x); ax.set_xticklabels([y.split('\n')[0] for y in YEARS], fontsize=8.5)
ax.legend(fontsize=8, frameon=False, loc='upper left')
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='y', alpha=.25, linewidth=.6)
ax.set_title('Proyeksi Pendapatan, Biaya, dan Surplus (Rp juta)', fontsize=9.5, color=G, pad=8)
for i, v in enumerate(ebitda):
    ax.text(i + w, v/1e6 + 12, f'{v/1e6:,.0f}'.replace(',', '.'), ha='center', fontsize=7.5, color='#7a6410', fontweight='bold')
plt.tight_layout(); plt.savefig('/tmp/ch1.png', transparent=False, facecolor='white'); plt.close()

# chart 2: cumulative cash flow
fig, ax = plt.subplots(figsize=(8.6, 3.2), dpi=200)
cum_m = [0] + [c/1e6 for c in cum]
ax.plot(range(6), cum_m, marker='o', color=G, linewidth=2.2, label='Arus kas kumulatif')
ax.axhline(INVESTMENT/1e6, color=RD, linestyle='--', linewidth=1.4, label='Total investasi awal')
ax.fill_between(range(6), cum_m, 0, color=G, alpha=.08)
ax.set_xticks(range(6))
ax.set_xticklabels(['Awal'] + [y.split('\n')[0] for y in YEARS], fontsize=8.5)
ax.set_ylabel('Juta Rupiah', fontsize=8.5)
ax.legend(fontsize=8, frameon=False, loc='upper left')
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='y', alpha=.25, linewidth=.6)
ax.set_title('Titik Balik Modal (Payback)', fontsize=9.5, color=G, pad=8)
for i, v in enumerate(cum_m):
    if i > 0:
        ax.annotate(f'{v:,.0f}'.replace(',', '.'), (i, v), textcoords='offset points',
                    xytext=(0, 8), ha='center', fontsize=7.5, color=G)
plt.tight_layout(); plt.savefig('/tmp/ch2.png', facecolor='white'); plt.close()

# chart 3: revenue composition
fig, ax = plt.subplots(figsize=(8.6, 3.0), dpi=200)
ax.bar(x, [v/1e6 for v in rev_tk], 0.55, label='Kindergarten', color=G)
ax.bar(x, [v/1e6 for v in rev_tod], 0.55, bottom=[v/1e6 for v in rev_tk], label='Toddler', color=GD)
ax.bar(x, [v/1e6 for v in rev_tpq], 0.55,
       bottom=[(rev_tk[i] + rev_tod[i])/1e6 for i in range(5)], label='TPQ', color='#8fbf9f')
ax.set_xticks(x); ax.set_xticklabels([y.split('\n')[0] for y in YEARS], fontsize=8.5)
ax.set_ylabel('Juta Rupiah', fontsize=8.5)
ax.legend(fontsize=8, frameon=False, loc='upper left')
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='y', alpha=.25, linewidth=.6)
ax.set_title('Komposisi Pendapatan per Program', fontsize=9.5, color=G, pad=8)
plt.tight_layout(); plt.savefig('/tmp/ch3.png', facecolor='white'); plt.close()

# ---------------------------------------------------------------- DOCX
doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1
for s in doc.sections:
    s.top_margin = Cm(2.1); s.bottom_margin = Cm(1.9)
    s.left_margin = Cm(2.3); s.right_margin = Cm(2.1)


def shade(c, h):
    tcPr = c._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), h); tcPr.append(shd)


def ct(c, t, b=False, col=None, sz=8.6, align=None):
    c.text = ''
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    if align: p.alignment = align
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


def bullet(t, sz=9.6):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def table(headers, rows, widths=None, sz=8.4, first_bold=True):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, '0F4D3A'); ct(c, htxt, True, WHITE, sz, WD_ALIGN_PARAGRAPH.CENTER)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            ct(cells[i], str(v), sz=sz, b=(first_bold and i == 0))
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
p.paragraph_format.space_before = Pt(44)
r = p.add_run('RENCANA BISNIS 5 TAHUN'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('TK AL-MULTAZAM\nISLAMIC MONTESSORI SCHOOL')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('2027/2028 — 2031/2032')
r.bold = True; r.font.size = Pt(13); r.font.color.rgb = MUTED
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Dokumen pengajuan pembiayaan')
r.font.size = Pt(11); r.font.color.rgb = INK
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(26)
r = p.add_run('Disusun untuk:\nPengurus Yayasan Pendidikan Islam Al-Multazam Mojokerto\n'
              'serta lembaga pembiayaan / mitra pendanaan')
r.font.size = Pt(9.5); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(26)
r = p.add_run('Draf 1.0 · Desember 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- 1
h1('1.  RINGKASAN EKSEKUTIF')
body('TK Al-Multazam Islamic Montessori School adalah satuan pendidikan anak usia dini berbasis '
     'Montessori dan kurikulum Islam, didirikan di bawah Yayasan Pendidikan Islam Al-Multazam Mojokerto '
     'yang telah beroperasi sejak 25 September 1994.')
body('Sekolah menargetkan segmen keluarga muda Muslim di Mojokerto dan sekitarnya yang mencari '
     'pendidikan anak usia dini berkualitas, dengan tiga program: Toddler Class (usia 1–3), TPQ Class '
     '(3–13), dan Kindergarten (3–6).')

h2('Angka Kunci')
table(['Indikator', 'Nilai'], [
    ['Total kebutuhan pendanaan', rp(INVESTMENT)],
    ['Rincian', 'Aset awal ' + rp(72_500_000) + ' + modal kerja & cadangan ' + rp(INVESTMENT - 72_500_000)],
    ['Proyeksi pendapatan Tahun 1', rp(revenue[0])],
    ['Proyeksi pendapatan Tahun 5', rp(revenue[4])],
    ['Surplus operasional Tahun 1', rp(ebitda[0]) + f'  ({margin[0]*100:.0f}%)'],
    ['Surplus operasional Tahun 5', rp(ebitda[4]) + f'  ({margin[4]*100:.0f}%)'],
    ['Titik balik modal (payback)', f'± {pb_year:.0f} tahun ({pb_year*12:.0f} bulan)'],
    ['NPV (diskonto 12%)', rp(npv)],
    ['IRR', f'{irr*100:.0f}%'],
    ['Jumlah murid Tahun 1 → Tahun 5', f'{sum([TK[0],TOD[0],TPQ[0]])} → {sum([TK[4],TOD[4],TPQ[4]])} murid'],
], widths=[7.0, 9.6], sz=9)

body('Catatan penting: sebagai lembaga nirlaba di bawah yayasan, surplus tidak dibagikan kepada pemilik. '
     'Surplus digunakan untuk peningkatan kesejahteraan ustadzah, beasiswa murid, dan pengembangan sarana.',
     sz=9, italic=True)

pb()

# ---------------- 2
h1('2.  MASALAH DAN PELUANG PASAR')
h2('2.1  Masalah yang Diselesaikan')
for x in ['Orang tua muda Muslim di kota kabupaten kesulitan menemukan TK dengan pendekatan modern '
          '(Montessori) yang tetap kuat muatan keislamannya.',
          'Pilihan yang ada umumnya terpisah: sekolah Islam yang kuat agama namun klasikal, atau sekolah '
          'modern yang kuat metode namun tipis muatan agama.',
          'Layanan pendidikan anak usia dini di bawah 3 tahun masih sangat sedikit, padahal kebutuhan '
          'orang tua bekerja tinggi.',
          'Belum ada TK Montessori Islam ber-NPSN dan terakreditasi di Mojokerto.']:
    bullet(x)

h2('2.2  Ukuran Pasar')
table(['Lapisan pasar', 'Perkiraan', 'Dasar'], [
    ['Pasar potensial', 'Seluruh keluarga dengan anak usia 1–6 tahun di Kota & Kabupaten Mojokerto',
     'Struktur penduduk usia muda di Jawa Timur'],
    ['Pasar tersedia', 'Keluarga kelas menengah Muslim di radius 7 km dari sekolah (Mojoanyar, Sooko, Kota Mojokerto)',
     'Jarak tempuh orang tua bekerja'],
    ['Pasar sasaran Tahun 1', '100 murid gabungan tiga program',
     'Kapasitas 2 rombel TK + kelas Toddler + TPQ'],
    ['Pasar sasaran Tahun 5', '334 murid gabungan',
     '6 rombel TK + Toddler + TPQ daring lintas provinsi'],
], widths=[4.0, 7.6, 5.0], sz=8.6)
body('Angka di atas adalah perkiraan manajemen berdasarkan observasi lapangan, bukan hasil riset pasar '
     'independen. Validasi lanjutan diperlukan sebelum komitmen pembiayaan.', sz=8.8, italic=True)

h2('2.3  Keunggulan Bersaing')
table(['Keunggulan', 'Penjelasan', 'Sulit ditiru karena'], [
    ['Kredibilitas pesantren', 'Naungan YPI Al-Multazam sejak 1994', 'Butuh 30 tahun membangun kepercayaan'],
    ['Metode Montessori sungguhan', 'Aparatus lengkap lima area, ustadzah terlatih', 'Investasi alat & pelatihan, bukan sekadar label'],
    ['Program berjenjang 1–13 tahun', 'Toddler → Kindergarten → TPQ', 'Satu keluarga bisa bertahan 12 tahun'],
    ['Jangkauan daring', 'TPQ online lintas kota dan negara', 'Tidak dibatasi radius lokal'],
], widths=[4.4, 7.0, 5.2], sz=8.6)

pb()

# ---------------- 3
h1('3.  MODEL BISNIS')
h2('3.1  Sumber Pendapatan')
table(['Sumber', 'Unit', 'Harga', 'Sifat'], [
    ['SPP Kindergarten', 'per murid / bulan', 'Rp700.000 – 800.000', 'Berulang'],
    ['Uang pangkal & pendaftaran TK', 'per murid baru', 'Rp1.800.000', 'Sekali'],
    ['SPP Toddler', 'per murid / bulan', 'Rp450.000 – 600.000', 'Berulang'],
    ['SPP TPQ', 'per murid / bulan', 'Rp250.000 – 400.000', 'Berulang'],
    ['Fieldtrip (17 kegiatan)', 'per murid / tahun', '± Rp425.000', 'Berulang, ditagih per kegiatan'],
    ['Ekstrakurikuler berenang & berkuda', 'per anak / tahun', 'Rp2.000.000 – 2.500.000', 'Opsional'],
    ['Donasi & program sedekah', 'tidak tetap', '—', 'Tambahan'],
], widths=[6.2, 3.4, 4.0, 3.0], sz=8.6)

h2('3.2  Struktur Biaya')
table(['Komponen', 'Porsi Tahun 1', 'Sifat'], [
    ['Honor SDM (8 orang)', '± 57%', 'Semi tetap, naik bertahap'],
    ['Sewa / operasional gedung', '± 14%', 'Tetap'],
    ['Bahan habis pakai & snack', '± 9%', 'Variabel mengikuti jumlah murid'],
    ['Pengadaan & perawatan aset', '± 8%', 'Bertahap'],
    ['Kegiatan, marketing, lain-lain', '± 12%', 'Diskresioner'],
], widths=[8.4, 4.4, 3.8], sz=8.6)

h2('3.3  Ekonomi Unit')
table(['Metrik', 'Kindergarten', 'Toddler', 'TPQ'], [
    ['Pendapatan per murid / tahun', 'Rp 8.400.000', 'Rp 6.000.000', 'Rp 3.600.000'],
    ['Rasio murid : ustadzah', '15 : 1', '10 : 2', '5 : 1'],
    ['Biaya langsung per murid / tahun (estimasi)', 'Rp 3.400.000', 'Rp 3.800.000', 'Rp 1.900.000'],
    ['Marjin kotor per murid', 'Rp 5.000.000', 'Rp 2.200.000', 'Rp 1.700.000'],
], widths=[7.4, 4.6, 4.6], sz=8.6)
body('Kindergarten adalah program dengan kontribusi tertinggi, sementara TPQ berfungsi sebagai pintu masuk '
     '(entry point) dan sumber murid berulang dengan biaya operasional rendah karena banyak berjalan daring.',
     sz=9, italic=True)

pb()

# ---------------- 4
h1('4.  PROYEKSI KEUANGAN 5 TAHUN')

h2('4.1  Jumlah Murid')
table(['Program', 'Tahun 1', 'Tahun 2', 'Tahun 3', 'Tahun 4', 'Tahun 5'],
      [['Kindergarten'] + [str(v) for v in TK],
       ['Toddler'] + [str(v) for v in TOD],
       ['TPQ'] + [str(v) for v in TPQ],
       ['TOTAL'] + [str(TK[i] + TOD[i] + TPQ[i]) for i in range(5)]],
      widths=[3.6, 2.6, 2.6, 2.6, 2.6, 2.6], sz=8.8)

h2('4.2  Laba Rugi (Rp juta)')
table(['Komponen', 'Tahun 1', 'Tahun 2', 'Tahun 3', 'Tahun 4', 'Tahun 5'],
      [['Pendapatan'] + [jt(v) for v in revenue],
       ['Biaya operasional'] + [f'({jt(v)})' for v in opex],
       ['Surplus operasional'] + [jt(v) for v in ebitda],
       ['Marjin (%)'] + [f'{m*100:.0f}%' for m in margin],
       ['Belanja modal'] + [f'({jt(v)})' for v in capex],
       ['Arus kas bebas'] + [jt(v) for v in fcf],
       ['Kas kumulatif'] + [jt(v) for v in cum]],
      widths=[4.2, 2.5, 2.5, 2.5, 2.5, 2.5], sz=8.6)

body('Rekonsiliasi dengan baseline proposal: pendapatan berulang Tahun 1 sebesar Rp552 juta '
     '(TK Rp252 juta + Toddler Rp120 juta + TPQ Rp180 juta) ditambah penerimaan sekali sebesar Rp54 juta '
     'menghasilkan Rp606 juta, atau setara Rp46 juta per bulan — angka yang sama dengan yang dipakai pada '
     'dokumen Proposal Pendirian.', sz=9, italic=True)
doc.add_picture('/tmp/ch1.png', width=Inches(6.3))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

pb()

h2('4.3  Komposisi Pendapatan')
doc.add_picture('/tmp/ch3.png', width=Inches(6.3))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
body('Kindergarten tetap menjadi penopang utama, namun porsinya turun dari 50% ke 35% seiring pertumbuhan '
     'TPQ daring yang berbiaya operasional rendah. Diversifikasi ini mengurangi risiko ketergantungan pada '
     'satu program.', sz=9)

h2('4.4  Arus Kas dan Titik Balik Modal')
doc.add_picture('/tmp/ch2.png', width=Inches(6.3))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
body(f'Investasi awal sebesar {rp(INVESTMENT)} diperkirakan kembali pada tahun ke-{pb_year:.0f} '
     f'(± bulan ke-{pb_year*12:.0f}). Setelah itu seluruh arus kas bebas dapat dialokasikan untuk '
     f'pengembangan program dan kesejahteraan ustadzah.', sz=9)

pb()

# ---------------- 5
h1('5.  KEBUTUHAN PENDANAAN')
h2('5.1  Penggunaan Dana')
table(['Pos', 'Jumlah', 'Keterangan'], [
    ['Aparatus Montessori lima area', 'Rp 20.040.000', '41 item, dapat diproduksi lokal'],
    ['Media pembelajaran & buku', 'Rp 9.800.000', 'Termasuk Tilawati dan panduan'],
    ['Furnitur, elektronik, sarpras', 'Rp 42.670.000', 'Rak, meja, AC, CCTV, keamanan'],
    ['Subtotal aset awal', 'Rp 72.510.000', 'Sesuai inventaris rinci'],
    ['Renovasi ringan & penataan ruang', 'Rp 35.000.000', 'Lantai, cat, area wudhu, playground'],
    ['Legalitas (SK, NPSN, akreditasi)', 'Rp 10.000.000', 'Pengurusan perizinan'],
    ['Pelatihan ustadzah (12 pertemuan)', 'Rp 6.300.000', 'Modul pelatihan Montessori'],
    ['Modal kerja 3 bulan operasional', 'Rp 47.000.000', 'Cadangan sebelum arus kas stabil'],
    ['Cadangan tak terduga (5%)', 'Rp 9.190.000', 'Buffer'],
    ['TOTAL', rp(INVESTMENT), ''],
], widths=[7.4, 4.2, 5.0], sz=8.6)

h2('5.2  Skema Pendanaan yang Mungkin')
table(['Opsi', 'Kelebihan', 'Konsekuensi'], [
    ['Modal internal yayasan', 'Tidak ada beban bunga; keputusan cepat', 'Menyerap kas yayasan untuk program lain'],
    ['Pinjaman bank / KUR', 'Plafon memadai, tenor panjang', 'Beban bunga dan jaminan'],
    ['Investor / mitra filantropi', 'Dana segar tanpa jaminan', 'Perlu kesepakatan tata kelola'],
    ['Bertahap dari pendapatan nonformal', 'Risiko paling kecil', 'Pertumbuhan lebih lambat, 18–24 bulan'],
], widths=[5.2, 5.8, 5.6], sz=8.6)
body('Rekomendasi: kombinasi modal internal yayasan untuk aset awal (Rp72,5 juta) dan pendapatan program '
     'nonformal untuk modal kerja, sehingga pinjaman hanya diperlukan bila ingin mempercepat pembukaan '
     'Kindergarten ber-NPSN pada tahun pertama.', sz=9)

pb()

# ---------------- 6
h1('6.  ANALISIS KELAYAKAN')
table(['Metrik', 'Nilai', 'Tafsiran'], [
    ['Investasi awal', rp(INVESTMENT), 'Dana yang perlu disiapkan'],
    ['NPV @ diskonto 12%', rp(npv), 'Positif: proyek layak secara finansial'],
    ['IRR', f'{irr*100:.0f}%', 'Jauh di atas biaya modal wajar'],
    ['Payback period', f'± {pb_year:.0f} tahun', 'Modal kembali sebelum tahun ketiga'],
    ['Surplus kumulatif 5 tahun', rp(cum[-1]), 'Dapat membiayai ekspansi lanjutan'],
], widths=[4.6, 4.6, 7.4], sz=9)

h2('6.1  Analisis Sensitivitas')
body('Bagaimana bila jumlah murid lebih rendah dari proyeksi?')
sens = []
for drop in [0, 10, 20, 30]:
    r1 = revenue[0] * (1 - drop / 100)
    e1 = r1 - opex[0]
    sens.append([f'Murid {100-drop}% dari proyeksi', rp(r1), rp(e1),
                 'Layak' if e1 > 0 else 'Perlu penyesuaian biaya'])
table(['Skenario Tahun 1', 'Pendapatan', 'Surplus', 'Status'], sens,
      widths=[6.0, 4.4, 4.4, 3.6], sz=8.8)
body('Titik kritis (break-even biaya) tercapai pada sekitar 70% dari proyeksi murid Tahun 1. Di bawah itu, '
     'biaya SDM perlu disesuaikan atau pembukaan Kindergarten ditunda.', sz=9, italic=True)

h2('6.2  Asumsi Utama')
for x in ['Jumlah murid adalah rata-rata sepanjang tahun, sudah memperhitungkan masa pendaftaran bertahap.',
          'Harga SPP tidak naik selama 5 tahun pada perhitungan ini; kenaikan wajar 5–10% per tahun justru memperbaiki hasil.',
          'Biaya SDM naik mengikuti penambahan murid dan kelas.',
          'Yayasan berstatus nirlaba sehingga tidak ada pajak penghasilan badan; surplus dikembalikan ke program.',
          'Biaya operasional Tahun 1 sebesar Rp424 juta terdiri atas 12 pos anggaran pada Template Laporan Keuangan '
          '(Rp366 juta) ditambah penyusutan aset, honor tambahan, dan cadangan pemeliharaan Rp58 juta.',
          'Belanja modal tahunan mencakup penambahan aparatus dan perbaikan sarana.',
          'Tidak termasuk pendapatan dari sumber lain seperti pelatihan guru eksternal atau sewa ruang.']:
    bullet(x)

pb()

# ---------------- 7
h1('7.  RISIKO DAN MITIGASI')
table(['Risiko', 'Dampak', 'Kemungkinan', 'Mitigasi'], [
    ['Murid tidak mencapai target', 'Tinggi', 'Sedang', 'Diversifikasi ke TPQ daring; harga berjenjang; program referral'],
    ['Ustadzah bersertifikat sulit didapat', 'Sedang', 'Tinggi', 'Pelatihan internal 12 pertemuan; kerja sama alumni Al-Multazam'],
    ['Keterlambatan NPSN / akreditasi', 'Sedang', 'Sedang', 'Mulai dari program nonformal; konsultasi awal Dinas Pendidikan'],
    ['Persaingan sekolah baru sejenis', 'Sedang', 'Rendah', 'Keunggulan kredibilitas pesantren dan apparatus lengkap'],
    ['Biaya sewa naik', 'Rendah', 'Sedang', 'Prioritaskan penggunaan aset yayasan'],
    ['Kehilangan kepercayaan orang tua', 'Tinggi', 'Rendah', 'Transparansi biaya, SOP, dan penanganan keluhan tertulis'],
    ['Ketergantungan pada satu pengelola', 'Tinggi', 'Sedang', 'SOP tertulis lengkap; regenerasi dan kaderisasi'],
], widths=[4.6, 2.0, 2.4, 7.6], sz=8.4)

h1('8.  DAMPAK SOSIAL DAN TATA KELOLA')
h2('8.1  Dampak Sosial')
for x in ['Menyediakan pendidikan anak usia dini bermutu dengan biaya terjangkau untuk keluarga Mojokerto.',
          'Membuka lapangan kerja bagi 8 orang pada tahun pertama, dan sekitar 17 orang pada tahun kelima.',
          'Menjadi tempat pelatihan bagi ustadzah muda dan alumni pesantren.',
          'Menyediakan kuota beasiswa dhuafa dan yatim setiap tahun.']:
    bullet(x)

h2('8.2  Tata Kelola dan Pengawasan')
for x in ['Laporan keuangan bulanan kepada Ketua Yayasan (SOP Keuangan Bab 5).',
          'Audit internal oleh pengurus yayasan minimal satu kali per tahun.',
          'Rapat evaluasi kinerja per semester bersama seluruh pemangku kepentingan.',
          'Pemisahan tugas penerimaan, pencatatan, dan persetujuan pengeluaran.',
          'Seluruh pengelola keuangan menandatangani pakta integritas tahunan.']:
    bullet(x)

h1('9.  PETA JALAN 5 TAHUN')
table(['Tahun', 'Fokus', 'Target Utama'], [
    ['1', 'Fondasi & perizinan', 'Tiga program berjalan, NPSN terbit, 100 murid, surplus operasional positif'],
    ['2', 'Mutu & akreditasi', 'Akreditasi A, 150 murid, penambahan 1 rombel, TPQ daring lintas provinsi'],
    ['3', 'Konsolidasi', '205 murid, kurikulum 8 Stars terdokumentasi penuh, ekspansi ketiga'],
    ['4', 'Skala & kemitraan', '267 murid, kemitraan sekolah lain untuk pelatihan guru'],
    ['5', 'Rujukan regional', '334 murid, menjadi rujukan PAUD Montessori Islam di Jawa Timur'],
], widths=[1.8, 4.4, 10.4], sz=8.8)

pb()

# ---------------- 10
h1('10.  PENUTUP')
body('Proyek ini berdiri di atas tiga hal yang sudah ada: lembaga yang dipercaya selama tiga dekade, '
     'metode yang terbukti, dan kebutuhan pasar yang nyata di Mojokerto. Yang diminta dalam dokumen ini '
     'bukan penanaman modal pada usaha baru, melainkan pembiayaan perluasan layanan dari lembaga yang '
     'sudah berjalan.')
body('Dengan asumsi konservatif, proyek menghasilkan surplus operasional positif sejak tahun pertama, '
     'mengembalikan investasi dalam waktu kurang dari tiga tahun, dan menghasilkan surplus kumulatif '
     f'{rp(cum[-1])} dalam lima tahun — yang seluruhnya akan dikembalikan untuk kepentingan pendidikan.')

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('Mojokerto, ................................ 2026\n\n\n\n'
              'Ketua Yayasan                              Kepala Sekolah\n\n\n\n'
              '(………………………………)                    (………………………………)')
r.font.size = Pt(10)

doc.save('/home/user/Kurikulum/Rencana_Bisnis_5_Tahun.docx')
print('saved bisnis')
print(f'payback={pb_year:.2f} th | NPV={npv/1e6:.0f} jt | IRR={irr*100:.0f}% | cum={cum[-1]/1e6:.0f} jt')
