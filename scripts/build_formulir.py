#!/usr/bin/env python3
"""Formulir cetak: Kartu Setoran Tahfidz, Tahsin, Lembar Observasi Harian — A4 siap fotokopi."""
import base64
from weasyprint import HTML

LOGO = 'data:image/png;base64,' + base64.b64encode(
    open('/home/user/logo/logo_mark_192.png', 'rb').read()).decode()

CSS = """
@page { size: A4 portrait; margin: 11mm 12mm 10mm; }
* { box-sizing: border-box; margin:0; padding:0; }
body { font-family: "DejaVu Sans", sans-serif; font-size: 8pt; color: #1b2621; }
.doc { page-break-after: always; }
.doc:last-child { page-break-after: auto; }

.hdr { display:flex; align-items:center; gap:3mm; border-bottom:1.4pt solid #0f4d3a; padding-bottom:2.6mm; margin-bottom:3.5mm; }
.hdr img { width:11mm; height:11mm; border-radius:1.6mm; }
.hdr .t b { display:block; font-size:8.6pt; letter-spacing:.09em; color:#0f4d3a; }
.hdr .t span { display:block; font-size:5.6pt; letter-spacing:.16em; text-transform:uppercase; color:#6b7a72; margin-top:.5mm; }
.hdr .r { margin-left:auto; text-align:right; }
.hdr .r b { font-size:8.6pt; color:#0f4d3a; letter-spacing:.03em; }
.hdr .r span { display:block; font-size:5.6pt; color:#6b7a72; letter-spacing:.1em; text-transform:uppercase; margin-top:.5mm; }

.title { font-size:11pt; font-weight:bold; color:#0f4d3a; margin-bottom:1mm; }
.sub { font-size:6.6pt; color:#6b7a72; letter-spacing:.1em; text-transform:uppercase; margin-bottom:3mm; }

.ident { display:flex; gap:3mm; margin-bottom:3mm; }
.ident .f { flex:1; }
.ident .f label { display:block; font-size:5.8pt; letter-spacing:.1em; text-transform:uppercase; color:#6b7a72; margin-bottom:.8mm; }
.ident .f .line { border-bottom:.8pt solid #a9b8b0; height:5.2mm; }

table { width:100%; border-collapse:collapse; }
th { background:#0f4d3a; color:#fff; font-size:6.4pt; letter-spacing:.06em; text-transform:uppercase;
     padding:1.8mm 1.4mm; text-align:left; font-weight:bold; }
td { border:.6pt solid #c8d2cc; padding:1.5mm 1.4mm; font-size:6.8pt; height:6.2mm; }
tr:nth-child(even) td { background:#f6faf8; }
td.c { text-align:center; }
th.c { text-align:center; }

.foot { display:flex; gap:6mm; margin-top:5mm; }
.sig { flex:1; text-align:center; font-size:6.6pt; color:#3d4a44; }
.sig .space { height:13mm; }
.sig .ln { border-top:.8pt solid #6b7a72; padding-top:1.2mm; display:inline-block; min-width:42mm; }

.note { font-size:6pt; color:#6b7a72; margin-top:2.4mm; line-height:1.45; }
.legend { display:flex; gap:4mm; margin-top:2mm; font-size:6.2pt; color:#3d4a44; }
.legend span b { color:#0f4d3a; }

.card2 { border:1pt solid #c8d2cc; border-radius:2mm; padding:3mm; margin-bottom:3.4mm; }

/* observation sheet */
.obs-top { display:flex; gap:3mm; margin-bottom:3mm; }
.obs-top .box { flex:1; border:.8pt solid #c8d2cc; border-radius:1.6mm; padding:2.2mm; }
.obs-top .box label { display:block; font-size:5.6pt; letter-spacing:.1em; text-transform:uppercase; color:#6b7a72; margin-bottom:1mm; }
.obs-top .box .ln { border-bottom:.6pt solid #c8d2cc; height:4.4mm; }

.sect { font-size:6.6pt; font-weight:bold; letter-spacing:.12em; text-transform:uppercase;
        color:#0f4d3a; background:#e8f2ed; padding:1.4mm 2mm; margin:3mm 0 1.6mm; border-radius:1mm; }
.cols2 { display:flex; gap:4mm; }
.cols2 > div { flex:1; }

.stars-t { width:100%; border-collapse:collapse; }
.stars-t td { border:.6pt solid #c8d2cc; font-size:6.6pt; height:6mm; }
.stars-t td.n { width:6mm; text-align:center; font-weight:bold; color:#0f4d3a; background:#f6faf8; }
.stars-t td.s { width:6mm; text-align:center; font-size:8pt; color:#b0bcb6; }

.wk { width:100%; border-collapse:collapse; }
.wk th { font-size:6pt; padding:1.4mm .8mm; }
.wk td { height:7mm; font-size:6.2pt; }
"""

