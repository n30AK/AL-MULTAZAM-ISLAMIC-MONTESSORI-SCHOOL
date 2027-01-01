#!/usr/bin/env python3
"""
Lapisan basis data SIMS Al-Multazam — SQLite (bawaan) atau PostgreSQL/Supabase.

SIMS tetap **nol dependensi** saat memakai SQLite: modul ini hanya memakai pustaka
standar. Bila ingin berjalan di atas PostgreSQL/Supabase, pasang driver-nya:

    pip install "psycopg[binary]"          # psycopg 3

lalu setel satu variabel lingkungan:

    export SIMS_DB_URL='postgresql://postgres.<ref>:<sandi>@aws-0-<region>.pooler.supabase.com:5432/postgres'

Tanpa `SIMS_DB_URL`, SIMS memakai `SIMS_DB` (berkas SQLite) seperti biasa — tidak ada
perubahan perilaku sama sekali.

Bahasa SQL aplikasi ditulis untuk SQLite; modul ini menerjemahkannya ke PostgreSQL
lewat `translate()`. Penerjemahannya sengaja sempit dan dapat diuji: hanya pola yang
benar-benar dipakai kode SIMS (lihat tests/test_dbdriver.py).
"""
import os
import re
import sqlite3

__all__ = ['is_pg', 'connect', 'query', 'execute', 'script', 'translate',
           'last_id', 'backend']

# ---------------------------------------------------------------- backend
def _url():
    return (os.environ.get('SIMS_DB_URL') or os.environ.get('DATABASE_URL') or '').strip()


def backend():
    """'postgres' bila SIMS_DB_URL/DATABASE_URL berisi URL postgres, selain itu 'sqlite'."""
    paksa = (os.environ.get('SIMS_DB_DRIVER') or '').strip().lower()
    if paksa in ('pg', 'postgres', 'postgresql'):
        return 'postgres'
    if paksa in ('sqlite', 'sqlite3'):
        return 'sqlite'
    u = _url().lower()
    return 'postgres' if u.startswith(('postgres://', 'postgresql://')) else 'sqlite'


def is_pg():
    return backend() == 'postgres'


class _Row(dict):
    """Baris hasil kueri: bisa diakses sebagai dict mapun sebagai atribut."""

    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


def _norm_row(r):
    if isinstance(r, dict):
        return _Row(r)
    return _Row(dict(r))


# ---------------------------------------------------------------- koneksi
def connect(db_path=None):
    """Buka koneksi sesuai backend. Baris hasil selalu berupa dict."""
    if is_pg():
        import psycopg                     # diimpor hanya bila memang dipakai
        from psycopg.rows import dict_row
        c = psycopg.connect(_url(), row_factory=dict_row, autocommit=False)
        return c
    c = sqlite3.connect(db_path or os.environ.get('SIMS_DB') or 'sims.db', timeout=15)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA foreign_keys = ON')
    return c


def _ph(sql):
    """Ganti penanda `?` gaya SQLite menjadi `%s` gaya psycopg — di luar tanda kutip."""
    out, i, n = [], 0, len(sql)
    while i < n:
        ch = sql[i]
        if ch in ("'", '"'):
            kutip = ch
            out.append(ch)
            i += 1
            while i < n:
                out.append(sql[i])
                if sql[i] == kutip:
                    if i + 1 < n and sql[i + 1] == kutip:      # '' = kutip ter-escape
                        out.append(sql[i + 1])
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            continue
        if ch == '-' and sql[i:i + 2] == '--':                 # komentar baris
            j = sql.find('\n', i)
            j = n if j < 0 else j
            out.append(sql[i:j])
            i = j
            continue
        out.append('%s' if ch == '?' else ch)
        i += 1
    return ''.join(out)


_RE_GROUP_CONCAT = re.compile(r'GROUP_CONCAT\s*\(', re.I)
_RE_LIKE = re.compile(r'\bLIKE\b', re.I)
_RE_IFNULL = re.compile(r'\bIFNULL\s*\(', re.I)
_RE_OR_IGNORE = re.compile(r'^\s*INSERT\s+OR\s+IGNORE\s+INTO\b', re.I)
_RE_OR_REPLACE = re.compile(r'^\s*INSERT\s+OR\s+REPLACE\s+INTO\b', re.I)
_RE_NOW = re.compile(r"\b(datetime|date)\s*\(\s*'now'\s*\)", re.I)


