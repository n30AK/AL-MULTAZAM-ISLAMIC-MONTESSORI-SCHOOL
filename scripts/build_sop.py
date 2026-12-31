#!/usr/bin/env python3
"""SOP Keuangan & Administrasi Yayasan"""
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
U = 16.6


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


def num(t, sz=9.5):
    p = doc.add_paragraph(style='List Number'); p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.space_after = Pt(1.5)
    p.add_run(t).font.size = Pt(sz)


def bullet(t, sz=9.5):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent = Cm(0.7)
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
p.paragraph_format.space_before = Pt(48)
r = p.add_run('STANDAR OPERASIONAL PROSEDUR'); r.bold = True; r.font.size = Pt(11); r.font.color.rgb = GOLD
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
r = p.add_run('KEUANGAN & ADMINISTRASI')
r.bold = True; r.font.size = Pt(26); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run('TK Al-Multazam Islamic Montessori School')
r.font.size = Pt(12); r.font.color.rgb = MUTED
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(34)
r = p.add_run('Yayasan Pendidikan Islam Al-Multazam Mojokerto')
r.font.size = Pt(10)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(28)
r = p.add_run('Berlaku sejak tanggal ditetapkan · Draf 1.0 · 2026')
r.font.size = Pt(9); r.font.color.rgb = MUTED

pb()

# ---------------- 1
h1('BAB 1 — PRINSIP DAN RUANG LINGKUP')
body('Seluruh pengelolaan keuangan sekolah berpedoman pada prinsip amanah, transparan, dan dapat '
     'dipertanggungjawabkan. Dana yang dikelola berasal dari orang tua murid dan masyarakat, sehingga '
     'setiap rupiah harus dapat ditelusuri asal dan penggunaannya.')
h2('Empat Prinsip Wajib')
table(['Prinsip', 'Makna Operasional'], [
    ['Amanah', 'Tidak ada satu rupiah pun yang digunakan di luar kepentingan pendidikan dan operasional sekolah.'],
    ['Transparan', 'Setiap pembayaran orang tua mendapat kuitansi bernomor; rekap disampaikan tiap awal semester.'],
    ['Pemisahan tugas', 'Orang yang menerima uang tidak boleh menjadi orang yang mencatat atau menyetujui pengeluaran.'],
    ['Bukti lengkap', 'Setiap transaksi wajib memiliki bukti tertulis. Transaksi tanpa bukti tidak diakui dalam laporan.'],
], widths=[3.4, 13.2])

h2('Ruang Lingkup')
for x in ['Penerimaan: uang pendaftaran, uang pangkal, SPP, biaya fieldtrip, ekstrakurikuler, dan donasi.',
          'Pengeluaran: honor SDM, sewa, utilitas, bahan habis pakai, pengadaan aset, dan kegiatan.',
          'Pengelolaan kas kecil, penggajian, dan beasiswa.',
          'Pelaporan bulanan dan tahunan kepada Yayasan.',
          'Administrasi surat, arsip, data murid, dan Dapodik.']:
    bullet(x)

h1('BAB 2 — STRUKTUR KEWENANGAN DAN BATAS NOMINAL')
table(['Transaksi', 'Pengaju', 'Pemberi Persetujuan', 'Dokumen'], [
    ['s.d. Rp250.000', 'Ustadzah / staf', 'Kepala Sekolah (lisan/WA dicatat)', 'Nota + bukti'],
    ['Rp250.000 – Rp2.000.000', 'Ustadzah / staf', 'Kepala Sekolah (tertulis)', 'Formulir Pengajuan + nota'],
    ['Rp2.000.000 – Rp10.000.000', 'Kepala Sekolah', 'Bendahara Yayasan', 'Formulir + minimal 2 penawaran harga'],
    ['Di atas Rp10.000.000', 'Kepala Sekolah', 'Ketua Yayasan', 'Formulir + minimal 3 penawaran + berita acara'],
    ['Pengadaan aset tetap', 'Kepala Sekolah', 'Ketua Yayasan', 'Proposal + RAB + berita acara serah terima'],
], widths=[4.4, 3.4, 4.6, 4.2])