HEADER = f"""
<div class="hdr">
  <img src="{LOGO}">
  <div class="t"><b>AL-MULTAZAM MONTESSORI</b><span>Mojokerto &middot; Islamic School</span></div>
  <div class="r"><b>YPI AL-MULTAZAM</b><span>Sejak 1994</span></div>
</div>"""


def ident(fields):
    return '<div class="ident">' + ''.join(
        f'<div class="f"><label>{f}</label><div class="line"></div></div>' for f in fields) + '</div>'


# ---------------------------------------------------------------- 1. KARTU TAHFIDZ
rows = ''.join(
    f'<tr><td class="c">{i}</td><td class="c"></td><td></td><td></td><td></td><td></td><td class="c"></td></tr>'
    for i in range(1, 16))

TAHFIDZ = f"""
<div class="doc">
  {HEADER}
  <div class="title">Kartu Setoran Hafalan Al-Qur'an</div>
  <div class="sub">Program Tahfidz &middot; Target Juz 'Amma</div>
  {ident(['Nama Murid', 'Kelas', 'Ustadzah Pembimbing', 'Semester / Tahun'])}
  {ident(['Level Tilawati', 'Surah Terakhir', 'Target Bulan Ini', 'Jumlah Setoran'])}
  <table>
    <tr>
      <th class="c" style="width:9mm">No</th>
      <th class="c" style="width:20mm">Tanggal</th>
      <th>Surah / Ayat</th>
      <th style="width:26mm">Murojaah</th>
      <th style="width:22mm">Penilaian</th>
      <th style="width:22mm">Catatan</th>
      <th class="c" style="width:16mm">Paraf</th>
    </tr>
    {rows}
  </table>
  <div class="legend">
    <span><b>Penilaian:</b> L = Lancar &nbsp;|&nbsp; C = Cukup &nbsp;|&nbsp; U = Ulang</span>
    <span><b>Murojaah:</b> centang bila ayat lama diulang</span>
  </div>
  <div class="sect">Rekap Capaian Bulan Ini</div>
  <table class="wk">
    <tr><th style="width:40mm">Surah yang Dihafal</th><th class="c" style="width:22mm">Jumlah Ayat</th>
        <th style="width:40mm">Surah yang Diulang</th><th class="c" style="width:22mm">Jumlah Ayat</th>
        <th>Catatan Ustadzah</th></tr>
    <tr><td style="height:9mm"></td><td></td><td></td><td></td><td></td></tr>
    <tr><td style="height:9mm"></td><td></td><td></td><td></td><td></td></tr>
    <tr><td style="height:9mm"></td><td></td><td></td><td></td><td></td></tr>
  </table>

  <div class="foot">
    <div class="sig"><div class="space"></div><span class="ln">Ustadzah Pembimbing</span></div>
    <div class="sig"><div class="space"></div><span class="ln">Orang Tua / Wali</span></div>
  </div>
  <div class="note">Kartu ini dibawa setiap pertemuan dan disimpan oleh ustadzah. Laporan capaian bulanan
    dikirim ke orang tua melalui WhatsApp beserta rekomendasi murojaah di rumah.</div>
</div>"""

# ---------------------------------------------------------------- 2. KARTU TAHSIN
tahsin_rows = ''.join(
    f'<tr><td class="c">{i}</td><td class="c"></td><td></td><td></td><td class="c"></td><td class="c"></td><td></td></tr>'
    for i in range(1, 19))

TAHSIN = f"""
<div class="doc">
  {HEADER}
  <div class="title">Kartu Kemajuan Tahsin Tilawati</div>
  <div class="sub">Program Tahsin &middot; Level 1–6</div>
  {ident(['Nama Murid', 'Kelas', 'Ustadzah Pembimbing', 'Level Saat Ini'])}
  <div class="sect">Capaian per Level</div>
  <table>
    <tr>
      <th class="c" style="width:16mm">Level</th>
      <th>Kompetensi Akhir</th>
      <th class="c" style="width:22mm">Tanggal Mulai</th>
      <th class="c" style="width:22mm">Tanggal Lulus</th>
      <th class="c" style="width:18mm">Nilai</th>
      <th class="c" style="width:20mm">Paraf</th>
    </tr>
    <tr><td class="c"><b>1</b></td><td>Makhraj huruf hijaiyah tunggal, harakat dasar</td><td></td><td></td><td></td><td></td></tr>
    <tr><td class="c"><b>2</b></td><td>Huruf bersambung, mad thabi'i</td><td></td><td></td><td></td><td></td></tr>
    <tr><td class="c"><b>3</b></td><td>Sukun, tasydid, tanwin</td><td></td><td></td><td></td><td></td></tr>
    <tr><td class="c"><b>4</b></td><td>Mad wajib &amp; jaiz, waqaf dasar</td><td></td><td></td><td></td><td></td></tr>
    <tr><td class="c"><b>5</b></td><td>Ghunnah, idgham, ikhfa dasar</td><td></td><td></td><td></td><td></td></tr>
    <tr><td class="c"><b>6</b></td><td>Tajwid lengkap, tartil mandiri</td><td></td><td></td><td></td><td></td></tr>
  </table>

  <div class="sect">Catatan Pertemuan</div>
  <table>
    <tr>
      <th class="c" style="width:9mm">No</th>
      <th class="c" style="width:20mm">Tanggal</th>
      <th>Materi / Halaman</th>
      <th style="width:30mm">Kemajuan</th>
      <th style="width:22mm">Catatan</th>
      <th class="c" style="width:16mm">Paraf</th>
    </tr>
    {tahsin_rows}
  </table>
  <div class="foot">
    <div class="sig"><div class="space"></div><span class="ln">Ustadzah Pembimbing</span></div>
    <div class="sig"><div class="space"></div><span class="ln">Kepala Sekolah</span></div>
  </div>
</div>"""

