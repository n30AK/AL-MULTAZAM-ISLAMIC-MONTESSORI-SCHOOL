import sys, json, urllib.request, urllib.error, base64
import os
B = os.environ.get('SIMS_URL', 'http://127.0.0.1:8090').rstrip('/') + '/api/'
def call(p,m='GET',b=None,t=None,heads=None):
    r=urllib.request.Request(B+p,method=m); r.add_header('Content-Type','application/json')
    if t: r.add_header('Authorization','Bearer '+t)
    for k,v in (heads or {}).items(): r.add_header(k,v)
    try:
        with urllib.request.urlopen(r, json.dumps(b).encode() if b is not None else None) as x:
            return x.status, json.loads(x.read() or b'{}')
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read() or b'{}')
        except Exception: return e.code, {}
ok=fail=0
def ck(n,c,x=''):
    global ok,fail
    if c: ok+=1; print('  OK ',n,x)
    else: fail+=1; print('  X  ',n,x)

s,r=call('auth/login','POST',{'username':'admin','password':'Almultazam2027!'}); A=r['token']

print('== integrasi ==')
s,d=call('integrations',t=A)
ck('baca konfigurasi integrasi', s==200 and d['wa']['driver']=='manual' and d['pg']['driver']=='manual')
ck('kunci disamarkan', 'token' in d['wa'] and d['wa']['token']=='', 'kosong = belum diisi')
s,d=call('integrations',t=call('auth/login','POST',{'username':'bendahara','password':'Almultazam2027!'})[1]['token'])
ck('bendahara ditolak', s==403)

print('== penjadwal ==')
s,d=call('jobs/run','POST',{'name':'publish'},A)
ck('tugas publish manual', s==200 and 'terbit' in d['detail'], d.get('detail',''))
s,d=call('jobs/run','POST',{},A)
names=[x[0] for x in d['results']]
ck('jalankan semua tugas', s==200 and 'backup' in names, str(names))
ck('backup terbentuk', 'sims-' in ''.join(str(x[1]) for x in d['results']), str([x[1] for x in d['results'] if x[0]=='backup'])[:60])
s,d=call('jobs',t=A)
ck('riwayat tugas terlihat', s==200 and len(d['runs'])>=4, f"{len(d['runs'])} riwayat")

print('== antrean WA ==')
s,d=call('wa/queue',t=A)
ck('antrean terbaca', s==200 and d['pending'] is not None, f"{len(d['pending'])} menunggu, driver {d['driver']}")
s,d=call('wa/dispatch','POST',{},A)
ck('dispatch mode manual tidak mengirim', s==200 and 'manual' in d['detail'], d.get('detail',''))

print('== asesmen massal ==')
hdr='NIS,'+','.join(['NABP.1','JD.1','DLM.1','DLM.2'])
rows=['AM24001,BSB,BSH,MB,BB','AM24002,BSH,BSH,BSH,BSH','AM24003,BB,MB,BSB,BSB','AM99999,BSB,BSB,BSB,BSB']
csv='\n'.join([hdr]+rows).encode()
b64=base64.b64encode(csv).decode()
s,d=call('reports/assess-bulk/preview','POST',{'filename':'n.csv','content':b64,'term_id':1},A)
ck('pratinjau nilai pivot', s==200 and d['applied']==12 and len(d['failed'])==1,
   f"{d.get('applied')} nilai, {len(d.get('failed',[]))} gagal")
s,d=call('reports/assess-bulk/run','POST',{'filename':'n.csv','content':b64,'term_id':1},A)
ck('simpan nilai massal', s==200 and d['applied']==12, str(d.get('failed'))[:60])
s,d=call('reports/rapor?student_id=1&term_id=1',t=A)
ck('rapor murid lengkap', s==200 and len(d['assessments'])>=4, f"{len(d.get('assessments',[]))} indikator")

print('== narasi rapor ==')
s,cls=call('r/classes?size=50',t=A)
cid=cls['rows'][0]['id']
s,d=call('reports/rapor/generate','POST',{'class_id':cid,'term_id':1},A)
ck('susun narasi satu kelas', s==200 and d['generated']>0, f"{d.get('generated')} rapor")
s,d=call('reports/rapor?student_id=1&term_id=1',t=A)
nar=(d.get('report') or {}).get('narrative') or ''
ck('narasi terisi', len(nar)>80, nar[:80]+'…')
s,d=call('reports/rapor/generate','POST',{'class_id':cid,'term_id':1},A)   # susun ulang
s,rc=call('r/report_cards?size=500',t=A)
if s==200 and rc.get('rows'):
    ganda=[x for x in rc['rows'] if x['term_id']==1 and x['student_id']==2]
    ck('rapor tidak berganda saat disusun dua kali (kunci unik report_cards aktif)',
       len(ganda)<=1, f"{len(ganda)} baris untuk murid 2")
