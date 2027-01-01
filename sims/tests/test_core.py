import sys
import time, json, urllib.request, urllib.error

import os
B = os.environ.get('SIMS_URL', 'http://127.0.0.1:8090').rstrip('/') + '/api/'
def call(path, method='GET', body=None, token=None):
    req=urllib.request.Request(B+path, method=method)
    req.add_header('Content-Type','application/json')
    if token: req.add_header('Authorization','Bearer '+token)
    data=json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')

ok=fail=0
def check(name, cond, extra=''):
    global ok, fail
    if cond: ok+=1; print(f'  ✓ {name} {extra}')
    else: fail+=1; print(f'  ✗ {name} {extra}')

print('== autentikasi ==')
s,r=call('auth/login','POST',{'username':'admin','password':'salah'})
check('password salah ditolak', s==401)
s,r=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'})
check('login admin', s==200 and 'token' in r)
A=r['token']
s,r=call('r/students?size=1',token='bad-token')
check('token palsu ditolak', s==401)

print('== RBAC ==')
roles={}
for u in ['kepsek','bendahara','akademik','ustadzah','hrd','inventaris','orangtua']:
    s,r=call('auth/login','POST',{'username':u,'password':'Almultazam2027!'})
    roles[u]=r['token']
s,r=call('r/expenses',token=roles['ustadzah'])
check('ustadzah tidak boleh lihat pengeluaran', s==403)
s,r=call('r/expenses',token=roles['bendahara'])
check('bendahara boleh lihat pengeluaran', s==200)
s,r=call('r/students',token=roles['inventaris'])
check('petugas inventaris tidak boleh lihat murid', s==403)
s,r=call('me',token=roles['inventaris'])
mods=[m['key'] for m in r['modules']]
check('menu petugas inventaris terbatas',
      mods==['dashboard','inventaris','kantin','dokumen']
      and 'keuangan' not in mods and 'master' not in mods, str(mods))
s,r=call('r/users',token=roles['kepsek'])
check('kepsek tidak boleh lihat akun pengguna', s==403)
s,r=call('r/students','POST',{'full_name':'X'},token=roles['ustadzah'])
check('ustadzah tidak boleh tambah murid', s==403)

print('== CRUD ==')
s,r=call('r/students','POST',{'full_name':'Ahmad Uji Coba','gender':'L','program_id':1,'status':'aktif'},token=A)
check('tambah murid', s==201 and r.get('id'), f"id={r.get('id')}")
sid=r['id']
s,r=call(f'r/students/{sid}','PUT',{'full_name':'Ahmad Uji Coba Edit'},token=A)
check('ubah murid', s==200 and r['full_name'].endswith('Edit'))
s,r=call('r/students?q=Uji%20Coba',token=A)
check('pencarian murid', r['total']==1)
s,r=call(f'r/students/{sid}','DELETE',token=A)
check('hapus murid', s==200)
s,r=call('r/students?q=Uji%20Coba',token=A)
check('murid terhapus dari daftar', r['total']==0)

print('== transaksi keuangan ==')
s,inv=call('r/invoices?size=1&filter.status=belum',token=A)
check('ada tagihan belum lunas', inv['total']>0, f"{inv['total']} tagihan")
target=inv['rows'][0]
s,p=call('r/payments','POST',{'student_id':target['student_id'],'invoice_id':target['id'],
      'date':'2027-10-01','amount':target['outstanding'],'method':'transfer'},token=roles['bendahara'])
check('catat pembayaran', s==201 and p.get('receipt_no'), p.get('receipt_no',''))
s,inv2=call(f"r/invoices/{target['id']}",token=A)
check('status tagihan jadi lunas', inv2['status']=='lunas', inv2['status'])
s,jr=call('finance/journals',token=A)
newest=jr[0]
s,jd=call(f"finance/journal?id={newest['id']}",token=A)
d=sum(l['debit'] for l in jd['lines']); c=sum(l['credit'] for l in jd['lines'])
check('jurnal otomatis seimbang', d==c and d>0, f'D={d} K={c}')

