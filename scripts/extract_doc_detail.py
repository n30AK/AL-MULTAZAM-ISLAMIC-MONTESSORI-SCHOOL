#!/usr/bin/env python3
"""Mengekstrak ISI NYATA setiap dokumen (bukan hanya judul bab).

Hasil: dokumen/_detail_dokumen.json
  { "K1": { meta..., "bagian":[{judul, detail, teks, tabel:[{judul, header, baris}]}],
            "tabel_total": n, "angka_kunci":[...], "kata": n, "lembar":[...] } }

Dipakai scripts/build_dasbor_dokumen.py untuk membangun dasbor per dokumen.
"""
import json
import os
import re
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KANDIDAT = [os.path.join(ROOT, 'repo_almultazam', 'dokumen'), os.path.join(ROOT, 'dokumen')]
DOK = next((d for d in KANDIDAT if os.path.exists(os.path.join(d, 'KOSP_Kurikulum_Operasional_AlMultazam.docx'))),
           KANDIDAT[0])

DOKUMEN = [
    ('K1', 'KOSP_Kurikulum_Operasional_AlMultazam.docx'),
    ('K2', 'ATP_32_Pekan_TKA_TKB.xlsx'),
    ('K3', 'RPPH_32_Pekan_TKA_TKB_AlMultazam.docx'),
    ('K4', 'Modul_Toddler_TPQ_Kindy_AlMultazam.md'),
    ('K5', 'Buku_Panduan_Ustadzah.docx'),
    ('K6', 'Formulir_Cetak_AlMultazam_Montessori.pdf'),
    ('K7', 'Inventaris_Aparatus_dan_Anggaran.xlsx'),
    ('K8', 'Poster_Kalender_Akademik_2027_2028.pdf'),
    ('K9', 'Silabus_Ekstrakurikuler_Berenang_Berkuda.docx'),
    ('K10', 'Panduan_17_Fieldtrip.docx'),
    ('K11', 'Panduan_Anak_Berkebutuhan_Khusus.docx'),
    ('K12', 'Modul_Pelatihan_Montessori_12_Pertemuan.docx'),
    ('K13', 'Template_Laporan_Keuangan_Sekolah.xlsx'),
    ('K14', 'Rencana_Bisnis_5_Tahun.docx'),
    ('P1', 'Kebijakan_Privasi_AlMultazam.docx'),
    ('P2', 'Syarat_dan_Ketentuan_AlMultazam.docx'),
    ('P3', 'Daftar_Biaya_dan_Simulasi_2027_2028.xlsx'),
]

POLA_JUDUL = re.compile(r'^(BAB\s+[\dIVXLC]+\b|BAGIAN\s+[\dA-Z]+\b|LAMPIRAN\s*[\dA-Z]*|'
                        r'\d+(\.\d+)*\.?\s+[A-Z]|[A-Z]\.\d*\s+[A-Z]|\d+\)\s+[A-Z]|'
                        r'PENDAHULUAN|PROFIL|VISI|MISI|TUJUAN|STRUKTUR|ASESMEN|EVALUASI|'
                        r'[A-Z][A-Z \-&/()]{8,}$)')
POLA_UANG = re.compile(r'Rp\s?\.?\s?([\d\.]{3,})(?:,\d+)?\s?(juta|jt|ribu|rb|miliar|m)?', re.I)
POLA_PERSEN = re.compile(r'(\d{1,3}(?:[.,]\d+)?)\s?%')
POLA_SATUAN = re.compile(r'(?<!\d)(\d{1,2})\s?(pekan|pertemuan|sesi|level|tema|murid|anak|ustadzah|kelas|item|halaman|formulir|lokasi|bab)\b', re.I)
MAKS_BARIS = 45
MAKS_KOLOM = 9
MAKS_HURUF_BAGIAN = 1200


def bersih(t):
    return re.sub(r'\s+', ' ', str(t or '')).strip()


def potong(text, n=MAKS_HURUF_BAGIAN):
    text = bersih(text)
    return text if len(text) <= n else text[:n].rsplit(' ', 1)[0] + '…'


