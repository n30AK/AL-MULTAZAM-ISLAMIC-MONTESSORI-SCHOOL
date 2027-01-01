#!/usr/bin/env python3
"""Mengekstrak struktur nyata setiap dokumen Al-Multazam (K1-K14, P1-P3).

Hasil: dokumen/_struktur_dokumen.json
  { "K1": {"file": ..., "jenis": "docx", "judul": ..., "bagian": [ {"no","judul","detail"} ] }, ... }

Dipakai untuk mengisi tabel `document_sections` di SIMS dan membangun dashboard dokumen.
Jalankan ulang setiap dokumen diperbarui:  python3 scripts/extract_doc_structure.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# dokumen asli berada di repo gabungan; /home/user/dokumen hanya berisi berkas baru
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


def bersih(t):
    return re.sub(r'\s+', ' ', str(t or '')).strip()


POLA_JUDUL = re.compile(r'^(BAB\s+[\dIVXLC]+\b|BAGIAN\s+[\dA-Z]+\b|LAMPIRAN\s*[\dA-Z]*|'
                        r'\d+(\.\d+)*\.?\s+[A-Z]|[A-Z]\.\d*\s+[A-Z]|\d+\)\s+[A-Z]|'
                        r'PENDAHULUAN|PROFIL|VISI|MISI|TUJUAN|STRUKTUR|ASESMEN|EVALUASI|'
                        r'[A-Z][A-Z \-&/()]{8,}$)')
POLA_PEKAN = re.compile(r'^(Pekan|PEKAN|Minggu|Pertemuan|Sesi)\s*(\d+)', re.I)


def dari_docx(path):
    from docx import Document
    d = Document(path)
    bagian = []
    for p in d.paragraphs:
        teks = bersih(p.text)
        if not teks or len(teks) < 3:
            continue
        gaya = (p.style.name or '').lower()
        r = p.runs[0] if p.runs else None
        tebal = bool(r and r.bold)
        ukuran = (r.font.size.pt if (r and r.font.size) else 0) or 0
        judul_gaya = gaya.startswith('heading') or gaya in ('title',)
        calon = (judul_gaya
                 or (len(teks) <= 110 and POLA_JUDUL.match(teks))
                 or ((tebal or ukuran >= 12) and len(teks) <= 95 and POLA_JUDUL.match(teks)))
        if calon:
            bagian.append({'no': len(bagian) + 1, 'judul': teks[:120], 'detail': ''})
        elif bagian and len(bagian[-1]['detail']) < 170:
            bagian[-1]['detail'] = bersih(bagian[-1]['detail'] + ' ' + teks)[:175]
    # tabel berisi daftar pekan / pertemuan / sesi → jadikan bagian rinci
    for t in d.tables:
        if len(t.rows) < 6:
            continue
        pekan = []
        for row in t.rows:
            sel = [bersih(c.text) for c in row.cells]
            if not sel or not any(sel):
                continue
            # pola "Pekan n" bisa berada di kolom mana pun (RPPH: kolom 1 = nomor, kolom 2 = "Pekan n — tema")
            cocok = next((i for i, x in enumerate(sel) if POLA_PEKAN.match(x)), None)
            if cocok is not None:
                judul_sel = sel[cocok]
                detail_sel = [x for j, x in enumerate(sel) if j != cocok and x][:2]
                pekan.append([judul_sel] + detail_sel)
        if len(pekan) >= 6:
            for sel in pekan:
                bagian.append({'no': len(bagian) + 1, 'judul': sel[0][:110],
                               'detail': ' · '.join(x for x in sel[1:3] if x)[:175]})
            break
    if len(bagian) > 60:                      # jaga agar tetap terbaca
        bagian = bagian[:60]
    meta = f"{len(d.paragraphs)} paragraf · {len(d.tables)} tabel"
    return bagian, meta


def dari_xlsx(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=False)
    bagian = []
    for i, nama in enumerate(wb.sheetnames, 1):
        ws = wb[nama]
        rumus = 0
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith('='):
                    rumus += 1
        detail = f"{ws.max_row} baris × {ws.max_column} kolom" + (f" · {rumus} rumus" if rumus else '')
        bagian.append({'no': i, 'judul': nama, 'detail': detail})
    return bagian, f"{len(wb.sheetnames)} lembar"


def dari_pdf(path):
    from pypdf import PdfReader
    r = PdfReader(path)
    teks = ''
    for hal in r.pages[:4]:
        teks += (hal.extract_text() or '') + '\n'
    baris = [bersih(b) for b in teks.splitlines()]
    baris = [b for b in baris if 4 < len(b) < 90]
    # ambil judul-judul yang menyerupai bagian (huruf kapital / diawali angka)
    bagian, terpakai = [], set()
    for b in baris:
        if len(bagian) >= 12:
            break
        if b in terpakai:
            continue
        if re.match(r'^(\d+[\.\)]|[IVX]+\.|BAGIAN|BAB|[A-Z][A-Z \-&/]{6,})', b):
            terpakai.add(b)
            bagian.append({'no': len(bagian) + 1, 'judul': b[:90], 'detail': ''})
    if not bagian:
        bagian = [{'no': i + 1, 'judul': f'Halaman {i + 1}', 'detail': ''} for i in range(min(3, len(r.pages)))]
    return bagian, f"{len(r.pages)} halaman"


def dari_md(path):
    bagian = []
    for baris in open(path, encoding='utf-8'):
        m = re.match(r'^#{1,3}\s+(.*)', baris.strip())
        if m:
            bagian.append({'no': len(bagian) + 1, 'judul': bersih(m.group(1))[:110], 'detail': ''})
        elif bagian and baris.strip() and len(bagian[-1]['detail']) < 170:
            bagian[-1]['detail'] = bersih(bagian[-1]['detail'] + ' ' + baris.strip())[:175]
    return bagian, f"{len(bagian)} bagian"


def main():
    hasil = {}
    for kode, berkas in DOKUMEN:
        path = os.path.join(DOK, berkas)
        if not os.path.exists(path):
            hasil[kode] = {'file': berkas, 'jenis': '?', 'bagian': [], 'meta': 'berkas tidak ditemukan'}
            continue
        ext = berkas.rsplit('.', 1)[-1].lower()
        fungsi = {'docx': dari_docx, 'xlsx': dari_xlsx, 'pdf': dari_pdf, 'md': dari_md}[ext]
        bagian, meta = fungsi(path)
        hasil[kode] = {'file': f'dokumen/{berkas}', 'jenis': ext,
                       'ukuran_kb': round(os.path.getsize(path) / 1024),
                       'meta': meta, 'bagian': bagian}
        print(f"{kode:4} {ext:4} {meta:28} {len(bagian):2} bagian  {berkas}")
    out = os.path.join(DOK, '_struktur_dokumen.json')
    json.dump(hasil, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    total = sum(len(v['bagian']) for v in hasil.values())
    print(f"\ntersimpan: {out} — {len(hasil)} dokumen, {total} bagian")


if __name__ == '__main__':
    main()
