/* SIMS Al-Multazam — aplikasi klien */
'use strict';

const S = { token: null, meta: null, view: 'dashboard', params: {}, cache: {} };

/* penyimpanan aman — localStorage dapat diblokir di iframe/sandbox */
const STORE = {
  get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) { } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { } },
};

/* ---------------------------------------------------------------- util */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const nf = new Intl.NumberFormat('id-ID');
const rp = (n) => 'Rp ' + nf.format(Math.round(n || 0));
const rpShort = (n) => {
  n = Math.round(n || 0);
  if (Math.abs(n) >= 1e9) return 'Rp ' + (n / 1e9).toFixed(1).replace('.', ',') + ' M';
  if (Math.abs(n) >= 1e6) return 'Rp ' + (n / 1e6).toFixed(1).replace('.', ',') + ' jt';
  if (Math.abs(n) >= 1e3) return 'Rp ' + (n / 1e3).toFixed(0) + ' rb';
  return 'Rp ' + nf.format(n);
};
const tgl = (s) => {
  if (!s) return '—';
  const d = new Date(String(s).slice(0, 10) + 'T00:00:00');
  if (isNaN(d)) return s;
  return d.toLocaleDateString('id-ID', { day: '2-digit', month: 'short', year: 'numeric' });
};
const bulan = (p) => {
  if (!p || p.length < 7) return p || '—';
  const [y, m] = p.split('-');
  return new Date(y, m - 1, 1).toLocaleDateString('id-ID', { month: 'short', year: 'numeric' });
};
const initials = (n) => (n || '?').split(' ').filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase();

function toast(msg, kind = '') {
  const t = $('#toast');
  t.textContent = msg;
  t.className = 'toast ' + kind;
  clearTimeout(t._h);
  t._h = setTimeout(() => t.classList.add('hidden'), 3200);
}

async function api(path, opts = {}) {
  const o = { headers: { 'Content-Type': 'application/json' }, ...opts };
  if (S.token) o.headers.Authorization = 'Bearer ' + S.token;
  const res = await fetch('/api/' + path, o);
  const txt = await res.text();
  let data;
  try { data = txt ? JSON.parse(txt) : {}; } catch { data = { error: txt }; }
  if (!res.ok) {
    if (res.status === 401 && !String(path).startsWith('auth/login')) { logout(); }
    const err = new Error(data.error || ('HTTP ' + res.status));
    err.status = res.status; err.data = data;
    throw err;
  }
  return data;
}

/* ---------------------------------------------------------------- icons */
const ICONS = {
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  database: 'M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3zM4 9c0 1.7 3.6 3 8 3s8-1.3 8-3v3c0 1.7-3.6 3-8 3s-8-1.3-8-3zm0 6c0 1.7 3.6 3 8 3s8-1.3 8-3v3c0 1.7-3.6 3-8 3s-8-1.3-8-3z',
  'book-open': 'M12 6c-2-1.5-4.5-2-8-2v14c3.5 0 6 .5 8 2 2-1.5 4.5-2 8-2V4c-3.5 0-6 .5-8 2zM4 18V6c2.5 0 4.5.4 6 1.3V19c-1.5-.9-3.5-1.3-6-1.3z',
  dollar: 'M12 2v20M17 6.5C17 4.6 14.8 3.5 12 3.5S7 4.6 7 6.5s2 2.7 5 3.3 5 1.4 5 3.3-2.2 3-5 3-5-1.1-5-3',
  users: 'M9 11a4 4 0 100-8 4 4 0 000 8zm0 2c-3.9 0-7 2-7 4.5V21h14v-3.5c0-2.5-3.1-4.5-7-4.5zm8-2a3 3 0 100-6 3 3 0 000 6zm1 2c-.6 0-1.2.1-1.7.2 1.6 1.1 2.7 2.6 2.7 4.3V21h4v-3c0-2.2-2.2-4-5-4z',
  box: 'M12 2l9 5v10l-9 5-9-5V7zM3.3 7L12 11.7 20.7 7M12 11.7V22',
  funnel: 'M3 4h18l-7 8v6l-4 2v-8z',
  edit: 'M4 20h4l10-10-4-4L4 16zM14 4l4 4',
  'user-group': 'M7 10a3 3 0 100-6 3 3 0 000 6zm10 0a3 3 0 100-6 3 3 0 000 6zM1 20v-2c0-2.2 2.7-4 6-4s6 1.8 6 4v2zm14 0v-2c0-1-.4-2-1.2-2.8 3.2.1 6.2 1.6 6.2 3.8v1z',
  badge: 'M12 2l3 2 3.5.5.5 3.5L21 12l-2 4-1 3.5-3.5.5L12 22l-2.5-2L6 19.5 5 16l-2-4 2-4-.5-3.5L8 4zM9.5 12l2 2 3.5-4',
  door: 'M4 3h12v18H4zM16 12h4M9 12h.01',
  stack: 'M12 2l9 4.5-9 4.5-9-4.5zM3 12l9 4.5 9-4.5M3 17l9 4.5 9-4.5',
  shield: 'M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z',
  'check-square': 'M4 4h16v16H4zM8 12l3 3 5-6',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  book: 'M5 3h13a2 2 0 012 2v16H7a2 2 0 01-2-2zM19 17H7',
  'file-text': 'M6 2h8l4 4v16H6zM14 2v5h4M9 12h6M9 16h6',
  award: 'M12 2a6 6 0 100 12 6 6 0 000-12zM8.5 13.5L7 22l5-2.5L17 22l-1.5-8.5',
  receipt: 'M5 2h14v20l-3-2-2 2-2-2-2 2-2-2-3 2zM9 7h6M9 11h6M9 15h4',
  wallet: 'M3 6h16a2 2 0 012 2v10a2 2 0 01-2 2H3zM3 6V4h14M17 12h.01',
  'arrow-up-circle': 'M12 2a10 10 0 100 20 10 10 0 000-20zM12 16V8M8 12l4-4 4 4',
  list: 'M4 6h16M4 12h16M4 18h16',
  target: 'M12 2a10 10 0 100 20 10 10 0 000-20zM12 7a5 5 0 100 10 5 5 0 000-10zM12 11a1 1 0 100 2 1 1 0 000-2',
  truck: 'M2 6h11v10H2zM13 9h4l4 4v3h-8zM6 19a2 2 0 100-4 2 2 0 000 4zM18 19a2 2 0 100-4 2 2 0 000 4z',
  banknote: 'M2 6h20v12H2zM12 12a2.5 2.5 0 100-5 2.5 2.5 0 000 5zM5 9v6M19 9v6',
  calendar: 'M4 5h16v16H4zM4 10h16M8 2v4M16 2v4',
  clock: 'M12 2a10 10 0 100 20 10 10 0 000-20zM12 6v6l4 2',
  activity: 'M2 12h4l3-7 4 14 3-7h6',
  repeat: 'M4 8h13l-3-3M20 16H7l3 3',
  home: 'M3 11l9-8 9 8v10H3z',
  megaphone: 'M3 11l14-6v14L3 13zM17 8a4 4 0 010 8M6 13v6',
  bell: 'M12 3a6 6 0 00-6 6v5l-2 3h16l-2-3V9a6 6 0 00-6-6zM10 20a2 2 0 004 0',
  layout: 'M3 3h18v18H3zM3 9h18M9 21V9',
};

function icon(name, size = 16) {
  const p = ICONS[name] || ICONS.grid;
  return `<svg class="ic" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none"
    stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${p}"/></svg>`;
}

/* ---------------------------------------------------------------- auth */
$('#loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = e.target;
  $('#loginErr').textContent = '';
  const payload = { username: f.username.value, password: f.password.value };
  if (f.code && f.code.value.trim()) payload.code = f.code.value.trim();
  try {
    const r = await api('auth/login', { method: 'POST', body: JSON.stringify(payload) });
    S.token = r.token;
    STORE.set('sims_token', r.token);
    await boot();
    if (r.must_change_pw) {
      toast('Demi keamanan, ganti kata sandi Anda sekarang.', '');
      openPasswordModal(true);
    }
  } catch (err) {
    if (err.status === 428) {
      $('#codeWrap').classList.remove('hidden');
      if (f.code) f.code.focus();
    }
    $('#loginErr').textContent = err.message;
  }
});

$$('.demo-grid button').forEach(b => b.addEventListener('click', () => {
  $('#loginForm').username.value = b.dataset.u;
  $('#loginForm').password.value = 'Almultazam2027!';
}));

$('#logout').addEventListener('click', logout);
$('#pwBtn') && $('#pwBtn').addEventListener('click', openPasswordModal);
$('#menuBtn') && $('#menuBtn').addEventListener('click', () =>
  document.querySelector('.sidebar').classList.toggle('open'));
document.addEventListener('click', (e) => {
  const sb = document.querySelector('.sidebar');
  if (sb && sb.classList.contains('open') && !e.target.closest('.sidebar') && !e.target.closest('#menuBtn'))
    sb.classList.remove('open');
});

function logout() {
  if (S.token) api('auth/logout', { method: 'POST' }).catch(() => { });
  S.token = null;
  STORE.del('sims_token');
  $('#app').classList.add('hidden');
  $('#login').classList.remove('hidden');
}

/* ---------------------------------------------------------------- boot + nav */
async function boot() {
  if (!S.token) S.token = STORE.get('sims_token');
  if (!S.token) return;
  let meta;
  try { meta = await api('me'); } catch { return; }
  S.meta = meta;
  $('#login').classList.add('hidden');
  $('#app').classList.remove('hidden');
  $('#uName').textContent = meta.user.full_name;
  $('#uRole').textContent = '@' + meta.user.username + ' · ' + meta.role_label;
  $('#avatar').textContent = initials(meta.user.full_name);
  try { S.laporan = (await api('laporan/daftar')).laporan || []; } catch { S.laporan = []; }
  renderNav();
  route();
}

function renderNav() {
  const nav = $('#nav');
  let html = '';
  S.meta.modules.forEach(m => {
    if (m.key === 'dashboard') {
      html += `<div class="nav-group"><button class="nav-item" data-nav="dashboard">${icon('grid')} Dashboard</button></div>`;
      return;
    }
    html += `<div class="nav-group"><span>${esc(m.label)}</span>`;
    m.res.forEach(rk => {
      const r = S.meta.resources[rk];
      html += `<div class="nav-sub"><button class="nav-item" data-nav="r/${rk}">${icon(r ? RESICON(rk) : 'grid', 14)} ${esc(r ? r.label : rk)}</button></div>`;
    });
    if (m.key === 'akademik')
      html += `<div class="nav-sub"><button class="nav-item" data-nav="rapor-kelas">${icon('award', 14)} Rapor Kelas</button></div>`;
    if (m.key === 'cms') {
      html += `<div class="nav-sub"><button class="nav-item" data-nav="situs">${icon('layout', 14)} Pengaturan Website</button></div>`;
      html += `<div class="nav-sub"><a class="nav-item" href="/kiosk" target="_blank" style="text-decoration:none">${icon('megaphone', 14)} Kiosk (layar lobi) ↗</a></div>`;
      html += `<div class="nav-sub"><button class="nav-item" data-nav="sebaran">${icon('bell', 14)} Sebaran Pengumuman</button></div>`;
      html += `<div class="nav-sub"><a class="nav-item" href="/ustadzah" target="_blank" style="text-decoration:none">${icon('users', 14)} Halaman Ustadzah ↗</a></div>`;
      html += `<div class="nav-sub"><a class="nav-item" href="/rencana" target="_blank" style="text-decoration:none">${icon('file-text', 14)} Halaman Rencana Sekolah ↗</a></div>`;
      html += `<div class="nav-sub"><button class="nav-item" data-nav="wa/antrean">${icon('megaphone', 14)} Antrean WhatsApp</button></div>`;
    }
    if (m.key === 'perpustakaan')
      html += `<div class="nav-sub"><button class="nav-item" data-nav="rekap/perpustakaan">${icon('chart', 14)} Ringkasan Pustaka</button></div>`;
    if (m.key === 'kantin')
      html += `<div class="nav-sub"><button class="nav-item" data-nav="rekap/kantin">${icon('chart', 14)} Ringkasan Kantin</button></div>`;
    if (m.key === 'keuangan')
      html += `<div class="nav-sub"><button class="nav-item" data-nav="akuntansi">${icon('list', 14)} Akuntansi (Jurnal & Neraca)</button></div>`;
    html += `</div>`;
  });

  // ---- grup Laporan: semua laporan yang boleh dibuka peran ini (katalog dari server)
  const lap = S.laporan || [];
  if (lap.length) {
    const modulUrut = ['Akademik', 'Keuangan', 'SDM', 'Operasional', 'Dokumen'];
    html += `<div class="nav-group"><span>Laporan</span>`;
    html += `<div class="nav-sub"><button class="nav-item" data-nav="laporan">${icon('chart', 14)} Pusat Laporan</button></div>`;
    modulUrut.forEach(md => {
      const isi = lap.filter(x => x.modul === md);
      if (!isi.length) return;
      html += `<div class="nav-mod">${esc(md)} <span class="nav-count">${isi.length}</span></div>`;
      isi.forEach(x => {
        html += `<div class="nav-sub"><button class="nav-item" data-nav="laporan/${x.kode}" title="${esc(x.keterangan)}">${icon('file-text', 13)} ${esc(x.nama)}</button></div>`;
      });
    });
    html += `</div>`;
  }

  const role = S.meta.user.role;
  if (['orang_tua', 'super_admin', 'kepala_sekolah', 'akademik', 'bendahara'].includes(role)) {
    html += `<div class="nav-group"><span>Portal</span>
      <div class="nav-sub"><button class="nav-item" data-nav="portal">${icon('home', 14)} Portal Wali Murid</button></div></div>`;
  }
  if (['super_admin', 'kepala_sekolah'].includes(role)) {
    html += `<div class="nav-group"><span>Sistem</span>`;
    html += `<div class="nav-sub"><button class="nav-item" data-nav="pengaturan">${icon('layout', 14)} Pengaturan</button></div>`;
    if (role === 'super_admin')
      html += `<div class="nav-sub"><button class="nav-item" data-nav="audit">${icon('shield', 14)} Audit Log</button></div>`;
    html += `<div class="nav-sub"><button class="nav-item" data-nav="sistem">${icon('database', 14)} Sistem & Backup</button></div>`;
    html += `</div>`;
  }
  nav.innerHTML = html;
  $$('.nav-item', nav).forEach(b => b.addEventListener('click', () => go(b.dataset.nav)));
}

const RES_ICON = {
  students: 'users', guardians: 'user-group', employees: 'badge', classes: 'door', programs: 'stack',
  users: 'shield', attendance: 'check-square', assessments: 'chart', tahfidz: 'book',
  lesson_plans: 'file-text', report_cards: 'award', invoices: 'receipt', payments: 'wallet',
  expenses: 'arrow-up-circle', accounts: 'list', budgets: 'target', vendors: 'truck',
  payrolls: 'banknote', leave_requests: 'calendar', employee_attendance: 'clock',
  employee_kpi: 'activity', items: 'box', stock_moves: 'repeat', assets: 'home',
  leads: 'funnel', campaigns: 'megaphone', posts: 'edit', pages: 'layout',
  announcements: 'bell', events: 'calendar',
  books: 'book', book_loans: 'repeat', canteen_products: 'box', canteen_sales: 'wallet',
  wallet_txns: 'banknote', payment_requests: 'receipt', wa_outbox: 'bell',
};
const RESICON = (k) => RES_ICON[k] || 'grid';

function go(v) { location.hash = '#' + v; }

window.addEventListener('hashchange', route);

