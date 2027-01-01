#!/usr/bin/env python3
"""
Pembangun halaman situs Al-Multazam Montessori dengan sistem tampilan v2
(pita parallax + panel translucent, terinspirasi template Parallo).

Halaman yang dibangun ulang dari sini: toddler, tpq, kindergarten, biaya.
Halaman lain (blog, artikel, legal, dokumen cetak) memakai lapisan perbaikan
terpisah — lihat tools/poles_halaman_lain.py.

    python3 tools/buat_halaman_situs.py
"""
import os

OUT = '/home/user/website'
WA = '628567300519'
WA_TANYA = (f'https://wa.me/{WA}?text=Assalamu%27alaikum%2C%20saya%20ingin%20bertanya'
            f'%20tentang%20program%20Al-Multazam%20Montessori.')

NAV = [('#program-utama', 'Program'), ('/biaya.html', 'Biaya'),
       ('/blog.html', 'Artikel'), ('/daftar-online.html', 'Daftar Online')]


# --------------------------------------------------------------------- kerangka
def kepala(judul, deskripsi, kanonik, hero_img, hero_imgset, aktif=''):
    nav = []
    for href, label in [
        ('/toddler.html', 'Toddler'), ('/tpq.html', 'TPQ'),
        ('/kindergarten.html', 'Kindergarten'), ('/biaya.html', 'Biaya'),
        ('/blog.html', 'Artikel'), ('/daftar-online.html', 'Daftar Online')]:
        kls = 'nav__link is-active' if href.strip('/').split('.')[0] == aktif else 'nav__link'
        nav.append(f'      <a class="{kls}" href="{href}">{label}</a>')
    nav = '\n'.join(nav)
    return f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{judul}</title>
<meta name="description" content="{deskripsi}">
<link rel="preload" as="image" href="/assets/img/{hero_img}" imagesrcset="{hero_imgset}" imagesizes="100vw">
<link rel="stylesheet" href="/assets/situs.css">
<link rel="canonical" href="https://almultazammontessori.sch.id/{kanonik}">
<link rel="manifest" href="/site.webmanifest">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<meta name="theme-color" content="#0f4d3a">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:title" content="{judul}">
<meta property="og:description" content="{deskripsi}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://almultazammontessori.sch.id/{kanonik}">
<meta property="og:image" content="https://almultazammontessori.sch.id/icon-512.png">
<meta property="og:locale" content="id_ID">
<meta property="og:site_name" content="Al-Multazam Montessori Mojokerto">
</head>
<body>
<a class="skip-link" href="#isi">Lompat ke isi utama</a>

<header class="site-head">
  <div class="wrap site-head__in">
    <a class="brand" href="/" aria-label="Al-Multazam Montessori — beranda">
      <img class="brand__mark" src="/assets/logo-al-multazam.svg" width="44" height="44" alt="">
      <span class="brand__txt">
        <b>Al-Multazam Montessori</b>
        <span>Mojokerto · Islamic School</span>
      </span>
    </a>
    <nav class="nav" id="nav" aria-label="Navigasi utama">
{nav}
    </nav>
    <div class="nav-cta">
      <a class="btn btn--gold" href="/daftar-online.html">Daftar Sekarang</a>
    </div>
    <button class="burger" type="button" aria-expanded="false" aria-controls="nav"
            aria-label="Buka menu navigasi"><span></span></button>
  </div>
</header>

<main id="isi">
'''


def kaki():
    return f'''
</main>

<footer class="site-foot">
  <div class="wrap">
    <div class="site-foot__grid">
      <div>
        <div class="brand">
          <img class="brand__mark" src="/assets/logo-al-multazam.svg" width="44" height="44" alt="">
          <span class="brand__txt"><b>Al-Multazam Montessori</b>
            <span>Mojokerto · Islamic School</span></span>
        </div>
        <p class="site-foot__desc">Tempat Sholih &amp; Sholihah tumbuh. Sekolah Islam berbasis
          Montessori di bawah Yayasan Pendidikan Islam Al-Multazam Mojokerto, sejak 1994.</p>
      </div>
      <nav aria-label="Program">
        <h4>Program</h4>
        <ul>
          <li><a href="/toddler.html">Toddler Class</a></li>
          <li><a href="/tpq.html">TPQ Class</a></li>
          <li><a href="/kindergarten.html">Kindergarten</a></li>
          <li><a href="/biaya.html">Biaya &amp; Beasiswa</a></li>
          <li><a href="/blog.html">Artikel</a></li>
          <li><a href="/#pilar">8 Stars Program</a></li>
        </ul>
      </nav>
      <nav aria-label="Informasi">
        <h4>Informasi</h4>
        <ul>
          <li><a href="/#metode">Metode Montessori</a></li>
          <li><a href="/#fasilitas">Fasilitas</a></li>
          <li><a href="/daftar-online.html">Pendaftaran Online</a></li>
          <li><a href="/kalender.html">Kalender Akademik</a></li>
          <li><a href="/syarat-ketentuan.html">Syarat &amp; Ketentuan</a></li>
          <li><a href="/kebijakan-privasi.html">Kebijakan Privasi</a></li>
        </ul>
      </nav>
      <div>
        <h4>Kontak</h4>
        <ul>
          <li>Jl. Raya Kepuhanyar No. 24<br>Mojoanyar, Mojokerto, Jawa Timur</li>
          <li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">+62 856-7300-519 (WA)</a></li>
          <li><a href="mailto:almultazammojokerto@gmail.com">almultazammojokerto@gmail.com</a></li>
          <li><a href="https://instagram.com/almultazam.montessori" target="_blank"
                 rel="noopener">Instagram @almultazam.montessori</a></li>
        </ul>
      </div>
    </div>
    <div class="site-foot__bottom">
      <p>&copy; <span data-tahun>2027</span> Al-Multazam Montessori Mojokerto · Bernaung di
        bawah YPI Al-Multazam Mojokerto</p>
      <nav aria-label="Legal">
        <a href="/kebijakan-privasi.html">Kebijakan Privasi</a>
        <a href="/syarat-ketentuan.html">Syarat &amp; Ketentuan</a>
      </nav>
    </div>
  </div>
</footer>

