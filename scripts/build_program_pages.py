#!/usr/bin/env python3
"""Generate standalone per-program pages for Al-Multazam Montessori website."""
import os

OUT = '/home/user/website'

CSS = """
:root{--green:#0f4d3a;--green2:#1a6b52;--gs:#e8f2ed;--gold:#c9a227;--golds:#f7efd6;
--cream:#fdfbf6;--ink:#22312b;--muted:#5f7168;--line:#e2ded4;--shadow:0 10px 30px rgba(15,77,58,.10)}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Segoe UI",system-ui,-apple-system,Arial,sans-serif;color:var(--ink);background:var(--cream);line-height:1.65}
a{color:inherit;text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:0 22px}
header{position:sticky;top:0;z-index:50;background:rgba(253,251,246,.95);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;justify-content:space-between;height:70px;gap:16px}
.logo{display:flex;align-items:center;gap:10px}
.logo b{display:block;font-size:.9rem;letter-spacing:.06em;color:var(--green);line-height:1.15}
.logo span{font-size:.62rem;letter-spacing:.15em;color:var(--muted);text-transform:uppercase}
.menu{display:flex;gap:22px;font-size:.86rem;font-weight:600;color:var(--muted)}
.menu a:hover,.menu a.on{color:var(--green)}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 22px;border-radius:999px;font-weight:700;font-size:.87rem;transition:.2s;border:2px solid transparent}
.btn-p{background:var(--green);color:#fff}.btn-p:hover{background:var(--green2);transform:translateY(-2px)}
.btn-g{background:var(--gold);color:#2b2200}.btn-g:hover{filter:brightness(1.08);transform:translateY(-2px)}
.btn-o{border-color:var(--green);color:var(--green);background:#fff}
.hero{background:linear-gradient(160deg,#0f4d3a,#1a6b52);color:#fff;position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1.5px,transparent 1.5px);background-size:24px 24px}
.hero .wrap{position:relative;z-index:2;padding:60px 22px 66px;display:grid;grid-template-columns:1.1fr .9fr;gap:44px;align-items:center}
.pill{display:inline-block;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);padding:6px 15px;border-radius:999px;font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;font-weight:800;color:#f6e7b5}
.hero h1{font-size:clamp(1.8rem,3.8vw,2.8rem);line-height:1.12;margin:18px 0 10px;font-weight:800;letter-spacing:-.02em}
.hero p{color:#d9e9e2;font-size:1rem;max-width:470px;margin-bottom:24px}
.hcard{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.22);border-radius:20px;padding:24px}
.hcard h4{color:#f6e7b5;font-size:.78rem;letter-spacing:.12em;margin-bottom:14px}
.hcard dl{display:grid;gap:11px}
.hcard dt{font-size:.72rem;color:#a9c7bc;letter-spacing:.06em;text-transform:uppercase}
.hcard dd{font-size:.92rem;color:#fff;font-weight:600;margin:0}
section{padding:62px 0}
.alt{background:var(--gs)}
.head{text-align:center;max-width:640px;margin:0 auto 40px}
.eyebrow{font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);font-weight:800;margin-bottom:10px}
h2{font-size:clamp(1.45rem,2.7vw,2rem);line-height:1.22;color:var(--green);letter-spacing:-.01em}
.head p{color:var(--muted);margin-top:12px;font-size:.95rem}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.box{background:#fff;border:1px solid var(--line);border-radius:16px;padding:24px;box-shadow:var(--shadow)}
.box .ic{font-size:1.5rem;margin-bottom:12px}
.box b{color:var(--green);display:block;margin-bottom:6px;font-size:1rem}
.box p{color:var(--muted);font-size:.88rem}
.split{display:grid;grid-template-columns:1fr 1fr;gap:46px;align-items:start}
.flow{display:grid;gap:0}
.fl{display:grid;grid-template-columns:78px 26px 1fr;gap:14px}
.fl .t{font-weight:800;color:var(--green);font-size:.84rem;text-align:right;padding-top:2px}
.fl .d{width:13px;height:13px;border-radius:50%;background:var(--gold);margin:5px auto 0;position:relative}
.fl:not(:last-child) .d:after{content:"";position:absolute;top:15px;left:5px;width:2px;height:calc(100% + 32px);background:var(--line)}
.fl .x{padding-bottom:20px}
.fl .x b{display:block;font-size:.93rem}
.fl .x span{font-size:.82rem;color:var(--muted)}
.chk{list-style:none;display:grid;gap:13px;margin-top:20px}
.chk li{display:flex;gap:12px;font-size:.9rem;align-items:flex-start}
.chk .tk{flex:0 0 22px;width:22px;height:22px;border-radius:50%;background:var(--green);color:#f2d477;display:grid;place-items:center;font-size:.66rem;margin-top:2px}
.tbl{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;box-shadow:var(--shadow);font-size:.88rem}
.tbl th{background:var(--green);color:#fff;text-align:left;padding:13px 16px;font-size:.8rem;letter-spacing:.05em}
.tbl td{padding:12px 16px;border-bottom:1px solid var(--line);color:var(--ink)}
.tbl tr:nth-child(even) td{background:#f7faf8}
.faq{max-width:720px;margin:0 auto}
details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin-bottom:11px}
details[open]{border-color:#c8dcd2}
summary{cursor:pointer;font-weight:700;color:var(--green);font-size:.91rem;list-style:none;display:flex;justify-content:space-between;gap:12px}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";color:var(--gold);font-weight:800;font-size:1.15rem;line-height:1}
details[open] summary:after{content:"\2212"}
details p{margin-top:10px;color:var(--muted);font-size:.88rem}
.cta{background:linear-gradient(150deg,#0f4d3a,#1a6b52);color:#fff;text-align:center}
.cta h2{color:#fff}.cta p{color:#d9e9e2;max-width:520px;margin:14px auto 26px}
.row{display:flex;gap:12px;justify-content:center;flex-wrap:wrap}
footer{background:#0b3a2c;color:#b9cec6;padding:44px 0 22px;font-size:.85rem}
.fg{display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:30px;padding-bottom:30px}
footer h4{color:#f2d477;font-size:.74rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:12px}
footer ul{list-style:none;display:grid;gap:7px}
footer a:hover{color:#fff}
.fb{border-top:1px solid rgba(255,255,255,.12);padding-top:16px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:.76rem;color:#8fb0a5}
.wa{position:fixed;right:18px;bottom:20px;z-index:60;background:#25d366;color:#0b3a2c;font-weight:800;font-size:.85rem;padding:13px 19px;border-radius:999px;box-shadow:0 8px 22px rgba(37,211,102,.4)}
@media(max-width:860px){
.hero .wrap{grid-template-columns:1fr;padding:44px 22px 52px}
.grid3{grid-template-columns:1fr}.split{grid-template-columns:1fr;gap:30px}
.menu{display:none}.fg{grid-template-columns:1fr}
section{padding:46px 0}.tbl{font-size:.8rem}
}
"""

