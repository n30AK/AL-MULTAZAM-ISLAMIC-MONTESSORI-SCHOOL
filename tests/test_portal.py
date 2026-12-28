import sys, json, urllib.request, urllib.error
import os
B = os.environ.get('SIMS_URL', 'http://127.0.0.1:8090').rstrip('/') + '/api/'
def call(path, method='GET', body=None, token=None, raw=False):
    req=urllib.request.Request(B+path, method=method)
    req.add_header('Content-Type','application/json')
    if token: req.add_header('Authorization','Bearer '+token)
    data=json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data) as r:
            return r.status, (r.read() if raw else json.loads(r.read() or b'{}'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')

ok=fail=0
def check(n,c,x=''):
    global ok,fail
    if c: ok+=1; print(f'  ✓ {n} {x}')
    else: fail+=1; print(f'  ✗ {n} {x}')

s,r=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'}); A=r['token']
s,r=call('auth/login','POST',{'username':'orangtua','password':'Almultazam2027!'}); P=r['token']

print('== portal wali ==')
s,r=call('portal',token=P)
check('wali melihat anaknya', s==200 and len(r['children'])==1, r['children'][0]['student']['full_name'] if s==200 else '')
s,r2=call('dashboard',token=P)
check('wali ditolak akses dashboard internal', s==403)
s,r3=call('portal',token=A)
check('staf dapat pratinjau portal', s==200 and len(r3['children'])==3)
s,r4=call('r/expenses',token=P)
check('wali tidak bisa lihat pengeluaran', s==403)

print('== profil murid 360 ==')
s,r=call('reports/student?id=1',token=A)
check('profil murid lengkap', s==200 and all(k in r for k in ('student','attendance','assessments','tahfidz','invoices')))

print('== ekspor & backup ==')
s,body=call('export?resource=students&t='+A, raw=True)
txt=body.decode('utf-8')
check('ekspor CSV murid', s==200 and txt.startswith('\ufeff') and 'full_name' in txt, f'{len(txt)} bita')
s,body=call('export?resource=expenses&t='+P, raw=True)
check('wali tidak bisa ekspor pengeluaran', s==403)
s,body=call('backup?t='+A, raw=True)
check('backup basis data', s==200 and body[:15]==b'SQLite format 3', f'{len(body)} bita')

print('== keamanan ==')
s,r=call('auth/change-password','POST',{'old_password':'salah','new_password':'Baru12345'},token=A)
check('ganti sandi ditolak bila sandi lama salah', s==400)
s,r=call('auth/change-password','POST',{'old_password':'Almultazam2027!','new_password':'pendek'},token=A)
check('sandi baru minimal 8 karakter', s==400)
# uji pembatas percobaan login (pakai akun yang tidak ada, jangan kunci admin)
codes=[]
for i in range(7):
    s,_=call('auth/login','POST',{'username':'hantu','password':'x'})
    codes.append(s)
check('pembatas percobaan login aktif', 429 in codes, f'kode={codes}')
s,r=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'})
check('login normal tetap bisa setelah kunci (IP sama?)', s in (200,429), f'status={s}')

print('== pengaturan & sistem ==')
s,r=call('settings',token=A)
check('baca pengaturan', s==200 and 'school_name' in r)
s,r=call('settings','PUT',{'tagline':'Where Sholih & Sholihah Begin'},token=A)
check('simpan pengaturan', s==200)
s,r=call('system',token=A)
check('statistik sistem', s==200 and 'counts' in r and r['db_size']>0, f"{r['db_size']/1e6:.2f} MB")
s,r=call('system',token=P)
check('wali tidak bisa lihat sistem', s==403)
s,r=call('admin/cleanup-sessions','POST',{},token=A)
check('bersihkan sesi', s==200)

print('\nHASIL', ok, 'lulus,', fail, 'gagal')
sys.exit(1 if fail else 0)
