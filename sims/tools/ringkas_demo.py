"""Bikin demo satu berkas versi RINGKAS (untuk pratinjau di peramban/iframe).

Berkas demo penuh 2,88 MB gagal dimuat di panel pratinjau (HTTP 502), jadi data
dipangkas: riwayat panjang (absensi, asesmen, kantin, absensi pegawai) diambil
sebagian, JSON ditulis tanpa spasi. Semua halaman & 20 laporan tetap berfungsi,
hanya jumlah baris riwayat yang lebih sedikit.

    python3 tools/ringkas_demo.py [masukan.html] [keluaran.html]
"""
import json
import re
import sys

MASUK = sys.argv[1] if len(sys.argv) > 1 else '/home/user/SIMS_AlMultazam_Demo.html'
KELUAR = sys.argv[2] if len(sys.argv) > 2 else '/home/user/SIMS_AlMultazam_Demo_ringkas.html'

# berapa baris terakhir yang disimpan per kelompok
BATAS = {
    'attendance': ('student_id', 6),
    'assessments': ('student_id', 4),
    'employee_attendance': ('employee_id', 6),
    'tahfidz_records': ('student_id', 4),
    'invoices': (None, 90),
    'payments': (None, 90),
    'canteen_sales': (None, 30),
    'wallet_txns': ('student_id', 6),
    'stock_moves': (None, 30),
    'lead_activities': ('lead_id', 3),
    'wa_outbox': (None, 15),
}
# rapor per murid hanya untuk N murid pertama (halaman lain tetap jalan)
RAPOR_MURID = 12


def pangkas(rows, kunci, batas):
    """Ambil `batas` baris terakhir untuk setiap nilai kunci (atau global)."""
    if not isinstance(rows, list) or len(rows) <= batas:
        return rows
    if not kunci:
        return rows[-batas:]
    ekor = {}
    for r in rows:
        ekor.setdefault(r.get(kunci), []).append(r)
    keluar = []
    for grup in ekor.values():
        keluar.extend(grup[-batas:])
    return keluar


isi = open(MASUK, encoding='utf-8').read()
m = re.search(r'(window\.__DEMO__\s*=\s*)(\{.*?\})(;?\s*</script>)', isi, re.S)
if not m:
    raise SystemExit('data demo (window.__DEMO__) tidak ditemukan')
D = json.loads(m.group(2))
awal = len(m.group(2))

# --- 1. pangkas resource
res = D.get('resources') or {}
for rk, (kunci, batas) in BATAS.items():
    if rk in res:
        res[rk] = pangkas(res[rk], kunci, batas)

# --- 2. rapor per murid: simpan N murid pertama, 8 indikator per murid
rap = D.get('rapor') or {}
for i, (sid, r) in enumerate(list(rap.items())):
    if i >= RAPOR_MURID:
        rap.pop(sid, None)
        continue
    cells = r.get('cells') or {}
    for k, v in list(cells.items()):
        if len(v) > 8:
            cells[k] = dict(list(v.items())[:8])

# --- 3. buang muatan yang memang tidak dipakai di demo pratinjau
for k in ('audit',):
    if k in D and isinstance(D[k], list):
        D[k] = D[k][:20]

ringkas = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
baru = isi[:m.start(2)] + ringkas + isi[m.end(2):]
# penanda versi tidak ditulis tangan: ikuti apa pun versi di berkas masuk
baru = re.sub(r'(<title>[^<]*?)</title>', r'\1 (ringkas)</title>', baru, count=1)
baru = re.sub(r'<span>(SIMS v[0-9.]+)</span>', r'<span>\1 · ringkas</span>', baru, count=1)
open(KELUAR, 'w', encoding='utf-8').write(baru)

print(f'data JSON : {awal/1024:8.0f} KB -> {len(ringkas)/1024:8.0f} KB')
print(f'berkas    : {len(isi)/1048576:.2f} MB -> {len(baru)/1048576:.2f} MB')
print(f'tersimpan : {KELUAR}')
for rk in ('attendance', 'assessments', 'employee_attendance', 'canteen_sales'):
    if rk in res:
        print(f'  {rk:<20}{len(res[rk]):>6} baris')