print('== payroll ==')
s,r=call('hr/payroll/run','POST',{'period':'2027-10'},token=roles['hrd'])
check('jalankan payroll periode baru',
      (s==200 and r.get('employees')==14) or 'sudah pernah dijalankan' in str(r), str(r)[:80])
s,r=call('hr/payroll/run','POST',{'period':'2027-10'},token=roles['hrd'])
check('payroll ganda ditolak', s==400)
s,r=call('hr/payroll?period=2027-10',token=roles['hrd'])
check('rekap payroll 14 pegawai', len(r['rows'])==14)

print('== CRM ==')
s,leads=call('r/leads?size=50',token=A)
lead=[l for l in leads['rows'] if l['stage'] not in ('murid','batal','dingin')][0]
s,r=call(f"r/leads/{lead['id']}/convert",'POST',{},token=roles['kepsek'])
check('konversi lead jadi murid', s==200 and r.get('nis'), r.get('nis',''))
s,r=call(f"r/leads/{lead['id']}/convert",'POST',{},token=roles['kepsek'])
check('konversi ganda ditolak', s==400)

print('== inventaris ==')
s,items=call('r/items?size=1',token=A)
it=items['rows'][0]
before=it['current_stock']
s,r=call('r/stock_moves','POST',{'item_id':it['id'],'date':'2027-10-01','type':'keluar',
       'qty':-3,'ref':'UJI'},token=roles['inventaris'])
check('catat mutasi keluar', s==201)
s,it2=call(f"r/items/{it['id']}",token=A)
check('stok berkurang otomatis', it2['current_stock']==before-3, f'{before} -> {it2["current_stock"]}')

print('== laporan ==')
s,pl=call('finance/pl?from=2027-07-01&to=2027-12-31',token=A)
check('laba rugi seimbang', abs((pl['total_revenue']-pl['total_expense'])-pl['surplus'])<1)
s,tb=call('finance/trial-balance',token=A)
check('neraca saldo D=K', tb['total_debit']==tb['total_credit'], f"D={tb['total_debit']:,} K={tb['total_credit']:,}")
s,r=call('dashboard',token=A)
check('dashboard lengkap', all(k in r for k in ('students_total','surplus_ytd','funnel','aging')))

# ---------------------------------------------------------------- dokumen & kurikulum
s,r=call('r/documents',token=roles['kepsek'])
rows=r.get('rows',[])
check('perpustakaan dokumen terbaca', s==200 and len(rows)>=14, f'{len(rows)} dokumen')
kode=[x['code'] for x in rows]
check('14 dokumen kurikulum ada', all(f'K{i}' in kode for i in range(1,15)), str(sorted(kode))[:90])
doc=[x for x in rows if x['code']=='K1'][0]
check('dokumen punya audiens & penanggung jawab', bool(doc.get('audience')) and bool(doc.get('owner_role')))
check('ringkasan dokumen terbaca', bool((doc.get('summary') or '').strip()))
_kode_uji = 'X99T' + str(int(time.time()))[-5:]
s,r=call('r/documents','POST',{'code':_kode_uji,'title':'Dokumen Uji'},token=roles['ustadzah'])
check('ustadzah tidak boleh tambah dokumen', s==403, str(s))
s,r=call('r/documents','POST',{'code':_kode_uji,'title':'Dokumen Uji','category':'Kurikulum'},token=roles['kepsek'])
check('kepsek boleh tambah dokumen', s in (200,201), str(s))
_id_uji = (r or {}).get('id')
s,r=call('r/document_reads',token=roles['kepsek'])
check('catatan dokumen dibaca terbaca', s==200)
s,r=call('r/documents',token=roles['ustadzah'])
check('ustadzah tetap bisa membaca dokumen', s==200)
s,r=call('r/document_sections?size=200',token=roles['kepsek'])
sec=r.get('rows',[])
check('rincian dokumen terbaca', s==200 and r.get('total')==261, f"{r.get('total')} bagian")
s,r2=call('r/document_sections?size=200&page=2',token=roles['kepsek'])
check('rincian terbagi halaman', len(r2.get('rows',[]))==61, f"halaman 2: {len(r2.get('rows',[]))}")
k1=[x for x in sec if x['doc_code']=='K1']
check('K1 punya rincian bab', len(k1)>=10, f'{len(k1)} bagian K1')
check('rincian punya judul bagian', all((x.get('title') or '').strip() for x in sec[:20]))
s,r=call('r/document_sections','POST',{'document_id':k1[0]['document_id'],'seq':999,'title':'Uji'},
         token=roles['ustadzah'])
