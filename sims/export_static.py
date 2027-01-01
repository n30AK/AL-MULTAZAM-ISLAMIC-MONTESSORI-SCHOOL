#!/usr/bin/env python3
"""
Mengekspor SIMS menjadi SATU berkas HTML mandiri (tanpa server, tanpa internet).
Seluruh data dan laporan dibekukan ke dalam berkas; antarmuka tetap interaktif,
termasuk tambah/ubah/hapus (tersimpan di memori, hilang saat halaman dimuat ulang).
"""
import base64, json, os, sqlite3, re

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

VERSI = getattr(S, 'VERSI_SIMS', '1.7.2')
meta['versi'] = VERSI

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

# ---------- v1.4.0: akuntansi terlihat ----------
payload['journals'] = rows("""SELECT j.*, (SELECT COUNT(*) FROM journal_lines
                          WHERE journal_id = j.id) AS lines
                            FROM journals j ORDER BY j.date DESC, j.id DESC LIMIT 200""")
payload['journal'] = {
    str(j['id']): {
        'header': j,
        'lines': rows("""SELECT jl.*, a.code, a.name FROM journal_lines jl
                          JOIN accounts a ON a.id = jl.account_id
                         WHERE jl.journal_id = ? ORDER BY jl.id""", (j['id'],))}
    for j in payload['journals']}
payload['biaya'] = S.biaya_banding()

# ---------- v1.7.0: pusat laporan (20 laporan siap cetak) ----------
import reports as RPT
payload['laporan_daftar'] = RPT.katalog(admin)
payload['laporan'] = {}
for _k in RPT.LAPORAN:
    _st, _isi = RPT.ambil(_k, admin)
    payload['laporan'][_k] = _isi if _st == 200 else {'error': _isi.get('error', 'gagal')}

# ---------- v1.4.0: CMS pengaturan website ----------
payload['situs'] = S.situs_pengaturan()

# ---------- v1.5.0: pengumuman tersegmentasi ----------
payload['sebaran'] = S.pengumuman_sebaran()

# ---------- v1.4.0–v1.6.0: perpustakaan dokumen K1–K14 ----------
payload['dok_sosialisasi'] = S.sosialisasi_dokumen()
payload['dok_tinjauan'] = S.riwayat_tinjau()
payload['dok_pengingat'] = S.pengingat_dokumen(kirim=False)

_peran_valid = ['super_admin', 'kepala_sekolah', 'bendahara', 'akademik', 'ustadzah',
                'hrd', 'inventaris', 'orang_tua']
_dok_semua = rows('SELECT * FROM documents ORDER BY code')
_dok_bagian = {d['id']: rows('SELECT seq, title, detail, ref FROM document_sections '
                             'WHERE document_id = ? ORDER BY seq', (d['id'],)) for d in _dok_semua}
_dok_baca = {d['id']: rows("""SELECT r.read_at, r.note, u.full_name, u.role
                               FROM document_reads r JOIN users u ON u.id = r.user_id
                              WHERE r.document_id = ? ORDER BY r.read_at DESC""", (d['id'],))
             for d in _dok_semua}
_semua_pengguna = rows('SELECT id, full_name, role FROM users WHERE is_active = 1 '
                       'ORDER BY role, full_name')
_dok_detail = {}
for d in _dok_semua:
    _aud = [a.strip() for a in (d['audience'] or '').split(',') if a.strip()]
    _dibaca = _dok_baca.get(d['id'], [])
    _sudah = {x['full_name'] for x in _dibaca}
    _target = [t for t in _semua_pengguna if t['role'] in _aud]
    _belum = [{'full_name': t['full_name'], 'role': t['role']}
              for t in _target if t['full_name'] not in _sudah]
    _terkait = rows('SELECT code, title, status FROM documents WHERE category = ? '
                    'AND code <> ? ORDER BY code', (d['category'], d['code']))
    _tinjauan = [r for r in payload['dok_tinjauan']['riwayat'] if r.get('code') == d['code']]
    _bagian = _dok_bagian.get(d['id'], [])
    _dok_detail[d['code']] = {
        'dokumen': d, 'bagian': _bagian, 'dibaca': _dibaca, 'audiens': _aud,
        'belum_baca': _belum, 'terkait': _terkait, 'tinjauan': _tinjauan,
        'ringkas': {'bagian': len(_bagian), 'dibaca': len(_dibaca), 'target': len(_target),
                    'terkait': len(_terkait), 'tinjauan': len(_tinjauan)}}
payload['dok_detail'] = _dok_detail
_tanpa_bagian = [{'code': d['code'], 'title': d['title']} for d in _dok_semua
                 if not _dok_bagian.get(d['id'])]
