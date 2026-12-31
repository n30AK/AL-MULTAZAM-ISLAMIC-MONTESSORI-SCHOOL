#!/usr/bin/env python3
"""Blog & artikel SEO untuk website Al-Multazam Montessori."""
import re, base64

src = open('/home/user/scripts/build_program_pages.py', encoding='utf-8').read()
CSS = re.search(r'CSS = """(.*?)"""', src, re.S).group(1)

LOGO = 'data:image/png;base64,' + base64.b64encode(
    open('/home/user/logo/logo_mark_192.png', 'rb').read()).decode()
LOGO_IMG = f'<img src="{LOGO}" alt="Logo Al-Multazam Montessori" style="width:38px;height:38px;border-radius:10px;display:block">'
WA = 'https://wa.me/628567300519?text=Assalamu%27alaikum%2C%20saya%20ingin%20bertanya%20tentang%20pendaftaran%20Al-Multazam%20Montessori%20Mojokerto.'

EXTRA = """
.art-wrap { display:grid; grid-template-columns:1fr 300px; gap:44px; align-items:start; }
.art { background:#fff; border:1px solid var(--line); border-radius:18px; padding:44px 46px; box-shadow:var(--shadow); }
.art h1 { font-size:clamp(1.5rem,2.9vw,2.15rem); line-height:1.22; color:var(--green); letter-spacing:-.02em; margin-bottom:14px; }
.art .meta { font-size:.78rem; color:var(--muted); letter-spacing:.06em; text-transform:uppercase; margin-bottom:26px; padding-bottom:20px; border-bottom:1px solid var(--line); }
.art h2 { font-size:1.24rem; color:var(--green); margin:32px 0 12px; }
.art h3 { font-size:1.02rem; color:var(--gold); margin:22px 0 8px; }
.art p { font-size:1rem; line-height:1.78; color:#31423b; margin-bottom:16px; }
.art ul, .art ol { margin:0 0 18px 22px; }
.art li { font-size:.98rem; line-height:1.72; color:#31423b; margin-bottom:8px; }
.art strong { color:var(--green); }
.art blockquote { border-left:4px solid var(--gold); background:var(--gold-soft); padding:18px 24px; border-radius:0 12px 12px 0; margin:26px 0; font-style:italic; color:#4a4331; font-size:.98rem; line-height:1.7; }
.art .callout { background:var(--green-soft); border-radius:14px; padding:22px 26px; margin:26px 0; }
.art .callout b { color:var(--green); display:block; margin-bottom:8px; }
.art .callout p { font-size:.94rem; margin-bottom:0; }
.art .cta-inline { background:linear-gradient(150deg,#0f4d3a,#1a6b52); color:#fff; border-radius:14px; padding:26px 28px; margin:30px 0; display:flex; align-items:center; gap:20px; flex-wrap:wrap; }
.art .cta-inline b { font-size:1.02rem; display:block; margin-bottom:4px; }
.art .cta-inline span { font-size:.86rem; color:#c7dbd3; }
.art .cta-inline a { background:var(--gold); color:#2b2200; padding:11px 22px; border-radius:999px; font-weight:800; font-size:.86rem; white-space:nowrap; }

.side-box { background:#fff; border:1px solid var(--line); border-radius:16px; padding:26px; margin-bottom:20px; box-shadow:var(--shadow); }
.side-box h4 { font-size:.76rem; letter-spacing:.14em; text-transform:uppercase; color:var(--gold); margin-bottom:16px; }
.side-box ul { list-style:none; display:grid; gap:12px; }
.side-box li { font-size:.88rem; line-height:1.5; }
.side-box li a { color:var(--green); font-weight:600; }
.side-box li a:hover { color:var(--green2); }
.side-box p { font-size:.88rem; color:var(--muted); line-height:1.6; }

.posts { display:grid; grid-template-columns:repeat(3,1fr); gap:26px; }
.post { background:#fff; border:1px solid var(--line); border-radius:18px; overflow:hidden; box-shadow:var(--shadow); display:flex; flex-direction:column; transition:.22s; }
.post:hover { transform:translateY(-5px); border-color:#c8dcd2; }
.post .thumb { height:140px; display:grid; place-items:center; font-size:2.6rem; }
.post .body { padding:22px 24px 24px; display:flex; flex-direction:column; flex:1; }
.post .cat { font-size:.68rem; letter-spacing:.14em; text-transform:uppercase; color:var(--gold); font-weight:800; margin-bottom:8px; }
.post h3 { font-size:1.02rem; color:var(--green); line-height:1.35; margin-bottom:8px; }
.post p { font-size:.86rem; color:var(--muted); line-height:1.6; flex:1; }
.post .foot2 { margin-top:16px; padding-top:14px; border-top:1px dashed var(--line); display:flex; justify-content:space-between; font-size:.76rem; color:var(--muted); }
.post.soon { opacity:.62; }
@media(max-width:900px){ .art-wrap{grid-template-columns:1fr} .posts{grid-template-columns:1fr} .art{padding:28px 24px} }
"""

