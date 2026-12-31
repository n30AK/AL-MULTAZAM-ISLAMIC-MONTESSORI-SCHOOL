#!/usr/bin/env python3
"""Halaman Biaya & Beasiswa untuk website Al-Multazam Montessori."""
import re, base64

src = open('/home/user/scripts/build_program_pages.py', encoding='utf-8').read()
CSS = re.search(r'CSS = """(.*?)"""', src, re.S).group(1)

LOGO = 'data:image/png;base64,' + base64.b64encode(
    open('/home/user/logo/logo_mark_192.png', 'rb').read()).decode()
LOGO_IMG = f'<img src="{LOGO}" alt="Logo Al-Multazam Montessori" style="width:38px;height:38px;border-radius:10px;display:block">'

# extra styles specific to pricing
EXTRA = """
.pkg { background:#fff; border:1px solid var(--line); border-radius:18px; padding:0; overflow:hidden; box-shadow:var(--shadow); display:flex; flex-direction:column; }
.pkg .top { background:var(--gs); padding:22px 24px 18px; border-bottom:1px solid var(--line); position:relative; }
.pkg.hi .top { background:var(--green); color:#fff; }
.pkg.hi .top h3 { color:#fff; }
.pkg.hi .top .age { color:#f2d477; }
.pkg.hi .top .fee { color:#fff; }
.pkg.hi .top .fee small { color:#bcd6cb; }
.pkg .top h3 { font-size:1.15rem; color:var(--green); margin-bottom:3px; }
.pkg .top .age { font-size:.7rem; letter-spacing:.11em; text-transform:uppercase; color:var(--gold); font-weight:800; margin-bottom:12px; }
.pkg .top .fee { font-size:1.5rem; font-weight:800; color:var(--green); line-height:1.1; }
.pkg .top .fee small { display:block; font-size:.72rem; font-weight:500; color:var(--muted); margin-top:3px; }
.pkg .body { padding:20px 24px 24px; }
.pkg table { width:100%; border-collapse:collapse; font-size:.85rem; }
.pkg table td { padding:8px 0; border-bottom:1px dashed var(--line); color:var(--ink); }
.pkg table td:last-child { text-align:right; font-weight:700; color:var(--green); white-space:nowrap; }
.pkg table tr:last-child td { border-bottom:0; }
.pkg .note { font-size:.76rem; color:var(--muted); margin-top:12px; line-height:1.5; }

.sch { display:grid; grid-template-columns:repeat(2,1fr); gap:18px; }
.sc { background:#fff; border:1px solid var(--line); border-left:4px solid var(--gold); border-radius:12px; padding:22px 24px; }
.sc b { display:block; color:var(--green); font-size:1rem; margin-bottom:4px; }
.sc .disc { font-size:.78rem; color:var(--gold); font-weight:800; letter-spacing:.05em; text-transform:uppercase; margin-bottom:8px; }
.sc p { font-size:.88rem; color:var(--muted); }
.sc ul { list-style:none; margin-top:10px; font-size:.84rem; color:var(--ink); display:grid; gap:5px; }
.sc ul li:before { content:"•"; color:var(--green2); font-weight:800; margin-right:7px; }

.steps3 { counter-reset:s; display:grid; grid-template-columns:repeat(3,1fr); gap:20px; }
.st3 { background:#fff; border:1px solid var(--line); border-radius:14px; padding:22px; position:relative; }
.st3:before { counter-increment:s; content:counter(s); position:absolute; top:-12px; left:22px; width:28px; height:28px;
  border-radius:50%; background:var(--green); color:#f2d477; font-weight:800; font-size:.82rem; display:grid; place-items:center; }
.st3 b { display:block; margin:8px 0 6px; color:var(--green); font-size:.95rem; }
.st3 p { font-size:.85rem; color:var(--muted); }

.warn { background:#fdf6e8; border:1px solid #e8d9b0; border-radius:12px; padding:20px 24px; font-size:.88rem; color:#6b5a20; line-height:1.6; }
.warn b { color:#8a6d14; }
"""

nav_items = [('index.html', 'Beranda', ''), ('toddler.html', 'Toddler', ''),
             ('tpq.html', 'TPQ', ''), ('kindergarten.html', 'Kindergarten', ''),
             ('biaya.html', 'Biaya', 'on'), ('index.html#ppdb', 'PPDB', '')]
MENU = ''.join(f'<a href="{h}"{(" class=" + chr(34) + c + chr(34)) if c else ""}>{t}</a>'
               for h, t, c in nav_items)

WA = 'https://wa.me/628567300519?text=Assalamu%27alaikum%2C%20saya%20ingin%20menanyakan%20biaya%20dan%20beasiswa%20Al-Multazam%20Montessori%20Mojokerto.'

