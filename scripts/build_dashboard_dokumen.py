#!/usr/bin/env python3
"""Membangun Pusat Dokumen (satu berkas HTML mandiri) dari data dokumen + struktur asli.

Sumber: dokumen/_struktur_dokumen.json (hasil scripts/extract_doc_structure.py)
Keluaran: dokumen/Dashboard_Dokumen_Kurikulum.html
"""
import json
import os
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOK = os.path.join(ROOT, 'repo_almultazam', 'dokumen')
if not os.path.exists(os.path.join(DOK, 'KOSP_Kurikulum_Operasional_AlMultazam.docx')):
    DOK = os.path.join(ROOT, 'dokumen')

META = {
    'K1':  ('KOSP — Kurikulum Operasional', 'Kurikulum', 'kepala_sekolah', ['kepala_sekolah', 'akademik', 'ustadzah'],
            'Dokumen kurikulum resmi: dasar hukum, struktur, CP–TP, program tahunan, modul ajar, asesmen, SDM, kemitraan, evaluasi.'),
    'K2':  ('ATP 32 Pekan TK A & TK B', 'Kurikulum', 'akademik', ['kepala_sekolah', 'akademik', 'ustadzah'],
            'Alur Tujuan Pembelajaran per pekan: 6 lembar, 19 butir kode TP, rekap ketercapaian.'),
    'K3':  ('RPPH 32 Pekan TK A & TK B', 'Kurikulum', 'akademik', ['akademik', 'ustadzah'],
            'Rencana harian 32 pekan, template RPPH, rubrik BB/MB/BSH/BSB.'),
    'K4':  ('Modul Toddler, TPQ & Kindergarten', 'Kurikulum', 'akademik', ['akademik', 'ustadzah'],
            'Toddler 3 tema × 12 pertemuan, TPQ Tilawati 6 level + Tahfidz 24 bulan, Kindergarten.'),
    'K5':  ('Buku Panduan Ustadzah', 'Kurikulum', 'kepala_sekolah', ['akademik', 'ustadzah'],
            'Rutinitas pagi, presentasi 3 tahap, bahasa yang menumbuhkan, penanganan perilaku, 30 hari pertama.'),
    'K6':  ('Formulir Cetak (5 formulir)', 'Kurikulum', 'akademik', ['kepala_sekolah', 'akademik', 'ustadzah'],
            'Kartu tahfidz, kartu tahsin, observasi harian, pembiasaan ibadah, rekap kelas.'),
    'K7':  ('Inventaris Aparatus & Anggaran', 'Kurikulum', 'inventaris', ['kepala_sekolah', 'inventaris'],
            '41 apparatus Montessori + media + sarpras dengan harga dan rekap anggaran Rp72,5 juta.'),
    'K8':  ('Poster Kalender Akademik 2027/2028', 'Kurikulum', 'akademik', ['kepala_sekolah', 'akademik', 'ustadzah'],
            'Poster A3: 32 pekan tema, tanggal penting, alur harian, agenda orang tua.'),
    'K9':  ('Silabus Ekstrakurikuler Berenang & Berkuda', 'Kurikulum', 'akademik', ['kepala_sekolah', 'akademik'],
            '10 sesi berenang + 10 sesi berkuda: adab-fiqih, standar keselamatan, rubrik, anggaran.'),
    'K10': ('Panduan 17 Fieldtrip', 'Kurikulum', 'akademik', ['kepala_sekolah', 'akademik'],
            '17 lokasi: rute, jarak, biaya, perizinan, risiko, lembar kerja anak, template LK.'),
    'K11': ('Panduan Anak Berkebutuhan Khusus', 'Kurikulum', 'kepala_sekolah', ['kepala_sekolah', 'akademik', 'ustadzah'],
            '7 bab + 3 lampiran: non-labeling, alur 7 tahap, akomodasi, RPI 9 komponen, kapasitas inklusi.'),
    'K12': ('Modul Pelatihan Montessori 12 Pertemuan', 'Kurikulum', 'kepala_sekolah', ['kepala_sekolah', 'hrd'],
            '12 sesi × 90 menit selama 6 pekan, rubrik micro teaching 7 aspek, anggaran Rp6,3 juta.'),
    'K13': ('Template Laporan Keuangan Sekolah', 'Kurikulum', 'bendahara', ['kepala_sekolah', 'bendahara'],
            '11 lembar berformula: SPP, penerimaan, pengeluaran, kas, rekap, anggaran vs realisasi, tunggakan.'),
    'K14': ('Rencana Bisnis 5 Tahun', 'Pendirian', 'kepala_sekolah', ['kepala_sekolah'],
            'Proyeksi 2027/28–2031/32, 3 grafik, kebutuhan dana Rp180 juta, NPV/IRR/payback, peta jalan.'),
    'P1':  ('Kebijakan Privasi', 'Legal', 'kepala_sekolah', ['kepala_sekolah', 'akademik'],
            '9 bagian: kategori data, dasar pemrosesan, masa simpan, hak subjek data (UU 27/2022).'),
    'P2':  ('Syarat dan Ketentuan', 'Legal', 'kepala_sekolah', ['kepala_sekolah', 'bendahara', 'akademik'],
            '9 bagian: PPDB, biaya, keterlambatan, pengunduran diri, keselamatan, sengketa.'),
    'P3':  ('Daftar Biaya & Simulasi 2027/2028', 'Komersial', 'bendahara', ['kepala_sekolah', 'bendahara'],
            'Biaya 3 program, simulasi pembayaran berformula, 6 program beasiswa, target & titik impas.'),
}