# ---------------------------------------------------------------- 3. OBSERVASI HARIAN
STARS = [
    ('Tauhid', 'Menyebut nama Allah, mengamati ciptaan'),
    ('Adab &amp; Akhlak', 'Salam, terima kasih, maaf, sabar'),
    ('Fiqih', 'Wudhu, doa harian, adab makan'),
    ('Sirah', 'Menyimak kisah, menceritakan ulang'),
    ('Tahsin', 'Hijaiyah / Tilawati hari ini'),
    ('Tahfidz', 'Setoran hafalan hari ini'),
    ('Trilingual', 'Kosakata baru hari ini'),
    ('Montessori', 'Menggunakan aparatus dengan tertib'),
]
stars_rows = ''.join(
    f'<tr><td class="n">{i+1}</td><td>{n}</td><td>{d}</td>'
    f'<td class="s">☐</td><td class="s">☐</td><td class="s">☐</td><td class="s">☐</td></tr>'
    for i, (n, d) in enumerate(STARS))

AREAS = ['Practical Life', 'Sensorial', 'Language', 'Math', 'Culture']
areas_rows = ''.join(
    f'<tr><td>{a}</td><td style="height:7mm"></td><td style="height:7mm"></td></tr>' for a in AREAS)

OBS = f"""
<div class="doc">
  {HEADER}
  <div class="title">Lembar Observasi Harian Anak</div>
  <div class="sub">Diisi ustadzah pada hari yang sama &middot; Tanpa nilai angka</div>

  <div class="obs-top">
    <div class="box"><label>Nama Anak</label><div class="ln"></div></div>
    <div class="box"><label>Kelas</label><div class="ln"></div></div>
    <div class="box"><label>Hari / Tanggal</label><div class="ln"></div></div>
    <div class="box"><label>Ustadzah</label><div class="ln"></div></div>
  </div>

  <div class="sect">Capaian 8 Stars Hari Ini &nbsp;&middot;&nbsp; BB / MB / BSH / BSB</div>
  <table class="stars-t">
    <tr>
      <th class="c" style="width:6mm">No</th><th style="width:32mm">Bintang</th><th>Indikator Pengamatan</th>
      <th class="c" style="width:9mm">BB</th><th class="c" style="width:9mm">MB</th>
      <th class="c" style="width:9mm">BSH</th><th class="c" style="width:9mm">BSB</th>
    </tr>
    {stars_rows}
  </table>

  <div class="cols2" style="margin-top:3mm">
    <div>
      <div class="sect" style="margin-top:0">Aktivitas Montessori</div>
      <table class="stars-t">
        <tr><th style="width:30mm">Area</th><th>Aktivitas yang Dipilih</th><th class="c" style="width:18mm">Mandiri</th></tr>
        {areas_rows}
      </table>
    </div>
    <div>
      <div class="sect" style="margin-top:0">Kondisi Anak</div>
      <table class="wk">
        <tr><th style="width:34mm">Aspek</th><th class="c">Baik</th><th class="c">Cukup</th><th class="c">Perlu Perhatian</th></tr>
        <tr><td>Nafsu makan</td><td class="c">☐</td><td class="c">☐</td><td class="c">☐</td></tr>
        <tr><td>Keaktifan</td><td class="c">☐</td><td class="c">☐</td><td class="c">☐</td></tr>
        <tr><td>Interaksi teman</td><td class="c">☐</td><td class="c">☐</td><td class="c">☐</td></tr>
        <tr><td>Kemandirian</td><td class="c">☐</td><td class="c">☐</td><td class="c">☐</td></tr>
        <tr><td>Ketenangan emosi</td><td class="c">☐</td><td class="c">☐</td><td class="c">☐</td></tr>
      </table>
    </div>
  </div>

  <div class="sect">Catatan Peristiwa Penting (Anecdotal Record)</div>
  <table><tr><td style="height:40mm"></td></tr></table>

  <div class="sect">Pesan untuk Orang Tua</div>
  <table><tr><td style="height:28mm"></td></tr></table>

  <div class="foot">
    <div class="sig"><div class="space"></div><span class="ln">Ustadzah Kelas</span></div>
    <div class="sig"><div class="space"></div><span class="ln">Diperiksa Kepala Sekolah</span></div>
  </div>
</div>"""