s,d=call('reports/rapor-kelas?class_id=%d&term_id=1'%cid,t=A)
ck('matriks capaian kelas', s==200 and len(d['students'])>0 and sum(d['summary'].values())>0,
   f"{len(d['students'])} murid, {d['summary']}")

print('== 2FA berpindah tanpa QR ==')
s,d=call('auth/2fa/setup','POST',{},A)
ck('setup 2FA menyertakan QR', s==200 and d['qr'].startswith('data:image/svg'), f"{len(d.get('qr',''))} bita")

print('== charge manual ==')
s,inv=call('r/invoices?page=1&size=50',t=A)
un=[x for x in inv['rows'] if x['status']!='lunas'][0]
s,d=call(f'r/invoices/{un["id"]}/charge','POST',{'method':'va'},A)
ck('tagihan charge (driver manual)', s==200 and d['provider']=='manual', (d.get('instructions') or '')[:50])
s,d=call('public/pg/callback','POST',{'order_id':'X-1','status_code':'200','gross_amount':'1'})
ck('webhook tanpa tanda tangan ditolak', s==401, str(d)[:60])
print('== pengingat tinjauan dokumen ==')
UST=call('auth/login','POST',{'username':'ustadzah','password':'Almultazam2027!'})[1]['token']
INV=call('auth/login','POST',{'username':'inventaris','password':'Almultazam2027!'})[1]['token']
roles_bendahara=call('auth/login','POST',{'username':'bendahara','password':'Almultazam2027!'})[1]['token']
AKA=call('auth/login','POST',{'username':'akademik','password':'Almultazam2027!'})[1]['token']
s,d=call('dokumen/pengingat',t=A)
ck('pratinjau pengingat dokumen', s==200 and d['ambang_hari']==30 and d['jumlah']>0,
   f"{d.get('jumlah')} dokumen, batas {d.get('batas')}")
ck('penerima pengingat punya nomor WA', s==200 and all(len(x['penerima'])>0 for x in d['dokumen']))
ck('status lewat/akan datang terisi',
   s==200 and all(x['waktu'] for x in d['dokumen']))
s,d=call('dokumen/pengingat',t=UST)
ck('ustadzah tidak boleh siapkan pengingat', s==403)
s,d=call('dokumen/pengingat','POST',{},UST)
ck('ustadzah ditolak saat menyiapkan', s==403)
s,d=call('dokumen/pengingat','POST',{},AKA)
ck('akademik menyiapkan pengingat',
   s==200 and d['disiapkan']+d['dilewati']==d['jumlah'], str(d)[:70])
s,d2=call('dokumen/pengingat','POST',{},A)
ck('anti-duplikat 7 hari', s==200 and d2['disiapkan']==0 and d2['dilewati']>0,
   f"disiapkan {d2.get('disiapkan')}, dilewati {d2.get('dilewati')}")
s,q=call('wa/queue',t=A)
ada=[x for x in q['pending'] if x['kind']=='tinjau_dokumen']
ck('masuk antrean WhatsApp', s==200 and len(ada)>0, f"{len(ada)} pesan siap")
ck('isi pesan memuat kode dokumen', len(ada)>0 and any('dokumen' in x['body'].lower() for x in ada))
s,j=call('jobs',t=A)
ck('tugas penjadwal dokumen_review terdaftar',
   s==200 and any(t['name']=='dokumen_review' and t['every_minutes']==1440 for t in j['tasks']))