<div class="mobile-cta" aria-label="Aksi cepat">
  <a class="btn btn--wa" href="{WA_TANYA}" target="_blank" rel="noopener">WhatsApp</a>
  <a class="btn btn--gold" href="/daftar-online.html">Daftar Sekarang</a>
</div>

<script src="/assets/situs.js" defer></script>
</body>
</html>
'''


def hero(judul, eyebrow, lead, img, imgset, cta=True, chip=''):
    chip_html = f'<p class="chips" style="margin-top:20px"><span class="chip chip--gold">{chip}</span></p>' if chip else ''
    cta_html = f'''<div class="hero__cta">
            <a class="btn btn--gold" href="/daftar-online.html">Daftar Sekarang</a>
            <a class="btn btn--ghost" href="{WA_TANYA}" target="_blank" rel="noopener">Tanya via WhatsApp</a>
          </div>''' if cta else ''
    return f'''
  <section class="band" data-parallax aria-labelledby="judul-halaman">
    <div class="band__bg" aria-hidden="true">
      <img src="/assets/img/{img}" srcset="{imgset}" sizes="100vw"
           width="1600" height="900" alt="" fetchpriority="high" decoding="async">
    </div>
    <div class="band__scrim" aria-hidden="true"></div>
    <div class="wrap band__inner" style="padding-top:clamp(56px,7vw,88px);padding-bottom:clamp(56px,7vw,88px)">
      <p class="eyebrow">{eyebrow}</p>
      <h1 id="judul-halaman" style="margin-top:16px;font-size:clamp(1.9rem,4.4vw,3.1rem);
        color:#fff;line-height:1.08;letter-spacing:-.03em;max-width:24em">{judul}</h1>
      <p class="hero__lead" style="margin-top:16px">{lead}</p>
      {chip_html}
      {cta_html}
    </div>
  </section>
'''


def faq(daftar):
    isi = '\n'.join(
        f'''        <details>
          <summary>{q}</summary>
          <div class="faq__body">{a}</div>
        </details>''' for q, a in daftar)
    return f'''
  <section class="section" id="faq" aria-labelledby="judul-faq">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">FAQ</p>
        <h2 id="judul-faq">Pertanyaan orang tua</h2>
      </div>
      <div class="faq">
{isi}
      </div>
    </div>
  </section>
'''


def ajakan(judul, isi):
    return f'''
  <section class="band" data-parallax aria-labelledby="judul-ajakan">
    <div class="band__bg" aria-hidden="true">
      <img src="/assets/img/band-ppdb.jpg"
           srcset="/assets/img/band-ppdb-600.jpg 600w, /assets/img/band-ppdb-900.jpg 900w, /assets/img/band-ppdb.jpg 1600w"
           sizes="100vw" width="1600" height="900" alt="" loading="lazy" decoding="async">
    </div>
    <div class="band__scrim" aria-hidden="true"></div>
    <div class="wrap band__inner" style="text-align:center;padding-top:clamp(52px,6vw,76px);
         padding-bottom:clamp(52px,6vw,76px)">
      <h2 id="judul-ajakan" style="color:#fff;font-size:clamp(1.5rem,3vw,2.1rem);max-width:24em;
          margin:0 auto">{judul}</h2>
      <p style="color:#dcece4;max-width:38em;margin:14px auto 0">{isi}</p>
      <div style="display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-top:24px">
        <a class="btn btn--gold" href="/daftar-online.html">Daftar Sekarang →</a>
        <a class="btn btn--ghost" href="{WA_TANYA}" target="_blank" rel="noopener">Chat WhatsApp</a>
      </div>
    </div>
  </section>