NAV = [('index.html', 'Beranda'), ('toddler.html', 'Toddler'), ('tpq.html', 'TPQ'),
       ('kindergarten.html', 'Kindergarten'), ('biaya.html', 'Biaya'), ('blog.html', 'Artikel')]
MENU = ''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)


def shell(title, desc, canonical, body, og_type='website', jsonld=''):
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="{LOGO}">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Al-Multazam Montessori Mojokerto">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:locale" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://almultazam-montessori.sch.id/{canonical}">
<style>{CSS}{EXTRA}</style>
{jsonld}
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
{body}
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


# ============================== BLOG INDEX ==============================
POSTS = [
    ('artikel-1.html', 'Memilih Sekolah', '📋', '#e8f2ed',
     'Memilih TK Islam Montessori di Mojokerto: 7 Hal yang Perlu Diperiksa Orang Tua',
     'Bukan sekadar melihat gedung dan harga. Ini tujuh pertanyaan yang membedakan sekolah Montessori sungguhan dari yang hanya memakai namanya.',
     '4 Desember 2026', '7 menit baca', False),
    ('artikel-2.html', 'Tahfidz Anak', '📖', '#f7efd6',
     '5 Cara Mengajari Anak Menghafal Al-Qur\'an Sejak Usia 3 Tahun',
     'Anak usia dini tidak bisa dijejali target. Ini metode yang dipakai di kelas kami — dari tikrar 10 kali sampai murojaah berpasangan.',
     '28 November 2026', '6 menit baca', False),
    ('artikel-3.html', 'Parenting', '📱', '#fdeee4',
     'Anak Susah Lepas dari HP? Ini yang Kami Lakukan di Kelas Montessori',
     'Bukan dengan melarang, tetapi dengan menggantinya. Anak butuh aktivitas yang lebih memuaskan daripada layar.',
     '20 November 2026', '5 menit baca', False),
    ('#', 'Pendidikan Islam', '🕌', '#e8f2ed',
     'Pendidikan Anak Usia Dini Menurut Islam: Antara Adab dan Akademik',
     'Apa yang sebenarnya paling penting diajarkan pada usia 0–6 tahun menurut Al-Qur\'an dan Sunnah?',
     'Segera hadir', '', True),
    ('#', 'Metode', '🧩', '#f7efd6',
     'Montessori vs Sekolah Konvensional: Apa Bedanya bagi Anak Anda?',
     'Perbandingan jujur — termasuk kapan Montessori justru bukan pilihan yang tepat.',
     'Segera hadir', '', True),
    ('#', 'Ramadhan', '🌙', '#fdeee4',
     'Melatih Anak Berpuasa Sejak Dini Tanpa Memaksa',
     'Panduan bertahap untuk orang tua: dari puasa setengah hari sampai kebiasaan tarawih.',
     'Segera hadir', '', True),
]
cards = ''
for href, cat, icon, bg, title, desc, date, read, soon in POSTS:
    cards += f"""
      <a class="post{' soon' if soon else ''}" href="{href}">
        <div class="thumb" style="background:{bg}">{icon}</div>
        <div class="body">
          <div class="cat">{cat}</div>
          <h3>{title}</h3>
          <p>{desc}</p>
          <div class="foot2"><span>{date}</span><span>{read}</span></div>
        </div>
      </a>"""