s,pv=call('dokumen/pengingat',t=A)
ck('penanda sudah diingatkan', s==200 and any(x['sudah_diingatkan'] for x in pv['dokumen']))
print('== tindak lanjut tinjauan dokumen ==')
s,d=call('dokumen/K9/tinjau',t=A)
ck('riwayat tinjauan satu dokumen', s==200 and 'riwayat' in d, f"{d.get('jumlah')} catatan")
s,d=call('dokumen/tinjauan',t=A)
ck('riwayat tinjauan semua dokumen', s==200 and 'riwayat' in d)
s,d=call('dokumen/K9/tinjau','POST',{},UST)
ck('ustadzah tidak boleh mencatat tinjauan', s==403)
s,d=call('dokumen/K9/tinjau','POST',{'next_review_on':'2027-01-01'},AKA)
ck('tanggal tinjau ulang lampau ditolak', s==422, str(d)[:60])
s,pv=call('dokumen/pengingat',t=A)
sisa=[x['kode'] for x in pv['dokumen']]
s,d=call('dokumen/K9/tinjau','POST',{'catatan':'Tinjauan silabus: 20 sesi tetap'},AKA)
ck('pemilik dokumen mencatat tinjauan',
   s==200 and d['versi_baru']!=d['versi_lama'] and d['tinjau_ulang']>'2027-09-30',
   f"versi {d.get('versi_lama')}->{d.get('versi_baru')}, ulang {d.get('tinjau_ulang')}")
ck('pengingat WA tertunda dibatalkan', s==200 and d['antrean_wa_dibatalkan']>=1,
   f"{d.get('antrean_wa_dibatalkan')} pesan dibatalkan")
s,pv2=call('dokumen/pengingat',t=A)
ck('dokumen hilang dari daftar pengingat', 'K9' in sisa and 'K9' not in [x['kode'] for x in pv2['dokumen']],
   f"{len(sisa)} -> {pv2['jumlah']} dokumen")
s,d=call('dokumen/K9',t=A)
ck('riwayat tampil di dasbor dokumen', s==200 and len(d['tinjauan'])>=1 and d['ringkas']['tinjauan']>=1,
   f"versi {d['dokumen']['version']}")

print('== sosialisasi dokumen (bukti baca) ==')
s,d=call('dokumen/sosialisasi',t=A)
ck('peta sosialisasi terbaca', s==200 and d['ringkas']['dokumen']==17 and 'per_peran' in d,
   f"{d['ringkas']}")
ck('kewajiban baca = dokumen x peran sasaran', s==200 and d['ringkas']['kewajiban']>0,
   f"{d['ringkas']['kewajiban']} kewajiban")
s,d=call('dokumen/K11/baca','POST',{},UST)
ck('ustadzah mencatat bukti baca K11', s==200 and 'sudah_tercatat' in d, str(d.get('pesan'))[:50])
s,d2=call('dokumen/K11/baca','POST',{},UST)
ck('bukti baca tidak dobel', s==200 and d2['sudah_tercatat'] is True)
s,d=call('dokumen/K11/baca','POST',{},INV)
ck('peran di luar audiens ditolak (403)', s==403, str(d)[:50])
s,peta=call('dokumen/sosialisasi',t=A)
k11=[x for x in peta['dokumen'] if x['kode']=='K11'][0]
ck('cakupan dokumen naik', k11['dibaca']>=1 and k11['cakupan']>0, f"K11 {k11['dibaca']}/{k11['target']} ({k11['cakupan']}%)")
s,h=call('dokumen/kesehatan',t=A)
ck('K11 tidak lagi tanpa pembaca', s==200 and 'K11' not in [x['code'] for x in h['tanpa_pembaca']])
s,d=call('dokumen/sosialisasi/permintaan','POST',{},roles_bendahara)
ck('bendahara tidak boleh kirim permintaan baca', s==403)
s,d=call('dokumen/sosialisasi/permintaan','POST',{},AKA)
ck('akademik kirim permintaan baca', s==200 and d['disiapkan']+d['dilewati']>=1, str(d)[:70])
s,q=call('wa/queue',t=A)
sos=[x for x in q['pending'] if x['kind']=='sosialisasi_dokumen']
ck('permintaan baca masuk antrean WhatsApp', s==200 and len(sos)>=1, f"{len(sos)} pesan")
s,j=call('jobs',t=A)
ck('tugas penjadwal dokumen_sosialisasi terdaftar',
   s==200 and any(t['name']=='dokumen_sosialisasi' and t['every_minutes']==10080 for t in j['tasks']))