function route() {
  if (!S.meta) return;
  const def = S.meta.user.role === 'orang_tua' ? 'portal' : 'dashboard';
  const h = location.hash.replace(/^#/, '') || def;
  const parts = h.split('/');
  $$('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.nav === h));
  if (parts[0] === 'r') {
    const rk = parts[1];
    const r = S.meta.resources[rk];
    $('#crumbMod').textContent = (S.meta.modules.find(m => m.res.includes(rk)) || {}).label || 'Data';
    $('#crumbView').textContent = r ? r.label : rk;
    renderResource(rk);
  } else if (h === 'biaya') {
    $('#crumbMod').textContent = 'Keuangan & Akuntansi';
    $('#crumbView').textContent = 'Konsistensi Biaya';
    renderBiaya();
  } else if (h === 'sebaran') {
    $('#crumbMod').textContent = 'CMS & Komunikasi';
    $('#crumbView').textContent = 'Sebaran Pengumuman';
    renderSebaran();
  } else if (h === 'situs') {
    $('#crumbMod').textContent = 'CMS & Komunikasi';
    $('#crumbView').textContent = 'Pengaturan Website';
    renderSitus();
  } else if (h === 'akuntansi') {
    $('#crumbMod').textContent = 'Keuangan & Akuntansi';
    $('#crumbView').textContent = 'Akuntansi';
    renderAkuntansi();
  } else if (h === 'sosialisasi') {
    $('#crumbMod').textContent = 'Dokumen & Kurikulum';
    $('#crumbView').textContent = 'Sosialisasi Dokumen';
    renderSosialisasi();
  } else if (h === 'tinjauan') {
    $('#crumbMod').textContent = 'Dokumen & Kurikulum';
    $('#crumbView').textContent = 'Pengingat Tinjauan';
    renderTinjauan();
  } else if (h === 'kesehatan') {
    $('#crumbMod').textContent = 'Dokumen & Kurikulum';
    $('#crumbView').textContent = 'Pemeriksa Dokumen';
    renderKesehatan();
  } else if (parts[0] === 'dok') {
    $('#crumbMod').textContent = 'Dokumen & Kurikulum';
    $('#crumbView').textContent = 'Dasbor Dokumen';
    renderDokumen(parts[1] || '');
  } else if (parts[0] === 'student') {
    $('#crumbMod').textContent = 'Master Data';
    $('#crumbView').textContent = 'Profil Murid';
    renderStudent(parts[1]);
  } else if (parts[0] === 'portal') {
    $('#crumbMod').textContent = 'Portal';
    $('#crumbView').textContent = 'Wali Murid';
    renderPortal();
  } else if (parts[0] === 'pengaturan') {
    $('#crumbMod').textContent = 'Sistem';
    $('#crumbView').textContent = 'Pengaturan';
    renderSettings();
  } else if (parts[0] === 'audit') {
    $('#crumbMod').textContent = 'Sistem';
    $('#crumbView').textContent = 'Audit Log';
    renderAudit();
  } else if (parts[0] === 'sistem') {
    $('#crumbMod').textContent = 'Sistem';
    $('#crumbView').textContent = 'Sistem & Backup';
    renderSystem();
  } else if (parts[0] === 'rapor') {
    $('#crumbMod').textContent = 'Akademik';
    $('#crumbView').textContent = 'Rapor';
    renderRapor(parts[1], parts[2]);
  } else if (parts[0] === 'rapor-kelas') {
    $('#crumbMod').textContent = 'Akademik';
    $('#crumbView').textContent = 'Rapor Kelas';
    renderRaporKelas(parts[1], parts[2]);
  } else if (parts[0] === 'wa') {
    $('#crumbMod').textContent = 'CMS & Komunikasi';
    $('#crumbView').textContent = 'Antrean WhatsApp';
    renderWAQueue();
  } else if (parts[0] === 'rekap') {
    $('#crumbMod').textContent = parts[1] === 'kantin' ? 'Kantin & Saldo' : 'Perpustakaan';
    $('#crumbView').textContent = 'Ringkasan';
    if (parts[1] === 'kantin') renderCanteen(); else renderLibrary();
  } else if (parts[0] === 'laporan') {
    const katalog = S.laporan || [];
    const kode = parts[1];
    const item = katalog.find(x => x.kode === kode);
    $('#crumbMod').textContent = 'Laporan';
    if (!kode) {
      $('#crumbView').textContent = 'Pusat Laporan';
      renderLaporanIndex();
    } else if (item || kode === 'keuangan' || kode === 'sdm') {
      if (!item) {           // tautan lama #laporan/keuangan & #laporan/sdm
        $('#crumbView').textContent = 'Pusat Laporan';
        renderLaporanIndex(kode);
      } else {
        $('#crumbView').textContent = item.nama;
        renderLaporan(kode);
      }
    } else {
      $('#crumbView').textContent = 'Pusat Laporan';
      renderLaporanIndex();
    }
  } else {
    $('#crumbMod').textContent = 'Dashboard';
    $('#crumbView').textContent = 'Ringkasan';
    renderDash();
  }
}

/* ---------------------------------------------------------------- charts */
function svgEl(w, h, inner, cls = 'chart') {
  return `<svg class="${cls}" viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet">${inner}</svg>`;
}

function groupedBars(data, kA, kB, labelKey, colorA = '#0f4d3a', colorB = '#c9a227') {
  const W = 620, H = 220, pl = 46, pb = 26, pt = 12, pr = 10;
  const max = Math.max(1, ...data.map(d => Math.max(d[kA] || 0, d[kB] || 0)));
  const iw = W - pl - pr, ih = H - pt - pb;
  const step = iw / Math.max(1, data.length);
  const bw = Math.min(26, step / 3.2);
  let g = '';
  for (let i = 0; i <= 4; i++) {
    const y = pt + ih - (ih * i / 4);
    g += `<line x1="${pl}" y1="${y}" x2="${W - pr}" y2="${y}" stroke="#eeeee6" stroke-width="1"/>`;
    g += `<text class="axis" x="${pl - 7}" y="${y + 3}" text-anchor="end">${rpShort(max * i / 4).replace('Rp ', '')}</text>`;
  }
  data.forEach((d, i) => {
    const cx = pl + step * i + step / 2;
    const hA = ih * (d[kA] || 0) / max, hB = ih * (d[kB] || 0) / max;
    g += `<rect x="${cx - bw - 2}" y="${pt + ih - hA}" width="${bw}" height="${hA}" rx="3" fill="${colorA}"><title>${d[labelKey]}: ${rp(d[kA])}</title></rect>`;
    g += `<rect x="${cx + 2}" y="${pt + ih - hB}" width="${bw}" height="${hB}" rx="3" fill="${colorB}"><title>${d[labelKey]}: ${rp(d[kB])}</title></rect>`;
    g += `<text class="axis" x="${cx}" y="${H - 8}" text-anchor="middle">${esc(d[labelKey])}</text>`;
  });
  return svgEl(W, H, g);
}

function linePath(data, key, W, H, pl, pb, pt, pr, max) {
  const iw = W - pl - pr, ih = H - pt - pb;
  const pts = data.map((d, i) => [pl + (iw * i / Math.max(1, data.length - 1)), pt + ih - ih * (d[key] || 0) / max]);
  return { pts, path: pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ') };
}

function lineChart(data, labelKey, key, color = '#2b6cb0', maxOverride) {
  const W = 620, H = 190, pl = 34, pb = 24, pt = 12, pr = 10;
  const max = maxOverride || Math.max(1, ...data.map(d => d[key] || 0));
  let g = '';
  for (let i = 0; i <= 4; i++) {
    const y = pt + (H - pt - pb) - ((H - pt - pb) * i / 4);
    g += `<line x1="${pl}" y1="${y}" x2="${W - pr}" y2="${y}" stroke="#eeeee6"/>`;
    g += `<text class="axis" x="${pl - 5}" y="${y + 3}" text-anchor="end">${Math.round(max * i / 4)}</text>`;
  }
  const { pts, path } = linePath(data, key, W, H, pl, pb, pt, pr, max);
  g += `<path d="${path}" fill="none" stroke="${color}" stroke-width="2.2" stroke-linejoin="round"/>`;
  g += `<path d="${path} L ${pts[pts.length - 1]?.[0]} ${H - pb} L ${pts[0]?.[0]} ${H - pb} Z" fill="${color}" opacity=".07"/>`;
  pts.forEach((p, i) => {
    g += `<circle cx="${p[0]}" cy="${p[1]}" r="3" fill="#fff" stroke="${color}" stroke-width="2"><title>${esc(data[i][labelKey])}: ${data[i][key]}</title></circle>`;
  });
  const stepTxt = Math.ceil(data.length / 8);
  data.forEach((d, i) => {
    if (i % stepTxt === 0) g += `<text class="axis" x="${pts[i]?.[0]}" y="${H - 6}" text-anchor="middle">${esc(d[labelKey])}</text>`;
  });
  return svgEl(W, H, g);
}

function donut(data, labelKey, valKey, colors, centerLabel = '') {
  const W = 220, H = 200, cx = 96, cy = 100, r = 66, ir = 44;
  const total = data.reduce((a, b) => a + (b[valKey] || 0), 0) || 1;
  let a0 = -Math.PI / 2, g = '';
  data.forEach((d, i) => {
    const a1 = a0 + 2 * Math.PI * (d[valKey] || 0) / total;
    const large = a1 - a0 > Math.PI ? 1 : 0;
    const p = (rad, ang) => [cx + rad * Math.cos(ang), cy + rad * Math.sin(ang)];
    const [x0, y0] = p(r, a0), [x1, y1] = p(r, a1), [x2, y2] = p(ir, a1), [x3, y3] = p(ir, a0);
    g += `<path d="M${x0} ${y0} A${r} ${r} 0 ${large} 1 ${x1} ${y1} L${x2} ${y2} A${ir} ${ir} 0 ${large} 0 ${x3} ${y3} Z"
      fill="${colors[i % colors.length]}"><title>${esc(d[labelKey])}: ${nf.format(d[valKey])}</title></path>`;
    a0 = a1;
  });
  g += `<text x="${cx}" y="${cy - 2}" text-anchor="middle" style="font-size:19px;font-weight:750;fill:#16241f">${nf.format(total)}</text>`;
  g += `<text x="${cx}" y="${cy + 14}" text-anchor="middle" class="axis">${esc(centerLabel)}</text>`;
  let lg = '';
  data.forEach((d, i) => {
    lg += `<text x="${W - 4}" y="${28 + i * 17}" text-anchor="end" class="axis">${nf.format(d[valKey])} ${esc(d[labelKey])}</text>`;
    lg += `<rect x="${W - 100}" y="${21 + i * 17}" width="8" height="8" rx="2" fill="${colors[i % colors.length]}"/>`;
  });
  return svgEl(250, H, g + lg);
}

/* ---------------------------------------------------------------- dashboard */

/* ---------- Dasbor per dokumen (K1…P3) ---------- */


/* ---------- Konsistensi biaya: programs vs acuan P3 ---------- */
async function renderBiaya() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('finance/biaya'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const boleh = ['super_admin', 'kepala_sekolah', 'bendahara'].includes((S.meta.user || {}).role);
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const baris = d.program.map(p => {
    const banding = (k, label) => {
      const beda = p.selisih[k];
      if (!beda) return `<td class="num">${rp(beda === undefined ? p.acuan[k] : p.acuan[k])}</td>`;
      return `<td class="num" style="color:#b3261e;font-weight:600">${rp(beda.sekarang)}
              <div style="font-size:11px;font-weight:400;color:#5f7168">acuan ${rp(beda.acuan)}</div></td>`;
    };
    return `<tr>
      <td><b>${esc(p.code)}</b><div style="font-size:11.5px;color:#5f7168">${esc(p.name)}</div></td>
      ${banding('monthly_fee')}
      ${banding('entry_fee')}
      ${banding('reg_fee')}
      <td>${p.cocok ? '<span style="color:#1a6b52;font-weight:600">sama</span>'
                    : '<span style="color:#b3261e;font-weight:600">beda</span>'}</td>
    </tr>`;
  }).join('');

  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Konsistensi biaya</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Tarif di <b>Master Data → Program</b>
          dibandingkan dengan daftar biaya resmi <b>P3</b> (${esc(d.sumber || '')}).</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/programs">← Program</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/biaya_referensi">Tabel acuan</a>
        ${boleh && d.selisih_total ? `<button class="btn btn-primary" id="btnSelaras" style="width:auto;padding:8px 14px">Selaraskan dengan P3</button>` : ''}
      </div>
    </div>
  </div>
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Program', d.program.length, 'program aktif')}
    ${kpi('Program beda tarif', d.program_beda, 'perlu diselaraskan', d.program_beda ? 'gold' : '')}
    ${kpi('Angka beda', d.selisih_total, 'SPP / pangkal / formulir', d.selisih_total ? 'gold' : '')}
    ${kpi('Acuan', 'P3', 'diperiksa ' + esc(tgl(d.diperiksa)))}
  </div>
  <div class="card">
    <div class="card-head"><h3>Perbandingan tarif</h3><span class="count">${d.selisih_total} selisih</span></div>
    <div class="card-body" style="padding:0">
      <table><thead><tr><th>Program</th><th>SPP / bulan</th><th>Uang pangkal</th>
        <th>Biaya formulir</th><th>Status</th></tr></thead><tbody>${baris}</tbody></table>
    </div>
  </div>
  <div class="card" style="margin-top:16px">
    <div class="card-body" style="font-size:12.5px;color:#5f7168">
      <b style="color:#0f4d3a">Cara kerja penjagaan tarif:</b> setiap penyimpanan data program
      diperiksa terhadap acuan P3. Angka yang menyimpang akan <b>ditolak</b> (HTTP 422) beserta
      rincian selisihnya. Bila perubahan memang disengaja (mis. tarif tahun ajaran baru),
      kirim ulang dengan <code>_konfirmasi_biaya</code> dan <code>_alasan</code>; keduanya
      dicatat di audit log.
    </div>
  </div>`;

  const b = $('#btnSelaras');
  if (b) b.addEventListener('click', async () => {
    if (!confirm('Selaraskan seluruh tarif program dengan daftar biaya resmi P3?')) return;
    b.disabled = true; b.textContent = 'Menyelaraskan…';
    try {
      const r = await api('finance/biaya/selaraskan', { method: 'POST' });
      alert(`${r.diubah} angka diselaraskan dengan acuan P3.`);
      renderBiaya();
    } catch (e) { alert(e.message); b.disabled = false; b.textContent = 'Selaraskan dengan P3'; }
  });
}

/* ---------- Pengingat tinjauan dokumen (WhatsApp) ---------- */
async function renderTinjauan() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('dokumen/pengingat'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const lewat = d.dokumen.filter(x => x.lewat).length;
  const siap = d.dokumen.filter(x => x.sudah_diingatkan).length;
  const warna = x => x.lewat ? 'background:#fbe9e7;color:#8c2f1f'
    : (x.hari <= 7 ? 'background:var(--gold-soft);color:#7a5f10' : 'background:#e8f2ee;color:#0f4d3a');
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Pengingat tinjauan dokumen</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Dokumen dengan jadwal tinjau ulang
          dalam ${esc(String(d.ambang_hari))} hari ke depan (batas ${esc(tgl(d.batas))}) ·
          acuan tanggal sistem: ${esc(tgl(d.acuan))}</div>
      </div>
      <div style="display:flex;gap:8px">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#kesehatan">Pemeriksa dokumen</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#sosialisasi">Sosialisasi dokumen</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/documents">← Daftar dokumen</a>
        <button class="btn btn-primary" id="revBtn" style="width:auto;padding:8px 14px">Siapkan pengingat WA</button>
      </div>
    </div>
  </div>
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Dokumen jatuh tempo', d.jumlah, `dalam ${d.ambang_hari} hari ke depan`)}
    ${kpi('Sudah lewat jadwal', lewat, 'perlu tinjauan segera', lewat ? 'gold' : '')}
    ${kpi('Sudah diingatkan', siap, '7 hari terakhir', 'blue')}
    ${kpi('Siap dikirim', d.disiapkan, 'masuk antrean WA', d.disiapkan ? 'gold' : '')}
  </div>
  <div class="card" style="margin-bottom:16px">
    <div class="card-head"><h3>Dokumen yang perlu ditinjau</h3><span class="count">${d.jumlah} dokumen</span></div>
    <div class="card-body" style="padding:0">
      ${d.jumlah ? `<table><thead><tr><th>Dokumen</th><th>Jadwal tinjau</th><th>Status</th>
        <th>Penerima pengingat</th><th>Pengingat</th><th></th></tr></thead><tbody>
        ${d.dokumen.map(x => `<tr>
          <td><a href="#dok/${esc(x.kode)}" style="font-weight:600;color:#0f4d3a">${esc(x.kode)}</a>
            · ${esc(x.judul)}</td>
          <td>${esc(tgl(x.review_on))}</td>
          <td><span class="badge" style="${warna(x)}">${esc(x.waktu)}</span></td>
          <td>${x.penerima.length ? x.penerima.map(p => `${esc(p.nama)} <span style="color:#5f7168">(${esc(p.role)})</span>`).join('<br>')
            : '<span style="color:#8c2f1f">tidak ada nomor WA</span>'}</td>
          <td>${x.sudah_diingatkan ? '<span class="badge" style="background:#e8f2ee;color:#0f4d3a">sudah</span>'
            : '<span class="badge" style="background:#f1efe7;color:#5f7168">belum</span>'}</td>
          <td><button class="btn btn-outline" style="padding:4px 10px;font-size:11.5px"
            data-tinjau="${esc(x.kode)}">Tandai ditinjau</button></td>
        </tr>`).join('')}
      </tbody></table>` : '<div class="empty">Tidak ada dokumen yang jatuh tempo.</div>'}
    </div>
  </div>
  <div class="card" style="margin-bottom:16px">
    <div class="card-head"><h3>Riwayat tinjauan terakhir</h3>
      <span class="count">${(d.tinjauan || []).length} catatan</span></div>
    <div class="card-body" style="padding:0">
      ${(d.tinjauan || []).length ? `<table><thead><tr><th>Dokumen</th><th>Tanggal</th>
        <th>Peninjau</th><th>Versi</th><th>Tinjau ulang berikutnya</th><th>Catatan</th></tr></thead><tbody>
        ${d.tinjauan.map(t => `<tr>
          <td><a href="#dok/${esc(t.code)}" style="font-weight:600;color:#0f4d3a">${esc(t.code)}</a> · ${esc(t.title)}</td>
          <td>${esc(tgl((t.reviewed_at || '').slice(0, 10)))}</td>
          <td>${esc(t.reviewer_name || '—')}</td>
          <td>${esc(t.version_from)} → <b>${esc(t.version_to)}</b></td>
          <td>${esc(tgl(t.next_review_on))}</td>
          <td style="color:#5f7168">${esc(t.note || '')}</td></tr>`).join('')}
      </tbody></table>` : '<div class="empty">Belum ada tinjauan yang dicatat.</div>'}
    </div>
  </div>
  <div class="card"><div class="card-head"><h3>Cara kerja</h3></div><div class="card-body">
    <div style="font-size:12.5px;color:#22312b;line-height:1.7">
      1. Penjadwal SIMS menjalankan tugas <b>dokumen_review</b> setiap 24 jam (dan <b>wa_dispatch</b> setiap 5 menit).<br>
      2. Setiap dokumen diingatkan paling banyak sekali per 7 hari ke pemiliknya (kolom <i>owner</i>), memakai template <b>WA_REVIEW</b>.<br>
      3. Pesan masuk antrean <b>wa_outbox</b> berstatus <i>siap</i>; pada driver <i>manual</i> pesan dikirim tangan dari menu Integrasi.<br>
      4. Tombol <b>Siapkan pengingat WA</b> membuat antrean lebih awal tanpa menunggu penjadwal.<br>
      5. Setelah rapat tinjauan, tekan <b>Tandai ditinjau</b>: versi dokumen naik (1.0 → 1.1), jadwal
         tinjau ulang bergeser (bawaan 12 bulan), riwayat tercatat, dan pengingat WA yang belum
         terkirim otomatis dibatalkan.
    </div></div></div>`;
  $$('[data-tinjau]').forEach(el => el.addEventListener('click', () => tandaiTinjau(el.dataset.tinjau, renderTinjauan)));
  const b = $('#revBtn');
  if (b) b.addEventListener('click', async () => {
    b.disabled = true; b.textContent = 'Menyiapkan…';
    try {
      const r = await api('dokumen/pengingat', { method: 'POST' });
      alert(`${r.disiapkan} pengingat disiapkan, ${r.dilewati} dilewati (sudah diingatkan 7 hari terakhir).`);
      renderTinjauan();
    } catch (e) { alert(e.message); b.disabled = false; b.textContent = 'Siapkan pengingat WA'; }
  });
}

/* ---------- Tandai dokumen sudah ditinjau (menutup lingkaran pengingat) ---------- */
async function tandaiTinjau(kode, ulang) {
  const tglBaru = prompt(`Tanggal tinjau ulang berikutnya untuk ${kode} (YYYY-MM-DD).\n` +
    'Kosongkan untuk 1 tahun dari tanggal acuan sistem:', '');
  if (tglBaru === null) return;
  const catatan = prompt('Catatan tinjauan (opsional):', 'Tinjauan rutin — tidak ada perubahan isi');
  if (catatan === null) return;
  const isi = {};
  if (tglBaru.trim()) isi.next_review_on = tglBaru.trim();
  if (catatan.trim()) isi.catatan = catatan.trim();
  try {
    const r = await api(`dokumen/${encodeURIComponent(kode)}/tinjau`,
      { method: 'POST', body: JSON.stringify(isi) });
    alert(`${r.kode}: versi ${r.versi_lama} → ${r.versi_baru}, tinjau ulang ${tgl(r.tinjau_ulang)}.` +
      (r.antrean_wa_dibatalkan ? ` ${r.antrean_wa_dibatalkan} pengingat WA dibatalkan.` : ''));
    if (ulang) ulang();
  } catch (e) { alert(e.message); }
}

/* ---------- Sosialisasi dokumen (bukti baca) ---------- */
async function catatBaca(kode, ulang) {
  const catatan = prompt(`Catatan bukti baca ${kode} (opsional, mis. "rapat guru 30 Sep 2027"):`, '');
  if (catatan === null) return;
  try {
    const r = await api(`dokumen/${encodeURIComponent(kode)}/baca`,
      { method: 'POST', body: JSON.stringify(catatan.trim() ? { catatan: catatan.trim() } : {}) });
    alert(r.pesan + (r.dibaca !== undefined ? ` (${r.dibaca}/${r.target} pembaca, cakupan ${r.cakupan}%)` : ''));
    if (ulang) ulang();
  } catch (e) { alert(e.message); }
}

async function renderSosialisasi() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('dokumen/sosialisasi'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const me = (S.meta.user || {}), nama = me.full_name || '', peran = me.role || '';
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const bar = (p) => `<div style="display:flex;align-items:center;gap:8px;min-width:110px">
      <div style="flex:1;height:6px;background:#eee9dd;border-radius:4px;overflow:hidden">
        <div style="width:${p}%;height:100%;background:${p >= 80 ? '#1a6b52' : p >= 40 ? '#c9a227' : '#8c2f1f'}"></div>
      </div><span style="font-size:11.5px;color:#5f7168;width:34px;text-align:right">${p}%</span></div>`;
  // kewajiban milik pengguna yang sedang masuk
  const wajib = d.dokumen.filter(x => x.audiens.includes(peran) &&
    !x.dibaca_nama.some(b => b.nama === nama));
  const kewajiban = wajib.length ? `<table><thead><tr><th>Dokumen</th><th>Sasaran peran</th>
      <th>Sudah dibaca</th><th></th></tr></thead><tbody>
      ${wajib.map(x => `<tr>
        <td><a href="#dok/${esc(x.kode)}" style="font-weight:600;color:#0f4d3a">${esc(x.kode)}</a> · ${esc(x.judul)}</td>
        <td>${x.audiens.map(a => `<span style="font-size:11px;background:#eef3f1;color:#1a6b52;border-radius:999px;padding:1px 7px;margin-right:4px">${esc(a.replace(/_/g, ' '))}</span>`).join('')}</td>
        <td>${x.dibaca}/${x.target}</td>
        <td><button class="btn btn-primary" style="padding:4px 10px;font-size:11.5px" data-baca="${esc(x.kode)}">Saya sudah membaca</button></td>
      </tr>`).join('')}</tbody></table>`
    : `<div class="empty">Tidak ada kewajiban baca yang tersisa untuk peran <b>${esc(peran.replace(/_/g, ' '))}</b>.</div>`;
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Sosialisasi dokumen</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Bukti baca (document_reads) per dokumen dan
          per peran · acuan tanggal: ${esc(tgl(d.acuan))}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#kesehatan">Pemeriksa dokumen</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#tinjauan">Pengingat tinjauan</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/documents">← Daftar dokumen</a>
        <button class="btn btn-primary" id="mintaBtn" style="width:auto;padding:8px 14px">Kirim permintaan baca</button>
      </div>
    </div>
  </div>
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Kewajiban baca', d.ringkas.kewajiban, `${d.ringkas.dokumen} dokumen × peran sasaran`)}
    ${kpi('Sudah dibaca', d.ringkas.dibaca, 'catatan document_reads', 'blue')}
    ${kpi('Belum membaca', d.ringkas.belum, 'perlu ditindaklanjuti', d.ringkas.belum ? 'gold' : '')}
    ${kpi('Cakupan', d.ringkas.cakupan + '%', `${d.ringkas.tanpa_pembaca} dokumen tanpa pembaca`)}
  </div>
  <div class="card" style="margin-bottom:16px">
    <div class="card-head"><h3>Kewajiban baca saya</h3>
      <span class="count">${wajib.length} dokumen</span></div>
    <div class="card-body" style="padding:0">${kewajiban}</div>
  </div>
  <div class="card" style="margin-bottom:16px">
    <div class="card-head"><h3>Cakupan per dokumen</h3><span class="count">${d.dokumen.length} dokumen</span></div>
    <div class="card-body" style="padding:0"><table><thead><tr><th>Dokumen</th><th>Peran sasaran</th>
      <th>Dibaca</th><th>Cakupan</th><th>Belum membaca</th></tr></thead><tbody>
      ${d.dokumen.map(x => `<tr>
        <td><a href="#dok/${esc(x.kode)}" style="font-weight:600;color:#0f4d3a">${esc(x.kode)}</a> · ${esc(x.judul)}</td>
        <td style="font-size:11.5px;color:#5f7168">${x.audiens.map(a => esc(a.replace(/_/g, ' '))).join(', ')}</td>
        <td style="white-space:nowrap">${x.dibaca} / ${x.target}</td>
        <td>${bar(x.cakupan)}</td>
        <td style="font-size:11.5px;color:${x.belum ? '#8c2f1f' : '#5f7168'}">${
          x.belum_nama.length ? esc(x.belum_nama.slice(0, 3).join(', ')) + (x.belum_nama.length > 3 ? ` +${x.belum_nama.length - 3}` : '') : '— semua sudah'}</td>
      </tr>`).join('')}</tbody></table></div>
  </div>
  <div class="card"><div class="card-head"><h3>Cakupan per peran</h3></div>
    <div class="card-body" style="padding:0"><table><thead><tr><th>Peran</th><th>Orang</th>
      <th>Kewajiban</th><th>Dibaca</th><th>Sisa</th></tr></thead><tbody>
      ${d.per_peran.map(p => `<tr><td>${esc((p.role || '').replace(/_/g, ' '))}</td><td>${p.orang}</td>
        <td>${p.kewajiban}</td><td>${p.dibaca}</td>
        <td>${p.kewajiban - p.dibaca ? `<b style="color:#8c2f1f">${p.kewajiban - p.dibaca}</b>` : '—'}</td></tr>`).join('')}
    </tbody></table></div></div>`;
  $$('[data-baca]').forEach(el => el.addEventListener('click', () => catatBaca(el.dataset.baca, renderSosialisasi)));
  const mb = $('#mintaBtn');
  if (mb) mb.addEventListener('click', async () => {
    mb.disabled = true; mb.textContent = 'Menyiapkan…';
    try {
      const r = await api('dokumen/sosialisasi/permintaan', { method: 'POST' });
      alert(`${r.disiapkan} pesan WhatsApp disiapkan untuk ${r.pengguna} pengguna, ${r.dilewati} dilewati.`);
      renderSosialisasi();
    } catch (e) { alert(e.message); mb.disabled = false; mb.textContent = 'Kirim permintaan baca'; }
  });
}

/* ---------- Akuntansi: neraca saldo, jurnal umum, laba rugi ---------- */
async function renderAkuntansi() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let tb, jr, pl, det;
  try {
    [tb, jr, pl] = await Promise.all([
      api('finance/trial-balance'), api('finance/journals'),
      api('finance/pl?from=2027-01-01&to=2027-12-31')]);
  } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const rows = tb.rows || [];
  const jumlah = (arr, k) => arr.reduce((a, x) => a + (x[k] || 0), 0);
  const tipe = t => (t || '').toLowerCase();
  const aset = rows.filter(r => tipe(r.type) === 'aset');
  const pasiva = rows.filter(r => tipe(r.type) === 'kewajiban' || tipe(r.type) === 'ekuitas');
  const totalDebit = jumlah(rows, 'total_debit'), totalKredit = jumlah(rows, 'total_credit');
  const totalAset = aset.reduce((a, r) => a + (r.balance || 0), 0);
  // Saldo dipakai apa adanya (bukan nilai absolut): akun kontra seperti Prive
  // memang bersaldo debit dan harus MENGURANGI ekuitas, bukan menambah.
  const totalPasiva = pasiva.reduce((a, r) => a + (r.balance || 0), 0);
  const pendapatan = jumlah(pl.revenue || [], 'amount');
  const beban = jumlah(pl.expense || [], 'amount');
  const laba = pendapatan - beban;
  const seimbang = Math.abs(totalDebit - totalKredit) < 1;
  // Neraca seimbang bila Aset = Kewajiban + Ekuitas + laba berjalan
  // (laba belum ditutup ke ekuitas karena tahun buku masih berjalan).
  const selisihNeraca = totalAset - (totalPasiva + laba);
  const neracaCocok = Math.abs(selisihNeraca) < 1;
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const barisNeraca = (r) => `<tr>
      <td style="font-variant-numeric:tabular-nums;color:#5f7168">${esc(r.code)}</td>
      <td>${esc(r.name)}</td>
      <td style="text-transform:capitalize;color:#5f7168;font-size:11.5px">${esc(r.type)}</td>
      <td class="num" style="text-align:right">${nf.format(r.total_debit || 0)}</td>
      <td class="num" style="text-align:right">${nf.format(r.total_credit || 0)}</td>
      <td class="num" style="text-align:right;font-weight:650">${nf.format(Math.abs(r.balance || 0))}
        <span style="font-size:10.5px;color:#5f7168">${(r.balance || 0) < 0 ? 'K' : (r.normal_balance === 'K' ? 'K' : 'D')}</span></td></tr>`;
  const barisLR = (arr, warna) => arr.length ? arr.map(x => `<tr>
      <td style="color:#5f7168;font-variant-numeric:tabular-nums">${esc(x.code)}</td>
      <td>${esc(x.name)}</td>
      <td class="num" style="text-align:right">${nf.format(x.amount || 0)}</td></tr>`).join('')
    : `<tr><td colspan="3" style="color:#5f7168">Belum ada data.</td></tr>`;
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Akuntansi</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Neraca saldo, jurnal umum, dan laba rugi
          dari bagan akun (COA) · ${rows.length} akun · ${(jr || []).length} jurnal</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#laporan/keuangan">Laporan Keuangan</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#biaya">Konsistensi Biaya</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/accounts">Bagan Akun</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/expenses">Pengeluaran</a>
        <a class="btn btn-primary" style="width:auto;padding:8px 14px;text-decoration:none" href="#laporan/neraca-saldo">Cetak laporan</a>
      </div>
    </div>
  </div>
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Total Aset', rpShort(totalAset), `${aset.length} akun aset`)}
    ${kpi('Kewajiban + Ekuitas', rpShort(totalPasiva), `${pasiva.length} akun + laba ${rpShort(laba)} berjalan`, 'blue')}
    ${kpi('Pendapatan (YTD)', rpShort(pendapatan), '2027-01-01 s.d. 2027-12-31')}
    ${kpi('Laba Bersih', rpShort(laba), `Beban ${rpShort(beban)}`, laba >= 0 ? 'gold' : 'red')}
  </div>
  <div class="card" style="margin-bottom:16px;border-left:4px solid ${neracaCocok ? '#1a6b52' : '#b5482f'}">
    <div class="card-body" style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;font-size:12.5px">
      <b style="color:${neracaCocok ? '#0f4d3a' : '#b5482f'}">
        ${neracaCocok ? '✓ Neraca seimbang' : '✗ Neraca belum seimbang'}</b>
      <span style="color:#5f7168">Aset ${rp(totalAset)} = Kewajiban + Ekuitas ${rp(totalPasiva)}
        + laba berjalan ${rp(laba)}${neracaCocok ? '' : ' → selisih ' + rp(selisihNeraca)}</span>
      <span style="margin-left:auto;color:#5f7168;font-size:11.5px">
        Laba belum ditutup ke ekuitas karena tahun buku masih berjalan.</span>
    </div>
  </div>
  <div class="card" style="margin-bottom:16px">
    <div class="card-head"><h3>Neraca Saldo</h3>
      <span class="count">${seimbang ? 'D = K seimbang' : 'tidak seimbang: selisih ' + nf.format(totalDebit - totalKredit)}</span></div>
    <div class="card-body" style="padding:0"><table><thead><tr><th>Kode</th><th>Nama Akun</th><th>Tipe</th>
      <th style="text-align:right">Debit</th><th style="text-align:right">Kredit</th><th style="text-align:right">Saldo</th></tr></thead>
      <tbody>${rows.map(barisNeraca).join('')}</tbody>
      <tfoot><tr style="font-weight:700;background:#faf9f4">
        <td colspan="3">TOTAL</td>
        <td class="num" style="text-align:right">${nf.format(totalDebit)}</td>
        <td class="num" style="text-align:right">${nf.format(totalKredit)}</td>
        <td class="num" style="text-align:right">${seimbang ? '✓' : nf.format(totalDebit - totalKredit)}</td></tr></tfoot>
    </table></div>
  </div>
  <div class="grid g2" style="margin-bottom:16px">
    <div class="card"><div class="card-head"><h3>Pendapatan</h3><span class="count">${rpShort(pendapatan)}</span></div>
      <div class="card-body" style="padding:0"><table><thead><tr><th>Kode</th><th>Akun</th>
        <th style="text-align:right">Jumlah</th></tr></thead><tbody>${barisLR(pl.revenue || [])}</tbody></table></div></div>
    <div class="card"><div class="card-head"><h3>Beban</h3><span class="count">${rpShort(beban)}</span></div>
      <div class="card-body" style="padding:0"><table><thead><tr><th>Kode</th><th>Akun</th>
        <th style="text-align:right">Jumlah</th></tr></thead><tbody>${barisLR(pl.expense || [])}</tbody>
        <tfoot><tr style="font-weight:700;background:#faf9f4"><td colspan="2">Laba bersih</td>
          <td class="num" style="text-align:right">${nf.format(laba)}</td></tr></tfoot></table></div></div>
  </div>
  <div class="card">
    <div class="card-head"><h3>Jurnal Umum</h3><span class="count">${(jr || []).length} jurnal terakhir</span></div>
    <div class="card-body" style="padding:0"><table><thead><tr><th>No. Jurnal</th><th>Tanggal</th>
      <th>Keterangan</th><th>Sumber</th><th style="text-align:right">Debit</th>
      <th style="text-align:right">Kredit</th><th></th></tr></thead><tbody>
      ${(jr || []).map(j => `<tr>
        <td style="font-variant-numeric:tabular-nums;font-size:11.5px">${esc(j.journal_no)}</td>
        <td>${esc(tgl(j.date))}</td>
        <td>${esc(j.description || '')} <span style="color:#5f7168;font-size:11px">· ${j.lines} baris</span></td>
        <td><span class="badge" style="background:#eef3f1;color:#1a6b52">${esc(j.source || '—')}</span></td>
        <td class="num" style="text-align:right">${nf.format(j.total_debit || 0)}</td>
        <td class="num" style="text-align:right">${nf.format(j.total_credit || 0)}</td>
        <td><button class="btn btn-outline" style="padding:3px 9px;font-size:11px" data-jurnal="${j.id}">Rincian</button></td>
      </tr>`).join('') || '<tr><td colspan="7" class="empty">Belum ada jurnal.</td></tr>'}
    </tbody></table><div id="jurnalDet" style="padding:0"></div></div>
  </div>`;
  $$('[data-jurnal]').forEach(el => el.addEventListener('click', async () => {
    const box = $('#jurnalDet');
    box.innerHTML = '<div class="spinner" style="padding:16px"></div>';
    try {
      const dj = await api('finance/journal?id=' + el.dataset.jurnal);
      const h = dj.header || {};
      box.innerHTML = `<div style="padding:12px 14px;border-top:2px solid #e2ded4;background:#fbfaf6">
        <div style="font-weight:700;font-size:13px;color:#0f4d3a;margin-bottom:6px">
          ${esc(h.journal_no || '')} · ${esc(tgl(h.date))} — ${esc(h.description || '')}</div>
        <table><thead><tr><th>Kode</th><th>Akun</th><th>Keterangan</th>
          <th style="text-align:right">Debit</th><th style="text-align:right">Kredit</th></tr></thead><tbody>
          ${(dj.lines || []).map(l => `<tr><td style="color:#5f7168">${esc(l.code)}</td><td>${esc(l.name)}</td>
            <td style="color:#5f7168;font-size:11.5px">${esc(l.description || l.note || '')}</td>
            <td class="num" style="text-align:right">${l.debit ? nf.format(l.debit) : ''}</td>
            <td class="num" style="text-align:right">${l.credit ? nf.format(l.credit) : ''}</td></tr>`).join('')}
        </tbody></table></div>`;
    } catch (e) { box.innerHTML = `<div class="empty" style="padding:14px">${esc(e.message)}</div>`; }
  }));
}

/* ---------- CMS: pengaturan website sekolah ---------- */
async function renderSitus() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('situs/pengaturan'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const boleh = ['super_admin', 'kepala_sekolah', 'akademik'].includes((S.meta.user || {}).role);
  const input = (f) => f.maks <= 3
    ? `<input data-key="${esc(f.key)}" value="${esc(f.value)}" style="max-width:90px">
       <span style="font-size:11px;color:#5f7168">${esc(f.maks === 1 ? 'isi 1 (aktif) atau 0' : 'detik')}</span>`
    : f.maks <= 80
      ? `<input data-key="${esc(f.key)}" value="${esc(f.value)}">`
      : `<textarea data-key="${esc(f.key)}" rows="${f.maks > 300 ? 4 : 2}">${esc(f.value)}</textarea>`;
  const grup = (judul, ket, arr) => `<div class="card" style="margin-bottom:16px">
      <div class="card-head"><h3>${esc(judul)}</h3><span class="count">${arr.length} kolom</span></div>
      <div class="card-body">
        <div style="font-size:11.5px;color:#5f7168;margin-bottom:10px">${esc(ket)}</div>
        ${arr.map(f => `<label style="display:block;margin-bottom:10px">
          <span style="font-size:11.5px;color:#5f7168;display:block;margin-bottom:3px">${esc(f.label)}</span>
          ${input(f)}</label>`).join('')}
      </div></div>`;
  const web = d.web, ambil = k => (web.find(x => x.key === k) || {}).value || '';
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Pengaturan Website & Kiosk</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Isi halaman situs sekolah dan layar
          kiosk · acuan ${esc(tgl(d.acuan))}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/pages">Halaman Website</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/announcements">Pengumuman</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/events">Agenda</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="/kiosk" target="_blank">Buka Kiosk ↗</a>
        ${boleh ? '<button class="btn btn-primary" id="simpanSitus" style="width:auto;padding:8px 14px">Simpan</button>' : ''}
      </div>
    </div>
  </div>
  <div class="grid g2" style="margin-bottom:16px;align-items:start">
    <div>
      ${grup('Identitas sekolah', 'Dipakai di kop dokumen, kuitansi, dan situs publik.',
        d.identitas.map(f => ({ key: f.key, label: f.label, value: f.value,
          maks: f.key === 'school_name' ? 80 : 200 })))}
      ${grup('Beranda & PPDB', 'Teks utama halaman depan situs.',
        web.filter(f => ['web_hero_judul', 'web_hero_sub', 'web_cta_teks', 'web_ppdb_status',
                         'web_ppdb_info', 'web_jam'].includes(f.key)))}
      ${grup('Sambutan kepala sekolah', 'Tampil di beranda situs.',
        web.filter(f => ['web_kepsek_nama', 'web_kepsek_sambutan'].includes(f.key)))}
    </div>
    <div>
      <div class="card" style="margin-bottom:16px">
        <div class="card-head"><h3>Pratinjau beranda</h3><span class="count">situs publik</span></div>
        <div class="card-body" style="background:#0f4d3a;color:#fdfbf6;border-radius:12px;padding:18px">
          <div style="font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#c9a227">
            ${esc((d.identitas.find(x => x.key === 'school_short') || {}).value || '')}</div>
          <div style="font-size:20px;font-weight:800;line-height:1.2;margin:6px 0 8px">
            ${esc(ambil('web_hero_judul'))}</div>
          <div style="font-size:12.5px;color:#e8f2ed;line-height:1.6">${esc(ambil('web_hero_sub'))}</div>
          <div style="margin-top:12px"><span style="background:#c9a227;color:#2a2205;font-weight:700;
            border-radius:999px;padding:7px 14px;font-size:12px">${esc(ambil('web_cta_teks'))}</span></div>
          <div style="margin-top:12px;font-size:11.5px;color:#cfe3da">
            PPDB: <b>${esc(ambil('web_ppdb_status'))}</b> · ${esc(ambil('web_ppdb_info'))}</div>
        </div>
        <div class="card-body" style="border-top:1px solid #eef0ec">
          <div style="font-size:11.5px;color:#5f7168;margin-bottom:6px">Teks berjalan (kiosk):</div>
          <div style="background:#f7efd6;border-radius:8px;padding:8px 12px;font-size:12px;color:#7a5f10">
            ${esc(ambil('web_running_text'))}</div>
          <div style="font-size:11.5px;color:#5f7168;margin-top:10px">Sambutan:</div>
          <div style="font-size:12.5px;line-height:1.6;color:#33463d">${esc(ambil('web_kepsek_sambutan'))}
            <div style="margin-top:6px;font-size:11.5px;color:#5f7168">— ${esc(ambil('web_kepsek_nama'))}</div></div>
        </div>
      </div>
      ${grup('Teks berjalan & kiosk', 'Tampil pada layar kiosk di lobi sekolah.',
        web.filter(f => ['web_running_text', 'web_kiosk_judul', 'web_kiosk_aktif',
                         'web_kiosk_detik'].includes(f.key)))}
      ${grup('Media sosial', 'Tautan kanan bawah situs.', web.filter(f =>
        ['web_wa', 'web_instagram', 'web_facebook', 'web_youtube'].includes(f.key)))}
      <div class="card"><div class="card-head"><h3>Isi yang tayang</h3></div>
        <div class="card-body"><div class="list">
          <div class="li"><div class="t">Pengumuman terbit</div><div class="r"><b>${d.isi.jumlah.pengumuman}</b></div></div>
          <div class="li"><div class="t">Agenda mendatang</div><div class="r"><b>${d.isi.jumlah.agenda}</b></div></div>
          <div class="li"><div class="t">Artikel blog</div><div class="r"><b>${d.isi.jumlah.artikel}</b></div></div>
          <div class="li"><div class="t">Halaman website</div><div class="r"><b>${d.isi.jumlah.halaman}</b></div></div>
        </div>
        <div style="font-size:11.5px;color:#5f7168;margin-top:10px">API publik:
          <code>/api/public/situs</code> — dipakai situs & kiosk (tanpa login).</div>
        </div></div>
    </div>
  </div>`;
  const btn = $('#simpanSitus');
  if (btn) btn.addEventListener('click', async () => {
    const isi = {};
    $$('[data-key]', v).forEach(el => { isi[el.dataset.key] = el.value; });
    btn.disabled = true; btn.textContent = 'Menyimpan…';
    try {
      const r = await api('situs/pengaturan', { method: 'PUT', body: JSON.stringify(isi) });
      alert(`${r.diubah} kolom diperbarui${r.field.length ? ': ' + r.field.join(', ') : ''}.`);
      renderSitus();
    } catch (e) { alert(e.message); btn.disabled = false; btn.textContent = 'Simpan'; }
  });
}

/* ---------- Sebaran pengumuman (segmentasi & WhatsApp) ---------- */
async function renderSebaran() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('announcements/sebaran'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const boleh = ['super_admin', 'kepala_sekolah', 'akademik'].includes((S.meta.user || {}).role);
  const sasaranBadge = (x) => `<span class="badge" style="background:#eef3f1;color:#1a6b52">
      ${esc(String(x.sasaran || 'umum').replace(/_/g, ' '))}</span>`;
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Sebaran Pengumuman</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Pengumuman terbit, sasaran
          (semua wali / kelas tertentu), dan pengiriman WhatsApp ke wali murid · ${d.jumlah} pengumuman</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/announcements">Kelola pengumuman</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#situs">Pengaturan website</a>
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="/kiosk" target="_blank">Buka Kiosk ↗</a>
      </div>
    </div>
  </div>
  <div class="card"><div class="card-head"><h3>Daftar pengumuman</h3>
    <span class="count">${d.jumlah} baris</span></div>
    <div class="card-body" style="padding:0">
      ${d.pengumuman.length ? `<table><thead><tr><th>Judul</th><th>Terbit</th><th>Sasaran</th>
        <th>Wali</th><th>Status pesan WA</th><th>Status</th><th></th></tr></thead><tbody>
        ${d.pengumuman.map(x => `<tr>
          <td style="max-width:430px"><b>${esc(x.title)}</b>
            <div style="font-size:11.5px;color:#5f7168;margin-top:2px">${esc((x.body || '').slice(0, 110))}…</div></td>
          <td>${esc(tgl(x.publish_at))}</td>
          <td>${sasaranBadge(x)}</td>
          <td>${x.penerima} wali</td>
          <td>${x.wa_total
            ? `${x.wa_terkirim} terkirim · <b style="color:#b5841f">${x.wa_antre} di antrean</b>`
            : '<span style="color:#8a9a92">belum disiarkan</span>'}</td>
          <td>${x.status === 'terbit' ? '<span class="badge" style="background:#e8f2ee;color:#0f4d3a">terbit</span>'
            : `<span class="badge" style="background:#f1efe7;color:#5f7168">${esc(x.status)}</span>`}</td>
          <td>${x.audience === 'pegawai' && !x.class_id
            ? '<span style="font-size:11.5px;color:#8a9a92">khusus pegawai</span>'
            : (boleh && x.status === 'terbit'
              ? `<button class="btn btn-outline" style="padding:4px 10px;font-size:11.5px" data-sebar="${x.id}">Siarkan WA</button>`
              : '')}</td>
        </tr>`).join('')}</tbody></table>`
        : '<div class="empty">Belum ada pengumuman.</div>'}
    </div></div>
  <div class="card" style="margin-top:16px"><div class="card-head"><h3>Cara kerja</h3></div>
    <div class="card-body"><div style="font-size:12.5px;line-height:1.75;color:#22312b">
      1. Pengumuman dibuat di menu <b>Pengumuman</b>; isi kolom <i>audience</i> (<code>orang_tua</code>,
         <code>pegawai</code>, <code>umum</code>) dan bila perlu pilih <b>kelas</b> agar hanya wali kelas itu
         yang menerima.<br>
      2. Klik <b>Siarkan WA</b> → SIMS menyiapkan pesan templat <b>WA_PENGUMUMAN</b> untuk wali
         penanggung biaya (guardian <i>is_billing</i>), anti-duplikat 7 hari per nomor.<br>
      3. Pesan berstatus <i>siap</i> di antrean WhatsApp; pada driver <i>manual</i> dikirim tangan dari
         menu Integrasi.<br>
      4. Pengumuman juga tayang di <b>kiosk</b> dan <b>portal wali</b> (kecuali yang ditujukan khusus pegawai).
    </div></div></div>`;
  $$('[data-sebar]').forEach(el => el.addEventListener('click', async () => {
    el.disabled = true; el.textContent = 'Menyiapkan…';
    try {
      const r = await api(`announcements/${el.dataset.sebar}/siarkan`, { method: 'POST' });
      alert(`${r.judul}\n${r.disiapkan} pesan WhatsApp disiapkan untuk wali (${r.dilewati} dilewati).`);
      renderSebaran();
    } catch (e) { alert(e.message); el.disabled = false; el.textContent = 'Siarkan WA'; }
  }));
}

/* ---------- Pemeriksa kesehatan dokumen ---------- */
async function renderKesehatan() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('dokumen/kesehatan'); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const daftar = (judul, arr, render, ket) => `<div class="card" style="margin-bottom:16px">
      <div class="card-head"><h3>${esc(judul)}</h3><span class="count">${arr.length} temuan</span></div>
      <div class="card-body" style="padding:0">${ket ? `<div style="padding:9px 14px;font-size:12px;color:#5f7168">${ket}</div>` : ''}
        ${arr.length ? `<table><tbody>${arr.map(render).join('')}</tbody></table>`
                     : '<div style="padding:14px 16px;font-size:12.5px;color:#5f7168">'
                       + 'Bersih — tidak ada temuan.</div>'}</div></div>`;
  const sel = (kode, teks) => `<td><a href="#dok/${esc(kode)}" style="font-weight:600;color:#0f4d3a">${esc(kode)}</a></td><td>${esc(teks)}</td>`;
  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">Pemeriksa dokumen</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">Pemeriksaan otomatis atas perpustakaan
          dokumen · acuan tanggal sistem: ${esc(tgl(d.acuan))}</div>
      </div>
      <div style="display:flex;gap:8px"><a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#biaya">Konsistensi biaya</a>
      <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#tinjauan">Pengingat tinjauan</a>
      <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#sosialisasi">Sosialisasi dokumen</a>
      <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/documents">← Daftar dokumen</a>
      <a class="btn btn-primary" style="width:auto;padding:8px 14px;text-decoration:none" href="#laporan/sosialisasi-dokumen">Cetak rekap</a></div>
    </div>
  </div>
  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Dokumen', d.jumlah.dokumen, 'terdaftar')}
    ${kpi('Bagian rincian', d.jumlah.bagian, 'bab/lembar/sesi')}
    ${kpi('Catatan baca', d.jumlah.pembaca, 'bukti sosialisasi', 'blue')}
    ${kpi('Total temuan', d.temuan, 'perlu ditindaklanjuti', d.temuan ? 'gold' : '')}
  </div>
  ${daftar('Dokumen lewat jadwal tinjau ulang', d.lewat_tinjau,
      x => `<tr>${sel(x.code, x.title)}<td>${esc(tgl(x.review_on))}</td></tr>`,
      'Tanggal tinjau ulang sudah lewat dibandingkan acuan tanggal sistem.')}
  ${daftar('Dokumen belum punya rincian bagian', d.tanpa_bagian,
      x => `<tr>${sel(x.code, x.title)}</tr>`, 'Jalankan db/postgres/10_dokumen_rincian.sql.')}
  ${daftar('Dokumen belum pernah dibaca', d.tanpa_pembaca,
      x => `<tr>${sel(x.code, x.title)}</tr>`, 'Belum ada satu pun catatan baca (document_reads).')}
  ${daftar('Pemilik dokumen tidak termasuk audiens', d.pemilik_luar_audiens,
      x => `<tr>${sel(x.code, x.pemilik)}<td>${esc(x.audiens)}</td></tr>`) }
  ${daftar('Peran pada audiens tidak dikenal', d.peran_tak_dikenal,
      x => `<tr>${sel(x.code, x.peran.join(', '))}</tr>`)}
  <div class="card"><div class="card-head"><h3>Sebaran kategori</h3></div>
    <div class="card-body" style="padding:0"><table><tbody>
      ${d.kategori.map(k => `<tr><td>${esc(k.category)}</td><td class="num">${k.n} dokumen</td></tr>`).join('')}
    </tbody></table></div></div>`;
}

async function renderDokumen(kode) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('dokumen/' + encodeURIComponent(kode)); } catch (e) {
    v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  const dok = d.dokumen, r = d.ringkas;
  const kpi = (lbl, val, sub, cls = '') => `<div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${esc(lbl)}</div><div class="val">${val}</div><div class="sub">${sub}</div></div>`;
  const chip = (t) => `<span style="display:inline-block;background:#eef3f1;border:1px solid #d8e6df;
      border-radius:999px;padding:2px 9px;margin:0 5px 4px 0;font-size:11.5px;color:#1a6b52">${esc(t)}</span>`;
  const peranLabel = (x) => (x || '').replace(/_/g, ' ');
  const bagian = d.bagian.length
    ? d.bagian.map(b => `<div style="padding:10px 0;border-bottom:1px solid #eef0ec">
        <div style="display:flex;gap:8px;align-items:baseline">
          <span style="background:#eef3f1;color:#1a6b52;border-radius:6px;padding:1px 7px;font-size:11px">${b.seq}</span>
          <b style="font-size:13px">${esc(b.title)}</b></div>
        ${b.detail ? `<div style="font-size:12px;color:#5f7168;margin-top:3px">${esc(b.detail)}</div>` : ''}
      </div>`).join('')
    : '<div class="empty">Rincian bab belum dimuat ke basis data ini.</div>';
  const belum = d.belum_baca.length
    ? d.belum_baca.map(u => `<tr><td>${esc(u.full_name)}</td><td>${esc(peranLabel(u.role))}</td></tr>`).join('')
    : '<tr><td colspan="2" style="color:#5f7168">Semua peran terkait sudah membaca.</td></tr>';
  const riwayat = d.dibaca.length
    ? d.dibaca.map(rw => `<tr><td>${esc(rw.full_name)}</td><td>${esc(peranLabel(rw.role))}</td>
        <td>${esc(tgl((rw.read_at || '').slice(0, 10)))}</td></tr>`).join('')
    : '<tr><td colspan="3" style="color:#5f7168">Belum ada catatan baca.</td></tr>';
  const terkait = d.terkait.map(t => `<a href="#dok/${esc(t.code)}" style="display:inline-block;margin:0 8px 8px 0;
      padding:6px 11px;border:1px solid #e2ded4;border-radius:9px;text-decoration:none;font-size:12px;color:#0f4d3a">
      ${esc(t.code)} — ${esc(t.title)}</a>`).join('');

  v.innerHTML = `
  <div class="card" style="padding:18px 20px;margin-bottom:16px">
    <div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">
      <span style="background:#c9a227;color:#2a2205;font-weight:800;border-radius:10px;padding:8px 12px">${esc(dok.code)}</span>
      <div style="flex:1;min-width:240px">
        <h2 style="margin:0;font-size:18px;color:#0f4d3a">${esc(dok.title)}</h2>
        <div style="font-size:12px;color:#5f7168;margin-top:4px">
          ${esc(dok.category)} · pemilik: ${esc(peranLabel(dok.owner_role))} · versi ${esc(dok.version)} ·
          status ${esc(dok.status)} · tinjau ulang ${esc(tgl(dok.review_on))}</div>
        <div style="margin-top:8px">${d.audiens.map(chip).join('')}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a class="btn btn-outline" style="width:auto;padding:8px 14px;text-decoration:none" href="#r/documents">← Daftar dokumen</a>
        <button class="btn btn-outline" id="dokTinjau" style="width:auto;padding:8px 14px">Tandai ditinjau</button>
        <button class="btn btn-outline" id="dokBaca" style="width:auto;padding:8px 14px">Saya sudah membaca</button>
        <button class="btn btn-primary" style="width:auto;padding:8px 14px" id="dokCetak">Cetak lembar kendali</button>
      </div>
    </div>
    ${dok.summary ? `<p style="font-size:13px;color:#33463d;margin:12px 0 0">${esc(dok.summary)}</p>` : ''}
    <div style="font-size:11.5px;color:#5f7168;margin-top:8px">Berkas: <code>${esc(dok.file_path)}</code></div>
  </div>

  <div class="grid g4" style="margin-bottom:16px">
    ${kpi('Bagian / bab', r.bagian, 'rincian isi dokumen')}
    ${kpi('Sudah dibaca', r.dibaca + ' / ' + r.target, 'pengguna sasaran', 'blue')}
    ${kpi('Belum membaca', Math.max(0, r.target - r.dibaca), 'perlu ditindaklanjuti', 'gold')}
    ${kpi('Dokumen terkait', r.terkait, 'kategori ' + esc(dok.category))}
  </div>

  <div class="grid g23">
    <div class="card">
      <div class="card-head"><h3>Isi dokumen per bab</h3><span class="count">${d.bagian.length} bagian</span></div>
      <div class="card-body" style="max-height:520px;overflow:auto">${bagian}</div>
    </div>
    <div>
      <div class="card" style="margin-bottom:16px">
        <div class="card-head"><h3>Belum membaca</h3><span class="count">${d.belum_baca.length} orang</span></div>
        <div class="card-body" style="padding:0"><table><tbody>${belum}</tbody></table></div>
      </div>
      <div class="card">
        <div class="card-head"><h3>Riwayat baca</h3><span class="count">${d.dibaca.length} catatan</span></div>
        <div class="card-body" style="padding:0"><table><tbody>${riwayat}</tbody></table></div>
      </div>
    </div>
  </div>

  <div class="card" style="margin-top:16px">
    <div class="card-head"><h3>Riwayat tinjauan</h3>
      <span class="count">${(d.tinjauan || []).length} catatan</span></div>
    <div class="card-body" style="padding:0">
      ${(d.tinjauan || []).length ? `<table><thead><tr><th>Tanggal</th><th>Peninjau</th>
        <th>Versi</th><th>Tinjau ulang berikutnya</th><th>Catatan</th></tr></thead><tbody>
        ${d.tinjauan.map(t => `<tr>
          <td>${esc(tgl((t.reviewed_at || '').slice(0, 10)))}</td>
          <td>${esc(t.reviewer_name || '—')}</td>
          <td>${esc(t.version_from)} → <b>${esc(t.version_to)}</b></td>
          <td>${esc(tgl(t.next_review_on))}</td>
          <td style="color:#5f7168">${esc(t.note || '')}</td></tr>`).join('')}
      </tbody></table>` : '<div class="empty">Belum ada tinjauan tercatat — gunakan tombol “Tandai ditinjau”.</div>'}
    </div>
  </div>

  <div class="card" style="margin-top:16px">
    <div class="card-head"><h3>Dokumen terkait</h3></div>
    <div class="card-body">${terkait || '<span style="color:#5f7168;font-size:12px">Tidak ada dokumen lain di kategori ini.</span>'}</div>
  </div>`;
  const tb = $('#dokTinjau');
  if (tb) tb.addEventListener('click', () => tandaiTinjau(dok.code, () => renderDokumen(dok.code)));
  const bb = $('#dokCetak') && $('#dokCetak').addEventListener('click', () => cetakDokumen(d));
  $('#dokBaca');
  if (bb) bb.addEventListener('click', () => catatBaca(dok.code, () => renderDokumen(dok.code)));
}

async function renderDash() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('dashboard'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  S.cache.dash = d;
  $('#refBadge').textContent = 'Data per ' + tgl(d.ref_date);

  const card = (lbl, val, sub, cls = '', ic = '') => `
    <div class="card kpi ${cls}"><div class="bar"></div>
      <div class="lbl">${ic ? icon(ic, 13) : ''}${esc(lbl)}</div>
      <div class="val">${val}</div>
      <div class="sub">${sub}</div>
    </div>`;

  const prog = d.students_by_program.map(p => ({ name: p.name, n: p.n }));
  const att = d.attendance_last || {};
  const revM = d.rev_exp_monthly;

  v.innerHTML = `
  <div class="grid g4">
    ${card('Murid Aktif', nf.format(d.students_total), `${d.students_by_class.length} kelas · rasio 1:${d.ratio}`, '', 'users')}
    ${card('Kehadiran Hari Terakhir', d.attendance_pct + '%', `${att.hadir || 0} hadir · ${att.sakit || 0} sakit · ${att.alpa || 0} alpa`, 'blue', 'check-square')}
    ${card('Piutang SPP', rpShort(d.receivable_total), `${d.receivable_count} tagihan · ${d.overdue_count} jatuh tempo`, 'red', 'receipt')}
    ${card('Surplus Tahun Berjalan', rpShort(d.surplus_ytd), `Pendapatan ${rpShort(d.revenue_ytd)} · Beban ${rpShort(d.expense_ytd)}`, 'gold', 'dollar')}
  </div>

  <div class="grid g4" style="margin-top:16px">
    ${card('Kas & Bank', rpShort(d.cash_total), d.cash.map(c => c.code).join(' · '), '', 'wallet')}
    ${card('Calon Murid Aktif', nf.format(d.leads_active), `dari ${d.leads_total} leads · konversi ${d.conversion_rate}%`, 'blue', 'funnel')}
    ${card('Pegawai Aktif', nf.format(d.employees_total), `Payroll ${d.payroll_last ? bulan(d.payroll_last.period) : '—'} · ${rpShort(d.payroll_last?.net || 0)}`, '', 'badge')}
    ${card('Stok di Bawah Minimum', nf.format(d.low_stock_count), `Nilai stok ${rpShort(d.stock_value)}`, d.low_stock_count ? 'red' : '', 'box')}
  </div>

  <div class="section-title">Keuangan</div>
  <div class="grid g23">
    <div class="card"><div class="card-head"><h3>Pendapatan vs Beban per Bulan</h3><small>jurnal terposting</small></div>
      <div class="card-body">
        ${groupedBars(revM.map(r => ({ lbl: bulan(r.period).split(' ')[0], revenue: r.revenue, expense: r.expense })), 'revenue', 'expense', 'lbl')}
        <div class="legend"><span><i style="background:#0f4d3a"></i>Pendapatan</span><span><i style="background:#c9a227"></i>Beban</span></div>
        <div class="list" style="margin-top:12px">
          <div class="li"><div class="t">Total pendapatan YTD</div><div class="r"><b>${rp(d.revenue_ytd)}</b></div></div>
          <div class="li"><div class="t">Total beban YTD</div><div class="r"><b>${rp(d.expense_ytd)}</b></div></div>
          <div class="li"><div class="t">Surplus</div><div class="r"><b style="color:#0f4d3a">${rp(d.surplus_ytd)}</b></div></div>
        </div>
      </div></div>
    <div class="card"><div class="card-head"><h3>Umur Piutang</h3><small>${d.receivable_count} tagihan</small></div>
      <div class="card-body">
        ${d.aging.length ? d.aging.map(a => `
          <div class="funnel-row"><div class="nm" style="width:118px;flex:0 0 118px">${esc(a.bucket)}</div>
          <div class="bar" style="width:${Math.max(6, 100 * a.amount / Math.max(1, d.receivable_total))}%;background:${a.bucket === 'Belum jatuh tempo' ? '#2f8a6b' : a.bucket === '1-30 hari' ? '#c9a227' : '#b5482f'}"></div>
          <div class="nv">${rpShort(a.amount)}</div></div>`).join('') : '<div class="empty">Tidak ada piutang</div>'}
        <div style="margin-top:14px" class="legend">Piutang tertinggi</div>
        <div class="list">${d.top_debtors.map(t => `<div class="li"><div><div class="t">${esc(t.student_name)}</div>
          <div class="s">${esc(t.program || '')} · ${t.invoices} tagihan</div></div>
          <div class="r">${rp(t.outstanding)}</div></div>`).join('')}</div>
      </div></div>
  </div>

  <div class="grid g3" style="margin-top:16px">
    <div class="card"><div class="card-head"><h3>Murid per Program</h3></div>
      <div class="card-body" style="display:grid;place-items:center">
        ${donut(prog, 'name', 'n', ['#0f4d3a', '#2f8a6b', '#c9a227'], 'murid aktif')}
      </div></div>
    <div class="card"><div class="card-head"><h3>Funnel PPDB</h3><small>${d.leads_total} leads</small></div>
      <div class="card-body">
        ${['baru','dihubungi','survei','trial','mendaftar','daftar_ulang','murid','batal'].map(st => {
          const row = d.funnel.find(f => f.stage === st) || { n: 0 };
          const max = Math.max(...d.funnel.map(f => f.n));
          return `<div class="funnel-row"><div class="nm">${st.replace('_',' ')}</div>
            <div class="bar" style="width:${Math.max(4, 100 * row.n / max)}%;background:${st==='murid'?'#0f4d3a':st==='batal'?'#b5482f':'#2f8a6b'}"></div>
            <div class="nv">${row.n}</div></div>`;
        }).join('')}
      </div></div>
    <div class="card"><div class="card-head"><h3>Tren Kehadiran</h3><small>20 hari terakhir</small></div>
      <div class="card-body">${lineChart(d.attendance_trend.map(a => ({ d: a.date.slice(8), pct: a.pct })), 'd', 'pct', '#2b6cb0', 100)}</div></div>
  </div>

  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="card-head"><h3>Pembayaran Terakhir</h3><small><a href="#r/payments" style="color:#2f8a6b">lihat semua</a></small></div>
      <div class="card-body"><div class="list">
        ${d.recent_payments.map(p => `<div class="li"><div><div class="t">${esc(p.student_name)}</div>
          <div class="s">${esc(p.receipt_no)} · ${tgl(p.date)} · ${esc(p.method)}</div></div>
          <div class="r">${rp(p.amount)}</div></div>`).join('') || '<div class="empty">Belum ada</div>'}
      </div></div></div>
    <div class="card"><div class="card-head"><h3>Calon Murid Prioritas</h3><small><a href="#r/leads" style="color:#2f8a6b">lihat semua</a></small></div>
      <div class="card-body"><div class="list">
        ${d.leads_hot.map(l => `<div class="li"><div><div class="t">${esc(l.child_name)}</div>
          <div class="s">${esc(l.parent_name)} · ${esc(l.source || '')}</div></div>
          <div class="r"><span class="badge b-gold">${esc(l.stage)}</span> ${l.score}</div></div>`).join('') || '<div class="empty">Belum ada</div>'}
      </div></div></div>
  </div>

  <div class="grid g3" style="margin-top:16px">
    <div class="card"><div class="card-head"><h3>Stok Menipis</h3></div><div class="card-body"><div class="list">
      ${d.low_stock.map(i => `<div class="li"><div><div class="t">${esc(i.name)}</div><div class="s">${esc(i.sku)}</div></div>
        <div class="r"><span class="badge b-red">${i.current_stock} ${esc(i.unit)}</span></div></div>`).join('') || '<div class="empty">Semua stok aman</div>'}
    </div></div></div>
    <div class="card"><div class="card-head"><h3>Agenda Terdekat</h3></div><div class="card-body"><div class="list">
      ${d.events_upcoming.map(e => `<div class="li"><div><div class="t">${esc(e.title)}</div><div class="s">${esc(e.type)} · ${esc(e.location || '')}</div></div>
        <div class="r">${tgl(e.date_start)}</div></div>`).join('') || '<div class="empty">Tidak ada agenda</div>'}
    </div></div></div>
    <div class="card"><div class="card-head"><h3>Akademik</h3></div><div class="card-body">
      <div class="list">
        <div class="li"><div class="t">Progres asesmen TP</div><div class="r"><b>${d.assess_progress}%</b></div></div>
        <div class="li"><div class="t">Setoran tahfidz bulan ini</div><div class="r"><b>${nf.format(d.tahfidz_month)}</b></div></div>
        <div class="li"><div class="t">Kehadiran pegawai bulan ini</div><div class="r"><b>${d.emp_attendance || 0}%</b></div></div>
        <div class="li"><div class="t">Izin menunggu persetujuan</div><div class="r"><b>${d.leave_pending}</b></div></div>
        <div class="li"><div class="t">Nilai aset tetap</div><div class="r"><b>${rpShort(d.asset_value)}</b></div></div>
      </div>
      <div class="legend" style="margin-top:10px">Capaian asesmen</div>
      <div class="list">${d.scale_dist.map(s => `<div class="li"><div class="t">${esc(s.scale)}</div>
        <div class="r">${nf.format(s.n)}</div></div>`).join('')}</div>
    </div></div>
  </div>

  <div class="card" style="margin-top:16px">
    <div class="card-head"><h3>Pintasan</h3><span class="count">menu cepat</span></div>
    <div class="card-body" style="display:flex;flex-wrap:wrap;gap:8px">
      ${[['akuntansi', 'Akuntansi (jurnal & neraca)', 'list'],
         ['laporan/keuangan', 'Laporan Keuangan', 'chart'],
         ['biaya', 'Konsistensi Biaya (P3)', 'check-square'],
         ['rapor-kelas', 'Rapor Kelas', 'award'],
         ['tinjauan', 'Pengingat Tinjauan Dokumen', 'calendar'],
         ['sosialisasi', 'Sosialisasi Dokumen', 'book'],
         ['pengaturan', 'Pengaturan Sistem', 'layout'],
         ['sistem', 'Sistem & Backup', 'database']]
        .filter(x => x[0] !== 'pengaturan' && x[0] !== 'sistem' || ['super_admin', 'kepala_sekolah'].includes(S.meta.user.role))
        .map(x => `<a class="btn btn-outline" style="width:auto;padding:8px 13px;text-decoration:none" href="#${x[0]}">${icon(x[2], 13)} ${esc(x[1])}</a>`).join('')}
    </div>
  </div>`;
}

/* ---------------------------------------------------------------- resource table */
const QS = { q: '', page: 1, size: 25, sort: '', dir: '' };

async function renderResource(rk) {
  const v = $('#view');
  const r = S.meta.resources[rk];
  if (!r) { v.innerHTML = '<div class="empty">Tidak tersedia</div>'; return; }
  Object.assign(QS, { q: '', page: 1, sort: '', dir: '' });
  v.innerHTML = `<div class="card">
    <div class="toolbar">
      <div class="search">${icon('funnel', 14)}<input id="q" placeholder="Cari ${esc(r.label.toLowerCase())}…"></div>
      <span class="count" id="cnt"></span>
      <button class="btn btn-outline" id="expBtn" style="padding:9px 14px">Ekspor CSV</button>
      ${rk === 'documents' ? `<a class="btn btn-outline" href="#kesehatan" style="padding:9px 14px;text-decoration:none">Pemeriksa dokumen</a>
        <a class="btn btn-outline" href="#tinjauan" style="padding:9px 14px;text-decoration:none">Pengingat tinjauan</a>
        <a class="btn btn-outline" href="#sosialisasi" style="padding:9px 14px;text-decoration:none">Sosialisasi dokumen</a>` : ''}
      ${rk === 'programs' ? `<a class="btn btn-outline" href="#biaya" style="padding:9px 14px;text-decoration:none">Konsistensi biaya</a>` : ''}
      ${r.can_write ? `<button class="btn btn-outline" id="impBtn" style="padding:9px 14px">Impor</button>` : ''}
      ${r.can_write ? `<button class="btn btn-primary" id="addBtn" style="width:auto;padding:9px 16px">+ Tambah</button>` : ''}
    </div>
    <div class="tablewrap" id="tw"><div class="spinner"></div></div>
    <div class="pager" id="pg"></div>
  </div>`;
  if (r.can_write) $('#addBtn').addEventListener('click', () => openForm(rk, null));
  $('#expBtn').addEventListener('click', () => exportCsv(rk));
  const ib = $('#impBtn');
  if (ib) ib.addEventListener('click', () => openImport(rk));
  let t;
  $('#q').addEventListener('input', e => {
    clearTimeout(t);
    t = setTimeout(() => { QS.q = e.target.value; QS.page = 1; loadTable(rk); }, 300);
  });
  loadTable(rk);
}

async function loadTable(rk) {
  const r = S.meta.resources[rk];
  const params = new URLSearchParams({ q: QS.q, page: QS.page, size: QS.size });
  if (QS.sort) { params.set('sort', QS.sort); params.set('dir', QS.dir); }
  let d;
  try { d = await api(`r/${rk}?` + params); } catch (e) {
    $('#tw').innerHTML = `<div class="empty">${esc(e.message)}</div>`; return;
  }
  $('#cnt').textContent = `${nf.format(d.total)} data`;
  if (!d.rows.length) {
    $('#tw').innerHTML = `<div class="empty">Belum ada data${QS.q ? ' untuk pencarian itu' : ''}.</div>`;
  } else {
    const head = r.cols.map(c => `<th data-sort="${esc(c.k)}">${esc(c.l)}${QS.sort === c.k ? (QS.dir === 'desc' ? ' ↓' : ' ↑') : ''}</th>`).join('')
      + '<th style="width:140px"></th>';
    const rows = d.rows.map(row => {
      const tds = r.cols.map(c => `<td class="${isNum(row[c.k]) ? 'num' : ''}">${cell(row[c.k], c.k)}</td>`).join('');
      return `<tr data-id="${row.id}">${tds}<td style="white-space:nowrap">${rowActions(rk, row)}${r.can_write
        ? `<button class="btn-ghost" style="background:#eef2ef;color:#0f4d3a;padding:4px 8px;margin-left:4px" data-edit="${row.id}">edit</button>` : ''}</td></tr>`;
    }).join('');
    $('#tw').innerHTML = `<table><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table>`;
    if (rk === 'documents') {
      $$('#tw tbody tr').forEach(tr => {
        const td = tr.children[0];
        const kode = (td.textContent || '').trim();
        if (kode) td.innerHTML = `<a href="#dok/${esc(kode)}" style="font-weight:700;color:#0f4d3a">${esc(kode)}</a>`;
      });
    }
    $$('#tw th[data-sort]').forEach(th => th.addEventListener('click', () => {
      const k = th.dataset.sort;
      QS.dir = (QS.sort === k && QS.dir === 'asc') ? 'desc' : 'asc';
      QS.sort = k; loadTable(rk);
    }));
    $$('#tw [data-edit]').forEach(b => b.addEventListener('click', async () => {
      const id = b.dataset.edit;
      try {
        const row = await api(`r/${rk}/${id}`);
        openForm(rk, row);
      } catch (e) { toast(e.message, 'bad'); }
    }));
  }
  // pager
  const pg = $('#pg');
  let btns = '';
  const maxb = 7;
  let start = Math.max(1, d.page - 3), end = Math.min(d.pages, start + maxb - 1);
  start = Math.max(1, end - maxb + 1);
  for (let i = start; i <= end; i++) btns += `<button class="${i === d.page ? 'on' : ''}" data-p="${i}">${i}</button>`;
  pg.innerHTML = `<span class="count">Halaman ${d.page} dari ${d.pages}</span>
    <div class="pgs"><button data-p="${d.page - 1}" ${d.page <= 1 ? 'disabled' : ''}>‹</button>${btns}
    <button data-p="${d.page + 1}" ${d.page >= d.pages ? 'disabled' : ''}>›</button></div>`;
  $$('#pg [data-p]').forEach(b => b.addEventListener('click', () => {
    const p = +b.dataset.p; if (p >= 1 && p <= d.pages) { QS.page = p; loadTable(rk); }
  }));
}

const isNum = (v) => typeof v === 'number';
const BADGE_MAP = {
  aktif: 'b-green', lunas: 'b-green', hadir: 'b-green', H: 'b-green', disetujui: 'b-green',
  disetujui_: 'b-green', dibayar: 'b-green', terbit: 'b-green', selesai: 'b-green', murid: 'b-green',
  sebagian: 'b-gold', menunggu: 'b-gold', diajukan: 'b-gold', review: 'b-gold', draf: 'b-gray',
  draft: 'b-gray', belum: 'b-red', batal: 'b-red', A: 'b-red', alpa: 'b-red', ditolak: 'b-red',
  penuh: 'b-red', cuti: 'b-blue', I: 'b-blue', izin: 'b-blue', S: 'b-gold', sakit: 'b-gold',
};
function cell(v, key) {
  if (v === null || v === undefined || v === '') return '<span style="color:#b9c0bb">—</span>';
  if (typeof v === 'boolean' || /^is_/.test(key)) {
    return v ? '<span class="badge b-green">ya</span>' : '<span class="badge b-gray">tidak</span>';
  }
  if (typeof v === 'number') {
    const moneyKeys = /amount|total|fee|salary|gross|net|budget|spend|cost|pay|outstanding|value|realized|deduction|pct|score|weight|capacity|stock|min|qty|n$|days/i;
    if (/^(amount|total|paid_amount|outstanding|monthly_fee|entry_fee|reg_fee|basic_salary|allowance|gross|net|budget|spend|cost_per_student|acquisition_cost|book_value|unit_cost|stock_value|deduction|realized|current_stock)$/i.test(key)) {
      return rp(v);
    }
    return nf.format(v);
  }
  const s = String(v);
  if (BADGE_MAP[s]) return `<span class="badge ${BADGE_MAP[s]}">${esc(s)}</span>`;
  if (/^\d{4}-\d{2}-\d{2}/.test(s)) return tgl(s);
  return esc(s.length > 60 ? s.slice(0, 58) + '…' : s);
}

/* ---------------------------------------------------------------- form modal */
let FORM_CTX = { rk: null, row: null };

function openForm(rk, row) {
  const r = S.meta.resources[rk];
  FORM_CTX = { rk, row };
  $('#modalTitle').textContent = (row ? 'Ubah ' : 'Tambah ') + r.label;
  const f = $('#modalForm');
  const DEF = { status: 'aktif', is_active: 1, role: 'ustadzah', method: 'transfer', stage: 'baru',
                source: 'whatsapp', type: 'masuk', fluency: 'lancar', scale: 'BSH', relation: 'Ayah',
                channel: 'portal', audience: 'semua', employment_type: 'tetap', payment_method: 'transfer',
                discount: 0, min_stock: 0, scholarship_pct: 0, capacity: 15, score: 50 };
  f.innerHTML = r.fields.map(fd => {
    const val = row ? row[fd.name] : (DEF[fd.name] !== undefined ? DEF[fd.name] : '');
    const wide = ['textarea', 'password'].includes(fd.type) || (fd.name === 'address');
    const lab = `<label class="${wide ? 'wide' : ''}">${esc(fd.label)}${fd.req ? ' <span style="color:#b5482f">*</span>' : ''}`;
    if (fd.type === 'bool') {
      return `<label class="chk">${lab.replace('</label>', '')}<input type="checkbox" name="${fd.name}" ${val ? 'checked' : ''}></label>`;
    }
    if (fd.type === 'textarea') {
      return `${lab}<textarea name="${fd.name}">${esc(val ?? '')}</textarea></label>`;
    }
    if (fd.type === 'select') {
      const opts = (fd.opts || []).map(o => {
        const [v, l] = Array.isArray(o) ? o : [o, o];
        return `<option value="${esc(v)}" ${String(val) === String(v) ? 'selected' : ''}>${esc(l)}</option>`;
      }).join('');
      return `${lab}<select name="${fd.name}"><option value="">— pilih —</option>${opts}</select></label>`;
    }
    if (fd.type === 'lookup') {
      const list = (S.meta.lookups[fd.lookup] || []);
      const opts = list.map(o => `<option value="${o.id}" ${String(val) === String(o.id) ? 'selected' : ''}>${esc(o.name)}</option>`).join('');
      return `${lab}<select name="${fd.name}"><option value="">— pilih —</option>${opts}</select></label>`;
    }
    const t = fd.type === 'money' || fd.type === 'number' ? 'number' : fd.type === 'date' ? 'date' : fd.type === 'password' ? 'password' : 'text';
    return `${lab}<input type="${t}" name="${fd.name}" value="${esc(fd.type === 'date' ? String(val ?? '').slice(0, 10) : (val ?? ''))}"></label>`;
  }).join('');
  const sv = $('#modalSave'), cc = $('#modalCancel');
  sv.classList.remove('hidden'); sv.disabled = false; sv.textContent = 'Simpan';
  cc.classList.remove('hidden'); cc.textContent = 'Batal';
  $('#modalClose').classList.remove('hidden');
  $('#modal').classList.remove('hidden');
  setTimeout(() => { const el = f.querySelector('input,select,textarea'); if (el) el.focus(); }, 50);
}

function closeModal() { $('#modal').classList.add('hidden'); }
$('#modalClose').addEventListener('click', closeModal);
$('#modalCancel').addEventListener('click', closeModal);
$('#modal').addEventListener('click', e => {
  if (e.target.id !== 'modal') return;
  if (FORM_CTX.row && FORM_CTX.row.force) return;   // wajib ganti sandi: jangan bisa ditutup
  closeModal();
});

async function onModalSave() {
  const { rk, row } = FORM_CTX;
  if (FORM_CTX.mode === 'import') return runImport();
  if (FORM_CTX.mode === 'shell') {
    const act = FORM_CTX.action;
    closeModal();
    if (act) return act();
    return;
  }
  if (rk === '__pwd') {
    const g = (n) => $(`[name="${n}"]`, $('#modalForm')).value;
    if (g('new_password') !== g('confirm')) { toast('Konfirmasi kata sandi tidak sama', 'bad'); return; }
    try {
      await api('auth/change-password', { method: 'POST', body: JSON.stringify({
        old_password: g('old_password'), new_password: g('new_password') }) });
      closeModal(); toast('Kata sandi diperbarui', 'ok');
    } catch (e) { toast(e.message, 'bad'); }
    return;
  }
  const r = S.meta.resources[rk];
  const body = {};
  r.fields.forEach(fd => {
    const el = $(`[name="${fd.name}"]`, $('#modalForm'));
    if (!el) return;
    body[fd.name] = fd.type === 'bool' ? (el.checked ? 1 : 0) : el.value;
    if (fd.req && (body[fd.name] === '' || body[fd.name] === null)) body[fd.name] = '';
  });
  const missing = r.fields.filter(fd => fd.req && !String(body[fd.name] ?? '').trim());
  if (missing.length) { toast('Wajib diisi: ' + missing.map(m => m.label).join(', '), 'bad'); return; }
  try {
    if (row) await api(`r/${rk}/${row.id}`, { method: 'PUT', body: JSON.stringify(body) });
    else await api(`r/${rk}`, { method: 'POST', body: JSON.stringify(body) });
    closeModal();
    toast(row ? 'Perubahan disimpan' : 'Data ditambahkan', 'ok');
    loadTable(rk);
  } catch (e) { toast(e.message, 'bad'); }
}
$('#modalSave').addEventListener('click', onModalSave);

/* ---------------------------------------------------------------- reports */
async function renderReports(kind) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  if (kind === 'keuangan') {
    const [pl, tb, aging] = await Promise.all([
      api('finance/pl?from=2027-07-01&to=2027-12-31'),
      api('finance/trial-balance'),
      api('finance/aging')
    ]);
    v.innerHTML = `
      <div class="section-title">Laporan Laba Rugi — 1 Juli s.d. 31 Desember 2027</div>
      <div class="grid g2">
        <div class="card"><div class="card-head"><h3>Pendapatan</h3><small>${rp(pl.total_revenue)}</small></div>
          <div class="tablewrap"><table><tbody>
          ${pl.revenue.map(r => `<tr><td>${esc(r.name)}</td><td class="num">${rp(r.amount)}</td></tr>`).join('')}
          <tr style="background:#f6f4ee;font-weight:700"><td>Total Pendapatan</td><td class="num">${rp(pl.total_revenue)}</td></tr>
          </tbody></table></div></div>
        <div class="card"><div class="card-head"><h3>Beban</h3><small>${rp(pl.total_expense)}</small></div>
          <div class="tablewrap"><table><tbody>
          ${pl.expense.map(r => `<tr><td>${esc(r.name)}</td><td class="num">${rp(r.amount)}</td></tr>`).join('')}
          <tr style="background:#f6f4ee;font-weight:700"><td>Total Beban</td><td class="num">${rp(pl.total_expense)}</td></tr>
          </tbody></table></div></div>
      </div>
      <div class="card" style="margin-top:16px"><div class="card-body" style="display:flex;justify-content:space-between;align-items:center">
        <div><div class="lbl" style="font-size:11.5px;color:#6b7c74;font-weight:650">SURPLUS (DEFISIT)</div>
          <div style="font-size:24px;font-weight:750;color:${pl.surplus >= 0 ? '#0f4d3a' : '#b5482f'}">${rp(pl.surplus)}</div></div>
        <div style="font-size:12px;color:#6b7c74;text-align:right">Marjin ${(100 * pl.surplus / (pl.total_revenue || 1)).toFixed(1)}%<br>
        ${pl.revenue.length} akun pendapatan · ${pl.expense.length} akun beban</div>
      </div></div>

      <div class="section-title">Neraca Saldo</div>
      <div class="card"><div class="tablewrap"><table>
        <thead><tr><th>Kode</th><th>Akun</th><th>Tipe</th><th class="num">Debit</th><th class="num">Kredit</th><th class="num">Saldo</th></tr></thead>
        <tbody>${tb.rows.map(r => `<tr><td>${esc(r.code)}</td><td>${esc(r.name)}</td>
          <td><span class="badge b-gray">${esc(r.type)}</span></td>
          <td class="num">${rp(r.total_debit)}</td><td class="num">${rp(r.total_credit)}</td>
          <td class="num"><b>${rp(r.balance)}</b></td></tr>`).join('')}
        <tr style="background:#f6f4ee;font-weight:700"><td colspan="3">TOTAL</td>
          <td class="num">${rp(tb.total_debit)}</td><td class="num">${rp(tb.total_credit)}</td><td></td></tr>
        </tbody></table></div></div>

      <div class="section-title">Daftar Piutang (${aging.length} tagihan)</div>
      <div class="card"><div class="tablewrap"><table>
        <thead><tr><th>Tagihan</th><th>Murid</th><th>Periode</th><th>Jatuh Tempo</th><th class="num">Sisa</th><th>Lewat</th></tr></thead>
        <tbody>${aging.slice(0, 60).map(a => `<tr><td>${esc(a.invoice_no)}</td><td>${esc(a.full_name)}</td>
          <td>${esc(a.period)}</td><td>${tgl(a.due_date)}</td><td class="num">${rp(a.outstanding)}</td>
          <td>${a.days_overdue > 0 ? `<span class="badge b-red">${a.days_overdue} hari</span>` : '<span class="badge b-gray">—</span>'}</td></tr>`).join('')}
        </tbody></table></div></div>`;
  } else {
    const periods = await api('hr/periods');
    const per = periods[0] || '2027-09';
    const ps = await api('hr/payroll?period=' + per);
    v.innerHTML = `
      <div class="section-title">Rekap Payroll Periode ${bulan(per)}</div>
      <div class="grid g4">
        <div class="card kpi"><div class="bar"></div><div class="lbl">Pegawai</div><div class="val">${ps.rows.length}</div><div class="sub">penerima gaji</div></div>
        <div class="card kpi gold"><div class="bar"></div><div class="lbl">Gaji Bruto</div><div class="val sm">${rpShort(ps.totals.gross || 0)}</div><div class="sub">sebelum potongan</div></div>
        <div class="card kpi red"><div class="bar"></div><div class="lbl">Potongan</div><div class="val sm">${rpShort(ps.totals.total_deduction || 0)}</div><div class="sub">BPJS + PPh 21</div></div>
        <div class="card kpi blue"><div class="bar"></div><div class="lbl">Gaji Bersih</div><div class="val sm">${rpShort(ps.totals.net || 0)}</div><div class="sub">ditransfer</div></div>
      </div>
      <div class="card" style="margin-top:16px"><div class="tablewrap"><table>
        <thead><tr><th>Pegawai</th><th>Jabatan</th><th class="num">Bruto</th><th class="num">BPJS Kes</th><th class="num">BPJS TK</th><th class="num">PPh 21</th><th class="num">Bersih</th></tr></thead>
        <tbody>${ps.rows.map(r => `<tr><td>${esc(r.full_name)}</td><td>${esc(r.position)}</td>
          <td class="num">${rp(r.gross)}</td><td class="num">${rp(r.deduction_bpjs_kes)}</td>
          <td class="num">${rp(r.deduction_bpjs_tk)}</td><td class="num">${rp(r.deduction_pph21)}</td>
          <td class="num"><b>${rp(r.net)}</b></td></tr>`).join('')}
        <tr style="background:#f6f4ee;font-weight:700"><td colspan="2">TOTAL</td>
          <td class="num">${rp(ps.totals.gross || 0)}</td><td class="num">${rp(ps.totals.deduction_bpjs_kes || 0)}</td>
          <td class="num">${rp(ps.totals.deduction_bpjs_tk || 0)}</td><td class="num">${rp(ps.totals.deduction_pph21 || 0)}</td>
          <td class="num">${rp(ps.totals.net || 0)}</td></tr>
        </tbody></table></div></div>`;
  }
}


/* ================================================================ aksi baris */
function rowActions(rk, row) {
  let h = '';
  if (rk === 'students') h += `<button class="btn-ghost" style="background:#e6eff8;color:#2b6cb0;padding:4px 8px" data-detail="${row.id}">profil</button>`
    + `<button class="btn-ghost" style="background:#f2ede0;color:#5a4a12;padding:4px 8px;margin-left:4px" data-rapor="${row.id}">rapor</button>`;
  if (rk === 'payments') h += `<button class="btn-ghost" style="background:#f7efd6;color:#7a5f10;padding:4px 8px" data-print="kuitansi" data-id="${row.id}">kuitansi</button>`;
  if (rk === 'invoices') h += `<button class="btn-ghost" style="background:#f7efd6;color:#7a5f10;padding:4px 8px" data-print="tagihan" data-id="${row.id}">tagihan</button>`;
  if (rk === 'invoices' && row.status !== 'lunas') {
    h += `<button class="btn-ghost" style="background:#e7f4ec;color:#0f4d3a;padding:4px 8px;margin-left:4px" data-wa="tagihan" data-id="${row.id}">WA</button>`;
    h += `<button class="btn-ghost" style="background:#e6eff8;color:#2b6cb0;padding:4px 8px;margin-left:4px" data-paylink="${row.id}">tautan</button>`;
    h += `<button class="btn-ghost" style="background:#f2ede0;color:#5a4a12;padding:4px 8px;margin-left:4px" data-charge="${row.id}">bayar online</button>`;
  }
  if (rk === 'payments') h += `<button class="btn-ghost" style="background:#e7f4ec;color:#0f4d3a;padding:4px 8px;margin-left:4px" data-wa="kuitansi" data-id="${row.invoice_id || row.id}">WA</button>`;
  if (rk === 'payment_requests' && row.status === 'menunggu') {
    h += `<button class="btn-ghost" style="background:#e7f4ec;color:#0f4d3a;padding:4px 8px" data-verify="${row.id}">verifikasi</button>`;
    h += `<button class="btn-ghost" style="background:#fbeaea;color:#b5482f;padding:4px 8px;margin-left:4px" data-verify="${row.id}" data-reject="1">tolak</button>`;
  }
  if (rk === 'users' && S.meta.user.role === 'super_admin')
    h += `<button class="btn-ghost" style="background:#f7efd6;color:#7a5f10;padding:4px 8px;margin-left:4px" data-reset="${row.id}" data-user="${esc(row.username)}">reset sandi</button>`;
  return h;
}

document.addEventListener('click', (e) => {
  const d = e.target.closest('[data-detail]');
  if (d) { go('student/' + d.dataset.detail); return; }
  const p = e.target.closest('[data-print]');
  if (p) { printRecord(p.dataset.print, p.dataset.id); }
});

async function exportCsv(rk) {
  try {
    const url = `/api/export?resource=${rk}&q=${encodeURIComponent(QS.q)}&t=${encodeURIComponent(S.token)}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error('Ekspor gagal (' + res.status + ')');
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `${rk}-${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    toast('Berkas CSV diunduh', 'ok');
  } catch (err) { toast(err.message, 'bad'); }
}

/* ================================================================ pusat laporan */
/* Satu mesin untuk 20 laporan: katalog dari /api/laporan/daftar, isi dari
   /api/laporan/<kode>. Setiap laporan membawa kolom+baris+ringkas sehingga
   tampilan layar dan lembar cetak dibangun dari data yang sama. */

const LAP_MODUL_ICON = {
  Akademik: 'users', Keuangan: 'wallet', SDM: 'badge',
  Operasional: 'box', Dokumen: 'book'
};
const LAP_PENANDATANGAN = {
  Akademik: ['Koordinator Akademik', 'Kepala Sekolah'],
  Keuangan: ['Bendahara', 'Kepala Sekolah'],
  SDM: ['HRD / Personalia', 'Kepala Sekolah'],
  Operasional: ['Koordinator Sarana', 'Kepala Sekolah'],
  Dokumen: ['Koordinator Akademik', 'Kepala Sekolah']
};

function lapNilai(v, fmt) {
  if (v === null || v === undefined || v === '') return '—';
  if (fmt === 'rp') return rp(v);
  if (fmt === 'pct') return (typeof v === 'number' ? v.toFixed(1).replace('.', ',') : v) + '%';
  if (fmt === 'num') return typeof v === 'number' ? nf.format(v) : esc(v);
  if (fmt === 'tgl') return /^\d{4}-\d{2}-\d{2}$/.test(String(v)) ? tgl(v) : esc(v);
  return esc(v);
}

function lapSekolah() {
  const s = (S.meta && S.meta.settings) || {};
  return {
    nama: s.school_name || 'TK AL-MULTAZAM ISLAMIC MONTESSORI SCHOOL',
    alamat: s.address || 'Jl. Raya Kepuhanyar No. 24, Mojoanyar, Mojokerto 61364',
    telp: s.phone || '+62 856-7300-519',
    email: s.email || 'almultazammojakerto@gmail.com'
  };
}

/* ---------------------------------------------------------------- pusat laporan */
async function renderLaporanIndex(modulLama) {
  const v = $('#view');
  const lap = S.laporan || [];
  if (!lap.length) {
    // Wali murid tidak memakai Pusat Laporan — arahkan ke tempat yang benar,
    // jangan biarkan hanya ada kalimat "belum ada" tanpa jalan keluar.
    const wali = (S.meta.user.role || '') === 'orang_tua';
    v.innerHTML = wali
      ? `<div class="card"><div class="card-body" style="text-align:center;padding:34px 20px">
           <h3 style="margin:0 0 8px;color:#0f4d3a;font-size:17px">Laporan tidak tersedia untuk akun wali</h3>
           <p style="color:#5f7168;font-size:13.5px;max-width:520px;margin:0 auto 18px;line-height:1.6">
             Perkembangan anak Anda ada di <b>Portal Wali</b> — kehadiran, tagihan, setoran tahfidz,
             dan rapor yang sudah difinalkan ustadzah.</p>
           <a class="btn btn-primary" href="#portal" style="width:auto;text-decoration:none;display:inline-block">
             Buka Portal Wali</a>
         </div></div>`
      : '<div class="empty">Belum ada laporan yang boleh Anda akses.</div>';
    return;
  }
  const modulUrut = ['Akademik', 'Keuangan', 'SDM', 'Operasional', 'Dokumen'];
  const sorot = modulLama === 'keuangan' ? 'Keuangan' : modulLama === 'sdm' ? 'SDM' : null;
  const jumlah = {};
  lap.forEach(x => jumlah[x.modul] = (jumlah[x.modul] || 0) + 1);

  v.innerHTML = `
  <div class="card" style="margin-bottom:16px"><div class="card-body" style="display:flex;gap:14px;
      align-items:center;flex-wrap:wrap;justify-content:space-between">
    <div>
      <h2 style="margin:0;font-size:18px;color:#0f4d3a">Pusat Laporan</h2>
      <div style="font-size:12px;color:#5f7168;margin-top:4px">
        ${lap.length} laporan siap cetak · setiap laporan punya tombol <b>Cetak / PDF</b> dan <b>Ekspor CSV</b></div>
    </div>
    <div class="lap-chipbar">
      <button class="chip-btn aktif" data-modul="">Semua (${lap.length})</button>
      ${modulUrut.filter(m => jumlah[m]).map(m =>
        `<button class="chip-btn${sorot === m ? ' aktif' : ''}" data-modul="${m}">${m} (${jumlah[m]})</button>`).join('')}
    </div>
  </div></div>

  <div id="lapGrid" class="lap-grid">
    ${lap.map(x => `
      <a class="lap-card" href="#laporan/${x.kode}" data-modul="${x.modul}">
        <div class="lap-ic">${icon(LAP_MODUL_ICON[x.modul] || 'chart', 17)}</div>
        <div style="flex:1;min-width:0">
          <div class="lap-nama">${esc(x.nama)}</div>
          <div class="lap-ket">${esc(x.keterangan)}</div>
          <div class="lap-mod">${esc(x.modul)}</div>
        </div>
        <div class="lap-go">›</div>
      </a>`).join('')}
  </div>`;

  $$('.chip-btn', v).forEach(b => b.addEventListener('click', () => {
    $$('.chip-btn', v).forEach(x => x.classList.remove('aktif'));
    b.classList.add('aktif');
    const m = b.dataset.modul;
    $$('.lap-card', v).forEach(c => { c.style.display = !m || c.dataset.modul === m ? '' : 'none'; });
  }));
  if (sorot) $$('.chip-btn', v).forEach(b => {
    if (b.dataset.modul === sorot) b.click();
  });
}

/* ---------------------------------------------------------------- satu laporan */
async function renderLaporan(kode) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('laporan/' + encodeURIComponent(kode)); }
  catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }

  // laporan panjang (mis. rekap kantin 300+ baris) dicetak lebih rapat supaya
  // blok tanda tangan tidak jatuh sendirian ke lembar terakhir yang nyaris kosong
  const padat = (d.kolom.length > 7 || (d.baris || []).length > 120) ? ' padat' : '';
  const baris = d.baris || [];
  const totalRow = d.total ? `<tr class="lap-total">${(() => {
      let adaLabel = false;
      return d.kolom.map((k) => {
        if (d.total[k.key] !== undefined) return `<td class="num">${lapNilai(d.total[k.key], k.fmt)}</td>`;
        if (!adaLabel) { adaLabel = true; return '<td>TOTAL</td>'; }
        return '<td></td>';
      }).join('');
    })()}</tr>` : '';

  v.innerHTML = `
  <div class="card lap-head" style="margin-bottom:14px"><div class="card-body"
       style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap;justify-content:space-between">
    <div style="min-width:220px">
      <div class="lap-eyebrow">${esc(d.modul)} · laporan cetak</div>
      <h2 style="margin:2px 0 4px;font-size:18px;color:#0f4d3a">${esc(d.judul)}</h2>
      <div style="font-size:12.3px;color:#5f7168">${esc(d.subjudul)} ·
        acuan data ${esc(tgl(d.acuan))} · ${nf.format(baris.length)} baris</div>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <button class="btn btn-primary" id="lapCetak" style="width:auto;padding:9px 16px">
        ${icon('receipt', 14)} Cetak / PDF</button>
      <button class="btn btn-outline" id="lapCsv" style="width:auto;padding:9px 14px">Ekspor CSV</button>
      <a class="btn btn-outline" href="#laporan" style="width:auto;padding:9px 14px;text-decoration:none">← Semua laporan</a>
    </div>
  </div></div>

  ${(d.ringkas || []).length ? `<div class="lap-ringkas">
    ${d.ringkas.map(r => `<div class="lap-rk"><div class="lbl">${esc(r.label)}</div>
      <div class="val">${esc(typeof r.nilai === 'number' ? nf.format(r.nilai) : r.nilai)}</div></div>`).join('')}
  </div>` : ''}

  <div class="card"><div class="tablewrap"><table class="lap-tbl${padat}">
    <thead><tr>${d.kolom.map(k => `<th class="${k.align === 'right' ? 'num' : ''}">${esc(k.label)}</th>`).join('')}</tr></thead>
    <tbody>
      ${baris.length ? baris.map(b => `<tr>${d.kolom.map(k =>
        `<td class="${k.align === 'right' ? 'num' : ''}">${lapNilai(b[k.key], k.fmt)}</td>`).join('')}</tr>`).join('')
      : `<tr><td colspan="${d.kolom.length}" style="text-align:center;color:#5f7168;padding:26px">
           Tidak ada data untuk laporan ini.</td></tr>`}
      ${totalRow}
    </tbody>
  </table></div></div>

  ${d.catatan ? `<div class="lap-catatan">${icon('funnel', 13)} ${esc(d.catatan)}</div>` : ''}
  <div class="lap-foot">Dicetak dari SIMS Al-Multazam · ${esc(S.meta.user.full_name)} ·
    ${esc(tgl(new Date().toISOString().slice(0, 10)))}</div>`;

  $('#lapCetak').addEventListener('click', () => cetakLaporan(d));
  $('#lapCsv').addEventListener('click', () => eksporLaporanCsv(d));
}