'''


def tabel(judul, kepala_kolom, baris, catatan=''):
    th = ''.join(f'<th>{k}</th>' for k in kepala_kolom)
    tr = '\n'.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in baris)
    cap = f'<caption>{judul}</caption>' if judul else ''
    note = f'<p style="font-size:.8rem;color:var(--muted);margin-top:10px">{catatan}</p>' if catatan else ''
    return f'''      <div class="tbl-wrap">
        <table class="tbl">
          {cap}
          <thead><tr>{th}</tr></thead>
          <tbody>
{tr}
          </tbody>
        </table>
      </div>
      {note}'''


IMG = {
    'hero': ('hero-kelas.jpg',
             '/assets/img/hero-kelas-600.jpg 600w, /assets/img/hero-kelas-900.jpg 900w, '
             '/assets/img/hero-kelas.jpg 1600w'),
    'quran': ('band-quran.jpg',
              '/assets/img/band-quran-600.jpg 600w, /assets/img/band-quran-900.jpg 900w, '
              '/assets/img/band-quran.jpg 1600w'),
    'ppdb': ('band-ppdb.jpg',
             '/assets/img/band-ppdb-600.jpg 600w, /assets/img/band-ppdb-900.jpg 900w, '
             '/assets/img/band-ppdb.jpg 1600w'),
    'metode': ('band-metode.jpg',
               '/assets/img/band-metode-600.jpg 600w, /assets/img/band-metode-900.jpg 900w, '
               '/assets/img/band-metode.jpg 1600w'),
}


# ============================================================ halaman: Toddler
def toddler():
    h = kepala(
        'Toddler Class (1–3 Tahun) — Al-Multazam Montessori Mojokerto',
        'Kelas Toddler Al-Multazam Montessori Mojokerto: 60 menit, 4x sebulan, maksimal '
        '10 anak dengan 2 ustadzah. Offline, online, atau home visit. Rp450.000/bulan.',
        'toddler.html', *IMG['hero'], aktif='toddler')
    h += hero(
        'Kelas Toddler: awal yang menyenangkan',
        'Usia 1–3 tahun · Pra-TK',
        'Kami percaya masa kecil seharusnya berjalan lebih lambat dan lebih bermakna. Kelas '
        'Toddler menemani anak di usia emas dengan stimulasi yang tepat, bukan tekanan akademik.',
        *IMG['hero'], chip='Rp450.000 – Rp600.000 / bulan')
    h += f'''
  <section class="section section--tight">
    <div class="wrap">
      <div class="fakta reveal">
        <div><span>Durasi</span><b>60 menit</b>per pertemuan</div>
        <div><span>Frekuensi</span><b>4x per bulan</b>jadwal tetap</div>
        <div><span>Kapasitas</span><b>10 anak</b>2 ustadzah</div>
        <div><span>Fieldtrip</span><b>1x / bulan</b>edukatif</div>
        <div><span>Usia</span><b>1–3 tahun</b>pra-TK</div>
        <div><span>Biaya</span><b>Rp450–600rb</b>per bulan</div>
      </div>
    </div>
  </section>

  <section class="section section--soft" id="program-utama">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Sekilas program</p>
        <h2>Fondasi pertama sebelum sekolah formal</h2>
        <p>Usia 1–3 tahun adalah masa emas pembentukan kemandirian. Kelas Toddler merangsang '
          motorik, bahasa, dan adab pertama anak tanpa tekanan akademik.</p>
      </div>
      <div class="cards cards--3">
        <article class="card reveal"><div class="card__ico" aria-hidden="true">⏱️</div>
          <h3>60 menit, 4x sebulan</h3>
          <p>Durasi pendek yang sesuai rentang fokus anak batita. Tidak membuat anak lelah
            atau rewel.</p></article>
        <article class="card reveal"><div class="card__ico" aria-hidden="true">👩‍🏫</div>
          <h3>10 anak, 2 ustadzah</h3>
          <p>Rasio pengawasan ketat. Setiap anak mendapat pendampingan langsung dan perhatian
            yang aman.</p></article>
        <article class="card reveal"><div class="card__ico" aria-hidden="true">🚌</div>
          <h3>1 fieldtrip setiap bulan</h3>
          <p>Pengenalan dunia nyata: kebun, pasar, taman kota, dan tempat edukasi ramah
            anak.</p></article>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="cards cards--2" style="align-items:start">
        <div class="reveal">
          <div class="section__head section__head--left">
            <p class="eyebrow eyebrow--ink">Alur pertemuan</p>
            <h2>60 menit yang terstruktur</h2>
            <p>Pola yang konsisten membantu anak merasa aman. Anak tahu apa yang akan terjadi —
              dan itu membangun rasa percaya diri.</p>
          </div>
          <div class="chips">
            <span class="chip">✓ Offline di sekolah</span>
            <span class="chip">✓ Online untuk luar kota</span>
            <span class="chip">✓ Private home visit</span>
          </div>
          <p style="margin-top:16px;color:var(--muted);font-size:.92rem">Kelas kelompok kecil di
            kampus Al-Multazam, kelas online untuk keluarga yang sulit menjangkau lokasi, atau
            ustadzah datang ke rumah untuk area Mojokerto.</p>
        </div>
        <div class="card reveal" style="padding:clamp(20px,2.6vw,28px)">
          <div class="timeline">
            <div class="tl"><div class="tl__time">0–5′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Pembukaan</b><span>Salam, doa sebelum belajar, menyanyi</span></div></div>
            <div class="tl"><div class="tl__time">5–15′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Circle Time</b><span>Hafalan surat pendek, hijaiyah, mengenal nama</span></div></div>
            <div class="tl"><div class="tl__time">15–25′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Materi tema</b><span>Tauhid, adab, fiqih, atau sirah sesuai jadwal</span></div></div>
            <div class="tl"><div class="tl__time">25–45′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Montessori activity</b><span>Practical Life &amp; Sensorial: menuang, menyendok, meronce</span></div></div>
            <div class="tl"><div class="tl__time">45–55′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Snack time</b><span>Adab makan, doa, membereskan sendiri</span></div></div>
            <div class="tl"><div class="tl__time">55–60′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Penutupan</b><span>Doa penutup, refleksi, salam</span></div></div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="section section--soft">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Contoh tema</p>
        <h2>Tiga bulan pertama</h2>
        <p>Setiap bulan memiliki tema utama yang menghubungkan nilai keislaman dengan aktivitas
          konkret.</p>
      </div>
'''
    h += tabel('Tema &amp; aktivitas Montessori', ['Bulan', 'Tema', 'Fokus nilai', 'Aktivitas'],
               [('Bulan 1', 'Allah Menciptakanku', 'Tauhid &amp; jati diri',
                 'Transferring, pouring, meronce manik'),
                ('Bulan 2', 'Aku Sayang Keluarga', 'Adab &amp; sosial emosional',
                 'Folding, jug-to-jug, puzzle'),
                ('Bulan 3', 'Aku Cinta Al-Qur\'an', 'Tahsin &amp; tahfidz awal',
                 'Sandpaper huruf, spons, balok alfabet')])
    h += '''
    </div>
  </section>
'''
    h += faq([
        ('Apakah anak usia 1 tahun sudah bisa ikut kelas?',
         'Bisa. Kelas Toddler dirancang untuk usia 1–3 tahun dengan pendampingan intensif dua '
         'ustadzah. Pada dua pertemuan pertama, orang tua atau pengasuh boleh mendampingi di '
         'dalam kelas.'),
        ('Apakah harus sudah bisa lepas dari orang tua?',
         'Tidak. Proses pemisahan dilakukan bertahap. Banyak anak membutuhkan 2–4 pertemuan '
         'sebelum nyaman ditinggal.'),
        ('Apakah ada trial class?',
         'Ya, tersedia trial satu pertemuan sebelum mendaftar. Silakan hubungi tim PPDB untuk '
         'mengatur jadwal.'),
        ('Bagaimana jika anak sakit atau tidak hadir?',
         'Kehadiran tidak dihitung sebagai syarat kelulusan. Namun untuk hasil optimal, '
         'kehadiran rutin sangat dianjurkan. Kelas pengganti dapat diatur sesuai ketersediaan.'),
    ])
    h += ajakan('Amankan kursi si kecil sekarang',
                'Kuota setiap kelas terbatas. Konsultasikan kebutuhan anak Anda dengan tim PPDB '
                'kami — gratis, tanpa komitmen.')
    h += kaki()
    tulis('toddler.html', h)


# ============================================================ halaman: TPQ
def tpq():
    h = kepala(
        'TPQ Class (3–13 Tahun) — Al-Multazam Montessori Mojokerto',
        'TPQ Al-Multazam Montessori Mojokerto: tahsin Tilawati dan tahfidz Juz 30 dalam 24 '
        'bulan. Kelas online & offline, 8x pertemuan per bulan, mulai Rp250.000.',
        'tpq.html', *IMG['quran'], aktif='tpq')
    h += hero(
        'TPQ Class: tahsin &amp; tahfidz yang terukur',
        'Usia 3–13 tahun · Kids &amp; Teens',
        'Program tahsin &amp; tahfidz Al-Qur\'an intensif dengan kurikulum Tilawati, fleksibel '
        'secara online maupun offline. Pendaftaran dibuka setiap bulan.',
        *IMG['quran'], chip='Rp250.000 – Rp400.000 / bulan')
    h += '''
  <section class="section section--tight">
    <div class="wrap">
      <div class="fakta reveal">
        <div><span>Frekuensi</span><b>8x per bulan</b>2x sepekan</div>
        <div><span>Durasi</span><b>75 menit</b>per pertemuan</div>
        <div><span>Kelompok</span><b>3–5 anak</b>sesuai level</div>
        <div><span>Metode</span><b>Tilawati</b>1–6 berjenjang</div>
        <div><span>Target</span><b>Juz 30</b>dalam 24 bulan</div>
        <div><span>Daftar</span><b>Setiap bulan</b>kuota terbatas</div>
      </div>
    </div>
  </section>

  <section class="section section--soft" id="program-utama">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Jenjang Tilawati</p>
        <h2>Enam level, satu jalur yang jelas</h2>
        <p>Setiap level punya target bacaan yang spesifik, sehingga kemajuan anak bisa dilihat —
          bukan dirasa-rasa.</p>
      </div>