def angka_kunci(teks, batas=12):
    """Ambil angka rupiah/rupiah-juta yang muncul, terbesar dulu, tanpa duplikat berlebih."""
    seen, hasil = {}, []
    for m in POLA_UANG.finditer(teks):
        num = m.group(1).replace('.', '')
        sat = (m.group(2) or '').lower()
        try:
            nilai = int(num)
        except ValueError:
            continue
        if sat in ('juta', 'jt'):
            nilai *= 1_000_000
        elif sat in ('ribu', 'rb'):
            nilai *= 1_000
        elif sat in ('miliar', 'm'):
            nilai *= 1_000_000_000
        if nilai < 1000:
            continue
        kunci = f'Rp{nilai:,}'.replace(',', '.')
        if kunci in seen:
            seen[kunci] += 1
            continue
        seen[kunci] = 1
        hasil.append({'nilai': nilai, 'label': kunci, 'konteks': potong(teks[max(0, m.start() - 70):m.end() + 70], 190)})
    hasil.sort(key=lambda x: -x['nilai'])
    return hasil[:batas]


def angka_tambahan(teks, batas=10):
    """Persen dan jumlah satuan (pekan, sesi, murid…) yang disebut dokumen."""
    hasil, hitung = [], {}
    for m in POLA_PERSEN.finditer(teks):
        kunci = f'{m.group(1)}%'
        hitung[kunci] = hitung.get(kunci, 0) + 1
    for k, n in sorted(hitung.items(), key=lambda x: -x[1])[:batas]:
        hasil.append({'label': k, 'jenis': 'persen', 'kali': n})
    satuan, urut = {}, []
    for m in POLA_SATUAN.finditer(teks):
        j = m.group(2).lower()
        key = (j, m.group(1))
        if key in satuan:
            satuan[key] += 1
            continue
        satuan[key] = 1
        urut.append({'label': f'{m.group(1)} {j}', 'jenis': 'satuan', 'kali': 1})
    # gabungkan yang paling sering disebut
    urut.sort(key=lambda x: -satuan[(x['label'].split(' ', 1)[1], x['label'].split(' ', 1)[0])])
    return hasil + urut[:batas]


def dari_docx(path):
    from docx import Document
    d = Document(path)

    # 1. tabel docx beserta teks paragraf sebelumnya (kandidat judul tabel)
    tabel = []
    for t in d.tables:
        baris = [[bersih(c.text) for c in r.cells] for r in t.rows]
        baris = [b for b in baris if any(b)]
        if not baris:
            continue
        tabel.append({'baris': baris, 'n': len(baris), 'kolom': max(len(b) for b in baris)})

    # 2. alirkan paragraf + tabel sesuai urutan dokumen
    alir = []
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    for el in d.element.body.iterchildren():
        tag = el.tag.split('}')[-1]
        if tag == 'p':
            p = Paragraph(el, d)
            teks = bersih(p.text)
            if teks:
                alir.append(('p', teks, p.style.name or ''))
        elif tag == 'tbl':
            t = Table(el, d)
            baris = [[bersih(c.text) for c in r.cells] for r in t.rows]
            baris = [b for b in baris if any(b)]
            if baris:
                alir.append(('t', baris, ''))

    bagian, judul_kini, buf, tabel_kini, tabel_judul = [], None, [], [], None
    semua_teks = []
    for jenis, isi, gaya in alir:
        if jenis == 'p':
            semua_teks.append(isi)
            kandidat_judul = (len(isi) <= 110 and POLA_JUDUL.match(isi)) or 'heading' in gaya.lower()
            if kandidat_judul and len(isi) >= 3:
                if judul_kini:
                    bagian.append({'judul': judul_kini, 'teks': potong(' '.join(buf)),
                                   'tabel': tabel_kini})
                judul_kini, buf, tabel_kini, tabel_judul = isi, [], [], None
            else:
                buf.append(isi)
        else:
            sel = [[bersih(x) for x in r[:MAKS_KOLOM]] for r in isi[:MAKS_BARIS]]
            judul_t = tabel_judul or (buf[-1] if buf else '')
            tabel_kini.append({'judul': bersih(judul_t) or f'Tabel {len(tabel_kini)+1}',
                               'header': sel[0], 'baris': sel[1:], 'n': len(isi),
                               'kolom': len(sel[0]) if sel else 0})
            for r in sel:
                semua_teks.extend(r)
    if judul_kini:
        bagian.append({'judul': judul_kini, 'teks': potong(' '.join(buf)), 'tabel': tabel_kini})

    if not bagian:  # dokumen tanpa judul terdeteksi — satu bagian saja
        bagian = [{'judul': 'Isi dokumen', 'teks': potong(' '.join(semua_teks)), 'tabel': tabel}]

    teks_total = ' '.join(semua_teks)
    return bagian, {'tabel_total': len(tabel),
                    'kata': len(teks_total.split()),
                    'paragraf': len([x for x in alir if x[0] == 'p']),
                    'angka_tambahan': angka_tambahan(teks_total)}, angka_kunci(teks_total)


