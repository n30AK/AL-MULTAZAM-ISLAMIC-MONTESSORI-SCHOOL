#!/usr/bin/env python3
"""
SIMS Al-Multazam Montessori — Server aplikasi
Nol dependensi eksternal: hanya pustaka standar Python 3 + SQLite.
Jalankan:  python3 server.py [port]
"""
import json, os, re, sqlite3, hashlib, secrets, datetime as dt, urllib.parse, mimetypes
import csv, io, hmac, base64, struct, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Versi tunggal — dipakai health check, OpenAPI, dan demo statis.
VERSI_SIMS = '1.8.0'

import xml.etree.ElementTree as ET
import integrations
import jobs
import dbdriver
from resources import RES, MODULES, ROLE_LABEL, ROLE_MODULES

BASE = os.path.dirname(os.path.abspath(__file__))
sys_path_vendor = os.path.join(BASE, 'vendor')
DB = os.environ.get('SIMS_DB') or os.path.join(BASE, 'sims.db')
STATIC = os.path.join(BASE, 'static')
UPLOADS = os.path.join(BASE, 'uploads')
import sys as _sys
if sys_path_vendor not in _sys.path:
    _sys.path.insert(0, sys_path_vendor)
os.makedirs(UPLOADS, exist_ok=True)
SESSION_HOURS = 12
MAX_ATTEMPTS = 5          # percobaan login gagal sebelum dikunci
LOCK_MINUTES = 10         # lama penguncian per alamat IP
LOGIN_ATTEMPTS = {}       # ip -> [timestamp percobaan gagal]


# ============================================================ db helpers
# Sejak v1.6.0 lapisan basis data ada di dbdriver.py:
#   * bawaan  : SQLite (perilaku tidak berubah, tetap tanpa dependensi)
#   * opsional: PostgreSQL/Supabase bila SIMS_DB_URL diisi + `pip install psycopg[binary]`
def conn():
    return dbdriver.connect(DB)


def _sql(sql):
    """Terjemahkan dialek SQLite bila backend-nya PostgreSQL (lihat dbdriver)."""
    return dbdriver.translate(sql) if dbdriver.is_pg() else sql


def q(sql, args=(), one=False):
    return dbdriver.query(sql, tuple(args), one=one, db_path=DB)


def x(sql, args=()):
    return dbdriver.execute(sql, tuple(args), db_path=DB)


def _now_ts():
    return dt.datetime.now().timestamp()


def _count(key, window_min):
    ts = _now_ts()
    arr = [t for t in LOGIN_ATTEMPTS.get(key, []) if ts - t < window_min * 60]
    LOGIN_ATTEMPTS[key] = arr
    return len(arr)


def throttled(ip, username=None):
    """Kunci per akun (5 percobaan) dan per alamat IP (20 percobaan).

    Penguncian per akun mencegah tebak-sandi pada satu akun tanpa ikut
    mengunci pengguna lain yang kebetulan memakai alamat IP sama (NAT kantor).
    """
    if _count('ip:' + ip, LOCK_MINUTES) >= MAX_ATTEMPTS * 4:
        return True
    if username and _count(f'u:{ip}|{username.lower()}', LOCK_MINUTES) >= MAX_ATTEMPTS:
        return True
    return False


def note_failure(ip, username=None):
    LOGIN_ATTEMPTS.setdefault('ip:' + ip, []).append(_now_ts())
    if username:
        LOGIN_ATTEMPTS.setdefault(f'u:{ip}|{username.lower()}', []).append(_now_ts())


def clear_failures(ip, username=None):
    LOGIN_ATTEMPTS.pop('ip:' + ip, None)
    if username:
        LOGIN_ATTEMPTS.pop(f'u:{ip}|{username.lower()}', None)


def verify_pw(password, salt, hashed):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 120000).hex() == hashed


def make_pw(password):
    salt = secrets.token_hex(16)
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 120000).hex(), salt


def now():
    return dt.datetime.now().isoformat(timespec='seconds')


def audit(user, action, entity=None, entity_id=None, detail=None, ip=None):
    x('''INSERT INTO audit_log (user_id, username, action, entity, entity_id, detail, ip, created_at)
         VALUES (?,?,?,?,?,?,?,?)''',
      ((user or {}).get('id'), (user or {}).get('username'), action, entity, entity_id,
       (detail or '')[:500], ip, now()))


# ---------------------------------------------------------------- acuan biaya (dokumen P3)
MEDAN_BIAYA = ('monthly_fee', 'entry_fee', 'reg_fee')
LABEL_BIAYA = {'monthly_fee': 'SPP/bulan', 'entry_fee': 'uang pangkal', 'reg_fee': 'biaya formulir'}


def biaya_acuan():
    return {r['code']: r for r in q('SELECT * FROM biaya_referensi')}


def biaya_banding():
    """Bandingkan tarif di programs dengan acuan biaya resmi (P3)."""
    acuan = biaya_acuan()
    hasil = []
    for p in q('SELECT code, name, monthly_fee, entry_fee, reg_fee FROM programs ORDER BY code'):
        a = acuan.get(p['code'])
        if not a:
            continue
        beda = {k: {'sekarang': p[k], 'acuan': a[k]} for k in MEDAN_BIAYA
                if a[k] is not None and p[k] != a[k]}
        hasil.append({'code': p['code'], 'name': p['name'],
                      'sekarang': {k: p[k] for k in MEDAN_BIAYA},
                      'acuan': {k: a[k] for k in MEDAN_BIAYA},
                      'selisih': beda, 'cocok': not beda})
    contoh = q('SELECT sumber, diperiksa FROM biaya_referensi LIMIT 1', one=True) or {}
    return {'program': hasil, 'selisih_total': sum(len(h['selisih']) for h in hasil),
            'program_beda': sum(1 for h in hasil if h['selisih']),
            'sumber': contoh.get('sumber'), 'diperiksa': contoh.get('diperiksa')}


def biaya_periksa(body, kode_program):
    """Tolak perubahan tarif yang menyimpang dari acuan P3 kecuali dikonfirmasi."""
    acuan = biaya_acuan().get(kode_program)
    if not acuan:
        return None
    beda = []
    for k in MEDAN_BIAYA:
        if k not in body or body[k] in (None, ''):
            continue
        try:
            nilai = int(float(body[k]))
        except (TypeError, ValueError):
            continue
        if acuan[k] is not None and nilai != acuan[k]:
            beda.append((k, nilai, acuan[k]))
    if not beda or body.get('_konfirmasi_biaya'):
        return None
    rinci = '; '.join(f'{LABEL_BIAYA[k]} {v:,} vs acuan {a:,}'.replace(',', '.')
                      for k, v, a in beda)
    return (f'Tarif menyimpang dari daftar biaya resmi (P3): {rinci}. '
            f'Ubah angka agar sama dengan P3, atau kirim ulang dengan _konfirmasi_biaya '
            f'beserta _alasan bila perubahan memang disengaja.')


def ref_date():
    r = q("SELECT value FROM settings WHERE key='data_reference_date'", one=True)
    return (r or {}).get('value') or dt.date.today().isoformat()


# ============================================================ permissions
def can_view(user, res_key):
    r = RES.get(res_key)
    if not r:
        return False
    if user['role'] == 'super_admin':
        return True
    return user['role'] in r.get('roles', [])


def can_write(user, res_key):
    r = RES.get(res_key)
    if not r:
        return False
    if user['role'] == 'super_admin':
        return True
    return user['role'] in r.get('write_roles', [])