'''
    h += tabel('', ['Level', 'Fokus', 'Perkiraan waktu'],
               [('Tilawati 1', 'Huruf hijaiyah &amp; harakat', '2–3 bulan'),
                ('Tilawati 2', 'Sambung huruf, mad dasar', '3–4 bulan'),
                ('Tilawati 3', 'Sukun, tasydid, tanwin', '3–4 bulan'),
                ('Tilawati 4', 'Mad wajib &amp; jaiz, waqaf dasar', '4 bulan'),
                ('Tilawati 5', 'Ghunnah, idgham, ikhfa dasar', '4 bulan'),
                ('Tilawati 6', 'Tajwid lengkap, tartil mandiri', '4–6 bulan')])
    h += '''
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="cards cards--2" style="align-items:start">
        <div class="reveal">
          <div class="section__head section__head--left">
            <p class="eyebrow eyebrow--ink">Peta tahfidz</p>
            <h2>Juz 30 dalam 24 bulan</h2>
            <p>Target disusun realistis: dimulai dari surah terpendek, ditambah murojaah
              berpasangan setiap pertemuan, dan video setoran bulanan untuk orang tua.</p>
          </div>
          <ul class="checks" style="grid-template-columns:1fr">
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Bulan 1–3 · Fondasi</b> — An-Nas s.d. Al-Fil, 44 ayat</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Bulan 4–8 · Penguatan</b> — Al-Humazah s.d. Al-Bayyinah, 62 ayat</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Bulan 9–14 · Perluasan</b> — Al-Qadr s.d. Asy-Syams, 66 ayat</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Bulan 15–20 · Pendalaman</b> — Al-Balad s.d. Al-Buruj, 82 ayat</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Bulan 21–24 · Penyelesaian</b> — Al-Insyiqaq s.d. An-Naba\', 110 ayat</span></li>
          </ul>
        </div>
        <div class="card reveal" style="padding:clamp(20px,2.6vw,28px)">
          <h3 style="font-size:1.05rem;margin-bottom:4px">Satu pertemuan, 75 menit</h3>
          <p style="font-size:.84rem;color:var(--muted)">Talaqqi, tartil, setoran, lalu materi
            8 Stars.</p>
          <div class="timeline" style="margin-top:16px">
            <div class="tl"><div class="tl__time">0–7′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Pembukaan</b><span>Doa, adab majelis ilmu</span></div></div>
            <div class="tl"><div class="tl__time">7–15′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Talaqqi</b><span>Ustadzah membaca, murid menyimak &amp; menirukan</span></div></div>
            <div class="tl"><div class="tl__time">15–35′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Tartil Tilawati</b><span>Kelompok kecil 3–5 anak sesuai level</span></div></div>
            <div class="tl"><div class="tl__time">35–50′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Tahfidz</b><span>Setoran hafalan baru + murojaah</span></div></div>
            <div class="tl"><div class="tl__time">50–65′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Materi 8 Stars</b><span>Tauhid, fiqih, sirah, adab (rotasi)</span></div></div>
            <div class="tl"><div class="tl__time">65–75′</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Penutup</b><span>Catatan capaian, doa, PR murojaah</span></div></div>
          </div>
        </div>
      </div>
    </div>
  </section>