BLOG_BODY = f"""
<section class="hero" style="background:linear-gradient(150deg,#0f4d3a,#1a6b52)">
  <div class="wrap" style="padding:52px 22px 58px">
    <span class="pill">Artikel &amp; Panduan Parenting</span>
    <h1 style="font-size:clamp(1.7rem,3.4vw,2.5rem);line-height:1.15;margin:18px 0 12px;font-weight:800;color:#fff">Belajar Mengasuh,<br><em style="font-style:normal;color:#f2d477">Bersama-sama</em></h1>
    <p style="color:#d9e9e2;max-width:520px;font-size:1rem">Catatan dari ustadzah dan pengalaman nyata di kelas — tentang mendidik anak usia dini dengan Al-Qur'an, adab, dan kemandirian.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head">
      <div class="eyebrow">Artikel Terbaru</div>
      <h2>Bacaan untuk Orang Tua</h2>
      <p>Ditulis oleh tim kurikulum Al-Multazam Montessori, berdasarkan praktik harian di kelas.</p>
    </div>
    <div class="posts">{cards}
    </div>
  </div>
</section>

<section class="cta">
  <div class="wrap">
    <h2>Ingin Melihat Langsung?</h2>
    <p>Membaca bisa memberi gambaran. Tetapi kelas Montessori paling mudah dipahami dengan melihat anak bekerja.</p>
    <div class="row">
      <a class="btn btn-g" href="{WA}" target="_blank" rel="noopener">Jadwalkan Sekolah Survey →</a>
      <a class="btn btn-o" style="background:transparent;color:#fff;border-color:rgba(255,255,255,.5)" href="index.html#program">Lihat Program</a>
    </div>
  </div>
</section>
"""

open('/home/user/website/blog.html', 'w', encoding='utf-8').write(shell(
    'Artikel Parenting & Pendidikan Anak Islam — Al-Multazam Montessori Mojokerto',
    'Kumpulan artikel tentang pendidikan anak usia dini menurut Islam, metode Montessori, tahfidz anak, dan parenting — dari TK Islam Montessori di Mojokerto.',
    'blog.html', BLOG_BODY))


# ============================== SIDEBAR ==============================
SIDEBAR = f"""
    <aside>
      <div class="side-box">
        <h4>Artikel Lain</h4>
        <ul>
          <li><a href="artikel-1.html">Memilih TK Islam Montessori di Mojokerto</a></li>
          <li><a href="artikel-2.html">Mengajari anak hafal Al-Qur'an sejak 3 tahun</a></li>
          <li><a href="artikel-3.html">Anak susah lepas dari HP</a></li>
        </ul>
      </div>
      <div class="side-box" style="background:linear-gradient(150deg,#0f4d3a,#1a6b52);border:0">
        <h4 style="color:#f2d477">PPDB 2027/2028</h4>
        <p style="color:#d9e9e2">Kuota maksimal 15 murid per kelas. Tersedia program Toddler, TPQ, dan Kindergarten.</p>
        <a class="btn btn-g" style="margin-top:14px;font-size:.82rem;padding:10px 18px" href="{WA}" target="_blank" rel="noopener">Chat WhatsApp →</a>
      </div>
      <div class="side-box">
        <h4>Kunjungi Kami</h4>
        <p>Jl. Raya Kepuhanyar No. 24<br>Mojoanyar, Mojokerto<br><br>Senin–Jumat, 07.00–14.00 WIB</p>
      </div>
    </aside>"""


