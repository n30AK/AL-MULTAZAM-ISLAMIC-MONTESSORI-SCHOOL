#!/usr/bin/env python3
"""Membandingkan dan memeriksa konsistensi antar dokumen (bukan menyalin isi).

Keluaran: dokumen/Pembanding_Dokumen.html
  1. K2 (ATP) ↔ K3 (RPPH): apakah setiap pekan di ATP punya baris RPPH, temanya sama?
  2. P3 (daftar biaya) ↔ K13 (template keuangan) ↔ SIMS programs: SPP konsisten?
  3. K7 (anggaran pengadaan) ↔ K14 (rencana bisnis): angka aset awal cocok?
"""
import json
import os
import re
import sqlite3
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOK = os.path.join(ROOT, 'repo_almultazam', 'dokumen')
if not os.path.exists(os.path.join(DOK, 'KOSP_Kurikulum_Operasional_AlMultazam.docx')):
    DOK = os.path.join(ROOT, 'dokumen')
DB = os.path.join(ROOT, 'sims', 'sims.db')


def bersih(t):
    return re.sub(r'\s+', ' ', str(t or '')).strip()


def rupiah(n):
    try:
        return 'Rp' + f'{int(n):,}'.replace(',', '.')
    except (TypeError, ValueError):
        return str(n)


def pekan_angka(t):
    """"1–2" -> (1,2); "17–18" -> (17,18); "32" -> (32,32)."""
    m = re.findall(r'\d+', str(t or ''))
    if not m:
        return None
    a = int(m[0])
    b = int(m[1]) if len(m) > 1 else a
    return (a, b)


# ---------------------------------------------------------------- K2 (ATP)
def baca_atp():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOK, 'ATP_32_Pekan_TKA_TKB.xlsx'), data_only=True)
    kode_tp = []
    ws = wb['Kode TP']
    for row in ws.iter_rows(min_row=5, values_only=True):
        if row[0] and str(row[0]).strip() and row[1]:
            kode_tp.append({'kode': bersih(row[0]), 'elemen': bersih(row[1]),
                            'tp': bersih(row[2]), 'muatan': bersih(row[3])})
    kelas = {}
    for nama, label in (('TK A S1', ('TK A', 1)), ('TK A S2', ('TK A', 2)),
                        ('TK B S1', ('TK B', 1)), ('TK B S2', ('TK B', 2))):
        ws = wb[nama]
        baris = []
        for row in ws.iter_rows(min_row=5, values_only=True):
            if not row[0] or not str(row[0]).strip():
                continue
            baris.append({'pekan': bersih(row[0]), 'tema': bersih(row[1]), 'sub': bersih(row[2]),
                          'tp': bersih(row[3]), 'fokus': bersih(row[4]), 'aktivitas': bersih(row[5]),
                          'indikator': bersih(row[6]) if len(row) > 6 else ''})
        kelas[label] = baris
    return kode_tp, kelas


# ---------------------------------------------------------------- K3 (RPPH)
def baca_rpph():
    from docx import Document
    d = Document(os.path.join(DOK, 'RPPH_32_Pekan_TKA_TKB_AlMultazam.docx'))
    kandidat = []
    for t in d.tables:
        baris = [[bersih(c.text) for c in r.cells] for r in t.rows]
        if not baris or 'Pekan' not in baris[0][0]:
            continue
        for r in baris[1:]:
            if pekan_angka(r[0]):
                kandidat.append({'pekan': r[0], 'tema': (r[1] or '').split('•')[0].strip(),
                                 'isi': r[1], 'pl': r[3] if len(r) > 3 else '',
                                 'sensorial': r[4] if len(r) > 4 else ''})
    # kelompokkan 4 tabel berturut-turut: TK A S1, TK A S2, TK B S1, TK B S2
    hasil, urut = {}, [('TK A', 1), ('TK A', 2), ('TK B', 1), ('TK B', 2)]
    per_tabel = len(kandidat) // 4 if kandidat else 0
    for i, kunci in enumerate(urut):
        hasil[kunci] = kandidat[i * per_tabel:(i + 1) * per_tabel]
    return hasil


