#!/usr/bin/env python3
"""Poster Kalender Akademik A3 landscape — TK Al-Multazam Islamic Montessori School"""
import base64
from weasyprint import HTML

LOGO = 'data:image/png;base64,' + base64.b64encode(
    open('/home/user/logo/logo_mark_512.png', 'rb').read()).decode()

S1 = [
    ('1–2', 'Diriku & Keluargaku', 'tk', 'Buku Foto Keluarga'),
    ('3–4', 'Masjid & Adab Ibadah', 'tk', 'Fieldtrip Masjid'),
    ('5–6', 'Hewan Ciptaan Allah', 'tk', 'Fieldtrip Kebun Hewan'),
    ('7–8', 'Tubuhku & Kebersihan', 'as', 'Asesmen Tengah · Klinik Gigi'),
    ('9–10', 'Buah & Makanan Halal', 'tk', 'Projek 1 · Market Day'),
    ('11–12', 'Kendaraan & Adab Jalan', 'tk', 'Fieldtrip Terminal'),
    ('13–14', 'Cuaca & Alam Semesta', 'tk', 'Sains Siklus Hujan'),
    ('15–16', 'Lingkungan Sekolahku', 'as', 'Pentas Hafalan · Rapor'),
]
S2 = [
    ('17–18', 'Tanaman & Berkah Alam', 'tk', 'Kebun Mini'),
    ('19–20', 'Air & Hujan', 'tk', 'Eksperimen Terapung'),
    ('21–22', 'Pekerjaan & Rezeki Halal', 'tk', 'Market Day & Sedekah'),
    ('23–24', 'Rumahku & Tetanggaku', 'tk', 'Fieldtrip Trowulan'),
    ('25–26', 'Panca Indera & Sains', 'as', 'Pekan Sains · Pameran'),
    ('27–28', 'Kisah Nabi & Hewan', 'tk', 'Pentas Cerita'),
    ('29–30', 'Ramadhan & Amal', 'rm', 'Buka Puasa Bersama'),
    ('31–32', 'Idul Fitri & Silaturahmi', 'as', 'Wisuda Tahfidz · Rapor'),
]

def blocks(data):
    out = []
    for wk, tema, cls, ev in data:
        out.append(f'''<div class="blk {cls}">
  <div class="wk">PEKAN {wk}</div>
  <div class="tm">{tema}</div>
  <div class="ev">{ev}</div>
</div>''')
    return '\n'.join(out)