/* ---------------------------------------------------------------- lembar cetak */
function kopSekolah() {
  const sk = lapSekolah();
  return `<div class="kop">
      <div class="kop-nama">${esc(sk.nama)}</div>
      <div class="kop-alamat">${esc(sk.alamat)}</div>
      <div class="kop-alamat">Telp. ${esc(sk.telp)} · ${esc(sk.email)}</div>
    </div>
    <div class="kop-garis"></div>`;
}

function cetakLaporan(d) {
  const sk = lapSekolah();
  const tanda = LAP_PENANDATANGAN[d.modul] || ['Penyusun', 'Kepala Sekolah'];
  const padat = d.kolom.length > 7 ? ' padat' : '';
  const baris = d.baris || [];
  const totalRow = d.total ? `<tr class="tot2">${(() => {
      let adaLabel = false;
      return d.kolom.map(k => {
        if (d.total[k.key] !== undefined)
          return `<td class="${k.align === 'right' ? 'num' : ''}">${lapNilai(d.total[k.key], k.fmt)}</td>`;
        if (!adaLabel) { adaLabel = true; return '<td>TOTAL</td>'; }
        return '<td></td>';
      }).join('');
    })()}</tr>` : '';

  const html = `
    ${kopSekolah()}
    <h1 class="rep-judul">${esc(d.judul)}</h1>
    <div class="rep-sub">${esc(d.subjudul)}</div>
    <div class="rep-meta">
      <span>Acuan data: <b>${esc(tgl(d.acuan))}</b></span>
      <span>Jumlah baris: <b>${nf.format(baris.length)}</b></span>
      <span>Dicetak: <b>${esc(tgl(new Date().toISOString().slice(0, 10)))}</b> oleh ${esc(S.meta.user.full_name)}</span>
    </div>
    ${(d.ringkas || []).length ? `<table class="rep-ringkas"><tr>
      ${d.ringkas.map(r => `<td><div class="r-lbl">${esc(r.label)}</div>
        <div class="r-val">${esc(typeof r.nilai === 'number' ? nf.format(r.nilai) : r.nilai)}</div></td>`).join('')}
    </tr></table>` : ''}
    <table class="rep${padat}">
      <thead><tr>${d.kolom.map(k => `<th class="${k.align === 'right' ? 'num' : ''}">${esc(k.label)}</th>`).join('')}</tr></thead>
      <tbody>
        ${baris.length ? baris.map(b => `<tr>${d.kolom.map(k =>
          `<td class="${k.align === 'right' ? 'num' : ''}">${lapNilai(b[k.key], k.fmt)}</td>`).join('')}</tr>`).join('')
        : `<tr><td colspan="${d.kolom.length}" style="text-align:center">Tidak ada data.</td></tr>`}
        ${totalRow}
      </tbody>
    </table>
    ${d.catatan ? `<div class="rep-catatan">Catatan: ${esc(d.catatan)}</div>` : ''}
    <div class="sign-wrap">
      <div class="sign-h">Lembar pengesahan · ${esc(d.judul)}</div>
      <div class="sign3">
        <div>Diperiksa,<br>${esc(tanda[1])}<br><br><br><br>(_________________________)</div>
        <div>Mojokerto, ${esc(tgl(new Date().toISOString().slice(0, 10)))}<br>${esc(tanda[0])}
          <br><br><br><br>(_________________________)</div>
      </div>
      <div class="rep-kaki">${esc(sk.nama)} · ${esc(d.judul)} · ${nf.format(baris.length)} baris ·
        acuan ${esc(tgl(d.acuan))} · SIMS Al-Multazam</div>
    </div>`;

  printDoc(html);
  toast('Lembar laporan disiapkan — pilih "Simpan sebagai PDF" bila perlu', 'ok');
}

