#!/usr/bin/env python3
"""Membangun DASBOR PER DOKUMEN (K1…P3) dari _detail_dokumen.json.

Keluaran:
  1. dokumen/Dashboard_Dokumen_Kurikulum.html  — satu berkas berisi indeks + 17 dasbor (klik kartu → dasbor)
  2. dokumen/dasbor/K1.html … P3.html         — 17 dasbor terpisah (untuk dibagikan / dicetak per dokumen)
"""
import html
import json
import os
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOK = os.path.join(ROOT, 'repo_almultazam', 'dokumen')
if not os.path.exists(os.path.join(DOK, 'KOSP_Kurikulum_Operasional_AlMultazam.docx')):
    DOK = os.path.join(ROOT, 'dokumen')

META = {
    'K1': ('KOSP — Kurikulum Operasional Satuan Pendidikan', 'Kurikulum', 'Kepala Sekolah',
           ['kepala_sekolah', 'akademik', 'ustadzah'],
           'Dokumen kurikulum resmi sekolah: dasar hukum, visi-misi, struktur kurikulum, CP–TP, program tahunan, modul ajar, asesmen, pengelolaan kelas, SDM, kemitraan, dan evaluasi kurikulum.'),
    'K2': ('ATP 32 Pekan TK A & TK B', 'Kurikulum', 'Admin Akademik',
           ['kepala_sekolah', 'akademik', 'ustadzah'],
           'Alur Tujuan Pembelajaran per pekan untuk TK A dan TK B: kode TP, urutan pekan, dan rekap ketercapaian.'),
    'K3': ('RPPH 32 Pekan TK A & TK B', 'Kurikulum', 'Admin Akademik', ['akademik', 'ustadzah'],
           'Rencana Pelaksanaan Pembelajaran Harian 32 pekan, template RPPH, dan rubrik penilaian BB/MB/BSH/BSB.'),
    'K4': ('Modul Toddler, TPQ & Kindergarten', 'Kurikulum', 'Admin Akademik', ['akademik', 'ustadzah'],
           'Kerangka modul tiga program: Toddler (tema × pertemuan), TPQ (Tilawati & Tahfidz), dan Kindergarten.'),
    'K5': ('Buku Panduan Ustadzah', 'Kurikulum', 'Kepala Sekolah', ['akademik', 'ustadzah'],
           'Panduan operasional harian ustadzah: rutinitas, presentasi tiga tahap, bahasa yang menumbuhkan, penanganan perilaku, dan 30 hari pertama.'),
    'K6': ('Formulir Cetak (5 formulir)', 'Kurikulum', 'Admin Akademik',
           ['kepala_sekolah', 'akademik', 'ustadzah'],
           'Lima formulir siap cetak: kartu tahfidz, kartu tahsin, observasi harian, pembiasaan ibadah, dan rekap kelas.'),
    'K7': ('Inventaris Aparatus & Anggaran', 'Kurikulum', 'Petugas Inventaris',
           ['kepala_sekolah', 'inventaris'],
           'Daftar pengadaan apparatus Montessori, media & buku, furnitur/sarpras beserta anggarannya.'),
    'K8': ('Poster Kalender Akademik 2027/2028', 'Kurikulum', 'Admin Akademik',
           ['kepala_sekolah', 'akademik', 'ustadzah'],
           'Poster kalender akademik: 32 pekan tema, tanggal penting, alur harian, dan agenda orang tua.'),
    'K9': ('Silabus Ekstrakurikuler Berenang & Berkuda', 'Kurikulum', 'Admin Akademik',
           ['kepala_sekolah', 'akademik'],
           'Silabus 10 sesi berenang dan 10 sesi berkuda: tujuan, adab-fiqih, keselamatan, rubrik, dan anggaran.'),
    'K10': ('Panduan 17 Fieldtrip', 'Kurikulum', 'Admin Akademik', ['kepala_sekolah', 'akademik'],
           'Panduan 17 lokasi fieldtrip: rute, jarak, biaya, perizinan, risiko, lembar kerja anak, dan template LK.'),
    'K11': ('Panduan Anak Berkebutuhan Khusus (ABK)', 'Kurikulum', 'Kepala Sekolah',
           ['kepala_sekolah', 'akademik', 'ustadzah'],
           'Panduan layanan ABK: prinsip non-labeling, alur 7 tahap, tanda per usia, akomodasi, RPI, dan kapasitas inklusi.'),
    'K12': ('Modul Pelatihan Montessori 12 Pertemuan', 'Kurikulum', 'Kepala Sekolah',
           ['kepala_sekolah', 'hrd'],
           'Kurikulum pelatihan ustadzah baru: 12 sesi, peta kompetensi, rincian sesi, rubrik micro teaching, portofolio, anggaran.'),
    'K13': ('Template Laporan Keuangan Sekolah', 'Kurikulum', 'Bendahara',
           ['kepala_sekolah', 'bendahara'],
           'Buku kerja keuangan berformula: daftar siswa, SPP tahunan, penerimaan, pengeluaran, kas harian, rekap, anggaran vs realisasi, tunggakan.'),
    'K14': ('Rencana Bisnis 5 Tahun', 'Pendirian', 'Kepala Sekolah', ['kepala_sekolah'],
           'Rencana bisnis 2027/28–2031/32: proyeksi, grafik, kebutuhan dana, NPV/IRR/payback, sensitivitas, risiko, peta jalan.'),
    'P1': ('Kebijakan Privasi', 'Legal', 'Kepala Sekolah', ['kepala_sekolah', 'akademik'],
           'Kebijakan privasi data murid, orang tua, dan pegawai sesuai UU 27/2022 (PDP).'),
    'P2': ('Syarat dan Ketentuan', 'Legal', 'Kepala Sekolah', ['kepala_sekolah', 'bendahara', 'akademik'],
           'Syarat dan ketentuan layanan pendidikan: PPDB, biaya, keterlambatan, pengunduran diri, keselamatan, sengketa.'),
    'P3': ('Daftar Biaya & Simulasi 2027/2028', 'Komersial', 'Bendahara',
           ['kepala_sekolah', 'bendahara'],
           'Daftar biaya tiga program, simulasi pembayaran, kebijakan beasiswa, serta target dan titik impas.'),
}