'''
    h += faq([
        ('Apakah TPQ tersedia untuk anak yang belum bisa membaca?',
         'Ya. TPQ Kids dimulai dari pengenalan huruf hijaiyah. Untuk anak usia 7 tahun ke atas '
         'yang belum lancar, tetap mulai dari Tilawati level 1 dengan pendekatan yang sesuai usia.'),
        ('Apakah bisa ikut dari luar Mojokerto?',
         'Bisa. Kelas online menjangkau murid dari berbagai kota dan bahkan luar negeri. Jadwal '
         'disusun berdasarkan zona waktu murid.'),
        ('Apakah pendaftaran dibuka setiap bulan?',
         'Ya, pendaftaran TPQ dibuka setiap bulan dengan kuota per kelas.'),
        ('Apakah ada laporan perkembangan?',
         'Ada. Kartu setoran tahfidz diisi setiap pertemuan, dan rapor naratif diberikan setiap '
         'bulan beserta rekomendasi murojaah di rumah.'),
        ('Apakah anak mendapat sertifikat?',
         'Ya, sertifikat diberikan setiap kali lulus satu level Tilawati, serta sertifikat '
         'tahfidz pada akhir program Juz 30.'),
    ])
    h += ajakan('Mulai tahsin tahun ini',
                'Kelas baru dibuka setiap bulan. Konsultasikan level anak Anda dengan tim PPDB — '
                'gratis, tanpa komitmen.')
    h += kaki()
    tulis('tpq.html', h)


# ============================================================ halaman: Kindergarten
def kindergarten():
    h = kepala(
        'Kindergarten (3–6 Tahun, Ber-NPSN) — Al-Multazam Montessori Mojokerto',
        'Kindergarten Al-Multazam Montessori Mojokerto: kelas formal Montessori Islam, maksimal '
        '15 murid, vertical grouping, 5 area Montessori, 17 fieldtrip per tahun.',
        'kindergarten.html', *IMG['hero'], aktif='kindergarten')
    h += hero(
        'Kindergarten: kelas formal Montessori Islam',
        'Usia 3–6 tahun · Ber-NPSN',
        'Kelas formal Montessori Islam dengan Kurikulum Merdeka, vertical grouping, dan '
        'observasi kesiapan belajar — bukan tes akademik.',
        *IMG['hero'], chip='Rp600.000 – Rp800.000 / bulan')
    h += '''
  <section class="section section--tight">
    <div class="wrap">
      <div class="fakta reveal">
        <div><span>Kapasitas</span><b>15 murid</b>per kelas</div>
        <div><span>Grup kelas</span><b>TK A &amp; TK B</b>vertical grouping</div>
        <div><span>Area belajar</span><b>5 area</b>Montessori</div>
        <div><span>Fieldtrip</span><b>17x / tahun</b>edukatif</div>
        <div><span>Ekstrakurikuler</span><b>Berenang</b>&amp; berkuda</div>
        <div><span>Biaya</span><b>Rp600–800rb</b>per bulan</div>
      </div>
    </div>
  </section>

  <section class="section section--soft" id="program-utama">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Lima area Montessori</p>
        <h2>Yang dipelajari anak setiap hari</h2>
        <p>Bukan hafalan papan tulis, tetapi pengalaman langsung dengan aparatus yang dirancang
          sesuai tahap perkembangan.</p>
      </div>
'''
    h += tabel('', ['Area', 'TK A (3–4 tahun)', 'TK B (4–6 tahun)'],
               [('Practical Life', 'Transfer, pouring, folding, dressing frame',
                 'Menyapu, mencuci, menyiapkan meja, menjahit'),
                ('Sensorial', 'Knob cylinder, pink tower, brown stair',
                 'Cylinder block, color box, geometric cabinet'),
                ('Language', 'Sandpaper letter, kosakata bergambar',
                 'Movable alphabet, menulis, tiga bahasa'),
                ('Math', 'Number rods 1–10, sandpaper number',
                 'Golden beads, spindle box, operasi hitung'),
                ('Culture', 'Nama hewan, buah, bagian tubuh',
                 'Peta dunia, daur hidup, bagian tumbuhan')])
    h += '''
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="cards cards--2" style="align-items:start">
        <div class="card reveal" style="padding:clamp(20px,2.6vw,28px)">
          <h2 style="font-size:1.15rem;margin-bottom:4px">Alur harian</h2>
          <p style="font-size:.84rem;color:var(--muted)">Tenang, teratur, dan penuh makna.</p>
          <div class="timeline" style="margin-top:16px">
            <div class="tl"><div class="tl__time">07.30</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Opening &amp; Circle Time</b><span>Doa, salam, hafalan, hijaiyah</span></div></div>
            <div class="tl"><div class="tl__time">08.00</div><div class="tl__dot"></div>
              <div class="tl__body"><b>My Morning Habit</b><span>Wudhu, sholat Dhuha, Tahfidz &amp; Tahsin</span></div></div>
            <div class="tl"><div class="tl__time">09.00</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Montessori Time</b><span>Eksplorasi lima area &amp; class project</span></div></div>
            <div class="tl"><div class="tl__time">10.00</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Snack Time</b><span>Adab makan &amp; bersih-bersih mandiri</span></div></div>
            <div class="tl"><div class="tl__time">10.45</div><div class="tl__dot"></div>
              <div class="tl__body"><b>Closing</b><span>Refleksi, doa penutup, penjemputan</span></div></div>
          </div>
        </div>
        <div class="reveal">
          <div class="section__head section__head--left">
            <p class="eyebrow eyebrow--ink">Di luar kelas</p>
            <h2>Pengalaman yang membentuk keberanian</h2>
            <p>Anak belajar dari dunia nyata, bukan hanya dari layar dan buku.</p>
          </div>
          <ul class="checks" style="grid-template-columns:1fr">
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>17 fieldtrip / tahun</b> — termasuk wisata sejarah Trowulan dan edukasi
                lingkungan</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Berenang &amp; berkuda</b> — ekstrakurikuler untuk keberanian dan motorik
                kasar</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Laporan harian</b> — setiap anak, setiap hari, melalui WhatsApp</span></li>
            <li><span class="tick" aria-hidden="true">✓</span>
              <span><b>Tahsin for parents</b> — gratis untuk wali murid, tiap pekan</span></li>
          </ul>
        </div>
      </div>
    </div>
  </section>