CSS = """
@page { size: A3 landscape; margin: 0; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:"DejaVu Sans",sans-serif; color:#22312b; width:420mm; height:297mm; overflow:hidden; }

.hd { background:linear-gradient(120deg,#0f4d3a,#1a6b52); color:#fff; padding:8mm 12mm; display:flex; align-items:center; gap:6mm; position:relative; }
.hd:after { content:""; position:absolute; right:-30mm; top:-40mm; width:150mm; height:150mm; border-radius:50%; background:radial-gradient(circle,rgba(201,162,39,.28),transparent 62%); }
.hd img { width:20mm; height:20mm; border-radius:4mm; position:relative; z-index:2; }
.hd .tt { position:relative; z-index:2; }
.hd .tt b { display:block; font-size:9pt; letter-spacing:.16em; }
.hd .tt span { display:block; font-size:6pt; letter-spacing:.24em; color:#a9c7bc; text-transform:uppercase; margin-top:1mm; }
.hd .rt { margin-left:auto; text-align:right; position:relative; z-index:2; }
.hd .rt b { display:block; font-size:19pt; letter-spacing:-.01em; line-height:1; }
.hd .rt span { display:block; font-size:7pt; letter-spacing:.22em; color:#f2d477; text-transform:uppercase; margin-top:2mm; }

.body { display:flex; gap:6mm; padding:7mm 12mm 0; }
.main { flex:1; }
.side { width:92mm; }

.sec { margin-bottom:8mm; }
.sechd { display:flex; align-items:center; gap:3mm; margin-bottom:4.5mm; }
.sechd .tag { background:#0f4d3a; color:#fff; font-size:8pt; font-weight:bold; letter-spacing:.16em; padding:1.4mm 4mm; border-radius:20mm; }
.sechd .mo { font-size:7.6pt; color:#5f7168; letter-spacing:.14em; text-transform:uppercase; }
.sechd .ln { flex:1; height:1px; background:#d9d2c0; }

.grid { display:grid; grid-template-columns:repeat(4,1fr); gap:3.4mm; }
.blk { border-radius:3.5mm; padding:4mm 4mm; border:.9pt solid #d8d2c2; background:#fdfbf6; min-height:33mm; display:flex; flex-direction:column; }
.blk.tk { background:#e8f2ed; border-color:#bcd6cb; }
.blk.as { background:#f7efd6; border-color:#e0cd97; }
.blk.rm { background:#fdeee4; border-color:#e8c3ab; }
.blk .wk { font-size:6.4pt; font-weight:bold; letter-spacing:.14em; color:#8a9a92; text-transform:uppercase; }
.blk .tm { font-size:11pt; font-weight:bold; color:#0f4d3a; line-height:1.2; margin:1.6mm 0 2mm; }
.blk .ev { font-size:7.2pt; color:#5f7168; line-height:1.35; margin-top:auto; padding-top:2mm; border-top:.6pt dashed rgba(15,77,58,.18); }
.blk.as .tm { color:#8a6d14; }

.ruler { display:grid; grid-template-columns:repeat(4,1fr); gap:3.4mm; margin-top:3mm; }
.ruler div { text-align:center; font-size:7pt; letter-spacing:.14em; text-transform:uppercase; color:#a8b3ac; border-top:1px solid #e2ded4; padding-top:1.2mm; }

.card { background:#fff; border:.7pt solid #d8d2c2; border-radius:3.5mm; padding:5mm; margin-bottom:5mm; }
.card h3 { font-size:8.4pt; letter-spacing:.14em; text-transform:uppercase; color:#9a7a14; margin-bottom:2.6mm; }
.card p { font-size:7.8pt; color:#3d4a44; line-height:1.5; }
.lg { display:flex; align-items:center; gap:2.6mm; font-size:7.8pt; margin-bottom:2.4mm; color:#3d4a44; }
.lg .sw { width:5mm; height:5mm; border-radius:1.2mm; border:.7pt solid #ccc; flex:0 0 5mm; }

.ev-list div { display:flex; gap:2.6mm; font-size:7.6pt; margin-bottom:2.4mm; line-height:1.4; }
.ev-list div b { color:#0f4d3a; flex:0 0 18mm; font-size:7.4pt; }
.ev-list div span { color:#5f7168; }


.dayband { display:flex; gap:3mm; }
.dayband .d { flex:1; background:#fff; border:.9pt solid #d8d2c2; border-radius:3mm; padding:3.4mm 3mm; text-align:center; }
.dayband .d b { display:block; font-size:8pt; color:#0f4d3a; line-height:1.2; }
.dayband .d span { display:block; font-size:6.6pt; color:#8a9a92; margin-top:1mm; }
.dayband .d .tm2 { font-size:7.4pt; font-weight:bold; color:#c9a227; letter-spacing:.06em; margin-bottom:1.4mm; }

.ft { position:absolute; bottom:0; left:0; right:0; background:#0b3a2c; color:#8fb0a5; padding:3.2mm 12mm; display:flex; justify-content:space-between; font-size:6.4pt; letter-spacing:.06em; }
.ft b { color:#f2d477; }
"""

HTML_DOC = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<div class="hd">
  <img src="{LOGO}">
  <div class="tt"><b>AL-MULTAZAM MONTESSORI</b><span>Mojokerto &middot; Islamic School</span></div>
  <div class="rt"><b>Kalender Akademik</b><span>Tahun Ajaran 2027 / 2028</span></div>
</div>