def tema_inti(t):
    """Kunci tema: dua kata pertama (tanpa tanda baca) — cukup untuk menilai kesamaan tema."""
    t = bersih(t).split('—')[0]
    kata = re.findall(r'[a-z0-9]+', t.lower())
    return ' '.join(kata[:2])


def banding_pekan(atp, rpph):
    hasil, temuan = [], []
    for kunci in [('TK A', 1), ('TK A', 2), ('TK B', 1), ('TK B', 2)]:
        a, r = atp.get(kunci, []), rpph.get(kunci, [])
        minggu_a = set()
        for x in a:
            p = pekan_angka(x['pekan'])
            if p:
                minggu_a.update(range(p[0], p[1] + 1))
        minggu_r = set()
        for x in r:
            p = pekan_angka(x['pekan'])
            if p:
                minggu_r.update(range(p[0], p[1] + 1))
        baris = []
        for i, x in enumerate(a):
            pasangan = r[i] if i < len(r) else None
            sama = bool(pasangan) and tema_inti(x['tema']) == tema_inti(pasangan['tema'])
            status = 'tidak ada di RPPH' if not pasangan else ('cocok' if sama else 'tema beda')
            baris.append({'pekan': x['pekan'], 'tema_atp': x['tema'], 'tp': x['tp'],
                          'tema_rpph': pasangan['tema'] if pasangan else '',
                          'status': status})
            if status != 'cocok':
                temuan.append({'kelas': f'{kunci[0]} S{kunci[1]}', 'pekan': x['pekan'],
                               'jenis': status,
                               'detail': f"ATP: {x['tema']}" + (f" · RPPH: {pasangan['tema']}" if pasangan else '')})
        hasil.append({'kelas': f'{kunci[0]} · Semester {kunci[1]}', 'baris': baris,
                      'minggu_atp': len(minggu_a), 'minggu_rpph': len(minggu_r),
                      'kurang_di_rpph': sorted(minggu_a - minggu_r),
                      'lebih_di_rpph': sorted(minggu_r - minggu_a)})
    return hasil, temuan


# ---------------------------------------------------------------- biaya
def baca_biaya():
    import openpyxl
    # P3 — daftar biaya resmi
    wb = openpyxl.load_workbook(os.path.join(DOK, 'Daftar_Biaya_dan_Simulasi_2027_2028.xlsx'), data_only=True)
    ws = wb['Daftar Biaya 2027-2028']
    komponen, program = [], []
    for row in ws.iter_rows(min_row=4, values_only=True):
        sel = [bersih(v) for v in row]
        if sel[0] == 'Komponen':
            program = [sel[1], sel[2], sel[3]]
            continue
        if not sel[0]:
            continue
        if sel[0].upper().startswith('TOTAL') or sel[0].lower().startswith('catatan'):
            continue
        komponen.append({'nama': sel[0],
                         'nilai': [int(float(sel[i])) if re.fullmatch(r'[\d\.]+', sel[i] or '') else None
                                   for i in (1, 2, 3)],
                         'sifat': sel[4] if len(sel) > 4 else ''})
    # K13 — contoh baris di template
    wb2 = openpyxl.load_workbook(os.path.join(DOK, 'Template_Laporan_Keuangan_Sekolah.xlsx'), data_only=True)
    ws2 = wb2['Daftar_Siswa']
    contoh = []
    for row in ws2.iter_rows(min_row=5, values_only=True):
        if row[2]:
            contoh.append({'nis': bersih(row[1]), 'nama': bersih(row[2]), 'kelas': bersih(row[3]),
                           'program': bersih(row[4]), 'spp': row[5]})
    return {'program': program, 'komponen': komponen, 'contoh_k13': contoh}


def baca_sims():
    if not os.path.exists(DB):
        return []
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return [dict(r) for r in c.execute(
        'SELECT code, name, monthly_fee, entry_fee, reg_fee, capacity FROM programs ORDER BY code')]