def article(fname, title, desc, meta_line, icon_cat, body_html, canonical):
    breadcrumb = f"""
<div class="wrap" style="padding-top:22px;font-size:.8rem;color:var(--muted)">
  <a href="index.html" style="color:var(--green2);font-weight:600">Beranda</a> &nbsp;›&nbsp;
  <a href="blog.html" style="color:var(--green2);font-weight:600">Artikel</a> &nbsp;›&nbsp; {icon_cat}
</div>"""
    main = f"""
{breadcrumb}
<section style="padding:34px 0 70px">
  <div class="wrap">
    <div class="art-wrap">
      <article class="art">
        <div class="eyebrow" style="margin-bottom:14px">{icon_cat}</div>
        <h1>{title}</h1>
        <div class="meta">{meta_line}</div>
{body_html}
      </article>
{SIDEBAR}
    </div>
  </div>
</section>"""
    jsonld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Article",
"headline":"{title.replace('"', '')}",
"description":"{desc.replace('"', '')}",
"author":{{"@type":"Organization","name":"Al-Multazam Montessori Mojokerto"}},
"publisher":{{"@type":"Organization","name":"Al-Multazam Montessori Mojokerto"}},
"inLanguage":"id-ID",
"mainEntityOfPage":{{"@type":"WebPage","@id":"https://almultazam-montessori.sch.id/{canonical}"}}}}
</script>"""
    open(f'/home/user/website/{fname}', 'w', encoding='utf-8').write(
        shell(title, desc, canonical, main, 'article', jsonld))
    print('wrote', fname)


# ============================== ARTIKEL 1 ==============================
A1 = """
<p>Setiap tahun, ratusan orang tua di Mojokerto mulai mencari sekolah untuk anaknya. Kata “Montessori” sekarang sudah banyak dipakai — di spanduk, di Instagram, bahkan di brosur PAUD yang metode hariannya masih klasikal dan berpusat pada guru.</p>

<p>Bagaimana membedakannya? Berikut tujuh hal yang sebaiknya Bapak/Ibu periksa sebelum memutuskan.</p>

<h2>1. Apakah apparatus Montessori benar-benar ada?</h2>
<p>Montessori bukan sekadar “belajar sambil bermain”. Metode ini punya perangkat konkret yang dirancang khusus: pink tower, brown stair, knob cylinder, sandpaper letters, golden beads. Benda-benda ini terbuat dari kayu, punya ukuran presisi, dan disusun di rak sesuai tinggi anak.</p>
<p>Ketika berkunjung, minta izin melihat rak kelas. Jika raknya kosong atau hanya berisi mainan plastik umum, kemungkinan besar Montessori hanya dipakai sebagai label.</p>

<h2>2. Berapa rasio ustadzah dan anak?</h2>
<p>Montessori membutuhkan pengamatan individual. Anak bekerja sendiri-sendiri, bukan serentak mengikuti perintah. Tanpa rasio yang memadai, ustadzah tidak mungkin memperhatikan siapa sedang fokus dan siapa sedang frustrasi.</p>
<blockquote>Patokan kami: maksimal 15 anak per kelas dengan 1–2 ustadzah untuk usia TK. Untuk kelas Toddler, 10 anak dengan 2 ustadzah.</blockquote>

<h2>3. Apakah kelasnya campur usia?</h2>
<p>Dalam Montessori, anak usia 3–6 tahun belajar dalam satu kelas (vertical grouping). Ini bukan kekurangan tempat, melainkan desain: anak yang lebih kecil belajar dengan mengamati yang lebih besar, dan anak yang lebih besar belajar memimpin serta mengulang pelajaran agar lebih paham.</p>
<p>Jika setiap jenjang dipisah rapi berdasarkan angka usia dan semua anak mengerjakan lembar kerja yang sama, itu bukan Montessori.</p>

