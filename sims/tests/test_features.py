import json, urllib.request, urllib.error, base64, io, zipfile, time, hmac, hashlib, struct
import os
B = os.environ.get('SIMS_URL', 'http://127.0.0.1:8090').rstrip('/') + '/api/'
def call(p,m='GET',b=None,t=None,raw=False):
    r=urllib.request.Request(B+p,method=m); r.add_header('Content-Type','application/json')
    if t: r.add_header('Authorization','Bearer '+t)
    try:
        with urllib.request.urlopen(r, json.dumps(b).encode() if b is not None else None) as x:
            d=x.read(); return x.status,(d if raw else json.loads(d or b'{}'))
    except urllib.error.HTTPError as e:
        d=e.read()
        try: return e.code, json.loads(d or b'{}')
        except Exception: return e.code, d[:300]
ok=fail=0
def ck(n,c,x=''):
    global ok,fail
    if c: ok+=1; print('  OK ',n,x)
    else: fail+=1; print('  X  ',n,x)

s,r=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'}); A=r['token']

print('== impor ==')
# impor CSV murid valid
import random as _r
sfx=str(_r.randint(1000,9999))
csv=f'Nama Lengkap,NIS,Jenis Kelamin,Tanggal Lahir,Program,Kelas\nAisyah Uji Impor,IMPOR-{sfx}a,P,15/03/2022,Kindergarten,Kinder A1\nBilal Uji Impor,IMPOR-{sfx}b,L,2022-06-01,Toddler,Toddler T1\n'
b64=base64.b64encode(csv.encode()).decode()
s,d=call('import/run','POST',{'resource':'students','filename':'m.csv','content':b64},A)
ck('impor CSV 2 murid', s==200 and d['created']==2, str(d.get('failed')))
# verifikasi murid masuk
s,d=call('r/students?q=IMPOR',t=A); ck('murid hasil impor terlihat', d['total']==2)
# xlsx: unduh templat, isi, impor
s,tpl=call('import/template?resource=books&t='+A, raw=True)
ck('templat xlsx valid', tpl[:2]==b'PK', f'{len(tpl)} bita')
# bangun xlsx sendiri (header + 1 baris) memakai modul server
import sys; sys.path.insert(0,'/home/user/sims')
import server as S
xb=S.xlsx_bytes(['Kode Buku','Judul','Pengarang','Jumlah Eksemplar'],
                ['BK-'+sfx,'Buku Uji Impor','Penulis Uji','2'])
s,d=call('import/run','POST',{'resource':'books','filename':'b.xlsx',
                              'content':base64.b64encode(xb).decode()},A)
ck('impor XLSX', s==200 and d['created']==1, str(d.get('failed')))
s,d=call('r/books?q=Buku%20Uji%20Impor',t=A); ck('buku hasil xlsx ada', d['total']==1)

print('== perpustakaan ==')
s,d=call('library/summary',t=A)
ck('ringkasan perpustakaan', s==200 and d['books']['n']>=25, f"buku={d['books']['n']} dipinjam={d['active_loans']} telat={d['overdue']['n']}")
# pinjam buku -> stok turun
s,b=call('r/books?q=BK-001',t=A); bid=b['rows'][0]['id']; before=b['rows'][0]['available']
s,d=call('r/book_loans','POST',{'book_id':bid,'student_id':1,'loan_date':'2027-09-28','due_date':'2027-10-12','status':'dipinjam'},A)
ck('catat peminjaman', s==201)
s,b=call('r/books/'+str(bid),t=A); ck('stok tersedia berkurang', b['available']==before-1, f'{before}->{b["available"]}')
# kembalikan
s,d=call('r/book_loans/'+str(d['id']),'PUT',{'return_date':'2027-10-01','status':'kembali'},A)
s,b=call('r/books/'+str(bid),t=A); ck('stok kembali setelah dikembalikan', b['available']==before)

print('== kantin ==')
s,d=call('canteen/summary',t=A)
ck('ringkasan kantin', s==200 and d['month']['t']>0, f"bulan ini Rp{d['month']['t']:,} saldo Rp{d['wallet_total']:,}")
s,pr=call('r/canteen_products?q=KTN-01',t=A); pid=pr['rows'][0]['id']; stok=pr['rows'][0]['stock']
s,d=call('r/canteen_sales','POST',{'product_id':pid,'student_id':1,'qty':2,'method':'saldo'},A)
ck('jual via saldo', s==201 and d['total']==6000, f"total {d.get('total')}")
s,pr2=call('r/canteen_products/'+str(pid),t=A); ck('stok kantin berkurang', pr2['stock']==stok-2, f'{stok}->{pr2["stock"]}')
s,d=call('r/wallet_txns?q=saldo',t=A)
ck('saldo murid tercatat', s==200 and d['total']>0)
s,d=call('finance/trial-balance',t=A)
lines={r['code']:r for r in d['rows']}
ck('neraca saldo seimbang', d['total_debit']==d['total_credit'],
   f"D=K Rp{d['total_debit']:,} | pendapatan kantin Rp{lines.get('4070',{}).get('balance',0):,}")

