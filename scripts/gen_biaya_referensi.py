#!/usr/bin/env python3
"""Mengubah daftar biaya resmi (P3) menjadi acuan biaya untuk SIMS.

Keluaran: sims/db/biaya_referensi.json  — dibaca seed.py saat basis data dibuat.
Jalankan ulang bila P3 diperbarui:  python3 scripts/gen_biaya_referensi.py
"""
import json
import os
import re
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOK = os.path.join(ROOT, 'repo_almultazam', 'dokumen')
if not os.path.exists(os.path.join(DOK, 'Daftar_Biaya_dan_Simulasi_2027_2028.xlsx')):
    DOK = os.path.join(ROOT, 'dokumen')
BERKAS = 'dokumen/Daftar_Biaya_dan_Simulasi_2027_2028.xlsx'

# kolom P3 → kode program di SIMS
PETA_PROGRAM = {'Toddler (2–3 th)': 'TOD', 'TPQ (4–6 th)': 'TPQ', 'Kindergarten (5–6 th)': 'KINDY'}
MEDAN = {'Biaya formulir PPDB': 'reg_fee', 'Uang pangkal / pengembangan': 'entry_fee',
         'SPP bulanan': 'monthly_fee'}


def bersih(t):
    return re.sub(r'\s+', ' ', str(t or '')).strip()


def main():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOK, 'Daftar_Biaya_dan_Simulasi_2027_2028.xlsx'),
                                data_only=True)
    ws = wb['Daftar Biaya 2027-2028']
    kolom, komponen = [], []
    for row in ws.iter_rows(min_row=4, values_only=True):
        sel = [bersih(v) for v in row]
        if sel[0] == 'Komponen':
            kolom = sel[1:4]
            continue
        if not sel[0] or sel[0].upper().startswith('TOTAL') or sel[0].lower().startswith('catatan'):
            continue
        nilai = []
        for v in sel[1:4]:
            try:
                nilai.append(int(float(v)))
            except (TypeError, ValueError):
                nilai.append(None)
        komponen.append({'nama': sel[0], 'nilai': dict(zip(kolom, nilai)),
                         'sifat': sel[4] if len(sel) > 4 else ''})

    acuan = {'sumber': BERKAS, 'tahun_ajaran': '2027/2028',
             'diperiksa': dt.date.today().isoformat(), 'program': {}, 'komponen': komponen}
    for nama_kolom, kode in PETA_PROGRAM.items():
        baris = {'code': kode, 'program_name': nama_kolom,
                 'monthly_fee': None, 'entry_fee': None, 'reg_fee': None}
        for k in komponen:
            medan = MEDAN.get(k['nama'])
            if medan:
                baris[medan] = k['nilai'].get(nama_kolom)
        acuan['program'][kode] = baris

    out = os.path.join(ROOT, 'sims', 'db', 'biaya_referensi.json')
    json.dump(acuan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('tersimpan:', out)
    for kode, b in acuan['program'].items():
        print(f"  {kode:6} SPP {b['monthly_fee']:>9,} · pangkal {b['entry_fee']:>10,} · "
              f"formulir {b['reg_fee']:>7,}".replace(',', '.'))


if __name__ == '__main__':
    main()
