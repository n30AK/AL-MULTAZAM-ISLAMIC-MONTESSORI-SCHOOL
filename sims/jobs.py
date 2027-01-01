#!/usr/bin/env python3
"""
Penjadwal tugas SIMS Al-Multazam.

Satu thread latar di proses server (tanpa cron, tanpa dependensi) yang
menjalankan tugas berkala. Setiap eksekusi dicatat pada tabel job_runs
sehingga kepala sekolah dapat melihat riwayatnya dari menu Sistem.

Tugas:
    publish        menerbitkan pengumuman terjadwal, mengarsipkan yang lewat
    wa_dispatch    mengirim antrean WhatsApp memakai driver yang aktif
    reminder       menyiapkan pengingat tagihan ke antrean WhatsApp
    dokumen_review  menyiapkan pengingat tinjauan dokumen (K1-K14, P1-P3) ke antrean WhatsApp
    dokumen_sosialisasi  meminta bukti baca dokumen (sosialisasi) lewat WhatsApp
    backup         menyalin basis data ke folder backups/ dengan rotasi
    sessions       membersihkan sesi kedaluwarsa

Dapat juga dijalankan sekali dari CLI:  python3 jobs.py publish
"""
import datetime as dt
import os
import shutil
import sys
import threading
import time

import integrations

LOCK = threading.Lock()
LAST = {}          # nama tugas -> timestamp eksekusi terakhir (detik)


def db_path():
    """Selaras dengan server.py: SIMS_DB dapat menunjuk basis data lain."""
    return os.environ.get('SIMS_DB') or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), 'sims.db')


def _now():
    return dt.datetime.now().isoformat(timespec='seconds')


def _settings(c):
    return {r[0]: r[1] for r in c.execute('SELECT key, value FROM settings')}


def _log_start(c, name):
    cur = c.execute("INSERT INTO job_runs (name, started_at, status) VALUES (?,?, 'jalan')",
                    (name, _now()))
    c.commit()
    return cur.lastrowid


def _log_end(c, rid, status, detail):
    c.execute('UPDATE job_runs SET finished_at=?, status=?, detail=? WHERE id=?',
              (_now(), status, str(detail)[:400], rid))
    c.commit()


# ---------------------------------------------------------------- tugas
def job_publish(c, cfg):
    """Terbitkan pengumuman yang jadwalnya tiba; arsipkan yang kedaluwarsa."""
    ref = (cfg.get('data_reference_date') or dt.date.today().isoformat())
    n1 = c.execute("""UPDATE announcements SET status='terbit'
                      WHERE status='draf' AND publish_at IS NOT NULL
                        AND publish_at <= ?""", (ref,)).rowcount
    n2 = c.execute("""UPDATE announcements SET status='arsip'
                      WHERE status='terbit' AND expire_at IS NOT NULL
                        AND expire_at < ?""", (ref,)).rowcount
    c.commit()
    return f'{n1} terbit, {n2} diarsipkan'


def job_sessions(c, cfg):
    n = c.execute('DELETE FROM sessions WHERE expires_at < ?', (_now(),)).rowcount
    c.commit()
    return f'{n} sesi dibersihkan'


def job_backup(c, cfg):
    db = db_path()
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backups')
    os.makedirs(folder, exist_ok=True)
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M')
    target = os.path.join(folder, f'sims-{stamp}.db')
    src = __import__('sqlite3').connect(db)
    dst = __import__('sqlite3').connect(target)
    with dst:
        src.backup(dst)          # pencadangan konsisten tanpa mengunci pembaca
    src.close()
    dst.close()
    keep = int(cfg.get('backup_retention') or 14)
    files = sorted(f for f in os.listdir(folder) if f.endswith('.db'))
    removed = 0
    for f in files[:-keep] if keep > 0 else []:
        os.remove(os.path.join(folder, f))
        removed += 1
    size = os.path.getsize(target)
    return f'{os.path.basename(target)} ({size // 1024} KB), {removed} berkas lama dihapus'


def job_wa_dispatch(c, cfg):
    """Kirim antrean WhatsApp memakai driver aktif."""
    ok, why = integrations.wa_ready(cfg)
    driver = (cfg.get('wa_driver') or 'manual').lower()
    if driver == 'manual':
        pending = c.execute("SELECT COUNT(*) FROM wa_outbox WHERE status='siap'").fetchone()[0]
        return f'mode manual — {pending} pesan menunggu dikirim tangan'
    if not ok:
        return f'driver {driver} belum siap: {why}'
    rows = c.execute("""SELECT id, phone, body, attempts FROM wa_outbox
                        WHERE status='siap' ORDER BY id LIMIT 25""").fetchall()
    sent = failed = 0
    for rid, phone, body, attempts in rows:
        try:
            good, provider, detail = integrations.wa_send(phone, body, cfg)
        except integrations.IntegrationError as e:
            good, provider, detail = False, driver, str(e)
        if good:
            c.execute("""UPDATE wa_outbox SET status='terkirim', sent_at=?, provider=?,
                         attempts=attempts+1, last_error=NULL WHERE id=?""",
                      (_now(), provider, rid))
            sent += 1
        else:
            attempts = (attempts or 0) + 1
            c.execute("""UPDATE wa_outbox SET attempts=?, last_error=?, provider=?,
                         status=CASE WHEN ?>=3 THEN 'gagal' ELSE 'siap' END
                         WHERE id=?""", (attempts, str(detail)[:300], provider, attempts, rid))
            failed += 1
        c.commit()
    return f'{sent} terkirim, {failed} gagal dari {len(rows)} pesan'