PERAN = [('kepala_sekolah', 'Kepala Sekolah'), ('akademik', 'Admin Akademik'), ('ustadzah', 'Ustadzah'),
         ('bendahara', 'Bendahara'), ('hrd', 'HRD & Umum'), ('inventaris', 'Petugas Inventaris')]

LAMBANG = {'docx': '📄', 'xlsx': '📊', 'pdf': '📕', 'md': '📝'}


def muat():
    path = os.path.join(DOK, '_struktur_dokumen.json')
    return json.load(open(path, encoding='utf-8'))


def kartu(kode, info):
    judul, kategori, pemilik, audiens, ringkas = META.get(kode, (kode, '-', '-', [], ''))
    jenis = info.get('jenis', '?')
    bagian = info.get('bagian', [])
    chip = ''.join(f'<span class="chip peran-{p}">{p.replace("_", " ")}</span>' for p in audiens)
    rincian = ''.join(
        f'<li>{b["judul"]}' + (f'<span class="det">{b["detail"]}</span>' if b.get('detail') else '') + '</li>'
        for b in bagian)
    return f'''
    <article class="kartu" data-kode="{kode}" data-kat="{kategori}" data-peran="{','.join(audiens)}"
             data-cari="{kode.lower()} {judul.lower()} {ringkas.lower()} {kategori.lower()}">
      <header>
        <span class="kode">{kode}</span>
        <div class="judulwrap"><h3>{judul}</h3><p class="ringkas">{ringkas}</p></div>
        <span class="jenis" title="{jenis}">{LAMBANG.get(jenis, '📄')}</span>
      </header>
      <div class="meta">
        <span class="tag kat">{kategori}</span>
        <span class="tag">{len(bagian)} bagian</span>
        <span class="tag">{info.get('meta', '')}</span>
        <span class="tag">pemilik: {pemilik.replace('_', ' ')}</span>
      </div>
      <div class="audiens">Untuk: {chip}</div>
      <details>
        <summary>Lihat rincian isi ({len(bagian)} bagian)</summary>
        <ol class="rincian" start="1">{rincian}</ol>
        <p class="berkas">Berkas: <code>{info.get('file', '')}</code></p>
      </details>
    </article>'''


def bangun():
    data = muat()
    urut = sorted(data.keys(), key=lambda k: (k[0] != 'K', int(''.join(c for c in k if c.isdigit()) or 0)))
    kartu_html = ''.join(kartu(k, data[k]) for k in urut)
    total_bagian = sum(len(v.get('bagian', [])) for v in data.values())
    per_kat = {}
    for k, v in data.items():
        per_kat[META.get(k, ('', '-'))[1]] = per_kat.get(META.get(k, ('', '-'))[1], 0) + 1
    chip_kat = ''.join(f'<button class="filter" data-kat="{c}">{c} <b>{n}</b></button>'
                       for c, n in sorted(per_kat.items()))
    opsi_peran = ''.join(f'<option value="{p}">{l}</option>' for p, l in PERAN)
    tanggal = dt.date.today().strftime('%d %B %Y')

    html = f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pusat Dokumen Kurikulum & Operasional — Al-Multazam Montessori</title>