# ---------------------------------------------------------------- 4. IBADAH HARIAN
ibadah_rows = ''.join(
    f'<tr><td>{x}</td>' + '<td class="c"></td>' * 7 + '<td class="c"></td></tr>'
    for x in ['Sholat 5 waktu', 'Sholat Dhuha', 'Tilawah / Tahsin', 'Murojaah hafalan',
              'Doa harian', 'Adab kepada orang tua', 'Membantu pekerjaan rumah'])
OBS2 = f"""
<div class="doc">
  {HEADER}
  <div class="title">Kartu Pembiasaan Ibadah Mingguan</div>
  <div class="sub">Ditempel di rumah &middot; Diisi orang tua &middot; Diperiksa setiap pekan</div>
  {ident(['Nama Anak', 'Kelas', 'Pekan Ke-', 'Bulan'])}
  <table class="wk">
    <tr>
      <th style="width:44mm">Pembiasaan</th>
      <th class="c">Sen</th><th class="c">Sel</th><th class="c">Rab</th>
      <th class="c">Kam</th><th class="c">Jum</th><th class="c">Sab</th><th class="c">Aha</th>
      <th class="c" style="width:20mm">Jumlah</th>
    </tr>
    {ibadah_rows}
  </table>
  <div class="note">Beri tanda centang (✓) pada hari ketika anak melaksanakan pembiasaan. Jumlah dihitung
    pada akhir pekan. Kartu ini menjadi bahan dialog ustadzah dengan orang tua pada pertemuan bulanan.</div>

  <div class="sect">Refleksi Orang Tua</div>
  <table>
    <tr><td style="height:11mm">Hal baik yang berkembang pada anak pekan ini:</td></tr>
    <tr><td style="height:11mm">Hal yang masih perlu didampingi:</td></tr>
    <tr><td style="height:11mm">Target kecil untuk pekan depan:</td></tr>
  </table>

  <div class="foot">
    <div class="sig"><div class="space"></div><span class="ln">Tanda Tangan Orang Tua</span></div>
    <div class="sig"><div class="space"></div><span class="ln">Paraf Ustadzah</span></div>
  </div>
</div>"""

# ---------------------------------------------------------------- 5. REKAP KELAS
rekap_rows = ''.join(
    f'<tr><td class="c">{i}</td><td></td>' + '<td class="c"></td>' * 5 + '<td></td></tr>'
    for i in range(1, 16))
REKAP = f"""
<div class="doc">
  {HEADER}
  <div class="title">Rekap Harian Kelas</div>
  <div class="sub">Kehadiran &amp; catatan singkat &middot; Diisi ustadzah kelas</div>
  {ident(['Kelas', 'Hari / Tanggal', 'Ustadzah', 'Jumlah Hadir'])}
  <table>
    <tr>
      <th class="c" style="width:9mm">No</th>
      <th style="width:52mm">Nama Murid</th>
      <th class="c" style="width:14mm">Hadir</th>
      <th class="c" style="width:16mm">Sakit</th>
      <th class="c" style="width:16mm">Izin</th>
      <th class="c" style="width:16mm">Alfa</th>
      <th>Catatan Singkat</th>
    </tr>
    {rekap_rows}
  </table>
  <div class="sect">Kejadian Khusus di Kelas</div>
  <table><tr><td style="height:20mm"></td></tr></table>
  <div class="sect">Tindak Lanjut untuk Besok</div>
  <table><tr><td style="height:14mm"></td></tr></table>
  <div class="foot">
    <div class="sig"><div class="space"></div><span class="ln">Ustadzah Kelas</span></div>
    <div class="sig"><div class="space"></div><span class="ln">Kepala Sekolah</span></div>
  </div>
</div>"""

DOC = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body>{TAHFIDZ}{TAHSIN}{OBS}{OBS2}{REKAP}</body></html>"""

HTML(string=DOC).write_pdf('/home/user/Formulir_Cetak_AlMultazam_Montessori.pdf')
open('/home/user/website/formulir.html', 'w', encoding='utf-8').write(DOC)
print('saved forms pdf')