HTML = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="{LOGO}">
<title>Biaya &amp; Beasiswa — Al-Multazam Montessori Mojokerto</title>
<meta name="description" content="Rincian biaya Toddler Class, TPQ Class, dan Kindergarten Al-Multazam Montessori Mojokerto, beserta skema beasiswa dan keringanan biaya.">
<style>{CSS}{EXTRA}</style>
</head>
<body>
<header>
  <div class="wrap nav">
    <a href="index.html" class="logo">{LOGO_IMG}
      <div><b>AL-MULTAZAM MONTESSORI</b><span>Mojokerto &middot; Islamic School</span></div>
    </a>
    <nav class="menu">{MENU}</nav>
    <a class="btn btn-p" href="index.html#ppdb">Daftar</a>
  </div>
</header>

<section class="hero">
  <div class="wrap">
    <div>
      <span class="pill">Transparan &middot; Tanpa Biaya Tersembunyi</span>
      <h1>Biaya &amp; <em style="font-style:normal;color:#f2d477">Beasiswa</em></h1>
      <p>Kami percaya orang tua berhak mengetahui seluruh biaya sejak awal. Tidak ada tambahan mendadak di tengah tahun ajaran. Dan bila biaya menjadi hambatan, ada jalur beasiswa yang bisa ditempuh.</p>
      <div class="row" style="justify-content:flex-start">
        <a class="btn btn-g" href="{WA}" target="_blank" rel="noopener">Tanya Biaya via WhatsApp →</a>
        <a class="btn btn-o" style="background:transparent;color:#fff;border-color:rgba(255,255,255,.5)" href="#beasiswa">Lihat Beasiswa</a>
      </div>
    </div>
    <div class="hcard">
      <h4>RINGKASAN BIAYA</h4>
      <dl>
        <div><dt>Toddler Class</dt><dd>Rp450.000 – Rp600.000 / bulan</dd></div>
        <div><dt>TPQ Class</dt><dd>Rp250.000 – Rp400.000 / bulan</dd></div>
        <div><dt>Kindergarten</dt><dd>Rp600.000 – Rp800.000 / bulan</dd></div>
        <div><dt>Uang Pendaftaran</dt><dd>Rp300.000 (sekali bayar)</dd></div>
        <div><dt>Diskon Saudara Kandung</dt><dd>Hingga 20%</dd></div>
        <div><dt>Sistem Pembayaran</dt><dd>Bulanan atau per semester</dd></div>
      </dl>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Rincian per Program</div>
      <h2>Tiga Program, Biaya yang Jelas</h2>
      <p>Angka berikut adalah acuan resmi tahun ajaran 2027/2028. Rincian final tercantum dalam brosur PPDB yang diberikan Account Executive.</p>
    </div>
    <div class="grid3">

      <div class="pkg">
        <div class="top">
          <h3>Toddler Class</h3>
          <div class="age">Usia 1–3 Tahun</div>
          <div class="fee">Rp450 – 600 rb<small>per bulan</small></div>
        </div>
        <div class="body">
          <table>
            <tr><td>Uang pendaftaran (sekali)</td><td>Rp300.000</td></tr>
            <tr><td>SPP bulanan</td><td>Rp450.000</td></tr>
            <tr><td>Starter kit</td><td>Rp250.000</td></tr>
            <tr><td>Fieldtrip bulanan</td><td>Termasuk</td></tr>
            <tr><td>Kelas home visit</td><td>+Rp100.000 / sesi</td></tr>
          </table>
          <p class="note">Tersedia paket 3 bulan dengan potongan 5%. Kelas online memiliki biaya lebih ringan, silakan tanyakan ke tim PPDB.</p>
        </div>
      </div>

      <div class="pkg">
        <div class="top">
          <h3>TPQ Class</h3>
          <div class="age">Usia 3–13 Tahun</div>
          <div class="fee">Rp250 – 400 rb<small>per bulan</small></div>
        </div>
        <div class="body">
          <table>
            <tr><td>Uang pendaftaran (sekali)</td><td>Rp150.000</td></tr>
            <tr><td>TPQ Kids / Teens (8x/bulan)</td><td>Rp250.000</td></tr>
            <tr><td>TPQ privat online (4x/bulan)</td><td>Rp300.000</td></tr>
            <tr><td>TPQ home visit (4x/bulan)</td><td>Rp400.000</td></tr>
            <tr><td>Kit Tilawati &amp; kartu setoran</td><td>Rp120.000</td></tr>
          </table>
          <p class="note">Pendaftaran dibuka setiap bulan. Tidak ada kontrak tahunan — orang tua dapat menghentikan kapan saja dengan pemberitahuan sebelumnya.</p>
        </div>
      </div>

      <div class="pkg hi">
        <div class="top">
          <h3>Kindergarten</h3>
          <div class="age">Usia 3–6 Tahun &middot; Ber-NPSN</div>
          <div class="fee">Rp600 – 800 rb<small>per bulan</small></div>
        </div>
        <div class="body">
          <table>
            <tr><td>Uang pendaftaran (sekali)</td><td>Rp300.000</td></tr>
            <tr><td>Uang pangkal (sekali)</td><td>Rp1.500.000</td></tr>
            <tr><td>SPP bulanan</td><td>Rp700.000</td></tr>
            <tr><td>Seragam &amp; atribut</td><td>Rp650.000</td></tr>
            <tr><td>Fieldtrip 17x / tahun</td><td>Termasuk</td></tr>
            <tr><td>Berenang / berkuda</td><td>+Rp150.000 / bulan</td></tr>
          </table>
          <p class="note">Uang pangkal dapat diangsur 3 kali. Potongan 5% untuk pembayaran SPP satu semester di muka.</p>
        </div>
      </div>

    </div>
  </div>