<h2>4. Bagaimana muatan keislamannya?</h2>
<p>Ini pertanyaan yang paling sering ditanyakan orang tua di Mojokerto, dan jawabannya sering terlalu umum: “ada hafalan”, “ada sholat berjamaah”.</p>
<p>Coba minta penjelasan lebih rinci:</p>
<ul>
  <li>Apa target hafalan yang jelas per semester?</li>
  <li>Metode tahsin apa yang dipakai — Tilawati, Iqra, Ummi?</li>
  <li>Siapa yang mengajar tahsin dan apakah bersertifikat?</li>
  <li>Bagaimana adab diajarkan: sebagai mata pelajaran, atau sebagai pembiasaan harian?</li>
</ul>
<p>Di sekolah kami, keislaman bukan pelajaran tambahan. Ia menjadi delapan pilar yang menempel pada setiap kegiatan — dari cara berwudhu sebelum masuk kelas sampai cara meminta alat kepada teman.</p>

<h2>5. Apakah ada laporan harian?</h2>
<p>Anak usia 3–6 tahun sering tidak bisa bercerita apa yang ia lakukan hari itu. Jika sekolah hanya memberi laporan di akhir semester, orang tua kehilangan enam bulan informasi tentang anaknya sendiri.</p>
<div class="callout">
  <b>Yang sebaiknya ada:</b>
  <p>Laporan harian singkat melalui WhatsApp, kartu setoran tahfidz/tahsin, catatan anekdot, dan pertemuan tatap muka satu kali per semester. Bukan nilai angka — tetapi cerita tentang apa yang anak lakukan.</p>
</div>

<h2>6. Apakah transparan soal biaya?</h2>
<p>Minta rincian tertulis: uang pendaftaran, uang pangkal, SPP, seragam, fieldtrip, ekstrakurikuler. Sekolah yang baik tidak keberatan memberikan brosur resmi berisi semua komponen ini sebelum orang tua membayar apa pun.</p>
<p>Waspadai biaya yang baru muncul di tengah tahun ajaran. Kami memilih mencantumkan semuanya sejak awal, meskipun itu berarti terlihat lebih mahal di depan.</p>

<h2>7. Apakah ustadzahnya bahagia bekerja di sana?</h2>
<p>Ini pertanyaan yang jarang ditanyakan, padahal paling menentukan. Ketika berkunjung, perhatikan apakah guru menyapa anak dengan nama, apakah suaranya lembut, apakah ia duduk sejajar dengan anak atau berdiri di depan kelas.</p>
<p>Anak belajar dari siapa yang mengajarnya, bukan dari kurikulum di atas kertas.</p>

<h2>Bagaimana dengan jarak dan biaya?</h2>
<p>Dua hal ini nyata dan tidak boleh diabaikan. Sekolah yang bagus tetapi 45 menit perjalanan setiap pagi akan membuat anak lelah sebelum belajar. Sebaiknya tetapkan dulu batas jarak yang sanggup ditempuh keluarga Anda, lalu bandingkan pilihan di dalam radius itu.</p>

<div class="cta-inline">
  <div><b>Ingin melihat kelas kami langsung?</b><span>Kami membuka jadwal sekolah survey setiap Selasa dan Kamis.</span></div>
  <a href="@@WA@@" target="_blank" rel="noopener">Jadwalkan →</a>
</div>