# ---------------------------------------------------------------- anggaran
def baca_anggaran():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOK, 'Inventaris_Aparatus_dan_Anggaran.xlsx'), data_only=True)
    total, rincian = 0, []
    for ws in wb.worksheets[1:]:
        baris = [(i, r) for i, r in enumerate(ws.iter_rows(values_only=True), 1)]
        idx_h = next((i for i, r in baris if r[0] and str(r[0]).strip() in ('Area', 'Kategori')), None)
        if not idx_h:
            continue
        header = next(r for i, r in baris if i == idx_h)
        jq = next((j for j, h in enumerate(header) if h and 'qty' in str(h).lower()), None)
        jh = next((j for j, h in enumerate(header) if h and 'harga' in str(h).lower()), None)
        sub = 0
        item = 0
        for i, r in baris:
            if i <= idx_h or jq is None or jh is None:
                continue
            try:
                q, h = float(r[jq] or 0), float(r[jh] or 0)
            except (TypeError, ValueError):
                continue
            if q and h:
                sub += q * h
                item += 1
        total += sub
        rincian.append({'lembar': ws.title, 'item': item, 'nilai': int(sub)})
    return {'total': int(total), 'rincian': rincian}


def baca_bisnis():
    from docx import Document
    d = Document(os.path.join(DOK, 'Rencana_Bisnis_5_Tahun.docx'))
    teks = ' '.join(bersih(p.text) for p in d.paragraphs)
    for t in d.tables:
        for r in t.rows:
            teks += ' ' + ' '.join(bersih(c.text) for c in r.cells)
    temuan = []
    for m in re.finditer(r'Rp\s?([\d\.,]+)\s?(juta|miliar)', teks):
        nilai = float(m.group(1).replace('.', '').replace(',', '.'))
        nilai = int(nilai * (1_000_000_000 if m.group(2) == 'miliar' else 1_000_000))
        konteks = teks[max(0, m.start() - 90):m.end() + 90]
        if ' ' in konteks[:20]:
            konteks = konteks.split(' ', 1)[1]
        temuan.append({'nilai': nilai, 'konteks': konteks})
    return {'angka': temuan}


# ---------------------------------------------------------------- HTML
CSS = """
:root{--hijau:#0f4d3a;--hijau2:#1a6b52;--emas:#c9a227;--krem:#f7efd6;--kertas:#fdfbf6;--tinta:#22312b;--abu:#5f7168;--garis:#e2ded4}
*{box-sizing:border-box}body{margin:0;font-family:'Segoe UI',system-ui,Arial,sans-serif;background:var(--kertas);color:var(--tinta);line-height:1.6}
.wrap{width:min(1180px,95vw);margin:0 auto}
.top{background:linear-gradient(160deg,var(--hijau),var(--hijau2));color:#fff;padding:22px 0}
.top h1{margin:0;font-size:clamp(1.15rem,2.6vw,1.5rem)}
.top .sub{color:#cfe3da;font-size:.85rem;margin-top:5px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-top:14px}
.kpi div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:11px;padding:9px 13px}
.kpi b{display:block;font-size:1.1rem}.kpi span{font-size:.7rem;text-transform:uppercase;letter-spacing:.5px;color:#cfe3da}
nav{background:#fff;border-bottom:1px solid var(--garis);padding:10px 0;position:sticky;top:0;z-index:10}
nav a{font-size:.82rem;margin-right:16px;color:var(--hijau2);text-decoration:none}
nav a:hover{text-decoration:underline}
section{background:#fff;border:1px solid var(--garis);border-radius:14px;padding:16px 18px;margin:16px 0;box-shadow:0 1px 3px rgba(15,77,58,.05)}
section h2{margin:0 0 4px;font-size:1.02rem;color:var(--hijau)}
section .ket{font-size:.79rem;color:var(--abu);margin:0 0 12px}
h3{font-size:.86rem;color:var(--hijau2);margin:16px 0 6px}
.tabelwrap{overflow:auto;max-height:420px;border:1px solid var(--garis);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.78rem}
th,td{border-bottom:1px solid #eef0ec;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#f4f7f5;color:var(--hijau);font-size:.72rem;position:sticky;top:0}
.ok{color:#1a6b52;font-weight:600}.bad{color:#b3261e;font-weight:600}.warn{color:#8a6d00;font-weight:600}
.temuan{border-left:4px solid var(--emas);background:#fffdf4;border-radius:8px;padding:10px 13px;margin:8px 0;font-size:.82rem}
.temuan.bad{border-left-color:#b3261e;background:#fdf3f2}
.temuan b{display:block;margin-bottom:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}
.kotak{background:#f7faf8;border:1px solid #dfeae4;border-radius:10px;padding:11px 13px;font-size:.8rem}
footer{background:var(--hijau);color:#cfe3da;padding:18px 0;font-size:.78rem;margin-top:20px}
footer b{color:#fff}
@media print{nav{display:none}.tabelwrap{max-height:none;overflow:visible}section{break-inside:avoid}}
"""