</section>

<section class="alt" id="beasiswa">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Beasiswa &amp; Keringanan</div>
      <h2>Empat Jalur Keringanan Biaya</h2>
      <p>Kami tidak ingin ada anak yang kehilangan kesempatan belajar karena keterbatasan biaya. Setiap pengajuan ditinjau secara adil dan rahasia.</p>
    </div>
    <div class="sch">

      <div class="sc">
        <div class="disc">Diskon 15–20%</div>
        <b>Beasiswa Saudara Kandung</b>
        <p>Untuk keluarga yang mendaftarkan lebih dari satu anak di Al-Multazam Montessori.</p>
        <ul>
          <li>Anak kedua mendapat potongan 15%</li>
          <li>Anak ketiga dan seterusnya 20%</li>
          <li>Berlaku untuk SPP, tidak berlaku uang pangkal</li>
        </ul>
      </div>

      <div class="sc">
        <div class="disc">Diskon 25–50%</div>
        <b>Beasiswa Tahfidz &amp; Prestasi</b>
        <p>Untuk anak yang menunjukkan capaian hafalan atau prestasi luar biasa.</p>
        <ul>
          <li>Hafal 5 surah pilihan: potongan 25%</li>
          <li>Juara lomba tingkat kabupaten: potongan 30%</li>
          <li>Hafal Juz 30 saat mendaftar: potongan hingga 50%</li>
          <li>Dievaluasi setiap semester</li>
        </ul>
      </div>

      <div class="sc">
        <div class="disc">Bantuan 30–100%</div>
        <b>Beasiswa Dhuafa &amp; Yatim</b>
        <p>Kuota terbatas setiap tahun untuk keluarga yang benar-benar membutuhkan.</p>
        <ul>
          <li>Maksimal 3 murid per tahun ajaran</li>
          <li>Wajib melampirkan surat keterangan tidak mampu</li>
          <li>Ditinjau langsung oleh Pengurus Yayasan</li>
          <li>Bersifat rahasia, tidak diumumkan ke kelas</li>
        </ul>
      </div>

      <div class="sc">
        <div class="disc">Diskon 10–30%</div>
        <b>Beasiswa Keluarga Al-Multazam</b>
        <p>Bagi keluarga pengajar, tenaga kependidikan, alumni, dan santri Al-Multazam.</p>
        <ul>
          <li>Anak tenaga pendidik: potongan 30%</li>
          <li>Anak alumni &amp; santri aktif pesantren: 20%</li>
          <li>Wali murid aktif program Tahsin for Parents: 10%</li>
        </ul>
      </div>

    </div>

    <div class="warn" style="margin-top:26px">
      <b>Cara mengajukan beasiswa:</b> sampaikan minat beasiswa saat menghubungi Account Executive → isi formulir pengajuan
      → lampirkan dokumen pendukung (rapor hafalan, piagam, atau surat keterangan) → wawancara singkat dengan Kepala Sekolah
      → keputusan dikeluarkan maksimal 7 hari kerja. Keputusan bersifat final dan tidak dipungut biaya apa pun.
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Cara Pembayaran</div>
      <h2>Tiga Langkah Sederhana</h2>
    </div>
    <div class="steps3">
      <div class="st3">
        <b>Daftar &amp; terima invoice</b>
        <p>Setelah pengumuman PPDB, orang tua menerima rincian tagihan resmi melalui WhatsApp beserta nomor rekening yayasan.</p>
      </div>
      <div class="st3">
        <b>Pilih metode bayar</b>
        <p>Transfer bank, QRIS, atau tunai di kantor sekolah. Bukti transfer dikirim ke Account Executive untuk dicatat.</p>
      </div>
      <div class="st3">
        <b>Terima kuitansi resmi</b>
        <p>Kuitansi bernomor diterbitkan setiap pembayaran dan disimpan dalam arsip keuangan sekolah. Rekap dikirim tiap awal semester.</p>
      </div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">FAQ Biaya</div>
      <h2>Pertanyaan yang Sering Diajukan</h2>
    </div>
    <div class="faq">
      <details open><summary>Apakah ada biaya tersembunyi sepanjang tahun?</summary><p>Tidak ada. Semua komponen biaya tercantum dalam brosur resmi PPDB. Biaya opsional seperti ekstrakurikuler berenang atau kelas home visit memang terpisah, tetapi selalu disampaikan di awal dan tidak wajib.</p></details>
      <details><summary>Bisakah uang pangkal diangsur?</summary><p>Bisa. Uang pangkal Kindergarten dapat diangsur maksimal tiga kali dalam tiga bulan pertama, tanpa bunga dan tanpa denda.</p></details>
      <details><summary>Bagaimana jika anak berhenti di tengah tahun?</summary><p>SPP dihitung secara proporsional sesuai bulan pemakaian. Uang pangkal dan uang pendaftaran tidak dapat dikembalikan karena sudah digunakan untuk pengadaan sarana dan proses seleksi.</p></details>
      <details><summary>Apakah beasiswa bisa digabung dengan diskon lain?</summary><p>Tidak. Sistem hanya menerapkan satu jenis keringanan dengan nilai tertinggi, kecuali untuk diskon saudara kandung yang dapat digabung dengan beasiswa tahfidz sesuai persetujuan yayasan.</p></details>
      <details><summary>Apakah harga bisa berubah tahun depan?</summary><p>Biaya dapat disesuaikan setiap tahun ajaran dengan pemberitahuan tertulis minimal tiga bulan sebelumnya. Murid yang sudah terdaftar mendapat perlindungan kenaikan maksimal 10% per tahun.</p></details>
      <details><summary>Apakah ada biaya pendaftaran ulang setiap tahun?</summary><p>Tidak ada. Biaya pendaftaran hanya dikenakan sekali saat masuk. Untuk kenaikan tingkat TK A ke TK B, tidak ada biaya tambahan.</p></details>
    </div>
  </div>