_lewat = [{'code': d['code'], 'title': d['title'], 'review_on': d['review_on']}
          for d in _dok_semua if (d['review_on'] or '') and d['review_on'] < S.ref_date()]
_tanpa_baca = [{'code': d['code'], 'title': d['title']} for d in _dok_semua
               if not _dok_baca.get(d['id'])]
_pemilik_luar = [{'code': d['code'], 'pemilik': d['owner_role'], 'audiens': d['audience']}
                 for d in _dok_semua
                 if (d['owner_role'] or '') and d['owner_role'] not in
                 [x.strip() for x in (d['audience'] or '').split(',')]]
_peran_aneh = [{'code': d['code'],
                'peran': [x.strip() for x in (d['audience'] or '').split(',')
                          if x.strip() and x.strip() not in _peran_valid]}
               for d in _dok_semua
               if any(x.strip() and x.strip() not in _peran_valid
                      for x in (d['audience'] or '').split(','))]
payload['dok_kesehatan'] = {
    'acuan': S.ref_date(),
    'jumlah': {'dokumen': len(_dok_semua),
               'bagian': sum(len(v) for v in _dok_bagian.values()),
               'pembaca': sum(len(v) for v in _dok_baca.values())},
    'kategori': rows('SELECT category, COUNT(*) AS n FROM documents GROUP BY category '
                     'ORDER BY category'),
    'tanpa_bagian': _tanpa_bagian, 'lewat_tinjau': _lewat, 'tanpa_pembaca': _tanpa_baca,
    'pemilik_luar_audiens': _pemilik_luar, 'peran_tak_dikenal': _peran_aneh,
    'temuan': (len(_tanpa_bagian) + len(_lewat) + len(_tanpa_baca)
               + len(_pemilik_luar) + len(_peran_aneh))}