print('== pembayaran daring ==')
s,inv=call('r/invoices?page=1&size=50',t=A)
target=[r for r in inv['rows'] if r['status']!='lunas'][0]
s,S2=call('settings',t=A)
invno=target['invoice_no']
tok=hmac.new(S2['app_secret'].encode(), invno.encode(), hashlib.sha256).hexdigest()[:20]
s,d=call('public/invoice?inv='+invno+'&k='+tok, raw=False)
ck('halaman publik tanpa login', s==200 and d['outstanding']>0, f"{d.get('student_masked')} Rp{d.get('outstanding',0):,}")
s,d2=call('public/invoice?inv='+invno+'&k=salah')
ck('token salah ditolak', s==404)
s,d3=call('public/pay-request','POST',{'inv':invno,'k':tok,'amount':d['outstanding'],
        'sender_name':'Ibu Uji','phone':'08123456789','method':'transfer',
        'proof':'data:image/png;base64,'+base64.b64encode(b'\x89PNG\r\n\x1a\n'+b'0'*40).decode()})
ck('kirim konfirmasi bayar', s==200 and d3['ok'])
s,pl=call('r/payment_requests?page=1&size=50',t=A)
req=[r for r in pl['rows'] if r['id']==d3['id']][0]
s,d4=call(f'r/payment_requests/{req["id"]}/verify','POST',{},A)
ck('bendahara verifikasi', s==200 and d4['status']=='diverifikasi', f"kuitansi {d4.get('payment',{}).get('receipt_no')}")
rec=d4.get('payment',{}).get('receipt_no','')
ck('format nomor kuitansi benar', rec.count('/')==2 and len(rec.split('/')[1])==6, rec)
s,inv2=call('r/invoices/'+str(target['id']),t=A)
ck('tagihan ikut terbayar', inv2['paid_amount']>target['paid_amount'], f"{target['paid_amount']}->{inv2['paid_amount']}")

print('== whatsapp ==')
s,d=call('wa/prepare','POST',{'kind':'tagihan','ref_id':target['id']},A)
ck('susun pesan tagihan', s==200 and d['wa_url'].startswith('https://wa.me/62'), d['wa_url'][:48])
ck('placeholder terisi', '{{' not in d['text'], d['text'][:70])
s,d=call('r/wa_outbox?page=1&size=5',t=A); ck('tercatat di outbox', s==200 and d['total']>=9)

print('== keamanan: 2FA & sandi ==')
s,d=call('auth/2fa/setup','POST',{},A)
ck('mulai pengaturan 2FA', s==200 and len(d['secret'])>=16, d['uri'][:46])
secret=d['secret']
# hitung kode TOTP sendiri (algoritma independen)
def code_of(sec, off=0):
    key=base64.b32decode(sec+'='*((8-len(sec)%8)%8))
    msg=struct.pack('>Q', int(time.time()//30)+off)
    h=hmac.new(key,msg,hashlib.sha1).digest(); o=h[-1]&0xf
    return f'{(struct.unpack(">I",h[o:o+4])[0]&0x7fffffff)%1000000:06d}'
s,d=call('auth/2fa/enable','POST',{'code':code_of(secret)},A)
ck('aktifkan 2FA', s==200 and len(d['recovery_codes'])==6)
s,d=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'})
ck('login tanpa kode ditolak', s==428 and d.get('need_2fa'))
s,d=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!','code':'000000'})
ck('kode salah ditolak', s==428)
s,d=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!','code':code_of(secret)})
ck('login dengan kode TOTP', s==200, 'token diterima' if s==200 else str(d)[:80])
A2=d['token']
# kode pemulihan
s,d0=call('auth/2fa/disable','POST',{'password':'salah'},A2); ck('nonaktifkan butuh sandi', s==400)
s,d=call('auth/2fa/disable','POST',{'password':'Almultazam2027!'},A2)
ck('nonaktifkan 2FA', s==200)

print('== wajib ganti sandi ==')
s,d=call('auth/login','POST',{'username':'ustadzah','password':'Almultazam2027!'})
ck('login ustadzah minta ganti sandi', s==200 and d['must_change_pw']==1)

print('\nHASIL', ok, 'lulus,', fail, 'gagal')
sys.exit(1 if fail else 0)