<h2>Penutup</h2>
<p>Tidak ada sekolah yang sempurna, termasuk sekolah kami. Yang bisa Bapak/Ibu lakukan adalah datang, melihat, dan bertanya dengan detail. Sekolah yang baik akan senang menjawab — karena mereka memang ingin orang tua memahami apa yang terjadi di dalam kelas.</p>
"""
A1 = A1.replace('@@WA@@', WA)
article('artikel-1.html',
        'Memilih TK Islam Montessori di Mojokerto: 7 Hal yang Perlu Diperiksa Orang Tua',
        'Panduan memeriksa TK Islam Montessori di Mojokerto: apparatus, rasio guru, kelas campur usia, muatan keislaman, laporan harian, dan transparansi biaya.',
        'Oleh Tim Kurikulum · 4 Desember 2026 · 7 menit baca', 'Memilih Sekolah', A1, 'artikel-1.html')


# ============================== ARTIKEL 2 ==============================
A2 = """
<p>Banyak orang tua datang kepada kami dengan satu kalimat yang sama: “Anak saya sudah hafal beberapa surah, tapi besoknya lupa lagi.”</p>

<p>Itu bukan tanda anak tidak cerdas. Itu tanda metode yang dipakai belum sesuai dengan cara kerja memori anak usia dini.</p>

<h2>Kenapa hafalan anak cepat hilang?</h2>
<p>Anak usia 3–6 tahun menghafal dengan sangat cepat, tetapi juga melupakan dengan sangat cepat. Yang membuat hafalan bertahan bukan kecerdasan, melainkan <strong>frekuensi pengulangan</strong> dan <strong>rasa senang saat menghafal</strong>.</p>
<p>Jika anak menghafal satu surah sekali lalu pindah ke surah berikutnya, yang tersisa hanyalah kesan bahwa menghafal itu tugas yang melelahkan.</p>

<h2>1. Mulai dari yang paling pendek, bukan yang paling dikenal</h2>
<p>Banyak orang mulai dari Al-Fatihah karena paling akrab. Padahal dari sisi panjang, An-Nas, Al-Ikhlas, dan Al-Falaq lebih mudah diselesaikan. Anak perlu merasakan “selesai” lebih dulu.</p>
<p>Di kelas kami, urutan pertama adalah An-Nas, Al-Falaq, Al-Ikhlas, Al-Lahab, An-Nasr. Empat surah pertama bisa diselesaikan dalam 3 bulan pertama.</p>

<h2>2. Tikrar sepuluh kali untuk satu ayat</h2>
<p>Metode yang kami gunakan sederhana: satu ayat diulang sepuluh kali sebelum pindah ke ayat berikutnya. Ustadzah membacakan, anak menirukan. Setelah sepuluh kali, biasanya anak sudah hafal tanpa sadar.</p>
<blockquote>Satu ayat yang benar-benar melekat lebih berharga daripada satu surah yang setengah-setengah.</blockquote>

<h2>3. Murojaah berpasangan</h2>
<p>Anak menyetorkan hafalan lamanya kepada teman, bukan hanya kepada ustadzah. Ini punya dua manfaat: anak yang menyimak ikut mengulang, dan anak yang menyetor merasa lebih berani karena audiensnya sebaya.</p>
<p>Kegiatan ini biasanya berlangsung 5–10 menit di awal kelas, sambil menunggu teman lain datang.</p>

<h2>4. Rekam suara anak, lalu putarkan kembali</h2>
<p>Anak sangat senang mendengar suaranya sendiri. Rekaman setoran bulanan yang dikirimkan ke orang tua juga menjadi arsip perkembangan yang jujur — bukan video yang direkam ulang sepuluh kali sampai sempurna.</p>
<p>Di rumah, orang tua dapat memutarkan rekaman itu saat perjalanan atau sebelum tidur.</p>

<h2>5. Hubungkan hafalan dengan makna, walau sederhana</h2>
<p>Anak 4 tahun tidak perlu memahami tafsir. Tetapi ia bisa memahami bahwa Al-Ikhlas berarti “Allah itu satu, tidak ada yang menyerupai-Nya”. Ketika makna terasa, hafalan tidak lagi terasa seperti bunyi asing.</p>
<p>Caranya sederhana: setelah menghafal, ustadzah bercerita dua kalimat tentang arti surah itu, lalu anak menggambar bebas apa yang ia tangkap.</p>