def translate(sql):
    """Terjemahkan dialek SQLite pada SQL SIMS ke PostgreSQL.

    Aturan yang didukung (semua dipakai atau mungkin dipakai aplikasi):
      * `?`                        → `%s`
      * `GROUP_CONCAT(x, ', ')`    → `string_agg(x, ', ')`
      * `LIKE`                     → `ILIKE`  (SQLite LIKE tidak peka huruf besar/kecil)
      * `IFNULL(a, b)`             → `coalesce(a, b)`
      * `datetime('now')`          → `now()`; `date('now')` → `current_date`
      * `INSERT OR IGNORE INTO`    → `INSERT INTO … ON CONFLICT DO NOTHING`
      * `INSERT OR REPLACE INTO`   → `INSERT INTO … ` (ditolak: butuh kunci konflik eksplisit)

    Selain itu SQL dibiarkan apa adanya — sengaja, supaya kesalahannya kelihatan
    dan bukan disembunyikan.
    """
    if not sql:
        return sql
    s = sql
    or_replace = bool(_RE_OR_REPLACE.match(s))
    if _RE_OR_IGNORE.match(s):
        s = _RE_OR_IGNORE.sub('INSERT INTO', s)
        s = s.rstrip().rstrip(';') + ' ON CONFLICT DO NOTHING'
    elif or_replace:
        raise NotImplementedError(
            'INSERT OR REPLACE tidak didukung pada PostgreSQL: tulis eksplisit '
            'INSERT … ON CONFLICT (kolom) DO UPDATE SET …')
    s = _ganti_group_concat(s)
    s = _RE_NOW.sub(lambda m: 'now()' if m.group(1).lower() == 'datetime' else 'current_date', s)
    s = _RE_IFNULL.sub('coalesce(', s)
    s = _RE_LIKE.sub('ILIKE', s)
    return _ph(s)


def _pisah_arg(isi):
    """Pisahkan argumen tingkat atas; koma di dalam kurung/tanda kutip tidak memisah."""
    bagian, buf = [], ''
    dalam, kutip = 0, None
    i, n = 0, len(isi)
    while i < n:
        ch = isi[i]
        if kutip:
            buf += ch
            if ch == kutip:
                if i + 1 < n and isi[i + 1] == kutip:      # '' ter-escape
                    buf += isi[i + 1]
                    i += 2
                    continue
                kutip = None
            i += 1
            continue
        if ch in ("'", '"'):
            kutip = ch
            buf += ch
            i += 1
            continue
        if ch == '(':
            dalam += 1
        elif ch == ')':
            dalam -= 1
        if ch == ',' and dalam == 0:
            bagian.append(buf.strip())
            buf = ''
            i += 1
            continue
        buf += ch
        i += 1
    bagian.append(buf.strip())
    isi_x = bagian[0]
    if len(bagian) < 2 or bagian[1] in ('', "''"):
        return isi_x + ", ','"
    return isi_x + ', ' + bagian[1]


def _ganti_group_concat(s):
    """GROUP_CONCAT(…) → string_agg(…), kurung di dalam argumen dihitung seimbang."""
    out = []
    i, n = 0, len(s)
    while i < n:
        m = _RE_GROUP_CONCAT.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        j = m.end()
        dalam, kutip, awal = 1, None, j
        while j < n:
            ch = s[j]
            if kutip:
                if ch == kutip:
                    kutip = None
            elif ch in ("'", '"'):
                kutip = ch
            elif ch == '(':
                dalam += 1
            elif ch == ')':
                dalam -= 1
                if dalam == 0:
                    break
            j += 1
        isi = s[awal:j]
        out.append('string_agg(' + _pisah_arg(isi) + ')')
        i = j + 1
    return ''.join(out)


# ---------------------------------------------------------------- kueri
def query(sql, args=(), one=False, db_path=None):
    c = connect(db_path)
    try:
        cur = c.cursor()
        cur.execute(translate(sql) if is_pg() else sql, tuple(args))
        rows = [_norm_row(r) for r in cur.fetchall()]
        return (rows[0] if rows else None) if one else rows
    finally:
        c.close()


def execute(sql, args=(), db_path=None):
    """Jalankan satu perintah tulis; kembalikan (id_baris_baru, jumlah_terdampak)."""
    c = connect(db_path)
    try:
        cur = c.cursor()
        cur.execute(translate(sql) if is_pg() else sql, tuple(args))
        rid = last_id(c, cur)
        c.commit()
        return rid, cur.rowcount
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


def last_id(conn, cur=None):
    """id baris yang baru disisipkan (SQLite `lastrowid`, PostgreSQL `lastval()`)."""
    if not is_pg():
        return getattr(cur, 'lastrowid', None)
    try:
        c2 = conn.cursor()
        c2.execute('SELECT lastval() AS id')
        row = c2.fetchone()
        if not row:
            return None
        return row['id'] if isinstance(row, dict) else row[0]
    except Exception:
        # penyisipan tanpa kolom berurutan (mis. tabel relasi) — tidak ada id tunggal
        try:
            conn.rollback()
        except Exception:
            pass
        return None


def script(sql, db_path=None):
    """Jalankan skrip banyak perintah (dipakai alat migrasi/ekspor)."""
    c = connect(db_path)
    try:
        if is_pg():
            cur = c.cursor()
            cur.execute(translate(sql))
        else:
            c.executescript(sql)
        c.commit()
    finally:
        c.close()


def info():
    """Ringkasan backend untuk halaman Sistem / `GET /health`."""
    if is_pg():
        u = _url()
        aman = re.sub(r'//[^@]*@', '//***@', u)
        return {'backend': 'postgres', 'url': aman,
                'catatan': 'SQL diterjemahkan otomatis oleh dbdriver.translate()'}
    return {'backend': 'sqlite',
            'berkas': os.environ.get('SIMS_DB') or 'sims.db',
            'catatan': 'bawaan; tanpa dependensi'}