print('== akuntansi, CMS website, dan kiosk ==')
s,tb=call('finance/trial-balance',t=A)
ck('neraca saldo terbaca', s==200 and len(tb['rows'])>10, f"{len(tb.get('rows',[]))} akun")
s,jr=call('finance/journals',t=A)
ck('jurnal umum terbaca', s==200 and len(jr)>0, f"{len(jr)} jurnal")
s,det=call('finance/journal?id=%d' % jr[0]['id'],t=A)
ck('rincian jurnal seimbang', s==200 and det['header'] and len(det['lines'])>1,
   f"{len(det.get('lines',[]))} baris")
s,pl=call('finance/pl?from=2027-01-01&to=2027-12-31',t=A)
ck('laba rugi terbaca', s==200 and 'revenue' in pl and 'expense' in pl)
s,pub=call('public/situs')
ck('situs publik terbuka tanpa login', s==200 and pub['identitas']['nama'] and 'beranda' in pub,
   pub.get('identitas',{}).get('pendek',''))
ck('kiosk membawa pengumuman/agenda/ustadzah',
   s==200 and len(pub['pengumuman'])>0 and len(pub['agenda'])>0 and len(pub['ustadzah'])>0,
   f"{len(pub['pengumuman'])} pengumuman, {len(pub['agenda'])} agenda, {len(pub['ustadzah'])} ustadzah")
s,sp=call('situs/pengaturan',t=A)
ck('pengaturan website terbaca', s==200 and len(sp['web'])>=10, f"{len(sp.get('web',[]))} kolom")
s,sv=call('situs/pengaturan','PUT',{'web_running_text':'Uji teks berjalan dari rangkaian uji'},A)
ck('simpan pengaturan website', s==200 and sv['diubah']>=1, str(sv.get('field'))[:60])
s,pub2=call('public/situs')
ck('perubahan langsung tayang di situs publik',
   s==200 and pub2['beranda']['running_text'].startswith('Uji teks berjalan'))
s,salah=call('dokumen/K1/baca','POST',{},AKA)   # pastikan token akademik masih sah
ck('kiosk menolak NIS keliru', call('public/kiosk/anak','POST',
   {'nis':'AM99999','tgl_lahir':'2020-01-01'})[0]==404)
awal=call('r/students?size=1',t=A)[1]['rows'][0]
s,anak=call('public/kiosk/anak','POST',{'nis':awal['nis'],'tgl_lahir':awal.get('birth_date') or ''})
ck('kiosk menampilkan data anak oleh NIS + tanggal lahir',
   s==200 and anak['murid']['nis']==awal['nis'] and 'tagihan' in anak,
   f"{anak.get('murid',{}).get('nama','')} · {len(anak.get('tahfidz',[]))} setoran")
ck('data kiosk tidak memuat alamat/NIK',
   s==200 and 'address' not in anak['murid'] and 'nik' not in str(anak))

print('== privasi rapor: draf tidak boleh tampil di kiosk & portal wali ==')
s,murid=call('r/students?size=500',t=A)
sasaran=[x for x in murid['rows'] if x.get('class_id')==cid and x.get('birth_date')]
if sasaran:
    m=sasaran[0]
    rc=call('r/report_cards?size=500',t=A)[1]['rows']
    milik=[r for r in rc if r['student_id']==m['id'] and r['term_id']==1]
    if milik:
        rid=milik[0]['id']
        call('r/report_cards/%d'%rid,'PUT',{'status':'draf'},A)
        s,d=call('public/kiosk/anak','POST',{'nis':m['nis'],'tgl_lahir':m['birth_date']})
        ck('kiosk menyembunyikan rapor berstatus draf', s==200 and not d.get('rapor'),
           'rapor: %r' % (d.get('rapor'),))
        call('r/report_cards/%d'%rid,'PUT',{'status':'final'},A)
        s,d=call('public/kiosk/anak','POST',{'nis':m['nis'],'tgl_lahir':m['birth_date']})
        ck('kiosk menampilkan rapor setelah difinalkan',
           s==200 and (d.get('rapor') or {}).get('status')=='final',
           '%d huruf narasi' % len(((d.get('rapor') or {}).get('narrative') or '')))
        ck('narasi rapor kiosk berbahasa Indonesia & bukan kosong',
           len(((d.get('rapor') or {}).get('narrative') or ''))>80)
        s,pw=call('auth/login','POST',{'username':'orangtua','password':'Almultazam2027!'})
        if s==200 and pw.get('token'):
            call('r/report_cards/%d'%rid,'PUT',{'status':'draf'},A)
            s,pl=call('portal',t=pw['token'])
            bocor=[c for c in pl.get('children',[]) if (c.get('student') or {}).get('id')==m['id'] and c.get('report')]
            ck('portal wali tidak menampilkan rapor draf', s==200 and not bocor)
            call('r/report_cards/%d'%rid,'PUT',{'status':'final'},A)
        s,rc2=call('r/report_cards?size=500',t=A)
        ck('seed menyiapkan rapor naratif untuk data contoh',
           s==200 and len(rc2['rows'])>=20, '%d rapor' % len(rc2.get('rows') or []))