'''
    h += faq([
        ('Bagaimana cara mendaftar Kindergarten?',
         'Hubungi Account Executive melalui WhatsApp untuk mengatur jadwal sekolah survey. '
         'Setelah itu dilakukan observasi kesiapan belajar, bukan tes akademik. Pengumuman dan '
         'daftar ulang mengikuti jadwal PPDB.'),
        ('Apakah anak harus sudah bisa calistung?',
         'Tidak perlu. Justru anak yang belum bisa membaca dan menulis adalah kondisi normal. '
         'Montessori mengajarkan literasi bertahap dari pengenalan bunyi huruf hingga menulis '
         'mandiri.'),
        ('Bagaimana dengan anak berkebutuhan khusus?',
         'Sejak tahun kedua, sekolah menerima murid inklusi dengan syarat dan pendampingan yang '
         'disepakati bersama orang tua.'),
        ('Apakah Kindergarten sudah memiliki NPSN?',
         'NPSN diterbitkan setelah SK Pendirian dan SK Izin Operasional keluar dari Dinas '
         'Pendidikan Kabupaten Mojokerto, mengikuti jalur yang sama dengan TK Albata Islamic '
         'Montessori School (NPSN 70029052) di Surabaya.'),
        ('Apakah ada kelas untuk orang tua?',
         'Ada. Tahsin for Parents gratis untuk wali murid, ditambah webinar parenting Islam '
         'bulanan dan pertemuan one-on-one dengan ustadzah setiap semester.'),
    ])
    h += ajakan('Kuota 15 murid per kelas',
                'Amankan tempat si kecil dan tumbuhlah bersama komunitas keluarga sholih di '
                'Al-Multazam Montessori Mojokerto.')
    h += kaki()
    tulis('kindergarten.html', h)



# ============================================================ halaman: Biaya
def biaya():
    h = kepala(
        'Biaya & Beasiswa 2027/2028 — Al-Multazam Montessori Mojokerto',
        'Rincian biaya Toddler, TPQ, dan Kindergarten Al-Multazam Montessori Mojokerto tahun '
        'ajaran 2027/2028, plus empat jalur beasiswa. Transparan, tanpa biaya tersembunyi.',
        'biaya.html', *IMG['metode'], aktif='biaya')
    h += hero(
        'Biaya &amp; beasiswa yang transparan',
        'Tahun ajaran 2027/2028',
        'Kami percaya orang tua berhak mengetahui seluruh biaya sejak awal. Tidak ada tambahan '
        'mendadak di tengah tahun ajaran. Dan bila biaya menjadi hambatan, ada jalur beasiswa '
        'yang bisa ditempuh.',
        *IMG['metode'], chip='Uang pendaftaran Rp300.000 · sekali bayar')
    h += f'''
  <section class="section section--tight">
    <div class="wrap">
      <div class="fakta reveal">
        <div><span>Toddler</span><b>Rp450–600rb</b>per bulan</div>
        <div><span>TPQ</span><b>Rp250–400rb</b>per bulan</div>
        <div><span>Kindergarten</span><b>Rp600–800rb</b>per bulan</div>
        <div><span>Diskon saudara</span><b>Hingga 20%</b>anak kedua &amp; ketiga</div>
        <div><span>Pembayaran</span><b>Bulanan</b>atau per semester</div>
        <div><span>Beasiswa</span><b>4 jalur</b>hingga 100%</div>
      </div>
    </div>
  </section>

  <section class="section section--soft" id="program-utama">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Rincian per program</p>
        <h2>Tiga program, biaya yang jelas</h2>
        <p>Angka berikut adalah acuan resmi tahun ajaran 2027/2028. Rincian final tercantum
          dalam brosur PPDB yang diberikan Account Executive.</p>
      </div>
      <div class="cards cards--3" style="align-items:start">
        <div class="reveal">
          <h3 style="font-size:1.05rem;color:var(--green)">Toddler Class</h3>
          <div class="harga"><b>Rp450–600rb</b><span>/bulan</span></div>
          <div style="margin-top:14px">
'''
    h += tabel('', ['Komponen', 'Biaya'],
               [('Uang pendaftaran (sekali)', 'Rp300.000'),
                ('SPP bulanan', 'Rp450.000'),
                ('Starter kit', 'Rp250.000'),
                ('Fieldtrip bulanan', 'Termasuk'),
                ('Kelas home visit', '+Rp100.000 / sesi')])
    h += '''          </div>
          <p style="font-size:.82rem;color:var(--muted);margin-top:12px">Tersedia paket 3 bulan
            dengan potongan 5%. Kelas online memiliki biaya lebih ringan.</p>
        </div>
        <div class="reveal">
          <h3 style="font-size:1.05rem;color:var(--green)">TPQ Class</h3>
          <div class="harga"><b>Rp250–400rb</b><span>/bulan</span></div>
          <div style="margin-top:14px">
'''
    h += tabel('', ['Komponen', 'Biaya'],
               [('Uang pendaftaran (sekali)', 'Rp150.000'),
                ('TPQ Kids / Teens (8x/bulan)', 'Rp250.000'),
                ('TPQ privat online (4x/bulan)', 'Rp300.000'),
                ('TPQ home visit (4x/bulan)', 'Rp400.000'),
                ('Kit Tilawati &amp; kartu setoran', 'Rp120.000')])
    h += '''          </div>
          <p style="font-size:.82rem;color:var(--muted);margin-top:12px">Pendaftaran dibuka
            setiap bulan. Tidak ada kontrak tahunan — orang tua dapat menghentikan kapan saja.</p>
        </div>
        <div class="reveal">
          <h3 style="font-size:1.05rem;color:var(--green)">Kindergarten</h3>
          <div class="harga"><b>Rp600–800rb</b><span>/bulan</span></div>
          <div style="margin-top:14px">
