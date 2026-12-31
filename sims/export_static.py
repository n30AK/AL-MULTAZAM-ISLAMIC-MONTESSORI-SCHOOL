#!/usr/bin/env python3
"""
Mengekspor SIMS menjadi SATU berkas HTML mandiri (tanpa server, tanpa internet).
Seluruh data dan laporan dibekukan ke dalam berkas; antarmuka tetap interaktif,
termasuk tambah/ubah/hapus (tersimpan di memori, hilang saat halaman dimuat ulang).
"""
import json, os, sqlite3, re

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'sims.db')
OUT = '/home/user/SIMS_AlMultazam_Demo.html'

import server as S
from resources import RES, MODULES, ROLE_LABEL, ROLE_MODULES

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row


def rows(sql, args=()):
    return [dict(r) for r in con.execute(sql, args).fetchall()]


admin = rows("SELECT * FROM users WHERE username='admin'")[0]

# ---------- meta (tanpa perlu token)
meta = S.meta_payload(admin)
# sembunyikan modul yang tidak perlu pada demo
meta['user'] = {'id': admin['id'], 'username': admin['username'],
                'full_name': admin['full_name'], 'role': admin['role']}
meta['role_label'] = ROLE_LABEL['super_admin']

# ---------- seluruh data per resource
data_res = {}
sizes = {}
for rk, r in RES.items():
    try:
        data_res[rk] = rows(r['sql'])
        sizes[rk] = len(data_res[rk])
    except Exception as e:
        data_res[rk] = []
        print('  ! gagal', rk, e)

# ---------- laporan terhitung
payload = {
    'user': meta['user'],
    'meta': meta,
    'dashboard': S.dashboard(admin),
    'resources': data_res,
    'pl': S.report_pl('2027-01-01', '2027-12-31'),
    'tb': S.trial_balance(),
    'aging': S.aging_report(),
    'periods': [r['period'] for r in rows('SELECT DISTINCT period FROM payrolls ORDER BY period DESC')],
    'payroll': {p: S.payroll_summary(p) for p in
                [r['period'] for r in rows('SELECT DISTINCT period FROM payrolls')]},
    'low_stock': rows("""SELECT sku,name,current_stock,min_stock,unit,location FROM items
                         WHERE current_stock <= min_stock ORDER BY current_stock"""),
    'portal': S.parent_overview(admin, None),
    'settings': {r['key']: r['value'] for r in rows('SELECT key, value FROM settings ORDER BY key')},
    'system': S.system_stats(),
    'audit': rows('SELECT * FROM audit_log ORDER BY id DESC LIMIT 100'),
    'library': S.library_summary(),
    'canteen': S.canteen_summary(),
}

# ---------- v1.3: rapor, antrean WA, integrasi, penjadwal
term_id = 1
payload['rapor'] = {str(r['id']): S.rapor_data(r['id'], term_id)
                    for r in rows("SELECT id FROM students WHERE status='aktif'")}
payload['rapor_kelas'] = {str(c['id']): S.rapor_kelas(c['id'], term_id)
                          for c in rows('SELECT id FROM classes ORDER BY id')}