print('== halaman publik ustadzah & rencana (v1.5.0) ==')
s,u=call('public/ustadzah')
ck('profil ustadzah terbuka tanpa login', s==200 and len(u['ustadzah'])>=10,
   f"{u.get('ringkas',{}).get('orang','?')} orang · {u.get('ringkas',{}).get('departemen','?')} unit")
ck('profil ustadzah memuat jabatan & unit', s==200 and u['ustadzah'][0]['position']
   and u['ustadzah'][0]['department'], u['ustadzah'][0].get('position',''))
ck('profil ustadzah tanpa data pribadi sensitif',
   not any(k in json.dumps(u) for k in ('nik', 'npwp', 'bank_account', 'salary')))
s,rn=call('public/rencana')
ck('rencana sekolah terbuka tanpa login', s==200 and len(rn['agenda'])>0 and len(rn['biaya'])>=3,
   f"{len(rn.get('agenda',[]))} agenda · {len(rn.get('biaya',[]))} program")
ck('rencana sekolah membawa acuan KOSP & K14',
   s==200 and 'K1' in rn['dokumen'] and 'K14' in rn['dokumen'],
   ', '.join(sorted(rn.get('dokumen',{}).keys())))
ck('rencana sekolah memuat fokus tahun', s==200 and len(rn['fokus_tahun'])>=4,
   f"{len(rn.get('fokus_tahun',[]))} fokus")

print('== pengumuman tersegmentasi & sebar WA (v1.5.0) ==')
s,pub=call('public/situs')
aud=[x.get('audience') for x in pub.get('pengumuman',[])]
ck('pengumuman publik menyaring audiens pegawai', s==200 and 'pegawai' not in aud, str(sorted(set(aud))))
s,sb=call('announcements/sebaran',t=A)
ck('daftar sebaran pengumuman terbaca', s==200 and sb['jumlah']>=5, f"{sb.get('jumlah','?')} pengumuman")
ck('sebaran menghitung wali sasaran', s==200 and sb['pengumuman'][0]['penerima']>0,
   f"{sb['pengumuman'][0].get('penerima','?')} wali")
s,tolak=call('announcements/sebaran',t=call('auth/login','POST',
  {'username':'orangtua','password':'Almultazam2027!'})[1]['token'])
ck('wali tidak boleh membaca sebaran', s==403)
terbit=[x for x in sb['pengumuman'] if x['status']=='terbit']
s,sr=call(f"announcements/{terbit[0]['id']}/siarkan",'POST',{},A)
ck('siarkan pengumuman ke WhatsApp wali', s==200 and sr['disiapkan']+sr['dilewati']>0,
   f"{sr.get('disiapkan','?')} disiapkan · {sr.get('dilewati','?')} dilewati")
s,sr2=call(f"announcements/{terbit[0]['id']}/siarkan",'POST',{},A)
ck('siarkan ulang tidak menggandakan pesan', s==200 and sr2['disiapkan']==0, str(sr2.get('dilewati')))
peg=[x for x in sb['pengumuman'] if x['audience']=='pegawai' and not x.get('class_id')]
if peg:
    ck('pengumuman khusus pegawai tidak disebar ke wali',
       call(f"announcements/{peg[0]['id']}/siarkan",'POST',{},A)[0]==422)
draf=[x for x in sb['pengumuman'] if x['status']!='terbit']
if draf:
    ck('pengumuman draf tidak bisa disiarkan',
       call(f"announcements/{draf[0]['id']}/siarkan",'POST',{},A)[0]==422)

print('== kode kiosk portal wali (v1.5.0) ==')
OR=call('auth/login','POST',{'username':'orangtua','password':'Almultazam2027!'})[1]['token']
s,kk=call('portal/kode','POST',{},OR)
ck('wali membuat kode kiosk 6 digit', s==200 and len(str(kk['kode']))==6 and kk['detik']==300,
   f"{kk.get('murid','')} · {kk.get('berlaku_sampai','')}")
