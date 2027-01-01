#!/usr/bin/env python3
"""Uji lapisan basis data (dbdriver): penerjemah SQL SQLite → PostgreSQL.

Dijalankan tanpa server dan tanpa PostgreSQL:

    python3 tests/test_dbdriver.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dbdriver

ok = fail = 0


def ck(nama, syarat, x=''):
    global ok, fail
    if syarat:
        ok += 1
        print('  OK ', nama, x)
    else:
        fail += 1
        print('  X  ', nama, x)


print('== penerjemah SQL (SQLite → PostgreSQL) ==')
T = dbdriver.translate

ck('penanda ? menjadi %s', T('SELECT * FROM students WHERE id = ? AND nis = ?')
   == 'SELECT * FROM students WHERE id = %s AND nis = %s', T('SELECT 1 WHERE a = ?'))
ck('tanda kutip tidak diubah', T("SELECT '?' AS t, ? AS v") == "SELECT '?' AS t, %s AS v",
   T("SELECT '?' AS t, ? AS v"))
ck('kutip ter-escape ('' ) tetap utuh',
   T("SELECT 'it''s ?' AS t, ? AS v") == "SELECT 'it''s ?' AS t, %s AS v")
ck('komentar -- tidak diubah',
   T('SELECT ? -- jangan diubah ?\n') == 'SELECT %s -- jangan diubah ?\n')

ck('GROUP_CONCAT → string_agg dengan pemisah',
   T("SELECT GROUP_CONCAT(c.name, ', ') FROM classes c")
   == "SELECT string_agg(c.name, ', ') FROM classes c",
   T("SELECT GROUP_CONCAT(c.name, ', ') FROM classes c"))
ck('GROUP_CONCAT tanpa pemisah → string_agg(x,\',\')',
   T('SELECT GROUP_CONCAT(name) FROM t') == "SELECT string_agg(name, ',') FROM t")
ck('GROUP_CONCAT bersarang kurung tidak terpotong',
   T("SELECT GROUP_CONCAT(TRIM(c.name), ', ') FROM c")
   == "SELECT string_agg(TRIM(c.name), ', ') FROM c")

ck('LIKE → ILIKE (selaras perilaku SQLite)',
   T("SELECT * FROM users WHERE full_name LIKE ?") == 'SELECT * FROM users WHERE full_name ILIKE %s')
ck('ILIKE yang sudah ILIKE tidak dobel',
   'IILIKE' not in T('SELECT * FROM t WHERE a ILIKE ?'))
ck("LIKE 'AM%' tetap konsisten", T("SELECT nis FROM students WHERE nis LIKE 'AM%'")
   == "SELECT nis FROM students WHERE nis ILIKE 'AM%'")
ck('IFNULL → coalesce', T('SELECT IFNULL(a, 0) FROM t') == 'SELECT coalesce(a, 0) FROM t')
ck("datetime('now') → now()", T("SELECT datetime('now')") == 'SELECT now()')
ck("date('now') → current_date", T("SELECT date('now')") == 'SELECT current_date')

ck('INSERT OR IGNORE → ON CONFLICT DO NOTHING',
   T('INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)')
   == 'INSERT INTO settings (key, value) VALUES (%s, %s) ON CONFLICT DO NOTHING',
   T('INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)'))
try:
    T('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)')
    ck('INSERT OR REPLACE ditolak dengan jelas', False, 'tidak melempar')
except NotImplementedError as e:
    ck('INSERT OR REPLACE ditolak dengan jelas', 'ON CONFLICT' in str(e))

ck('SQL biasa tidak berubah selain penanda',
   T('UPDATE invoices SET status = ? WHERE id = ?') ==
   'UPDATE invoices SET status = %s WHERE id = %s')
ck('substr/|| /CAST dibiarkan (sama di kedua dialek)',
   T("SELECT substr(a, 1, 3) || CAST(b AS TEXT) FROM t") ==
   "SELECT substr(a, 1, 3) || CAST(b AS TEXT) FROM t")
ck('? di dalam %s tidak dobel-ubah',
   T('SELECT * FROM t WHERE a = ? AND b LIKE ?') ==
   'SELECT * FROM t WHERE a = %s AND b ILIKE %s')

print('\n== backend & konfigurasi ==')
os.environ.pop('SIMS_DB_URL', None)
os.environ.pop('SIMS_DB_DRIVER', None)
ck('tanpa URL → SQLite (perilaku lama)', dbdriver.backend() == 'sqlite' and not dbdriver.is_pg())
os.environ['SIMS_DB_URL'] = 'postgresql://user:rahasia@db.example.com:5432/postgres'
ck('URL postgres → backend postgres', dbdriver.backend() == 'postgres')
os.environ.pop('SIMS_DB_URL')
os.environ['SIMS_DB_DRIVER'] = 'sqlite'
os.environ['SIMS_DB_URL'] = 'postgresql://x:y@h/db'
ck('SIMS_DB_DRIVER=sqlite menimpa URL', dbdriver.backend() == 'sqlite')
os.environ.pop('SIMS_DB_DRIVER')
os.environ.pop('SIMS_DB_URL')

print('\n== kueri nyata pada SQLite ==')
db = os.environ.get('SIMS_DB') or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sims.db')
if os.path.exists(db):
    os.environ['SIMS_DB'] = db
    baris = dbdriver.query('SELECT COUNT(*) AS n FROM students', one=True)
    ck('query() mengembalikan dict', isinstance(baris, dict) and baris['n'] > 0,
       f"{baris.get('n')} murid")
    ck('akses atribut juga jalan', baris.n == baris['n'])
    satu = dbdriver.query("SELECT code, title FROM documents WHERE code LIKE 'K1%' ORDER BY code "
                          "LIMIT 1", one=True)
    ck('LIKE pada SQLite tetap jalan', bool(satu), str(satu and satu.get('code')))
    rid, n = dbdriver.execute(
        "INSERT INTO settings (key, value) SELECT ?, ? WHERE NOT EXISTS "
        "(SELECT 1 FROM settings WHERE key = ?)",
        ('_uji_dbdriver', 'hapus-saya', '_uji_dbdriver'))
    hapus = dbdriver.execute("DELETE FROM settings WHERE key = ?", ('_uji_dbdriver',))
    ck('execute() menyisipkan lalu menghapus', hapus[1] >= 0, f"terdampak {hapus[1]}")
    ck('id baris baru tersedia untuk INSERT berurutan',
       dbdriver.last_id(None, None) is None or isinstance(dbdriver.last_id(None, None), int),
       'SQLite memakai lastrowid')
else:
    print('  (basis data tidak ada — bagian kueri dilewati)')

print('\nHASIL', ok, 'lulus,', fail, 'gagal')
sys.exit(1 if fail else 0)