</section>

<section class="cta">
  <div class="wrap">
    <h2>Butuh Simulasi Biaya untuk Anak Anda?</h2>
    <p>Tim PPDB kami dapat menghitungkan total biaya tahun pertama, termasuk kemungkinan keringanan yang bisa Anda dapatkan.</p>
    <div class="row">
      <a class="btn btn-g" href="{WA}" target="_blank" rel="noopener">Minta Simulasi Biaya →</a>
      <a class="btn btn-o" style="background:transparent;color:#fff;border-color:rgba(255,255,255,.5)" href="index.html#ppdb">Isi Formulir PPDB</a>
    </div>
  </div>
</section>

<footer>
  <div class="wrap">
    <div class="fg">
      <div>
        <b style="color:#fff;display:block;font-size:.95rem">AL-MULTAZAM MONTESSORI</b>
        <span style="font-size:.66rem;letter-spacing:.16em;text-transform:uppercase;color:#8fb0a5">Mojokerto &middot; Islamic School</span>
        <p style="color:#8fb0a5;font-size:.83rem;margin-top:12px">Sekolah Islam berbasis Montessori di bawah Yayasan Pendidikan Islam Al-Multazam Mojokerto, sejak 1994.</p>
      </div>
      <div>
        <h4>Program</h4>
        <ul>
          <li><a href="toddler.html">Toddler Class</a></li>
          <li><a href="tpq.html">TPQ Class</a></li>
          <li><a href="kindergarten.html">Kindergarten</a></li>
          <li><a href="biaya.html">Biaya &amp; Beasiswa</a></li>
        </ul>
      </div>
      <div>
        <h4>Kontak</h4>
        <ul>
          <li>Jl. Raya Kepuhanyar No. 24<br>Mojoanyar, Mojokerto</li>
          <li>+62 856-7300-519</li>
          <li>Instagram @almultazam.montessori</li>
        </ul>
      </div>
    </div>
    <div class="fb">
      <span>&copy; 2026 Al-Multazam Montessori Mojokerto. Prototype website.</span>
      <span>Bernaung di bawah YPI Al-Multazam Mojokerto</span>
    </div>
  </div>
</footer>

<a class="wa" href="{WA}" target="_blank" rel="noopener">💬 <span>WhatsApp</span></a>
</body>
</html>"""

open('/home/user/website/biaya.html', 'w', encoding='utf-8').write(HTML)
print('wrote biaya.html', len(HTML))
