#!/usr/bin/env python3
"""Preflight SIMS Al-Multazam — periksa kesiapan server sebelum go-live.

Jalankan DI server, dari folder aplikasi:
    python3 deploy/preflight.py            # ringkas
    python3 deploy/preflight.py --json     # keluaran mesin

Kode keluar: 0 = siap (boleh ada WARN), 1 = ada FAIL (jangan go-live), 2 = galat internal.
Tidak mengubah apa pun: hanya membaca.
"""
import argparse
import json
import os
import shutil
import socket
import sys
import urllib.error
import urllib.request

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HASIL = []


def catat(status, nama, pesan):
    HASIL.append({'status': status, 'nama': nama, 'pesan': pesan})


def baca_env(path):
    data = {}
    if not os.path.exists(path):
        return data
    with open(path, encoding='utf-8') as fh:
        for baris in fh:
            baris = baris.strip()
            if not baris or baris.startswith('#') or '=' not in baris:
                continue
            k, v = baris.split('=', 1)
            data[k.strip()] = v.split('#')[0].strip()
    return data


def cek_env():
    path = os.path.join(APP_DIR, '.env')
    if not os.path.exists(path):
        catat('WARN', 'berkas .env', 'belum ada — aplikasi memakai bawaan (SQLite, mode manual). '
                                   'Untuk produksi: cp .env.example .env lalu isi.')
        return {}
    env = baca_env(path)
    mode = os.stat(path).st_mode & 0o777
    if mode & 0o077:
        catat('FAIL', 'izin .env', f'mode {oct(mode)} terlalu terbuka — jalankan: chmod 600 .env')
    else:
        catat('PASS', 'izin .env', f'mode {oct(mode)} (hanya pemilik)')
    catat('PASS', 'berkas .env', f'{len(env)} variabel terbaca')
    return env


PUBLIK = ('static', 'vendor')          # benar-benar dikirim ke peramban
EKSTENSI_PUBLIK = ('.html', '.js', '.css', '.json', '.yaml', '.yml')