h2('Pemisahan Tugas (Segregation of Duties)')
table(['Fungsi', 'Dipegang oleh', 'Tidak boleh merangkap'], [
    ['Penerimaan uang (kasir)', 'Admin / AE PPDB', 'Pencatatan pembukuan'],
    ['Pencatatan pembukuan', 'Bendahara Yayasan', 'Penerimaan kasir'],
    ['Persetujuan pengeluaran', 'Kepala Sekolah / Ketua Yayasan', 'Pelaksana pembelian'],
    ['Pemeriksaan (audit internal)', 'Pengurus Yayasan yang ditunjuk', 'Seluruh fungsi di atas'],
], widths=[4.6, 6.0, 6.0])
body('Untuk sekolah dengan tim kecil, pemisahan tugas minimal dilakukan antara penerima uang dan '
     'pencatat. Pemeriksaan bulanan dilakukan oleh pengurus yayasan yang tidak terlibat operasional harian.',
     sz=9, italic=True)

pb()

# ---------------- 3
h1('BAB 3 — SOP PENERIMAAN UANG')

h2('3.1  Alur Standar Penerimaan')
table(['Langkah', 'Pelaku', 'Kegiatan', 'Dokumen Terbentuk'], [
    ['1', 'Orang tua', 'Melakukan transfer / pembayaran tunai', 'Bukti transfer'],
    ['2', 'Admin', 'Membandingkan dengan tagihan pada daftar siswa', 'Daftar tagihan'],
    ['3', 'Admin', 'Menerbitkan kuitansi bernomor urut', 'Kuitansi (rangkap 2)'],
    ['4', 'Admin', 'Mengirim kuitansi digital ke orang tua via WhatsApp', 'Foto kuitansi'],
    ['5', 'Admin', 'Mencatat pada Buku Kas Harian', 'Buku kas'],
    ['6', 'Bendahara', 'Merekap harian dan mencocokkan dengan mutasi bank', 'Rekap harian'],
], widths=[1.6, 3.0, 8.0, 4.0])

h2('3.2  Penomoran Kuitansi')
body('Format: [KODE]/[BULAN]/[TAHUN]/[NOMOR URUT]. Contoh: SPP/07/2027/0001. Kode yang digunakan: '
     'PDF (pendaftaran), PPG (pangkal), SPP, FT (fieldtrip), EKS (ekstrakurikuler), DON (donasi), '
     'LNY (lain-lain). Kuitansi yang batal dicoret dengan tanda silang dan diberi keterangan, '
     'tidak dibuang.')

h2('3.3  SOP Penagihan SPP')
table(['Waktu', 'Kegiatan', 'Cara'], [
    ['Tanggal 1', 'Penerbitan tagihan SPP bulan berjalan', 'Pesan WhatsApp otomatis ke orang tua'],
    ['Tanggal 1–10', 'Masa pembayaran utama', 'Transfer bank / QRIS / tunai'],
    ['Tanggal 11', 'Pengingat pertama kepada yang belum membayar', 'Pesan personal, tidak di grup'],
    ['Tanggal 20', 'Pengingat kedua dan penawaran opsi pembayaran', 'Telepon oleh AE'],
    ['Tanggal 25', 'Laporan tunggakan kepada Kepala Sekolah', 'Rekap tertulis'],
    ['Akhir bulan', 'Keputusan penanganan: keringanan, cicilan, atau penangguhan', 'Musyawarah dengan orang tua'],
], widths=[2.8, 7.4, 6.4])
body('Aturan penting: penagihan tidak boleh dilakukan di depan anak atau di grup kelas. Anak tidak '
     'pernah dijadikan alat penagihan, dan anak tidak boleh diberi perlakuan berbeda karena tunggakan.',
     sz=9, italic=True)