# ============================================================ resource engine
def build_list(res_key, params, user):
    r = RES[res_key]
    # --- pencarian diterapkan pada SQL ber-qualify milik resource
    inner = r['sql']
    sargs = []
    term = (params.get('q') or '').strip()
    if term and r.get('search'):
        clause = ' OR '.join(f"{c} LIKE ?" for c in r['search'])
        inner += ' WHERE (' + clause + ')'
        sargs += [f'%{term}%'] * len(r['search'])
    if not (params.get('sort') or ''):
        inner += ' ORDER BY ' + r.get('order', '1')

    # --- filter & sort diterapkan pada lapisan luar (alias v) agar tidak ambigu
    outer = f'SELECT * FROM ({inner}) AS v'
    fargs, conds = [], []
    for k, val in params.items():
        if k.startswith('filter.') and val != '':
            col = k[7:]
            if re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]*', col):
                conds.append(f'v.{col} = ?')
                fargs.append(val)
    if conds:
        outer += ' WHERE ' + ' AND '.join(conds)

    total = q(f'SELECT COUNT(*) AS n FROM ({outer})', sargs + fargs, one=True)['n']

    sort = params.get('sort') or ''
    direction = 'DESC' if (params.get('dir') or '').lower() == 'desc' else 'ASC'
    order_sql = f' ORDER BY v.{sort} {direction}' if re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]*', sort or '') else ''

    try:
        page = max(1, int(params.get('page', 1)))
        size = min(200, max(5, int(params.get('size', 25))))
    except ValueError:
        page, size = 1, 25
    offset = (page - 1) * size
    rows = q(f'{outer}{order_sql} LIMIT ? OFFSET ?', sargs + fargs + [size, offset])
    return {'rows': rows, 'total': total, 'page': page, 'size': size,
            'pages': max(1, (total + size - 1) // size)}


def write_fields(res_key):
    r = RES[res_key]
    return [f for f in r.get('fields', []) if not f.get('virtual') and f['name'] != 'id']


def cast_value(f, v):
    if v == '' or v is None:
        if f['type'] in ('number', 'money'):
            return None
        if f['type'] == 'bool':
            return 0
        return None
    if f['type'] in ('number',):
        return int(float(v))
    if f['type'] == 'money':
        return int(float(v))
    if f['type'] == 'bool':
        return 1 if v in (1, '1', True, 'true', 'on') else 0
    return v


def next_number(table, col, pattern):
    """pattern: 'INV/{y}{m}/{n:05d}'"""
    try:
        today = dt.date.fromisoformat(ref_date())
    except Exception:
        today = dt.date.today()
    y, m = today.year, today.month
    mm = f'{m:02d}'
    prefix = pattern.split('{n')[0].format(y=y, m=mm)
    row = q(f'SELECT {col} AS v FROM {table} WHERE {col} LIKE ? ORDER BY id DESC LIMIT 1',
            (prefix + '%',), one=True)
    n = 1
    if row and row['v']:
        try:
            n = int(re.findall(r'(\d+)$', row['v'])[0]) + 1
        except Exception:
            n = 1
    return pattern.format(y=y, m=mm, n=n)


AUTO_NO = {
    'payments': ('receipt_no', 'KWT/{y}{m}/{n:05d}'),
    'invoices': ('invoice_no', 'INV/{y}{m}/{n:05d}'),
    'expenses': ('voucher_no', 'VCH/{y}{m}/{n:05d}'),
    'leads': ('reg_no', 'PPDB/{y}/{n:04d}'),
}


def create_row(res_key, payload, user):
    r = RES[res_key]
    fields = write_fields(res_key)
    cols, vals = [], []
    for f in fields:
        if f['name'] not in payload:
            continue
        cols.append(f['name'])
        vals.append(cast_value(f, payload[f['name']]))
    # NIS otomatis untuk murid baru
    if res_key == 'students' and not payload.get('nis'):
        last = q("SELECT nis FROM students WHERE nis LIKE 'AM%' ORDER BY nis DESC LIMIT 1", one=True)
        nxt = int(last['nis'][2:]) + 1 if last and last['nis'][2:].isdigit() else 25001
        cols.append('nis'); vals.append(f'AM{nxt}')
    # nomor otomatis
    if res_key in AUTO_NO:
        col, pat = AUTO_NO[res_key]
        if col in payload and payload[col]:
            cols.append(col); vals.append(payload[col])
        else:
            cols.append(col); vals.append(next_number(r['table'], col, pat))
    # nilai baku
    if res_key == 'invoices':
        cols.append('total')
        amount = int(float(payload.get('amount') or 0))
        disc = int(float(payload.get('discount') or 0))
        vals.append(amount - disc)
        cols.append('status'); vals.append('belum')
        if not payload.get('due_date'):
            cols.append('due_date'); vals.append(dt.date.today().replace(day=10).isoformat())
    if res_key == 'canteen_sales':
        pid = int(float(payload.get('product_id') or 0))
        pr = q('SELECT price FROM canteen_products WHERE id=?', (pid,), one=True) or {'price': 0}
        up = int(float(payload.get('unit_price') or pr['price'] or 0))
        qty = int(float(payload.get('qty') or 1))
        for col, val in (('unit_price', up), ('total', up * qty), ('qty', qty)):
            if col in cols:
                vals[cols.index(col)] = val
            else:
                cols.append(col); vals.append(val)
        for col, val in (('sale_no', next_number('canteen_sales', 'sale_no', 'KTN/{y}/{n:05d}')),
                         ('seller_id', user.get('id'))):
            if col not in cols:
                cols.append(col); vals.append(val)
    if res_key == 'payment_requests':
        inv = q('SELECT student_id FROM invoices WHERE id=?',
                (int(float(payload.get('invoice_id') or 0)),), one=True)
        for col, val in (('student_id', (inv or {}).get('student_id')),
                         ('token', secrets.token_hex(8)), ('created_at', now())):
            if col not in cols:
                cols.append(col); vals.append(val)
    if res_key in ('canteen_sales', 'wallet_txns') and not payload.get('date'):
        cols.append('date'); vals.append(ref_date())
    if res_key == 'users':
        pw = payload.get('password') or 'Almultazam2027!'
        h, s = make_pw(pw)
        cols += ['password_hash', 'salt']; vals += [h, s]
    sql = f"INSERT INTO {r['table']} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})"
    new_id, _ = x(sql, vals)
    after_write(res_key, new_id, payload, user, 'create')
    audit(user, 'create', res_key, new_id, json.dumps(payload, ensure_ascii=False)[:400])
    return q(f"SELECT * FROM ({r['sql']}) WHERE id = ?", (new_id,), one=True)


def update_row(res_key, row_id, payload, user):
    r = RES[res_key]
    fields = write_fields(res_key)
    sets, vals = [], []
    for f in fields:
        if f['name'] in payload:
            sets.append(f"{f['name']} = ?")
            vals.append(cast_value(f, payload[f['name']]))
    if res_key == 'invoices' and ('amount' in payload or 'discount' in payload):
        amount = int(float(payload.get('amount') or 0))
        disc = int(float(payload.get('discount') or 0))
        sets.append('total = ?'); vals.append(amount - disc)
    if res_key == 'users' and payload.get('password'):
        h, s = make_pw(payload['password'])
        sets += ['password_hash = ?', 'salt = ?']; vals += [h, s]
    if not sets:
        return None
    vals.append(row_id)
    x(f"UPDATE {r['table']} SET {','.join(sets)} WHERE id = ?", vals)
    after_write(res_key, row_id, payload, user, 'update')
    audit(user, 'update', res_key, row_id, json.dumps(payload, ensure_ascii=False)[:400])
    return q(f"SELECT * FROM ({r['sql']}) WHERE id = ?", (row_id,), one=True)


def delete_row(res_key, row_id, user):
    r = RES[res_key]
    x(f"DELETE FROM {r['table']} WHERE id = ?", (row_id,))
    audit(user, 'delete', res_key, row_id)


def after_write(res_key, row_id, payload, user, mode):
    """Efek samping: jurnal otomatis dan penyesuaian stok."""
    if res_key == 'payments' and mode == 'create':
        p = q('SELECT * FROM payments WHERE id=?', (row_id,), one=True)
        if not p:
            return
        if p['invoice_id']:
            x('UPDATE invoices SET paid_amount = paid_amount + ? WHERE id = ?',
              (p['amount'], p['invoice_id']))
            x("""UPDATE invoices SET status = CASE
                     WHEN paid_amount >= total THEN 'lunas'
                     WHEN paid_amount > 0 THEN 'sebagian' ELSE 'belum' END
                 WHERE id = ?""", (p['invoice_id'],))
        cash_acct = '1000' if p['method'] == 'tunai' else ('1020' if p['method'] == 'qris' else '1010')
        post_journal(p['date'], f"Penerimaan {p['receipt_no']}",
                     'SPP', [(cash_acct, p['amount'], 0), ('1100', 0, p['amount'])],
                     'payments', row_id, user)
    if res_key == 'expenses' and mode in ('create', 'update'):
        e = q('SELECT * FROM expenses WHERE id=?', (row_id,), one=True)
        if e and e['status'] == 'dibayar' and not q(
                "SELECT 1 FROM journals WHERE ref_table='expenses' AND ref_id=?", (row_id,), one=True):
            code = q('SELECT code FROM accounts WHERE id=?', (e['account_id'],), one=True)['code']
            post_journal(e['date'], e['description'], 'PURCHASE',
                         [(code, e['amount'], 0), ('1010', 0, e['amount'])],
                         'expenses', row_id, user)
    if res_key in ('book_loans', 'books'):
        b = q('SELECT book_id FROM book_loans WHERE id=?', (row_id,), one=True) if res_key == 'book_loans' else None
        if b:
            x('''UPDATE books SET available = copies - (SELECT COUNT(*) FROM book_loans
                 WHERE book_id=? AND return_date IS NULL) WHERE id=?''',
              (b['book_id'], b['book_id']))
        else:
            x('''UPDATE books SET available = copies - (SELECT COUNT(*) FROM book_loans
                 WHERE book_id=? AND return_date IS NULL) WHERE id=?''', (row_id, row_id))
    if res_key == 'canteen_sales' and mode == 'create':
        cs = q('SELECT * FROM canteen_sales WHERE id=?', (row_id,), one=True)
        if cs:
            x('UPDATE canteen_products SET stock = MAX(stock - ?, 0) WHERE id=?',
              (cs['qty'], cs['product_id']))
            acct = '1000' if cs['method'] == 'tunai' else '2350'
            post_journal(cs['date'], f"Penjualan kantin {cs['sale_no']}", 'KANTIN',
                         [(acct, cs['total'], 0), ('4070', 0, cs['total'])],
                         'canteen_sales', row_id, user)
            if cs['method'] == 'saldo' and cs['student_id']:
                x('''INSERT INTO wallet_txns (student_id, date, kind, amount, note, ref_id)
                     VALUES (?,?,?,?,?,?)''',
                  (cs['student_id'], cs['date'], 'belanja', cs['total'],
                   'Pembelian kantin', row_id))
    if res_key == 'wallet_txns' and mode == 'create':
        w = q('SELECT * FROM wallet_txns WHERE id=?', (row_id,), one=True)
        if w and w['kind'] == 'topup':
            post_journal(w['date'], f"Top up saldo murid #{w['student_id']}", 'KANTIN',
                         [('1000', w['amount'], 0), ('2350', 0, w['amount'])],
                         'wallet_txns', row_id, user)
    if res_key == 'stock_moves':
        m = q('SELECT * FROM stock_moves WHERE id=?', (row_id,), one=True)
        if m:
            x('UPDATE items SET current_stock = COALESCE((SELECT SUM(qty) FROM stock_moves WHERE item_id=?),0) '
              'WHERE id = ?', (m['item_id'], m['item_id']))


def post_journal(date, desc, source, lines, ref_table=None, ref_id=None, user=None):
    dr = sum(l[1] for l in lines)
    cr = sum(l[2] for l in lines)
    if dr != cr:
        raise ValueError(f'Jurnal tidak seimbang: debit {dr} != kredit {cr}')
    c = conn()
    try:
        no = f"JU-{date[:7]}-{secrets.randbelow(9000) + 1000}"
        while c.execute(_sql('SELECT 1 FROM journals WHERE journal_no=?'), (no,)).fetchone():
            no = f"JU-{date[:7]}-{secrets.randbelow(9000) + 1000}"
        cur = c.execute(_sql('''INSERT INTO journals (journal_no,date,description,source,total_debit,
                           total_credit,posted,ref_table,ref_id,created_by,created_at)
                           VALUES (?,?,?,?,?,?,1,?,?,?,?)'''),
                        (no, date, desc, source, dr, cr, ref_table, ref_id,
                         (user or {}).get('id'), now()))
        jid = dbdriver.last_id(c, cur)
        for code, d_, c_ in lines:
            acc = c.execute(_sql('SELECT id FROM accounts WHERE code=?'), (code,)).fetchone()
            if not acc:
                continue
            c.execute(_sql('INSERT INTO journal_lines (journal_id,account_id,debit,credit) '
                           'VALUES (?,?,?,?)'), (jid, acc['id'], d_, c_))
        c.commit()
        return jid
    finally:
        c.close()



# ============================================================ portal orang tua
def parent_overview(user, student_id=None):
    """Ringkasan untuk wali murid: identitas anak, keuangan, kehadiran, hafalan, asesmen."""
    ids = []
    if student_id:
        ids = [int(student_id)]
    elif user['role'] == 'orang_tua':
        st = q('SELECT id FROM students WHERE id=?', (user.get('student_id'),), one=True)
        ids = [st['id']] if st else []
    else:                                  # pratinjau oleh staf
        ids = [r['id'] for r in q("SELECT id FROM students WHERE status='aktif' "
                                  "ORDER BY full_name LIMIT 3")]

    out = []
    for sid in ids:
        st = q('SELECT * FROM v_student_full WHERE id=?', (sid,), one=True)
        if not st:
            continue
        att = q("""SELECT SUM(CASE WHEN status='H' THEN 1 ELSE 0 END) h,
                          SUM(CASE WHEN status='S' THEN 1 ELSE 0 END) s,
                          SUM(CASE WHEN status='I' THEN 1 ELSE 0 END) i,
                          SUM(CASE WHEN status='A' THEN 1 ELSE 0 END) a,
                          COUNT(*) n
                   FROM attendance WHERE student_id=?""", (sid,), one=True)
        n = (att['n'] or 1)
        att['pct'] = round(100 * (att['h'] or 0) / n, 1)

        inv = q('SELECT * FROM v_receivable WHERE student_id=? ORDER BY due_date', (sid,))
        pays = q("""SELECT receipt_no, date, amount, method FROM payments
                    WHERE student_id=? ORDER BY date DESC LIMIT 5""", (sid,))
        tah = q("""SELECT date, surah, ayah_from, ayah_to, fluency, score FROM tahfidz_records
                   WHERE student_id=? ORDER BY date DESC LIMIT 6""", (sid,))
        ass = q('SELECT tp_code, scale FROM assessments WHERE student_id=? ORDER BY tp_code', (sid,))
        rep = q("SELECT * FROM report_cards WHERE student_id=? "
                 "AND status IN ('final','terkirim')", (sid,), one=True)
        g = q('SELECT relation, full_name, phone, whatsapp FROM guardians WHERE student_id=?', (sid,))
        out.append({'student': st, 'attendance': att, 'invoices': inv, 'payments': pays,
                    'tahfidz': tah, 'assessments': ass, 'report': rep, 'guardians': g,
                    'outstanding': sum(i['outstanding'] for i in inv)})

    return {'children': out,
            'total_outstanding': sum(c['outstanding'] for c in out),
            'announcements': q("""SELECT title, body, publish_at FROM announcements
                                  WHERE audience IN ('semua','orang_tua')
                                  ORDER BY publish_at DESC LIMIT 5"""),
            'events': q("""SELECT title, type, date_start, location FROM events
                           WHERE date_start >= ? ORDER BY date_start LIMIT 5""", (ref_date(),)),
            'ref_date': ref_date()}


# ============================================================ utilitas sistem
def system_stats():
    tables = ['students', 'guardians', 'employees', 'classes', 'attendance', 'assessments',
              'tahfidz_records', 'invoices', 'payments', 'journals', 'journal_lines',
              'expenses', 'payrolls', 'items', 'assets', 'leads', 'posts']
    counts = {t: q(f'SELECT COUNT(*) n FROM {t}', one=True)['n'] for t in tables}
    sizes = {}
    for t in ['students', 'attendance', 'assessments', 'journals', 'journal_lines']:
        sizes[t] = q(f'SELECT COUNT(*) n FROM {t}', one=True)['n']
    dbsize = os.path.getsize(DB) if os.path.exists(DB) else 0
    active = q('SELECT COUNT(*) n FROM sessions WHERE expires_at > ?', (now(),), one=True)['n']
    return {'counts': counts, 'db_size': dbsize, 'sessions_active': active,
            'sqlite': sqlite3.sqlite_version, 'server_time': now(),
            'ref_date': ref_date(), 'users': q(
                'SELECT username, role, is_active, last_login FROM users ORDER BY username')}


def export_csv(res_key, params, user):
    """Mengembalikan (nama_berkas, isi_csv) untuk satu sumber daya."""
    import csv as _csv, io
    r = RES[res_key]
    inner = r['sql']
    args = []
    term = (params.get('q') or '').strip()
    if term and r.get('search'):
        clause = ' OR '.join(f'{c} LIKE ?' for c in r['search'])
        inner += ' WHERE (' + clause + ')'
        args += [f'%{term}%'] * len(r['search'])
    inner += ' ORDER BY ' + r.get('order', '1')      # urutan memakai nama ber-qualify
    rows = q(f'SELECT * FROM ({inner}) AS v', args)
    buf = io.StringIO()
    if rows:
        w = _csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    name = f"{res_key}-{dt.date.today().isoformat()}.csv"
    return name, '\ufeff' + buf.getvalue()


# ============================================================ dashboard
def dashboard(user):
    rd = ref_date()
    out = {}

    # --- murid
    out['students_total'] = q("SELECT COUNT(*) n FROM students WHERE status='aktif'", one=True)['n']
    out['students_by_program'] = q("""SELECT p.name, COUNT(s.id) n FROM programs p
        LEFT JOIN students s ON s.program_id=p.id AND s.status='aktif' GROUP BY p.id ORDER BY p.id""")
    out['students_by_class'] = q("""SELECT c.name, c.capacity,
        (SELECT COUNT(*) FROM students s WHERE s.class_id=c.id AND s.status='aktif') n
        FROM classes c ORDER BY c.name""")
    out['new_students_month'] = q(
        "SELECT COUNT(*) n FROM students WHERE substr(entry_date,1,7)=?", (rd[:7],), one=True)['n']
    out['gender_split'] = q("""SELECT gender, COUNT(*) n FROM students
        WHERE status='aktif' GROUP BY gender""")

    # --- kehadiran hari terakhir
    out['attendance_last'] = q("""SELECT
        SUM(CASE WHEN status='H' THEN 1 ELSE 0 END) hadir,
        SUM(CASE WHEN status='S' THEN 1 ELSE 0 END) sakit,
        SUM(CASE WHEN status='I' THEN 1 ELSE 0 END) izin,
        SUM(CASE WHEN status='A' THEN 1 ELSE 0 END) alpa,
        COUNT(*) total
        FROM attendance WHERE date=?""", (rd,), one=True)
    a = out['attendance_last'] or {}
    out['attendance_pct'] = round(100 * (a.get('hadir') or 0) / (a.get('total') or 1), 1)
    out['attendance_trend'] = q("""SELECT date,
        ROUND(100.0*SUM(CASE WHEN status='H' THEN 1 ELSE 0 END)/COUNT(*),1) pct
        FROM attendance GROUP BY date ORDER BY date DESC LIMIT 20""")[::-1]

    # --- keuangan
    def sum_type(t, sign=1, col='credit'):
        r = q(f"""SELECT COALESCE(SUM(jl.{col}),0) v FROM journal_lines jl
                  JOIN accounts a ON a.id=jl.account_id JOIN journals j ON j.id=jl.journal_id
                  WHERE a.type=? AND j.posted=1""", (t,), one=True)
        return r['v']

    rev_credit = q("""SELECT COALESCE(SUM(jl.credit-jl.debit),0) v FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id JOIN journals j ON j.id=jl.journal_id
        WHERE a.type='pendapatan' AND j.posted=1""", one=True)['v']
    exp_debit = q("""SELECT COALESCE(SUM(jl.debit-jl.credit),0) v FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id JOIN journals j ON j.id=jl.journal_id
        WHERE a.type='beban' AND j.posted=1""", one=True)['v']
    out['revenue_ytd'] = rev_credit
    out['expense_ytd'] = exp_debit
    out['surplus_ytd'] = rev_credit - exp_debit

    out['rev_exp_monthly'] = q("""SELECT substr(j.date,1,7) period,
        COALESCE(SUM(CASE WHEN a.type='pendapatan' THEN jl.credit-jl.debit ELSE 0 END),0) revenue,
        COALESCE(SUM(CASE WHEN a.type='beban' THEN jl.debit-jl.credit ELSE 0 END),0) expense
        FROM journals j JOIN journal_lines jl ON jl.journal_id=j.id
        JOIN accounts a ON a.id=jl.account_id
        WHERE j.posted=1 GROUP BY substr(j.date,1,7) ORDER BY period""")

    cash = q("""SELECT a.code, a.name, SUM(jl.debit-jl.credit) bal FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id JOIN journals j ON j.id=jl.journal_id
        WHERE a.code IN ('1000','1010','1020') AND j.posted=1 GROUP BY a.id""")
    out['cash'] = cash
    out['cash_total'] = sum(r['bal'] for r in cash)

    out['receivable_total'] = q(
        "SELECT COALESCE(SUM(outstanding),0) v FROM v_receivable", one=True)['v']
    out['receivable_count'] = q("SELECT COUNT(*) n FROM v_receivable", one=True)['n']
    out['overdue_count'] = q("SELECT COUNT(*) n FROM v_receivable WHERE days_overdue > 0", one=True)['n']
    out['aging'] = q("""SELECT CASE WHEN days_overdue <= 0 THEN 'Belum jatuh tempo'
                         WHEN days_overdue <= 30 THEN '1-30 hari'
                         WHEN days_overdue <= 60 THEN '31-60 hari'
                         ELSE '> 60 hari' END bucket,
                       COUNT(*) n, SUM(outstanding) amount
                       FROM v_receivable GROUP BY bucket ORDER BY 1""")
    out['top_debtors'] = q("""SELECT full_name AS student_name, program, COUNT(*) invoices,
        SUM(outstanding) outstanding FROM v_receivable
        GROUP BY student_id ORDER BY outstanding DESC LIMIT 6""")
    out['recent_payments'] = q("""SELECT p.receipt_no, p.date, p.amount, p.method,
        s.full_name student_name FROM payments p JOIN students s ON s.id=p.student_id
        ORDER BY p.date DESC, p.id DESC LIMIT 6""")

    # --- CRM
    out['leads_total'] = q("SELECT COUNT(*) n FROM leads", one=True)['n']
    out['leads_active'] = q("SELECT COUNT(*) n FROM leads WHERE stage NOT IN ('murid','batal','dingin')",
                            one=True)['n']
    out['funnel'] = q("""SELECT stage, COUNT(*) n FROM leads GROUP BY stage""")
    out['sources'] = q("""SELECT COALESCE(source,'-') source, COUNT(*) n FROM leads GROUP BY source ORDER BY n DESC""")
    conv = q("SELECT COUNT(*) n FROM leads WHERE stage IN ('murid','daftar_ulang')", one=True)['n']
    out['conversion_rate'] = round(100 * conv / max(1, out['leads_total']), 1)
    out['campaigns'] = q("""SELECT name, channel, budget, spend, leads_count, conversions FROM campaigns
                            ORDER BY date_start DESC LIMIT 5""")
    out['leads_hot'] = q("""SELECT reg_no, child_name, parent_name, stage, score, source
        FROM leads WHERE stage NOT IN ('murid','batal','dingin') ORDER BY score DESC LIMIT 6""")

    # --- SDM
    out['employees_total'] = q("SELECT COUNT(*) n FROM employees WHERE status='aktif'", one=True)['n']
    out['employees_by_dept'] = q("""SELECT COALESCE(department,'-') dept, COUNT(*) n FROM employees
        WHERE status='aktif' GROUP BY department""")
    out['payroll_last'] = q("""SELECT period, COUNT(*) n, SUM(gross) gross, SUM(net) net
        FROM payrolls GROUP BY period ORDER BY period DESC LIMIT 1""", one=True)
    out['ratio'] = round(out['students_total'] / max(1, out['employees_total']), 1)
    out['leave_pending'] = q("SELECT COUNT(*) n FROM leave_requests WHERE status='diajukan'", one=True)['n']
    out['emp_attendance'] = q("""SELECT ROUND(100.0*SUM(CASE WHEN status='H' THEN 1 ELSE 0 END)/COUNT(*),1) pct
        FROM employee_attendance WHERE substr(date,1,7)=?""", (rd[:7],), one=True)['pct']

    # --- inventaris
    out['items_total'] = q("SELECT COUNT(*) n FROM items WHERE is_active=1", one=True)['n']
    out['stock_value'] = q("SELECT COALESCE(SUM(current_stock*unit_cost),0) v FROM items", one=True)['v']
    out['low_stock'] = q("""SELECT sku, name, current_stock, min_stock, unit FROM items
        WHERE current_stock <= min_stock ORDER BY current_stock LIMIT 8""")
    out['low_stock_count'] = q(
        "SELECT COUNT(*) n FROM items WHERE current_stock <= min_stock", one=True)['n']
    out['asset_value'] = q("SELECT COALESCE(SUM(acquisition_cost),0) v FROM assets", one=True)['v']

    # --- akademik
    out['assess_progress'] = q("""SELECT ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM students
        WHERE status='aktif')/19,1) pct FROM assessments""", one=True)['pct']
    out['tahfidz_month'] = q("""SELECT COUNT(*) n FROM tahfidz_records
        WHERE substr(date,1,7)=?""", (rd[:7],), one=True)['n']
    out['scale_dist'] = q("SELECT scale, COUNT(*) n FROM assessments GROUP BY scale")

    out['events_upcoming'] = q("""SELECT title, type, date_start, location FROM events
        WHERE date_start >= ? ORDER BY date_start LIMIT 6""", (rd,))
    out['announcements'] = q("""SELECT title, audience, publish_at FROM announcements
        ORDER BY publish_at DESC LIMIT 4""")
    out['ref_date'] = rd
    out['user'] = {k: user[k] for k in ('id', 'username', 'full_name', 'role')}
    out['role_label'] = ROLE_LABEL.get(user['role'], user['role'])
    return out


# ============================================================ laporan
def report_pl(start, end):
    rows = q("""SELECT a.code, a.name, a.type, a.subtype,
        SUM(jl.debit) d, SUM(jl.credit) c FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id JOIN journals j ON j.id=jl.journal_id
        WHERE j.posted=1 AND j.date BETWEEN ? AND ? AND a.type IN ('pendapatan','beban')
        GROUP BY a.id ORDER BY a.code""", (start, end))
    rev = [r for r in rows if r['type'] == 'pendapatan']
    exp = [r for r in rows if r['type'] == 'beban']
    for r in rev:
        r['amount'] = r['c'] - r['d']
    for r in exp:
        r['amount'] = r['d'] - r['c']
    tr = sum(r['amount'] for r in rev)
    te = sum(r['amount'] for r in exp)
    return {'revenue': rev, 'expense': exp, 'total_revenue': tr,
            'total_expense': te, 'surplus': tr - te, 'start': start, 'end': end}


def trial_balance():
    rows = q("""SELECT code, name, type, normal_balance, total_debit, total_credit, balance
                FROM v_trial_balance WHERE total_debit > 0 OR total_credit > 0 ORDER BY code""")
    return {'rows': rows,
            'total_debit': sum(r['total_debit'] for r in rows),
            'total_credit': sum(r['total_credit'] for r in rows)}


def aging_report():
    return q("""SELECT * FROM v_receivable ORDER BY days_overdue DESC, outstanding DESC""")


def payroll_summary(period):
    rows = q("""SELECT e.full_name, e.position, p.gross, p.total_deduction, p.net,
                p.deduction_bpjs_kes, p.deduction_bpjs_tk, p.deduction_pph21
                FROM payrolls p JOIN employees e ON e.id=p.employee_id
                WHERE p.period=? ORDER BY e.full_name""", (period,))
    tot = {k: sum(r[k] for r in rows) for k in
           ('gross', 'total_deduction', 'net', 'deduction_bpjs_kes', 'deduction_bpjs_tk', 'deduction_pph21')} if rows else {}
    return {'period': period, 'rows': rows, 'totals': tot}


def run_payroll(period, user):
    """Menjalankan payroll satu periode untuk seluruh pegawai aktif."""
    existing = q('SELECT COUNT(*) n FROM payrolls WHERE period=?', (period,), one=True)['n']
    if existing:
        raise ValueError(f'Payroll periode {period} sudah pernah dijalankan ({existing} baris).')
    emps = q("SELECT * FROM employees WHERE status='aktif'")
    if not emps:
        raise ValueError('Tidak ada pegawai aktif.')
    created = 0
    for i, e in enumerate(emps, 1):
        gross = (e['basic_salary'] or 0) + (e['allowance_role'] or 0) + \
                (e['allowance_transport'] or 0) + (e['allowance_meal'] or 0)
        late = q("""SELECT COUNT(*) n FROM employee_attendance
                    WHERE employee_id=? AND substr(date,1,7)=? AND status='A'""",
                 (e['id'], period), one=True)['n']
        absence = int(gross / 25) * late
        kes = int(gross * 0.01)
        tk = int(gross * 0.02)
        pph = 0 if gross < 4500000 else int((gross - 4500000) * 0.05)
        ded = kes + tk + pph + absence
        x('''INSERT INTO payrolls (payroll_no,period,employee_id,basic,allowance_role,
             allowance_transport,allowance_meal,gross,deduction_bpjs_kes,deduction_bpjs_tk,
             deduction_pph21,deduction_absence,total_deduction,net,employer_bpjs,status,created_at)
             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'draft',?)''',
          (f"PRL/{period.replace('-','')}/{i:04d}", period, e['id'], e['basic_salary'] or 0,
           e['allowance_role'] or 0, e['allowance_transport'] or 0, e['allowance_meal'] or 0,
           gross, kes, tk, pph, absence, ded, gross - ded,
           int(gross * 0.04) + int(gross * 0.037), now()))
        created += 1
    post_journal(f'{period}-28', f'Beban gaji periode {period}', 'PAYROLL',
                 [('5000', sum((e['basic_salary'] or 0) + (e['allowance_role'] or 0) for e in emps), 0),
                  ('2300', 0, sum((e['basic_salary'] or 0) + (e['allowance_role'] or 0) for e in emps))],
                 'payrolls', None, user)
    audit(user, 'payroll_run', 'payrolls', None, f'periode {period}, {created} pegawai')
    return {'period': period, 'employees': created}


def attendance_report(start, end):
    return q("""SELECT c.name class_name,
        SUM(CASE WHEN a.status='H' THEN 1 ELSE 0 END) hadir,
        SUM(CASE WHEN a.status='S' THEN 1 ELSE 0 END) sakit,
        SUM(CASE WHEN a.status='I' THEN 1 ELSE 0 END) izin,
        SUM(CASE WHEN a.status='A' THEN 1 ELSE 0 END) alpa,
        COUNT(*) total,
        ROUND(100.0*SUM(CASE WHEN a.status='H' THEN 1 ELSE 0 END)/COUNT(*),1) pct
        FROM attendance a JOIN students s ON s.id=a.student_id
        LEFT JOIN classes c ON c.id=s.class_id
        WHERE a.date BETWEEN ? AND ? GROUP BY c.id ORDER BY c.name""", (start, end))


def convert_lead(lead_id, user):
    lead = q('SELECT * FROM leads WHERE id=?', (lead_id,), one=True)
    if not lead:
        raise ValueError('Lead tidak ditemukan')
    if lead['converted_student_id']:
        raise ValueError('Lead ini sudah dikonversi menjadi murid')
    nis = next_number('students', 'nis', 'AM{0}{n:05d}'.replace('{0}', str(25000))[:2] + '{n:05d}') \
        if False else None
    last = q("SELECT nis FROM students WHERE nis LIKE 'AM%' ORDER BY nis DESC LIMIT 1", one=True)
    nxt = int(last['nis'][2:]) + 1 if last else 25001
    sid, _ = x('''INSERT INTO students (nis, full_name, gender, birth_date, program_id, entry_year_id,
                  entry_date, status) VALUES (?,?,?,?,?,?,?, 'aktif')''',
               (f'AM{nxt}', lead['child_name'], lead['child_gender'], lead['child_birth_date'],
                lead['program_id'], lead['academic_year_id'], dt.date.today().isoformat()))
    x('''INSERT INTO guardians (student_id, relation, full_name, phone, whatsapp, is_primary, is_billing)
         VALUES (?,?,?,?,?,1,1)''',
      (sid, lead['relation'] or 'Ayah', lead['parent_name'], lead['phone'], lead['whatsapp'] or lead['phone']))
    x("UPDATE leads SET stage='murid', converted_student_id=?, updated_at=? WHERE id=?",
      (sid, now(), lead_id))
    audit(user, 'convert', 'leads', lead_id, f'menjadi murid id {sid}')
    return {'student_id': sid, 'nis': f'AM{nxt}'}


# ============================================================ auth
def login(username, password, ip, ua, code=None):
    u = q('SELECT * FROM users WHERE username=?', (username,), one=True)
    if not u or not u['is_active'] or not verify_pw(password, u['salt'], u['password_hash']):
        return None
    if u.get('totp_enabled'):
        if not code:
            return ('2fa', None)
        if not totp_verify(u.get('totp_secret'), code) and not use_recovery(u, code):
            return ('2fa_bad', None)
    x('DELETE FROM sessions WHERE expires_at < ?', (now(),))   # bersihkan sesi mati
    tok = secrets.token_urlsafe(32)
    exp = (dt.datetime.now() + dt.timedelta(hours=SESSION_HOURS)).isoformat(timespec='seconds')
    x('INSERT INTO sessions (token,user_id,created_at,expires_at,ip,user_agent) VALUES (?,?,?,?,?,?)',
      (tok, u['id'], now(), exp, ip, ua[:200]))
    x('UPDATE users SET last_login=? WHERE id=?', (now(), u['id']))
    audit(u, 'login', 'session', None, None, ip)
    return tok, u


def session_user(token):
    if not token:
        return None
    s = q('''SELECT s.expires_at, u.* FROM sessions s JOIN users u ON u.id=s.user_id
             WHERE s.token=?''', (token,), one=True)
    if not s or s['expires_at'] < now() or not s['is_active']:
        return None
    return s


# ============================================================ meta
def meta_payload(user):
    settings = {r['key']: r['value'] for r in q('SELECT key,value FROM settings')}
    lookups = {}
    LK = {
        'programs': 'SELECT id, name FROM programs ORDER BY id',
        'classes': "SELECT id, name FROM classes WHERE is_active=1 ORDER BY name",
        'employees': "SELECT id, full_name AS name FROM employees WHERE status='aktif' ORDER BY full_name",
        'students': "SELECT id, full_name || ' (' || COALESCE(nis,'') || ')' AS name FROM students "
                    "WHERE status='aktif' ORDER BY full_name",
        'terms': 'SELECT id, name FROM terms ORDER BY id',
        'academic_years': 'SELECT id, name FROM academic_years ORDER BY id',
        'accounts': 'SELECT id, code || \' — \' || name AS name FROM accounts ORDER BY code',
        'vendors': 'SELECT id, name FROM vendors ORDER BY name',
        'items': 'SELECT id, name FROM items ORDER BY name',
        'item_categories': 'SELECT id, name FROM item_categories ORDER BY name',
        'invoices': "SELECT id, invoice_no || ' — ' || period AS name FROM invoices ORDER BY id DESC LIMIT 500",
        'books': "SELECT id, code || ' — ' || title AS name FROM books ORDER BY title",
        'canteen_products': "SELECT id, name || ' (' || price || ')' AS name FROM canteen_products ORDER BY name",
    }
    needed = set()
    for rk, r in RES.items():
        if not can_view(user, rk):
            continue
        for f in r.get('fields', []):
            if f['type'] == 'lookup' and f.get('lookup'):
                needed.add(f['lookup'])
    for k in needed:
        if k in LK:
            lookups[k] = q(LK[k])

    modules, resources = [], {}
    allowed_mods = ROLE_MODULES.get(user['role'], ['dashboard'])
    for m in MODULES:
        if m['key'] not in allowed_mods:
            continue
        mm = {'key': m['key'], 'label': m['label'], 'icon': m['icon'], 'res': []}
        for rk in m.get('res', []):
            if can_view(user, rk):
                r = RES[rk]
                mm['res'].append(rk)
                resources[rk] = {
                    'key': rk, 'label': r['label'], 'module': m['key'],
                    'cols': [{'k': c, 'l': l} for c, l in r['cols']],
                    'fields': r.get('fields', []),
                    'can_write': can_write(user, rk),
                    'order': r.get('order', ''),
                }
        if mm['res'] or m['key'] == 'dashboard':
            modules.append(mm)
    return {'settings': settings, 'lookups': lookups, 'modules': modules,
            'resources': resources, 'role_label': ROLE_LABEL.get(user['role'], user['role']),
            'user': {k: user[k] for k in ('id', 'username', 'full_name', 'role',
                                          'must_change_pw', 'totp_enabled')}}


# ============================================================ verifikasi dua langkah
def _b32d(s):
    s = (s or '').upper().replace(' ', '')
    s += '=' * ((8 - len(s) % 8) % 8)
    return base64.b32decode(s)


def totp_code(secret, offset=0, step=30, digits=6):
    key = _b32d(secret)
    msg = struct.pack('>Q', int(_now_ts() // step) + offset)
    h = hmac.new(key, msg, hashlib.sha1).digest()
    o = h[-1] & 0x0f
    n = (struct.unpack('>I', h[o:o + 4])[0] & 0x7fffffff) % (10 ** digits)
    return f'{n:0{digits}d}'


def totp_verify(secret, code, window=1):
    code = re.sub(r'\D', '', str(code or ''))
    if not secret or len(code) != 6:
        return False
    return any(hmac.compare_digest(totp_code(secret, w), code)
               for w in range(-window, window + 1))


def new_totp_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip('=')


def totp_uri(user, secret):
    issuer = urllib.parse.quote('Al-Multazam SIMS')
    label = urllib.parse.quote(f'Al-Multazam SIMS:{user["username"]}')
    return (f'otpauth://totp/{label}?secret={secret}&issuer={issuer}'
            f'&algorithm=SHA1&digits=6&period=30')


def make_recovery(n=6):
    codes = [f'{secrets.token_hex(2)[:4]}-{secrets.token_hex(2)[:4]}' for _ in range(n)]
    hashed = [hashlib.sha256(c.encode()).hexdigest() for c in codes]
    return codes, json.dumps(hashed)


def use_recovery(user, code):
    """Kode pemulihan sekali pakai."""
    raw = user.get('recovery_codes') or '[]'
    try:
        stored = json.loads(raw)
    except Exception:
        return False
    h = hashlib.sha256(str(code).strip().lower().encode()).hexdigest()
    if h in stored:
        stored.remove(h)
        x('UPDATE users SET recovery_codes=? WHERE id=?', (json.dumps(stored), user['id']))
        return True
    return False


# ============================================================ impor berkas
def _nrm(v):
    return re.sub(r'[^a-z0-9]', '', str(v or '').lower())


def _rows_csv(text):
    return [r for r in csv.reader(io.StringIO(text))]


def _rows_xlsx(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    shared = []
    if 'xl/sharedStrings.xml' in names:
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall(f'{ns}si'):
            shared.append(''.join(t.text or '' for t in si.iter(f'{ns}t')))
    sheet = next((n for n in names if re.match(r'xl/worksheets/sheet1\.xml$', n)), None)
    if not sheet:
        sheet = next(n for n in names if n.startswith('xl/worksheets/'))
    root = ET.fromstring(z.read(sheet))
    out = []
    for row in root.iter(f'{ns}row'):
        cells, width = {}, 0
        for c in row.findall(f'{ns}c'):
            ref = c.get('r') or ''
            m = re.match(r'([A-Z]+)', ref)
            idx = 0
            for ch in (m.group(1) if m else 'A'):
                idx = idx * 26 + (ord(ch) - 64)
            idx -= 1
            t = c.get('t')
            if t == 'inlineStr':
                val = ''.join(y.text or '' for y in c.iter(f'{ns}t'))
            else:
                v = c.find(f'{ns}v')
                val = v.text if v is not None else ''
                if t == 's' and val != '':
                    try:
                        val = shared[int(val)]
                    except Exception:
                        pass
            cells[idx] = val or ''
            width = max(width, idx + 1)
        out.append([cells.get(i, '') for i in range(width)])
    return out


def read_table(filename, raw):
    """Kembalikan list-of-list dari berkas .xlsx atau .csv."""
    name = (filename or '').lower()
    if name.endswith('.xlsx') or raw[:2] == b'PK':
        return [r for r in _rows_xlsx(raw) if any(str(c).strip() for c in r)]
    text = raw.decode('utf-8-sig', errors='replace')
    lines = text.splitlines() or ['']
    if '\t' in lines[0]:
        rows = [r for r in csv.reader(io.StringIO(text), delimiter='\t')]
    elif text.count(';') > text.count(','):
        rows = [r for r in csv.reader(io.StringIO(text), delimiter=';')]
    else:
        rows = _rows_csv(text)
    return [r for r in rows if any(str(c).strip() for c in r)]


ALIAS = {
    'nama': 'full_name', 'namalengkap': 'full_name', 'namamurid': 'full_name',
    'jk': 'gender', 'jeniskelamin': 'gender', 'tanggallahir': 'birth_date',
    'tgllahir': 'birth_date', 'nomorhp': 'phone', 'nohp': 'phone', 'telepon': 'phone',
    'wa': 'whatsapp', 'kode': 'code', 'judul': 'title', 'harga': 'price',
    'stok': 'stock', 'jumlah': 'qty', 'nominal': 'amount', 'tanggal': 'date',
}


def map_columns(resource, header):
    fields = write_fields(resource)
    names = [f['name'] for f in fields]
    by_key = {_nrm(f['name']): f['name'] for f in fields}
    by_label = {_nrm(f['label']): f['name'] for f in fields}
    mapping, unknown = {}, []
    for i, h in enumerate(header):
        key = _nrm(h)
        if not key:
            continue
        guess = by_key.get(key) or by_label.get(key) or ALIAS.get(key)
        if guess in names:
            mapping[i] = guess
        else:
            unknown.append(str(h))
    return mapping, unknown


def lookup_id(table, value):
    """Terjemahkan teks (nama/nis) menjadi id pada tabel acuan."""
    if value in (None, ''):
        return None
    if isinstance(value, (int, float)) or str(value).strip().isdigit():
        rid = int(float(value))
        row = q(f'SELECT id FROM {table} WHERE id=?', (rid,), one=True)
        return rid if row else None
    col = 'full_name' if table in ('students', 'employees') else 'name'
    row = q(f'SELECT id FROM {table} WHERE {col} LIKE ? LIMIT 1',
            (f'%{str(value).strip()}%',), one=True)
    return row['id'] if row else None


def _coerce(f, v):
    t = f['type']
    v = ('' if v is None else str(v)).strip()
    if v == '':
        return None
    if t in ('number', 'money'):
        clean = re.sub(r'[^0-9,.\-]', '', v)
        if ',' in clean and '.' in clean:
            clean = clean.replace('.', '').replace(',', '.')
        elif ',' in clean:
            clean = clean.replace(',', '.')
        return int(float(clean))
    if t == 'date':
        for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y', '%m/%d/%Y'):
            try:
                return dt.datetime.strptime(v[:10], fmt).date().isoformat()
            except ValueError:
                continue
        raise ValueError(f'tanggal tidak dikenali: {v}')
    if t == 'bool':
        return 1 if _nrm(v) in ('1', 'ya', 'yes', 'true', 'y', 'aktif') else 0
    return v


def import_preview(resource, filename, content_b64):
    if resource not in RES:
        raise ValueError('Jenis data tidak dikenal')
    raw = base64.b64decode(content_b64 or '')
    rows = read_table(filename, raw)
    if len(rows) < 2:
        raise ValueError('Berkas harus memuat baris judul dan minimal satu baris data.')
    header = [str(h).strip() for h in rows[0]]
    mapping, unknown = map_columns(resource, header)
    fields = {f['name']: f for f in write_fields(resource)}
    sample = []
    for r in rows[1:41]:
        sample.append({k: (r[i] if i < len(r) else '') for i, k in mapping.items()})
    return {'resource': resource, 'filename': filename, 'header': header,
            'columns': [{'header': header[i], 'field': mapping[i],
                         'label': fields[mapping[i]]['label']} for i in sorted(mapping)],
            'unknown': unknown, 'sample': sample, 'total': len(rows) - 1}


def import_run(resource, filename, content_b64, user, dry=False):
    if resource not in RES:
        raise ValueError('Jenis data tidak dikenal')
    if not can_write(user, resource):
        raise PermissionError('Anda tidak berhak menambah data ini')
    raw = base64.b64decode(content_b64 or '')
    rows = read_table(filename, raw)
    if len(rows) < 2:
        raise ValueError('Berkas harus memuat baris judul dan minimal satu baris data.')
    header = [str(h).strip() for h in rows[0]]
    mapping, _ = map_columns(resource, header)
    if not mapping:
        raise ValueError('Tidak ada kolom yang cocok dengan formulir. Periksa baris judul.')
    fields = {f['name']: f for f in write_fields(resource)}
    created, failed = 0, []
    for n, r in enumerate(rows[1:], start=2):
        payload = {}
        try:
            for i, key in mapping.items():
                f = fields[key]
                raw_v = r[i] if i < len(r) else ''
                if f['type'] == 'lookup' and f.get('lookup'):
                    payload[key] = lookup_id(f['lookup'], raw_v)
                    if f.get('req') and not payload[key]:
                        raise ValueError(f'{f["label"]}: "{raw_v}" tidak ditemukan')
                else:
                    payload[key] = _coerce(f, raw_v)
            for f in fields.values():
                if f.get('req') and not str(payload.get(f['name']) or '').strip():
                    raise ValueError(f'{f["label"]} wajib diisi')
            if not dry:
                create_row(resource, payload, user)
            created += 1
        except Exception as e:
            failed.append({'row': n, 'error': str(e)[:160]})
    if not dry:
        x('''INSERT INTO import_log (user_id, resource, filename, total, created, failed, note)
             VALUES (?,?,?,?,?,?,?)''',
          (user['id'], resource, filename, len(rows) - 1, created, len(failed), ''))
        audit(user, 'import', resource, None, f'{filename}: {created} masuk, {len(failed)} gagal')
    return {'total': len(rows) - 1, 'created': created, 'failed': failed}


def _xml_esc(v):
    return str(v).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def xlsx_bytes(header, sample):
    """Berkas .xlsx sederhana (satu sheet, teks inline) untuk templat impor."""
    def cell(ref, val):
        return (f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">'
                f'{_xml_esc(val)}</t></is></c>')

    def colname(i):
        s, i = '', i + 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s

    rows = []
    for ri, values in enumerate([header] + ([sample] if sample else [])):
        cells = ''.join(cell(f'{colname(ci)}{ri + 1}', v) for ci, v in enumerate(values))
        rows.append(f'<row r="{ri + 1}">{cells}</row>')
    sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             f'<sheetData>{"".join(rows)}</sheetData></worksheet>')
    parts = {
        '[Content_Types].xml':
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '</Types>',
        '_rels/.rels':
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>',
        'xl/workbook.xml':
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels':
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '</Relationships>',
        'xl/worksheets/sheet1.xml': sheet,
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return buf.getvalue()


def import_template(resource):
    fields = write_fields(resource)
    header = [f['label'] for f in fields]
    sample = []
    for f in fields:
        if f['type'] == 'date':
            sample.append(ref_date())
        elif f['type'] in ('number', 'money'):
            sample.append('0')
        elif f['type'] == 'bool':
            sample.append('1')
        elif f['type'] == 'select' and f.get('opts'):
            o = f['opts'][0]
            sample.append(o[0] if isinstance(o, (list, tuple)) else o)
        else:
            sample.append('')
    return xlsx_bytes(header, sample)


# ============================================================ halaman bayar publik
def _secret():
    r = q("SELECT value FROM settings WHERE key='app_secret'", one=True)
    return (r or {}).get('value') or 'sims-al-multazam'


def pay_token(invoice_no):
    return hmac.new(_secret().encode(), str(invoice_no).encode(), hashlib.sha256).hexdigest()[:20]


def public_invoice(inv_no, key):
    i = q('''SELECT i.*, s.full_name, s.nis, p.name AS program, c.name AS class_name
             FROM invoices i JOIN students s ON s.id=i.student_id
             LEFT JOIN programs p ON p.id=s.program_id
             LEFT JOIN classes c ON c.id=s.class_id
             WHERE i.invoice_no=?''', (inv_no,), one=True)
    if not i or not hmac.compare_digest(pay_token(i['invoice_no']), str(key or '')):
        return None
    s = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    parts = (i['full_name'] or '').split()
    return {
        'invoice_no': i['invoice_no'], 'period': i['period'],
        'student_name': i['full_name'],
        'student_masked': (parts[0] + ' ' + (parts[-1][0] + '.' if len(parts) > 1 else '')).strip(),
        'nis': i['nis'], 'class_name': i['class_name'], 'program': i['program'],
        'total': i['total'], 'paid_amount': i['paid_amount'],
        'outstanding': i['total'] - i['paid_amount'], 'status': i['status'],
        'due_date': i['due_date'],
        'school': {k: s.get(k, '') for k in
                   ('school_name', 'address', 'phone', 'email', 'bank_name',
                    'bank_account', 'bank_holder', 'payment_note', 'qris_note')},
        'requests': q('''SELECT amount, method, status, created_at FROM payment_requests
                         WHERE invoice_id=? ORDER BY id DESC LIMIT 5''', (i['id'],)),
    }


def save_proof(data_b64):
    if not data_b64:
        return ''
    raw = base64.b64decode(data_b64.split(',')[-1])
    if len(raw) > 3 * 1024 * 1024:
        raise ValueError('Berkas bukti melebihi 3 MB.')
    ext = 'jpg'
    if raw[:4] == b'\x89PNG':
        ext = 'png'
    elif raw[:4] == b'%PDF':
        ext = 'pdf'
    name = f'bukti-{dt.date.today():%Y%m%d}-{secrets.token_hex(4)}.{ext}'
    with open(os.path.join(UPLOADS, name), 'wb') as f:
        f.write(raw)
    return name


# ============================================================ whatsapp
def norm_phone(p):
    dg = re.sub(r'\D', '', str(p or ''))
    if dg.startswith('0'):
        dg = '62' + dg[1:]
    elif dg.startswith('8'):
        dg = '62' + dg
    return dg


def rupiah(n):
    return 'Rp ' + f'{int(n or 0):,}'.replace(',', '.')


BULAN = ['', 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus',
         'September', 'Oktober', 'November', 'Desember']


def bulan_id(period):
    try:
        y, m = str(period).split('-')
        return f'{BULAN[int(m)]} {y}'
    except Exception:
        return str(period)


def fill_template(body, ctx):
    for k, v in ctx.items():
        body = body.replace('{{' + k + '}}', str(v))
    return body


def _tambah_bulan(tgl, bulan=12):
    """Tambah bulan pada tanggal ISO dengan pemotongan akhir bulan."""
    y, m, d = (int(x) for x in tgl.split('-'))
    m2 = m - 1 + bulan
    y2, m2 = y + m2 // 12, m2 % 12 + 1
    akhir = [31, 29 if (y2 % 4 == 0 and (y2 % 100 != 0 or y2 % 400 == 0)) else 28,
             31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m2 - 1]
    return dt.date(y2, m2, min(d, akhir)).isoformat()


def _naik_versi(versi):
    """1.0 -> 1.1, 1.9 -> 1.10, 2 -> 2.1."""
    bagian = (versi or '1.0').split('.')
    try:
        if len(bagian) == 1:
            return bagian[0] + '.1'
        return bagian[0] + '.' + str(int(bagian[1]) + 1)
    except ValueError:
        return '1.1'


def tindak_lanjut_tinjau(kode, isi, user):
    """Catat bahwa sebuah dokumen sudah ditinjau: naikkan versi, geser jadwal berikutnya.

    Hak: pemilik dokumen (owner_role), kepala sekolah, dan super admin.
    """
    d = q('SELECT * FROM documents WHERE code = ?', (kode,), one=True)
    if not d:
        return 404, {'error': 'Dokumen tidak ditemukan'}
    if user['role'] not in (d['owner_role'], 'kepala_sekolah', 'super_admin'):
        return 403, {'error': 'Hanya pemilik dokumen atau kepala sekolah yang mencatat tinjauan'}
    ref = ref_date()
    isi = isi or {}
    berikut = (isi.get('next_review_on') or '').strip() or _tambah_bulan(ref, 12)
    try:
        tgl = dt.date.fromisoformat(berikut)
    except ValueError:
        return 422, {'error': 'Tanggal tinjau ulang harus berformat YYYY-MM-DD'}
    if tgl.isoformat() <= ref:
        return 422, {'error': 'Tanggal tinjau ulang berikutnya harus setelah %s' % ref}
    versi_lama = d['version'] or '1.0'
    versi_baru = (isi.get('versi') or '').strip() or _naik_versi(versi_lama)
    catatan = (isi.get('catatan') or 'Tinjauan rutin — tidak ada perubahan isi').strip()[:300]
    stempel = ref + 'T' + dt.datetime.now().strftime('%H:%M:%S')
    x("INSERT INTO document_reviews (document_id, reviewed_at, reviewer_id, reviewer_name,"
      " version_from, version_to, next_review_on, note) VALUES (?,?,?,?,?,?,?,?)",
      (d['id'], stempel, user['id'], user['full_name'], versi_lama, versi_baru,
       tgl.isoformat(), catatan))
    x("UPDATE documents SET review_on = ?, version = ?, updated_at = ? WHERE id = ?",
      (tgl.isoformat(), versi_baru, stempel.replace('T', ' '), d['id']))
    # pengingat yang belum terkirim untuk dokumen ini tidak perlu dikirim lagi
    sisa = q("SELECT COUNT(*) AS n FROM wa_outbox WHERE kind = 'tinjau_dokumen'"
             " AND ref_table = 'documents' AND ref_id = ? AND status = 'siap'",
             (d['id'],), one=True)['n']
    if sisa:
        x("DELETE FROM wa_outbox WHERE kind = 'tinjau_dokumen' AND ref_table = 'documents'"
          " AND ref_id = ? AND status = 'siap'", (d['id'],))
    audit(user, 'tinjau_dokumen', 'documents', d['id'],
          '%s: versi %s -> %s, tinjau ulang %s, %d pengingat dibatalkan'
          % (d['code'], versi_lama, versi_baru, tgl.isoformat(), sisa))
    return 200, {'kode': d['code'], 'judul': d['title'], 'versi_lama': versi_lama,
                 'versi_baru': versi_baru, 'tinjau_ulang': tgl.isoformat(),
                 'dicatat': stempel, 'catatan': catatan,
                 'antrean_wa_dibatalkan': sisa}


def riwayat_tinjau(kode=None, batas=50):
    """Riwayat tinjauan dokumen (semua dokumen atau satu dokumen)."""
    sql = ("""SELECT r.*, d.code, d.title FROM document_reviews r
              JOIN documents d ON d.id = r.document_id""")
    arg = ()
    if kode:
        d = q('SELECT id, code, title, version, review_on FROM documents WHERE code = ?',
              (kode,), one=True)
        if not d:
            return None
        sql += ' WHERE r.document_id = ?'
        arg = (d['id'],)
    sql += ' ORDER BY r.reviewed_at DESC, r.id DESC LIMIT ?'
    baris = q(sql, arg + (batas,))
    for b in baris:
        b.pop('id', None)
        b.pop('document_id', None)
    return {'dokumen': q('SELECT code, title, version, review_on FROM documents WHERE code = ?',
                         (kode,), one=True) if kode else None,
            'jumlah': len(baris), 'riwayat': baris}


def _audiens(dok):
    return [a.strip() for a in (dok['audience'] or '').split(',') if a.strip()]


def sosialisasi_dokumen():
    """Peta sosialisasi: kewajiban baca per dokumen dan per peran."""
    aktif = q('SELECT id, full_name, role, phone FROM users WHERE is_active = 1')
    baca = {}
    for r in q('SELECT document_id, user_id, read_at, note FROM document_reads'):
        baca.setdefault(r['document_id'], {})[r['user_id']] = r
    dokumen = []
    per_peran = {u['role']: {'role': u['role'], 'orang': 0, 'kewajiban': 0, 'dibaca': 0}
                 for u in aktif}
    for u in aktif:
        per_peran[u['role']]['orang'] += 1
    total_target = total_baca = dokumen_tanpa = 0
    for d in q('SELECT * FROM documents ORDER BY code'):
        aud = _audiens(d)
        target = [u for u in aktif if u['role'] in aud]
        sudah = [u for u in target if u['id'] in baca.get(d['id'], {})]
        belum = [u for u in target if u['id'] not in baca.get(d['id'], {})]
        if target and not sudah:
            dokumen_tanpa += 1
        total_target += len(target)
        total_baca += len(sudah)
        for u in target:
            per_peran[u['role']]['kewajiban'] += 1
            if u in sudah:
                per_peran[u['role']]['dibaca'] += 1
        dokumen.append({
            'kode': d['code'], 'judul': d['title'], 'audiens': aud, 'status': d['status'],
            'target': len(target), 'dibaca': len(sudah), 'belum': len(belum),
            'cakupan': round(100 * len(sudah) / len(target)) if target else 0,
            'belum_nama': [u['full_name'] for u in belum],
            'dibaca_nama': [{'nama': u['full_name'],
                             'tanggal': (baca[d['id']][u['id']]['read_at'] or '')[:10]}
                            for u in sudah]})
    return {'acuan': ref_date(),
            'ringkas': {'dokumen': len(dokumen), 'kewajiban': total_target,
                        'dibaca': total_baca, 'belum': total_target - total_baca,
                        'tanpa_pembaca': dokumen_tanpa,
                        'cakupan': round(100 * total_baca / total_target) if total_target else 0},
            'dokumen': dokumen,
            'per_peran': sorted([v for v in per_peran.values() if v['kewajiban']],
                                key=lambda x: (x['kewajiban'] - x['dibaca'], x['role']),
                                reverse=True)}


def catat_baca(kode, isi, user):
    """Catat bukti baca (sosialisasi) satu dokumen oleh satu pengguna."""
    d = q('SELECT * FROM documents WHERE code = ?', (kode,), one=True)
    if not d:
        return 404, {'error': 'Dokumen tidak ditemukan'}
    aud = _audiens(d)
    if user['role'] not in aud and user['role'] != 'super_admin':
        return 403, {'error': 'Dokumen ini bukan kewajiban peran Anda (%s)' % user['role']}
    lama = q('SELECT id, read_at, note FROM document_reads WHERE document_id = ? AND user_id = ?',
             (d['id'], user['id']), one=True)
    stempel = ref_date() + 'T' + dt.datetime.now().strftime('%H:%M:%S')
    if lama:
        return 200, {'kode': d['code'], 'judul': d['title'], 'sudah_tercatat': True,
                     'dibaca_pada': lama['read_at'], 'catatan': lama['note'],
                     'pesan': 'Bukti baca sudah pernah dicatat — tidak dobel.'}
    x('INSERT INTO document_reads (document_id, user_id, read_at, note) VALUES (?,?,?,?)',
      (d['id'], user['id'], stempel, (isi or {}).get('catatan')))
    audit(user, 'baca_dokumen', 'documents', d['id'], '%s: bukti baca dicatat' % d['code'])
    target = q('SELECT id FROM users WHERE is_active = 1 AND role IN (%s)'
               % ','.join('?' * len(aud)), aud) if aud else []
    dibaca = (q('SELECT COUNT(*) AS n FROM document_reads r JOIN users u ON u.id = r.user_id'
                ' WHERE r.document_id = ? AND u.role IN (%s)' % ','.join('?' * len(aud)),
                (d['id'],) + tuple(aud), one=True) or {}).get('n', 0) if aud else 0
    return 200, {'kode': d['code'], 'judul': d['title'], 'sudah_tercatat': False,
                 'dibaca_pada': stempel, 'cakupan': round(100 * dibaca / len(target)) if target else 0,
                 'dibaca': dibaca, 'target': len(target),
                 'pesan': 'Bukti baca dicatat. Terima kasih.'}


def permintaan_baca(kirim=True, user=None):
    """Siapkan pesan WhatsApp berisi daftar dokumen yang belum dicatat dibaca (per pengguna)."""
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ref = dt.date.fromisoformat(ref_date())
    stempel = ref.isoformat() + 'T' + dt.datetime.now().strftime('%H:%M:%S')
    sekolah = st.get('school_short') or st.get('school_name') or 'Al-Multazam'
    tpl = (q("SELECT body FROM message_templates WHERE code='WA_SOSIALISASI'",
             one=True) or {}).get('body')
    if not tpl:
        tpl = ('Assalamualaikum {{nama}}, ada {{jumlah}} dokumen sekolah yang belum tercatat Anda '
               'baca: {{daftar}}. Mohon dibuka di SIMS - Dokumen & Kurikulum, lalu tekan '
               '"Saya sudah membaca". - {{sekolah}}')
    aktif = q('SELECT id, full_name, role, phone FROM users WHERE is_active = 1'
              ' AND phone IS NOT NULL AND phone <> "" ORDER BY role, full_name')
    baca = {}
    for r in q('SELECT document_id, user_id FROM document_reads'):
        baca.setdefault(r['user_id'], set()).add(r['document_id'])
    dok = q("SELECT id, code, title, audience FROM documents WHERE status <> 'arsip' ORDER BY code")
    baris, disiapkan, dilewati = [], 0, 0
    for u in aktif:
        kurang = [d for d in dok if u['role'] in _audiens(d) and d['id'] not in baca.get(u['id'], set())]
        if not kurang:
            continue
        sudah = q("SELECT id FROM wa_outbox WHERE kind = 'sosialisasi_dokumen'"
                  " AND ref_table = 'users' AND ref_id = ? AND created_at >= ?",
                  (u['id'], (ref - dt.timedelta(days=7)).isoformat()), one=True)
        if sudah:
            dilewati += 1
        elif kirim:
            daftar = '; '.join('%s %s' % (d['code'], (d['title'] or '')[:40]) for d in kurang[:6])
            if len(kurang) > 6:
                daftar += '; dan %d dokumen lain' % (len(kurang) - 6)
            isi = (tpl.replace('{{nama}}', (u['full_name'] or 'Bapak/Ibu').split(',')[0])
                      .replace('{{jumlah}}', str(len(kurang)))
                      .replace('{{daftar}}', daftar)
                      .replace('{{sekolah}}', sekolah))
            x("INSERT INTO wa_outbox (user_id, phone, kind, body, status, ref_table, ref_id,"
              " created_at) VALUES (?,?,?,?,?,?,?,?)",
              (u['id'], norm_phone(u['phone']), 'sosialisasi_dokumen', isi, 'siap',
               'users', u['id'], stempel))
            disiapkan += 1
        baris.append({'nama': u['full_name'], 'peran': u['role'], 'phone': u['phone'],
                      'belum': len(kurang), 'dokumen': [d['code'] for d in kurang],
                      'sudah_diingatkan': bool(sudah)})
    if kirim and disiapkan and user:
        audit(user, 'permintaan_baca', 'documents', None,
              '%d pesan permintaan baca disiapkan untuk %d pengguna' % (disiapkan, len(baris)))
    return {'acuan': ref.isoformat(), 'pengguna': len(baris), 'disiapkan': disiapkan,
            'dilewati': dilewati, 'rincian': baris, 'template': tpl}


WEB_FIELDS = [
    ('web_hero_judul', 'Judul beranda', 80),
    ('web_hero_sub', 'Subjudul beranda', 200),
    ('web_cta_teks', 'Teks tombol utama', 40),
    ('web_ppdb_status', 'Status PPDB', 20),
    ('web_ppdb_info', 'Info gelombang PPDB', 160),
    ('web_jam', 'Jam layanan', 60),
    ('web_wa', 'WhatsApp website (62…)', 20),
    ('web_instagram', 'Instagram', 120),
    ('web_facebook', 'Facebook', 120),
    ('web_youtube', 'YouTube', 120),
    ('web_kepsek_nama', 'Nama kepala sekolah', 60),
    ('web_kepsek_sambutan', 'Sambutan kepala sekolah', 600),
    ('web_running_text', 'Teks berjalan (kiosk & web)', 200),
    ('web_kiosk_judul', 'Judul layar kiosk', 80),
    ('web_kiosk_detik', 'Detik per slide kiosk', 3),
    ('web_kiosk_aktif', 'Kiosk aktif (1/0)', 1),
]
IDENTITAS = [('school_name', 'Nama sekolah'), ('school_short', 'Nama pendek'),
             ('tagline', 'Tagline'), ('address', 'Alamat'), ('phone', 'Telepon'),
             ('email', 'Email'), ('foundation', 'Yayasan')]


def situs_pengaturan():
    """Isi pengaturan website/kiosk + isi yang akan tampil di situs publik."""
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ref = ref_date()
    return {
        'acuan': ref,
        'identitas': [{'key': k, 'label': lbl, 'value': st.get(k, '')} for k, lbl in IDENTITAS],
        'web': [{'key': k, 'label': lbl, 'value': st.get(k, ''), 'maks': m}
                for k, lbl, m in WEB_FIELDS],
        'isi': {
            'pengumuman': q("""SELECT id, title, body, publish_at FROM announcements
                                WHERE status = 'terbit' AND publish_at <= ?
                                ORDER BY publish_at DESC LIMIT 10""", (ref,)),
            'agenda': q("""SELECT id, title, type, date_start, location FROM events
                            WHERE date_start >= ? ORDER BY date_start LIMIT 10""", (ref,)),
            'artikel': q("""SELECT id, title, slug FROM posts WHERE status = 'terbit'
                             ORDER BY 1 DESC LIMIT 10"""),
            'halaman': q('SELECT id, slug, title FROM pages ORDER BY slug'),
            'jumlah': {k: q('SELECT COUNT(*) AS n FROM ' + t, one=True)['n']
                       for k, t in (('pengumuman', 'announcements'), ('agenda', 'events'),
                                    ('artikel', 'posts'), ('halaman', 'pages'))},
        }}


def simpan_situs(isi, user):
    """Simpan pengaturan website (settings web_* + identitas sekolah)."""
    if user['role'] not in ('super_admin', 'kepala_sekolah', 'akademik'):
        return 403, {'error': 'Hanya super admin, kepala sekolah, atau akademik yang mengubah website'}
    diizinkan = {k: m for k, _l, m in WEB_FIELDS}
    diizinkan.update({k: 200 for k, _l in IDENTITAS})
    diubah = []
    for k, nilai in (isi or {}).items():
        if k not in diizinkan:
            continue
        v = ('' if nilai is None else str(nilai)).strip()[:diizinkan[k]]
        lama = q('SELECT value FROM settings WHERE key = ?', (k,), one=True)
        if lama is None:
            x('INSERT INTO settings (key, value) VALUES (?,?)', (k, v))
        elif (lama['value'] or '') == v:
            continue
        else:
            x('UPDATE settings SET value = ? WHERE key = ?', (v, k))
        diubah.append(k)
    if diubah:
        audit(user, 'ubah_website', 'settings', None, ', '.join(diubah)[:400])
    return 200, {'diubah': len(diubah), 'field': diubah}


_KIOSK_COBA = {}          # pembatas percobaan pencarian data anak per IP


def kiosk_cari_anak(nis, tgl_lahir, ip=''):
    """Data ringkas perkembangan anak untuk layar kiosk (tanpa login).

    Kunci: NIS + tanggal lahir (YYYY-MM-DD). Dibatasi 5 percobaan / 10 menit / IP.
    Tidak mengembalikan alamat, NIK, atau data wali selain nama panggilan murid.
    """
    sekarang = dt.datetime.now()
    jejak = [t for t in _KIOSK_COBA.get(ip, []) if (sekarang - t).total_seconds() < 600]
    if len(jejak) >= 5:
        return 429, {'error': 'Terlalu banyak percobaan. Coba lagi 10 menit lagi.'}
    jejak.append(sekarang)
    _KIOSK_COBA[ip] = jejak
    nis = (nis or '').strip()
    tgl = (tgl_lahir or '').strip()
    if len(nis) < 3 or not tgl:
        return 400, {'error': 'NIS dan tanggal lahir wajib diisi.'}
    sw = q("""SELECT s.*, c.name AS kelas, p.name AS program FROM students s
               LEFT JOIN classes c ON c.id = s.class_id
               LEFT JOIN programs p ON p.id = s.program_id
              WHERE s.nis = ?""", (nis,), one=True)
    if not sw or (sw['birth_date'] or '')[:10] != tgl:
        return 404, {'error': 'NIS dan tanggal lahir tidak cocok. Hubungi kantor sekolah.'}
    _KIOSK_COBA[ip] = jejak[:-1]        # percobaan yang berhasil tidak dihitung
    ref = dt.date.fromisoformat(ref_date())
    awal_bulan = ref.replace(day=1).isoformat()
    hadir = q("""SELECT status, COUNT(*) AS n FROM attendance
                  WHERE student_id = ? AND date >= ? GROUP BY status""",
              (sw['id'], awal_bulan))
    tagihan = q("""SELECT invoice_no, period, due_date, total,
                            (total - COALESCE(paid_amount,0)) AS outstanding
                     FROM invoices WHERE student_id = ? AND status <> 'lunas'
                    ORDER BY due_date LIMIT 5""", (sw['id'],))
    # Hanya rapor yang sudah difinalkan yang boleh tampil di layar lobi —
    # draf masih bisa berubah dan bukan untuk dibaca orang tua.
    rapor = q("""SELECT term_id, narrative, strengths, growth_areas, final_note,
                        attendance_h, attendance_s, attendance_i, attendance_a, status
                   FROM report_cards WHERE student_id = ? AND status IN ('final','terkirim')
                  ORDER BY term_id DESC LIMIT 1""", (sw['id'],), one=True)
    setoran = q("""SELECT date, kind, surah, ayah_from, ayah_to, score, fluency, tajwid
                     FROM tahfidz_records WHERE student_id = ?
                    ORDER BY date DESC LIMIT 5""", (sw['id'],))
    bayar = q("""SELECT date, amount, method, reference FROM payments
                  WHERE student_id = ? ORDER BY date DESC LIMIT 3""", (sw['id'],))
    skala = q("""SELECT scale, COUNT(*) AS n FROM assessments
                  WHERE student_id = ? GROUP BY scale""", (sw['id'],))
    return 200, {
        'murid': {'nis': sw['nis'], 'nama': sw['full_name'], 'panggilan': sw['nickname'],
                  'kelas': sw['kelas'], 'program': sw['program'], 'status': sw['status'],
                  'tahun_masuk': sw['entry_date']},
        'kehadiran': {r['status']: r['n'] for r in hadir},
        'tagihan': {'jumlah': len(tagihan),
                    'total': sum(int(t['outstanding'] or 0) for t in tagihan),
                    'rincian': tagihan},
        'rapor': rapor,
        'tahfidz': setoran,
        'pembayaran': bayar,
        'asesmen': skala,
        'acuan': ref.isoformat(),
        'pesan': 'Tampilkan layar ini kepada petugas bila perlu bantuan.',
    }


AUDIENS_UMUM = ('umum', 'semua', 'orang_tua', 'wali', 'publik')


def pengumuman_publik(batas=12):
    """Pengumuman yang boleh tampil di situs/kiosk (tidak memuat yang khusus pegawai)."""
    tanda = ','.join('?' * len(AUDIENS_UMUM))
    now = ref_date()
    return q("""SELECT title, body, publish_at, audience, class_id FROM announcements
                 WHERE status = 'terbit' AND publish_at <= ?
                   AND (expire_at IS NULL OR expire_at = '' OR expire_at >= ?)
                   AND (audience IS NULL OR audience = '' OR audience IN (%s))
                 ORDER BY publish_at DESC LIMIT ?""" % tanda,
             (now, now) + AUDIENS_UMUM + (batas,))


def situs_ustadzah():
    """Profil ustadzah & tim untuk halaman publik /ustadzah."""
    ref = ref_date()
    baris = q("""SELECT e.id, e.full_name, e.nickname, e.position, e.department, e.education,
                        e.major, e.certifications, e.join_date, e.gender,
                        (SELECT GROUP_CONCAT(c.name, ', ') FROM classes c
                          WHERE c.homeroom_employee_id = e.id) AS kelas,
                        (SELECT COUNT(*) FROM tahfidz_records t WHERE t.teacher_id = e.id) AS setoran
                   FROM employees e WHERE e.status = 'aktif'
                  ORDER BY e.department, e.position, e.full_name""")
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    return {'acuan': ref,
            'sekolah': {'nama': st.get('school_name', ''), 'pendek': st.get('school_short', ''),
                        'tagline': st.get('tagline', ''), 'alamat': st.get('address', ''),
                        'telepon': st.get('phone', ''), 'email': st.get('email', ''),
                        'wa': st.get('web_wa', '')},
            'ringkas': {'orang': len(baris),
                        'departemen': len({b['department'] for b in baris if b['department']})},
            'ustadzah': baris}


def situs_rencana():
    """Rencana sekolah: tahun ajaran, program & biaya, KOSP, rencana 5 tahun, agenda tahunan."""
    ref = dt.date.fromisoformat(ref_date())
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ta = q('SELECT name, start_date, end_date, status FROM academic_years ORDER BY start_date DESC',
           one=True)
    biaya = q('SELECT code, program_name, monthly_fee, entry_fee, reg_fee FROM biaya_referensi'
              ' ORDER BY code')
    dok = {}
    for kode in ('K1', 'K14'):
        d = q('SELECT code, title, summary, version, review_on FROM documents WHERE code = ?',
              (kode,), one=True)
        if d:
            d['bagian'] = q('SELECT seq, title FROM document_sections WHERE document_id ='
                            ' (SELECT id FROM documents WHERE code = ?) ORDER BY seq LIMIT 14', (kode,))
            dok[kode] = d
    bulan = q("""SELECT substr(date_start, 1, 7) AS bulan, COUNT(*) AS n FROM events
                  WHERE date_start >= ? GROUP BY bulan ORDER BY bulan LIMIT 12""",
              (ta['start_date'] if ta else ref.isoformat(),))
    agenda = q("""SELECT title, type, date_start, location FROM events
                   WHERE date_start >= ? ORDER BY date_start LIMIT 12""",
               (ta['start_date'] if ta else ref.isoformat(),))
    return {'acuan': ref.isoformat(),
            'sekolah': {'nama': st.get('school_name', ''), 'pendek': st.get('school_short', ''),
                        'tagline': st.get('tagline', ''), 'alamat': st.get('address', ''),
                        'telepon': st.get('phone', ''), 'wa': st.get('web_wa', '')},
            'tahun_ajaran': ta, 'biaya': biaya,
            'dokumen': dok,
            'agenda': agenda, 'agenda_per_bulan': bulan,
            'fokus_tahun': [
                {'judul': 'Kurikulum & Pembelajaran', 'isi': 'KOSP 2027/2028, ATP 32 pekan, '
                 'asesmen perkembangan 4 skala, rapor naratif dua semester.'},
                {'judul': 'Penguatan Tahfidz & Adab', 'isi': 'Setoran harian, target juz 30, '
                 'pembiasaan adab pagi dan shalat berjamaah.'},
                {'judul': 'Guru & Tenaga Kependidikan', 'isi': 'Pelatihan Montessori 12 pertemuan, '
                 'KPI pegawai, pendampingan micro teaching.'},
                {'judul': 'Sarana & Lingkungan Belajar', 'isi': 'Penataan lima area Montessori, '
                 'kebun mini, dan keamanan area bermain.'},
                {'judul': 'Kemitraan Wali Murid', 'isi': 'Parenting day bulanan, portal wali, '
                 'laporan perkembangan berkala.'},
            ]}


def pengumuman_sebaran():
    """Daftar pengumuman + sasaran + status penyebaran WhatsApp."""
    baris = q("""SELECT a.*, c.name AS kelas, u.full_name AS penulis FROM announcements a
                   LEFT JOIN classes c ON c.id = a.class_id
                   LEFT JOIN users u ON u.id = a.author_id
                  ORDER BY a.publish_at DESC, a.id DESC LIMIT 100""")
    for b in baris:
        b['sasaran'] = ('kelas ' + b['kelas']) if b['kelas'] else (b['audience'] or 'umum')
        wa = q("SELECT SUM(CASE WHEN status = 'terkirim' THEN 1 ELSE 0 END) AS terkirim,"
               " SUM(CASE WHEN status IN ('siap','kirim') THEN 1 ELSE 0 END) AS antre, COUNT(*) AS total"
               " FROM wa_outbox WHERE kind = 'pengumuman'"
               " AND ref_table = 'announcements' AND ref_id = ?", (b['id'],), one=True) or {}
        b['wa_terkirim'] = wa.get('terkirim') or 0
        b['wa_antre'] = wa.get('antre') or 0
        b['wa_total'] = wa.get('total') or 0
        sql_wali = ("SELECT COUNT(DISTINCT g.id) AS n FROM guardians g"
                    " JOIN students s ON s.id = g.student_id"
                    " WHERE s.status = 'aktif' AND g.is_billing = 1")
        arg_wali = ()
        if b['class_id']:
            sql_wali += ' AND s.class_id = ?'
            arg_wali = (b['class_id'],)
        b['penerima'] = (q(sql_wali, arg_wali, one=True) or {}).get('n') or 0
    return {'jumlah': len(baris), 'pengumuman': baris}


def sebar_pengumuman(aid, user=None):
    """Siapkan WhatsApp pengumuman ke wali murid sasaran (per kelas bila diisi)."""
    a = q('SELECT * FROM announcements WHERE id = ?', (aid,), one=True)
    if not a:
        return 404, {'error': 'Pengumuman tidak ditemukan'}
    if a['status'] != 'terbit':
        return 422, {'error': 'Terbitkan pengumuman dulu sebelum disebarkan'}
    if (a.get('audience') or '') == 'pegawai' and not a.get('class_id'):
        return 422, {'error': 'Pengumuman khusus pegawai tidak disebarkan ke wali murid'}
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ref = dt.date.fromisoformat(ref_date())
    stempel = ref.isoformat() + 'T' + dt.datetime.now().strftime('%H:%M:%S')
    sekolah = st.get('school_short') or st.get('school_name') or 'Al-Multazam'
    tpl = (q("SELECT body FROM message_templates WHERE code='WA_PENGUMUMAN'", one=True) or {}).get('body')
    if not tpl:
        tpl = ('Assalamualaikum {{nama_wali}}, pengumuman sekolah: {{judul}}. {{isi}} '
               'Selengkapnya di Portal Wali SIMS. - {{sekolah}}')
    sql = ("""SELECT g.full_name, g.phone, g.whatsapp, s.full_name AS murid, s.id AS sid
                FROM guardians g JOIN students s ON s.id = g.student_id
               WHERE s.status = 'aktif' AND g.is_billing = 1""")
    arg = ()
    if a['class_id']:
        sql += ' AND s.class_id = ?'
        arg = (a['class_id'],)
    wali = q(sql, arg)
    if not wali:
        wali = q("""SELECT g.full_name, g.phone, g.whatsapp, s.full_name AS murid, s.id AS sid
                      FROM guardians g JOIN students s ON s.id = g.student_id
                     WHERE s.status = 'aktif'""")
    isi_ringkas = (a['body'] or '').strip().replace('\n', ' ')[:220]
    disiapkan = dilewati = 0
    for w in wali:
        nomor = norm_phone(w['whatsapp'] or w['phone'] or '')
        if not nomor:
            dilewati += 1
            continue
        sudah = q("SELECT id FROM wa_outbox WHERE kind = 'pengumuman'"
                  " AND ref_table = 'announcements' AND ref_id = ? AND phone = ? AND created_at >= ?",
                  (aid, nomor, (ref - dt.timedelta(days=7)).isoformat()), one=True)
        if sudah:
            dilewati += 1
            continue
        isi = (tpl.replace('{{nama_wali}}', (w['full_name'] or 'Bapak/Ibu').split(',')[0])
                  .replace('{{judul}}', a['title'] or '')
                  .replace('{{isi}}', isi_ringkas)
                  .replace('{{sekolah}}', sekolah))
        x("INSERT INTO wa_outbox (phone, kind, body, status, ref_table, ref_id, created_at)"
          " VALUES (?,?,?,?,?,?,?)",
          (nomor, 'pengumuman', isi, 'siap', 'announcements', aid, stempel))
        disiapkan += 1
    if user and disiapkan:
        audit(user, 'sebar_pengumuman', 'announcements', aid,
              '%s: %d pesan WA disiapkan' % (a['title'][:80], disiapkan))
    return 200, {'id': aid, 'judul': a['title'], 'sasaran': ('kelas %s' % a['class_id'])
                 if a['class_id'] else (a['audience'] or 'umum'),
                 'wali': len(wali), 'disiapkan': disiapkan, 'dilewati': dilewati}


_PANEL_KODE = {}


def buat_kode_kiosk(user):
    """Wali membuat kode sekali pakai (6 digit, 5 menit) untuk dibuka di layar kiosk."""
    if user['role'] not in ('orang_tua', 'super_admin', 'kepala_sekolah'):
        return 403, {'error': 'Kode kiosk hanya untuk akun wali murid'}
    anak = q('SELECT student_id FROM users WHERE id = ?', (user['id'],), one=True) or {}
    sid = anak.get('student_id')
    if user['role'] == 'orang_tua' and not sid:
        g = q('SELECT student_id FROM guardians WHERE phone = ? OR whatsapp = ?',
              (user.get('phone') or '', user.get('phone') or ''), one=True)
        sid = (g or {}).get('student_id')
    if not sid:
        return 422, {'error': 'Akun ini belum terhubung ke data murid. Hubungi kantor sekolah.'}
    x('DELETE FROM kiosk_codes WHERE user_id = ?', (user['id'],))
    kode = None
    for _ in range(12):
        calon = '%06d' % secrets.randbelow(1000000)
        if not q('SELECT 1 FROM kiosk_codes WHERE code = ?', (calon,), one=True):
            kode = calon
            break
    if not kode:
        return 500, {'error': 'Gagal membuat kode, coba lagi.'}
    sekarang = dt.datetime.now()
    kedaluwarsa = (sekarang + dt.timedelta(minutes=5)).isoformat(timespec='seconds')
    x('INSERT INTO kiosk_codes (code, user_id, created_at, expires_at) VALUES (?,?,?,?)',
      (kode, user['id'], sekarang.isoformat(timespec='seconds'), kedaluwarsa))
    murid = q('SELECT full_name, nis FROM students WHERE id = ?', (sid,), one=True) or {}
    return 200, {'kode': kode, 'berlaku_sampai': kedaluwarsa, 'detik': 300,
                 'murid': murid.get('full_name'), 'nis': murid.get('nis'),
                 'pesan': 'Masukkan kode ini pada layar kiosk dalam 5 menit.'}


def tukar_kode_kiosk(kode, ip=''):
    """Kiosk menukar kode wali menjadi ringkasan perkembangan anak (sekali pakai)."""
    sekarang = dt.datetime.now()
    jejak = [t for t in _PANEL_KODE.get(ip, []) if (sekarang - t).total_seconds() < 600]
    if len(jejak) >= 10:
        return 429, {'error': 'Terlalu banyak percobaan. Tunggu beberapa menit.'}
    jejak.append(sekarang)
    _PANEL_KODE[ip] = jejak
    kode = (kode or '').strip()
    if not re.fullmatch(r'\d{6}', kode):
        return 400, {'error': 'Kode terdiri dari 6 angka.'}
    kc = q('SELECT * FROM kiosk_codes WHERE code = ?', (kode,), one=True)
    if not kc:
        return 404, {'error': 'Kode tidak dikenal. Minta kode baru dari Portal Wali.'}
    if kc['used_at']:
        return 410, {'error': 'Kode sudah dipakai. Minta kode baru dari Portal Wali.'}
    if (kc['expires_at'] or '') < sekarang.isoformat(timespec='seconds'):
        return 410, {'error': 'Kode sudah kedaluwarsa. Minta kode baru dari Portal Wali.'}
    u = q('SELECT * FROM users WHERE id = ?', (kc['user_id'],), one=True)
    if not u:
        return 404, {'error': 'Akun wali tidak ditemukan.'}
    x("UPDATE kiosk_codes SET used_at = ? WHERE id = ?",
      (sekarang.isoformat(timespec='seconds'), kc['id']))
    penuh = parent_overview(u) or {}
    anak = (penuh.get('children') or [{}])[0] or {}
    sw = dict(anak.get('student') or {})
    for rahasia in ('parent_phone', 'parent_wa', 'parent_name', 'address', 'nik', 'notes'):
        sw.pop(rahasia, None)          # layar publik: jangan tampilkan kontak/alamat wali
    return 200, {'terbuka': True, 'murid': sw.get('full_name'), 'nis': sw.get('nis'),
                 'anak': {'siswa': sw, 'kehadiran': anak.get('attendance'),
                          'tagihan': anak.get('invoices'), 'pembayaran': anak.get('payments'),
                          'tahfidz': anak.get('tahfidz'), 'asesmen': anak.get('assessments'),
                          'rapor': anak.get('report'), 'tunggakan': anak.get('outstanding'),
                          'wali': [{'hubungan': g.get('relation'), 'nama': g.get('full_name')}
                                   for g in (anak.get('guardians') or [])]},
                 'pengumuman': penuh.get('announcements') or [],
                 'pesan': 'Layar akan tertutup otomatis dalam 90 detik.'}


def situs_publik():
    """Data yang dipakai situs sekolah dan layar kiosk (tanpa login)."""
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ref = ref_date()
    web = {k: st.get(k, '') for k, _l, _m in WEB_FIELDS}
    return {
        'identitas': {
            'nama': st.get('school_name', ''), 'pendek': st.get('school_short', ''),
            'tagline': st.get('tagline', ''), 'alamat': st.get('address', ''),
            'telepon': st.get('phone', ''), 'email': st.get('email', ''),
            'yayasan': st.get('foundation', ''), 'wa': web.get('web_wa', ''),
            'instagram': web.get('web_instagram', ''), 'facebook': web.get('web_facebook', ''),
            'youtube': web.get('web_youtube', ''),
        },
        'beranda': {'judul': web.get('web_hero_judul', ''), 'sub': web.get('web_hero_sub', ''),
                    'cta': web.get('web_cta_teks', ''),
                    'ppdb_status': web.get('web_ppdb_status', ''),
                    'ppdb_info': web.get('web_ppdb_info', ''),
                    'jam': web.get('web_jam', ''),
                    'running_text': web.get('web_running_text', ''),
                    'kepsek': {'nama': web.get('web_kepsek_nama', ''),
                               'sambutan': web.get('web_kepsek_sambutan', '')}},
        'kiosk': {'judul': web.get('web_kiosk_judul', ''), 'aktif': web.get('web_kiosk_aktif') == '1',
                  'detik': int(web.get('web_kiosk_detik') or 12)},
        'pengumuman': pengumuman_publik(12),
        'agenda': q("""SELECT title, type, date_start, date_end, location FROM events
                        WHERE date_start >= ? ORDER BY date_start LIMIT 12""", (ref,)),
        'program': q('SELECT code, name, age_min, age_max, monthly_fee, entry_fee FROM programs'
                     ' WHERE is_active = 1 ORDER BY id LIMIT 10'),
        'ustadzah': q("""SELECT full_name, nickname, position, department, education
                            FROM employees WHERE status = 'aktif'
                            ORDER BY department, full_name LIMIT 40"""),
        'statistik': {
            'murid': q("SELECT COUNT(*) AS n FROM students WHERE status = 'aktif'", one=True)['n'],
            'kelas': q('SELECT COUNT(*) AS n FROM classes', one=True)['n'],
            'ustadzah': q("SELECT COUNT(*) AS n FROM employees WHERE status = 'aktif'",
                          one=True)['n'],
            'program': q('SELECT COUNT(*) AS n FROM programs WHERE is_active = 1', one=True)['n'],
        },
        'acuan': ref,
    }


def pengingat_dokumen(kirim=True, ambang_hari=None, user=None):
    """Siapkan pengingat WhatsApp untuk dokumen yang jadwal tinjau ulangnya dekat/lewat.

    kirim=False  -> hanya pratinjau (tidak menulis apa pun)
    kirim=True   -> baris masuk wa_outbox berstatus 'siap' (dikirim job wa_dispatch)
    Anti-duplikat: satu dokumen maksimal diingatkan sekali per 7 hari.
    """
    st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    ambang = int(ambang_hari if ambang_hari is not None
                 else (st.get('dokumen_review_days') or 30))
    ref = dt.date.fromisoformat(ref_date())
    batas = ref + dt.timedelta(days=ambang)
    sekolah = st.get('school_short') or st.get('school_name') or 'Al-Multazam'
    tpl = (q("SELECT body FROM message_templates WHERE code='WA_REVIEW'", one=True) or {}).get('body')
    if not tpl:
        tpl = ('Assalamualaikum {{nama}}, dokumen {{kode}} - {{judul}} dijadwalkan tinjau ulang '
               '{{tanggal}} ({{waktu}}). Mohon diperiksa di SIMS - Dokumen & Kurikulum. - {{sekolah}}')
    # jam tulis memakai tanggal acuan data (SIMS memakai acuan 30-09-2027), bukan jam dinding
    stempel = ref.isoformat() + 'T' + dt.datetime.now().strftime('%H:%M:%S')
    baris, disiapkan, dilewati = [], 0, 0
    for d in q("SELECT * FROM documents WHERE status <> 'arsip' AND review_on IS NOT NULL"
               " AND review_on <= ? ORDER BY review_on", (batas.isoformat(),)):
        tgl = dt.date.fromisoformat(d['review_on'])
        hari = (tgl - ref).days
        if hari < 0:
            waktu = 'lewat %d hari' % abs(hari)
        elif hari == 0:
            waktu = 'jatuh tempo hari ini'
        else:
            waktu = '%d hari lagi' % hari
        penerima = q("SELECT id, full_name, phone, role FROM users WHERE is_active = 1"
                     " AND role = ? AND phone IS NOT NULL AND phone <> ''",
                     (d['owner_role'],))
        if not penerima:
            penerima = q("SELECT id, full_name, phone, role FROM users WHERE is_active = 1"
                         " AND role IN ('kepala_sekolah', 'super_admin')"
                         " AND phone IS NOT NULL AND phone <> ''")
        sudah = q("SELECT id FROM wa_outbox WHERE kind = 'tinjau_dokumen'"
                  " AND ref_table = 'documents' AND ref_id = ? AND created_at >= ?",
                  (d['id'], (ref - dt.timedelta(days=7)).isoformat()), one=True)
        if not sudah and not kirim:
            disiapkan += len(penerima)      # pratinjau: pesan yang AKAN masuk antrean
        if kirim and not sudah:
            for p_ in penerima:
                isi = (tpl.replace('{{nama}}', (p_['full_name'] or 'Bapak/Ibu').split(',')[0])
                          .replace('{{kode}}', d['code'])
                          .replace('{{judul}}', d['title'])
                          .replace('{{tanggal}}', d['review_on'])
                          .replace('{{waktu}}', waktu)
                          .replace('{{sekolah}}', sekolah))
                x("INSERT INTO wa_outbox (user_id, phone, kind, body, status, ref_table,"
                  " ref_id, created_at) VALUES (?,?,?,?,?,?,?,?)",
                  ((user or {}).get('id') or 1, norm_phone(p_['phone']), 'tinjau_dokumen',
                   isi, 'siap', 'documents', d['id'], stempel))
                disiapkan += 1
        elif sudah:
            dilewati += 1
        baris.append({'kode': d['code'], 'judul': d['title'], 'review_on': d['review_on'],
                      'hari': hari, 'waktu': waktu, 'lewat': hari < 0,
                      'penerima': [{'nama': p_['full_name'], 'role': p_['role'],
                                    'phone': p_['phone']} for p_ in penerima],
                      'sudah_diingatkan': bool(sudah)})
    if kirim and disiapkan and user:
        audit(user, 'pengingat_dokumen', 'documents', None,
              '%d pengingat disiapkan untuk %d dokumen' % (disiapkan, len(baris)))
    return {'acuan': ref.isoformat(), 'ambang_hari': ambang, 'batas': batas.isoformat(),
            'jumlah': len(baris), 'disiapkan': disiapkan, 'dilewati': dilewati,
            'dokumen': baris, 'template': tpl,
            'tinjauan': riwayat_tinjau(batas=10).get('riwayat', [])}


def prepare_wa(user, kind, ref_id):
    ctx, phone, sid, ref_table, code = {}, '', None, None, None
    if kind in ('kuitansi', 'tagihan'):
        inv = q('''SELECT i.*, s.full_name AS nama_anak, s.id AS sid,
                          g.full_name AS nama_wali, g.whatsapp, g.phone
                   FROM invoices i JOIN students s ON s.id=i.student_id
                   LEFT JOIN guardians g ON g.student_id=s.id AND g.is_primary=1
                   WHERE i.id=?''', (ref_id,), one=True)
        if not inv:
            raise ValueError('Tagihan tidak ditemukan')
        phone = inv['whatsapp'] or inv['phone'] or ''
        sid = inv['sid']
        st = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
        ctx = {'nama_wali': inv['nama_wali'] or 'Bapak/Ibu', 'nama_anak': inv['nama_anak'],
               'periode': bulan_id(inv['period']),
               'jumlah': rupiah(inv['total'] - inv['paid_amount']),
               'sekolah': st.get('school_short', '')}
        if kind == 'tagihan':
            code, ref_table = 'WA_TAGIHAN', 'invoices'
        else:
            code, ref_table = 'WA_KUITANSI', 'payments'
    elif kind == 'pengumuman':
        a = q('SELECT * FROM announcements WHERE id=?', (ref_id,), one=True)
        if not a:
            raise ValueError('Pengumuman tidak ditemukan')
        ctx = {'acara': a['title'], 'tanggal': a['publish_at'], 'lokasi': 'sekolah'}
        code, ref_table = 'WA_UNDANGAN', 'announcements'
    else:
        raise ValueError('Jenis pesan tidak dikenal')

    tpl = q('SELECT body FROM message_templates WHERE code=?', (code,), one=True)
    body = fill_template((tpl or {}).get('body') or 'Assalamualaikum {{nama_wali}}.', ctx)
    if kind == 'kuitansi' and 'belum kami terima' in body:
        body = body.replace('belum kami terima', 'telah kami terima')
    url = f'https://wa.me/{norm_phone(phone)}?text={urllib.parse.quote(body)}' if phone else ''
    oid, _ = x('''INSERT INTO wa_outbox (user_id, student_id, phone, kind, body, status,
                  sent_at, ref_table, ref_id) VALUES (?,?,?,?,?,?,?,?,?)''',
               (user['id'], sid, norm_phone(phone), kind, body, 'terkirim', now(),
                ref_table, int(ref_id)))
    audit(user, 'wa_prepare', kind, int(ref_id), f'outbox #{oid}')
    return {'id': oid, 'phone': norm_phone(phone), 'text': body, 'wa_url': url}


# ============================================================ ringkasan modul baru
def library_summary():
    return {
        'books': q('SELECT COUNT(*) n, COALESCE(SUM(copies),0) c FROM books', one=True),
        'active_loans': q("SELECT COUNT(*) n FROM book_loans WHERE return_date IS NULL", one=True)['n'],
        'overdue': q("""SELECT COUNT(*) n, COALESCE(SUM(fine),0) fine FROM v_book_loans
                        WHERE overdue=1""", one=True),
        'top_borrowers': q("""SELECT s.full_name, COUNT(*) n FROM book_loans l
                              JOIN students s ON s.id=l.student_id
                              GROUP BY l.student_id ORDER BY n DESC LIMIT 5"""),
        'by_category': q("""SELECT category, COUNT(*) n FROM books GROUP BY category
                            ORDER BY n DESC"""),
        'recent': q("""SELECT student_name, title, loan_date, due_date, status, overdue
                       FROM v_book_loans ORDER BY loan_date DESC LIMIT 8"""),
    }


def canteen_summary():
    rd = ref_date()
    month = rd[:7]
    return {
        'today': q('SELECT COALESCE(SUM(total),0) t, COUNT(*) n FROM canteen_sales WHERE date=?',
                   (rd,), one=True),
        'month': q('SELECT COALESCE(SUM(total),0) t, COUNT(*) n FROM canteen_sales '
                   'WHERE substr(date,1,7)=?', (month,), one=True),
        'by_method': q('SELECT method, SUM(total) t, COUNT(*) n FROM canteen_sales '
                       'GROUP BY method'),
        'top_products': q("""SELECT p.name, SUM(cs.qty) qty, SUM(cs.total) total
                             FROM canteen_sales cs JOIN canteen_products p ON p.id=cs.product_id
                             GROUP BY cs.product_id ORDER BY total DESC LIMIT 6"""),
        'wallet_total': q("SELECT COALESCE(SUM(balance),0) b FROM v_student_wallet", one=True)['b'],
        'low_stock': q('SELECT name, stock FROM canteen_products WHERE stock <= 30 '
                       'AND is_active=1 ORDER BY stock LIMIT 6'),
        'daily': q("""SELECT date, SUM(total) t FROM canteen_sales
                      GROUP BY date ORDER BY date DESC LIMIT 14""")[::-1],
    }


# ============================================================ konfigurasi integrasi
def cfg_all():
    """Gabungan settings + variabel lingkungan (env menang, untuk rahasia produksi)."""
    s = {r['key']: r['value'] for r in q('SELECT key, value FROM settings')}
    env = {'wa_driver': 'SIMS_WA_DRIVER', 'wa_token': 'SIMS_WA_TOKEN',
           'wa_sender': 'SIMS_WA_SENDER', 'wa_endpoint': 'SIMS_WA_ENDPOINT',
           'pg_driver': 'SIMS_PG_DRIVER', 'pg_mode': 'SIMS_PG_MODE',
           'pg_server_key': 'SIMS_PG_SERVER_KEY', 'pg_client_key': 'SIMS_PG_CLIENT_KEY'}
    for k, e in env.items():
        if os.environ.get(e):
            s[k] = os.environ[e]
    return s


def qr_svg_datauri(text, scale=4):
    """QR sebagai data URI SVG memakai pustaka vendored (segno, lisensi BSD)."""
    try:
        import segno
        q = segno.make(text, error='m')
        buf = io.BytesIO()
        q.save(buf, kind='svg', scale=scale, border=2,
               dark='#0f4d3a', light='#ffffff', xmldecl=False)
        b64 = base64.b64encode(buf.getvalue()).decode()
        return 'data:image/svg+xml;base64,' + b64
    except Exception:
        return ''


# ============================================================ asesmen massal
def _scale(v):
    t = str(v or '').strip().upper()
    alias = {'B': 'BB', 'M': 'MB', 'BS': 'BSH', 'SB': 'BSB', '4': 'BSB', '3': 'BSH',
             '2': 'MB', '1': 'BB', 'BSB': 'BSB', 'BSH': 'BSH', 'MB': 'MB', 'BB': 'BB'}
    return alias.get(t) or (t if t in ('BB', 'MB', 'BSH', 'BSB') else None)


def assess_bulk(filename, content_b64, term_id, user, dry=False):
    """Impor nilai asesmen bentuk pivot: kolom NIS + satu kolom per TP."""
    raw = base64.b64decode(content_b64 or '')
    rows = read_table(filename, raw)
    if len(rows) < 2:
        raise ValueError('Berkas harus memuat baris judul dan minimal satu baris data.')
    header = [str(h).strip() for h in rows[0]]
    codes = [r['code'] for r in q('SELECT code FROM learning_objectives ORDER BY code')]
    idx_nis, tp_cols, unknown = None, [], []
    for i, h in enumerate(header):
        if _nrm(h) in ('nis', 'nomorinduk', 'nisn'):
            idx_nis = i
        elif h.upper() in [c.upper() for c in codes]:
            tp_cols.append((i, h.upper()))
        elif h:
            unknown.append(h)
    if idx_nis is None:
        raise ValueError('Kolom NIS tidak ditemukan pada baris judul.')
    if not tp_cols:
        raise ValueError('Tidak ada kolom kode TP (mis. NABP.1) yang dikenali.')
    preview, applied, failed = [], 0, []
    for n, r in enumerate(rows[1:], start=2):
        nis = str(r[idx_nis]).strip() if idx_nis < len(r) else ''
        if not nis:
            continue
        st = q('SELECT id, full_name FROM students WHERE nis=?', (nis,), one=True)
        if not st:
            failed.append({'row': n, 'error': f'NIS {nis} tidak ditemukan'})
            continue
        vals = {}
        for i, code in tp_cols:
            s = _scale(r[i] if i < len(r) else '')
            if s:
                vals[code] = s
        if dry:
            applied += len(vals)
            preview.append({'nis': nis, 'name': st['full_name'], 'values': vals})
            continue
        for code, s in vals.items():
            x("""INSERT INTO assessments (student_id, term_id, tp_code, scale, assessed_on)
                 VALUES (?,?,?,?,?)
                 ON CONFLICT(student_id, term_id, tp_code)
                 DO UPDATE SET scale=excluded.scale, assessed_on=excluded.assessed_on""",
              (st['id'], term_id, code, s, ref_date()))
            applied += 1
    if not dry:
        audit(user, 'import', 'assessments', None,
              f'{filename}: {applied} nilai, {len(failed)} baris gagal')
    return {'nis_column': header[idx_nis], 'tp_columns': [c for _, c in tp_cols],
            'unknown': unknown, 'applied': applied, 'failed': failed,
            'students': len(rows) - 1, 'preview': preview[:20]}


# ============================================================ rapor
SCALE_LABEL = {'BB': 'Belum Berkembang', 'MB': 'Mulai Berkembang',
               'BSH': 'Berkembang Sesuai Harapan', 'BSB': 'Berkembang Sangat Baik'}
DOMAIN_LABEL = {'NABP': 'Nilai Agama dan Budi Pekerti', 'JD': 'Jati Diri',
                'DLM': 'Dasar Literasi dan Matematika'}


def rapor_data(student_id, term_id):
    st = q('SELECT * FROM v_student_full WHERE id=?', (student_id,), one=True)
    if not st:
        return None
    att = q("""SELECT SUM(CASE WHEN status='H' THEN 1 ELSE 0 END) h,
                      SUM(CASE WHEN status='S' THEN 1 ELSE 0 END) s,
                      SUM(CASE WHEN status='I' THEN 1 ELSE 0 END) i,
                      SUM(CASE WHEN status='A' THEN 1 ELSE 0 END) a, COUNT(*) n
               FROM attendance WHERE student_id=?""", (student_id,), one=True)
    ass = q("""SELECT a.tp_code, a.scale, lo.name, lo.domain
               FROM assessments a LEFT JOIN learning_objectives lo ON lo.code=a.tp_code
               WHERE a.student_id=? AND a.term_id=? ORDER BY a.tp_code""",
            (student_id, term_id))
    tah = q("""SELECT COUNT(*) n, MAX(surah) last_surah FROM tahfidz_records
               WHERE student_id=?""", (student_id,), one=True)
    rc = q('SELECT * FROM report_cards WHERE student_id=? AND term_id=?',
           (student_id, term_id), one=True)
    term = q('SELECT t.*, ay.name AS year FROM terms t '
             'JOIN academic_years ay ON ay.id=t.academic_year_id WHERE t.id=?',
             (term_id,), one=True)
    school = {r['key']: r['value'] for r in q(
        "SELECT key,value FROM settings WHERE key IN "
        "('school_name','address','phone','email','foundation')")}
    domains = {}
    for a in ass:
        domains.setdefault(a['domain'] or 'LAIN', []).append(a)
    return {'student': st, 'attendance': att, 'assessments': ass, 'domains': domains,
            'tahfidz': tah, 'report': rc, 'term': term, 'school': school,
            'scale_label': SCALE_LABEL, 'domain_label': DOMAIN_LABEL,
            'ref_date': ref_date()}


def _compose_narrative(ass, student, term_name):
    by_scale = {'BB': [], 'MB': [], 'BSH': [], 'BSB': []}
    for a in ass:
        by_scale.setdefault(a['scale'], []).append(a)
    strong = [a for a in ass if a['scale'] in ('BSB', 'BSH')][:6]
    growth = [a for a in ass if a['scale'] in ('BB', 'MB')][:4]
    first = (student['full_name'] or '').split()[0]

    def phr(items):
        return '; '.join(f"{(i['name'] or i['tp_code']).lower()}" for i in items)

    narrative = (f'Alhamdulillah, pada {term_name} {first} menunjukkan perkembangan yang baik. ')
    if strong:
        narrative += (f'Ananda telah mampu {phr(strong)}. Capaian ini konsisten muncul '
                      f'pada pengamatan harian ustadzah. ')
    if growth:
        narrative += (f'Beberapa hal yang masih perlu pendampingan adalah {phr(growth)}, '
                      f'terutama ketika kegiatan berlangsung dalam kelompok besar. ')
    if not ass:
        narrative += 'Data asesmen pada semester ini belum lengkap. '
    narrative += ('Semoga Allah memudahkan setiap langkah belajar ananda dan '
                  'memberkahi usaha Bapak/Ibu di rumah.')
    strengths = phr(strong) if strong else '—'
    areas = phr(growth) if growth else 'Tidak ada catatan khusus'
    return narrative.strip(), strengths.capitalize(), areas.capitalize()


def rapor_generate(class_id, term_id, user):
    students = q("SELECT id, full_name FROM students WHERE class_id=? AND status='aktif' "
                 "ORDER BY full_name", (class_id,))
    term = q('SELECT name FROM terms WHERE id=?', (term_id,), one=True)
    made = 0
    for st in students:
        d = rapor_data(st['id'], term_id)
        if not d:
            continue
        narrative, strengths, areas = _compose_narrative(
            d['assessments'], d['student'], (term or {}).get('name', 'semester ini'))
        att = d['attendance'] or {}
        x("""INSERT INTO report_cards
             (student_id, term_id, narrative, strengths, growth_areas,
              attendance_h, attendance_s, attendance_i, attendance_a, status)
             VALUES (?,?,?,?,?,?,?,?,?, 'draf')
             ON CONFLICT(student_id, term_id) DO UPDATE SET
               narrative=excluded.narrative, strengths=excluded.strengths,
               growth_areas=excluded.growth_areas, attendance_h=excluded.attendance_h,
               attendance_s=excluded.attendance_s, attendance_i=excluded.attendance_i,
               attendance_a=excluded.attendance_a""",
          (st['id'], term_id, narrative, strengths, areas,
           att.get('h') or 0, att.get('s') or 0, att.get('i') or 0, att.get('a') or 0))
        made += 1
    audit(user, 'generate', 'report_cards', class_id, f'{made} rapor draf')
    return {'generated': made, 'students': len(students)}


def rapor_kelas(class_id, term_id):
    codes = q('SELECT code, name, domain FROM learning_objectives ORDER BY code')
    students = q("""SELECT s.id, s.nis, s.full_name,
                      (SELECT COUNT(*) FROM assessments a WHERE a.student_id=s.id
                        AND a.term_id=?) n
                    FROM students s WHERE s.class_id=? AND s.status='aktif'
                    ORDER BY s.full_name""", (term_id, class_id))
    cells = {}
    for a in q("""SELECT a.student_id, a.tp_code, a.scale FROM assessments a
                  JOIN students s ON s.id=a.student_id
                  WHERE s.class_id=? AND a.term_id=?""", (class_id, term_id)):
        cells.setdefault(a['student_id'], {})[a['tp_code']] = a['scale']
    tally = {s: sum(1 for st in students for c in [cells.get(st['id'], {})]
                    if c.get(c['code'] if False else '') == s) for s in ('BB',)}
    summary = {'BB': 0, 'MB': 0, 'BSH': 0, 'BSB': 0}
    for st in students:
        for sc in cells.get(st['id'], {}).values():
            if sc in summary:
                summary[sc] += 1
    cls = q('SELECT name FROM classes WHERE id=?', (class_id,), one=True)
    return {'class': cls, 'codes': codes, 'students': students, 'cells': cells,
            'summary': summary, 'term_id': term_id}


# ============================================================ pembayaran via gateway
def create_charge(invoice_id, method, user):
    cfg = cfg_all()
    inv = q("""SELECT i.id, i.invoice_no, i.period, i.total, i.paid_amount,
                      s.full_name AS student_name, s.id AS sid
               FROM invoices i JOIN students s ON s.id=i.student_id WHERE i.id=?""",
            (invoice_id,), one=True)
    if not inv:
        raise ValueError('Tagihan tidak ditemukan')
    amount = inv['total'] - inv['paid_amount']
    if amount <= 0:
        raise ValueError('Tagihan ini sudah lunas')
    res = integrations.pg_charge(inv, amount, method or 'va', cfg)
    pid, _ = x("""INSERT INTO payment_requests
                  (invoice_id, student_id, amount, method, sender_name, phone, note,
                   status, token, created_at, pg_provider, pg_ref, qr_string)
                  VALUES (?,?,?,?,?,?,?, 'menunggu', ?, ?, ?,?,?)""",
               (inv['id'], inv['sid'], amount, method or 'va', 'via ' + res['provider'], '',
                f'Charge {res["provider"]}', secrets.token_hex(8), now(),
                res['provider'], res['ref'], res['qr_string']))
    audit(user, 'charge', 'payment_requests', pid,
          f'{res["provider"]} {method} {amount}')
    res.update({'request_id': pid, 'amount': amount,
                'qr_svg': qr_svg_datauri(res['qr_string']) if res.get('qr_string') else ''})
    return res


def pg_callback(headers, raw):
    cfg = cfg_all()
    driver = (cfg.get('pg_driver') or 'manual').lower()
    ok, data = integrations.pg_verify_callback(headers, raw, cfg)
    if not ok:
        return False, 'Tanda tangan webhook tidak valid', 401
    order_id = integrations.pg_order_id(data, driver)
    if not order_id:
        return False, 'order_id kosong', 400
    if not integrations.pg_paid(data, driver):
        return True, f'status diabaikan: {data.get("transaction_status") or data.get("status")}', 200
    inv_no = order_id.rsplit('-', 1)[0]
    pr = q("""SELECT pr.* FROM payment_requests pr
              JOIN invoices i ON i.id=pr.invoice_id
              WHERE i.invoice_no=? AND pr.status='menunggu'
              ORDER BY pr.id DESC LIMIT 1""", (inv_no,), one=True)
    if not pr:
        return True, 'tidak ada permintaan menunggu untuk tagihan ini', 200
    sid = pr['student_id'] or (q('SELECT student_id FROM invoices WHERE id=?',
                                 (pr['invoice_id'],), one=True) or {}).get('student_id')
    if not sid:
        return True, 'permintaan tanpa murid, dilewati', 200
    pay = create_row('payments', {
        'invoice_id': pr['invoice_id'], 'student_id': sid,
        'date': ref_date(), 'amount': pr['amount'], 'method': 'transfer',
        'reference': order_id, 'note': f'Pembayaran daring {driver}'},
        {'id': 1, 'username': 'gateway', 'role': 'super_admin'})
    x("""UPDATE payment_requests SET status='diverifikasi', verified_at=?, payment_id=?,
         paid_at=? WHERE id=?""", (now(), pay['id'], now(), pr['id']))
    return True, f'terverifikasi otomatis, kuitansi {pay["receipt_no"]}', 200


# ============================================================ HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = 'SIMS-AlMultazam/1.0'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        pass  # jangan banjir log

    # ---------- util
    def _send(self, code, body, ctype='application/json; charset=utf-8', extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False, default=str)
        data = body.encode('utf-8') if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(data)
        except BrokenPipeError:
            pass

    def _json(self, code, obj):
        self._send(code, obj)

    def _err(self, code, msg, extra=None):
        out = {'error': msg}
        if extra:
            out.update(extra)
        self._json(code, out)

    def _body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if not n:
            return {}
        raw = self.rfile.read(n)
        try:
            return json.loads(raw.decode('utf-8'))
        except Exception:
            return {}

    def _auth(self):
        h = self.headers.get('Authorization') or ''
        tok = h[7:].strip() if h.lower().startswith('bearer ') else None
        if not tok:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            tok = (qs.get('t') or [None])[0]        # untuk tautan unduhan
        return session_user(tok)

    def _ctx(self):
        u = self._auth()
        if not u:
            self._err(401, 'Sesi tidak valid atau kedaluwarsa. Silakan masuk kembali.')
            return None
        self.user = u
        return u

    # ---------- routing
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        params = {k: v[0] for k, v in urllib.parse.parse_qs(
            urllib.parse.urlparse(self.path).query).items()}
        try:
            if path.startswith('/api/'):
                return self.api_get(path[5:], params)
            return self.serve_static(path)
        except Exception as e:
            return self._err(500, f'Kesalahan server: {e}')

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        body = self._body()
        try:
            if path == '/api/auth/login':
                ip = self.client_address[0]
                uname = (body.get('username') or '').strip()
                if throttled(ip, uname):
                    return self._err(429, f'Terlalu banyak percobaan gagal untuk akun ini. '
                                          f'Coba lagi dalam {LOCK_MINUTES} menit.')
                res = login(uname, body.get('password') or '',
                            ip, self.headers.get('User-Agent') or '', body.get('code'))
                if res and res[0] == '2fa':
                    return self._json(428, {'need_2fa': True,
                        'error': 'Akun ini memakai verifikasi dua langkah. Masukkan kode 6 digit '
                                 'dari aplikasi autentikator.'})
                if res and res[0] == '2fa_bad':
                    note_failure(ip, uname)
                    return self._json(428, {'need_2fa': True,
                        'error': 'Kode verifikasi salah atau kedaluwarsa.'})
                if not res:
                    note_failure(ip, uname)
                    sisa = MAX_ATTEMPTS - _count(f'u:{ip}|{uname.lower()}', LOCK_MINUTES)
                    return self._err(401, 'Nama pengguna atau kata sandi salah.'
                                     + (f' Sisa percobaan: {sisa}.' if sisa > 0 else ''))
                clear_failures(ip, uname)
                tok, u = res
                return self._json(200, {'token': tok,
                    'must_change_pw': bool(u.get('must_change_pw')),
                    'user': {k: u[k] for k in ('id', 'username', 'full_name', 'role')}})
            if path.startswith('/api/'):
                return self.api_post(path[5:], body)
            return self._err(404, 'Tidak ditemukan')
        except ValueError as e:
            return self._err(400, str(e))
        except Exception as e:
            return self._err(500, f'Kesalahan server: {e}')

    def do_PUT(self):
        try:
            u = self._ctx()
            if not u:
                return
            path = urllib.parse.urlparse(self.path).path
            return self.api_put(path[5:], self._body())
        except ValueError as e:
            return self._err(400, str(e))
        except Exception as e:
            return self._err(500, f'Kesalahan server: {e}')

    def do_DELETE(self):
        try:
            u = self._ctx()
            if not u:
                return
            path = urllib.parse.urlparse(self.path).path
            return self.api_delete(path[5:])
        except Exception as e:
            return self._err(500, f'Kesalahan server: {e}')

    # ---------- static
    def serve_static(self, path):
        if path == '/':
            path = '/index.html'
        if path.startswith('/bayar'):
            path = '/bayar.html'
        if path.startswith('/kiosk'):
            path = '/kiosk.html'
        if path.startswith('/ustadzah'):
            path = '/ustadzah.html'
        if path.startswith('/rencana'):
            path = '/rencana.html'
        if path.startswith('/uploads/'):
            name = os.path.basename(path)
            full = os.path.join(UPLOADS, name)
            if not os.path.isfile(full):
                return self._err(404, 'Berkas tidak ditemukan')
            ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
            with open(full, 'rb') as f:
                data = f.read()
            return self._send(200, data, ctype, extra={'X-Robots-Tag': 'noindex'})
        safe = os.path.normpath(path).lstrip('/')
        if safe.startswith('..'):
            return self._err(403, 'Akses ditolak')
        full = os.path.join(STATIC, safe)
        if not os.path.isfile(full):
            full = os.path.join(STATIC, 'index.html')   # SPA fallback
            if not os.path.isfile(full):
                return self._err(404, 'Berkas tidak ditemukan')
        ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype in ('application/javascript', 'application/json'):
            ctype += '; charset=utf-8'
        with open(full, 'rb') as f:
            data = f.read()
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        try:
            self.wfile.write(data)
        except BrokenPipeError:
            pass

    # ---------- endpoint publik (tanpa login)
    def public_get(self, kind, params):
        if kind == 'situs':
            return self._json(200, situs_publik())
        if kind == 'ustadzah':
            return self._json(200, situs_ustadzah())
        if kind == 'rencana':
            return self._json(200, situs_rencana())
        if kind == 'invoice':
            data = public_invoice(params.get('inv') or '', params.get('k') or '')
            if not data:
                return self._err(404, 'Tagihan tidak ditemukan atau tautan tidak berlaku.')
            return self._json(200, data)
        return self._err(404, 'Endpoint tidak ditemukan')

    def public_post(self, kind, body):
        if kind == 'kiosk/kode':
            status, isi = tukar_kode_kiosk(body.get('kode'), self.client_address[0])
            return self._json(status, isi)
        if kind == 'kiosk/anak':
            status, isi = kiosk_cari_anak(body.get('nis'), body.get('tgl_lahir'),
                                          self.client_address[0])
            return self._json(status, isi)
        if kind == 'pg/callback':
            raw = json.dumps(body).encode()
            ok, msg, code = pg_callback(self.headers, raw)
            return self._json(code, {'ok': ok, 'message': msg})
        if kind == 'pay-request':
            inv_no = body.get('inv') or ''
            data = public_invoice(inv_no, body.get('k') or '')
            if not data:
                return self._err(404, 'Tagihan tidak ditemukan atau tautan tidak berlaku.')
            try:
                amount = int(float(body.get('amount') or data['outstanding']))
            except ValueError:
                return self._err(400, 'Nominal tidak valid.')
            if amount <= 0:
                return self._err(400, 'Nominal harus lebih dari nol.')
            proof = ''
            if body.get('proof'):
                try:
                    proof = save_proof(body['proof'])
                except ValueError as e:
                    return self._err(400, str(e))
            inv = q('SELECT id, student_id FROM invoices WHERE invoice_no=?', (inv_no,), one=True)
            pid, _ = x('''INSERT INTO payment_requests
                          (invoice_id, student_id, amount, method, sender_name, phone, note,
                           proof, status, token, created_at)
                          VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                       (inv['id'], inv['student_id'], amount,
                        (body.get('method') or 'transfer')[:12],
                        (body.get('sender_name') or '')[:80],
                        (body.get('phone') or '')[:24],
                        (body.get('note') or '')[:300], proof, 'menunggu',
                        secrets.token_hex(8), now()))
            return self._json(200, {'ok': True, 'id': pid,
                                    'message': 'Konfirmasi diterima. Bendahara akan memverifikasi '
                                               'dalam 1x24 jam kerja.'})
        return self._err(404, 'Endpoint tidak ditemukan')

    def verify_payment(self, req_id, u, reject=False):
        if u['role'] not in ('super_admin', 'bendahara', 'kepala_sekolah'):
            return self._err(403, 'Hanya bendahara yang dapat memverifikasi pembayaran')
        pr = q('SELECT * FROM payment_requests WHERE id=?', (req_id,), one=True)
        if not pr:
            return self._err(404, 'Permintaan tidak ditemukan')
        if pr['status'] != 'menunggu':
            return self._err(400, 'Permintaan ini sudah diproses.')
        if reject:
            x('UPDATE payment_requests SET status=?, verified_by=?, verified_at=? WHERE id=?',
              ('ditolak', u['id'], now(), req_id))
            audit(u, 'reject_payment', 'payment_requests', req_id)
            return self._json(200, {'ok': True, 'status': 'ditolak'})
        pay = create_row('payments', {
            'invoice_id': pr['invoice_id'], 'student_id': pr['student_id'],
            'date': ref_date(), 'amount': pr['amount'],
            'method': 'transfer' if pr['method'] in ('transfer', 'va') else 'qris',
            'reference': f'ONLINE-{pr["id"]}',
            'note': f'Verifikasi konfirmasi bayar daring #{pr["id"]}'
        }, u)
        x('''UPDATE payment_requests SET status=?, verified_by=?, verified_at=?, payment_id=?
             WHERE id=?''', ('diverifikasi', u['id'], now(), pay['id'], req_id))
        audit(u, 'verify_payment', 'payment_requests', req_id, f'payment #{pay["id"]}')
        return self._json(200, {'ok': True, 'status': 'diverifikasi', 'payment': pay})

    # ---------- API GET
    def api_get(self, sub, params):
        if sub.startswith('public/'):
            return self.public_get(sub[7:], params)
        if sub == 'health':
            return self._json(200, {'ok': True, 'version': VERSI_SIMS, 'time': now(),
                                    'db': dbdriver.info()})
        u = self._ctx()
        if not u:
            return
        if sub == 'me':
            return self._json(200, meta_payload(u))
        if sub == 'dashboard':
            if u['role'] == 'orang_tua':
                return self._err(403, 'Akun wali murid tidak memiliki akses ke dashboard internal')
            return self._json(200, dashboard(u))
        if sub == 'portal':
            if u['role'] != 'orang_tua' and u['role'] not in (
                    'super_admin', 'kepala_sekolah', 'akademik', 'bendahara'):
                return self._err(403, 'Halaman ini untuk wali murid')
            sid = params.get('student_id') if u['role'] != 'orang_tua' else None
            return self._json(200, parent_overview(u, sid))
        if sub == 'settings':
            return self._json(200, {r['key']: r['value'] for r in
                                    q('SELECT key, value FROM settings ORDER BY key')})
        if sub == 'system':
            if u['role'] not in ('super_admin', 'kepala_sekolah'):
                return self._err(403, 'Hanya administrator atau kepala sekolah')
            return self._json(200, system_stats())
        if sub == 'integrations':
            if u['role'] not in ('super_admin', 'kepala_sekolah'):
                return self._err(403, 'Hanya administrator')
            cfg = cfg_all()

            def mask(v):
                return ('••••' + str(v)[-4:]) if v else ''
            wa_ok, wa_why = integrations.wa_ready(cfg)
            pg_ok, pg_why = integrations.pg_ready(cfg)
            return self._json(200, {
                'wa': {'driver': cfg.get('wa_driver') or 'manual',
                       'token': mask(cfg.get('wa_token')),
                       'sender': cfg.get('wa_sender') or '',
                       'endpoint': cfg.get('wa_endpoint') or '',
                       'ready': wa_ok, 'note': wa_why,
                       'drivers': integrations.WA_DRIVERS},
                'pg': {'driver': cfg.get('pg_driver') or 'manual',
                       'mode': cfg.get('pg_mode') or 'sandbox',
                       'server_key': mask(cfg.get('pg_server_key')),
                       'qris': cfg.get('pg_qris_enabled') or '1',
                       'ready': pg_ok, 'note': pg_why,
                       'drivers': integrations.PG_DRIVERS},
                'scheduler': {'enabled': cfg.get('scheduler_enabled') or '0',
                              'interval': cfg.get('job_interval_minutes') or '5'},
            })
        if sub == 'jobs':
            if u['role'] not in ('super_admin', 'kepala_sekolah'):
                return self._err(403, 'Hanya administrator')
            return self._json(200, {
                'tasks': [{'name': n, 'every_minutes': e, 'last': jobs.LAST.get(n)}
                          for n, _, e in jobs.TASKS],
                'runs': q('SELECT * FROM job_runs ORDER BY id DESC LIMIT 40')})
        if sub == 'wa/queue':
            if not can_view(u, 'wa_outbox'):
                return self._err(403, 'Tidak tersedia untuk akun ini')
            cfg = cfg_all()
            ok, why = integrations.wa_ready(cfg)
            return self._json(200, {
                'driver': cfg.get('wa_driver') or 'manual', 'ready': ok, 'note': why,
                'pending': q('SELECT id, created_at, phone, kind, body, attempts, last_error '
                             "FROM wa_outbox WHERE status='siap' ORDER BY id LIMIT 100"),
                'failed': q('SELECT id, created_at, phone, kind, attempts, last_error '
                            "FROM wa_outbox WHERE status='gagal' ORDER BY id DESC LIMIT 50"),
                'counts': q('SELECT status, COUNT(*) n FROM wa_outbox GROUP BY status')})
        if sub == 'reports/rapor':
            d = rapor_data(params.get('student_id'), int(params.get('term_id') or 1))
            if not d:
                return self._err(404, 'Murid tidak ditemukan')
            return self._json(200, d)
        if sub == 'reports/rapor-kelas':
            return self._json(200, rapor_kelas(int(params.get('class_id') or 0),
                                               int(params.get('term_id') or 1)))
        if sub == 'paylink':
            if not can_view(u, 'invoices'):
                return self._err(403, 'Tidak tersedia untuk akun ini')
            inv = q('SELECT invoice_no FROM invoices WHERE id=?',
                    (params.get('invoice_id'),), one=True)
            if not inv:
                return self._err(404, 'Tagihan tidak ditemukan')
            host = self.headers.get('Host') or 'localhost:8090'
            proto = self.headers.get('X-Forwarded-Proto') or 'http'
            url = (f'{proto}://{host}/bayar?inv={urllib.parse.quote(inv["invoice_no"])}'
                   f'&k={pay_token(inv["invoice_no"])}')
            return self._json(200, {'url': url})
        if sub == 'library/summary':
            return self._json(200, library_summary())
        if sub == 'canteen/summary':
            return self._json(200, canteen_summary())
        if sub == 'import/template':
            rk = params.get('resource') or ''
            if rk not in RES or not can_write(u, rk):
                return self._err(403, 'Tidak tersedia untuk akun ini')
            data = import_template(rk)
            name = f'templat-{rk}.xlsx'
            return self._send(200, data,
                              'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                              extra={'Content-Disposition': f'attachment; filename="{name}"'})
        if sub == 'export':
            rk = params.get('resource') or ''
            if rk not in RES:
                return self._err(400, 'Resource tidak dikenal')
            if not can_view(u, rk):
                return self._err(403, 'Anda tidak berhak mengekspor data ini')
            name, body = export_csv(rk, params, u)
            audit(u, 'export', rk, None, name)
            return self._send(200, body, 'text/csv; charset=utf-8',
                              extra={'Content-Disposition': f'attachment; filename="{name}"'})
        if sub == 'backup':
            if u['role'] != 'super_admin':
                return self._err(403, 'Hanya administrator sistem')
            with open(DB, 'rb') as f:
                data = f.read()
            audit(u, 'backup', 'database', None, f'{len(data)} bita')
            name = f'sims-backup-{dt.datetime.now():%Y%m%d-%H%M}.db'
            return self._send(200, data, 'application/octet-stream',
                              extra={'Content-Disposition': f'attachment; filename="{name}"'})
        if sub == 'audit':
            if u['role'] != 'super_admin':
                return self._err(403, 'Hanya administrator sistem')
            return self._json(200, q('SELECT * FROM audit_log ORDER BY id DESC LIMIT 100'))
        if sub == 'announcements/sebaran':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik', 'bendahara'):
                return self._err(403, 'Hanya pengelola komunikasi yang melihat sebaran pengumuman')
            return self._json(200, pengumuman_sebaran())
        if sub == 'situs/pengaturan':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik', 'bendahara'):
                return self._err(403, 'Hanya pengelola website yang melihat pengaturan ini')
            return self._json(200, situs_pengaturan())
        if sub == 'dokumen/sosialisasi':
            if not can_view(u, 'documents'):
                return self._err(403, 'Anda tidak berhak melihat dokumen')
            return self._json(200, sosialisasi_dokumen())
        if sub == 'dokumen/tinjauan':
            if not can_view(u, 'documents'):
                return self._err(403, 'Anda tidak berhak melihat dokumen')
            return self._json(200, riwayat_tinjau())
        if sub == 'dokumen/pengingat':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik', 'bendahara'):
                return self._err(403, 'Hanya pengelola dokumen yang melihat pengingat')
            return self._json(200, pengingat_dokumen(kirim=False))
        if sub.startswith('dokumen/') or sub == 'dokumen':
            if not can_view(u, 'documents'):
                return self._err(403, 'Anda tidak berhak melihat dokumen')
            kode = urllib.parse.unquote(sub[8:]).strip().upper() if sub != 'dokumen' else ''
            if kode.endswith('/TINJAU'):
                hasil = riwayat_tinjau(kode[:-7].strip())
                if hasil is None:
                    return self._err(404, 'Dokumen tidak ditemukan')
                return self._json(200, hasil)
            if kode == 'KESEHATAN':
                acuan = ref_date()
                peran_valid = {'super_admin', 'kepala_sekolah', 'bendahara', 'akademik', 'ustadzah',
                               'hrd', 'inventaris', 'orang_tua'}
                sema = q('SELECT id, code, title, audience, owner_role, review_on, status FROM documents'
                         ' ORDER BY code')
                tanpa_bagian = q('SELECT d.code, d.title FROM documents d WHERE NOT EXISTS '
                                 '(SELECT 1 FROM document_sections s WHERE s.document_id = d.id)'
                                 ' ORDER BY d.code')
                lewat = [d for d in sema if (d['review_on'] or '') and d['review_on'] < acuan]
                tanpa_pembaca = q('SELECT d.code, d.title FROM documents d WHERE NOT EXISTS '
                                  '(SELECT 1 FROM document_reads r WHERE r.document_id = d.id)'
                                  ' ORDER BY d.code')
                pemilik_luar = [d for d in sema if (d['owner_role'] or '') and d['owner_role'] not in
                                [x.strip() for x in (d['audience'] or '').split(',')]]
                peran_aneh = [{'code': d['code'],
                               'peran': [x.strip() for x in (d['audience'] or '').split(',')
                                         if x.strip() and x.strip() not in peran_valid]}
                              for d in sema
                              if any(x.strip() and x.strip() not in peran_valid
                                     for x in (d['audience'] or '').split(','))]
                kategori = q('SELECT category, COUNT(*) AS n FROM documents GROUP BY category'
                             ' ORDER BY category')
                return self._json(200, {
                    'acuan': acuan,
                    'jumlah': {'dokumen': len(sema),
                               'bagian': q('SELECT COUNT(*) AS n FROM document_sections',
                                           one=True)['n'],
                               'pembaca': q('SELECT COUNT(*) AS n FROM document_reads', one=True)['n']},
                    'kategori': kategori,
                    'tanpa_bagian': tanpa_bagian,
                    'lewat_tinjau': [{'code': d['code'], 'title': d['title'],
                                      'review_on': d['review_on']} for d in lewat],
                    'tanpa_pembaca': tanpa_pembaca,
                    'pemilik_luar_audiens': [{'code': d['code'], 'pemilik': d['owner_role'],
                                              'audiens': d['audience']} for d in pemilik_luar],
                    'peran_tak_dikenal': peran_aneh,
                    'temuan': (len(tanpa_bagian) + len(lewat) + len(tanpa_pembaca)
                               + len(pemilik_luar) + len(peran_aneh))})

            def dok_paket(code):
                d = q('SELECT * FROM documents WHERE code = ?', (code,), one=True)
                if not d:
                    return None
                bagian = q('SELECT seq, title, detail, ref FROM document_sections '
                           'WHERE document_id = ? ORDER BY seq', (d['id'],))
                dibaca = q("""SELECT r.read_at, r.note, u.full_name, u.role
                                FROM document_reads r JOIN users u ON u.id = r.user_id
                               WHERE r.document_id = ? ORDER BY r.read_at DESC""", (d['id'],))
                aud = [a.strip() for a in (d['audience'] or '').split(',') if a.strip()]
                target = q('SELECT id, full_name, role FROM users WHERE is_active = 1 ORDER BY role, full_name')
                sudah = {x['full_name'] for x in dibaca}
                belum = [{'full_name': t['full_name'], 'role': t['role']}
                         for t in target if t['role'] in aud and t['full_name'] not in sudah]
                terkait = q('SELECT code, title, status FROM documents '
                            'WHERE category = ? AND code <> ? ORDER BY code',
                            (d['category'], d['code']))
                tinjauan = q('SELECT reviewed_at, reviewer_name, version_from, version_to,'
                             ' next_review_on, note FROM document_reviews'
                             ' WHERE document_id = ? ORDER BY reviewed_at DESC, id DESC LIMIT 10',
                             (d['id'],))
                return {'dokumen': d, 'bagian': bagian, 'dibaca': dibaca,
                        'audiens': aud, 'belum_baca': belum, 'terkait': terkait,
                        'tinjauan': tinjauan,
                        'ringkas': {'bagian': len(bagian), 'dibaca': len(dibaca),
                                    'target': len([t for t in target if t['role'] in aud]),
                                    'terkait': len(terkait), 'tinjauan': len(tinjauan)}}

            if kode:
                paket = dok_paket(kode)
                if not paket:
                    return self._err(404, 'Dokumen tidak ditemukan')
                return self._json(200, paket)
            daftar = [r for r in q('SELECT code FROM documents ORDER BY code')]
            return self._json(200, {'dokumen': [dok_paket(r['code']) for r in daftar]})

        if sub.startswith('r/'):
            part = sub[2:].split('/')
            rk = part[0]
            if not can_view(u, rk):
                return self._err(403, 'Anda tidak berhak melihat data ini')
            if len(part) == 2:
                row = q(f"SELECT * FROM ({RES[rk]['sql']}) WHERE id=?", (part[1],), one=True)
                return self._json(200, row or {})
            return self._json(200, build_list(rk, params, u))
        if sub.startswith('finance/'):
            if sub == 'finance/biaya':
                if u['role'] not in ('super_admin', 'kepala_sekolah', 'bendahara'):
                    return self._err(403, 'Hanya bagian keuangan yang melihat acuan biaya')
                return self._json(200, biaya_banding())
            kind = sub[8:]
            if kind == 'pl':
                return self._json(200, report_pl(params.get('from', '2027-01-01'),
                                                 params.get('to', '2027-12-31')))
            if kind == 'trial-balance':
                return self._json(200, trial_balance())
            if kind == 'aging':
                return self._json(200, aging_report())
            if kind == 'journals':
                return self._json(200, q("""SELECT j.*, (SELECT COUNT(*) FROM journal_lines
                    WHERE journal_id=j.id) lines FROM journals j ORDER BY j.date DESC, j.id DESC LIMIT 200"""))
            if kind == 'journal':
                jid = params.get('id')
                return self._json(200, {
                    'header': q('SELECT * FROM journals WHERE id=?', (jid,), one=True),
                    'lines': q("""SELECT jl.*, a.code, a.name FROM journal_lines jl
                                  JOIN accounts a ON a.id=jl.account_id
                                  WHERE journal_id=? ORDER BY jl.id""", (jid,))})
        if sub.startswith('hr/'):
            kind = sub[3:]
            if kind == 'payroll':
                return self._json(200, payroll_summary(params.get('period', '2027-09')))
            if kind == 'periods':
                return self._json(200, [r['period'] for r in q(
                    'SELECT DISTINCT period FROM payrolls ORDER BY period DESC')])
        if sub.startswith('crm/'):
            if sub[4:] == 'funnel':
                return self._json(200, q("""SELECT stage, COUNT(*) n FROM leads GROUP BY stage"""))
        if sub.startswith('inventory/'):
            if sub[10:] == 'low-stock':
                return self._json(200, q("""SELECT sku,name,current_stock,min_stock,unit,location
                    FROM items WHERE current_stock <= min_stock ORDER BY current_stock"""))
        if sub == 'laporan/daftar':
            import reports
            return self._json(200, {'acuan': ref_date(),
                                    'modul': ['Akademik', 'Keuangan', 'SDM',
                                              'Operasional', 'Dokumen'],
                                    'laporan': reports.katalog(u)})
        if sub.startswith('laporan/'):
            import reports
            status, payload = reports.ambil(sub[8:], u)
            return self._json(status, payload)
        if sub.startswith('reports/'):
            kind = sub[8:]
            if kind == 'attendance':
                return self._json(200, attendance_report(params.get('from', '2027-07-01'),
                                                         params.get('to', '2027-12-31')))
            if kind == 'student':
                sid = params.get('id')
                return self._json(200, {
                    'student': q('SELECT * FROM v_student_full WHERE id=?', (sid,), one=True),
                    'attendance': q("""SELECT status, COUNT(*) n FROM attendance
                                       WHERE student_id=? GROUP BY status""", (sid,)),
                    'assessments': q("""SELECT tp_code, scale, assessed_on FROM assessments
                                        WHERE student_id=? ORDER BY tp_code""", (sid,)),
                    'tahfidz': q("""SELECT * FROM tahfidz_records WHERE student_id=?
                                    ORDER BY date DESC LIMIT 20""", (sid,)),
                    'invoices': q("""SELECT * FROM v_receivable WHERE nis=(SELECT nis FROM students
                                     WHERE id=?)""", (sid,)),
                })
        return self._err(404, 'Endpoint tidak ditemukan')

    # ---------- API POST
    def api_post(self, sub, body):
        if sub.startswith('public/'):
            return self.public_post(sub[7:], body)
        if sub == 'portal/kode':
            u = self._auth()
            status, isi = buat_kode_kiosk(u)
            return self._json(status, isi)
        if sub.startswith('announcements/') and sub.endswith('/siarkan'):
            u = self._auth()
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik'):
                return self._err(403, 'Hanya kepala sekolah/akademik yang menyebarkan pengumuman')
            try:
                aid = int(sub[len('announcements/'):-len('/siarkan')].strip('/'))
            except ValueError:
                return self._err(400, 'ID pengumuman tidak valid')
            status, isi = sebar_pengumuman(aid, u)
            return self._json(status, isi)
        if sub == 'auth/logout':
            u = self._auth()
            h = self.headers.get('Authorization') or ''
            x('DELETE FROM sessions WHERE token=?', (h[7:].strip(),))
            return self._json(200, {'ok': True})
        u = self._ctx()
        if not u:
            return
        if sub == 'dokumen/sosialisasi/permintaan':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik'):
                return self._err(403, 'Hanya kepala sekolah/akademik yang mengirim permintaan baca')
            hasil = permintaan_baca(kirim=True, user=u)
            return self._json(200, {k: hasil[k] for k in ('acuan', 'pengguna', 'disiapkan', 'dilewati')})
        if sub.upper().startswith('DOKUMEN/') and sub.upper().endswith('/BACA'):
            if not can_view(u, 'documents'):
                return self._err(403, 'Anda tidak berhak mencatat bukti baca')
            kode = urllib.parse.unquote(sub[8:])[:-5].strip().upper()
            status, isi = catat_baca(kode, body, u)
            return self._json(status, isi)
        if sub.upper().startswith('DOKUMEN/') and sub.upper().endswith('/TINJAU'):
            if not can_view(u, 'documents'):
                return self._err(403, 'Anda tidak berhak mengubah dokumen')
            kode = urllib.parse.unquote(sub[8:])[:-7].strip().upper()
            status, isi = tindak_lanjut_tinjau(kode, body, u)
            return self._json(status, isi)
        if sub == 'dokumen/pengingat':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'akademik'):
                return self._err(403, 'Hanya kepala sekolah/akademik yang menyiapkan pengingat')
            hasil = pengingat_dokumen(kirim=True, user=u)
            return self._json(200, {k: hasil[k] for k in
                                    ('acuan', 'ambang_hari', 'jumlah', 'disiapkan', 'dilewati')})
        if sub == 'finance/biaya/selaraskan':
            if u['role'] not in ('super_admin', 'kepala_sekolah', 'bendahara'):
                return self._err(403, 'Hanya bagian keuangan yang boleh menyelaraskan tarif')
            banding = biaya_banding()
            diubah = 0
            for h in banding['program']:
                for k, v in h['selisih'].items():
                    x(f'UPDATE programs SET {k} = ? WHERE code = ?', (v['acuan'], h['code']))
                    diubah += 1
            audit(u, 'selaraskan_biaya', 'programs', None,
                  f'{diubah} angka diselaraskan dengan acuan P3')
            return self._json(200, {'diubah': diubah, 'banding': biaya_banding()})
        if sub.startswith('r/'):
            part = sub[2:].split('/')
            rk = part[0]
            if len(part) == 1:
                if not can_write(u, rk):
                    return self._err(403, 'Anda tidak berhak menambah data ini')
                if rk == 'programs':
                    salah = biaya_periksa(body or {}, (body or {}).get('code'))
                    if salah:
                        return self._json(422, {'error': salah, 'acuan': 'P3',
                                                'selisih': biaya_banding()['program']})
                    if (body or {}).get('_konfirmasi_biaya'):
                        body.pop('_konfirmasi_biaya', None)
                        audit(u, 'konfirmasi_biaya', rk, None,
                              ((body or {}).get('_alasan') or 'tanpa alasan')[:300])
                        body.pop('_alasan', None)
                row = create_row(rk, body, u)
                return self._json(201, row)
            # aksi khusus
            action = part[1]
            if rk == 'leads' and len(part) == 3 and part[2] == 'convert':
                return self._json(200, convert_lead(int(action), u))
            if rk == 'invoices' and len(part) == 3 and part[2] == 'charge':
                if not can_write(u, 'invoices'):
                    return self._err(403, 'Anda tidak berhak membuat tagihan pembayaran')
                try:
                    return self._json(200, create_charge(int(action), body.get('method'), u))
                except (integrations.IntegrationError, ValueError) as e:
                    return self._err(400, str(e))
            if rk == 'wa_outbox' and len(part) == 3 and part[2] == 'retry':
                if not can_view(u, 'wa_outbox'):
                    return self._err(403, 'Tidak tersedia untuk akun ini')
                x("UPDATE wa_outbox SET status='siap', attempts=0, last_error=NULL "
                  'WHERE id=?', (int(action),))
                return self._json(200, {'ok': True})
            if rk == 'payment_requests' and len(part) == 3 and part[2] in ('verify', 'reject'):
                return self.verify_payment(int(action), u, part[2] == 'reject')
            if rk == 'users' and len(part) == 3 and part[2] == 'reset-password':
                if u['role'] != 'super_admin':
                    return self._err(403, 'Hanya administrator sistem')
                temp = body.get('password') or 'Almultazam2027!'
                h, sl = make_pw(temp)
                x('UPDATE users SET password_hash=?, salt=?, must_change_pw=1 WHERE id=?',
                  (h, sl, int(action)))
                x('DELETE FROM sessions WHERE user_id=?', (int(action),))
                audit(u, 'reset_password', 'users', int(action))
                return self._json(200, {'ok': True, 'password': temp})
        if sub == 'auth/change-password':
            old = body.get('old_password') or ''
            new = body.get('new_password') or ''
            if len(new) < 8:
                return self._err(400, 'Kata sandi baru minimal 8 karakter.')
            if not verify_pw(old, u['salt'], u['password_hash']):
                return self._err(400, 'Kata sandi lama tidak sesuai.')
            h, sl = make_pw(new)
            x('UPDATE users SET password_hash=?, salt=?, must_change_pw=0 WHERE id=?', (h, sl, u['id']))
            x('DELETE FROM sessions WHERE user_id=? AND token<>?',
              (u['id'], (self.headers.get('Authorization') or '')[7:].strip()))
            audit(u, 'change_password', 'users', u['id'])
            return self._json(200, {'ok': True, 'message': 'Kata sandi diperbarui.'})
        if sub == 'admin/cleanup-sessions':
            if u['role'] != 'super_admin':
                return self._err(403, 'Hanya administrator sistem')
            _, n = x('DELETE FROM sessions WHERE expires_at < ?', (now(),))
            return self._json(200, {'ok': True, 'deleted': n})
        if sub == 'jobs/run':
            if u['role'] not in ('super_admin', 'kepala_sekolah'):
                return self._err(403, 'Hanya administrator')
            name = body.get('name') or ''
            if name and name not in [t[0] for t in jobs.TASKS]:
                return self._err(400, 'Nama tugas tidak dikenal')
            try:
                if name:
                    return self._json(200, {'ok': True, 'task': name,
                                            'detail': jobs.run_task(name)})
                return self._json(200, {'ok': True, 'results': jobs.run_all_due(0, force=True)})
            except Exception as e:
                return self._err(500, f'Tugas gagal: {e}')
        if sub == 'wa/dispatch':
            if not can_view(u, 'wa_outbox'):
                return self._err(403, 'Tidak tersedia untuk akun ini')
            try:
                return self._json(200, {'ok': True, 'detail': jobs.run_task('wa_dispatch')})
            except Exception as e:
                return self._err(500, f'Gagal mengirim: {e}')
        if sub == 'reports/rapor/generate':
            try:
                return self._json(200, rapor_generate(int(body.get('class_id') or 0),
                                                      int(body.get('term_id') or 1), u))
            except ValueError as e:
                return self._err(400, str(e))
        if sub == 'reports/assess-bulk/preview':
            try:
                d = assess_bulk(body.get('filename'), body.get('content') or '',
                                int(body.get('term_id') or 1), u, dry=True)
            except ValueError as e:
                return self._err(400, str(e))
            return self._json(200, d)
        if sub == 'reports/assess-bulk/run':
            try:
                d = assess_bulk(body.get('filename'), body.get('content') or '',
                                int(body.get('term_id') or 1), u)
            except ValueError as e:
                return self._err(400, str(e))
            return self._json(200, d)
        if sub == 'import/preview':
            rk = body.get('resource') or ''
            if rk not in RES or not can_write(u, rk):
                return self._err(403, 'Anda tidak berhak mengimpor data ini')
            return self._json(200, import_preview(rk, body.get('filename'),
                                                  body.get('content') or ''))
        if sub == 'import/run':
            rk = body.get('resource') or ''
            try:
                out = import_run(rk, body.get('filename'), body.get('content') or '', u)
            except PermissionError as e:
                return self._err(403, str(e))
            return self._json(200, out)
        if sub == 'wa/prepare':
            try:
                return self._json(200, prepare_wa(u, body.get('kind'), body.get('ref_id')))
            except ValueError as e:
                return self._err(400, str(e))
        if sub == 'auth/2fa/setup':
            sec = new_totp_secret()
            x('UPDATE users SET totp_secret=?, totp_enabled=0 WHERE id=?', (sec, u['id']))
            uri = totp_uri(u, sec)
            return self._json(200, {'secret': sec, 'uri': uri,
                                    'qr': qr_svg_datauri(uri),
                                    'issuer': 'Al-Multazam SIMS'})
        if sub == 'auth/2fa/enable':
            row = q('SELECT totp_secret FROM users WHERE id=?', (u['id'],), one=True)
            if not row or not row['totp_secret']:
                return self._err(400, 'Mulai pengaturan 2FA terlebih dahulu.')
            if not totp_verify(row['totp_secret'], body.get('code')):
                return self._err(400, 'Kode tidak cocok. Pastikan jam perangkat tepat.')
            codes, hashed = make_recovery()
            x('UPDATE users SET totp_enabled=1, recovery_codes=? WHERE id=?', (hashed, u['id']))
            audit(u, 'enable_2fa', 'users', u['id'])
            return self._json(200, {'ok': True, 'recovery_codes': codes})
        if sub == 'auth/2fa/disable':
            if not verify_pw(body.get('password') or '', u['salt'], u['password_hash']):
                return self._err(400, 'Kata sandi tidak sesuai.')
            x('UPDATE users SET totp_enabled=0, totp_secret=NULL, recovery_codes=NULL WHERE id=?',
              (u['id'],))
            audit(u, 'disable_2fa', 'users', u['id'])
            return self._json(200, {'ok': True})
        if sub == 'hr/payroll/run':
            if u['role'] not in ('super_admin', 'hrd', 'kepala_sekolah'):
                return self._err(403, 'Anda tidak berhak menjalankan payroll')
            return self._json(200, run_payroll(body.get('period'), u))
        return self._err(404, 'Endpoint tidak ditemukan')

    # ---------- API PUT / DELETE
    def api_put(self, sub, body):
        u = self.user
        if sub == 'situs/pengaturan':
            status, isi = simpan_situs(body, u)
            return self._json(status, isi)
        if sub == 'settings':
            if u['role'] not in ('super_admin', 'kepala_sekolah'):
                return self._err(403, 'Anda tidak berhak mengubah pengaturan')
            for k, v in (body or {}).items():
                if not re.fullmatch(r'[a-z0-9_]{2,40}', k):
                    continue
                if q('SELECT 1 FROM settings WHERE key=?', (k,), one=True):
                    x('UPDATE settings SET value=?, updated_at=? WHERE key=?', (str(v), now(), k))
                else:
                    x('INSERT INTO settings (key, value) VALUES (?,?)', (k, str(v)))
            audit(u, 'update', 'settings', None, json.dumps(body)[:300])
            return self._json(200, {'ok': True})
        if not sub.startswith('r/'):
            return self._err(404, 'Endpoint tidak ditemukan')
        part = sub[2:].split('/')
        rk = part[0]
        if not can_write(u, rk):
            return self._err(403, 'Anda tidak berhak mengubah data ini')
        if rk == 'programs':
            kode = (q('SELECT code FROM programs WHERE id = ?', (part[1],), one=True) or {}).get('code')
            salah = biaya_periksa(body or {}, kode)
            if salah:
                return self._json(422, {'error': salah, 'acuan': 'P3',
                                        'selisih': biaya_banding()['program']})
            if (body or {}).get('_konfirmasi_biaya'):
                body.pop('_konfirmasi_biaya', None)
                audit(u, 'konfirmasi_biaya', rk, part[1],
                      ((body or {}).get('_alasan') or 'tanpa alasan')[:300])
                body.pop('_alasan', None)
        row = update_row(rk, int(part[1]), body, u)
        return self._json(200, row or {'ok': True})

    def api_delete(self, sub):
        u = self.user
        if not sub.startswith('r/'):
            return self._err(404, 'Endpoint tidak ditemukan')
        part = sub[2:].split('/')
        rk = part[0]
        if not can_write(u, rk):
            return self._err(403, 'Anda tidak berhak menghapus data ini')
        delete_row(rk, int(part[1]), u)
        return self._json(200, {'ok': True})


def main(port=8090):
    if not os.path.exists(DB):
        print('Basis data belum ada. Jalankan: python3 seed.py')
        return
    try:
        scfg = {r['key']: r['value'] for r in q(
            "SELECT key,value FROM settings WHERE key LIKE 'scheduler%' "
            "OR key='job_interval_minutes'")}
        if (scfg.get('scheduler_enabled') or '1') == '1':
            jobs.start(int(scfg.get('job_interval_minutes') or 5))
            print('  penjadwal aktif: publish, wa_dispatch, reminder, backup, sessions')
    except Exception as e:
        print(f'  penjadwal tidak aktif: {e}')
    srv = ThreadingHTTPServer(('0.0.0.0', port), Handler)
    print(f'SIMS Al-Multazam berjalan di http://0.0.0.0:{port}')
    print(f'  buka /  →  login: admin / Almultazam2027!')
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nberhenti')


if __name__ == '__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8090)