<div class="callout">
  <b>Yang perlu dihindari</b>
  <p>Menghukum anak karena lupa, membandingkan dengan saudara atau teman, dan menargetkan jumlah surah tanpa memperhatikan kualitas bacaan. Anak yang takut salah akan berhenti mencoba.</p>
</div>

<h2>Bagaimana dengan anak yang belum lancar membaca?</h2>
<p>Tidak masalah. Menghafal dan membaca adalah dua keterampilan berbeda yang dilatih bersamaan. Justru anak yang menghafal lebih dulu biasanya lebih cepat mengenali huruf, karena telinganya sudah terbiasa dengan bunyi dan iramanya.</p>

<h2>Peran orang tua di rumah</h2>
<ul>
  <li><strong>Lima menit setiap hari</strong> lebih baik daripada satu jam setiap Sabtu.</li>
  <li>Murojaah dilakukan saat suasana tenang — setelah mandi, sebelum tidur — bukan saat anak lelah atau lapar.</li>
  <li>Jangan mengoreksi terlalu banyak sekaligus. Pilih satu hal per hari.</li>
  <li>Berikan apresiasi pada usahanya, bukan hanya pada hasil hafalannya.</li>
</ul>

<div class="cta-inline">
  <div><b>Ingin anak mulai belajar Al-Qur'an?</b><span>TPQ Class kami menerima usia 3–13 tahun, online maupun offline.</span></div>
  <a href="@@WA@@" target="_blank" rel="noopener">Tanya TPQ →</a>
</div>

<h2>Penutup</h2>
<p>Tidak ada anak yang terlalu kecil untuk mencintai Al-Qur'an. Yang dibutuhkan hanyalah orang dewasa yang sabar mengulang, dan lingkungan yang membuat anak merasa berhasil.</p>
"""
A2 = A2.replace('@@WA@@', WA)
article('artikel-2.html',
        "5 Cara Mengajari Anak Menghafal Al-Qur'an Sejak Usia 3 Tahun",
        "Metode praktis mengajari anak usia 3 tahun menghafal Al-Qur'an: tikrar 10 kali, murojaah berpasangan, rekaman suara, dan urutan surah yang tepat.",
        'Oleh Tim Kurikulum · 28 November 2026 · 6 menit baca', 'Tahfidz Anak', A2, 'artikel-2.html')


# ============================== ARTIKEL 3 ==============================
A3 = """
<p>“Ustadzah, di rumah anak saya tidak bisa lepas dari HP. Kalau diambil, ia menangis berjam-jam.”</p>

<p>Kalimat ini kami dengar hampir setiap bulan. Dan jawabannya jarang berupa larangan — karena melarang saja tidak pernah cukup.</p>

<h2>Kenapa anak tertarik pada layar?</h2>
<p>Bukan karena layar itu “buruk”. Tetapi karena layar memberikan tiga hal yang sangat cepat: rangsangan yang berganti setiap detik, rasa berhasil (naik level, mendapat hadiah), dan kendali penuh atas apa yang ia lihat.</p>
<p>Aktivitas nyata jarang bisa bersaing dalam tiga hal itu — kecuali bila disiapkan dengan benar.</p>

<h2>Apa yang kami lakukan di kelas Montessori</h2>

<h3>1. Mengganti, bukan melarang</h3>
<p>Anak tidak akan melepaskan sesuatu yang menyenangkan tanpa pengganti yang setara. Di kelas, kami menyiapkan aktivitas yang punya “rasa berhasil” seperti layar, tetapi dilakukan dengan tangan: menuang air sampai pas, menyusun menara sampai stabil, memindahkan kacang tanpa tumpah.</p>
<p>Ketika anak berhasil menuang tanpa tumpah, ia mendapat kepuasan yang sama seperti menyelesaikan level permainan.</p>