h2('3.4  SOP Beasiswa dan Keringanan')
for x in ['Pengajuan disampaikan tertulis kepada Kepala Sekolah, dilengkapi dokumen pendukung.',
          'Kepala Sekolah melakukan wawancara singkat dengan orang tua.',
          'Keputusan diterbitkan maksimal 7 hari kerja, ditandatangani Kepala Sekolah dan diketahui Yayasan.',
          'Data penerima beasiswa bersifat rahasia; hanya diketahui Kepala Sekolah dan Bendahara.',
          'Evaluasi keringanan dilakukan setiap semester.']:
    bullet(x)

pb()

# ---------------- 4
h1('BAB 4 — SOP PENGELUARAN DAN PENGADAAN')

h2('4.1  Alur Pengeluaran')
table(['Langkah', 'Pelaku', 'Kegiatan', 'Kontrol'], [
    ['1', 'Pemohon', 'Mengisi Formulir Pengajuan Pengeluaran dengan rincian dan estimasi biaya', 'Nomor formulir tercatat'],
    ['2', 'Kepala Sekolah', 'Memeriksa kebutuhan dan kesesuaian anggaran', 'Tanda tangan persetujuan'],
    ['3', 'Bendahara', 'Memeriksa ketersediaan dana', 'Cek saldo dan pos anggaran'],
    ['4', 'Pemohon', 'Melaksanakan pembelian sesuai batas kewenangan', 'Nota / invoice asli'],
    ['5', 'Bendahara', 'Mencatat pengeluaran pada buku kas', 'Nomor bukti'],
    ['6', 'Bendahara', 'Melampirkan bukti ke berkas pengajuan', 'Berkas lengkap dijilid per bulan'],
], widths=[1.6, 3.2, 7.8, 4.0])

h2('4.2  SOP Pengadaan Barang')
table(['Nilai', 'Metode', 'Dokumen Wajib'], [
    ['s.d. Rp2.000.000', 'Pembelian langsung ke pemasok terdekat', 'Nota asli + foto barang'],
    ['Rp2.000.000 – Rp10.000.000', 'Minimal 2 penawaran harga', 'Penawaran + perbandingan harga'],
    ['Di atas Rp10.000.000', 'Minimal 3 penawaran + rapat kecil', 'Penawaran + berita acara pemilihan'],
    ['Aset tetap (elektronik, furnitur besar)', 'Sesuai nilai di atas + pencatatan aset', 'Berita acara serah terima + kartu aset'],
], widths=[4.6, 6.0, 6.0])

h2('4.3  SOP Kas Kecil')
for x in ['Kas kecil maksimal Rp2.000.000 dan disimpan di tempat terkunci.',
          'Digunakan hanya untuk pengeluaran mendesak di bawah Rp250.000.',
          'Setiap pengambilan wajib menyerahkan bukti pada hari yang sama.',
          'Kas kecil diisi kembali (reimbursement) setiap akhir pekan atau bila saldo di bawah Rp500.000.',
          'Perhitungan fisik kas dilakukan mendadak minimal satu kali per bulan oleh Kepala Sekolah.']:
    bullet(x)

h2('4.4  SOP Penggajian dan Honor')
table(['Tahap', 'Waktu', 'Kegiatan'], [
    ['Rekap kehadiran', 'Tanggal 25', 'Rekap absensi dan lembur bulan berjalan'],
    ['Perhitungan', 'Tanggal 26–27', 'Bendahara menghitung honor, potongan, dan tunjangan'],
    ['Verifikasi', 'Tanggal 28', 'Kepala Sekolah memeriksa daftar honor'],
    ['Pembayaran', 'Tanggal 1 bulan berikutnya', 'Transfer ke rekening masing-masing'],
    ['Bukti', 'H+1', 'Slip honor dikirim personal, bukan di grup'],
], widths=[3.4, 4.2, 9.0])