LOGO = """<svg width="38" height="38" viewBox="0 0 48 48" aria-hidden="true">
<rect x="1" y="1" width="46" height="46" rx="12" fill="#0f4d3a"/>
<path d="M24 9l3.2 7.2h-6.4L24 9z" fill="#c9a227"/>
<path d="M13 22c0-3 2.4-5.4 5.4-5.4h11.2c3 0 5.4 2.4 5.4 5.4v13H13V22z" fill="#f7efd6"/>
<path d="M18.5 40V27.5a5.5 5.5 0 0 1 11 0V40" fill="#0f4d3a"/>
<path d="M24 35v5" stroke="#c9a227" stroke-width="2.4"/>
<circle cx="29.5" cy="31" r="1.6" fill="#c9a227"/></svg>"""

WA_ICON = """<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.46 1.32 4.96L2 22l5.25-1.38c1.45.79 3.08 1.21 4.79 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2zm5.8 14.03c-.24.67-1.4 1.28-1.93 1.33-.53.05-1.03.24-3.48-.72-2.96-1.16-4.83-4.22-4.98-4.42-.15-.2-1.18-1.57-1.18-3s.75-2.13 1.02-2.42c.27-.29.59-.37.79-.37h.56c.18 0 .42-.03.65.51.24.58.81 1.98.88 2.12.07.15.12.32.02.51-.1.2-.15.32-.3.49-.15.17-.31.39-.44.52-.15.15-.3.31-.13.6.17.29.75 1.23 1.6 1.99 1.1.98 2.03 1.28 2.32 1.43.29.15.46.12.63-.07.17-.2.73-.85.93-1.14.2-.29.39-.24.66-.15.27.1 1.7.8 1.99.95.29.15.48.22.55.34.07.13.07.75-.17 1.42z"/></svg>"""


