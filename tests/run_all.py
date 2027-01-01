#!/usr/bin/env python3
"""
Penjalan uji SIMS Al-Multazam.

Membuat basis data sementara, menyalakan server pada port acak, menjalankan
seluruh rangkaian uji, lalu mematikan server. Basis data asli tidak tersentuh.

    python3 tests/run_all.py            # semua rangkaian
    python3 tests/run_all.py core ops   # pilih sebagian
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUITES = {
    'core': ('tests/test_core.py', 'API inti: master data, akademik, keuangan, payroll, RBAC'),
    'portal': ('tests/test_portal.py', 'Portal wali, ekspor CSV, keamanan login'),
    'features': ('tests/test_features.py', 'Impor, perpustakaan, kantin, bayar daring, 2FA'),
    'ops': ('tests/test_ops.py', 'Integrasi, penjadwal, rapor massal, webhook'),
    'laporan': ('tests/test_laporan.py', 'Pusat laporan: katalog, isi, angka, dan hak akses'),
    'db': ('tests/test_dbdriver.py', 'Lapisan basis data: penerjemah SQL SQLite → PostgreSQL'),
}


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def wait_health(base, timeout=25):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(base + '/api/health', timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.35)
    return False


def main(argv):
    picked = argv[1:] or list(SUITES)
    bad = [p for p in picked if p not in SUITES]
    if bad:
        raise SystemExit('Rangkaian tidak dikenal: ' + ', '.join(bad))

    tmp = tempfile.mkdtemp(prefix='sims-ci-')
    db = os.path.join(tmp, 'sims-test.db')
    env = dict(os.environ, SIMS_DB=db)
    print(f'basis data uji : {db}')
    print('menyiapkan data contoh …')
    subprocess.run([sys.executable, 'seed.py'], cwd=ROOT, env=env, check=True,
                   stdout=subprocess.DEVNULL)

    port = free_port()
    base = f'http://127.0.0.1:{port}'
    print(f'menjalankan server di {base} …')
    srv = subprocess.Popen([sys.executable, 'server.py', str(port)], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    try:
        if not wait_health(base):
            raise SystemExit('server tidak siap')
        total_ok = total_bad = 0
        failed_suites = []
        for name in picked:
            path, desc = SUITES[name]
            print(f'\n=== {name}: {desc} ===')
            env2 = dict(os.environ, SIMS_URL=base)
            r = subprocess.run([sys.executable, path], cwd=ROOT, env=env2)
            if r.returncode != 0:
                failed_suites.append(name)
        print('\n' + '=' * 56)
        if failed_suites:
            print('GAGAL pada rangkaian: ' + ', '.join(failed_suites))
            return 1
        print(f'semua {len(picked)} rangkaian uji lulus')
        return 0
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=8)
        except subprocess.TimeoutExpired:
            srv.kill()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