def job_reminder(c, cfg):
    """Siapkan pengingat tagihan (sebelum & sesudah jatuh tempo) ke outbox."""
    from server import prepare_wa, q   # impor lambat: menghindari siklus
    before = int(cfg.get('reminder_days_before') or 3)
    after = int(cfg.get('reminder_after_due') or 1)
    ref = dt.date.fromisoformat(cfg.get('data_reference_date')
                                or dt.date.today().isoformat())
    target_before = (ref + dt.timedelta(days=before)).isoformat()
    target_after = (ref - dt.timedelta(days=after)).isoformat()
    rows = q("""SELECT id, due_date FROM invoices
                WHERE status IN ('belum','sebagian')
                  AND (due_date = ? OR due_date = ?)""", (target_before, target_after))
    made = 0
    for r in rows:
        dup = q("""SELECT 1 FROM wa_outbox WHERE kind='tagihan' AND ref_table='invoices'
                   AND ref_id=? AND created_at >= ?""",
                (r['id'], ref.isoformat()), one=True)
        if dup:
            continue
        try:
            prepare_wa({'id': 1, 'username': 'sistem', 'role': 'super_admin'}, 'tagihan', r['id'])
            made += 1
        except Exception:
            continue
    return f'{made} pengingat disiapkan dari {len(rows)} tagihan jatuh tempo'


def job_dokumen_review(c, cfg):
    """Siapkan pengingat WhatsApp untuk dokumen yang jadwal tinjau ulangnya dekat/lewat."""
    from server import pengingat_dokumen          # impor lambat: menghindari siklus
    hasil = pengingat_dokumen(kirim=True)
    return ('%d pengingat disiapkan, %d dilewati (sudah diingatkan 7 hari terakhir) dari %d dokumen'
            % (hasil['disiapkan'], hasil['dilewati'], hasil['jumlah']))


def job_dokumen_sosialisasi(c, cfg):
    """Siapkan permintaan bukti baca (sosialisasi) dokumen lewat WhatsApp."""
    from server import permintaan_baca
    hasil = permintaan_baca(kirim=True)
    return ('%d pesan permintaan baca disiapkan, %d pengguna dilewati '
            '(sudah diingatkan 7 hari terakhir)' % (hasil['disiapkan'], hasil['dilewati']))


TASKS = [
    # nama, fungsi, interval menit
    ('publish', job_publish, 10),
    ('sessions', job_sessions, 60),
    ('wa_dispatch', job_wa_dispatch, 5),
    ('reminder', job_reminder, 720),
    ('dokumen_review', job_dokumen_review, 1440),
    ('dokumen_sosialisasi', job_dokumen_sosialisasi, 10080),
    ('backup', job_backup, 1440),
]


def run_task(name, conn_factory=None):
    """Jalankan satu tugas; aman dipanggil dari CLI maupun thread."""
    import sqlite3
    db = db_path()
    fn = dict((t[0], t[1]) for t in TASKS).get(name)
    if not fn:
        raise SystemExit(f'Tugas "{name}" tidak dikenal. Pilihan: '
                         + ', '.join(t[0] for t in TASKS))
    c = (conn_factory or (lambda: sqlite3.connect(db)))()
    c.row_factory = None
    rid = _log_start(c, name)
    try:
        detail = fn(c, _settings(c))
        _log_end(c, rid, 'sukses', detail)
        return detail
    except Exception as e:
        _log_end(c, rid, 'gagal', e)
        raise
    finally:
        c.close()
        LAST[name] = time.time()


def run_all_due(interval_minutes=5, force=False):
    """Jalankan tugas yang intervalnya sudah lewat (atau semua bila force)."""
    out = []
    for name, _, every in TASKS:
        last = LAST.get(name, 0)
        if force or time.time() - last >= every * 60:
            try:
                out.append((name, run_task(name)))
            except Exception as e:
                out.append((name, f'gagal: {e}'))
    return out


def start(interval_minutes=5):
    """Mulai thread penjadwal (daemon, ikut mati bersama server)."""
    def loop():
        time.sleep(5)                     # beri waktu server siap
        while True:
            try:
                run_all_due(interval_minutes)
            except Exception:
                pass
            time.sleep(max(60, interval_minutes * 60 // 2))

    t = threading.Thread(target=loop, name='sims-scheduler', daemon=True)
    t.start()
    return t


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if arg == 'all':
        for n, detail in run_all_due(0):
            print(f'{n:14} {detail}')
    else:
        print(f'{arg:14} {run_task(arg)}')