/* lembar kendali dokumen (tombol Cetak di halaman dokumen) */
function cetakDokumen(d) {
  const dok = d.dokumen || {};
  const bagian = d.bagian || [];
  const sk = lapSekolah();
  const html = `
    ${kopSekolah()}
    <h1 class="rep-judul">LEMBAR KENDALI DOKUMEN ${esc(dok.code || '')}</h1>
    <div class="rep-sub">${esc(dok.title || '')}</div>
    <table class="doc" style="margin-top:12px">
      <tr><td>Kode / versi</td><td><b>${esc(dok.code || '—')}</b> · versi ${esc(dok.version || '—')}</td></tr>
      <tr><td>Kategori</td><td>${esc(dok.category || '—')}</td></tr>
      <tr><td>Pemilik</td><td>${esc(peranLabel(dok.owner_role))}</td></tr>
      <tr><td>Status</td><td>${esc(dok.status || '—')} · tinjau ulang ${esc(tgl(dok.review_on))}</td></tr>
      <tr><td>Audiens wajib baca</td><td>${(d.audiens || []).map(a => esc(peranLabel(a))).join(', ') || '—'}</td></tr>
      <tr><td>Berkas sumber</td><td>${esc(dok.file_path || '—')}</td></tr>
    </table>
    ${dok.summary ? `<p style="font-size:11.5px;margin:12px 0 0;line-height:1.6">${esc(dok.summary)}</p>` : ''}
    <div class="rep-meta" style="margin-top:12px">
      <span>Bagian: <b>${bagian.length}</b></span>
      <span>Sudah membaca: <b>${(d.dibaca || []).length}</b></span>
      <span>Belum membaca: <b>${(d.belum_baca || []).length}</b></span>
    </div>
    <table class="rep${bagian.length > 40 ? ' padat' : ''}">
      <thead><tr><th style="width:52px">No</th><th>Bagian / bab</th></tr></thead>
      <tbody>${bagian.map(b => `<tr><td class="num">${esc(b.seq)}</td><td>${esc(b.title)}</td></tr>`).join('')
        || '<tr><td colspan="2" style="text-align:center">Belum ada rincian bagian.</td></tr>'}</tbody>
    </table>
    <div class="sign-wrap">
      <div class="sign3">
        <div>Diperiksa,<br>Kepala Sekolah<br><br><br><br>(_________________________)</div>
        <div>Mojokerto, ${esc(tgl(new Date().toISOString().slice(0, 10)))}<br>Pemilik dokumen
          <br><br><br><br>(_________________________)</div>
      </div>
      <div class="rep-kaki">${esc(sk.nama)} · Lembar kendali ${esc(dok.code || '')} · SIMS Al-Multazam</div>
    </div>`;
  printDoc(html);
}

