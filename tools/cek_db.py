#!/usr/bin/env python3
"""
Periksa backend basis data SIMS sebelum dipakai sungguhan.

    python3 tools/cek_db.py            # memakai SIMS_DB / SIMS_DB_URL yang aktif
    SIMS_DB_URL='postgresql://…' python3 tools/cek_db.py

Yang diperiksa: backend yang terpilih, versi PostgreSQL, keberadaan tabel &
view penting, indeks unik yang dibutuhkan `ON CONFLICT` (mis. report_cards),
serta enam kueri nyata aplikasi yang sudah diterjemahkan dbdriver.translate().

Keluar dengan kode 1 bila ada yang gagal — cocok dipakai di preflight.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dbdriver

ok = gagal = 0


def ck(nama, syarat, x=''):
    global ok, gagal
    if syarat:
        ok += 1
        print('  OK  ', nama, x)
    else:
        gagal += 1
        print('  GAGAL', nama, x)


KUERI = [
    ('murid aktif', "SELECT COUNT(*) AS n FROM students", ()),
    ('neraca saldo', "SELECT COUNT(*) AS n FROM v_trial_balance", ()),
    ('piutang', "SELECT COUNT(*) AS n, COALESCE(SUM(outstanding), 0) AS s FROM v_receivable", ()),
    ('pencarian LIKE', "SELECT id FROM students WHERE full_name LIKE ? LIMIT 3", ('%a%',)),
    ('GROUP_CONCAT wali kelas', "SELECT (SELECT GROUP_CONCAT(c.name, ', ') FROM classes c "
                               "WHERE c.homeroom_employee_id = e.id) AS kelas FROM employees e LIMIT 2", ()),
    ('pengumuman terbit', "SELECT title FROM announcements WHERE status = 'terbit' "
                          "ORDER BY publish_at DESC LIMIT 2", ()),
    ('kode kiosk', "SELECT code FROM kiosk_codes LIMIT 1", ()),
]

TABEL = ['students', 'guardians', 'employees', 'classes', 'invoices', 'payments', 'journals',
         'journal_lines', 'accounts', 'documents', 'document_sections', 'document_reads',
         'document_reviews', 'announcements', 'events', 'settings', 'users', 'kiosk_codes',
         'message_templates', 'biaya_referensi']


def main():
    info = dbdriver.info()
    print('backend :', info.get('backend'), '·', info.get('berkas') or info.get('url'))
    print('catatan :', info.get('catatan'))
    c = dbdriver.connect()
    try:
        if dbdriver.is_pg():
            cur = c.cursor()
            cur.execute('SELECT version() AS v')
            r = cur.fetchone()
            ck('tersambung ke PostgreSQL', bool(r), (r['v'] if isinstance(r, dict) else r[0])[:38])
    finally:
        c.close()

    print('\n== tabel & view ==')
    for t in TABEL:
        try:
            n = dbdriver.query(f'SELECT COUNT(*) AS n FROM {t}', one=True)['n']
            ck(f'tabel {t}', True, f'{n} baris')
        except Exception as e:
            ck(f'tabel {t}', False, str(e)[:90])

    print('\n== kueri aplikasi (setelah diterjemahkan) ==')
    for nama, sql, args in KUERI:
        try:
            baris = dbdriver.query(sql, args)
            ck(nama, True, f'{len(baris)} baris')
        except Exception as e:
            ck(nama, False, str(e)[:110])

    print('\n== indeks unik untuk ON CONFLICT ==')
    for tabel, kolom in [('students', 'nis'), ('report_cards', 'student_id,term_id'),
                         ('message_templates', 'code'), ('accounts', 'code'),
                         ('invoices', 'invoice_no'), ('kiosk_codes', 'code')]:
        harap = [k.strip() for k in kolom.split(',')]
        dapat = []
        try:
            if dbdriver.is_pg():
                for r in dbdriver.query(
                        "SELECT indexdef FROM pg_indexes WHERE schemaname = 'public'"
                        " AND tablename = ? AND indexdef LIKE 'CREATE UNIQUE INDEX%'", (tabel,)):
                    defn = r['indexdef']
                    isi = defn[defn.rindex('(') + 1:defn.rindex(')')]
                    dapat.append([k.strip().split(' ')[0] for k in isi.split(',')])
            else:
                c = dbdriver.connect()
                try:
                    cur = c.cursor()
                    for idx in cur.execute('pragma index_list("%s")' % tabel).fetchall():
                        if not idx[2]:
                            continue
                        kols = [x[2] for x in cur.execute(
                            'pragma index_info("%s")' % idx[1]).fetchall()]
                        dapat.append(kols)
                finally:
                    c.close()
            ck(f'unik {tabel}({kolom})', harap in dapat,
               f'{len(dapat)} indeks unik di tabel ini')
        except Exception as e:
            ck(f'unik {tabel}({kolom})', False, str(e)[:90])

    print(f'\nHASIL {ok} lulus, {gagal} gagal')
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