def main():
    kode_tp, atp = baca_atp()
    rpph = baca_rpph()
    pekan, temuan_pekan = banding_pekan(atp, rpph)
    biaya = baca_biaya()
    sims = baca_sims()
    anggaran = baca_anggaran()
    bisnis = baca_bisnis()

    total_minggu_atp = sum(p['minggu_atp'] for p in pekan)
    total_minggu_rpph = sum(p['minggu_rpph'] for p in pekan)
    beda_tema = [t for t in temuan_pekan if t['jenis'] == 'tema beda']

    # ---- bagian 1
    b1 = ''
    for p in pekan:
        baris = ''.join(
            f'<tr><td>{x["pekan"]}</td><td>{x["tema_atp"]}</td><td>{x["tp"]}</td>'
            f'<td>{x["tema_rpph"] or "—"}</td>'
            f'<td class="{"ok" if x["status"]=="cocok" else ("bad" if x["status"]=="tidak ada di RPPH" else "warn")}">'
            f'{x["status"]}</td></tr>' for x in p['baris'])
        catatan = ''
        if p['kurang_di_rpph']:
            catatan += f'<div class="temuan bad"><b>Pekan belum ada di RPPH</b>{p["kurang_di_rpph"]}</div>'
        if p['lebih_di_rpph']:
            catatan += f'<div class="temuan"><b>Pekan di RPPH tapi tidak di ATP</b>{p["lebih_di_rpph"]}</div>'
        b1 += (f'<h3>{p["kelas"]} — {p["minggu_atp"]} pekan di ATP, {p["minggu_rpph"]} pekan di RPPH</h3>'
               f'{catatan}<div class="tabelwrap"><table><thead><tr><th>Pekan</th><th>Tema (ATP K2)</th>'
               f'<th>Kode TP</th><th>Tema (RPPH K3)</th><th>Status</th></tr></thead><tbody>{baris}</tbody></table></div>')

    # ---- bagian 2: biaya
    label_prog = biaya['program']
    spp_p3 = next((k['nilai'] for k in biaya['komponen'] if 'spp' in k['nama'].lower()), [None, None, None])
    spp_sims = {p['name']: p['monthly_fee'] for p in sims}
    sims_urut = [spp_sims.get('Toddler Class'), spp_sims.get('TPQ Class'), spp_sims.get('Kindergarten')]
    contoh_k13 = {}
    for c in biaya['contoh_k13']:
        contoh_k13.setdefault(c['program'], set()).add(c['spp'])
    baris_biaya = ''
    for k in biaya['komponen']:
        sel = ''.join(f'<td>{rupiah(v) if v else "—"}</td>' for v in k['nilai'])
        baris_biaya += f'<tr><td>{k["nama"]}</td>{sel}<td>{k["sifat"]}</td></tr>'
    baris_spp = ''
    temuan_biaya = []
    for i, nama in enumerate(label_prog):
        p3 = spp_p3[i] if i < len(spp_p3) else None
        sm = sims_urut[i] if i < len(sims_urut) else None
        k13 = contoh_k13.get(nama.replace('Kindergarten', 'Kindergarten').split(' ')[0], set())
        k13 = contoh_k13.get('Kindergarten') if 'Kindergarten' in nama else (contoh_k13.get('TPQ') or contoh_k13.get('Toddler'))
        cocok_sims = (p3 == sm)
        baris_spp += (f'<tr><td>{nama}</td><td>{rupiah(p3) if p3 else "—"}</td>'
                      f'<td>{rupiah(sm) if sm else "—"}</td>'
                      f'<td>{", ".join(rupiah(x) for x in sorted(k13)) if k13 else "—"}</td>'
                      f'<td class="{"ok" if cocok_sims else "bad"}">{"sama" if cocok_sims else "beda"}</td></tr>')
        if p3 and sm and p3 != sm:
            temuan_biaya.append({'sumber': 'SIMS vs P3', 'nama': nama,
                                 'detail': f'SPP di master SIMS {rupiah(sm)} ≠ daftar biaya resmi P3 {rupiah(p3)}'})
    for prog, nilai in contoh_k13.items():
        p3 = spp_p3[2] if prog == 'Kindergarten' else None
        for v in nilai:
            try:
                v = int(float(v))
            except (TypeError, ValueError):
                continue
            if p3 and v != p3:
                temuan_biaya.append({'sumber': 'K13 vs P3', 'nama': prog,
                                     'detail': f'Contoh baris di K13 memakai SPP {rupiah(v)}, '
                                               f'daftar biaya resmi P3 {rupiah(p3)}'})

    # ---- bagian 3: anggaran
    aset_k14 = [a for a in bisnis['angka'] if 60_000_000 <= a['nilai'] <= 90_000_000]
    b3 = f"""
    <div class="grid">
      <div class="kotak"><b>K7 — anggaran pengadaan</b><br>{rupiah(anggaran['total'])}
        <div style="color:#5f7168;font-size:.75rem;margin-top:4px">dihitung ulang dari Qty × harga satuan:
        {', '.join(f"{r['lembar']} {rupiah(r['nilai'])}" for r in anggaran['rincian'])}</div></div>
      <div class="kotak"><b>K14 — aset awal yang disebut</b><br>
        {', '.join(rupiah(a['nilai']) for a in aset_k14) or 'tidak ditemukan'}
        <div style="color:#5f7168;font-size:.75rem;margin-top:4px">
        {aset_k14[0]['konteks'][:220] + '…' if aset_k14 else ''}</div></div>
      <div class="kotak"><b>Putusan pemeriksaan</b><br>
        {'<span class="ok">cocok</span> — angka K7 dan K14 merujuk besaran yang sama'
          if aset_k14 and any(abs(a['nilai'] - anggaran['total']) <= 500_000 for a in aset_k14)
          else '<span class="warn">perlu diperiksa</span> — angka K14 dan K7 tidak otomatis sama'}</div>
    </div>"""

    jumlah_temuan = len(temuan_pekan) + len(temuan_biaya)
    daftar_temuan = ''
    for t in temuan_pekan:
        daftar_temuan += (f'<div class="temuan"><b>{t["kelas"]} · pekan {t["pekan"]} — {t["jenis"]}</b>'
                          f'{t["detail"]}</div>')
    for t in temuan_biaya:
        daftar_temuan += f'<div class="temuan bad"><b>{t["sumber"]} · {t["nama"]}</b>{t["detail"]}</div>'
    if not daftar_temuan:
        daftar_temuan = '<p style="font-size:.83rem">Tidak ada ketidakcocokan yang terdeteksi.</p>'

    html = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pembanding &amp; Pemeriksa Konsistensi Dokumen — Al-Multazam</title>