check('ustadzah tidak boleh ubah rincian', s==403, str(s))

s,r=call('dokumen/K1',token=roles['kepsek'])
check('dasbor dokumen K1 terisi', s==200 and len(r.get('bagian',[]))>=50,
      f"{len(r.get('bagian',[]))} bagian")
check('dasbor dokumen punya audiens & terkait', s==200 and r.get('audiens') and r.get('terkait') is not None)
check('dasbor dokumen hitung belum baca', s==200 and isinstance(r.get('belum_baca'), list),
      f"{len(r.get('belum_baca',[]))} orang")
s,r=call('dokumen/K13',token=roles['bendahara'])
check('dasbor K13 terbaca bendahara', s==200 and r['dokumen']['code']=='K13')
s,r=call('dokumen/K1',token=roles['ustadzah'])
check('ustadzah boleh lihat dasbor K1', s==200)
s,r=call('dokumen/ZZ',token=roles['kepsek'])
check('kode dokumen tak dikenal -> 404', s==404, str(s))

s,r=call('dokumen/kesehatan',token=roles['kepsek'])
check('pemeriksa dokumen terbuka', s==200 and r.get('jumlah',{}).get('dokumen',0)>=17, str(s))
# dokumen uji X99 (dibuat rangkaian uji ini) memang belum punya rincian bagian
check('pemeriksa: rincian lengkap',
      s==200 and all(str(x['code']).startswith('X99') for x in r.get('tanpa_bagian',[])),
      str([x['code'] for x in r.get('tanpa_bagian',[])]))
check('pemeriksa: pemilik ada di audiens', s==200 and not r.get('pemilik_luar_audiens'),
      str([x['code'] for x in r.get('pemilik_luar_audiens',[])]))
check('pemeriksa: peran audiens dikenal', s==200 and not r.get('peran_tak_dikenal'))
s,r=call('dokumen/kesehatan',token=roles['ustadzah'])
check('ustadzah boleh pemeriksa dokumen', s==200)

s,r=call('finance/biaya',token=roles['kepsek'])
check('acuan biaya P3 terbaca', s==200 and r.get('selisih_total',0)>=1,
      f"{r.get('selisih_total')} selisih")
beda=list(r.get('program',[]))
_prog=[x for x in beda if x['code']=='KINDY']
check('acuan biaya: KINDY dibandingkan', bool(_prog) and _prog[0]['acuan']['monthly_fee']==450000,
      str(_prog[0]['acuan'] if _prog else None))
s,r2=call('r/programs/1','PUT',{'monthly_fee':999000},token=A)
check('tarif menyimpang ditolak (422)', s==422, f'{s} {str(r2)[:60]}')
s,r3=call('finance/biaya/selaraskan','POST',{},token=roles['ustadzah'])
check('ustadzah tidak boleh selaraskan tarif', s==403, str(s))
s,r4=call('finance/biaya',token=roles['ustadzah'])
check('ustadzah tidak boleh lihat acuan biaya', s==403, str(s))

# bersihkan dokumen uji agar rangkaian uji dapat dijalankan berulang
if _id_uji:
    call('r/documents/%s' % _id_uji, 'DELETE', token=roles['kepsek'])

print('\nHASIL', ok, 'lulus,', fail, 'gagal')
sys.exit(1 if fail else 0)
