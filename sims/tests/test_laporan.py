"""Uji pusat laporan (v1.7.0): katalog, isi laporan, RBAC, dan konsistensi angka."""
import json, os, urllib.request, urllib.error

B = os.environ.get('SIMS_URL', 'http://127.0.0.1:8090').rstrip('/') + '/api/'


def call(p, m='GET', b=None, t=None):
    r = urllib.request.Request(B + p, method=m)
    r.add_header('Content-Type', 'application/json')
    if t:
        r.add_header('Authorization', 'Bearer ' + t)
    try:
        with urllib.request.urlopen(r, json.dumps(b).encode() if b is not None else None) as x:
            return x.status, json.loads(x.read() or b'{}')
    except urllib.error.HTTPError as e:
        d = e.read()
        try:
            return e.code, json.loads(d or b'{}')
        except Exception:
            return e.code, d[:300]


ok = fail = 0


def ck(n, c, x=''):
    global ok, fail
    if c:
        ok += 1
        print('  OK ', n, x)
    else:
        fail += 1
        print('  X  ', n, x)


def masuk(u, p='Almultazam2027!'):
    s, r = call('auth/login', 'POST', {'username': u, 'password': p})
    return r.get('token')


A = masuk('admin')
BEN = masuk('bendahara')
HRD = masuk('hrd')
UST = masuk('ustadzah')
ORTU = masuk('orangtua')

print('== katalog laporan ==')
s, d = call('laporan/daftar', t=A)
ck('daftar laporan 200', s == 200)
lap = d.get('laporan') or []
ck('admin melihat 20 laporan', len(lap) == 20, f'{len(lap)} laporan')
ck('ada tanggal acuan', bool(d.get('acuan')), d.get('acuan'))
modul = {x['modul'] for x in lap}
ck('lima modul terwakili', modul >= {'Akademik', 'Keuangan', 'SDM', 'Operasional', 'Dokumen'},
   ', '.join(sorted(modul)))
ck('setiap laporan punya nama+keterangan',
   all(x['nama'] and x['keterangan'] and x['kode'] for x in lap))

s, d = call('laporan/daftar', t=BEN)
kode_ben = {x['kode'] for x in d['laporan']}
ck('bendahara hanya laporan keuangan+akademik+SDM terkait',
   'laba-rugi' in kode_ben and 'tagihan' in kode_ben and 'stok' not in kode_ben,
   f'{len(kode_ben)} laporan')
s, d = call('laporan/daftar', t=UST)
ck('ustadzah tidak melihat payroll', 'payroll' not in {x['kode'] for x in d['laporan']})
s, d = call('laporan/daftar', t=HRD)
ck('hrd melihat payroll dan cuti', {'payroll', 'cuti'} <= {x['kode'] for x in d['laporan']})

print('== isi setiap laporan ==')
KODE = ['murid-kelas', 'kehadiran-kelas', 'tahfidz', 'asesmen-kelas', 'rapor-kelas', 'agenda',
        'tagihan', 'penerimaan', 'pengeluaran', 'laba-rugi', 'neraca-saldo', 'umur-piutang',
        'payroll', 'kehadiran-pegawai', 'cuti', 'stok', 'perpustakaan', 'kantin', 'aset',
        'sosialisasi-dokumen']
kosong = galat = 0
for k in KODE:
    s, d = call('laporan/' + k, t=A)
    if s != 200:
        galat += 1
        print('    !', k, s, d)
        continue
    if not d.get('baris'):
        kosong += 1
        print('    ! tanpa baris:', k)
    assert d['kode'] == k
    for b in d['baris'][:3]:
        for kol in d['kolom']:
            assert kol['key'] in b, f'{k}: kolom {kol["key"]} tidak ada di baris'
ck('20 laporan tersusun', galat == 0, f'{galat} galat')
ck('semua laporan berisi baris', kosong == 0, f'{kosong} kosong')

s, d = call('laporan/neraca-saldo', t=A)
ck('neraca saldo seimbang (debit = kredit)', d['total']['debit'] == d['total']['kredit'],
   f"{d['total']['debit']}")
ck('neraca saldo punya ringkas "Seimbang"', any(r['label'] == 'Seimbang' and r['nilai'] == 'ya'
                                                for r in d['ringkas']))

s, d = call('laporan/laba-rugi', t=A)
ck('laba rugi: surplus = pendapatan - beban',
   d['total']['jumlah'] == sum(b['jumlah'] for b in d['baris']
                               if b['kelompok'] == 'Pendapatan')
   - sum(b['jumlah'] for b in d['baris'] if b['kelompok'] == 'Beban'))

s, tb = call('finance/trial-balance', t=A)
s, d = call('laporan/neraca-saldo', t=A)
ck('neraca saldo sama dengan /api/finance/trial-balance',
   abs(sum(r['total_debit'] for r in tb['rows']) - d['total']['debit']) < 1)

s, d = call('laporan/tagihan', t=A)
ck('tagihan: sisa = total - dibayar',
   all(abs((b['sisa']) - (b['total'] - b['dibayar'])) < 1 for b in d['baris']))
s, ag = call('finance/aging', t=A)
ck('jumlah tagihan = jumlah baris aging', len(d['baris']) == len(ag), f'{len(d["baris"])}')

s, d = call('laporan/umur-piutang', t=A)
kel = {b['kelompok'] for b in d['baris']}
ck('aging punya kelompok umur', kel <= {'0-30 hari', '31-60 hari', '61-90 hari', '> 90 hari'} and kel,
   ', '.join(sorted(kel)))
ck('total piutang aging = total tagihan',
   abs(d['total']['sisa'] - sum(b['outstanding'] for b in ag)) < 1)

s, d = call('laporan/payroll', t=A)
ck('payroll: diterima = gaji + tunjangan - potongan',
   all(abs(b['diterima'] - (b['gaji_pokok'] + b['tunjangan'] - b['potongan'])) <= 1
       for b in d['baris']))

s, d = call('laporan/kehadiran-kelas', t=A)
ck('kehadiran: hadir+sakit+izin+alpa = hari',
   all(b['hadir'] + b['sakit'] + b['izin'] + b['alpa'] == b['hari'] for b in d['baris']))

s, d = call('laporan/murid-kelas', t=A)
s, st = call('r/students?size=1', t=A)
ck('murid aktif di laporan = total resource', len(d['baris']) == st['total'],
   f"{len(d['baris'])} vs {st['total']}")

print('== keamanan & galat ==')
s, d = call('laporan/tidak-ada', t=A)
ck('kode tak dikenal -> 404', s == 404)
s, d = call('laporan/laba-rugi')
ck('tanpa token ditolak', s in (401, 403), str(s))
s, d = call('laporan/payroll', t=ORTU)
ck('wali murid tidak boleh payroll', s == 403, str(s))
s, d = call('laporan/stok', t=UST)
ck('ustadzah tidak boleh laporan stok', s == 403, str(s))
s, d = call('laporan/payroll', t=HRD)
ck('hrd boleh payroll', s == 200)

print(f'\nHASIL {ok} lulus, {fail} gagal')
raise SystemExit(1 if fail else 0)