def page(filename, active, title, desc, hero, body):
    nav_items = [('index.html', 'Beranda', ''), ('toddler.html', 'Toddler', 'toddler'),
                 ('tpq.html', 'TPQ', 'tpq'), ('kindergarten.html', 'Kindergarten', 'kindergarten'),
                 ('index.html#fasilitas', 'Fasilitas', ''), ('index.html#ppdb', 'PPDB', '')]
    menu = '\n'.join(
        f'      <a href="{h}"{" class=\"on\"" if a == active else ""}>{t}</a>'
        for h, t, a in nav_items)
    wa_text = f'Assalamu%27alaikum%2C%20saya%20ingin%20informasi%20program%20{title}%20di%20Al-Multazam%20Montessori%20Mojokerto.'
    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Al-Multazam Montessori Mojokerto</title>
<meta name="description" content="{desc}">
<style>{CSS}</style>
</head>
<body>
<header>
  <div class="wrap nav">
    <a href="index.html" class="logo">{LOGO}
      <div><b>AL-MULTAZAM MONTESSORI</b><span>Mojokerto &middot; Islamic School</span></div>
    </a>
    <nav class="menu">
{menu}
    </nav>
    <a class="btn btn-p" href="index.html#ppdb">Daftar</a>
  </div>
</header>