<style>{CSS}</style></head><body>
<div class="top"><div class="wrap">
  <h1>Pembanding &amp; Pemeriksa Konsistensi Dokumen</h1>
  <div class="sub">TK Al-Multazam Islamic Montessori School · pemeriksaan silang antar dokumen
   · dibuat {dt.date.today():%d %B %Y}</div>
  <div class="kpi">
    <div><b>{len(kode_tp)}</b><span>Kode TP (K2)</span></div>
    <div><b>{total_minggu_atp} / {total_minggu_rpph}</b><span>Pekan ATP / RPPH</span></div>
    <div><b>{len(temuan_pekan)}</b><span>Beda pekan/tema</span></div>
    <div><b>{len(temuan_biaya)}</b><span>Beda angka biaya</span></div>
  </div>
</div></div>
<nav><div class="wrap">
  <a href="#pekan">1 · K2 ↔ K3 (pekan)</a>
  <a href="#biaya">2 · P3 ↔ K13 ↔ SIMS (biaya)</a>
  <a href="#anggaran">3 · K7 ↔ K14 (anggaran)</a>
  <a href="#temuan">Temuan</a>
  <a href="Dashboard_Dokumen_Kurikulum.html">← Pusat dokumen</a>
</div></nav>
<div class="wrap">
  <section id="pekan">
    <h2>1 · Kesesuaian ATP (K2) dan RPPH (K3)</h2>
    <p class="ket">Setiap baris pekan di ATP dicocokkan dengan baris pekan di RPPH untuk kelas dan semester
      yang sama. Status "cocok" berarti tema intinya sama; "tema beda" berarti urutannya sama tetapi
      penamaan tema berbeda sehingga perlu diselaraskan.</p>
    {b1}
  </section>

  <section id="biaya">
    <h2>2 · Konsistensi biaya: P3 (resmi) ↔ K13 (template) ↔ SIMS (master data)</h2>
    <p class="ket">SPP harus sama di tiga tempat: daftar biaya resmi, template laporan keuangan, dan
      data master aplikasi. Perbedaan angka di sini akan membuat tagihan dan laporan tidak sinkron.</p>
    <h3>SPP bulanan per program</h3>
    <div class="tabelwrap"><table><thead><tr><th>Program</th><th>P3 (resmi)</th><th>SIMS programs</th>
      <th>Contoh baris K13</th><th>Status</th></tr></thead><tbody>{baris_spp}</tbody></table></div>
    <h3>Komponen biaya pada P3</h3>
    <div class="tabelwrap"><table><thead><tr><th>Komponen</th>
      <th>{label_prog[0] if len(label_prog)>0 else ''}</th><th>{label_prog[1] if len(label_prog)>1 else ''}</th>
      <th>{label_prog[2] if len(label_prog)>2 else ''}</th><th>Sifat</th></tr></thead>
      <tbody>{baris_biaya}</tbody></table></div>
    <h3>Rekomendasi tindakan</h3>
    <ol style="font-size:.82rem;padding-left:20px;margin:0">
      <li>Tetapkan <b>P3 sebagai satu-satunya sumber angka biaya</b>; K13 dan SIMS mengikuti P3.</li>
      <li>Di SIMS: menu <i>Master Data → Program</i>, ubah SPP/bulan menjadi Toddler Rp350.000,
          TPQ Rp400.000, Kindergarten Rp450.000 (sekarang masih angka contoh).</li>
      <li>Di K13: ganti 3 baris contoh pada lembar <i>Daftar_Siswa</i> dengan murid sungguhan
          dan SPP sesuai P3 (contoh sekarang memakai Rp700.000/Rp800.000).</li>
      <li>Setelah diubah, jalankan ulang pemeriksaan ini dan pastikan kolom Status menjadi "sama" semua.</li>
    </ol>
  </section>

  <section id="anggaran">
    <h2>3 · Anggaran pengadaan (K7) vs rencana bisnis (K14)</h2>
    <p class="ket">K7 menjabarkan apparatus, media, dan sarpras; K14 menyebut besaran aset awal.
      Angka K7 dihitung ulang dari Qty × harga satuan pada seluruh baris lembar kerja.</p>
    {b3}
  </section>

  <section id="temuan">
    <h2>Temuan ({jumlah_temuan})</h2>
    <p class="ket">Diurutkan menurut dokumen. Semua temuan berasal dari isi berkas, bukan penilaian pribadi.</p>
    {daftar_temuan}
  </section>
</div>
<footer><div class="wrap"><b>TK Al-Multazam Islamic Montessori School</b> ·
Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto 61364 · +62 856-7300-519<br>
Halaman ini dibuat otomatis oleh <code>scripts/build_pembanding.py</code> — jalankan ulang setiap dokumen diperbarui.</div></footer>
</body></html>"""
    out = os.path.join(DOK, 'Pembanding_Dokumen.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('tersimpan:', out, round(os.path.getsize(out) / 1024), 'KB')
    print(f'  kode TP: {len(kode_tp)} · pekan ATP {total_minggu_atp} vs RPPH {total_minggu_rpph}')
    print(f'  temuan pekan: {len(temuan_pekan)} (tema beda {len(beda_tema)}) · temuan biaya: {len(temuan_biaya)}')
    print(f'  anggaran K7: {rupiah(anggaran["total"])} · aset K14: {[a["nilai"] for a in aset_k14]}')


if __name__ == '__main__':
    main()