pb()

# ---------------- 5
h1('BAB 5 — PELAPORAN DAN PEMERIKSAAN')

h2('5.1  Jadwal Pelaporan')
table(['Laporan', 'Frekuensi', 'Diserahkan kepada', 'Batas Waktu'], [
    ['Buku kas harian', 'Harian', 'Bendahara', 'Hari yang sama'],
    ['Rekap penerimaan & pengeluaran', 'Mingguan', 'Kepala Sekolah', 'Setiap Senin'],
    ['Laporan keuangan bulanan', 'Bulanan', 'Ketua Yayasan', 'Tanggal 5 bulan berikutnya'],
    ['Rekap tunggakan SPP', 'Bulanan', 'Kepala Sekolah', 'Tanggal 25'],
    ['Laporan semester (termasuk realisasi vs anggaran)', 'Per semester', 'Pengurus Yayasan', '2 minggu setelah semester berakhir'],
    ['Laporan tahunan & rencana anggaran tahun berikutnya', 'Tahunan', 'Rapat Yayasan', 'Sebelum tahun ajaran baru'],
], widths=[6.2, 2.8, 4.0, 3.6])

h2('5.2  Format Laporan Bulanan Minimal')
table(['Bagian', 'Isi'], [
    ['A. Saldo awal', 'Saldo kas dan bank pada awal bulan'],
    ['B. Penerimaan', 'Rinci per jenis: SPP, pendaftaran, fieldtrip, ekstrakurikuler, donasi'],
    ['C. Pengeluaran', 'Rinci per pos: honor, sewa, utilitas, bahan, pengadaan, kegiatan'],
    ['D. Saldo akhir', 'Saldo kas dan bank pada akhir bulan'],
    ['E. Tunggakan', 'Daftar murid dengan tunggakan beserta umur tunggakan (jumlah, bukan nama lengkap di dokumen terbuka)'],
    ['F. Catatan', 'Penjelasan untuk pengeluaran tidak rutin dan selisih yang perlu diketahui Yayasan'],
], widths=[3.6, 13.0])

h2('5.3  Rekonsiliasi dan Pemeriksaan')
for x in ['Rekonsiliasi bank dilakukan setiap akhir bulan dan ditandatangani Bendahara dan Kepala Sekolah.',
          'Pemeriksaan mendadak kas kecil dilakukan minimal sekali per bulan.',
          'Audit internal oleh pengurus yayasan dilakukan minimal sekali per tahun.',
          'Selisih kas wajib dilaporkan pada hari yang sama, sekecil apa pun nilainya.',
          'Dokumen keuangan disimpan minimal 5 tahun.']:
    bullet(x)

h1('BAB 6 — ADMINISTRASI UMUM')

h2('6.1  Surat Masuk dan Keluar')
table(['Jenis', 'Prosedur'], [
    ['Surat masuk', 'Diterima Admin → dicatat pada buku agenda surat masuk → dipindai → diteruskan ke Kepala Sekolah → diarsipkan'],
    ['Surat keluar', 'Draft oleh pihak berkepentingan → diperiksa Kepala Sekolah → ditandatangani → diberi nomor → dipindai → dikirim → diarsipkan'],
    ['Surat untuk Dinas / Yayasan', 'Wajib ditandatangani Kepala Sekolah dan diketahui Ketua Yayasan'],
], widths=[3.6, 13.0])

h2('6.2  Arsip dan Data')
for x in ['Arsip aktif (tahun berjalan) disimpan di lemari berkas sekolah.',
          'Arsip inaktif (lebih dari 2 tahun) disimpan terpisah dan diberi label tahun.',
          'Data murid, nilai, dan data orang tua bersifat rahasia; hanya diakses oleh pihak berkepentingan.',
          'Dokumen yang dipindai disimpan dalam folder berstruktur: /Tahun/Akademik|Keuangan|SDM|PDDM.',
          'Cadangan (backup) data digital dilakukan mingguan ke penyimpanan awan.']:
    bullet(x)