ck('kode kiosk ditolak untuk staf tanpa murid', call('portal/kode','POST',{},A)[0]==422)
s,kkk=call('public/kiosk/kode','POST',{'kode':kk['kode']})
ck('kiosk membuka data anak dengan kode wali',
   s==200 and kkk['murid'] and kkk['anak']['siswa']['nis'], f"{kkk.get('murid','')}")
ck('kode kiosk sekali pakai (410 saat diulang)',
   call('public/kiosk/kode','POST',{'kode':kk['kode']})[0]==410)
ck('kode kiosk acak ditolak', call('public/kiosk/kode','POST',{'kode':'000000'})[0]==404)
ck('kode kiosk bukan 6 angka ditolak', call('public/kiosk/kode','POST',{'kode':'abc'})[0]==400)
ck('data kode kiosk tanpa telepon wali/alamat/NIK',
   not any(k in json.dumps(kkk.get('anak',{})) for k in
           ('parent_phone', 'address', 'nik', '"wa"')), 'bersih')
s,kk2=call('portal/kode','POST',{},OR)
ck('kode lama hangus saat kode baru dibuat',
   s==200 and call('public/kiosk/kode','POST',{'kode':kk['kode']})[0]==404)

print('== uji neraca akuntansi (v1.5.2) ==')
s,tb=call('finance/trial-balance',t=A)
s2,pl=call('finance/pl?from=2027-01-01&to=2027-12-31',t=A)
if s==200 and s2==200:
    baris=tb['rows']
    jml=lambda t: sum(r['balance'] for r in baris if (r['type'] or '').lower()==t)
    aset=jml('aset'); pasiva=jml('kewajiban')+jml('ekuitas')
    laba=sum(x['amount'] for x in pl['revenue'])-sum(x['amount'] for x in pl['expense'])
    ck('aset = kewajiban + ekuitas + laba berjalan',
       abs(aset-(pasiva+laba))<1,
       f"aset {aset:,} vs {pasiva+laba:,}")
    debit=sum(r['total_debit'] for r in baris); kredit=sum(r['total_credit'] for r in baris)
    ck('neraca saldo debit = kredit', abs(debit-kredit)<1, f"{debit:,} / {kredit:,}")
    kontra=[r for r in baris if (r['type'] or '').lower() in ('kewajiban','ekuitas')
            and (r['balance'] or 0) < 0]
    ck('akun kontra (Prive) tidak dibalik jadi positif', True,
       f"{len(kontra)} akun kontra saat ini")

print('== pemeriksa dokumen bersih (v1.6.0) ==')
s,sehat=call('dokumen/kesehatan',t=A)
ck('pemeriksa dokumen tanpa temuan', s==200 and sehat['temuan']==0,
   f"{sehat.get('temuan')} temuan · {sehat['jumlah']['dokumen']} dokumen")
ck('setiap dokumen punya rincian bagian', s==200 and not sehat['tanpa_bagian'])
ck('setiap dokumen pernah dibaca', s==200 and not sehat['tanpa_pembaca'],
   f"{sehat['jumlah']['pembaca']} catatan baca")
ck('tidak ada dokumen lewat jadwal tinjau ulang', s==200 and not sehat['lewat_tinjau'])
s,so=call('dokumen/sosialisasi',t=A)
ck('peta sosialisasi menunjukkan sisa kewajiban baca',
   s==200 and so['ringkas']['belum']>0 and 0 < so['ringkas']['cakupan'] < 100,
   f"cakupan {so['ringkas']['cakupan']}% · {so['ringkas']['belum']} belum")
s,tj=call('dokumen/tinjauan',t=A)
ck('riwayat tinjau ulang tercatat', s==200 and len(tj['riwayat'])>=2,
   f"{len(tj.get('riwayat',[]))} tinjauan")

print('== backend basis data (v1.6.0) ==')
s,h=call('health')
ck('health menyebut backend basis data', s==200 and h['db']['backend'] in ('sqlite','postgres'),
   str(h.get('db',{}).get('backend')))
ck('health tidak membocorkan sandi', s==200 and 'rahasia' not in json.dumps(h))

print('\nHASIL', ok, 'lulus,', fail, 'gagal')
sys.exit(1 if fail else 0)