def ke_angka(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).strip().replace('Rp', '').replace(' ', '')
    if not t or not re.fullmatch(r'-?[\d.,]+', t):
        return None
    t = t.replace('.', '').replace(',', '.')
    try:
        return float(t)
    except ValueError:
        return None


def dari_xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=False)
    lembar, semua = [], []
    rumus_total = 0
    for ws in wb.worksheets:
        baris_ws = []  # (indeks_baris_nyata, nilai)
        for i, row in enumerate(ws.iter_rows(values_only=True), 1):
            if any(v is not None and str(v).strip() for v in row):
                baris_ws.append((i, [' ' if v is None else v for v in row]))
        if not baris_ws:
            lembar.append({'nama': ws.title, 'baris': 0, 'kolom': 0, 'rumus': 0,
                           'header': [], 'cuplikan': [], 'judul': '', 'kolom_stat': [],
                           'nilai_hitung': None})
            continue
        # baris judul (1–2 sel terisi) di awal lembar
        pra = []
        for i, row in baris_ws[:6]:
            terisi = [bersih(v) for v in row if str(v).strip()]
            if len(terisi) <= 2:
                pra.append(bersih(' '.join(terisi)))
            else:
                break
        # header = baris pertama dengan >=3 sel terisi dan rata-rata panjang < 40
        idx_h = baris_ws[0][0]
        for i, row in baris_ws:
            terisi = [bersih(v) for v in row if str(v).strip()]
            if len(terisi) >= 3 and (sum(len(x) for x in terisi) / len(terisi)) < 40:
                idx_h = i
                break
        header = next(([bersih(v) for v in row[:MAKS_KOLOM]] for i, row in baris_ws if i == idx_h), [])
        data = [(i, row) for i, row in baris_ws if i > idx_h]
        def tampil(v):
            t = bersih(v)[:80]
            return '⟳ rumus' if t.startswith('=') else t
        cuplikan = [[tampil(v) for v in row[:MAKS_KOLOM]] for i, row in data[:MAKS_BARIS]]

        # statistik kolom angka (seluruh baris)
        kolom_stat, nilai_hitung = [], None
        for j, nama in enumerate(header):
            nilai = [ke_angka(row[j]) for i, row in data if j < len(row)]
            nilai = [x for x in nilai if x is not None]
            if len(nilai) < 2:
                continue
            kolom_stat.append({'kolom': nama or f'Kolom {j+1}', 'n': len(nilai),
                               'total': round(sum(nilai), 2),
                               'min': round(min(nilai), 2), 'maks': round(max(nilai), 2)})
        cari = lambda kata: next((j for j, h in enumerate(header) if kata in (h or '').lower()), None)
        jq, jh = cari('qty'), cari('harga satuan')
        if jq is not None and jh is not None:
            tot = 0.0
            for i, row in data:
                if jq < len(row) and jh < len(row):
                    q, h = ke_angka(row[jq]), ke_angka(row[jh])
                    if q and h:
                        tot += q * h
            if tot > 0:
                nilai_hitung = {'label': 'Nilai pengadaan (Qty × harga satuan, dihitung ulang dari seluruh baris)',
                                'nilai': round(tot)}
        rumus = sum(1 for row in ws.iter_rows() for c in row
                    if isinstance(c.value, str) and c.value.startswith('='))
        rumus_total += rumus
        lembar.append({'nama': ws.title, 'baris': ws.max_row, 'kolom': ws.max_column,
                       'rumus': rumus, 'header': header, 'cuplikan': cuplikan,
                       'judul': ' · '.join(pra[:2]) if pra else '',
                       'kolom_stat': kolom_stat, 'nilai_hitung': nilai_hitung})
        semua.append(ws.title)
        semua.extend(header)
        for r in cuplikan:
            semua.extend(r)

    angka_lembar = [l['nilai_hitung']['nilai'] for l in lembar if l.get('nilai_hitung')]
    kunci = []
    for l in lembar:
        for c in l.get('kolom_stat', []):
            nama = c['kolom'].lower()
            if any(k in nama for k in ('subtotal', 'spp', 'nominal', 'total', 'pendapatan', 'anggaran')) \
                    and c['total'] >= 100000:
                kunci.append({'label': f"{l['nama']} · total {c['kolom']}", 'nilai': int(c['total']),
                              'konteks': f"{c['n']} baris · min {int(c['min']):,} · maks {int(c['maks']):,}".replace(',', '.')})
    if angka_lembar:
        kunci.append({'label': 'Nilai pengadaan total (Qty × harga, seluruh lembar)',
                      'nilai': int(sum(angka_lembar)),
                      'konteks': 'dihitung ulang dari kolom Qty dan Harga Satuan'})
    kunci.sort(key=lambda x: -x['nilai'])
    return lembar, {'lembar_total': len(lembar), 'rumus_total': rumus_total,
                    'baris_total': sum(l['baris'] for l in lembar),
                    'nilai_pengadaan': int(sum(angka_lembar)) if angka_lembar else None,
                    'angka_tambahan': []}, kunci[:12]