cfg = S.cfg_all()
_wok, _wwhy = S.integrations.wa_ready(cfg)
_pok, _pwhy = S.integrations.pg_ready(cfg)
_mask = lambda v: ('bulat-bulat-' + str(v)[-4:]) if v else ''
payload['integrations'] = {
    'wa': {'driver': cfg.get('wa_driver') or 'manual', 'siap': _wok, 'catatan': _wwhy,
           'sender': cfg.get('wa_sender') or '', 'drivers': S.integrations.WA_DRIVERS},
    'pg': {'driver': cfg.get('pg_driver') or 'manual', 'mode': cfg.get('pg_mode') or 'sandbox',
           'siap': _pok, 'catatan': _pwhy, 'drivers': S.integrations.PG_DRIVERS},
    'scheduler': {'enabled': cfg.get('scheduler_enabled') or '0',
                  'interval': cfg.get('job_interval_minutes') or '5'},
}
payload['wa'] = {
    'driver': cfg.get('wa_driver') or 'manual', 'ready': _wok, 'note': _wwhy,
    'pending': rows("SELECT id, created_at, phone, kind, body, attempts, last_error "
                    "FROM wa_outbox WHERE status='siap' ORDER BY id LIMIT 100"),
    'failed': rows("SELECT id, created_at, phone, kind, attempts, last_error "
                   "FROM wa_outbox WHERE status='gagal' ORDER BY id DESC LIMIT 50"),
    'counts': rows('SELECT status, COUNT(*) n FROM wa_outbox GROUP BY status'),
}
payload['jobs'] = {
    'tasks': [{'name': n, 'every_minutes': e, 'last': None} for n, _, e in S.jobs.TASKS],
    'runs': rows('SELECT * FROM job_runs ORDER BY id DESC LIMIT 40'),
}

data_js = json.dumps(payload, ensure_ascii=False, default=str, separators=(',', ':'))

# ---------- aset antarmuka
css = open(os.path.join(BASE, 'static', 'styles.css'), encoding='utf-8').read()
appjs = open(os.path.join(BASE, 'static', 'app.js'), encoding='utf-8').read()