TERKAIT = {
    'K1': ['K2', 'K3', 'K4', 'K11', 'K5'],
    'K2': ['K3', 'K1', 'K8'],
    'K3': ['K2', 'K5', 'K6', 'K8'],
    'K4': ['K2', 'K3', 'K9'],
    'K5': ['K3', 'K11', 'K12', 'K6'],
    'K6': ['K3', 'K5', 'K2'],
    'K7': ['K14', 'K13', 'K1'],
    'K8': ['K2', 'K3', 'K10'],
    'K9': ['K10', 'K3', 'K7'],
    'K10': ['K9', 'K8', 'K7'],
    'K11': ['K5', 'K1', 'K3'],
    'K12': ['K5', 'K1', 'K11'],
    'K13': ['P3', 'K14', 'K7'],
    'K14': ['P3', 'K13', 'K7'],
    'P1': ['P2', 'K13'],
    'P2': ['P1', 'P3', 'K13'],
    'P3': ['K13', 'K14', 'P2'],
}

LANGKAH = {
    'docx': ['Buka berkas Word untuk membaca versi penuh dan mengedit.',
             'Gunakan daftar bagian di samping untuk melompat ke bab tertentu.',
             'Cetak halaman ini (Ctrl+P) sebagai lembar verifikasi saat rapat.'],
    'xlsx': ['Buka berkas Excel untuk mengisi data; kolom berformula jangan ditimpa manual.',
             'Angka pada dasbor dihitung ulang dari isi berkas, jadi bisa dipakai sebagai pemeriksaan cepat.',
             'Cetak halaman ini untuk lampiran laporan.'],
    'pdf': ['Buka berkas PDF untuk versi siap cetak (ukuran kertas sudah diatur).',
            'Gunakan dasbor ini untuk mencari isi halaman tanpa membuka PDF.',
            'Cetak halaman ini bila perlu ringkasan untuk arsip.'],
    'md': ['Buka berkas Markdown dengan editor teks apa pun.',
           'Gunakan daftar bagian di samping untuk melihat kerangka modul.',
           'Cetak halaman ini untuk lampiran rapat.'],
}

PERAN_LABEL = {'kepala_sekolah': 'Kepala Sekolah', 'akademik': 'Admin Akademik', 'ustadzah': 'Ustadzah',
               'bendahara': 'Bendahara', 'hrd': 'HRD & Umum', 'inventaris': 'Petugas Inventaris',
               'orang_tua': 'Orang Tua'}


def e(t):
    return html.escape(str(t if t is not None else ''))