<div class="body">
  <div class="main">

    <div class="sec">
      <div class="sechd"><span class="tag">SEMESTER 1</span><span class="mo">Juli — Desember 2027</span><span class="ln"></span></div>
      <div class="grid">
{blocks(S1)}
      </div>
      <div class="ruler"><div>Juli</div><div>Agustus</div><div>September</div><div>Oktober — Desember</div></div>
    </div>

    <div class="sec">
      <div class="sechd"><span class="tag">SEMESTER 2</span><span class="mo">Januari — Juni 2028</span><span class="ln"></span></div>
      <div class="grid">
{blocks(S2)}
      </div>
      <div class="ruler"><div>Januari</div><div>Februari</div><div>Maret — April</div><div>Mei — Juni</div></div>
    </div>

    <div class="sechd" style="margin-top:2mm"><span class="tag" style="background:#c9a227;color:#2b2200">ALUR HARIAN</span><span class="mo">Setiap Hari Belajar</span><span class="ln"></span></div>
    <div class="dayband">
      <div class="d"><div class="tm2">07.30</div><b>Circle Time</b><span>Doa · hafalan · hijaiyah</span></div>
      <div class="d"><div class="tm2">07.45</div><b>Morning Habit</b><span>Dhuha · Tahsin · Tahfidz</span></div>
      <div class="d"><div class="tm2">08.30</div><b>Montessori I</b><span>Practical Life · Sensorial</span></div>
      <div class="d"><div class="tm2">09.15</div><b>Montessori II</b><span>Language · Math · Culture</span></div>
      <div class="d"><div class="tm2">10.00</div><b>Snack Time</b><span>Adab makan · bereskan</span></div>
      <div class="d"><div class="tm2">10.50</div><b>Closing</b><span>Refleksi · doa · penjemputan</span></div>
    </div>

    <div class="card" style="margin-top:6mm;margin-bottom:0;background:#0f4d3a;border-color:#0f4d3a">
      <p style="color:#d9e9e2;font-size:7.2pt;line-height:1.55">
      <b style="color:#f2d477">Catatan penting:</b> 32 pekan tema di atas berada di dalam 36 pekan efektif.
      Tanggal pasti hari besar keagamaan dan nasional mengikuti kalender resmi pemerintah dan ditetapkan
      dalam surat edaran Kepala Sekolah. Perubahan jadwal diberitahukan minimal 7 hari sebelumnya
      melalui grup WhatsApp wali murid.</p>
    </div>
  </div>

  <div class="side">
    <div class="card">
      <h3>Keterangan Warna</h3>
      <div class="lg"><span class="sw" style="background:#e8f2ed;border-color:#bcd6cb"></span>Pekan tema pembelajaran</div>
      <div class="lg"><span class="sw" style="background:#f7efd6;border-color:#e0cd97"></span>Pekan asesmen &amp; rapor</div>
      <div class="lg"><span class="sw" style="background:#fdeee4;border-color:#e8c3ab"></span>Pekan Ramadhan</div>
    </div>

    <div class="card">
      <h3>Tanggal Penting</h3>
      <div class="ev-list">
        <div><b>Pekan 1</b><span>Masa Pengenalan Lingkungan Sekolah &amp; pertemuan orang tua</span></div>
        <div><b>Pekan 8</b><span>Asesmen tengah semester 1</span></div>
        <div><b>Pekan 10</b><span>Puncak Projek 1 &amp; market day halal</span></div>
        <div><b>Pekan 16</b><span>Pentas hafalan, rapor naratif, libur semester</span></div>
        <div><b>Pekan 25</b><span>Pekan Sains &amp; asesmen tengah semester 2</span></div>
        <div><b>Pekan 29</b><span>Ramadhan: buka puasa bersama &amp; kaleng sedekah</span></div>
        <div><b>Pekan 31</b><span>Idul Fitri &amp; libur menyesuaikan kalender</span></div>
        <div><b>Pekan 32</b><span>Wisuda tahfidz, pentas akhir, rapor</span></div>
      </div>
    </div>

    <div class="card">
      <h3>Agenda Orang Tua</h3>
      <div class="ev-list">
        <div><b>Bulanan</b><span>Webinar parenting Islam</span></div>
        <div><b>Mingguan</b><span>Tahsin for Parents (gratis)</span></div>
        <div><b>Per semester</b><span>Konferensi one-on-one dengan ustadzah</span></div>
        <div><b>Harian</b><span>Laporan kegiatan via WhatsApp</span></div>
      </div>
    </div>

    <div class="card">
      <h3>Pendaftaran &amp; Kontak</h3>
      <div class="ev-list">
        <div><b>Kampus</b><span>Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto</span></div>
        <div><b>WhatsApp</b><span>+62 856-7300-519</span></div>
        <div><b>Program</b><span>Toddler 1–3 th · TPQ 3–13 th · Kindergarten 3–6 th</span></div>
        <div><b>PPDB</b><span>Kuota maksimal 15 murid per kelas</span></div>
        <div><b>Jam Belajar</b><span>Senin–Jumat, 07.30–11.00 WIB · gerbang dibuka 07.15</span></div>
      </div>
    </div>

  </div>
</div>

<div class="ft">
  <span><b>TK AL-MULTAZAM ISLAMIC MONTESSORI SCHOOL</b> &nbsp;·&nbsp; Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto</span>
  <span>+62 856-7300-519 &nbsp;·&nbsp; @almultazam.montessori &nbsp;·&nbsp; PPDB 2027/2028 dibuka</span>
</div>

</body></html>"""

HTML(string=HTML_DOC).write_pdf('/home/user/Kurikulum/Poster_Kalender_Akademik_2027_2028.pdf')
open('/home/user/website/kalender.html', 'w', encoding='utf-8').write(HTML_DOC)
print('saved poster')