SHIM = r"""
/* ============ lapisan data statis: meniru API tanpa server ============ */
window.__STATIC__ = true;
(function () {
  const D = window.__DEMO__;
  const RES = D.resources;
  const cmd = (body) => { try { return JSON.parse(body || '{}'); } catch (e) { return {}; } };
  const clone = (o) => JSON.parse(JSON.stringify(o));

  const reply = (obj, status = 200) => ({
    ok: status < 400, status,
    text: async () => JSON.stringify(obj),
    json: async () => obj,
  });

  function listFor(rk, q) {
    let list = RES[rk] || [];
    const term = (q.get('q') || '').trim().toLowerCase();
    if (term) {
      list = list.filter(row => Object.values(row).some(v =>
        v !== null && v !== undefined && String(v).toLowerCase().includes(term)));
    }
    for (const [k, v] of q.entries()) {
      if (k.startsWith('filter.') && v !== '') {
        const col = k.slice(7);
        list = list.filter(row => String(row[col]) === String(v));
      }
    }
    const sort = q.get('sort');
    if (sort) {
      const dir = (q.get('dir') || 'asc').toLowerCase() === 'desc' ? -1 : 1;
      list = [...list].sort((a, b) => {
        const x = a[sort], y = b[sort];
        if (typeof x === 'number' && typeof y === 'number') return (x - y) * dir;
        return String(x ?? '').localeCompare(String(y ?? ''), 'id') * dir;
      });
    }
    const total = list.length;
    const size = Math.min(500, Math.max(5, parseInt(q.get('size') || 25, 10)));
    const page = Math.max(1, parseInt(q.get('page') || 1, 10));
    const slice = list.slice((page - 1) * size, page * size);
    return { rows: slice, total, page, size, pages: Math.max(1, Math.ceil(total / size)) };
  }

  window.fetch = async function (url, opts = {}) {
    const method = (opts.method || 'GET').toUpperCase();
    const u = new URL(url, 'https://demo.local');
    const path = u.pathname.replace(/^\/api\//, '');
    const q = u.searchParams;

    if (path === 'auth/login') return reply({ token: 'demo-token', user: D.user });
    if (path === 'auth/logout') return reply({ ok: true });
    if (path === 'health') return reply({ ok: true, version: '1.0-demo' });
    if (path === 'me') return reply(D.meta);
    if (path === 'dashboard') return reply(D.dashboard);

    if (path.startsWith('finance/')) {
      const k = path.slice(8);
      if (k === 'pl') return reply(D.pl);
      if (k === 'trial-balance') return reply(D.tb);
      if (k === 'aging') return reply(D.aging);
    }
    if (path === 'hr/periods') return reply(D.periods);
    if (path.startsWith('hr/payroll')) {
      const p = q.get('period') || D.periods[0];
      return reply(D.payroll[p] || { period: p, rows: [], totals: {} });
    }
    if (path === 'inventory/low-stock') return reply(D.low_stock);
    if (path === 'portal') return reply(D.portal);
    if (path === 'settings') return reply(D.settings);
    if (path === 'system') return reply(D.system);
    if (path === 'audit') return reply(D.audit);
    if (path === 'library/summary') return reply(D.library);
    if (path === 'canteen/summary') return reply(D.canteen);
    if (path === 'wa/queue') return reply(D.wa);
    if (path === 'integrations') return reply(D.integrations);
    if (path === 'jobs') return reply(D.jobs);
    if (path === 'reports/rapor') return reply(D.rapor[q.get('student_id')] || {});
    if (path === 'reports/rapor-kelas')
      return reply(D.rapor_kelas[q.get('class_id')] ||
                   { class: null, codes: [], students: [], cells: {}, summary: {}, term_id: 1 });
    if (path.startsWith('import/') || path.startsWith('wa/') ||
        path.startsWith('auth/2fa') || path.startsWith('jobs/') || path === 'paylink')
      return reply({ error: 'Fitur ini memerlukan server SIMS. Jalankan server.py secara lokal.' }, 400);
    if (path === 'crm/funnel') {
      const m = {};
      (RES.leads || []).forEach(l => { m[l.stage] = (m[l.stage] || 0) + 1; });
      return reply(Object.entries(m).map(([stage, n]) => ({ stage, n })));
    }

    if (path.startsWith('r/')) {
      const parts = path.slice(2).split('/');
      const rk = parts[0];
      if (!RES[rk]) RES[rk] = [];

      if (method === 'POST' && path.startsWith('auth/change-password')) {
        return reply({ ok: true, message: 'Demo statis: kata sandi tidak diubah.' });
      }
      if (parts[1] === 'run' || (parts[1] && parts[2] === 'convert')) {
        return reply({ error: 'Aksi ini perlu server aktif. Jalankan SIMS secara lokal.' }, 400);
      }
      if (method === 'GET' && parts.length === 2) {
        return reply((RES[rk].find(r => String(r.id) === parts[1])) || {});
      }
      if (method === 'GET') return reply(listFor(rk, q));

      if (method === 'POST') {
        const body = cmd(opts.body);
        const maxId = RES[rk].reduce((m, r) => Math.max(m, Number(r.id) || 0), 0);
        const rec = Object.assign({ id: maxId + 1 }, body);
        if (!rec.status && rk === 'students') rec.status = 'aktif';
        RES[rk].unshift(rec);
        return reply(rec, 201);
      }
      if (method === 'PUT') {
        const id = parts[1];
        const rec = RES[rk].find(r => String(r.id) === id);
        if (!rec) return reply({ error: 'Data tidak ditemukan' }, 404);
        Object.assign(rec, cmd(opts.body));
        return reply(rec);
      }
      if (method === 'DELETE') {
        const i = RES[rk].findIndex(r => String(r.id) === parts[1]);
        if (i >= 0) RES[rk].splice(i, 1);
        return reply({ ok: true });
      }
    }
    return reply({ error: 'Endpoint tidak tersedia pada demo statis: ' + path }, 404);
  };

  document.addEventListener('DOMContentLoaded', () => {
    const bar = document.createElement('div');
    bar.innerHTML = '<b>Mode demo statis</b> — data contoh dibekukan di dalam berkas ini. ' +
      'Menu, pencarian, urutan, dan formulir berfungsi; perubahan tidak tersimpan setelah halaman dimuat ulang. ' +
      'Untuk versi penuh, jalankan <code>sims/server.py</code>.';
    bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:900;background:#0f4d3a;color:#e8f2ed;' +
      'font:12.5px/1.5 Inter,Segoe UI,system-ui,sans-serif;padding:9px 16px;text-align:center;' +
      'box-shadow:0 -6px 20px rgba(0,0,0,.18)';
    document.body.appendChild(bar);
    document.body.style.paddingBottom = '42px';
    setTimeout(() => { const f = document.getElementById('loginForm'); if (f) f.requestSubmit(); }, 120);
  });
})();
"""