'''
    h += tabel('', ['Komponen', 'Biaya'],
               [('Uang pendaftaran (sekali)', 'Rp300.000'),
                ('Uang pangkal (sekali)', 'Rp1.500.000'),
                ('SPP bulanan', 'Rp700.000'),
                ('Seragam &amp; atribut', 'Rp650.000'),
                ('Fieldtrip 17x / tahun', 'Termasuk'),
                ('Berenang / berkuda', '+Rp150.000 / bulan')])
    h += '''          </div>
          <p style="font-size:.82rem;color:var(--muted);margin-top:12px">Uang pangkal dapat
            diangsur 3 kali. Potongan 5% untuk pembayaran SPP satu semester di muka.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Beasiswa &amp; keringanan</p>
        <h2>Empat jalur keringanan biaya</h2>
        <p>Kami tidak ingin ada anak yang kehilangan kesempatan belajar karena keterbatasan
          biaya. Setiap pengajuan ditinjau secara adil dan rahasia.</p>
      </div>
      <div class="cards cards--2">
        <article class="card reveal">
          <div class="card__ico" aria-hidden="true">👨‍👩‍👧‍👦</div>
          <h3>Beasiswa saudara kandung · 15–20%</h3>
          <p>Untuk keluarga yang mendaftarkan lebih dari satu anak. Anak kedua 15%, anak ketiga
            dan seterusnya 20% dari SPP — tidak berlaku untuk uang pangkal.</p>
        </article>
        <article class="card reveal">
          <div class="card__ico" aria-hidden="true">📖</div>
          <h3>Beasiswa tahfidz &amp; prestasi · 25–50%</h3>
          <p>Hafal 5 surah pilihan: 25%. Juara lomba tingkat kabupaten: 30%. Hafal Juz 30 saat
            mendaftar: hingga 50%. Dievaluasi setiap semester.</p>
        </article>
        <article class="card reveal">
          <div class="card__ico" aria-hidden="true">🤲</div>
          <h3>Beasiswa dhuafa &amp; yatim · 30–100%</h3>
          <p>Kuota terbatas tiap tahun untuk keluarga yang benar-benar membutuhkan. Wajib
            melampirkan surat keterangan tidak mampu, ditinjau langsung Pengurus Yayasan, dan
            bersifat rahasia.</p>
        </article>
        <article class="card reveal">
          <div class="card__ico" aria-hidden="true">🏫</div>
          <h3>Beasiswa keluarga Al-Multazam · 10–30%</h3>
          <p>Anak tenaga pendidik 30%, anak alumni &amp; santri aktif pesantren 20%, wali murid
            aktif program Tahsin for Parents 10%.</p>
        </article>
      </div>
      <div class="card reveal" style="margin-top:20px;background:var(--green-soft);border-color:#cfe0d6">
        <h3 style="font-size:.95rem">Cara mengajukan beasiswa</h3>
        <p style="margin-top:8px">Sampaikan minat beasiswa saat menghubungi Account Executive →
          isi formulir pengajuan → lampirkan dokumen pendukung (rapor hafalan, piagam, atau surat
          keterangan) → wawancara singkat dengan Kepala Sekolah → keputusan dikeluarkan maksimal
          <b>7 hari kerja</b>. Tidak dipungut biaya apa pun.</p>
      </div>
    </div>
  </section>

  <section class="section section--soft">
    <div class="wrap">
      <div class="section__head reveal">
        <p class="eyebrow eyebrow--ink">Cara pembayaran</p>
        <h2>Tiga langkah sederhana</h2>
      </div>
      <div class="cards cards--3">
        <article class="card reveal"><div class="card__ico" aria-hidden="true">1</div>
          <h3>Daftar &amp; terima invoice</h3>
          <p>Setelah pengumuman PPDB, Anda menerima rincian tagihan resmi melalui WhatsApp
            beserta nomor rekening yayasan.</p></article>
        <article class="card reveal"><div class="card__ico" aria-hidden="true">2</div>
          <h3>Pilih metode bayar</h3>
          <p>Transfer bank, QRIS, atau tunai di kantor sekolah. Bukti transfer dikirim ke
            Account Executive untuk dicatat.</p></article>
        <article class="card reveal"><div class="card__ico" aria-hidden="true">3</div>
          <h3>Terima kuitansi resmi</h3>
          <p>Kuitansi bernomor diterbitkan setiap pembayaran dan diarsipkan. Rekap dikirim tiap
            awal semester.</p></article>
      </div>
    </div>
  </section>