def rupiah(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        return str(n)
    return 'Rp' + f'{n:,}'.replace(',', '.')


def tabel_html(header, baris, judul=''):
    if not header and not baris:
        return ''
    kepala = ''.join(f'<th>{e(h)}</th>' for h in header)
    isi = ''
    for r in baris:
        sel = ''.join(f'<td>{e(c)}</td>' for c in r)
        isi += f'<tr>{sel}</tr>'
    return (f'<div class="tabelwrap">{f"<div class=tabjudul>{e(judul)}</div>" if judul else ""}'
            f'<table><thead><tr>{kepala}</tr></thead><tbody>{isi}</tbody></table></div>')


CSS = """
:root{--hijau:#0f4d3a;--hijau2:#1a6b52;--emas:#c9a227;--krem:#f7efd6;--kertas:#fdfbf6;--tinta:#22312b;--abu:#5f7168;--garis:#e2ded4}
*{box-sizing:border-box}
body{margin:0;font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;background:var(--kertas);color:var(--tinta);line-height:1.62}
a{color:var(--hijau2)}
.wrap{width:min(1220px,95vw);margin:0 auto}
.top{background:linear-gradient(160deg,var(--hijau),var(--hijau2));color:#fff;padding:16px 0 20px}
.crumb{font-size:.78rem;color:#cfe3da;margin-bottom:8px}
.crumb a{color:#fff;text-decoration:none;border-bottom:1px dotted rgba(255,255,255,.5)}
.judulbaris{display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap}
.kode{background:var(--emas);color:#2a2205;font-weight:800;border-radius:10px;padding:8px 12px;font-size:1rem;letter-spacing:.5px}
.top h1{margin:0;font-size:clamp(1.15rem,2.6vw,1.5rem);line-height:1.25}
.top .sub{color:#cfe3da;font-size:.85rem;margin-top:4px}
.aksi{margin-left:auto;display:flex;gap:8px;flex-wrap:wrap}
.btn{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.35);color:#fff;border-radius:9px;padding:8px 13px;font:inherit;font-size:.8rem;cursor:pointer;text-decoration:none;display:inline-block}
.btn:hover{background:rgba(255,255,255,.22)}
.btn.emas{background:var(--emas);border-color:var(--emas);color:#2a2205;font-weight:600}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:16px}
.kpi div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:11px;padding:9px 13px}
.kpi b{display:block;font-size:1.15rem;color:#fff}
.kpi span{font-size:.7rem;letter-spacing:.5px;text-transform:uppercase;color:#cfe3da}
.layout{display:grid;grid-template-columns:250px 1fr;gap:22px;padding:20px 0 46px;align-items:start}
aside{position:sticky;top:14px;background:#fff;border:1px solid var(--garis);border-radius:13px;padding:14px;max-height:calc(100vh - 28px);overflow:auto}
aside h4{margin:0 0 8px;font-size:.74rem;text-transform:uppercase;letter-spacing:.7px;color:var(--abu)}
aside ol{margin:0 0 14px;padding-left:20px;font-size:.78rem;max-height:46vh;overflow:auto}
aside ol li{margin-bottom:5px}
aside ol a{text-decoration:none;color:var(--tinta)}
aside ol a:hover{color:var(--hijau2);text-decoration:underline}
.info{font-size:.75rem;border-top:1px solid var(--garis);padding-top:10px;color:var(--abu);word-break:break-word;overflow-wrap:anywhere}
.info b{color:var(--tinta);font-weight:600}
section.kartu{background:#fff;border:1px solid var(--garis);border-radius:14px;padding:16px 18px;margin-bottom:16px;box-shadow:0 1px 3px rgba(15,77,58,.05)}
section.kartu>h2{margin:0 0 4px;font-size:1rem;color:var(--hijau)}
section.kartu>.ket{font-size:.78rem;color:var(--abu);margin:0 0 12px}
.bagian{border-top:1px solid #eef0ec;padding:12px 0 4px}
.bagian:first-of-type{border-top:none}
.bagian h3{margin:0 0 6px;font-size:.88rem;color:var(--jijau,#0f4d3a);display:flex;gap:8px;align-items:baseline}
.bagian h3 .n{background:#eef3f1;color:var(--hijau2);border-radius:6px;padding:1px 7px;font-size:.72rem}
.bagian p{margin:0 0 8px;font-size:.83rem;color:#33463d}
.tabelwrap{overflow:auto;max-height:340px;border:1px solid var(--garis);border-radius:10px;margin:8px 0 12px}
.tabjudul{position:sticky;top:0;background:var(--krem);border-bottom:1px solid #e6dcbd;font-size:.72rem;color:#6b5c1f;padding:5px 9px}
table{border-collapse:collapse;width:100%;font-size:.76rem}
th,td{border-bottom:1px solid #eef0ec;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#f4f7f5;color:var(--hijau);font-size:.72rem;position:sticky;top:0}
tbody tr:nth-child(even){background:#fbfdfc}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.kotak{background:#f7faf8;border:1px solid #dfeae4;border-radius:10px;padding:11px 13px;font-size:.8rem}
.kotak b{color:var(--hijau)}
.angka{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
.angka div{background:var(--krem);border:1px solid #e6dcbd;border-radius:10px;padding:10px 12px;font-size:.78rem}
.angka b{display:block;font-size:1rem;color:#6b5c1f}
.angka span{color:#7a6a2a}
.chip{display:inline-block;background:#eef3f1;border:1px solid #d8e6df;border-radius:999px;padding:2px 9px;font-size:.72rem;margin:0 5px 4px 0;color:var(--hijau2)}
.terkait a{display:inline-block;margin:0 8px 8px 0;padding:6px 11px;border:1px solid var(--garis);border-radius:9px;text-decoration:none;font-size:.78rem;background:#fff}
.terkait a:hover{border-color:var(--hijau2);background:#f4faf7}
footer{background:var(--hijau);color:#cfe3da;padding:18px 0;font-size:.78rem}
footer b{color:#fff}
.petunjuk{font-size:.78rem;color:var(--abu);margin:0;padding-left:18px}
.petunjuk li{margin-bottom:4px}
@media(max-width:860px){.layout{grid-template-columns:1fr}aside{position:static;order:-1}}
@media print{
  .top .aksi,aside,footer .cetak{display:none}
  body{background:#fff}
  .layout{display:block}
  section.kartu{break-inside:avoid;box-shadow:none}
  .tabelwrap{max-height:none;overflow:visible}
  th{position:static}
}
"""


def blok_bagian(kode, nomor, bagian):
    judul = bagian.get('judul') or f'Bagian {nomor}'
    teks = bagian.get('teks') or ''
    tabel = bagian.get('tabel') or []
    isi_tabel = ''
    for t in tabel:
        isi_tabel += tabel_html(t.get('header') or [], t.get('baris') or [],
                                t.get('judul') or 'Tabel')
    return f"""
      <div class="bagian" id="{kode}-bag-{nomor}">
        <h3><span class="n">{nomor}</span>{e(judul)}</h3>
        {f'<p>{e(teks)}</p>' if teks else ''}
        {isi_tabel}
      </div>"""


def blok_lembar(kode, nomor, l):
    stat = ''
    KATA_UANG = ('rp', 'total', 'subtotal', 'spp', 'anggaran', 'pendapatan', 'nominal', 'biaya')
    kolom_uang = [c for c in l.get('kolom_stat', []) if any(k in c['kolom'].lower() for k in KATA_UANG)]
    for c in kolom_uang[:4]:
        nilai = c['total']
        tampil = rupiah(nilai) if nilai >= 100000 else f'{nilai:,.0f}'.replace(',', '.')
        stat += (f'<div><b>{e(tampil)}</b><span>{e(c["kolom"])} · {c["n"]} baris '
                 f'(min {rupiah(c["min"]) if c["min"]>=100000 else c["min"]} – maks '
                 f'{rupiah(c["maks"]) if c["maks"]>=100000 else c["maks"]})</span></div>')
    hitung = ''
    if l.get('nilai_hitung'):
        hitung = (f'<div class="kotak" style="margin:8px 0"><b>{e(l["nilai_hitung"]["label"])}:</b> '
                  f'{rupiah(l["nilai_hitung"]["nilai"])}</div>')
    return f"""
      <div class="bagian" id="{kode}-bag-{nomor}">
        <h3><span class="n">{nomor}</span>{e(l['nama'])}</h3>
        <p>{e(l.get('judul') or '')} · {l['baris']} baris × {l['kolom']} kolom · {l['rumus']} sel berformula</p>
        {hitung}
        {f'<div class="angka">{stat}</div>' if stat else ''}
        {tabel_html(l.get('header') or [], l.get('cuplikan') or [], 'Cuplikan isi (baris awal)')}
      </div>"""


def blok_halaman(kode, nomor, h):
    baris = ''.join(f'<li>{e(b)}</li>' for b in (h.get('baris') or [])[:18])
    return f"""
      <div class="bagian" id="{kode}-bag-{nomor}">
        <h3><span class="n">{nomor}</span>Halaman {h['no']} <span style="font-weight:400;color:#5f7168">· {h.get('kata',0)} kata</span></h3>
        <p>{e(h.get('teks') or '')}</p>
        {f'<ul class="petunjuk">{baris}</ul>' if baris else ''}
      </div>"""


def halaman_dokumen(kode, d, standalone=True, tautan_berkas=''):
    judul, kat, pemilik, aud, ringkas = META[kode]
    jenis = d['jenis']
    isi = d['isi']
    stat = d['stat']
    angka = d.get('angka_kunci') or []

    # KPI
    if jenis == 'xlsx':
        nilai_utama = stat.get('nilai_pengadaan') or (angka[0]['nilai'] if angka else None)
        kpi = [(len(isi), 'Lembar kerja'), (stat.get('rumus_total', 0), 'Sel berformula'),
               (f"{stat.get('baris_total', 0):,}".replace(',', '.'), 'Baris data'),
               (rupiah(nilai_utama) if nilai_utama else '—',
                'Nilai pengadaan' if stat.get('nilai_pengadaan') else 'Angka terbesar')]
    elif jenis == 'pdf':
        kpi = [(stat.get('halaman_total', 0), 'Halaman'), (f"{stat.get('kata', 0):,}".replace(',', '.'), 'Kata'),
               (len(isi), 'Bagian'), (d['ukuran_kb'], 'KB berkas')]
    else:
        kpi = [(len(isi), 'Bagian/bab'), (stat.get('tabel_total', 0), 'Tabel'),
               (f"{stat.get('kata', 0):,}".replace(',', '.'), 'Kata'), (d['ukuran_kb'], 'KB berkas')]
    kpi_html = ''.join(f'<div><b>{e(n)}</b><span>{e(l)}</span></div>' for n, l in kpi)

    # navigasi + isi
    nav, badan = '', ''
    for i, b in enumerate(isi, 1):
        nama = b.get('nama') if jenis == 'xlsx' else (b.get('judul') if jenis != 'pdf' else f"Halaman {b['no']}")
        nav += f'<li><a href="#{kode}-bag-{i}">{e((nama or "")[:52])}</a></li>'
        if jenis == 'xlsx':
            badan += blok_lembar(kode, i, b)
        elif jenis == 'pdf':
            badan += blok_halaman(kode, i, b)
        else:
            badan += blok_bagian(kode, i, b)

    # angka kunci
    if angka:
        angka_html = '<div class="angka">' + ''.join(
            f'<div><b>{rupiah(a["nilai"])}</b><span>{e(a["label"])}<br>{e(a.get("konteks",""))}</span></div>'
            for a in angka) + '</div>'
    else:
        tambahan = (stat.get('angka_tambahan') or [])
        if tambahan:
            angka_html = '<div class="angka">' + ''.join(
                f'<div><b>{e(a["label"])}</b><span>disebut {a.get("kali",1)}× dalam dokumen</span></div>'
                for a in tambahan[:9]) + '</div>' + \
                '<p class="ket">Dokumen ini tidak memuat angka rupiah; yang ditampilkan adalah persen dan jumlah satuan yang disebut.</p>'
        else:
            angka_html = ('<p class="ket">Dokumen ini tidak memuat angka rupiah maupun persen — isinya '
                          'normatif (aturan, alur, atau format).</p>')

    terkait = ''.join(
        f'<a href="#dok-{k}" data-buka="{k}">{k} — {e(META[k][0])}</a>' for k in TERKAIT.get(kode, []) if k in META)
    langkah = ''.join(f'<li>{e(x)}</li>' for x in LANGKAH.get(jenis, []))
    chip = ''.join(f'<span class="chip">{e(PERAN_LABEL.get(p, p))}</span>' for p in aud)
    berkas = d['file']

    # tautan: di berkas mandiri dipakai ../<file>; di aplikasi satu-berkas pakai anchor
    href_berkas = tautan_berkas if tautan_berkas is not None else ('../' + berkas.split('/', 1)[-1])

    return f"""
<div class="dokhalaman" data-kode="{kode}"{'' if standalone else ' style="display:none"'}>
  <div class="top">
    <div class="wrap">
      <div class="crumb">{'<a href="../Dashboard_Dokumen_Kurikulum.html">← Semua dokumen</a>' if standalone else '<a href="#beranda" data-beranda="1">← Semua dokumen</a>'} · Dasbor dokumen</div>
      <div class="judulbaris">
        <span class="kode">{kode}</span>
        <div>
          <h1>{e(judul)}</h1>
          <div class="sub">{e(kat)} · penanggung jawab: {e(pemilik)} · versi 1.0 · status: berlaku · tinjau ulang: 30 Juni 2027</div>
        </div>
        <div class="aksi">
          <button class="btn" onclick="window.print()">Cetak / PDF</button>
          <a class="btn emas" href="{e(href_berkas)}" download>Buka berkas asli</a>
        </div>
      </div>
      <div class="kpi">{kpi_html}</div>
    </div>
  </div>

  <div class="wrap layout">
    <aside>
      <h4>Daftar isi dasbor</h4>
      <ol>
        <li><a href="#ringkas-{kode}">Ringkasan &amp; siapa memakai</a></li>
        {nav}
        <li><a href="#angka-{kode}">Angka kunci</a></li>
        <li><a href="#terkait-{kode}">Dokumen terkait</a></li>
      </ol>
      <div class="info">
        <div><b>Berkas</b><br>{e(berkas)}</div>
        <div style="margin-top:8px"><b>Ukuran</b> {d['ukuran_kb']} KB · <b>Jenis</b> {e(jenis.upper())}</div>
        <div style="margin-top:8px"><b>Diperiksa</b> {e(d.get('diperiksa',''))}</div>
        <div style="margin-top:8px"><b>Pemilik</b> {e(pemilik)}</div>
      </div>
    </aside>

    <main>
      <section class="kartu" id="ringkas-{kode}">
        <h2>Ringkasan &amp; siapa memakai</h2>
        <p class="ket">Dasbor ini dibangun dari isi berkas asli — {stat_ringkas(d)}.</p>
        <p style="font-size:.86rem">{e(ringkas)}</p>
        <div class="grid2">
          <div class="kotak"><b>Untuk siapa</b><br>{chip}</div>
          <div class="kotak"><b>Cara memakai</b><ol class="petunjuk">{langkah}</ol></div>
        </div>
      </section>

      <section class="kartu" id="isi-{kode}">
        <h2>{'Isi per lembar kerja' if jenis == 'xlsx' else ('Isi per halaman' if jenis == 'pdf' else 'Isi dokumen per bab')}</h2>
        <p class="ket">{len(isi)} {'lembar' if jenis == 'xlsx' else ('halaman' if jenis == 'pdf' else 'bagian')} ·
           teks di bawah dipotong agar ringkas; versi penuh ada di berkas asli.</p>
        {badan}
      </section>

      <section class="kartu" id="angka-{kode}">
        <h2>Angka kunci</h2>
        <p class="ket">Diambil langsung dari isi berkas (angka rupiah terbesar lebih dulu).</p>
        {angka_html}
      </section>

      <section class="kartu" id="terkait-{kode}">
        <h2>Dokumen terkait</h2>
        <p class="ket">Dokumen yang paling sering dirujuk bersama dokumen ini.</p>
        <div class="terkait">{terkait}</div>
      </section>
    </main>
  </div>

  <footer><div class="wrap">
    <b>TK Al-Multazam Islamic Montessori School</b> · Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto 61364 ·
    +62 856-7300-519 · almultazammojokerto@gmail.com<br>
    Dasbor dibuat otomatis dari berkas asli ({e(d.get("diperiksa",""))}). Isi resmi tetap berkas {e(berkas)}.
  </div></footer>
</div>"""


def stat_ringkas(d):
    s = d['stat']
    j = d['jenis']
    if j == 'xlsx':
        return f"{s.get('lembar_total',0)} lembar, {s.get('rumus_total',0)} sel berformula, {s.get('baris_total',0)} baris"
    if j == 'pdf':
        return f"{s.get('halaman_total',0)} halaman, {s.get('kata',0)} kata"
    return f"{len(d['isi'])} bagian, {s.get('tabel_total',0)} tabel, {s.get('kata',0)} kata"


def halaman_mandiri(kode, d):
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{kode} — {e(META[kode][0])} · Al-Multazam</title>
<style>{CSS}</style></head><body>
{halaman_dokumen(kode, d, standalone=True)}
</body></html>
"""


def indeks(detail):
    kartu = ''
    total_bagian = 0
    for kode in sorted(detail, key=lambda k: (k[0] != 'K', int(''.join(c for c in k if c.isdigit()) or 0))):
        d = detail[kode]
        judul, kat, pemilik, aud, ringkas = META[kode]
        total_bagian += len(d['isi'])
        chip = ''.join(f'<span class="chip">{e(PERAN_LABEL.get(p, p))}</span>' for p in aud)
        kartu += f"""
    <a class="kartu" href="dasbor/{kode}.html" data-buka="{kode}"
       data-kat="{kat}" data-peran="{','.join(aud)}"
       data-cari="{kode.lower()} {e(judul).lower()} {e(ringkas).lower()} {kat.lower()}">
      <div class="kepala"><span class="kode2">{kode}</span>
        <div><h3>{e(judul)}</h3><p>{e(ringkas)}</p></div></div>
      <div class="meta"><span class="tag">{kat}</span><span class="tag">{len(d['isi'])} {d.get('satuan','bagian')}</span>
        <span class="tag">{e(pemilik)}</span></div>
      <div class="aud">{chip}</div>
      <div class="buka">Buka dasbor {kode} →</div>
    </a>"""
    per_kat = {}
    for kod in detail:
        c = META[kod][1]
        per_kat[c] = per_kat.get(c, 0) + 1
    chip_kat = ''.join(f'<button class="filter" data-kat="{c}">{c} <b>{n}</b></button>' for c, n in sorted(per_kat.items()))
    opsi = ''.join(f'<option value="{p}">{e(l)}</option>' for p, l in PERAN_LABEL.items() if p != 'orang_tua')
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pusat Dokumen — Al-Multazam Montessori</title>
<style>{CSS}
.grid-kartu{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:15px}}
a.kartu{{display:block;text-decoration:none;color:inherit;background:#fff;border:1px solid var(--garis);border-radius:14px;padding:15px 16px;box-shadow:0 1px 3px rgba(15,77,58,.06);transition:transform .12s,border-color .12s}}
a.kartu:hover{{transform:translateY(-2px);border-color:var(--hijau2)}}
a.kartu .kepala{{display:flex;gap:10px;align-items:flex-start}}
a.kartu h3{{margin:0;font-size:.96rem;color:var(--hijau);line-height:1.3}}
a.kartu p{{margin:5px 0 0;font-size:.8rem;color:var(--abu)}}
.kode2{{background:var(--hijau);color:#fff;font-weight:700;font-size:.75rem;border-radius:8px;padding:4px 8px}}
.meta{{display:flex;gap:6px;flex-wrap:wrap;margin:11px 0 6px}}
.tag{{font-size:.7rem;background:var(--krem);border:1px solid #e6dcbd;border-radius:6px;padding:2px 7px;color:#6b5c1f}}
.aud{{margin-bottom:8px}}
.buka{{font-size:.78rem;font-weight:600;color:var(--hijau2);border-top:1px dashed var(--garis);padding-top:9px}}
.alat{{position:sticky;top:0;z-index:20;background:var(--kertas);border-bottom:1px solid var(--garis);padding:11px 0}}
.alat .baris{{display:flex;gap:9px;flex-wrap:wrap;align-items:center}}
input[type=search],select{{padding:9px 12px;border:1px solid #cfd8d3;border-radius:9px;font:inherit;font-size:.88rem;background:#fff}}
.filter{{border:1px solid var(--garis);background:#fff;border-radius:999px;padding:6px 13px;font:inherit;font-size:.82rem;cursor:pointer}}
.filter.aktif{{background:var(--hijau);color:#fff;border-color:var(--hijau)}}
.filter.aktif b{{color:var(--emas)}}
.kosong{{padding:36px;text-align:center;color:var(--abu)}}
</style></head><body>
<div id="beranda">
<div class="top"><div class="wrap">
  <div class="crumb">TK Al-Multazam Islamic Montessori School · YPI Al-Multazam Mojokerto</div>
  <div class="judulbaris"><div>
    <h1>Pusat Dokumen &amp; Dasbor Kurikulum</h1>
    <div class="sub">Klik dokumen mana pun untuk membuka dasbornya sendiri — isi per bab, tabel, lembar kerja, angka kunci, dan dokumen terkait.</div>
  </div></div>
  <div class="kpi">
    <div><b>{len(detail)}</b><span>Dokumen</span></div>
    <div><b>{total_bagian}</b><span>Bagian/lembar</span></div>
    <div><b>{per_kat.get('Kurikulum', 0)}</b><span>Kurikulum</span></div>
    <div><b>{dt.date.today():%d %b %Y}</b><span>Diperbarui</span></div>
  </div>
</div></div>
<div class="alat"><div class="wrap baris">
  <input type="search" id="cari" placeholder="Cari dokumen, bab, atau kata kunci…">
  <select id="peran"><option value="">Semua peran</option>{opsi}</select>
  <button class="filter aktif" data-kat="">Semua <b>{len(detail)}</b></button>
  {chip_kat}
</div></div>
<div class="wrap" style="padding:20px 0 46px">
  <div class="grid-kartu" id="grid">{kartu}</div>
  <p class="kosong" id="kosong" hidden>Tidak ada dokumen yang cocok.</p>
</div>
<footer><div class="wrap"><b>TK Al-Multazam Islamic Montessori School</b> · Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto 61364 ·
+62 856-7300-519<br>Setiap dasbor dokumen dibuat otomatis dari berkas aslinya. Peta akses per peran: dokumen/Matriks_Akses_Dokumen.md</div></footer>
</div>
{dasbor_tersembunyi(detail)}
<script>
(function(){{
  var kartu = [].slice.call(document.querySelectorAll('#grid a.kartu'));
  var cari = document.getElementById('cari'), peran = document.getElementById('peran');
  var chips = [].slice.call(document.querySelectorAll('.filter[data-kat]'));
  var kat = '';
  function terapkan(){{
    var q=(cari.value||'').toLowerCase().trim(), p=peran.value, n=0;
    kartu.forEach(function(k){{
      var ok = (!kat||k.dataset.kat===kat) && (!p||(','+k.dataset.peran+',').indexOf(','+p+',')!==-1)
               && (!q||k.dataset.cari.indexOf(q)!==-1);
      k.hidden=!ok; if(ok)n++;
    }});
    document.getElementById('kosong').hidden = n>0;
  }}
  cari.addEventListener('input',terapkan); peran.addEventListener('change',terapkan);
  chips.forEach(function(c){{c.addEventListener('click',function(){{
    chips.forEach(function(x){{x.classList.remove('aktif')}}); c.classList.add('aktif'); kat=c.dataset.kat; terapkan();
  }})}});

  // navigasi: kartu -> dasbor dokumen (tanpa pindah berkas)
  var semua = [].slice.call(document.querySelectorAll('.dokhalaman'));
  function tampil(kode){{
    document.getElementById('beranda').style.display = kode ? 'none' : '';
    semua.forEach(function(h){{ h.style.display = (h.dataset.kode===kode)?'':'none'; }});
    window.scrollTo({{top:0}});
    if (kode) history.replaceState(null,'','#dok-'+kode); else history.replaceState(null,'',location.pathname);
  }}
  document.addEventListener('click', function(ev){{
    var a = ev.target.closest('[data-buka], [data-beranda]');
    if (!a) return;
    ev.preventDefault();
    if (a.hasAttribute('data-beranda')) return tampil(null);
    tampil(a.dataset.buka);
  }});
  var awal = (location.hash||'').startsWith('#dok-') ? location.hash.slice(5) : null;
  if (awal && document.querySelector('.dokhalaman[data-kode="'+awal+'"]')) tampil(awal);
}})();
</script>
</body></html>
"""


def dasbor_tersembunyi(detail):
    return '\n'.join(halaman_dokumen(kode, d, standalone=False,
                                      tautan_berkas=d['file'].split('/', 1)[-1])
                     for kode, d in detail.items())


def main():
    detail = json.load(open(os.path.join(DOK, '_detail_dokumen.json'), encoding='utf-8'))
    os.makedirs(os.path.join(DOK, 'dasbor'), exist_ok=True)
    # 1. 17 berkas mandiri
    for kode, d in detail.items():
        out = os.path.join(DOK, 'dasbor', f'{kode}.html')
        open(out, 'w', encoding='utf-8').write(halaman_mandiri(kode, d))
    # 2. satu berkas aplikasi: indeks + 17 dasbor
    out = os.path.join(DOK, 'Dashboard_Dokumen_Kurikulum.html')
    open(out, 'w', encoding='utf-8').write(indeks(detail))
    print(f"indeks+dashboard: {out} {round(os.path.getsize(out)/1024)} KB")
    tot = sum(os.path.getsize(os.path.join(DOK, 'dasbor', f)) for f in os.listdir(os.path.join(DOK, 'dasbor')))
    print(f"dasbor mandiri: {len(detail)} berkas, total {round(tot/1024)} KB")


if __name__ == '__main__':
    main()