def cek_rahasia():
    """Cari kunci rahasia hanya di berkas yang BISA dilihat publik (static/, vendor/, *.html).
    Berkas Python sisi server tidak dipindai karena memang menyebut nama variabel."""
    pola = ('sb_secret_', 'SUPABASE_SERVICE_ROLE_KEY=ey', 'MIDTRANS_SERVER_KEY=', 'XENDIT_API_KEY=')
    temuan = []
    for akar, folder, berkas in os.walk(APP_DIR):
        folder[:] = [d for d in folder if d not in ('.git', '__pycache__', 'uploads', 'backups', 'deploy', 'docs', 'tests')]
        rel = os.path.relpath(akar, APP_DIR)
        di_publik = rel == '.' or rel.split(os.sep)[0] in PUBLIK
        for f in berkas:
            if f == '.env' or f.endswith(('.db', '.pyc', '.log', '.py', '.sql', '.md')):
                continue
            if rel == '.' and not f.endswith(EKSTENSI_PUBLIK):
                continue
            if not di_publik:
                continue
            p = os.path.join(akar, f)
            try:
                if os.path.getsize(p) > 3_000_000:
                    continue
                isi = open(p, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for pt in pola:
                if pt in isi and 'KEY=' not in isi.split(pt)[0][-40:]:
                    if pt.endswith('=') and pt in isi:
                        # contoh di berkas .example / dokumentasi dianggap wajar
                        if f.endswith(('.example', '.md', '.sample')):
                            continue
                        temuan.append(f'{os.path.relpath(p, APP_DIR)}: {pt}')
                    elif not pt.endswith('='):
                        temuan.append(f'{os.path.relpath(p, APP_DIR)}: {pt}')
    if temuan:
        catat('FAIL', 'kunci rahasia', 'ditemukan di berkas yang bisa terbaca publik: ' + '; '.join(temuan[:5]))
    else:
        catat('PASS', 'kunci rahasia', 'tidak ada service_role / gateway secret di berkas statis')


def cek_basisdata(env):
    url = env.get('DATABASE_URL') or os.environ.get('DATABASE_URL', '')
    if url.startswith(('postgres://', 'postgresql://')):
        sisa = url.split('//', 1)[1]
        hostport = sisa.split('@', 1)[-1].split('/', 1)[0]
        host = hostport.split(':')[0]
        port = int(hostport.split(':')[1]) if ':' in hostport else 5432
        try:
            with socket.create_connection((host, port), timeout=6):
                catat('PASS', 'PostgreSQL', f'{host}:{port} dapat dijangkau')
        except OSError as e:
            catat('FAIL', 'PostgreSQL', f'{host}:{port} tidak dapat dijangkau ({e}) — '
                                        'periksa DATABASE_URL / network Supabase (pooler 6543 disarankan)')
        if 'supabase.co' in host and port == 5432:
            catat('WARN', 'pooler Supabase', 'port 5432 = koneksi langsung; di VPS sebaiknya pakai pooler '
                                             'port 6543/5432 host aws-0-<region>.pooler.supabase.com')
        return
    db = env.get('SIMS_DB') or os.path.join(APP_DIR, 'sims.db')
    if os.path.exists(db):
        catat('PASS', 'basis data', f'SQLite {db} ({os.path.getsize(db)/1e6:.1f} MB)')
    else:
        catat('WARN', 'basis data', f'SQLite {db} belum ada — akan dibuat otomatis '
                                    '(kosong) atau jalankan: python3 seed.py untuk data contoh')


def cek_port(env):
    port = int(env.get('SIMS_PORT') or os.environ.get('SIMS_PORT') or 8090)
    s = socket.socket()
    try:
        s.bind(('0.0.0.0', port))
        s.close()
        catat('WARN', 'port aplikasi', f'{port} bebas — berarti SIMS belum berjalan')
    except OSError:
        catat('PASS', 'port aplikasi', f'{port} sedang dipakai (SIMS berjalan)')


def cek_health(env):
    port = int(env.get('SIMS_PORT') or 8090)
    for host in ('127.0.0.1', 'localhost'):
        try:
            with urllib.request.urlopen(f'http://{host}:{port}/api/health', timeout=5) as r:
                data = json.load(r)
                catat('PASS', 'health /api/health', json.dumps(data)[:160])
                return
        except Exception as e:  # noqa: BLE001
            terakhir = e
    catat('WARN', 'health /api/health', f'belum menjawab ({terakhir}) — jalankan systemctl start sims')


def cek_disk():
    total, terpakai, bebas = shutil.disk_usage(APP_DIR)
    persen = bebas / total * 100
    status = 'PASS' if persen > 15 else ('WARN' if persen > 5 else 'FAIL')
    catat(status, 'ruang disk', f'{bebas/1e9:.1f} GB bebas ({persen:.0f}%) di {APP_DIR}')


def cek_integrasi(env):
    if (env.get('WA_DRIVER') or 'manual') != 'manual':
        if not env.get('WA_TOKEN'):
            catat('FAIL', 'WhatsApp API', f"driver {env.get('WA_DRIVER')} aktif tetapi WA_TOKEN kosong")
        else:
            catat('PASS', 'WhatsApp API', f"driver {env.get('WA_DRIVER')} siap")
    else:
        catat('WARN', 'WhatsApp API', 'driver manual (wa.me) — pesan otomatis belum aktif')
    if (env.get('PG_DRIVER') or 'manual') != 'manual':
        if not (env.get('PG_SERVER_KEY') or env.get('PG_API_KEY')):
            catat('FAIL', 'payment gateway', f"driver {env.get('PG_DRIVER')} aktif tetapi kunci kosong")
        else:
            catat('PASS', 'payment gateway', f"driver {env.get('PG_DRIVER')} siap — uji 1 transaksi kecil")
    else:
        catat('WARN', 'payment gateway', 'mode manual (transfer + konfirmasi) — belum menerima pembayaran daring')


def main():
    ap = argparse.ArgumentParser(description='Preflight SIMS Al-Multazam')
    ap.add_argument('--json', action='store_true', help='keluarkan JSON')
    a = ap.parse_args()
    latar = 'KEMAJUAN'
    try:
        env = cek_env()
        cek_rahasia()
        cek_basisdata(env)
        cek_port(env)
        cek_health(env)
        cek_disk()
        cek_integrasi(env)
    except Exception as e:  # noqa: BLE001
        catat('FAIL', 'preflight', f'galat internal: {e}')
        latar = 'GALAT'

    jumlah = {s: sum(1 for h in HASIL if h['status'] == s) for s in ('PASS', 'WARN', 'FAIL')}
    if a.json:
        print(json.dumps({'ringkasan': jumlah, 'hasil': HASIL}, indent=2, ensure_ascii=False))
    else:
        print(f'{latar}: preflight SIMS Al-Multazam — {APP_DIR}\n')
        for h in HASIL:
            print(f"  [{h['status']:4}] {h['nama']:22} {h['pesan']}")
        print(f"\n  hasil: {jumlah['PASS']} PASS · {jumlah['WARN']} WARN · {jumlah['FAIL']} FAIL")
        if jumlah['FAIL']:
            print('  → perbaiki semua FAIL sebelum go-live.')
        elif jumlah['WARN']:
            print('  → layak jalan; WARN adalah fitur yang masih manual (WA/payment gateway).')
        else:
            print('  → siap go-live.')
    return 1 if jumlah['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