html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SIMS Al-Multazam Montessori — Demo</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='%230f4d3a'/><path d='M50 22 L74 36 L74 64 L50 78 L26 64 L26 36 Z' fill='none' stroke='%23c9a227' stroke-width='6'/><circle cx='50' cy='50' r='8' fill='%23c9a227'/></svg>">
<style>
{css}
</style>
</head>
<body>

<div id="login" class="login-wrap">
  <div class="login-card">
    <div class="login-brand">
      <svg viewBox="0 0 100 100" width="54" height="54"><rect width="100" height="100" rx="22" fill="#0f4d3a"/><path d="M50 22 L74 36 L74 64 L50 78 L26 64 L26 36 Z" fill="none" stroke="#c9a227" stroke-width="6"/><circle cx="50" cy="50" r="8" fill="#c9a227"/></svg>
      <div><h1>Al-Multazam Montessori</h1><p>Sistem Informasi Manajemen Sekolah</p></div>
    </div>
    <form id="loginForm">
      <label>Nama Pengguna<input name="username" value="admin" required></label>
      <label>Kata Sandi<input name="password" type="password" value="Almultazam2027!" required></label>
      <div id="loginErr" class="err"></div>
      <button class="btn btn-primary" type="submit">Masuk</button>
    </form>
    <div class="login-demo">
      <strong>Demo statis — masuk otomatis sebagai administrator</strong>
      <small>Seluruh data adalah contoh. Berkas ini berjalan tanpa server dan tanpa internet.</small>
    </div>
  </div>
</div>

<div id="app" class="app hidden">
  <aside class="sidebar">
    <div class="brand">
      <svg viewBox="0 0 100 100" width="34" height="34"><rect width="100" height="100" rx="22" fill="#c9a227"/><path d="M50 22 L74 36 L74 64 L50 78 L26 64 L26 36 Z" fill="none" stroke="#0f4d3a" stroke-width="6"/><circle cx="50" cy="50" r="8" fill="#0f4d3a"/></svg>
      <div class="brand-txt"><b>Al-Multazam</b><span>SIMS v1.3</span></div>
    </div>
    <nav id="nav"></nav>
    <div class="sidebar-foot">
      <div class="uinfo"><span id="uName"></span><small id="uRole"></small></div>
      <button id="logout" class="btn-ghost" title="Keluar">Keluar</button>
    </div>
  </aside>
  <main class="main">
    <header class="topbar">
      <div class="crumbs"><span id="crumbMod">Dashboard</span><i>/</i><b id="crumbView">Ringkasan</b></div>
      <div class="top-actions"><span class="refbadge" id="refBadge"></span><div class="avatar" id="avatar"></div></div>
    </header>
    <div id="view" class="view"></div>
  </main>
</div>

<div id="modal" class="modal-wrap hidden">
  <div class="modal">
    <div class="modal-head"><h2 id="modalTitle">Form</h2><button id="modalClose" class="btn-ghost">✕</button></div>
    <form id="modalForm" class="modal-body"></form>
    <div class="modal-foot">
      <button id="modalCancel" class="btn btn-outline" type="button">Batal</button>
      <button id="modalSave" class="btn btn-primary" type="button">Simpan</button>
    </div>
  </div>
</div>
<div id="toast" class="toast hidden"></div>

<script>window.__DEMO__ = {data_js};</script>
<script>{SHIM}</script>
<script>{appjs}</script>
</body>
</html>
"""

open(OUT, 'w', encoding='utf-8').write(html)
print(f'\nEkspor selesai: {OUT}')
print(f'  ukuran       : {os.path.getsize(OUT)/1024/1024:.2f} MB')
print(f'  resource     : {len(data_res)}')
for k, v in sorted(sizes.items(), key=lambda x: -x[1])[:8]:
    print(f'    {k:<22}{v:>6} baris')