<style>
  :root{{--hijau:#0f4d3a;--hijau2:#1a6b52;--emas:#c9a227;--krem:#f7efd6;--kertas:#fdfbf6;--tinta:#22312b;--abu:#5f7168;--garis:#e2ded4}}
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;background:var(--kertas);color:var(--tinta);line-height:1.6}}
  header.top{{background:linear-gradient(160deg,var(--hijau),var(--hijau2));color:#fff;padding:26px 0 22px}}
  .wrap{{width:min(1180px,94vw);margin:0 auto}}
  .brand{{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap}}
  .brand h1{{margin:0;font-size:clamp(1.25rem,3vw,1.7rem)}}
  .brand p{{margin:6px 0 0;color:#cfe3da;font-size:.88rem;max-width:70ch}}
  .stat{{display:flex;gap:22px;margin-top:16px;flex-wrap:wrap}}
  .stat div{{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:10px 16px;min-width:118px}}
  .stat b{{display:block;font-size:1.35rem;color:#fff}}
  .stat span{{font-size:.76rem;color:#cfe3da;letter-spacing:.4px;text-transform:uppercase}}
  .alat{{position:sticky;top:0;z-index:20;background:var(--kertas);border-bottom:1px solid var(--garis);padding:12px 0}}
  .alat .baris{{display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
  input[type=search],select{{padding:9px 12px;border:1px solid #cfd8d3;border-radius:9px;font:inherit;font-size:.9rem;background:#fff;min-width:200px}}
  .filter{{border:1px solid var(--garis);background:#fff;border-radius:999px;padding:7px 14px;font:inherit;font-size:.84rem;cursor:pointer;color:var(--tinta)}}
  .filter b{{color:var(--hijau);margin-left:4px}}
  .filter.aktif{{background:var(--hijau);color:#fff;border-color:var(--hijau)}}
  .filter.aktif b{{color:var(--emas)}}
  main{{padding:22px 0 50px}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}}
  .kartu{{background:#fff;border:1px solid var(--garis);border-radius:14px;padding:16px 16px 12px;box-shadow:0 1px 3px rgba(15,77,58,.06);display:flex;flex-direction:column}}
  .kartu header{{display:flex;gap:10px;align-items:flex-start}}
  .kode{{flex:0 0 auto;background:var(--hijau);color:#fff;font-weight:700;font-size:.78rem;border-radius:8px;padding:5px 9px;letter-spacing:.5px}}
  .judulwrap h3{{margin:0;font-size:.98rem;line-height:1.3;color:var(--hijau)}}
  .ringkas{{margin:6px 0 0;font-size:.82rem;color:var(--abu)}}
  .jenis{{margin-left:auto;font-size:1.1rem}}
  .meta{{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 6px}}
  .tag{{font-size:.7rem;background:var(--krem);border:1px solid #e6dcbd;border-radius:6px;padding:2px 7px;color:#6b5c1f}}
  .tag.kat{{background:#e8f2ed;border-color:#c9e2d6;color:var(--hijau)}}
  .audiens{{font-size:.75rem;color:var(--abu);margin-bottom:8px}}
  .chip{{display:inline-block;background:#eef3f1;border:1px solid #d8e6df;border-radius:999px;padding:1px 8px;margin:0 4px 3px 0;font-size:.7rem;color:var(--hijau2)}}
  details{{margin-top:auto;border-top:1px dashed var(--garis);padding-top:10px}}
  summary{{cursor:pointer;font-size:.82rem;font-weight:600;color:var(--hijau2)}}
  .rincian{{margin:10px 0 0;padding-left:20px;font-size:.8rem;color:#33463d;max-height:260px;overflow:auto}}
  .rincian li{{margin-bottom:6px}}
  .rincian .det{{display:block;color:var(--abu);font-size:.74rem}}
  .berkas{{font-size:.7rem;color:var(--abu);margin:10px 0 0;word-break:break-all}}
  code{{background:#f4f1e6;padding:1px 4px;border-radius:4px}}
  .kosong{{padding:40px;text-align:center;color:var(--abu)}}
  footer{{background:var(--hijau);color:#cfe3da;padding:22px 0;font-size:.82rem}}
  footer b{{color:#fff}}
  @media print{{
    .alat,footer{{display:none}}
    body{{background:#fff}}
    .kartu{{break-inside:avoid;box-shadow:none}}
    details{{display:block}}
    details>summary{{list-style:none}}
    .grid{{grid-template-columns:1fr 1fr}}
  }}
</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <div class="brand">
      <div>
        <h1>Pusat Dokumen Kurikulum &amp; Operasional</h1>
        <p>TK Al-Multazam Islamic Montessori School · YPI Al-Multazam Mojokerto — satu pintu untuk seluruh
           dokumen kurikulum, pendirian, legal, dan komersial. Rincian isi diekstrak langsung dari berkas aslinya.</p>
      </div>
      <div style="text-align:right;font-size:.8rem;color:#cfe3da">
        <div>Diperbarui {tanggal}</div>
        <div>SIMS v1.3.6 · modul Dokumen &amp; Kurikulum</div>
      </div>
    </div>
    <div class="stat">
      <div><b>{len(data)}</b><span>Dokumen</span></div>
      <div><b>{total_bagian}</b><span>Bagian terdaftar</span></div>
      <div><b>{per_kat.get("Kurikulum", 0)}</b><span>Dokumen kurikulum</span></div>
      <div><b>{len(PERAN)}</b><span>Peran pengguna</span></div>
    </div>
  </div>
</header>

<div class="alat">
  <div class="wrap baris">
    <input type="search" id="cari" placeholder="Cari dokumen, bab, atau kata kunci…" aria-label="Cari dokumen">
    <select id="peran" aria-label="Filter peran">
      <option value="">Semua peran</option>
      {opsi_peran}
    </select>
    <button class="filter aktif" data-kat="">Semua <b>{len(data)}</b></button>
    {chip_kat}
    <button class="filter" id="buka" title="Buka/tutup semua rincian">Buka semua</button>
  </div>
</div>

<main>
  <div class="wrap">
    <div class="grid" id="grid">{kartu_html}
    </div>
    <p class="kosong" id="kosong" hidden>Tidak ada dokumen yang cocok dengan filter ini.</p>
  </div>
</main>

<footer>
  <div class="wrap">
    <b>TK Al-Multazam Islamic Montessori School</b> · Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto 61364 ·
    +62 856-7300-519 · almultazammojokerto@gmail.com<br>
    Dokumen internal. Hak akses per peran diatur di SIMS; peta akses: <code>dokumen/Matriks_Akses_Dokumen.md</code>.
  </div>
</footer>

<script>
(function(){{
  var kartu = Array.prototype.slice.call(document.querySelectorAll('.kartu'));
  var cari = document.getElementById('cari');
  var peran = document.getElementById('peran');
  var chips = Array.prototype.slice.call(document.querySelectorAll('.filter[data-kat]'));
  var katAktif = '';
  var terbuka = false;

  function terapkan(){{
    var q = (cari.value || '').toLowerCase().trim();
    var p = peran.value;
    var tampil = 0;
    kartu.forEach(function(k){{
      var okKat = !katAktif || k.dataset.kat === katAktif;
      var okPeran = !p || (',' + k.dataset.peran + ',').indexOf(',' + p + ',') !== -1;
      var okCari = !q || k.dataset.cari.indexOf(q) !== -1 ||
                   k.querySelector('.rincian').textContent.toLowerCase().indexOf(q) !== -1;
      var ok = okKat && okPeran && okCari;
      k.hidden = !ok;
      if (ok) tampil++;
    }});
    document.getElementById('kosong').hidden = tampil > 0;
  }}

  cari.addEventListener('input', terapkan);
  peran.addEventListener('change', terapkan);
  chips.forEach(function(c){{
    c.addEventListener('click', function(){{
      chips.forEach(function(x){{ x.classList.remove('aktif'); }});
      c.classList.add('aktif');
      katAktif = c.dataset.kat;
      terapkan();
    }});
  }});
  document.getElementById('buka').addEventListener('click', function(){{
    terbuka = !terbuka;
    document.querySelectorAll('.kartu details').forEach(function(d){{ d.open = terbuka; }});
    this.textContent = terbuka ? 'Tutup semua' : 'Buka semua';
  }});
}})();
</script>
</body>
</html>
'''
    out = os.path.join(DOK, 'Dashboard_Dokumen_Kurikulum.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('tersimpan:', out, round(len(html)/1024, 1), 'KB —', len(data), 'dokumen,', total_bagian, 'bagian')


if __name__ == '__main__':
    bangun()