'''
    h += faq([
        ('Apakah ada biaya tersembunyi sepanjang tahun?',
         'Tidak ada. Semua komponen biaya tercantum dalam brosur resmi PPDB. Biaya opsional '
         'seperti ekstrakurikuler berenang atau kelas home visit memang terpisah, tetapi selalu '
         'disampaikan di awal dan tidak wajib.'),
        ('Bisakah uang pangkal diangsur?',
         'Bisa. Uang pangkal Kindergarten dapat diangsur maksimal tiga kali dalam tiga bulan '
         'pertama, tanpa bunga dan tanpa denda.'),
        ('Bagaimana jika anak berhenti di tengah tahun?',
         'SPP dihitung proporsional sesuai bulan pemakaian. Uang pangkal dan uang pendaftaran '
         'tidak dapat dikembalikan karena sudah digunakan untuk pengadaan sarana dan proses '
         'seleksi.'),
        ('Apakah beasiswa bisa digabung dengan diskon lain?',
         'Sistem hanya menerapkan satu jenis keringanan dengan nilai tertinggi, kecuali diskon '
         'saudara kandung yang dapat digabung dengan beasiswa tahfidz sesuai persetujuan yayasan.'),
        ('Apakah harga bisa berubah tahun depan?',
         'Biaya dapat disesuaikan setiap tahun ajaran dengan pemberitahuan tertulis minimal tiga '
         'bulan sebelumnya. Murid yang sudah terdaftar mendapat perlindungan kenaikan maksimal '
         '10% per tahun.'),
        ('Apakah ada biaya pendaftaran ulang setiap tahun?',
         'Tidak ada. Biaya pendaftaran hanya dikenakan sekali saat masuk. Kenaikan tingkat TK A '
         'ke TK B tidak menimbulkan biaya tambahan.'),
    ])
    h += ajakan('Butuh simulasi biaya untuk anak Anda?',
                'Tim PPDB kami dapat menghitungkan total biaya tahun pertama, termasuk '
                'kemungkinan keringanan yang bisa Anda dapatkan.')
    h += kaki()
    tulis('biaya.html', h)



# ============================================================ halaman: Daftar Online
def daftar_online():
    h = kepala(
        'Pendaftaran Online 2027/2028 — Al-Multazam Montessori Mojokerto',
        'Daftar online Al-Multazam Montessori Mojokerto. Nomor pendaftaran diterbitkan langsung, '
        'admin menghubungi Anda melalui WhatsApp maksimal 1x24 jam kerja.',
        'daftar-online.html', *IMG['ppdb'], aktif='daftar-online')
    h += hero(
        'Pendaftaran online 2027/2028',
        'PPDB · Kuota terbatas',
        'Isi formulir di bawah — nomor pendaftaran diterbitkan langsung, dan admin menghubungi '
        'Anda melalui WhatsApp maksimal 1×24 jam kerja untuk menjadwalkan observasi.',
        *IMG['ppdb'], cta=False, chip='Gratis · tanpa biaya di formulir')
    h += f'''
  <section class="section">
    <div class="wrap">
      <div class="cards cards--2" style="align-items:start">
        <div class="glass form-card reveal" style="box-shadow:var(--shadow)">
          <h2 style="font-size:1.15rem;color:var(--green)">Formulir pendaftaran</h2>
          <p style="font-size:.84rem;color:var(--muted);margin-top:4px">Tanda
            <span class="req" aria-hidden="true" style="color:#b3261e">*</span> wajib diisi.</p>
          <form id="formDaftar" novalidate>
            <input type="hidden" id="mulai" value="">
            <div class="grid2">
              <div class="field full">
                <label for="nama_anak">Nama lengkap anak <span class="req" aria-hidden="true">*</span></label>
                <input id="nama_anak" name="nama_anak" required maxlength="90" autocomplete="off"
                       placeholder="Contoh: Aisyah Zahra">
              </div>
              <div class="field">
                <label for="tanggal_lahir">Tanggal lahir <span class="opsi">(opsional)</span></label>
                <input id="tanggal_lahir" name="tanggal_lahir" type="date" max="2027-07-01">
              </div>
              <div class="field">
                <label for="jenis_kelamin">Jenis kelamin <span class="opsi">(opsional)</span></label>
                <select id="jenis_kelamin" name="jenis_kelamin">
                  <option value="">— pilih —</option>
                  <option value="L">Laki-laki</option>
                  <option value="P">Perempuan</option>
                </select>
              </div>
              <div class="field full">
                <label for="program">Program yang dituju <span class="req" aria-hidden="true">*</span></label>
                <select id="program" name="program" required>
                  <option value="">— pilih program —</option>
                  <option value="Toddler Class">Toddler Class (2–3 tahun)</option>
                  <option value="TPQ Class">TPQ Class (4–6 tahun)</option>
                  <option value="Kindergarten">Kindergarten (5–6 tahun)</option>
                </select>
              </div>
              <div class="field">
                <label for="nama_wali">Nama orang tua / wali <span class="req" aria-hidden="true">*</span></label>
                <input id="nama_wali" name="nama_wali" required maxlength="90" autocomplete="name"
                       placeholder="Contoh: Bapak Ahmad Hidayat">
              </div>
              <div class="field">
                <label for="hubungan">Hubungan dengan anak</label>
                <select id="hubungan" name="hubungan">
                  <option value="Ayah">Ayah</option>
                  <option value="Ibu">Ibu</option>
                  <option value="Wali">Wali</option>
                </select>
              </div>
              <div class="field">
                <label for="whatsapp">Nomor WhatsApp aktif <span class="req" aria-hidden="true">*</span></label>
                <input id="whatsapp" name="whatsapp" type="tel" inputmode="tel" required
                       autocomplete="tel" placeholder="08xx xxxx xxxx">
              </div>
              <div class="field">
                <label for="email">Surel <span class="opsi">(opsional)</span></label>
                <input id="email" name="email" type="email" autocomplete="email"
                       placeholder="nama@email.com">
              </div>
              <div class="field full">
                <label for="alamat">Alamat tempat tinggal <span class="opsi">(opsional)</span></label>
                <input id="alamat" name="alamat" autocomplete="street-address"
                       placeholder="Desa/Kelurahan, Kecamatan, Kabupaten">
              </div>
              <div class="field full">
                <label for="pesan">Catatan untuk ustadzah <span class="opsi">(opsional)</span></label>
                <textarea id="pesan" name="pesan" maxlength="400"
                          placeholder="Alergi, kebutuhan khusus, atau jam penjemputan"></textarea>
              </div>
            </div>

            <label class="form-legal" for="setuju">
              <input id="setuju" name="setuju" type="checkbox" required>
              <span>Saya telah membaca dan menyetujui <a href="/kebijakan-privasi.html">Kebijakan
                Privasi</a> serta <a href="/syarat-ketentuan.html">Syarat &amp; Ketentuan</a>
                sekolah, dan bersedia dihubungi melalui WhatsApp.</span>
            </label>

            <!-- jebakan bot: tidak boleh diisi manusia -->
            <div class="sr-only" aria-hidden="true">
              <label for="website">Website</label>
              <input id="website" name="website" tabindex="-1" autocomplete="off">
            </div>

            <button class="btn btn--primary" type="submit" id="kirim">Kirim pendaftaran</button>
            <p class="fine">Data dipakai hanya untuk proses penerimaan murid. Tidak ada biaya yang
              dibebankan melalui formulir ini — biaya formulir PPDB dibayarkan di kantor sekolah.</p>
            <p class="pesan" id="pesanStatus" role="status" aria-live="polite"></p>
            <p style="margin-top:12px;font-size:.82rem">
              <a href="{WA_TANYA}" id="waFallback" target="_blank" rel="noopener"
                 style="color:var(--green);text-decoration:underline">Kirim lewat WhatsApp saja →</a>
            </p>
          </form>
        </div>

        <div class="reveal">
          <div class="section__head section__head--left">
            <p class="eyebrow eyebrow--ink">Setelah formulir terkirim</p>
            <h2>Tiga langkah berikutnya</h2>
            <p>Tidak ada biaya yang dibebankan lewat formulir ini.</p>
          </div>
          <ol class="langkah">
            <li><div><b>Nomor pendaftaran</b><span>Anda menerima nomor seperti
              PPDB-2027-0001. Simpan nomor ini untuk semua komunikasi.</span></div></li>
            <li><div><b>Dihubungi admin</b><span>Maksimal 1×24 jam kerja melalui WhatsApp untuk
              menjadwalkan observasi kesiapan belajar.</span></div></li>
            <li><div><b>Observasi &amp; daftar ulang</b><span>Observasi berlangsung santai,
              tanpa tes akademik. Setelah lolos, Anda menerima rincian biaya resmi.</span></div></li>
          </ol>
          <div class="card" style="margin-top:18px;background:var(--green-soft);border-color:#cfe0d6">
            <b style="display:block;color:var(--green);font-size:.92rem">Butuh bantuan?</b>
            <p style="font-size:.86rem;margin-top:6px">Hubungi tim PPDB:
              <a href="https://wa.me/{WA}" target="_blank" rel="noopener"
                 style="color:var(--green);text-decoration:underline">+62 856-7300-519</a>
              (WA) · Senin–Jumat 07.00–16.00 WIB.</p>
          </div>
        </div>
      </div>
    </div>
  </section>
'''
    h += kaki().replace('<script src="/assets/situs.js" defer></script>',
                        '<script src="/assets/daftar-online.js" defer></script>\n'
                        '<script src="/assets/situs.js" defer></script>')
    tulis('daftar-online.html', h)


def tulis(nama, html):
    path = os.path.join(OUT, nama)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  {nama:<22}{len(html.encode())/1024:6.1f} KB')


if __name__ == '__main__':
    print('membangun halaman program:')
    toddler(); tpq(); kindergarten(); biaya(); daftar_online()