# ---------- halaman publik (kiosk/ustadzah/rencana) hanya untuk tautan ----------
payload['publik'] = {'ustadzah': S.situs_ustadzah(), 'rencana': S.situs_rencana()}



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
    if (path === 'health') return reply({ ok: true, version: (D.meta && D.meta.versi) || '',
      db: { backend: 'sqlite', catatan: 'demo statis — data dibekukan di dalam berkas' } });
    if (path === 'me') return reply(D.meta);
    if (path === 'dashboard') return reply(D.dashboard);

    if (path.startsWith('finance/')) {
      const k = path.slice(8);
      if (k === 'pl') return reply(D.pl);
      if (k === 'trial-balance') return reply(D.tb);
      if (k === 'aging') return reply(D.aging);
      if (k === 'journals') return reply(D.journals || []);
      if (k === 'journal') return reply((D.journal || {})[q.get('id')] || { header: null, lines: [] });
      if (k === 'biaya') return reply(D.biaya || {});
    }
    if (path === 'situs/pengaturan') {
      if (method === 'PUT') return reply({ diubah: Object.keys(cmd(opts.body)).length,
        field: Object.keys(cmd(opts.body)), catatan: 'Demo statis: perubahan tidak disimpan.' });
      return reply(D.situs || {});
    }
    if (path === 'announcements/sebaran') return reply(D.sebaran || { jumlah: 0, pengumuman: [] });
    if (path === 'dokumen/kesehatan') return reply(D.dok_kesehatan || {});
    if (path === 'dokumen/sosialisasi') return reply(D.dok_sosialisasi || {});
    if (path === 'dokumen/tinjauan') return reply(D.dok_tinjauan || {});
    if (path === 'dokumen/pengingat') {
      if (method === 'POST') return reply({ disiapkan: 0, dilewati: 0,
        catatan: 'Demo statis: pesan WhatsApp tidak dikirim.' });
      return reply(D.dok_pengingat || {});
    }
    if (path.startsWith('dokumen/') && path.split('/').length === 2) {
      const kode = decodeURIComponent(path.slice(8));
      return reply((D.dok_detail || {})[kode] || { error: 'Dokumen tidak ada' }, D.dok_detail && D.dok_detail[kode] ? 200 : 404);
    }
    if (path === 'laporan/daftar')
      return reply({ acuan: (D.dashboard && D.dashboard.ref_date) || '', modul: ['Akademik', 'Keuangan', 'SDM',
        'Operasional', 'Dokumen'], laporan: D.laporan_daftar || [] });
    if (path.startsWith('laporan/')) {
      const kode = decodeURIComponent(path.slice(8));
      const isi = (D.laporan || {})[kode];
      return isi ? reply(isi) : reply({ error: 'Laporan tidak dikenal' }, 404);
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

  /* ---- halaman publik (kiosk / ustadzah / rencana) dibuka DI DALAM demo ----
     Di berkas tunggal, tautan "/kiosk" tidak ada tujuannya; halaman aslinya
     disematkan sebagai srcdoc dan data API-nya disuntik lewat shim di dalamnya. */
  const PUB = D.publik_html || {};
  const PUB_JUDUL = { kiosk: 'Kiosk — layar lobi', ustadzah: 'Halaman Ustadzah',
                      rencana: 'Halaman Rencana Sekolah' };
  function bukaPublik(k) {
    let ov = document.getElementById('demoPubOv');
    if (!ov) {
      ov = document.createElement('div');
      ov.id = 'demoPubOv';
      ov.style.cssText = 'position:fixed;inset:0;z-index:1200;background:#0b3a2c;' +
        'display:flex;flex-direction:column';
      ov.innerHTML = '<div style="display:flex;align-items:center;gap:12px;padding:10px 16px;' +
        'background:#0f4d3a;color:#eaf4ee;font:600 13.5px Inter,Segoe UI,system-ui,sans-serif">' +
        '<span id="demoPubJudul">Halaman publik</span>' +
        '<span style="font-weight:400;color:#9fc0b0;font-size:12px">pratinjau di dalam demo statis</span>' +
        '<button id="demoPubTutup" style="margin-left:auto;background:#c9a227;border:0;color:#22312b;' +
        'font:700 12.5px inherit;padding:7px 14px;border-radius:8px;cursor:pointer">Tutup &times;</button>' +
        '</div><iframe id="demoPubFrame" style="flex:1;width:100%;border:0;background:#fff" ' +
        'sandbox="allow-scripts allow-forms allow-popups"></iframe>';
      document.body.appendChild(ov);
      document.getElementById('demoPubTutup').onclick = () => ov.remove();
    }
    document.getElementById('demoPubJudul').textContent = PUB_JUDUL[k] || ('Halaman ' + k);
    let html = '';
    try {
      const bin = atob(PUB[k] || '');
      html = new TextDecoder('utf-8').decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
    } catch (e) { html = ''; }
    document.getElementById('demoPubFrame').srcdoc = html ||
      '<p style="font:14px system-ui;padding:24px">Halaman ini belum tersedia di demo statis.</p>';
  }
  window.addEventListener('message', (e) => {
    const k = e.data && e.data.demoPub;
    if (!k) return;
    if (k === 'tutup') { const ov = document.getElementById('demoPubOv'); if (ov) ov.remove(); }
    else bukaPublik(k);
  });
  document.addEventListener('click', (e) => {
    const a = e.target && e.target.closest &&
      e.target.closest('a[href="/kiosk"], a[href="/ustadzah"], a[href="/rencana"]');
    if (!a) return;
    e.preventDefault(); e.stopPropagation();
    bukaPublik(a.getAttribute('href').slice(1));
  }, true);

  document.addEventListener('DOMContentLoaded', () => {
    const bar = document.createElement('div');
    bar.innerHTML = '<b>Mode demo statis v' + (D.meta && D.meta.versi ? D.meta.versi : '') + '</b>' +
      ' — data contoh dibekukan di dalam berkas ini. ' +
      'Menu, pencarian, urutan, dan formulir berfungsi; perubahan tidak tersimpan setelah halaman dimuat ulang. ' +
      'Untuk versi penuh, jalankan <b style="color:#ffe9a8">sims/server.py</b>.';
    bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:900;background:#0f4d3a;color:#e8f2ed;' +
      'font:12.5px/1.5 Inter,Segoe UI,system-ui,sans-serif;padding:9px 16px;text-align:center;' +
      'box-shadow:0 -6px 20px rgba(0,0,0,.18)';
    document.body.appendChild(bar);
    document.body.style.paddingBottom = '42px';
    // Masuk otomatis TANPA submit formulir: di iframe ber-sandbox ("allow-scripts" saja)
    // submit formulir diblokir peramban ("Blocked form submission ... allow-forms"), sehingga
    // aplikasi akan tetap terkunci di halaman login. Jadi picu event submit-nya langsung.
    setTimeout(() => {
      const f = document.getElementById('loginForm');
      if (f) f.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
    }, 120);
  });
})();
"""

# ---------- v1.7.2: halaman publik (kiosk, ustadzah, rencana) ikut hidup di demo ----------
PUB_SHIM = r"""<script>
(function () {
  var DATA = __DATA__;
  var ANAK = __ANAK__;
  var asli = (window.fetch || function () {}).bind ? window.fetch.bind(window) : window.fetch;
  function balas(obj, status) {
    return Promise.resolve(new Response(JSON.stringify(obj), {
      status: status || 200, headers: { 'Content-Type': 'application/json' } }));
  }
  window.fetch = function (u, o) {
    var p = String(u && u.url ? u.url : u);
    var i = p.indexOf('/api/');
    if (i >= 0) p = p.slice(i);
    p = p.split('?')[0];
    var m = ((o && o.method) || 'GET').toUpperCase();
    if (m === 'GET' && DATA[p]) return balas(DATA[p], 200);
    if (p === '/api/public/kiosk/anak') {
      var b = {};
      try { b = JSON.parse((o && o.body) || '{}'); } catch (e) {}
      var kunci = ((b.nis || '').trim()) + '|' + ((b.tgl_lahir || '').trim());
      if (ANAK[kunci]) return balas(ANAK[kunci], 200);
      var contoh = Object.keys(ANAK)[0] || '';
      return balas({ error: 'Mode demo statis — coba contoh NIS ' + (contoh.split('|')[0] || '') +
        ' dengan tanggal lahir ' + (contoh.split('|')[1] || '') + '.' }, 404);
    }
    if (p === '/api/public/kiosk/kode')
      return balas({ error: 'Mode demo statis: kode wali hanya berlaku di server SIMS.' }, 400);
    return asli ? asli(u, o) : Promise.reject(new Error('demo statis: ' + p));
  };
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest && ev.target.closest('a');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h === '/' || h === '/kiosk' || h === '/ustadzah' || h === '/rencana') {
      ev.preventDefault();
      try { parent.postMessage({ demoPub: h === '/' ? 'tutup' : h.slice(1) }, '*'); } catch (e) {}
    }
  }, true);
})();
</script>"""

_ANAK_CONTOH = {}
for _s in rows("""SELECT nis, birth_date FROM students WHERE status = 'aktif'
                   AND birth_date IS NOT NULL AND birth_date <> ''
                   ORDER BY nis LIMIT 3"""):
    _nis, _tgl = _s['nis'], (_s['birth_date'] or '')[:10]
    _st, _isi = S.kiosk_cari_anak(_nis, _tgl, 'demo-export')
    if _st == 200:
        _ANAK_CONTOH[_nis + '|' + _tgl] = _isi

_PUB_DATA = {'/api/public/situs': S.situs_publik(),
             '/api/public/ustadzah': S.situs_ustadzah(),
             '/api/public/rencana': S.situs_rencana()}


def _halaman_publik(nama):
    """Halaman publik asli + shim data, siap disematkan sebagai srcdoc."""
    html = open(os.path.join(BASE, 'static', nama), encoding='utf-8').read()
    shim = (PUB_SHIM
            .replace('__DATA__', json.dumps(_PUB_DATA, ensure_ascii=False))
            .replace('__ANAK__', json.dumps(_ANAK_CONTOH, ensure_ascii=False)))
    # sisipkan di <head> agar shim aktif SEBELUM skrip halaman memanggil fetch
    m = re.search(r'<head[^>]*>', html, re.I)
    if m:
        return html[:m.end()] + '\n' + shim + html[m.end():]
    return shim + html


# disimpan base64: HTML memuat </script> dan kutip, jadi tidak aman disisipkan mentah
payload['publik_html'] = {k: base64.b64encode(_halaman_publik(v).encode('utf-8')).decode('ascii')
                          for k, v in (('kiosk', 'kiosk.html'), ('ustadzah', 'ustadzah.html'),
                                       ('rencana', 'rencana.html'))}
payload['publik_anak_contoh'] = [{'nis': k.split('|')[0], 'tgl_lahir': k.split('|')[1]}
                                 for k in _ANAK_CONTOH]

data_js = json.dumps(payload, ensure_ascii=False, default=str, separators=(',', ':'))

html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SIMS Al-Multazam Montessori — Demo v{VERSI}</title>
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
      <div class="brand-txt"><b>Al-Multazam</b><span>SIMS v{VERSI}</span></div>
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
print(f'  jurnal       : {len(payload["journals"])} · dokumen {len(_dok_semua)}'
      f' · pengumuman sebaran {len(payload["sebaran"]["pengumuman"])}')
print(f'  temuan pemeriksa dokumen: {payload["dok_kesehatan"]["temuan"]}')
print(f'  halaman publik tersemat  : {len(payload["publik_html"])} '
      f'(kiosk, ustadzah, rencana) · contoh kiosk {len(payload["publik_anak_contoh"])} murid')
for k, v in sorted(sizes.items(), key=lambda x: -x[1])[:8]:
    print(f'    {k:<22}{v:>6} baris')