<section class="hero">
  <div class="wrap">
    <div>
      <span class="pill">{hero['pill']}</span>
      <h1>{hero['h1']}</h1>
      <p>{hero['p']}</p>
      <div class="row" style="justify-content:flex-start">
        <a class="btn btn-g" href="https://wa.me/628567300519?text={wa_text}" target="_blank" rel="noopener">Tanya via WhatsApp →</a>
        <a class="btn btn-o" style="background:transparent;color:#fff;border-color:rgba(255,255,255,.5)" href="index.html#ppdb">Formulir PPDB</a>
      </div>
    </div>
    <div class="hcard">
      <h4>SEKILAS PROGRAM</h4>
      <dl>
{''.join(f'        <div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in hero['facts'])}
      </dl>
    </div>
  </div>
</section>

{body}

<section class="cta">
  <div class="wrap">
    <h2>Amankan Kursi Si Kecil Sekarang</h2>
    <p>Kuota setiap kelas terbatas. Konsultasikan kebutuhan anak Anda dengan tim PPDB kami — gratis, tanpa komitmen.</p>
    <div class="row">
      <a class="btn btn-g" href="https://wa.me/628567300519?text={wa_text}" target="_blank" rel="noopener">Chat WhatsApp →</a>
      <a class="btn btn-o" style="background:transparent;color:#fff;border-color:rgba(255,255,255,.5)" href="index.html#program">Lihat Program Lain</a>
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

<a class="wa" href="https://wa.me/628567300519?text={wa_text}" target="_blank" rel="noopener">{WA_ICON} <span>WhatsApp</span></a>
</body>
</html>"""
    path = os.path.join(OUT, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote', path, len(html), 'bytes')


# ============================== TODDLER ==============================
toddler_body = """
<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Toddler Class</div>
      <h2>Fondasi Pertama Sebelum Sekolah Formal</h2>
      <p>Usia 1–3 tahun adalah masa emas pembentukan kemandirian. Kelas Toddler merangsang motorik, bahasa, dan adab pertama anak tanpa tekanan akademik.</p>
    </div>
    <div class="grid3">
      <div class="box"><div class="ic">⏱️</div><b>60 Menit, 4x Sebulan</b><p>Durasi pendek yang sesuai rentang fokus anak batita. Tidak membuat anak lelah atau rewel.</p></div>
      <div class="box"><div class="ic">👩‍🏫</div><b>10 Anak, 2 Ustadzah</b><p>Rasio pengawasan ketat. Setiap anak mendapat pendampingan langsung dan perhatian aman.</p></div>
      <div class="box"><div class="ic">🚌</div><b>1 Fieldtrip Setiap Bulan</b><p>Pengenalan dunia nyata: kebun, pasar, taman kota, dan tempat edukasi ramah anak.</p></div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap split">
    <div>
      <div class="eyebrow">Alur Pertemuan</div>
      <h2>60 Menit yang Terstruktur</h2>
      <p style="color:var(--muted);margin-top:12px">Pola yang konsisten membantu anak merasa aman. Anak tahu apa yang akan terjadi — dan itu membangun rasa percaya diri.</p>
      <ul class="chk">
        <li><span class="tk">✓</span><div><b>Offline di sekolah</b><span>Kelas kelompok kecil di kampus Al-Multazam</span></div></li>
        <li><span class="tk">✓</span><div><b>Online</b><span>Untuk keluarga yang sulit menjangkau lokasi</span></div></li>
        <li><span class="tk">✓</span><div><b>Private home visit</b><span>Ustadzah datang ke rumah, area Mojokerto</span></div></li>
      </ul>
    </div>
    <div class="box">
      <div class="flow">
        <div class="fl"><div class="t">0–5'</div><div class="d"></div><div class="x"><b>Pembukaan</b><span>Salam, doa sebelum belajar, menyanyi</span></div></div>
        <div class="fl"><div class="t">5–15'</div><div class="d"></div><div class="x"><b>Circle Time</b><span>Hafalan surat pendek, hijaiyah, mengenal nama</span></div></div>
        <div class="fl"><div class="t">15–25'</div><div class="d"></div><div class="x"><b>Materi Tema</b><span>Tauhid, adab, fiqih, atau sirah sesuai jadwal</span></div></div>
        <div class="fl"><div class="t">25–45'</div><div class="d"></div><div class="x"><b>Montessori Activity</b><span>Practical Life &amp; Sensorial: menuang, menyendok, meronce</span></div></div>
        <div class="fl"><div class="t">45–55'</div><div class="d"></div><div class="x"><b>Snack Time</b><span>Adab makan, doa, membereskan sendiri</span></div></div>
        <div class="fl"><div class="t">55–60'</div><div class="d"></div><div class="x"><b>Penutupan</b><span>Doa penutup, refleksi, salam</span></div></div>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Contoh Tema</div>
      <h2>Tiga Bulan Pertama</h2>
      <p>Setiap bulan memiliki tema utama yang menghubungkan nilai keislaman dengan aktivitas konkret.</p>
    </div>
    <table class="tbl">
      <thead><tr><th>Bulan</th><th>Tema</th><th>Fokus Nilai</th><th>Aktivitas Montessori</th></tr></thead>
      <tbody>
        <tr><td>Bulan 1</td><td>Allah Menciptakanku</td><td>Tauhid &amp; jati diri</td><td>Transferring, pouring, meronce manik</td></tr>
        <tr><td>Bulan 2</td><td>Aku Sayang Keluarga</td><td>Adab &amp; sosial emosional</td><td>Folding, jug-to-jug, puzzle</td></tr>
        <tr><td>Bulan 3</td><td>Aku Cinta Al-Qur'an</td><td>Tahsin &amp; tahfidz awal</td><td>Sandpaper huruf, spons, balok alfabet</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">FAQ Toddler</div>
      <h2>Pertanyaan Orang Tua</h2>
    </div>
    <div class="faq">
      <details open><summary>Apakah anak usia 1 tahun sudah bisa ikut kelas?</summary><p>Bisa. Kelas Toddler dirancang untuk usia 1–3 tahun dengan pendampingan intensif dua ustadzah. Pada dua pertemuan pertama, orang tua atau pengasuh boleh mendampingi di dalam kelas.</p></details>
      <details><summary>Apakah harus sudah bisa lepas dari orang tua?</summary><p>Tidak. Proses pemisahan dilakukan bertahap. Banyak anak membutuhkan 2–4 pertemuan sebelum nyaman ditinggal.</p></details>
      <details><summary>Apakah ada trial class?</summary><p>Ya, tersedia trial satu pertemuan sebelum mendaftar. Silakan hubungi tim PPDB untuk mengatur jadwal.</p></details>
      <details><summary>Bagaimana jika anak sakit atau tidak hadir?</summary><p>Kehadiran tidak dihitung sebagai syarat kelulusan. Namun untuk hasil optimal, kehadiran rutin sangat dianjurkan. Kelas pengganti dapat diatur sesuai ketersediaan.</p></details>
    </div>
  </div>
</section>
"""

page('toddler.html', 'toddler', 'Toddler Class',
     'Kelas Toddler usia 1–3 tahun di Al-Multazam Montessori Mojokerto. 60 menit, 4x sebulan, maksimal 10 anak dengan 2 ustadzah, fieldtrip bulanan.',
     {'pill': 'Usia 1–3 Tahun &middot; Pra-TK',
      'h1': 'Kelas Toddler: Awal yang <em style="font-style:normal;color:#f2d477">Menyenangkan</em>',
      'p': 'Kami percaya masa kecil seharusnya berjalan lebih lambat dan lebih bermakna. Kelas Toddler menemani anak di usia emas dengan stimulasi yang tepat, bukan tekanan akademik.',
      'facts': [('Durasi', '60 menit / pertemuan'), ('Frekuensi', '4x per bulan'),
                ('Kapasitas', 'Maks 10 anak, 2 ustadzah'), ('Fieldtrip', '1x setiap bulan'),
                ('Usia', '1–3 tahun / Pra-TK'), ('Biaya', 'Rp450.000 – Rp600.000 / bulan')]},
     toddler_body)

# ============================== TPQ ==============================
tpq_body = """
<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">TPQ Class</div>
      <h2>Tahsin &amp; Tahfidz dengan Metode Tilawati</h2>
      <p>Program Al-Qur'an yang terstruktur dan terukur: dari mengenal huruf hijaiyah hingga tartil dengan tajwid yang benar.</p>
    </div>
    <div class="grid3">
      <div class="box"><div class="ic">📗</div><b>TPQ Kids (3–7 tahun)</b><p>Pengenalan hijaiyah, hafalan surat pendek, adab, dan doa harian dengan pendekatan bermain.</p></div>
      <div class="box"><div class="ic">📘</div><b>TPQ Teens (7–13 tahun)</b><p>Tilawati terstruktur, tahfidz Juz 30, tajwid dasar, ditambah fiqih dan sirah.</p></div>
      <div class="box"><div class="ic">🏠</div><b>Private &amp; Home Visit</b><p>Ustadzah datang ke rumah atau kelas privat online untuk jadwal yang lebih personal.</p></div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Peta Tilawati</div>
      <h2>Enam Level Menuju Tartil</h2>
      <p>Setiap level memiliki capaian yang jelas dan sertifikat. Orang tua tahu tepat di mana posisi anak.</p>
    </div>
    <table class="tbl">
      <thead><tr><th>Level</th><th>Kompetensi Akhir</th><th>Estimasi Waktu</th></tr></thead>
      <tbody>
        <tr><td>Tilawati 1</td><td>Makhraj huruf hijaiyah tunggal, harakat dasar</td><td>2–3 bulan</td></tr>
        <tr><td>Tilawati 2</td><td>Huruf bersambung, mad thabi'i</td><td>3 bulan</td></tr>
        <tr><td>Tilawati 3</td><td>Sukun, tasydid, tanwin</td><td>3–4 bulan</td></tr>
        <tr><td>Tilawati 4</td><td>Mad wajib &amp; jaiz, waqaf dasar</td><td>4 bulan</td></tr>
        <tr><td>Tilawati 5</td><td>Ghunnah, idgham, ikhfa dasar</td><td>4 bulan</td></tr>
        <tr><td>Tilawati 6</td><td>Tajwid lengkap, tartil mandiri</td><td>4–6 bulan</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section>
  <div class="wrap split">
    <div>
      <div class="eyebrow">Peta Tahfidz</div>
      <h2>Juz 30 dalam 24 Bulan</h2>
      <p style="color:var(--muted);margin-top:12px">Target disusun realistis: dimulai dari surah terpendek, ditambah murojaah berpasangan setiap pertemuan, dan video setoran bulanan untuk orang tua.</p>
      <ul class="chk">
        <li><span class="tk">✓</span><div><b>Bulan 1–3 &middot; Fondasi</b><span>An-Nas s.d. Al-Fil — 44 ayat</span></div></li>
        <li><span class="tk">✓</span><div><b>Bulan 4–8 &middot; Penguatan</b><span>Al-Humazah s.d. Al-Bayyinah — 62 ayat</span></div></li>
        <li><span class="tk">✓</span><div><b>Bulan 9–14 &middot; Perluasan</b><span>Al-Qadr s.d. Asy-Syams — 66 ayat</span></div></li>
        <li><span class="tk">✓</span><div><b>Bulan 15–20 &middot; Pendalaman</b><span>Al-Balad s.d. Al-Buruj — 82 ayat</span></div></li>
        <li><span class="tk">✓</span><div><b>Bulan 21–24 &middot; Penyelesaian</b><span>Al-Insyiqaq s.d. An-Naba' — 110 ayat</span></div></li>
      </ul>
    </div>
    <div class="box">
      <div class="flow">
        <div class="fl"><div class="t">0–7'</div><div class="d"></div><div class="x"><b>Pembukaan</b><span>Doa, adab majelis ilmu</span></div></div>
        <div class="fl"><div class="t">7–15'</div><div class="d"></div><div class="x"><b>Talaqqi</b><span>Ustadzah membaca, murid menyimak &amp; menirukan</span></div></div>
        <div class="fl"><div class="t">15–35'</div><div class="d"></div><div class="x"><b>Tartil Tilawati</b><span>Kelompok kecil 3–5 anak sesuai level</span></div></div>
        <div class="fl"><div class="t">35–50'</div><div class="d"></div><div class="x"><b>Tahfidz</b><span>Setoran hafalan baru + murojaah</span></div></div>
        <div class="fl"><div class="t">50–65'</div><div class="d"></div><div class="x"><b>Materi 8 Stars</b><span>Tauhid, fiqih, sirah, adab (rotasi)</span></div></div>
        <div class="fl"><div class="t">65–75'</div><div class="d"></div><div class="x"><b>Penutup</b><span>Catatan capaian, doa, PR murojaah</span></div></div>
      </div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">FAQ TPQ</div>
      <h2>Pertanyaan Orang Tua</h2>
    </div>
    <div class="faq">
      <details open><summary>Apakah TPQ tersedia untuk anak yang belum bisa membaca?</summary><p>Ya. TPQ Kids dimulai dari pengenalan huruf hijaiyah. Untuk anak usia 7 tahun ke atas yang belum lancar, tetap mulai dari Tilawati level 1 dengan pendekatan yang sesuai usia.</p></details>
      <details><summary>Apakah bisa ikut dari luar Mojokerto?</summary><p>Bisa. Kelas online menjangkau murid dari berbagai kota dan bahkan luar negeri. Jadwal disusun berdasarkan zona waktu murid.</p></details>
      <details><summary>Apakah pendaftaran dibuka setiap bulan?</summary><p>Ya, pendaftaran TPQ dibuka setiap bulan dengan kuota per kelas. Ini memudahkan keluarga yang baru memutuskan bergabung.</p></details>
      <details><summary>Apakah ada laporan perkembangan?</summary><p>Ada. Kartu setoran tahfidz diisi setiap pertemuan, dan rapor naratif diberikan setiap bulan beserta rekomendasi murojaah di rumah.</p></details>
      <details><summary>Apakah anak mendapat sertifikat?</summary><p>Ya, sertifikat diberikan setiap kali lulus satu level Tilawati, serta sertifikat tahfidz pada akhir program Juz 30.</p></details>
    </div>
  </div>
</section>
"""

page('tpq.html', 'tpq', 'TPQ Class',
     'TPQ Al-Multazam Montessori Mojokerto: tahsin metode Tilawati level 1–6 dan tahfidz Juz 30. TPQ Kids usia 3–7 dan TPQ Teens 7–13, online maupun offline.',
     {'pill': 'Usia 3–13 Tahun &middot; Nonformal',
      'h1': 'TPQ: Cinta Al-Qur\'an Sejak <em style="font-style:normal;color:#f2d477">Huruf Pertama</em>',
      'p': 'Bukan sekadar bisa membaca. Kami ingin anak tumbuh dengan rasa cinta pada Al-Qur\'an — dibaca dengan tartil, dihafal dengan senang, dan diamalkan setiap hari.',
      'facts': [('TPQ Kids', 'Usia 3–7 tahun'), ('TPQ Teens', 'Usia 7–13 tahun'),
                ('Frekuensi', '8x per bulan'), ('Durasi', '60–75 menit'),
                ('Format', 'Offline, online, home visit'), ('Biaya', 'Rp250.000 – Rp400.000 / bulan')]},
     tpq_body)

# ============================== KINDERGARTEN ==============================
kindy_body = """
<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Kindergarten</div>
      <h2>Kelas Formal Montessori Ber-NPSN</h2>
      <p>Menggabungkan Kurikulum Merdeka PAUD dengan delapan pilar keislaman, dibimbing ustadzah bersertifikat Montessori.</p>
    </div>
    <div class="grid3">
      <div class="box"><div class="ic">🎓</div><b>Maksimal 15 Murid</b><p>Setiap anak dikenali namanya, minatnya, dan tahap perkembangannya. Bukan sekadar nomor absen.</p></div>
      <div class="box"><div class="ic">🧩</div><b>Vertical Grouping</b><p>Kelas campur usia TK A dan TK B. Yang kecil belajar dari yang besar; yang besar belajar memimpin.</p></div>
      <div class="box"><div class="ic">🎥</div><b>CCTV Setiap Kelas</b><p>Orang tua dapat memantau keseharian anak dan merasa tenang meski sedang bekerja.</p></div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap split">
    <div>
      <div class="eyebrow">Alur Harian</div>
      <h2>Pagi yang Bermakna</h2>
      <p style="color:var(--muted);margin-top:12px">Sebelum pelajaran akademik dimulai, anak sudah lebih dulu terhubung dengan Al-Qur'an dan Allah. Sebuah pembiasaan yang membentuk karakter seumur hidup.</p>
      <ul class="chk">
        <li><span class="tk">✓</span><div><b>Tahfidz Juz 'Amma</b><span>Target hafalan 20–25 surah pendek saat lulus</span></div></li>
        <li><span class="tk">✓</span><div><b>Tahsin Tilawati</b><span>Target lulus Tilawati level 3</span></div></li>
        <li><span class="tk">✓</span><div><b>Trilingual</b><span>Bahasa Indonesia, Inggris, dan Arab dasar</span></div></li>
        <li><span class="tk">✓</span><div><b>17 Fieldtrip / Tahun</b><span>Termasuk wisata sejarah Trowulan dan edukasi lingkungan</span></div></li>
        <li><span class="tk">✓</span><div><b>Berenang &amp; Berkuda</b><span>Ekstrakurikuler untuk keberanian dan motorik kasar</span></div></li>
      </ul>
    </div>
    <div class="box">
      <div class="flow">
        <div class="fl"><div class="t">07.30</div><div class="d"></div><div class="x"><b>Opening &amp; Circle Time</b><span>Doa, salam, hafalan, hijaiyah</span></div></div>
        <div class="fl"><div class="t">08.00</div><div class="d"></div><div class="x"><b>My Morning Habit</b><span>Wudhu, sholat Dhuha, Tahfidz &amp; Tahsin</span></div></div>
        <div class="fl"><div class="t">09.00</div><div class="d"></div><div class="x"><b>Montessori Time</b><span>Eksplorasi lima area &amp; class project</span></div></div>
        <div class="fl"><div class="t">10.00</div><div class="d"></div><div class="x"><b>Snack Time</b><span>Adab makan &amp; bersih-bersih mandiri</span></div></div>
        <div class="fl"><div class="t">10.45</div><div class="d"></div><div class="x"><b>Closing</b><span>Refleksi, doa penutup, penjemputan</span></div></div>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Lima Area Montessori</div>
      <h2>Yang Dipelajari Anak Setiap Hari</h2>
      <p>Bukan hafalan papan tulis, tetapi pengalaman langsung dengan aparatus yang dirancang sesuai tahap perkembangan.</p>
    </div>
    <table class="tbl">
      <thead><tr><th>Area</th><th>TK A (3–4 tahun)</th><th>TK B (4–6 tahun)</th></tr></thead>
      <tbody>
        <tr><td>Practical Life</td><td>Transfer, pouring, folding, dressing frame</td><td>Menyapu, mencuci, menyiapkan meja, menjahit</td></tr>
        <tr><td>Sensorial</td><td>Knob cylinder, pink tower, brown stair</td><td>Cylinder block, color box, geometric cabinet</td></tr>
        <tr><td>Language</td><td>Sandpaper letter, kosakata bergambar</td><td>Movable alphabet, menulis, tiga bahasa</td></tr>
        <tr><td>Math</td><td>Number rods 1–10, sandpaper number</td><td>Golden beads, spindle box, operasi hitung</td></tr>
        <tr><td>Culture</td><td>Nama hewan, buah, bagian tubuh</td><td>Peta dunia, daur hidup, bagian tumbuhan</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">FAQ Kindergarten</div>
      <h2>Pertanyaan Orang Tua</h2>
    </div>
    <div class="faq">
      <details open><summary>Bagaimana cara mendaftar Kindergarten?</summary><p>Hubungi Account Executive melalui WhatsApp untuk mengatur jadwal sekolah survey. Setelah itu dilakukan observasi kesiapan belajar, bukan tes akademik. Pengumuman dan daftar ulang mengikuti jadwal PPDB.</p></details>
      <details><summary>Apakah anak harus sudah bisa calistung?</summary><p>Tidak perlu. Justru anak yang belum bisa membaca dan menulis adalah kondisi normal. Montessori mengajarkan literasi bertahap dari pengenalan bunyi huruf hingga menulis mandiri.</p></details>
      <details><summary>Bagaimana dengan anak berkebutuhan khusus?</summary><p>Sejak tahun kedua, sekolah menerima murid inklusi dengan syarat dan pendampingan yang disepakati bersama orang tua.</p></details>
      <details><summary>Apakah Kindergarten sudah memiliki NPSN?</summary><p>NPSN diterbitkan setelah SK Pendirian dan SK Izin Operasional keluar dari Dinas Pendidikan Kabupaten Mojokerto. Proses ini mengikuti jalur yang sama dengan TK Albata Islamic Montessori School (NPSN 70029052) di Surabaya.</p></details>
      <details><summary>Apakah ada kelas untuk orang tua?</summary><p>Ada. Tahsin for Parents gratis untuk wali murid, ditambah webinar parenting Islam bulanan dan pertemuan one-on-one dengan ustadzah setiap semester.</p></details>
    </div>
  </div>
</section>
"""

page('kindergarten.html', 'kindergarten', 'Kindergarten',
     'Kindergarten Al-Multazam Montessori Mojokerto: kelas formal usia 3–6 tahun, maksimal 15 murid, vertical grouping, Tahfidz Juz 30, Tahsin Tilawati, trilingual.',
     {'pill': 'Usia 3–6 Tahun &middot; Ber-NPSN',
      'h1': 'Kindergarten: Fondasi <em style="font-style:normal;color:#f2d477">Cerdas &amp; Berakhlak</em>',
      'p': 'Tiga tahun pertama sekolah menentukan cara anak memandang belajar. Kami menjadikannya pengalaman yang menggembirakan, bermakna, dan dekat dengan Al-Qur\'an.',
      'facts': [('Usia', '3–6 tahun (min. 3 th 8 bln)'), ('Kapasitas', 'Maks 15 murid / kelas'),
                ('Kelas', 'Vertical Grouping (TK A + B)'), ('Jam', '07.30 – 11.00'),
                ('Fieldtrip', '17x per tahun'), ('Biaya', 'Rp600.000 – Rp800.000 / bulan')]},
     kindy_body)

print('done')