/* ---------------------------------------------------------------- ekspor CSV */
function eksporLaporanCsv(d) {
  const q = (x) => {
    const t = x === null || x === undefined ? '' : String(x);
    return /[";\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t;
  };
  const lines = [d.kolom.map(k => q(k.label)).join(';')];
  (d.baris || []).forEach(b => lines.push(d.kolom.map(k => q(b[k.key])).join(';')));
  if (d.total) lines.push(d.kolom.map(k => q(d.total[k.key] !== undefined ? d.total[k.key] : '')).join(';'));
  const blob = new Blob(['\ufeff' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `laporan-${d.kode}-${d.acuan}.csv`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  toast('Laporan diekspor ke CSV', 'ok');
}

/* ================================================================ cetak */
function printDoc(html) {
  let area = $('#printArea');
  if (!area) {
    area = document.createElement('div');
    area.id = 'printArea'; area.className = 'print-area';
    document.body.appendChild(area);
  }
  area.innerHTML = html;
  window.print();
}

async function printRecord(kind, id) {
  const school = S.meta.settings;
  let body = '';
  if (kind === 'kuitansi') {
    const p = await fetch(`/api/r/payments/${id}`, { headers: { Authorization: 'Bearer ' + S.token } }).then(r => r.json());
    const s = await fetch(`/api/r/students/${p.student_id}`, { headers: { Authorization: 'Bearer ' + S.token } }).then(r => r.json());
    body = `
      <h1>KUITANSI PEMBAYARAN</h1>
      <div class="meta"><b>${school.school_name}</b><br>${school.address}<br>${school.phone}</div>
      <table class="doc">
        <tr><td>No. Kuitansi</td><td><b>${esc(p.receipt_no)}</b></td></tr>
        <tr><td>Tanggal</td><td>${tgl(p.date)}</td></tr>
        <tr><td>Diterima dari</td><td>${esc(s.parent_name || '—')}</td></tr>
        <tr><td>Untuk pembayaran</td><td>SPP ${esc(s.class_name || '')} — ${esc(s.full_name)}</td></tr>
        <tr><td>Metode</td><td>${esc(p.method)}${p.bank ? ' · ' + esc(p.bank) : ''}</td></tr>
        <tr><td>Jumlah</td><td><b style="font-size:16px">${rp(p.amount)}</b></td></tr>
      </table>
      <div class="sign"><div>Penyetor<br><br><br>(_________________)</div>
        <div>Mojokerto, ${tgl(p.date)}<br>Bendahara<br><br>(_________________)</div></div>`;
  } else if (kind === 'tagihan') {
    const i = await fetch(`/api/r/invoices/${id}`, { headers: { Authorization: 'Bearer ' + S.token } }).then(r => r.json());
    body = `
      <h1>TAGIHAN SPP</h1>
      <div class="meta"><b>${school.school_name}</b><br>${school.address}<br>${school.phone}</div>
      <table class="doc">
        <tr><td>No. Tagihan</td><td><b>${esc(i.invoice_no)}</b></td></tr>
        <tr><td>Murid</td><td>${esc(i.student_name)} (${esc(i.nis)})</td></tr>
        <tr><td>Kelas</td><td>${esc(i.class_name || '—')}</td></tr>
        <tr><td>Periode</td><td>${esc(i.period)}</td></tr>
        <tr><td>Jatuh tempo</td><td>${tgl(i.due_date)}</td></tr>
        <tr><td>Jumlah tagihan</td><td>${rp(i.total)}</td></tr>
        <tr><td>Sudah dibayar</td><td>${rp(i.paid_amount)}</td></tr>
        <tr><td>Sisa</td><td><b>${rp(i.outstanding)}</b></td></tr>
      </table>
      <p style="margin-top:14px;font-size:11px">Pembayaran melalui transfer Bank BSI a.n. YPI Al-Multazam,
         cantumkan nomor tagihan pada berita transfer, lalu kirim bukti ke WhatsApp sekolah.</p>`;
  }
  printDoc(body);
}

/* ================================================================ profil murid 360° */
async function renderStudent(id) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('reports/student?id=' + id); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const st = d.student || {};
  const att = {}; (d.attendance || []).forEach(a => att[a.status] = a.n);
  const tot = Object.values(att).reduce((a, b) => a + b, 0) || 1;
  const pct = Math.round(100 * (att.H || 0) / tot);
  const outs = (d.invoices || []).reduce((a, b) => a + b.outstanding, 0);
  const scaleCount = {}; (d.assessments || []).forEach(a => scaleCount[a.scale] = (scaleCount[a.scale] || 0) + 1);
  const bsb = scaleCount.BSB || 0, total = (d.assessments || []).length || 1;

  v.innerHTML = `
  <div class="card" style="margin-bottom:16px"><div class="card-body" style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
    <div class="avatar" style="width:56px;height:56px;font-size:19px">${initials(st.full_name)}</div>
    <div style="flex:1;min-width:200px">
      <h2 style="font-size:19px;color:#0f4d3a;margin-bottom:2px">${esc(st.full_name)}</h2>
      <div style="color:#6b7c74;font-size:12.5px">${esc(st.nis || '')} · ${esc(st.class_name || '')} · ${esc(st.program || '')}</div>
      <div style="color:#6b7c74;font-size:12.5px;margin-top:3px">Wali: ${esc(st.parent_name || '—')} · ${esc(st.parent_phone || '')}</div>
    </div>
    <button class="btn btn-outline" onclick="history.back()">Kembali</button>
  </div></div>

  <div class="grid g4">
    <div class="card kpi blue"><div class="bar"></div><div class="lbl">Kehadiran</div>
      <div class="val">${pct}%</div><div class="sub">${att.H || 0} hadir · ${att.S || 0} sakit · ${att.A || 0} alpa</div></div>
    <div class="card kpi ${outs ? 'red' : ''}"><div class="bar"></div><div class="lbl">Tunggakan</div>
      <div class="val sm">${rp(outs)}</div><div class="sub">${(d.invoices || []).length} tagihan belum lunas</div></div>
    <div class="card kpi gold"><div class="bar"></div><div class="lbl">Setoran Hafalan</div>
      <div class="val">${(d.tahfidz || []).length}</div><div class="sub">tercatat</div></div>
    <div class="card kpi"><div class="bar"></div><div class="lbl">Capaian BSB</div>
      <div class="val">${bsb}<span style="font-size:14px;color:#6b7c74">/${total}</span></div>
      <div class="sub">indikator berkembang sangat baik</div></div>
  </div>

  <div class="grid g2" style="margin-top:16px;align-items:start">
    <div class="card"><div class="card-head"><h3>Tagihan &amp; Pembayaran</h3></div>
      <div class="tablewrap"><table><thead><tr><th>Tagihan</th><th>Periode</th><th class="num">Sisa</th><th>Status</th></tr></thead>
      <tbody>${(d.invoices || []).map(i => `<tr><td>${esc(i.invoice_no)}</td><td>${esc(i.period)}</td>
        <td class="num">${rp(i.outstanding)}</td><td>${cell(i.status, 'status')}</td></tr>`).join('')
        || '<tr><td colspan="4" style="text-align:center;color:#6b7c74;padding:20px">Tidak ada tunggakan</td></tr>'}</tbody></table></div></div>

    <div class="card"><div class="card-head"><h3>Asesmen 19 Indikator</h3><small>BB · MB · BSH · BSB</small></div>
      <div class="card-body">
        ${['BSB', 'BSH', 'MB', 'BB'].map(sc => {
          const n = scaleCount[sc] || 0;
          const col = { BSB: '#0f4d3a', BSH: '#2f8a6b', MB: '#c9a227', BB: '#b5482f' }[sc];
          return `<div class="funnel-row"><div class="nm" style="width:46px;flex:0 0 46px">${sc}</div>
            <div class="bar" style="width:${Math.max(2, 100 * n / total)}%;background:${col}"></div>
            <div class="nv">${n}</div></div>`;
        }).join('')}
        <div class="legend" style="margin-top:12px">Total ${total} indikator terukur</div>
      </div></div>
  </div>

  <div class="grid g2" style="margin-top:16px;align-items:start">
    <div class="card"><div class="card-head"><h3>Setoran Hafalan Terakhir</h3></div>
      <div class="tablewrap"><table><thead><tr><th>Tanggal</th><th>Surah</th><th>Ayat</th><th>Kelancaran</th><th class="num">Nilai</th></tr></thead>
      <tbody>${(d.tahfidz || []).map(t => `<tr><td>${tgl(t.date)}</td><td>${esc(t.surah || '')}</td>
        <td>${t.ayah_from}–${t.ayah_to}</td><td>${cell(t.fluency, 'fluency')}</td><td class="num">${t.score ?? '—'}</td></tr>`).join('')
        || '<tr><td colspan="5" style="text-align:center;color:#6b7c74;padding:20px">Belum ada setoran</td></tr>'}</tbody></table></div></div>

    <div class="card"><div class="card-head"><h3>Kehadiran</h3><small>${tot} hari tercatat</small></div>
      <div class="card-body">
        ${[['H', 'Hadir', '#0f4d3a'], ['S', 'Sakit', '#c9a227'], ['I', 'Izin', '#2b6cb0'], ['A', 'Alpa', '#b5482f']].map(([k, l, c]) => `
          <div class="funnel-row"><div class="nm">${l}</div>
            <div class="bar" style="width:${Math.max(2, 100 * (att[k] || 0) / tot)}%;background:${c}"></div>
            <div class="nv">${att[k] || 0}</div></div>`).join('')}
        <div class="legend" style="margin-top:12px">Rasio kehadiran ${pct}%</div>
      </div></div>
  </div>`;
}

/* ================================================================ portal wali */
async function renderPortal() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('portal'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  S.cache.portal = d;
  if (d.ref_date) $('#refBadge').textContent = 'Data per ' + tgl(d.ref_date);
  if (!d.children.length) { v.innerHTML = '<div class="empty">Belum ada data murid yang terhubung dengan akun ini.</div>'; return; }

  v.innerHTML = d.children.map((c, idx) => {
    const st = c.student, a = c.attendance;
    const scaleCount = {}; (c.assessments || []).forEach(x => scaleCount[x.scale] = (scaleCount[x.scale] || 0) + 1);
    return `
    <div class="section-title">${idx === 0 ? 'Data anak' : ''}</div>
    <div class="card" style="margin-bottom:16px"><div class="card-body" style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
      <div class="avatar" style="width:54px;height:54px;font-size:18px">${initials(st.full_name)}</div>
      <div style="flex:1;min-width:220px">
        <h2 style="font-size:18px;color:#0f4d3a">${esc(st.full_name)}</h2>
        <div style="color:#6b7c74;font-size:12.5px">${esc(st.nis || '')} · ${esc(st.class_name || '')} · ${esc(st.program || '')}</div>
      </div>
      <div style="text-align:right">
        <div style="font-size:11.5px;color:#6b7c74;font-weight:650">TUNGGAKAN</div>
        <div style="font-size:20px;font-weight:750;color:${c.outstanding ? '#b5482f' : '#0f4d3a'}">${rp(c.outstanding)}</div>
      </div>
    </div></div>

    <div class="grid g4">
      <div class="card kpi blue"><div class="bar"></div><div class="lbl">Kehadiran</div>
        <div class="val">${a.pct}%</div><div class="sub">${a.h || 0} hadir dari ${a.n || 0} hari</div></div>
      <div class="card kpi gold"><div class="bar"></div><div class="lbl">Setoran Hafalan</div>
        <div class="val">${(c.tahfidz || []).length}</div><div class="sub">6 terakhir ditampilkan</div></div>
      <div class="card kpi"><div class="bar"></div><div class="lbl">Capaian BSB</div>
        <div class="val">${scaleCount.BSB || 0}</div><div class="sub">dari ${(c.assessments || []).length} indikator</div></div>
      <div class="card kpi"><div class="bar"></div><div class="lbl">Wali</div>
        <div class="val sm" style="font-size:15px">${esc((c.guardians[0] || {}).full_name || '—')}</div>
        <div class="sub">${esc((c.guardians[0] || {}).relation || '')}</div></div>
    </div>

    <div class="grid g2" style="margin-top:16px;align-items:start">
      <div class="card"><div class="card-head"><h3>Tagihan Belum Lunas</h3><small>${(c.invoices || []).length} tagihan</small></div>
        <div class="tablewrap"><table><thead><tr><th>Periode</th><th>Jatuh tempo</th><th class="num">Sisa</th><th></th></tr></thead>
        <tbody>${(c.invoices || []).map(i => `<tr><td>${bulan(i.period)}</td><td>${tgl(i.due_date)}</td>
          <td class="num">${rp(i.outstanding)}</td>
          <td><button class="btn-ghost" style="background:#f7efd6;color:#7a5f10;padding:4px 8px" data-print="tagihan" data-id="${i.id}">cetak</button></td></tr>`).join('')
          || '<tr><td colspan="4" style="text-align:center;color:#6b7c74;padding:21px">Alhamdulillah, tidak ada tunggakan</td></tr>'}</tbody></table></div></div>

      <div class="card"><div class="card-head"><h3>Pembayaran Terakhir</h3></div>
        <div class="card-body"><div class="list">
        ${(c.payments || []).map(p => `<div class="li"><div><div class="t">${esc(p.receipt_no)}</div>
          <div class="s">${tgl(p.date)} · ${esc(p.method)}</div></div><div class="r">${rp(p.amount)}</div></div>`).join('')
          || '<div class="empty">Belum ada pembayaran</div>'}</div></div></div>
    </div>

    <div class="grid g2" style="margin-top:16px;align-items:start">
      <div class="card"><div class="card-head"><h3>Hafalan Terakhir</h3></div>
        <div class="tablewrap"><table><thead><tr><th>Tanggal</th><th>Surah</th><th>Ayat</th><th>Kelancaran</th></tr></thead>
        <tbody>${(c.tahfidz || []).map(t => `<tr><td>${tgl(t.date)}</td><td>${esc(t.surah || '')}</td>
          <td>${t.ayah_from}–${t.ayah_to}</td><td>${cell(t.fluency, 'fluency')}</td></tr>`).join('')
          || '<tr><td colspan="4" style="text-align:center;color:#6b7c74;padding:21px">Belum ada setoran</td></tr>'}</tbody></table></div></div>

      <div class="card"><div class="card-head"><h3>Pengumuman Sekolah</h3></div>
        <div class="card-body"><div class="list">
        ${(d.announcements || []).map(n => `<div class="li"><div><div class="t">${esc(n.title)}</div>
          <div class="s">${esc((n.body || '').slice(0, 90))}…</div></div><div class="r">${tgl(n.publish_at)}</div></div>`).join('')}
        </div></div></div>
    </div>
    <div style="height:26px"></div>`;
  }).join('') + `
    <div class="card" style="border:1.5px solid #c9a227;background:linear-gradient(180deg,#fffdf5,#fdfbf6)">
      <div class="card-head"><h3>Kode akses kiosk</h3><small>untuk layar lobi sekolah</small></div>
      <div class="card-body" style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
        <div style="flex:1;min-width:240px;font-size:12.5px;color:#22312b;line-height:1.7">
          Tidak nyaman mengetik NIS di layar lobi? Buat <b>kode sekali pakai</b> di sini lalu masukkan
          6 angkanya pada kiosk (tab <i>Kode wali</i>). Kode berlaku <b>5 menit</b> dan hangus setelah dipakai.
        </div>
        <div style="text-align:center">
          <div id="kodeBox" style="min-width:190px;padding:12px 16px;border-radius:12px;background:#0f4d3a;
            color:#f7efd6;font-size:26px;font-weight:800;letter-spacing:4px">— — — — — —</div>
          <div id="kodeNote" style="font-size:11.5px;color:#6b7c74;margin-top:6px">belum ada kode aktif</div>
          <button class="btn btn-primary" id="btnKodePortal" style="width:auto;margin-top:10px">Buat kode akses kiosk</button>
        </div>
      </div></div>
    <div class="card" style="margin-top:16px"><div class="card-head"><h3>Agenda Terdekat</h3></div>
      <div class="card-body"><div class="list">
      ${(d.events || []).map(e => `<div class="li"><div><div class="t">${esc(e.title)}</div>
        <div class="s">${esc(e.type)} · ${esc(e.location || '')}</div></div><div class="r">${tgl(e.date_start)}</div></div>`).join('')}
      </div></div></div>`;

  const btnK = $('#btnKodePortal');
  const peran = (S.meta.user || {}).role;
  if (btnK && peran !== 'orang_tua') {
    btnK.disabled = true; btnK.textContent = 'Khusus akun wali murid';
    btnK.style.opacity = '.6'; btnK.style.cursor = 'not-allowed';
    $('#kodeNote').textContent = 'Login sebagai akun wali untuk membuat kode';
  }
  if (btnK && peran === 'orang_tua') btnK.addEventListener('click', async () => {
    btnK.disabled = true; btnK.textContent = 'Membuat kode…';
    try {
      const r = await api('portal/kode', { method: 'POST' });
      $('#kodeBox').textContent = r.kode.split('').join(' ');
      let sisa = r.detik || 300;
      const anak = r.murid ? `${r.murid} · ${r.nis || ''}` : '';
      $('#kodeNote').textContent = `berlaku ${Math.floor(sisa / 60)} menit · ${anak}`;
      clearInterval(S.cache.kodeTimer);
      S.cache.kodeTimer = setInterval(() => {
        sisa -= 1;
        if (sisa <= 0) {
          clearInterval(S.cache.kodeTimer);
          $('#kodeBox').textContent = '— — — — — —';
          $('#kodeNote').textContent = 'kode kedaluwarsa — buat kode baru';
          return;
        }
        $('#kodeNote').textContent = `sisa ${Math.floor(sisa / 60)}:${String(sisa % 60).padStart(2, '0')} · ${anak}`;
      }, 1000);
    } catch (e) { toast(e.message, 'bad'); $('#kodeNote').textContent = e.message; }
    finally { btnK.disabled = false; btnK.textContent = 'Buat kode akses kiosk'; }
  });
}

/* ================================================================ pengaturan */
async function renderSettings() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let st;
  try { st = await api('settings'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const LABELS = {
    school_name: 'Nama Sekolah', school_short: 'Nama Pendek', foundation: 'Yayasan',
    tagline: 'Tagline', address: 'Alamat', phone: 'Telepon', email: 'Email', npsn: 'NPSN',
    currency: 'Mata Uang', fiscal_year_start: 'Awal Tahun Buku (bulan)', attendance_cutoff: 'Batas Jam Masuk',
  };
  const keys = Object.keys(LABELS).filter(k => k in st);
  v.innerHTML = `<div class="card"><div class="card-head"><h3>Identitas Sekolah</h3><small>tampil pada kuitansi dan halaman cetak</small></div>
    <div class="card-body"><div class="grid g2">
      ${keys.map(k => `<label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74">
        ${esc(LABELS[k])}<input id="set_${k}" value="${esc(st[k] ?? '')}"
        style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6"></label>`).join('')}
    </div>
    <div style="margin-top:18px;display:flex;gap:9px">
      <button class="btn btn-primary" id="saveSet" style="width:auto">Simpan Pengaturan</button>
      <span style="font-size:12px;color:#6b7c74;align-self:center">Tanggal acuan data: <b>${esc(st.data_reference_date || '—')}</b></span>
    </div></div></div>
  <div class="card" id="faCard" style="margin-top:16px"></div>
  <div class="card" id="intCard" style="margin-top:16px"></div>
  <div class="card" style="margin-top:16px">
    <div class="card-head"><h3>Rekening Penerimaan</h3><small>tampil di halaman bayar publik</small></div>
    <div class="card-body"><div class="grid g2">
      ${['bank_name', 'bank_account', 'bank_holder', 'payment_note'].filter(k => k in st).map(k => `
        <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74">
          ${esc({ bank_name: 'Nama Bank', bank_account: 'Nomor Rekening', bank_holder: 'Atas Nama',
                  payment_note: 'Catatan Pembayaran' }[k])}
          <input id="set_${k}" value="${esc(st[k] ?? '')}"
            style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;
                   border-radius:8px;background:#fbfaf6"></label>`).join('')}
    </div>
    <div style="margin-top:14px"><button class="btn btn-primary" id="saveBank" style="width:auto">Simpan Rekening</button></div>
    </div></div>`;
  render2FACard();
  renderIntegrationCard();
  $('#saveSet').addEventListener('click', async () => {
    const body = {};
    keys.forEach(k => { const el = $('#set_' + k); if (el) body[k] = el.value; });
    try { await api('settings', { method: 'PUT', body: JSON.stringify(body) }); toast('Pengaturan disimpan', 'ok'); }
    catch (e) { toast(e.message, 'bad'); }
  });
  const sb = $('#saveBank');
  if (sb) sb.addEventListener('click', async () => {
    const body = {};
    ['bank_name', 'bank_account', 'bank_holder', 'payment_note'].forEach(k => {
      const el = $('#set_' + k); if (el) body[k] = el.value;
    });
    try { await api('settings', { method: 'PUT', body: JSON.stringify(body) }); toast('Rekening disimpan', 'ok'); }
    catch (e) { toast(e.message, 'bad'); }
  });
}

/* ================================================================ audit log */
async function renderAudit() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let rows;
  try { rows = await api('audit'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  v.innerHTML = `<div class="card"><div class="card-head"><h3>Audit Log</h3><small>100 aktivitas terakhir</small></div>
    <div class="tablewrap"><table><thead><tr><th>Waktu</th><th>Pengguna</th><th>Aksi</th><th>Entitas</th><th>Rincian</th><th>IP</th></tr></thead>
    <tbody>${rows.map(r => `<tr><td>${esc(r.created_at)}</td><td>${esc(r.username || '—')}</td>
      <td><span class="badge b-gray">${esc(r.action)}</span></td><td>${esc(r.entity || '—')}${r.entity_id ? ' #' + r.entity_id : ''}</td>
      <td style="color:#6b7c74;font-size:12px">${esc((r.detail || '').slice(0, 70))}</td><td>${esc(r.ip || '—')}</td></tr>`).join('')}
    </tbody></table></div></div>`;
}

/* ================================================================ sistem */
async function renderSystem() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('system'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  setTimeout(() => renderJobsCard(), 60);
  v.innerHTML = `
  <div class="grid g4">
    <div class="card kpi"><div class="bar"></div><div class="lbl">Ukuran Basis Data</div>
      <div class="val sm">${(d.db_size / 1024 / 1024).toFixed(2)} MB</div><div class="sub">SQLite ${esc(d.sqlite)}</div></div>
    <div class="card kpi blue"><div class="bar"></div><div class="lbl">Sesi Aktif</div>
      <div class="val">${d.sessions_active}</div><div class="sub">kedaluwarsa otomatis 12 jam</div></div>
    <div class="card kpi"><div class="bar"></div><div class="lbl">Murid Terdaftar</div>
      <div class="val">${nf.format(d.counts.students)}</div><div class="sub">seluruh status</div></div>
    <div class="card kpi gold"><div class="bar"></div><div class="lbl">Baris Jurnal</div>
      <div class="val sm">${nf.format(d.counts.journal_lines)}</div><div class="sub">${nf.format(d.counts.journals)} jurnal</div></div>
  </div>

  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="card-head"><h3>Jumlah Data</h3></div>
      <div class="tablewrap"><table><tbody>
      ${Object.entries(d.counts).map(([k, n]) => `<tr><td style="text-transform:capitalize">${esc(k.replace('_', ' '))}</td>
        <td class="num"><b>${nf.format(n)}</b></td></tr>`).join('')}
      </tbody></table></div></div>

    <div class="card"><div class="card-head"><h3>Pemeliharaan</h3></div>
      <div class="card-body">
        <p style="font-size:12.5px;color:#6b7c74;margin-bottom:14px">Unduh salinan basis data untuk pencadangan.
          Simpan di tempat terpisah, minimal 7 salinan terakhir.</p>
        <button class="btn btn-primary" id="bkBtn" style="width:auto;margin-bottom:10px">Unduh Backup (.db)</button><br>
        <button class="btn btn-outline" id="cleanBtn" style="margin-bottom:18px">Bersihkan Sesi Kedaluwarsa</button>
        <div class="legend">Akun pengguna</div>
        <div class="list">${d.users.map(u => `<div class="li"><div><div class="t">${esc(u.username)}</div>
          <div class="s">${esc(u.role)}</div></div><div class="r">${u.is_active
            ? '<span class="badge b-green">aktif</span>' : '<span class="badge b-gray">nonaktif</span>'}</div></div>`).join('')}</div>
      </div></div>
  </div>`;

  $('#bkBtn').addEventListener('click', async () => {
    try {
      const res = await fetch('/api/backup?t=' + encodeURIComponent(S.token));
      if (!res.ok) throw new Error('Backup gagal (' + res.status + ')');
      const blob = await res.blob();
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'sims-backup-' + new Date().toISOString().slice(0, 10) + '.db';
      document.body.appendChild(a); a.click(); a.remove();
      toast('Backup diunduh', 'ok');
    } catch (e) { toast(e.message, 'bad'); }
  });
  $('#cleanBtn').addEventListener('click', async () => {
    try { const r = await api('admin/cleanup-sessions', { method: 'POST' }); toast(`${r.deleted} sesi dibersihkan`, 'ok'); renderSystem(); }
    catch (e) { toast(e.message, 'bad'); }
  });
}

/* ================================================================ ganti kata sandi */
function openPasswordModal(force) {
  FORM_CTX = { rk: '__pwd', row: force ? { force: true } : null };
  $('#modalTitle').textContent = force ? 'Wajib Ganti Kata Sandi' : 'Ganti Kata Sandi';
  $('#modalCancel').classList.toggle('hidden', !!force);
  $('#modalClose').classList.toggle('hidden', !!force);
  $('#modalSave').classList.remove('hidden');
  $('#modalSave').textContent = 'Simpan';
  $('#modalForm').innerHTML = `
    <label class="wide">Kata sandi lama<input type="password" name="old_password"></label>
    <label class="wide">Kata sandi baru (minimal 8 karakter)<input type="password" name="new_password"></label>
    <label class="wide">Ulangi kata sandi baru<input type="password" name="confirm"></label>
    ${force ? '<p style="font-size:12.5px;color:#7a5f10;background:#f7efd6;padding:10px 12px;border-radius:8px;line-height:1.5">Akun ini memakai kata sandi sementara. Anda harus menggantinya sebelum dapat memakai sistem.</p>' : ''}`;
  $('#modal').classList.remove('hidden');
}

/* ---------------------------------------------------------------- start */
boot();
/* ============================================================================
   v1.2 — impor Excel, WhatsApp, pembayaran daring, 2FA, perpustakaan, kantin
   ============================================================================ */

/* ---------------------------------------------------------------- util baru */
function b64Of(file) {
  return new Promise((res, rej) => {
    const fr = new FileReader();
    fr.onload = () => res(String(fr.result).split(',')[1] || '');
    fr.onerror = () => rej(new Error('Gagal membaca berkas'));
    fr.readAsDataURL(file);
  });
}

function modalShell(title, body, saveLabel, action) {
  FORM_CTX = { rk: '__shell', row: null, mode: 'shell', action: action || null };
  $('#modalTitle').textContent = title;
  $('#modalForm').innerHTML = body;
  const sv = $('#modalSave'), cc = $('#modalCancel');
  $('#modalClose').classList.remove('hidden');
  if (saveLabel) {
    sv.classList.remove('hidden'); sv.disabled = false; sv.textContent = saveLabel;
  } else {
    sv.classList.add('hidden');
  }
  cc.textContent = 'Tutup';
  $('#modal').classList.remove('hidden');
  return sv;
}

/* ---------------------------------------------------------------- impor berkas */
let IMP = { rk: null, file: null, name: '', total: 0 };

async function openImport(rk) {
  const r = S.meta.resources[rk];
  IMP = { rk, file: null, name: '', total: 0 };
  modalShell(`Impor ${r.label}`, `
    <div class="imp-box">
      <p class="imp-hint">Unggah berkas <b>.xlsx</b> atau <b>.csv</b>. Baris pertama harus berisi
         judul kolom. Nama kolom boleh memakai label formulir (contoh: <i>Nama Lengkap</i>) atau
         nama kolom teknis (<i>full_name</i>).</p>
      <div class="imp-row">
        <input type="file" id="impFile" accept=".xlsx,.csv,text/csv">
        <a class="btn btn-outline" id="impTpl" style="padding:9px 14px;width:auto;text-decoration:none"
           href="/api/import/template?resource=${rk}&t=${encodeURIComponent(S.token)}">Unduh templat</a>
      </div>
      <div id="impPrev"></div>
    </div>`,
    'Impor', runImport);
  const goBtn = $('#modalSave');
  goBtn.disabled = true;
  goBtn.textContent = 'Pilih berkas dulu';
  $('#impFile').addEventListener('change', async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    IMP.file = f; IMP.name = f.name;
    $('#impPrev').innerHTML = '<div class="spinner"></div>';
    try {
      const content = await b64Of(f);
      const d = await api('import/preview', {
        method: 'POST', body: JSON.stringify({ resource: rk, filename: f.name, content })
      });
      IMP.total = d.total;
      renderImportPreview(d);
      const goBtn = $('#modalSave');
      goBtn.disabled = false;
      goBtn.textContent = `Impor ${nf.format(d.total)} baris`;
    } catch (err) {
      $('#impPrev').innerHTML = `<div class="empty">${esc(err.message)}</div>`;
    }
  });
}

function renderImportPreview(d) {
  const cols = d.columns.map(c => `<span class="imp-chip">${esc(c.header)} → <b>${esc(c.label)}</b></span>`).join('');
  const unknown = d.unknown.length
    ? `<p class="imp-warn">Kolom tidak dikenali dan akan dilewati: ${d.unknown.map(esc).join(', ')}</p>` : '';
  const head = d.columns.map(c => `<th>${esc(c.header)}</th>`).join('');
  const rows = d.sample.slice(0, 6).map(r => `<tr>${d.columns.map(c => `<td>${esc(r[c.field] ?? '')}</td>`).join('')}</tr>`).join('');
  $('#impPrev').innerHTML = `
    <div class="imp-cols">${cols}</div>${unknown}
    <div class="tablewrap" style="max-height:260px;border:1px solid #e6e3d9;border-radius:9px">
      <table><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table>
    </div>
    <p class="imp-hint" style="margin-top:8px">Menampilkan ${Math.min(6, d.sample.length)}
       dari ${nf.format(d.total)} baris. Baris yang datanya tidak lengkap akan dilaporkan gagal
       dan tidak menghentikan baris lain.</p>`;
}

async function runImport() {
  if (!IMP.file) return;
  const btn = $('#modalSave'); btn.disabled = true; btn.textContent = 'Memproses…';
  try {
    const content = await b64Of(IMP.file);
    const d = await api('import/run', {
      method: 'POST', body: JSON.stringify({ resource: IMP.rk, filename: IMP.name, content })
    });
    const bad = d.failed.length
      ? `<div class="imp-warn"><b>${d.failed.length} baris gagal:</b><ul>` +
        d.failed.slice(0, 8).map(f => `<li>Baris ${f.row}: ${esc(f.error)}</li>`).join('') +
        `</ul></div>` : '';
    modalShell('Hasil Impor', `
      <div class="imp-box">
        <p style="font-size:14px"><b>${nf.format(d.created)}</b> baris masuk dari
           ${nf.format(d.total)} baris pada berkas.</p>${bad}
      </div>`);
    loadTable(IMP.rk);
  } catch (err) {
    toast(err.message, 'bad');
    btn.disabled = false; btn.textContent = 'Impor';
  }
}

/* ---------------------------------------------------------------- whatsapp */
async function sendWA(kind, id) {
  try {
    const d = await api('wa/prepare', {
      method: 'POST', body: JSON.stringify({ kind, ref_id: id })
    });
    modalShell('Kirim WhatsApp', `
      <div class="imp-box">
        <p class="imp-hint">Pesan disiapkan dari templat sekolah dan sudah masuk ke Outbox
           WhatsApp. Nomor: <b>${esc(d.phone || '—')}</b></p>
        <textarea readonly style="width:100%;min-height:130px;padding:11px;border:1.5px solid #e3e0d6;
          border-radius:9px;background:#fbfaf6;font-size:13px;line-height:1.55">${esc(d.text)}</textarea>
        <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap">
          ${d.wa_url ? `<a class="btn btn-primary" style="width:auto;text-decoration:none"
             href="${esc(d.wa_url)}" target="_blank" rel="noopener">Buka WhatsApp</a>` : ''}
          <button class="btn btn-outline" id="waCopy" type="button">Salin teks</button>
        </div>
        ${d.wa_url ? '' : '<p class="imp-warn">Nomor wali belum tersedia. Perbarui data orang tua.</p>'}
      </div>`);
    $('#waCopy').addEventListener('click', () => {
      navigator.clipboard?.writeText(d.text);
      toast('Teks disalin', 'ok');
    });
  } catch (e) { toast(e.message, 'bad'); }
}

async function openTunggakan() {
  modalShell('Notifikasi Tunggakan', '<div class="spinner"></div>');
  try {
    const d = await api('r/invoices?size=100&filter.status=belum');
    const rows = d.rows.map(r => `<tr>
      <td>${esc(r.invoice_no)}</td><td>${esc(r.student_name || '')}</td>
      <td>${esc(bulan(r.period))}</td><td class="num">${rp(r.total - r.paid_amount)}</td>
      <td><button class="btn-ghost" style="background:#e7f4ec;color:#0f4d3a;padding:4px 8px"
          data-wa="tagihan" data-id="${r.id}">WA</button></td></tr>`).join('');
    modalShell('Notifikasi Tunggakan', `
      <div class="imp-box"><p class="imp-hint">${nf.format(d.total)} tagihan belum lunas.
        Klik <b>WA</b> untuk menyiapkan pesan pengingat bagi tiap wali.</p>
        <div class="tablewrap" style="max-height:360px">
        <table><thead><tr><th>Tagihan</th><th>Murid</th><th>Periode</th><th>Sisa</th><th></th></tr></thead>
        <tbody>${rows || '<tr><td colspan="5">Tidak ada tunggakan</td></tr>'}</tbody></table></div>
      </div>`);
  } catch (e) {
    modalShell('Notifikasi Tunggakan', `<div class="empty">${esc(e.message)}</div>`);
  }
}

/* ---------------------------------------------------------------- tautan bayar */
async function openPayLink(id) {
  try {
    const d = await api('paylink?invoice_id=' + id);
    modalShell('Tautan Pembayaran', `
      <div class="imp-box">
        <p class="imp-hint">Kirimkan tautan ini kepada wali. Halaman dapat dibuka tanpa login,
           hanya menampilkan tagihan yang bersangkutan.</p>
        <input readonly id="plUrl" value="${esc(d.url)}"
          style="width:100%;padding:11px;border:1.5px solid #e3e0d6;border-radius:9px;
                 background:#fbfaf6;font-size:12.5px">
        <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap">
          <button class="btn btn-outline" id="plCopy" type="button">Salin tautan</button>
          <a class="btn btn-primary" style="width:auto;text-decoration:none" target="_blank"
             rel="noopener" href="${esc(d.url)}">Buka halaman</a>
        </div>
      </div>`);
    $('#plCopy').addEventListener('click', () => {
      navigator.clipboard?.writeText(d.url); toast('Tautan disalin', 'ok');
    });
  } catch (e) { toast(e.message, 'bad'); }
}

/* ---------------------------------------------------------------- verifikasi bayar */
async function verifyPay(id, reject) {
  const label = reject ? 'Tolak konfirmasi pembayaran ini?' : 'Verifikasi dan catat sebagai pembayaran?';
  if (!confirm(label)) return;
  try {
    const d = await api(`r/payment_requests/${id}/${reject ? 'reject' : 'verify'}`,
      { method: 'POST', body: JSON.stringify({}) });
    toast(reject ? 'Konfirmasi ditolak' : 'Pembayaran dicatat: ' + (d.payment?.receipt_no || ''), 'ok');
    loadTable('payment_requests');
  } catch (e) { toast(e.message, 'bad'); }
}

async function resetPassword(id, username) {
  if (!confirm(`Setel ulang kata sandi akun "${username}"? Pengguna akan diminta menggantinya saat masuk.`)) return;
  try {
    const d = await api(`r/users/${id}/reset-password`, { method: 'POST', body: JSON.stringify({}) });
    toast('Kata sandi sementara: ' + d.password, 'ok');
  } catch (e) { toast(e.message, 'bad'); }
}

/* ---------------------------------------------------------------- 2FA */
async function render2FACard() {
  const el = $('#faCard'); if (!el) return;
  const on = !!S.meta.user.totp_enabled;
  el.innerHTML = `<div class="card-head"><h3>Verifikasi Dua Langkah</h3>
      <small>${on ? 'aktif' : 'belum aktif'}</small></div>
    <div class="card-body">
      <p style="font-size:13px;color:#5f7168;line-height:1.6;margin-bottom:14px">
        Kode 6 digit dari aplikasi autentikator (Google Authenticator, Authy, Microsoft
        Authenticator) diminta setiap kali masuk. Disarankan untuk akun administrator dan bendahara.
      </p>
      <div id="faBody"></div>
    </div>`;
  const body = $('#faBody');
  if (on) {
    body.innerHTML = `<button class="btn btn-outline" id="faOff" style="width:auto">Nonaktifkan 2FA</button>`;
    $('#faOff').addEventListener('click', async () => {
      const pw = prompt('Masukkan kata sandi Anda untuk menonaktifkan 2FA:');
      if (!pw) return;
      try {
        await api('auth/2fa/disable', { method: 'POST', body: JSON.stringify({ password: pw }) });
        S.meta.user.totp_enabled = 0; toast('2FA dinonaktifkan', 'ok'); render2FACard();
      } catch (e) { toast(e.message, 'bad'); }
    });
    return;
  }
  body.innerHTML = `<button class="btn btn-primary" id="faOn" style="width:auto">Aktifkan 2FA</button>`;
  $('#faOn').addEventListener('click', async () => {
    try {
      const d = await api('auth/2fa/setup', { method: 'POST', body: JSON.stringify({}) });
      body.innerHTML = `
        <p style="font-size:13px;margin-bottom:10px">1. Buka aplikasi autentikator, pilih
           <b>Tambah akun → Masukkan kunci manual</b>.</p>
        <p style="font-size:13px;margin-bottom:6px">2. Nama akun: <b>Al-Multazam SIMS</b> ·
           jenis: <b>Berbasis waktu (TOTP)</b></p>
        ${d.qr ? `<div style="text-align:center;margin-bottom:12px">
          <img src="${d.qr}" alt="QR 2FA" style="width:180px;height:180px;border:1px solid #e6e3d9;border-radius:10px;padding:6px;background:#fff">
          <div style="font-size:11.5px;color:#6b7c74;margin-top:6px">Pindai dengan aplikasi autentikator</div>
        </div>` : ''}
        <div class="imp-secret">${esc(d.secret.replace(/(.{4})/g, '$1 ').trim())}</div>
        <p style="font-size:12px;color:#6b7c74;margin-bottom:12px">Kunci di atas setara dengan
           tautan <code style="font-size:11px">${esc(d.uri.slice(0, 46))}…</code></p>
        <p style="font-size:13px;margin-bottom:6px">3. Masukkan kode 6 digit yang muncul:</p>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <input id="faCode" inputmode="numeric" maxlength="6" placeholder="000000"
            style="width:130px;padding:10px 12px;border:1.5px solid #e3e0d6;border-radius:9px;
                   letter-spacing:3px;font-size:15px;background:#fbfaf6">
          <button class="btn btn-primary" id="faOk" style="width:auto">Aktifkan</button>
        </div>`;
      $('#faOk').addEventListener('click', async () => {
        try {
          const r = await api('auth/2fa/enable', {
            method: 'POST', body: JSON.stringify({ code: $('#faCode').value })
          });
          S.meta.user.totp_enabled = 1;
          modalShell('Kode Pemulihan', `
            <div class="imp-box">
              <p class="imp-hint">Simpan kode ini di tempat aman. Setiap kode hanya dapat
                 dipakai sekali bila aplikasi autentikator tidak dapat diakses.</p>
              <div class="imp-secret" style="line-height:2">${r.recovery_codes.map(esc).join('<br>')}</div>
              <p class="imp-warn">Kode tidak dapat ditampilkan lagi setelah jendela ini ditutup.</p>
            </div>`);
          render2FACard();
        } catch (e) { toast(e.message, 'bad'); }
      });
    } catch (e) { toast(e.message, 'bad'); }
  });
}

/* ---------------------------------------------------------------- rekap perpustakaan */
async function renderLibrary() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('library/summary'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const chips = d.by_category.map(c => `<span class="imp-chip">${esc(c.category || '—')} · ${c.n}</span>`).join('');
  v.innerHTML = `
  <div class="grid g4">
    <div class="card kpi"><div class="bar"></div><div class="lbl">Judul Buku</div>
      <div class="val">${nf.format(d.books.n)}</div><div class="sub">${nf.format(d.books.c)} eksemplar</div></div>
    <div class="card kpi blue"><div class="bar"></div><div class="lbl">Sedang Dipinjam</div>
      <div class="val">${d.active_loans}</div><div class="sub">belum dikembalikan</div></div>
    <div class="card kpi red"><div class="bar"></div><div class="lbl">Terlambat</div>
      <div class="val">${d.overdue.n}</div><div class="sub">denda ${rp(d.overdue.fine)}</div></div>
    <div class="card kpi gold"><div class="bar"></div><div class="lbl">Kategori</div>
      <div class="val">${d.by_category.length}</div><div class="sub">ragam koleksi</div></div>
  </div>
  <div class="grid g2" style="margin-top:16px;align-items:start">
    <div class="card"><div class="card-head"><h3>Peminjaman Terbaru</h3></div>
      <div class="tablewrap"><table><thead><tr><th>Tanggal</th><th>Peminjam</th><th>Judul</th><th>Status</th></tr></thead>
      <tbody>${d.recent.map(r => `<tr><td>${tgl(r.loan_date)}</td><td>${esc(r.student_name)}</td>
        <td>${esc(r.title)}</td><td>${r.overdue ? '<span class="badge b-red">terlambat</span>'
        : `<span class="badge b-green">${esc(r.status)}</span>`}</td></tr>`).join('')}</tbody></table></div></div>
    <div class="card"><div class="card-head"><h3>Peminjam Teraktif</h3></div>
      <div class="card-body">${d.top_borrowers.map(b => `<div class="mini-row">
        <span>${esc(b.full_name)}</span><b>${b.n} buku</b></div>`).join('')}
        <div style="margin-top:16px">${chips}</div></div></div>
  </div>`;
}

/* ---------------------------------------------------------------- rekap kantin */
async function renderCanteen() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('canteen/summary'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const methods = d.by_method.map(m => `<span class="imp-chip">${esc(m.method)} · ${rp(m.t)}</span>`).join('');
  v.innerHTML = `
  <div class="grid g4">
    <div class="card kpi"><div class="bar"></div><div class="lbl">Omzet Hari Ini</div>
      <div class="val sm">${rp(d.today.t)}</div><div class="sub">${d.today.n} transaksi</div></div>
    <div class="card kpi blue"><div class="bar"></div><div class="lbl">Omzet Bulan Ini</div>
      <div class="val sm">${rp(d.month.t)}</div><div class="sub">${d.month.n} transaksi</div></div>
    <div class="card kpi gold"><div class="bar"></div><div class="lbl">Saldo Murid</div>
      <div class="val sm">${rp(d.wallet_total)}</div><div class="sub">titipan yang belum terpakai</div></div>
    <div class="card kpi red"><div class="bar"></div><div class="lbl">Stok Menipis</div>
      <div class="val">${d.low_stock.length}</div><div class="sub">≤ 30 unit</div></div>
  </div>
  <div class="grid g2" style="margin-top:16px;align-items:start">
    <div class="card"><div class="card-head"><h3>Produk Terlaris</h3></div>
      <div class="card-body">${d.top_products.map((p, i) => `<div class="mini-row">
        <span>${i + 1}. ${esc(p.name)}</span><b>${rp(p.total)}</b></div>`).join('')}
        <div style="margin-top:16px">${methods}</div></div></div>
    <div class="card"><div class="card-head"><h3>Penjualan 14 Hari Terakhir</h3></div>
      <div class="card-body">
        ${lineChart(d.daily.map(x => ({ label: x.date.slice(5), v: x.t })), 'label', 'v', '#0f4d3a')}
        ${d.low_stock.length ? `<div style="margin-top:14px"><b style="font-size:12.5px">Perlu restok:</b>
          ${d.low_stock.map(s => `<div class="mini-row"><span>${esc(s.name)}</span><b>${s.stock}</b></div>`).join('')}</div>` : ''}
      </div></div>
  </div>`;
}

/* ---------------------------------------------------------------- pengait klik */
document.addEventListener('click', (e) => {
  const w = e.target.closest('[data-wa]');
  if (w) { sendWA(w.dataset.wa, w.dataset.id); return; }
  const pl = e.target.closest('[data-paylink]');
  if (pl) { openPayLink(pl.dataset.paylink); return; }
  const vf = e.target.closest('[data-verify]');
  if (vf) { verifyPay(vf.dataset.verify, vf.dataset.reject === '1'); return; }
  const rs = e.target.closest('[data-reset]');
  if (rs) { resetPassword(rs.dataset.reset, rs.dataset.user); return; }
  const ch = e.target.closest('[data-charge]');
  if (ch) { chargeInvoice(ch.dataset.charge); return; }
  const rp2 = e.target.closest('[data-rapor]');
  if (rp2 && !e.target.closest('[data-rapor-cell]')) { go('rapor/' + rp2.dataset.rapor + '/1'); return; }
}, true);
/* ============================================================================
   v1.3 — antrean WhatsApp, rapor massal, integrasi, penjadwal
   ============================================================================ */

/* ---------------------------------------------------------------- antrean WA */
async function renderWAQueue() {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api('wa/queue'); } catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const total = d.counts.reduce((a, c) => a + c.n, 0);
  const chip = (s) => {
    const n = (d.counts.find(c => c.status === s) || {}).n || 0;
    return `<span class="imp-chip">${s} · ${n}</span>`;
  };
  const row = (r) => `<tr><td>${esc((r.created_at || '').slice(0, 16))}</td>
      <td>${esc(r.phone || '—')}</td><td><span class="badge b-gold">${esc(r.kind || '')}</span></td>
      <td style="max-width:340px;color:#5f7168;font-size:12px">${esc((r.body || '').slice(0, 90))}…</td>
      <td>${r.attempts || 0}</td>
      <td>${r.last_error ? `<span style="color:#b5482f;font-size:11.5px">${esc(r.last_error.slice(0, 60))}</span>` : '—'}</td>
      <td>${r.id && r.status_gagal ? `<button class="btn-ghost" style="background:#f7efd6;color:#7a5f10;padding:4px 8px" data-retry="${r.id}">ulang</button>` : ''}</td></tr>`;
  v.innerHTML = `
    <div class="card">
      <div class="card-head"><h3>Antrean WhatsApp</h3>
        <small>driver aktif: <b>${esc(d.driver)}</b>${d.ready ? '' : ' — belum siap: ' + esc(d.note)}</small></div>
      <div class="card-body">
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px">
          ${chip('siap')}${chip('terkirim')}${chip('gagal')}
          <span class="imp-chip">total · ${total}</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-primary" id="waSend" style="width:auto">Kirim antrean sekarang</button>
          <span style="font-size:12px;color:#6b7c74;align-self:center">
            ${d.driver === 'manual' ? 'Mode manual: pesan dibuka lewat tautan wa.me per pesan.' :
            'Pengiriman memakai kredensial yang tersimpan di Pengaturan.'}</span>
        </div>
      </div>
    </div>
    <div class="card" style="margin-top:16px">
      <div class="card-head"><h3>Menunggu Kirim</h3><small>${d.pending.length} pesan</small></div>
      <div class="tablewrap"><table>
        <thead><tr><th>Waktu</th><th>Nomor</th><th>Jenis</th><th>Isi</th><th>Coba</th><th>Galat</th><th></th></tr></thead>
        <tbody>${d.pending.map(row).join('') || '<tr><td colspan="7" style="text-align:center;color:#6b7c74">Antrean kosong</td></tr>'}</tbody>
      </table></div>
    </div>
    ${d.failed.length ? `<div class="card" style="margin-top:16px">
      <div class="card-head"><h3>Gagal Kirim</h3><small>${d.failed.length} pesan</small></div>
      <div class="tablewrap"><table>
        <thead><tr><th>Waktu</th><th>Nomor</th><th>Jenis</th><th>Isi</th><th>Coba</th><th>Galat</th><th></th></tr></thead>
        <tbody>${d.failed.map(r => row({ ...r, status_gagal: true })).join('')}</tbody>
      </table></div></div>` : ''}`;
  $('#waSend').addEventListener('click', async () => {
    const b = $('#waSend'); b.disabled = true; b.textContent = 'Mengirim…';
    try {
      const r = await api('wa/dispatch', { method: 'POST', body: JSON.stringify({}) });
      toast(r.detail, 'ok'); renderWAQueue();
    } catch (e) { toast(e.message, 'bad'); b.disabled = false; b.textContent = 'Kirim antrean sekarang'; }
  });
  $$('[data-retry]').forEach(b => b.addEventListener('click', async () => {
    try { await api(`r/wa_outbox/${b.dataset.retry}/retry`, { method: 'POST', body: '{}' }); toast('Dikembalikan ke antrean', 'ok'); renderWAQueue(); }
    catch (e) { toast(e.message, 'bad'); }
  }));
}

/* ---------------------------------------------------------------- rapor murid */
async function renderRapor(studentId, termId) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let d;
  try { d = await api(`reports/rapor?student_id=${studentId}&term_id=${termId || 1}`); }
  catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const s = d.student, att = d.attendance || {}, rc = d.report || {};
  const domains = Object.keys(d.domains).sort();
  const DOM = { NABP: 'Nilai Agama & Budi Pekerti', JD: 'Jati Diri', DLM: 'Dasar Literasi & Matematika' };
  const scaleRow = (a) => `<tr><td>${esc(a.tp_code)}</td><td>${esc(a.name || '')}</td>
      <td><span class="badge ${a.scale === 'BSB' ? 'b-green' : a.scale === 'BSH' ? 'b-blue' : a.scale === 'MB' ? 'b-gold' : 'b-red'}">${esc(a.scale)}</span></td>
      <td style="color:#6b7c74;font-size:11.5px">${esc(d.scale_label[a.scale] || '')}</td></tr>`;
  v.innerHTML = `
  <div class="card">
    <div class="card-head"><h3>Rapor Naratif — ${esc(s.full_name)}</h3>
      <div style="display:flex;gap:8px">
        <select id="rpTerm" style="padding:7px 10px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6;font-size:12px">
          <option value="1" ${(termId == 1) ? 'selected' : ''}>Semester 1</option>
          <option value="2" ${(termId == 2) ? 'selected' : ''}>Semester 2</option>
        </select>
        <button class="btn btn-primary" id="rpPrint" style="width:auto;padding:8px 14px">Cetak</button>
      </div></div>
    <div class="card-body">
      <div class="grid g4">
        <div><div class="lbl">Kelas</div><b>${esc(s.class_name || '—')}</b></div>
        <div><div class="lbl">Program</div><b>${esc(s.program || '—')}</b></div>
        <div><div class="lbl">NIS</div><b>${esc(s.nis || '—')}</b></div>
        <div><div class="lbl">Semester</div><b>${esc((d.term || {}).name || '—')}</b></div>
      </div>
      <div class="grid g4" style="margin-top:14px">
        <div><div class="lbl">Hadir</div><b>${att.h || 0}</b></div>
        <div><div class="lbl">Sakit</div><b>${att.s || 0}</b></div>
        <div><div class="lbl">Izin</div><b>${att.i || 0}</b></div>
        <div><div class="lbl">Alpa</div><b>${att.a || 0}</b></div>
      </div>
      ${rc.narrative ? `<div style="margin-top:18px;background:#fbfaf6;border-left:3px solid #0f4d3a;padding:14px 16px;border-radius:9px;font-size:13.5px;line-height:1.75">
        ${esc(rc.narrative)}</div>` : `<div class="imp-warn" style="margin-top:16px">Belum ada narasi. Buka menu <b>Rapor Kelas</b> lalu tekan "Susun narasi otomatis".</div>`}
    </div>
  </div>
  ${domains.map(dm => `<div class="card" style="margin-top:16px">
    <div class="card-head"><h3>${esc(DOM[dm] || dm)}</h3><small>${d.domains[dm].length} indikator</small></div>
    <div class="tablewrap"><table><thead><tr><th>Kode</th><th>Indikator</th><th>Capaian</th><th>Keterangan</th></tr></thead>
    <tbody>${d.domains[dm].map(scaleRow).join('')}</tbody></table></div></div>`).join('')}`;
  $('#rpTerm').addEventListener('change', e => go(`rapor/${studentId}/${e.target.value}`));
  $('#rpPrint').addEventListener('click', () => printRapor(d));
}

function printRapor(d) {
  const s = d.student, att = d.attendance || {}, rc = d.report || {};
  const DOM = { NABP: 'Nilai Agama & Budi Pekerti', JD: 'Jati Diri', DLM: 'Dasar Literasi & Matematika' };
  const rows = Object.keys(d.domains).sort().map(dm => `
    <tr><td colspan="3" style="background:#f2ede0;font-weight:700">${esc(DOM[dm] || dm)}</td></tr>
    ${d.domains[dm].map(a => `<tr><td style="width:14%">${esc(a.tp_code)}</td>
      <td>${esc(a.name || '')}</td><td style="width:18%;text-align:center"><b>${esc(a.scale)}</b></td></tr>`).join('')}`).join('');
  printDoc(`
    <h1>LAPORAN PERKEMBANGAN ANAK</h1>
    <div class="meta"><b>${esc(d.school.school_name)}</b><br>
      ${esc(d.school.address || '')}<br>${esc(d.school.phone || '')}</div>
    <table class="doc">
      <tr><td>Nama Anak</td><td><b>${esc(s.full_name)}</b></td></tr>
      <tr><td>NIS / Kelas</td><td>${esc(s.nis || '—')} · ${esc(s.class_name || '—')}</td></tr>
      <tr><td>Program</td><td>${esc(s.program || '—')}</td></tr>
      <tr><td>Semester</td><td>${esc((d.term || {}).name || '—')} · ${esc((d.term || {}).year || '')}</td></tr>
      <tr><td>Kehadiran</td><td>Hadir ${att.h || 0} · Sakit ${att.s || 0} · Izin ${att.i || 0} · Alpa ${att.a || 0}</td></tr>
      <tr><td>Setoran Tahfidz</td><td>${(d.tahfidz || {}).n || 0} setoran</td></tr>
    </table>
    <table class="doc" style="margin-top:14px"><thead><tr><th>Kode</th><th>Indikator</th><th>Capaian</th></tr></thead>
      <tbody>${rows}</tbody></table>
    <p style="margin-top:16px;font-size:12.5px;line-height:1.7"><b>Catatan ustadzah:</b><br>
      ${esc(rc.narrative || '—')}</p>
    <div class="sign">
      <div>Wali Kelas<br><br><br>______________________</div>
      <div>Kepala Sekolah<br><br><br>${esc((d.school.school_name || '').includes('Al-Multazam') ? 'Ustadzah Siti Nurhalizah, S.Pd.' : '______________________')}</div>
    </div>`);
}

/* ---------------------------------------------------------------- rapor kelas */
async function renderRaporKelas(classId, termId) {
  const v = $('#view');
  v.innerHTML = '<div class="spinner"></div>';
  let classes = [];
  try { classes = await api('r/classes?size=50').then(r => r.rows); } catch (e) { }
  classId = classId || (classes[0] ? classes[0].id : 0);
  let d;
  try { d = await api(`reports/rapor-kelas?class_id=${classId}&term_id=${termId || 1}`); }
  catch (e) { v.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const cellBadge = (sc) => sc ? `<span class="badge ${sc === 'BSB' ? 'b-green' : sc === 'BSH' ? 'b-blue' : sc === 'MB' ? 'b-gold' : 'b-red'}" style="font-size:10px;padding:1px 6px">${sc}</span>` : '<span style="color:#cfd8d2">·</span>';
  const head = d.codes.map(c => `<th title="${esc(c.name)}">${esc(c.code)}</th>`).join('');
  const rows = d.students.map(s => `<tr data-sid="${s.id}">
      <td style="white-space:nowrap">${esc(s.full_name)}<br><small style="color:#6b7c74">${esc(s.nis)}</small></td>
      ${d.codes.map(c => `<td style="text-align:center">${cellBadge((d.cells[s.id] || {})[c.code])}</td>`).join('')}
      <td><button class="btn-ghost" style="background:#e6eff8;color:#2b6cb0;padding:3px 8px" data-rapor-cell="${s.id}">rapor</button></td></tr>`).join('');
  v.innerHTML = `
  <div class="card">
    <div class="card-head"><h3>Rekap Capaian ${esc((d.class || {}).name || '')}</h3>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <select id="rkClass" style="padding:7px 10px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6;font-size:12px">
          ${classes.map(c => `<option value="${c.id}" ${c.id == classId ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}
        </select>
        <select id="rkTerm" style="padding:7px 10px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6;font-size:12px">
          <option value="1" ${(termId == 1) ? 'selected' : ''}>Semester 1</option>
          <option value="2" ${(termId == 2) ? 'selected' : ''}>Semester 2</option>
        </select>
      </div></div>
    <div class="card-body">
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px">
        <span class="imp-chip">BB · ${d.summary.BB}</span><span class="imp-chip">MB · ${d.summary.MB}</span>
        <span class="imp-chip">BSH · ${d.summary.BSH}</span><span class="imp-chip">BSB · ${d.summary.BSB}</span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn btn-primary" id="rkGen" style="width:auto">Susun narasi otomatis</button>
        <button class="btn btn-outline" id="rkImp" style="width:auto;padding:9px 14px">Impor nilai (Excel)</button>
      </div>
    </div>
  </div>
  <div class="card" style="margin-top:16px">
    <div class="tablewrap"><table class="rp-matrix">
      <thead><tr><th>Murid</th>${head}<th></th></tr></thead><tbody>${rows}</tbody></table></div>
  </div>`;
  $('#rkClass').addEventListener('change', e => go(`rapor-kelas/${e.target.value}/${termId || 1}`));
  $('#rkTerm').addEventListener('change', e => go(`rapor-kelas/${classId}/${e.target.value}`));
  $$('[data-rapor-cell]').forEach(b => b.addEventListener('click', () => go(`rapor/${b.dataset.raporCell}/${termId || 1}`)));
  $('#rkGen').addEventListener('click', async () => {
    const b = $('#rkGen'); b.disabled = true; b.textContent = 'Menyusun…';
    try {
      const r = await api('reports/rapor/generate', {
        method: 'POST', body: JSON.stringify({ class_id: +classId, term_id: +(termId || 1) })
      });
      toast(`${r.generated} narasi disusun sebagai draf`, 'ok');
      b.disabled = false; b.textContent = 'Susun narasi otomatis';
    } catch (e) { toast(e.message, 'bad'); b.disabled = false; b.textContent = 'Susun narasi otomatis'; }
  });
  $('#rkImp').addEventListener('click', () => openAssessImport(classId, termId || 1));
}

/* ---------------------------------------------------------------- impor nilai pivot */
let AI = { file: null, name: '', term: 1 };

function openAssessImport(classId, termId) {
  AI = { file: null, name: '', term: termId };
  modalShell('Impor Nilai Asesmen', `
    <div class="imp-box">
      <p class="imp-hint">Berkas Excel/CSV dengan <b>kolom pertama NIS</b> dan kolom berikutnya
         kode TP (<b>NABP.1</b>, <b>JD.2</b>, <b>DLM.5</b>, …). Isi sel dengan
         <b>BB</b>, <b>MB</b>, <b>BSH</b>, atau <b>BSB</b>. Sel kosong dilewati.</p>
      <div class="imp-row">
        <input type="file" id="aiFile" accept=".xlsx,.csv,text/csv">
        <select id="aiTerm" style="padding:9px 10px;border:1.5px solid #e3e0d6;border-radius:9px;background:#fbfaf6">
          <option value="1" ${termId == 1 ? 'selected' : ''}>Semester 1</option>
          <option value="2" ${termId == 2 ? 'selected' : ''}>Semester 2</option>
        </select>
      </div>
      <div id="aiPrev"></div>
    </div>`, 'Impor nilai', runAssessImport);
  $('#modalSave').disabled = true;
  $('#modalSave').textContent = 'Pilih berkas dulu';
  $('#aiFile').addEventListener('change', async (e) => {
    const f = e.target.files[0]; if (!f) return;
    AI.file = f; AI.name = f.name; AI.term = +$('#aiTerm').value;
    $('#aiPrev').innerHTML = '<div class="spinner"></div>';
    try {
      const content = await b64Of(f);
      const d = await api('reports/assess-bulk/preview', {
        method: 'POST', body: JSON.stringify({ filename: f.name, content, term_id: AI.term })
      });
      const head = ['NIS', ...d.tp_columns.slice(0, 8)].map(h => `<th>${esc(h)}</th>`).join('');
      const rows = d.preview.slice(0, 6).map(p => `<tr><td>${esc(p.nis)}</td>
        ${d.tp_columns.slice(0, 8).map(c => `<td>${esc(p.values[c] || '')}</td>`).join('')}</tr>`).join('');
      $('#aiPrev').innerHTML = `
        <div class="imp-cols">${d.tp_columns.map(c => `<span class="imp-chip">${esc(c)}</span>`).join('')}</div>
        ${d.unknown.length ? `<p class="imp-warn">Kolom dilewati: ${d.unknown.map(esc).join(', ')}</p>` : ''}
        <div class="tablewrap" style="max-height:240px;border:1px solid #e6e3d9;border-radius:9px">
          <table><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>
        <p class="imp-hint" style="margin-top:8px">${d.students} baris terbaca,
           ${d.applied} nilai siap disimpan (${d.tp_columns.length} kolom TP dikenali).</p>`;
      const b = $('#modalSave'); b.disabled = false; b.textContent = `Simpan ${d.applied} nilai`;
    } catch (e) { $('#aiPrev').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  });
}

async function runAssessImport() {
  if (!AI.file) return;
  const b = $('#modalSave'); b.disabled = true; b.textContent = 'Menyimpan…';
  try {
    const content = await b64Of(AI.file);
    const d = await api('reports/assess-bulk/run', {
      method: 'POST', body: JSON.stringify({ filename: AI.name, content, term_id: +($('#aiTerm') || {}).value || AI.term })
    });
    const bad = d.failed.length ? `<div class="imp-warn"><b>${d.failed.length} baris gagal:</b><ul>` +
      d.failed.slice(0, 8).map(f => `<li>Baris ${f.row}: ${esc(f.error)}</li>`).join('') + '</ul></div>' : '';
    modalShell('Hasil Impor Nilai', `<div class="imp-box">
      <p style="font-size:14px"><b>${nf.format(d.applied)}</b> nilai tersimpan dari ${d.students} baris.</p>${bad}
    </div>`);
    const parts = location.hash.replace(/^#/, '').split('/');
    if (parts[0] === 'rapor-kelas') route();
  } catch (e) { toast(e.message, 'bad'); b.disabled = false; b.textContent = 'Simpan nilai'; }
}

/* ---------------------------------------------------------------- integrasi (pengaturan) */
async function renderIntegrationCard() {
  const el = $('#intCard'); if (!el) return;
  let d;
  try { d = await api('integrations'); } catch (e) { el.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const opts = (obj, cur) => Object.entries(obj).map(([k, v]) =>
    `<option value="${k}" ${k === cur ? 'selected' : ''}>${esc(v)}</option>`).join('');
  el.innerHTML = `<div class="card-head"><h3>Integrasi</h3>
      <small>WhatsApp, payment gateway, penjadwal</small></div>
    <div class="card-body">
      <div class="grid g2">
        <div>
          <div class="lbl" style="margin-bottom:8px">WhatsApp</div>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74">Driver
            <select id="set_wa_driver" style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6">
              ${opts(d.wa.drivers, d.wa.driver)}</select></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Token / API key
            <input id="set_wa_token" placeholder="${esc(d.wa.token || 'kosong')}"
              style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6"></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Nomor pengirim / Phone ID
            <input id="set_wa_sender" value="${esc(d.wa.sender || '')}"
              style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6"></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Domain (khusus Wablas)
            <input id="set_wa_endpoint" value="${esc(d.wa.endpoint || '')}"
              style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6"></label>
        </div>
        <div>
          <div class="lbl" style="margin-bottom:8px">Payment Gateway</div>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74">Driver
            <select id="set_pg_driver" style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6">
              ${opts(d.pg.drivers, d.pg.driver)}</select></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Mode
            <select id="set_pg_mode" style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6">
              <option value="sandbox" ${d.pg.mode === 'sandbox' ? 'selected' : ''}>Sandbox</option>
              <option value="production" ${d.pg.mode === 'production' ? 'selected' : ''}>Production</option></select></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Server key
            <input id="set_pg_server_key" placeholder="${esc(d.pg.server_key || 'kosong')}"
              style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6"></label>
          <label style="display:block;font-size:11.5px;font-weight:650;color:#6b7c74;margin-top:10px">Penjadwal otomatis
            <select id="set_scheduler_enabled" style="width:100%;margin-top:5px;padding:9px 11px;border:1.5px solid #e3e0d6;border-radius:8px;background:#fbfaf6">
              <option value="1" ${d.scheduler.enabled === '1' ? 'selected' : ''}>Aktif</option>
              <option value="0" ${d.scheduler.enabled !== '1' ? 'selected' : ''}>Nonaktif</option></select></label>
        </div>
      </div>
      <p style="font-size:12px;color:#6b7c74;margin-top:12px;line-height:1.6">
        Status: WhatsApp <b>${d.wa.ready ? 'siap' : 'belum siap'}</b> (${esc(d.wa.note)}) ·
        Gateway <b>${d.pg.ready ? 'siap' : 'belum siap'}</b> (${esc(d.pg.note)}).
        Kunci juga dapat diberikan lewat variabel lingkungan <code>SIMS_WA_TOKEN</code>,
        <code>SIMS_PG_SERVER_KEY</code> agar tidak tersimpan di basis data.
      </p>
      <div style="margin-top:14px"><button class="btn btn-primary" id="saveInt" style="width:auto">Simpan Integrasi</button></div>
    </div>`;
  $('#saveInt').addEventListener('click', async () => {
    const body = {};
    ['wa_driver', 'wa_sender', 'wa_endpoint', 'pg_driver', 'pg_mode', 'scheduler_enabled']
      .forEach(k => { const e = $('#set_' + k); if (e) body[k] = e.value; });
    const tok = $('#set_wa_token').value.trim();
    if (tok) body.wa_token = tok;
    const sk = $('#set_pg_server_key').value.trim();
    if (sk) body.pg_server_key = sk;
    try {
      await api('settings', { method: 'PUT', body: JSON.stringify(body) });
      toast('Integrasi disimpan', 'ok'); renderIntegrationCard();
    } catch (e) { toast(e.message, 'bad'); }
  });
}

/* ---------------------------------------------------------------- panel tugas */
async function renderJobsCard() {
  const el = $('#jobCard'); if (!el) return;
  let d;
  try { d = await api('jobs'); } catch (e) { el.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  const LABEL = { publish: 'Terbitkan pengumuman', wa_dispatch: 'Kirim antrean WhatsApp',
                  reminder: 'Siapkan pengingat tagihan', backup: 'Cadangkan basis data',
                  sessions: 'Bersihkan sesi mati' };
  el.innerHTML = `<div class="card-head"><h3>Penjadwal Tugas</h3>
      <small>berjalan di latar server</small></div>
    <div class="card-body">
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
        ${d.tasks.map(t => `<span class="imp-chip">${esc(LABEL[t.name] || t.name)} · tiap ${t.every_minutes}m</span>`).join('')}
      </div>
      <button class="btn btn-primary" id="jobRun" style="width:auto">Jalankan semua sekarang</button>
      <div class="tablewrap" style="margin-top:14px;max-height:280px">
        <table><thead><tr><th>Waktu</th><th>Tugas</th><th>Status</th><th>Hasil</th></tr></thead>
        <tbody>${(d.runs || []).map(r => `<tr><td style="white-space:nowrap">${esc((r.started_at || '').replace('T', ' ').slice(0, 16))}</td>
          <td>${esc(LABEL[r.name] || r.name)}</td>
          <td><span class="badge ${r.status === 'sukses' ? 'b-green' : r.status === 'gagal' ? 'b-red' : 'b-gold'}">${esc(r.status)}</span></td>
          <td style="font-size:12px;color:#5f7168">${esc(r.detail || '')}</td></tr>`).join('')
          || '<tr><td colspan="4" style="text-align:center;color:#6b7c74">Belum ada riwayat</td></tr>'}</tbody></table>
      </div>
    </div>`;
  $('#jobRun').addEventListener('click', async () => {
    const b = $('#jobRun'); b.disabled = true; b.textContent = 'Menjalankan…';
    try {
      const r = await api('jobs/run', { method: 'POST', body: JSON.stringify({}) });
      toast(`${r.results.filter(x => !String(x[1]).startsWith('gagal')).length} tugas selesai`, 'ok');
      renderJobsCard();
    } catch (e) { toast(e.message, 'bad'); b.disabled = false; b.textContent = 'Jalankan semua sekarang'; }
  });
}

/* ---------------------------------------------------------------- bayar online */
async function chargeInvoice(id) {
  try {
    const d = await api(`r/invoices/${id}/charge`, {
      method: 'POST', body: JSON.stringify({ method: 'va' })
    });
    modalShell('Tagihan Pembayaran Daring', `
      <div class="imp-box">
        <p class="imp-hint">${esc((d.instructions || ''))}</p>
        ${d.qr_string ? `<p class="imp-hint">Pindai QR berikut:</p>
          <div style="text-align:center"><img src="${d.qr_svg}" alt="QRIS"
            style="width:220px;height:220px;border:1px solid #e6e3d9;border-radius:10px;padding:8px;background:#fff"></div>` : ''}
        <table class="doc" style="width:100%;font-size:13px;margin-top:12px">
          <tr><td style="color:#6b7c74;width:40%">Nominal</td><td style="text-align:right"><b>${rp(d.amount)}</b></td></tr>
          <tr><td style="color:#6b7c74">Penyedia</td><td style="text-align:right">${esc(d.provider)} · ${esc(d.mode)}</td></tr>
          <tr><td style="color:#6b7c74">Referensi</td><td style="text-align:right">${esc(d.ref || '—')}</td></tr>
        </table>
        <p class="imp-warn" style="margin-top:12px">Konfirmasi otomatis masuk lewat webhook
          <code>/api/public/pg/callback</code> setelah pembayaran diterima penyedia.</p>
      </div>`);
  } catch (e) { toast(e.message, 'bad'); }
}