def dari_pdf(path):
    from pypdf import PdfReader
    r = PdfReader(path)
    halaman, semua = [], []
    for i, hal in enumerate(r.pages, 1):
        teks = bersih(hal.extract_text() or '')
        semua.append(teks)
        baris = [b for b in re.split(r'\s{2,}|\n', teks) if b.strip()][:MAKS_BARIS]
        halaman.append({'no': i, 'teks': potong(teks, 900), 'baris': baris[:30],
                        'kata': len(teks.split())})
    return halaman, {'halaman_total': len(halaman),
                     'kata': sum(h['kata'] for h in halaman),
                     'angka_tambahan': angka_tambahan(' '.join(semua))}, angka_kunci(' '.join(semua))


def dari_md(path):
    teks = open(path, encoding='utf-8').read()
    bagian, judul, buf = [], None, []
    for baris in teks.split('\n'):
        if baris.startswith('#'):
            if judul:
                bagian.append({'judul': judul, 'teks': potong(' '.join(buf)), 'tabel': []})
            judul, buf = bersih(baris.lstrip('#')), []
        else:
            if baris.strip():
                buf.append(bersih(baris))
    if judul:
        bagian.append({'judul': judul, 'teks': potong(' '.join(buf)), 'tabel': []})
    return bagian, {'heading': len(bagian), 'kata': len(teks.split()),
                    'tabel_total': len(re.findall(r'^\|[\s:|-]+\|\s*$', teks, re.M)),
                    'angka_tambahan': angka_tambahan(teks)}, angka_kunci(teks)


FUNGSI = {'docx': dari_docx, 'xlsx': dari_xlsx, 'pdf': dari_pdf, 'md': dari_md}
JENIS_ISI = {'docx': 'bagian', 'xlsx': 'lembar', 'pdf': 'halaman', 'md': 'bagian'}


def main():
    hasil = {}
    for kode, berkas in DOKUMEN:
        path = os.path.join(DOK, berkas)
        if not os.path.exists(path):
            continue
        ext = berkas.rsplit('.', 1)[-1].lower()
        isi, stat, uang = FUNGSI[ext](path)
        hasil[kode] = {'file': f'dokumen/{berkas}', 'jenis': ext,
                       'ukuran_kb': round(os.path.getsize(path) / 1024),
                       'diperiksa': dt.date.today().isoformat(),
                       'isi': isi, 'stat': stat, 'angka_kunci': uang,
                       'satuan': JENIS_ISI[ext]}
        print(f"{kode:4} {ext:4} {len(isi):3} {JENIS_ISI[ext]:8} "
              f"{stat.get('tabel_total', stat.get('lembar_total', stat.get('halaman_total', 0))):3} "
              f"tabel/lembar · {len(uang):2} angka kunci · {hasil[kode]['ukuran_kb']:4} KB")
    out = os.path.join(DOK, '_detail_dokumen.json')
    json.dump(hasil, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f"\ntersimpan: {out} — {len(hasil)} dokumen · {round(os.path.getsize(out)/1024)} KB")


if __name__ == '__main__':
    main()
