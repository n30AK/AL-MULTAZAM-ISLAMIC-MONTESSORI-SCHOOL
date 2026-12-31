#!/usr/bin/env python3
"""Brosur PPDB 2 halaman A4 — Al-Multazam Islamic Montessori School Mojokerto."""
import base64, io, qrcode
from weasyprint import HTML

# --- QR code as data URI
img = qrcode.make('https://wa.me/628567300519', box_size=12, border=1)
buf = io.BytesIO(); img.save(buf, format='PNG')
QR = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

LOGO_URI = 'data:image/png;base64,' + base64.b64encode(
    open('/home/user/logo/logo_mark_512.png', 'rb').read()).decode()
LOGO_SVG = f'<img class="logoimg" src="{LOGO_URI}" alt="Logo Al-Multazam Montessori">'

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "DejaVu Sans", sans-serif; color: #22312b; -webkit-font-smoothing: antialiased; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; background: #fdfbf6; }
.page:last-child { page-break-after: auto; }

/* ---------- PAGE 1 ---------- */
.p1-top { background: linear-gradient(150deg,#0f4d3a 0%,#15603f 60%,#1a6b52 100%); color:#fff; padding: 9mm 14mm 10mm; position: relative; }
.p1-top:after { content:""; position:absolute; width:150mm; height:150mm; border-radius:50%; right:-55mm; top:-70mm;
  background: radial-gradient(circle, rgba(201,162,39,.26), transparent 62%); }
.brandline { display:flex; align-items:center; gap:4mm; position:relative; z-index:2; }
.brandline .txt b { display:block; font-size:8.4pt; letter-spacing:.13em; }
.brandline .txt span { display:block; font-size:6pt; letter-spacing:.22em; color:#a9c7bc; text-transform:uppercase; margin-top:.6mm; }
.tag { display:inline-block; margin-top:5mm; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.3);
  padding:1.4mm 4mm; border-radius:20mm; font-size:6pt; letter-spacing:.18em; text-transform:uppercase; font-weight:bold; color:#f6e7b5; position:relative; z-index:2; }
.p1-top h1 { font-size:24pt; line-height:1.08; font-weight:bold; margin-top:4mm; letter-spacing:-.02em; position:relative; z-index:2; }
.p1-top h1 em { font-style:normal; color:#f2d477; }
.p1-top .lead { font-size:8.6pt; color:#d9e9e2; margin-top:3.5mm; max-width:132mm; line-height:1.55; position:relative; z-index:2; }

.strip { display:flex; background:#c9a227; color:#2b2200; }
.strip div { flex:1; text-align:center; padding:3mm 1mm; border-right:1px solid rgba(0,0,0,.12); }
.strip div:last-child { border-right:0; }
.strip b { display:block; font-size:13pt; font-weight:bold; line-height:1; }
.strip span { display:block; font-size:5.6pt; letter-spacing:.09em; text-transform:uppercase; margin-top:1.2mm; }

.p1-body { padding: 6.5mm 14mm 0; }
.sect-label { font-size:6pt; letter-spacing:.2em; text-transform:uppercase; color:#9a7a14; font-weight:bold; margin-bottom:2.5mm; }
h2 { font-size:14pt; color:#0f4d3a; letter-spacing:-.01em; line-height:1.2; }

.progs { display:flex; gap:4mm; margin-top:5mm; }
.prog { flex:1; background:#fff; border:1px solid #e2ded4; border-radius:4mm; padding:4.2mm 4.2mm; position:relative; }
.prog.hi { border:1.4px solid #c9a227; }
.prog .badge { position:absolute; top:-2.4mm; right:4mm; background:#c9a227; color:#2b2200; font-size:5.2pt;
  font-weight:bold; letter-spacing:.09em; padding:.9mm 2.4mm; border-radius:10mm; }
.prog .icon { font-size:12pt; margin-bottom:2mm; }
.prog h3 { font-size:9.4pt; color:#0f4d3a; }
.prog .age { font-size:5.8pt; letter-spacing:.1em; text-transform:uppercase; color:#9a7a14; font-weight:bold; margin:1mm 0 2.5mm; }
.prog ul { list-style:none; font-size:6.9pt; color:#5f7168; line-height:1.65; }
.prog ul li:before { content:"·"; color:#1a6b52; font-weight:bold; margin-right:1.4mm; }
.prog .price { margin-top:3.5mm; padding-top:2.5mm; border-top:1px dashed #e2ded4; font-size:9pt; font-weight:bold; color:#0f4d3a; }
.prog .price small { display:block; font-size:5.4pt; font-weight:normal; color:#5f7168; letter-spacing:.04em; }

.stars { margin-top:5mm; }
.stars-grid { display:flex; flex-wrap:wrap; gap:2.6mm; margin-top:3.5mm; }
.star { width:42.6mm; background:#e8f2ed; border-radius:2.4mm; padding:3.2mm 2mm; text-align:center; }
.star b { display:block; font-size:7pt; color:#0f4d3a; line-height:1.2; }
.star span { display:block; font-size:5.6pt; color:#5f7168; margin-top:.8mm; line-height:1.25; }


.trust { display:flex; gap:4mm; margin-top:4.5mm; }
.trust .t { flex:1; background:#fff; border:1px solid #e2ded4; border-radius:3mm; padding:4mm; }
.trust .t .ic { font-size:11pt; margin-bottom:1.6mm; }
.trust .t b { display:block; font-size:7.4pt; color:#0f4d3a; margin-bottom:1mm; }
.trust .t span { font-size:6.4pt; color:#5f7168; line-height:1.45; }

.faq2 { display:flex; gap:8mm; margin-top:2mm; }
.faq2 .q { flex:1; }
.faq2 .q b { display:block; font-size:7.4pt; color:#0f4d3a; margin-bottom:.9mm; }
.faq2 .q span { font-size:6.5pt; color:#5f7168; line-height:1.5; }
.faq2 .q { margin-bottom:3.4mm; }


.contact { display:flex; gap:0; margin-top:7mm; background:#0f4d3a; border-radius:3mm; overflow:hidden; }
.contact .c { flex:1; padding:5mm 5mm; color:#fff; border-right:1px solid rgba(255,255,255,.14); }
.contact .c:last-child { border-right:0; }
.contact .c .ic { font-size:11pt; margin-bottom:2mm; }
.contact .c b { display:block; font-size:6pt; letter-spacing:.16em; text-transform:uppercase; color:#f2d477; margin-bottom:1.4mm; }
.contact .c span { display:block; font-size:6.8pt; color:#d9e9e2; line-height:1.5; }
.contact .c strong { color:#fff; font-size:8pt; display:block; margin-bottom:.6mm; }


.logoimg { width:14mm; height:14mm; border-radius:2.6mm; display:block; }
.p2-head .logoimg { width:12mm; height:12mm; border-radius:2.2mm; }

.p1-foot { position:absolute; bottom:0; left:0; right:0; background:#0b3a2c; color:#b9cec6;
  padding:4.5mm 14mm; display:flex; align-items:center; gap:5mm; font-size:7pt; }
.p1-foot .qr { width:17mm; height:17mm; background:#fff; padding:1.1mm; border-radius:1.6mm; }
.p1-foot .qr img { width:100%; height:100%; }
.p1-foot b { color:#f2d477; display:block; font-size:7.6pt; margin-bottom:.8mm; }
.p1-foot .right { margin-left:auto; text-align:right; line-height:1.6; }

/* ---------- PAGE 2 ---------- */
.p2-head { background:#0f4d3a; color:#fff; padding:9mm 14mm; display:flex; align-items:center; justify-content:space-between; }
.p2-head h2 { color:#fff; font-size:13.4pt; white-space:nowrap; }
.p2-head p { font-size:7pt; color:#a9c7bc; letter-spacing:.14em; text-transform:uppercase; margin-top:1mm; }
.p2-head .mark { font-size:6pt; letter-spacing:.2em; color:#f2d477; text-transform:uppercase; }

.p2-body { padding:8mm 14mm 0; }
.split { display:flex; gap:8mm; }
.col { flex:1; }

.day { margin-top:3mm; }
.day-row { display:flex; gap:3mm; font-size:7pt; padding:1.5mm 0; border-bottom:1px solid #eeeade; }
.day-row:last-child { border-bottom:0; }
.day-row .t { flex:0 0 13mm; font-weight:bold; color:#0f4d3a; }
.day-row .d { flex:1; color:#5f7168; }
.day-row .d b { color:#22312b; }

.checks { list-style:none; margin-top:3mm; }
.checks li { font-size:7.2pt; display:flex; gap:2.4mm; margin-bottom:2.2mm; line-height:1.45; }
.checks li .tick { flex:0 0 3.4mm; height:3.4mm; border-radius:50%; background:#0f4d3a; color:#f2d477;
  font-size:4.6pt; text-align:center; line-height:3.4mm; font-weight:bold; margin-top:.4mm; }

.ttl { font-size:7.6pt; font-weight:bold; color:#0f4d3a; margin-top:6mm; padding-bottom:1.4mm; border-bottom:1.4px solid #c9a227; }

.steps { margin-top:3.5mm; }
.step { display:flex; gap:3mm; margin-bottom:2.6mm; font-size:7pt; }
.step .n { flex:0 0 5.4mm; height:5.4mm; border-radius:50%; background:#c9a227; color:#2b2200; text-align:center;
  line-height:5.4mm; font-weight:bold; font-size:6.6pt; }
.step .c b { display:block; color:#22312b; margin-bottom:.4mm; }
.step .c span { color:#5f7168; line-height:1.4; }

.quote { background:#f7efd6; border-left:2.4mm solid #c9a227; padding:3.5mm 4mm; margin-top:6mm; font-size:7pt; line-height:1.55; }
.quote i { display:block; color:#22312b; font-style:italic; }
.quote b { display:block; margin-top:1.6mm; font-size:6.4pt; color:#9a7a14; }

.cta2 { position:absolute; bottom:0; left:0; right:0; }
.cta2 .in { background:#c9a227; color:#2b2200; padding:4.5mm 14mm; display:flex; align-items:center; justify-content:space-between; }
.cta2 .in b { font-size:10pt; }
.cta2 .in span { display:block; font-size:6.4pt; margin-top:.6mm; }
.cta2 .in .box { background:#0f4d3a; color:#fff; padding:2.6mm 6mm; border-radius:20mm; font-size:8pt; font-weight:bold; }
.cta2 .bar { background:#0b3a2c; color:#8fb0a5; padding:2.6mm 14mm; display:flex; justify-content:space-between; font-size:5.8pt; }
"""

HTML_DOC = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<!-- ================= PAGE 1 ================= -->
<div class="page">
  <div class="p1-top">
    <div class="brandline">
      {LOGO_SVG}
      <div class="txt"><b>AL-MULTAZAM MONTESSORI</b><span>Mojokerto &middot; Islamic School</span></div>
    </div>
    <div class="tag">Penerimaan Murid Baru 2027/2028</div>
    <h1>Where Sholih &amp;<br><em>Sholihah</em> Begin</h1>
    <p class="lead">Sekolah Islam berbasis Montessori di bawah Yayasan Pendidikan Islam Al-Multazam Mojokerto —
      lembaga yang mendidik sejak 1994. Kurikulum Qur'an &amp; Sunnah, metode Montessori, untuk usia 1 hingga 13 tahun.</p>
  </div>

  <div class="strip">
    <div><b>1994</b><span>Yayasan Berdiri</span></div>
    <div><b>3</b><span>Program Usia</span></div>
    <div><b>8</b><span>Stars Program</span></div>
    <div><b>15</b><span>Murid Maks/Kelas</span></div>
    <div><b>17</b><span>Fieldtrip/Tahun</span></div>
  </div>

  <div class="p1-body">
    <div class="sect-label">Pilihan Program</div>
    <h2>Tiga Program, Satu Tujuan</h2>

    <div class="progs">
      <div class="prog">
        <div class="icon">🧸</div>
        <h3>Toddler Class</h3>
        <div class="age">Usia 1–3 Tahun</div>
        <ul>
          <li>60 menit, 4x sebulan</li>
          <li>Maks 10 anak, 2 ustadzah</li>
          <li>Fieldtrip setiap bulan</li>
          <li>Offline, online, home visit</li>
        </ul>
        <div class="price">Rp450–600 rb<small>per bulan</small></div>
      </div>
      <div class="prog">
        <div class="icon">📖</div>
        <h3>TPQ Class</h3>
        <div class="age">Usia 3–13 Tahun</div>
        <ul>
          <li>TPQ Kids &amp; TPQ Teens</li>
          <li>8x pertemuan sebulan</li>
          <li>Tahsin Tilawati level 1–6</li>
          <li>Pendaftaran tiap bulan</li>
        </ul>
        <div class="price">Rp250–400 rb<small>per bulan</small></div>
      </div>
      <div class="prog hi">
        <div class="badge">TERFAVORIT</div>
        <div class="icon">🎓</div>
        <h3>Kindergarten</h3>
        <div class="age">Usia 3–6 Tahun</div>
        <ul>
          <li>Kelas formal ber-NPSN</li>
          <li>Maks 15 murid per kelas</li>
          <li>Vertical Grouping</li>
          <li>Berenang &amp; berkuda</li>
        </ul>
        <div class="price">Rp600–800 rb<small>per bulan</small></div>
      </div>
    </div>

    <div class="stars">
      <div class="sect-label">Kurikulum Inti</div>
      <h2>8 Stars Program</h2>
      <div class="stars-grid">
        <div class="star"><b>Tauhid</b><span>Mengenal Allah</span></div>
        <div class="star"><b>Adab</b><span>Akhlak rabbani</span></div>
        <div class="star"><b>Fiqih</b><span>Ibadah harian</span></div>
        <div class="star"><b>Sirah</b><span>Kisah teladan</span></div>
        <div class="star"><b>Tahsin</b><span>Tilawati</span></div>
        <div class="star"><b>Tahfidz</b><span>Juz 'Amma</span></div>
        <div class="star"><b>Trilingual</b><span>ID · EN · AR</span></div>
        <div class="star"><b>Montessori</b><span>5 area</span></div>
      </div>
    </div>

    <div class="trust">
      <div class="t">
        <div class="ic">🕌</div>
        <b>Bernaung di bawah pesantren</b>
        <span>YPI Al-Multazam Mojokerto, mendidik sejak 25 September 1994.</span>
      </div>
      <div class="t">
        <div class="ic">🧩</div>
        <b>Montessori sungguhan</b>
        <span>Aparatus lengkap lima area, ustadzah bersertifikat, rasio 10:2.</span>
      </div>
      <div class="t">
        <div class="ic">👨‍👩‍👧</div>
        <b>Orang tua tetap terlibat</b>
        <span>CCTV setiap kelas, laporan harian, Tahsin for Parents gratis.</span>
      </div>
    </div>
  </div>

  <div class="p1-foot">
    <div class="qr"><img src="{QR}"></div>
    <div>
      <b>Scan untuk langsung chat WhatsApp</b>
      Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto, Jawa Timur
    </div>
    <div class="right">
      <b>+62 856-7300-519</b>
      @almultazam.montessori
    </div>
  </div>
</div>

<!-- ================= PAGE 2 ================= -->
<div class="page">
  <div class="p2-head">
    <div>
      <div class="mark">Al-Multazam Montessori</div>
      <h2>Satu Hari di Kelas Kami</h2>
      <p>Alur pembelajaran harian</p>
    </div>
    {LOGO_SVG}
  </div>

  <div class="p2-body">
    <div class="split">
      <div class="col">
        <div class="day">
          <div class="day-row"><div class="t">07.30</div><div class="d"><b>Opening &amp; Circle Time</b> — doa, salam, hafalan, hijaiyah</div></div>
          <div class="day-row"><div class="t">07.45</div><div class="d"><b>My Morning Habit</b> — wudhu, sholat Dhuha, Tahsin, Tahfidz</div></div>
          <div class="day-row"><div class="t">08.30</div><div class="d"><b>Montessori Time</b> — Practical Life &amp; Sensorial</div></div>
          <div class="day-row"><div class="t">09.15</div><div class="d"><b>Language, Math &amp; Culture</b> — literasi, berhitung, dunia</div></div>
          <div class="day-row"><div class="t">10.00</div><div class="d"><b>Snack Time</b> — adab makan, doa, membereskan sendiri</div></div>
          <div class="day-row"><div class="t">10.30</div><div class="d"><b>Class Project</b> — projek pekan &amp; eksperimen</div></div>
          <div class="day-row"><div class="t">10.50</div><div class="d"><b>Closing</b> — refleksi, doa penutup, penjemputan</div></div>
        </div>

        <div class="ttl">Mengapa Montessori?</div>
        <ul class="checks">
          <li><span class="tick">✓</span><div><b>Belajar dari pengalaman.</b> Anak menyentuh, mencoba, dan menyimpulkan sendiri — bukan sekadar mendengar.</div></li>
          <li><span class="tick">✓</span><div><b>Kemandirian sejak dini.</b> Area Practical Life melatih anak mengurus dirinya sendiri.</div></li>
          <li><span class="tick">✓</span><div><b>Kelas campur usia.</b> Yang kecil belajar dari yang besar; yang besar belajar memimpin.</div></li>
          <li><span class="tick">✓</span><div><b>Sesuai tahap anak.</b> Ustadzah mengamati, bukan menyeragamkan.</div></li>
        </ul>

        <div class="quote">
          <i>"Anak saya yang tadinya susah lepas dari HP sekarang setiap pagi minta wudhu dan sholat Dhuha sendiri."</i>
          <b>— Wali murid Kindergarten</b>
        </div>
      </div>

      <div class="col">
        <div class="ttl" style="margin-top:0">Alur Pendaftaran</div>
        <div class="steps">
          <div class="step"><div class="n">1</div><div class="c"><b>Hubungi Account Executive</b><span>Chat WhatsApp kami untuk informasi brosur dan biaya.</span></div></div>
          <div class="step"><div class="n">2</div><div class="c"><b>Jadwal Sekolah Survey</b><span>Datang melihat kelas, bertemu ustadzah, dan bertanya langsung.</span></div></div>
          <div class="step"><div class="n">3</div><div class="c"><b>Observasi Kesiapan Belajar</b><span>Bukan tes akademik. Kami mengenal anak Anda lebih dulu.</span></div></div>
          <div class="step"><div class="n">4</div><div class="c"><b>Pengumuman &amp; Daftar Ulang</b><span>Kuota maksimal 15 murid per kelas, diprioritaskan pendaftar awal.</span></div></div>
          <div class="step"><div class="n">5</div><div class="c"><b>Hari Pertama Sekolah</b><span>Orang tua mendapat laporan harian melalui WhatsApp.</span></div></div>
        </div>

        <div class="ttl">Fasilitas &amp; Layanan Orang Tua</div>
        <ul class="checks">
          <li><span class="tick">✓</span><div>CCTV di setiap kelas</div></li>
          <li><span class="tick">✓</span><div>Aparatus Montessori lima area</div></li>
          <li><span class="tick">✓</span><div>Musholla &amp; area wudhu anak</div></li>
          <li><span class="tick">✓</span><div>Outdoor playground &amp; mini library</div></li>
          <li><span class="tick">✓</span><div>Tahsin for Parents — gratis</div></li>
          <li><span class="tick">✓</span><div>Webinar parenting Islam bulanan</div></li>
          <li><span class="tick">✓</span><div>One-on-one ustadzah &amp; orang tua</div></li>
        </ul>

        <div class="quote" style="background:#e8f2ed;border-left-color:#0f4d3a">
          <i><b style="display:block;font-style:normal;font-size:8pt;color:#0f4d3a;margin-bottom:1mm">Bernaung di bawah YPI Al-Multazam</b>
          Didirikan 25 September 1994 oleh KH. Makinuddin Qomari. Telah mengelola TK, MTs, SMA, asrama santri putra,
          program Tahsin &amp; Tahfidz, serta Madrasah Diniyah lebih dari tiga dekade.</i>
        </div>
      </div>
    </div>

    <div class="ttl">Pertanyaan yang Sering Diajukan</div>
    <div class="faq2">
      <div>
        <div class="q"><b>Usia minimal masuk Kindergarten?</b><span>3 tahun 8 bulan pada bulan Juli tahun ajaran berjalan.</span></div>
        <div class="q"><b>Apakah harus sudah bisa membaca?</b><span>Tidak. Montessori mengajarkan literasi bertahap dari bunyi huruf hingga menulis mandiri.</span></div>
      </div>
      <div>
        <div class="q"><b>Bisa ikut dari luar kota?</b><span>Bisa. TPQ Class dan Toddler Class tersedia secara online dengan jadwal fleksibel.</span></div>
        <div class="q"><b>Ada potongan biaya?</b><span>Tersedia keringanan untuk saudara kandung dan keluarga Al-Multazam. Tanyakan ke tim PPDB.</span></div>
      </div>
    </div>

    <div class="contact">
      <div class="c">
        <div class="ic">📍</div>
        <b>Kampus</b>
        <strong>Al-Multazam Montessori</strong>
        <span>Jl. Raya Kepuhanyar No. 24<br>Mojoanyar, Mojokerto, Jawa Timur</span>
      </div>
      <div class="c">
        <div class="ic">💬</div>
        <b>Hubungi Kami</b>
        <strong>+62 856-7300-519</strong>
        <span>WhatsApp Account Executive<br>Senin–Sabtu, 08.00–16.00 WIB</span>
      </div>
      <div class="c">
        <div class="ic">📸</div>
        <b>Ikuti Kami</b>
        <strong>@almultazam.montessori</strong>
        <span>Instagram &amp; TikTok<br>Kegiatan kelas &amp; parenting Islam</span>
      </div>
    </div>
  </div>

  <div class="cta2">
    <div class="in">
      <div>
        <b>Kuota terbatas — amankan sekarang</b>
        <span>Pendaftaran dibuka untuk tahun ajaran 2027/2028</span>
      </div>
      <div class="box">Chat WhatsApp →</div>
    </div>
    <div class="bar">
      <span>Al-Multazam Montessori Mojokerto · Prototype brosur</span>
      <span>Bernaung di bawah YPI Al-Multazam Mojokerto</span>
    </div>
  </div>
</div>

</body></html>"""

HTML(string=HTML_DOC).write_pdf('/home/user/Brosur_PPDB_AlMultazam_Montessori.pdf')
open('/home/user/website/brosur.html','w',encoding='utf-8').write(HTML_DOC)
print('saved brochure pdf + html')
