#!/usr/bin/env python3
"""Menulis dokumen Markdown: breakdown K1–K14 + P1–P3 apa adanya dari berkas asli."""
import json, os, datetime as dt
import importlib.util
spec = importlib.util.spec_from_file_location('dash', os.path.join(os.path.dirname(__file__), 'build_dashboard_dokumen.py'))
dash = importlib.util.module_from_spec(spec); spec.loader.exec_module(dash)

data = dash.muat()
urut = sorted(data.keys(), key=lambda k: (k[0] != 'K', int(''.join(c for c in k if c.isdigit()) or 0)))

L = []
L.append('# Breakdown Dokumen K1–K14 (dan P1–P3)')
L.append('')
L.append('**TK Al-Multazam Islamic Montessori School** · YPI Al-Multazam Mojokerto')
L.append('')
L.append(f'Disusun otomatis dari berkas asli pada {dt.date.today():%d %B %Y} oleh '
         '`scripts/extract_doc_structure.py`. Jumlah bagian mengikuti struktur nyata tiap dokumen '
         '(judul bab, nama lembar Excel, halaman PDF), bukan perkiraan.')
L.append('')
L.append(f'**Ringkasan:** {len(data)} dokumen · {sum(len(v.get("bagian", [])) for v in data.values())} bagian terdaftar.')
L.append('')
L.append('| Kode | Dokumen | Jenis | Isi berkas | Bagian | Pemilik | Untuk |')
L.append('|---|---|---|---|---|---|---|')
for k in urut:
    judul, kat, pemilik, aud, _ = dash.META.get(k, (k, '-', '-', [], ''))
    v = data[k]
    L.append(f'| {k} | {judul} | {kat} | {v.get("meta","")} | {len(v.get("bagian", []))} | '
             f'{pemilik.replace("_"," ")} | {", ".join(a.replace("_"," ") for a in aud)} |')
L.append('')
L.append('---')
L.append('')
for k in urut:
    judul, kat, pemilik, aud, ringkas = dash.META.get(k, (k, '-', '-', [], ''))
    v = data[k]
    L.append(f'## {k} — {judul}')
    L.append('')
    L.append(f'*{kat}* · berkas `{v.get("file","")}` · {v.get("meta","")} · pemilik: {pemilik.replace("_"," ")} · '
             f'akses: {", ".join(a.replace("_"," ") for a in aud)}')
    L.append('')
    L.append(f'{ringkas}')
    L.append('')
    L.append(f'**Rincian isi ({len(v.get("bagian", []))} bagian):**')
    L.append('')
    for b in v.get('bagian', []):
        d = (b.get('detail') or '').strip()
        L.append(f'{b["no"]}. **{b["judul"]}**' + (f' — {d}' if d else ''))
    L.append('')

out = os.path.join(dash.DOK, 'Breakdown_Dokumen_K1-K14.md')
open(out, 'w', encoding='utf-8').write('\n'.join(L))
print('tersimpan:', out, round(os.path.getsize(out)/1024, 1), 'KB')