h2('6.3  Dapodik dan Data Pokok')
table(['Kegiatan', 'Waktu', 'Penanggung Jawab'], [
    ['Pembaruan data murid baru', 'Awal tahun ajaran', 'Operator Dapodik'],
    ['Pembaruan data PTK', 'Setiap ada perubahan', 'Operator Dapodik'],
    ['Sinkronisasi sarana prasarana', 'Awal semester', 'Operator + Kepala Sekolah'],
    ['Verifikasi sebelum akreditasi', 'H-3 bulan akreditasi', 'Kepala Sekolah'],
], widths=[6.0, 5.0, 5.6])

pb()

# ---------------- 7
h1('BAB 7 — KODE ETIK DAN SANKSI')
table(['Pelanggaran', 'Contoh', 'Sanksi'], [
    ['Ringan', 'Lupa mencatat pengeluaran kecil, kuitansi tidak lengkap', 'Teguran lisan dan perbaikan dalam 3 hari'],
    ['Sedang', 'Transaksi tanpa bukti, keterlambatan laporan', 'Teguran tertulis dan pembinaan'],
    ['Berat', 'Menggunakan uang sekolah untuk kepentingan pribadi, memalsukan bukti', 'Pemberhentian dan proses hukum sesuai ketentuan'],
], widths=[2.8, 8.6, 5.2])
body('Seluruh pihak yang mengelola keuangan wajib menandatangani pakta integritas pada awal tahun ajaran.')

h1('BAB 8 — DAFTAR FORMULIR STANDAR')
table(['No', 'Formulir', 'Digunakan oleh', 'Frekuensi'], [
    ['F-01', 'Formulir Pengajuan Pengeluaran', 'Pemohon', 'Setiap pengeluaran'],
    ['F-02', 'Kuitansi Penerimaan (bernomor)', 'Admin', 'Setiap penerimaan'],
    ['F-03', 'Buku Kas Harian', 'Admin & Bendahara', 'Harian'],
    ['F-04', 'Daftar Tagihan & Tunggakan', 'Admin', 'Bulanan'],
    ['F-05', 'Rekap Kehadiran & Daftar Honor', 'Kepala Sekolah', 'Bulanan'],
    ['F-06', 'Berita Acara Pengadaan', 'Panitia pengadaan', 'Per pengadaan'],
    ['F-07', 'Kartu Aset Sekolah', 'Bendahara', 'Saat pengadaan aset'],
    ['F-08', 'Formulir Pengajuan Beasiswa', 'Orang tua', 'Sesuai kebutuhan'],
    ['F-09', 'Buku Agenda Surat Masuk & Keluar', 'Admin', 'Harian'],
    ['F-10', 'Berita Acara Serah Terima Barang', 'Penerima & penyedia', 'Per pengadaan'],
    ['F-11', 'Pakta Integritas Pengelola Keuangan', 'Seluruh pengelola', 'Tahunan'],
    ['F-12', 'Berita Acara Pemeriksaan Kas', 'Pemeriksa', 'Bulanan'],
], widths=[1.4, 7.4, 4.4, 3.4])

h1('BAB 9 — PENUTUP')
body('SOP ini bersifat mengikat bagi seluruh pihak yang terlibat dalam pengelolaan keuangan dan '
     'administrasi TK Al-Multazam Islamic Montessori School, dan dapat ditinjau ulang minimal satu '
     'kali dalam setahun atau sewaktu-waktu bila diperlukan.')
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('Ditetapkan di Mojokerto, ................................ 2026\n\n\n\n'
              'Ketua Yayasan                              Kepala Sekolah\n\n\n\n'
              '(………………………………)                    (………………………………)')
r.font.size = Pt(10)

doc.save('/home/user/Kurikulum/SOP_Keuangan_dan_Administrasi.docx')
print('saved SOP')