<h3>2. Memberi waktu kerja yang panjang dan tanpa interupsi</h3>
<p>Salah satu masalah utama layar adalah ia mengajarkan anak untuk cepat bosan. Montessori melakukan sebaliknya: anak diberi waktu 45–90 menit untuk mengerjakan satu hal sampai selesai, tanpa dipotong bel.</p>
<blockquote>Anak yang pernah merasakan fokus mendalam akan menolak aktivitas yang dangkal.</blockquote>

<h3>3. Membiarkan anak memilih</h3>
<p>Anak yang selalu diatur akan mencari wilayah di mana ia bisa mengatur — dan layar adalah wilayah paling mudah untuk itu. Di kelas, anak memilih sendiri aktivitas mana yang akan dikerjakan hari itu, dari pilihan yang sudah disiapkan.</p>

<h3>4. Melibatkan tubuh, bukan hanya mata</h3>
<p>Rangsangan layar hanya dua: penglihatan dan pendengaran. Montessori memakai seluruh tubuh — meraba tekstur, mencium bau, membawa, mengangkat, berjalan menyeimbangkan badan. Anak yang tubuhnya aktif sepanjang pagi biasanya lebih tenang terhadap layar di siang hari.</p>

<h3>5. Menjadikan kegiatan rumah tangga sebagai aktivitas belajar</h3>
<p>Menuang minum sendiri, mengupas telur, melipat kain, menyapu. Terdengar sederhana, tetapi inilah yang paling sering diabaikan. Anak yang terbiasa “membantu” di rumah tidak merasa perlu mencari kesibukan di layar setiap kali bosan.</p>

<div class="callout">
  <b>Di rumah, mulai dari ini:</b>
  <p>Sepuluh menit sehari tanpa layar, dengan satu aktivitas nyata bersama orang tua. Bukan yang paling mahal atau paling rumit — yang paling konsisten.</p>
</div>

<h2>Bagaimana dengan anak yang sudah terlanjur terbiasa?</h2>
<p>Turunkan bertahap, jangan diputus sekaligus. Jika anak biasa empat jam sehari, memotong menjadi nol akan menimbulkan ledakan emosi. Mulai dari 3 jam, lalu 2 jam, dengan pemberitahuan sebelumnya setiap kali durasi diubah.</p>
<p>Yang sering dilupakan: anak meniru orang tuanya. Batas layar yang hanya berlaku untuk anak tidak akan berhasil.</p>

<h2>Apakah layar sama sekali tidak boleh?</h2>
<p>Tidak. Video doa, murottal, dan animasi kisah Nabi bisa menjadi sarana yang baik. Yang perlu disiapkan adalah <strong>konteksnya</strong>: ditonton bersama, dibicarakan setelahnya, dan tidak menjadi satu-satunya kegiatan di hari itu.</p>

<div class="cta-inline">
  <div><b>Anak sudah usia 1–3 tahun?</b><span>Toddler Class kami dirancang untuk stimulasi tangan, bukan layar.</span></div>
  <a href="toddler.html">Lihat Toddler →</a>
</div>

<h2>Penutup</h2>
<p>Anak tidak kekurangan kemauan untuk belajar. Anak hanya kekurangan pilihan yang lebih menarik daripada layar. Tugas kita sebagai orang dewasa adalah menyiapkan pilihan itu.</p>
"""
article('artikel-3.html',
        'Anak Susah Lepas dari HP? Ini yang Kami Lakukan di Kelas Montessori',
        'Strategi praktis menghadapi anak kecanduan HP menurut pendekatan Montessori: mengganti bukan melarang, memberi waktu fokus, dan melibatkan tubuh.',
        'Oleh Tim Kurikulum · 20 November 2026 · 5 menit baca', 'Parenting', A3, 'artikel-3.html')

print('done')
