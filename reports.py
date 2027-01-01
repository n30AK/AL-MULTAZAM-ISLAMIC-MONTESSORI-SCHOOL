#!/usr/bin/env python3
"""
Pusat Laporan SIMS Al-Multazam (v1.7.0).

Setiap laporan mengembalikan bentuk yang seragam supaya satu mesin cetak di
antarmuka bisa menanganinya semua:

    {
      'kode': 'kehadiran-kelas',
      'judul': 'Rekap Kehadiran per Kelas',
      'subjudul': 'Juli - September 2027',
      'acuan': '2027-09-30',
      'kolom': [{'key': 'nama', 'label': 'Kelas', 'align': 'left', 'fmt': 'text'}, ...],
      'baris': [{'nama': 'Kinder A1', 'hadir': 21, ...}, ...],
      'ringkas': [{'label': 'Total murid', 'nilai': 96}, ...],
      'total': {'hadir': 1234, ...},        # opsional: baris total
      'catatan': 'Dihitung dari absensi harian ...'
    }

`fmt` yang dikenal antarmuka: text, num, rp, pct, tgl.
"""
import datetime as dt

import server as S          # q(), ref_date(), dst. dipakai ulang

FMT_TGL = 'tgl'


# ------------------------------------------------------------------ bantuan
def _q(sql, args=(), one=False):
    return S.q(sql, args, one=one)


def _acuan():
    return S.ref_date()


def _tahun_buku():
    """Awal & akhir tahun buku berjalan menurut tanggal acuan data."""
    acuan = dt.date.fromisoformat(_acuan())
    return acuan.replace(month=1, day=1).isoformat(), acuan.replace(month=12, day=31).isoformat()


def _kolom(*pasangan):
    out = []
    for p in pasangan:
        key, label = p[0], p[1]
        out.append({'key': key, 'label': label,
                    'align': p[2] if len(p) > 2 else 'left',
                    'fmt': p[3] if len(p) > 3 else 'text'})
    return out


def _bulan_id(p):
    return S.bulan_id(p) if hasattr(S, 'bulan_id') else p


# ------------------------------------------------------------------ akademik
def lap_murid_kelas():
    baris = _q("""SELECT c.name AS kelas, s.nis, s.full_name AS nama,
                         COALESCE(p.name, '-') AS program,
                         COALESCE(g.full_name, '-') AS wali,
                         COALESCE(g.phone, '-') AS telepon,
                         s.status
                    FROM students s
                    LEFT JOIN classes c ON c.id = s.class_id
                    LEFT JOIN programs p ON p.id = s.program_id
                    LEFT JOIN guardians g ON g.student_id = s.id AND g.is_primary = 1
                   WHERE s.status = 'aktif'
                   ORDER BY c.name, s.full_name""")
    return {'judul': 'Daftar Murid per Kelas',
            'subjudul': 'Murid berstatus aktif',
            'kolom': _kolom(('kelas', 'Kelas'), ('nis', 'NIS'), ('nama', 'Nama Murid'),
                            ('program', 'Program'), ('wali', 'Wali'), ('telepon', 'Telepon')),
            'baris': baris,
            'ringkas': [{'label': 'Murid aktif', 'nilai': len(baris)},
                        {'label': 'Kelas terisi', 'nilai': len({b['kelas'] for b in baris if b['kelas']})},
                        {'label': 'Program', 'nilai': len({b['program'] for b in baris})}],
            'catatan': 'Data induk murid (master data).'}


def lap_kehadiran_kelas():
    baris = _q("""SELECT COALESCE(c.name, '(tanpa kelas)') AS kelas,
                         COUNT(*) AS hari,
                         SUM(CASE WHEN a.status = 'H' THEN 1 ELSE 0 END) AS hadir,
                         SUM(CASE WHEN a.status = 'S' THEN 1 ELSE 0 END) AS sakit,
                         SUM(CASE WHEN a.status = 'I' THEN 1 ELSE 0 END) AS izin,
                         SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS alpa,
                         COUNT(DISTINCT a.student_id) AS murid
                    FROM attendance a
                    JOIN students s ON s.id = a.student_id
                    LEFT JOIN classes c ON c.id = s.class_id
                   GROUP BY c.name ORDER BY c.name""")
    for b in baris:
        b['pct'] = round(100 * (b['hadir'] or 0) / (b['hari'] or 1), 1)
    tot = {k: sum((b[k] or 0) for b in baris) for k in ('hari', 'hadir', 'sakit', 'izin', 'alpa')}
    return {'judul': 'Rekap Kehadiran Murid per Kelas',
            'subjudul': 'Seluruh absensi tercatat',
            'kolom': _kolom(('kelas', 'Kelas'), ('murid', 'Murid', 'right', 'num'),
                            ('hari', 'Hari', 'right', 'num'), ('hadir', 'Hadir', 'right', 'num'),
                            ('sakit', 'Sakit', 'right', 'num'), ('izin', 'Izin', 'right', 'num'),
                            ('alpa', 'Alpa', 'right', 'num'), ('pct', 'Kehadiran', 'right', 'pct')),
            'baris': baris,
            'ringkas': [{'label': 'Total absensi', 'nilai': f"{tot['hari']:,}".replace(',', '.')},
                        {'label': 'Hadir', 'nilai': f"{tot['hadir']:,}".replace(',', '.')},
                        {'label': 'Alpa', 'nilai': tot['alpa']},
                        {'label': 'Rata kehadiran',
                         'nilai': f"{round(100 * tot['hadir'] / (tot['hari'] or 1), 1)}%"}],
            'total': tot,
            'catatan': 'Persentase kehadiran = hadir / seluruh catatan absensi kelas.'}


def lap_tahfidz():
    baris = _q("""SELECT s.nis, s.full_name AS nama, COALESCE(c.name, '-') AS kelas,
                         COUNT(t.id) AS setoran, ROUND(AVG(t.score), 1) AS nilai,
                         MAX(t.date) AS terakhir, COUNT(DISTINCT t.surah) AS surah
                    FROM tahfidz_records t
                    JOIN students s ON s.id = t.student_id
                    LEFT JOIN classes c ON c.id = s.class_id
                   GROUP BY s.id ORDER BY setoran DESC, s.full_name""")
    return {'judul': 'Rekap Setoran Tahfidz per Murid',
            'subjudul': 'Seluruh setoran tercatat',
            'kolom': _kolom(('nis', 'NIS'), ('nama', 'Nama Murid'), ('kelas', 'Kelas'),
                            ('setoran', 'Setoran', 'right', 'num'),
                            ('surah', 'Surah', 'right', 'num'),
                            ('nilai', 'Rata nilai', 'right', 'num'),
                            ('terakhir', 'Terakhir', 'right', FMT_TGL)),
            'baris': baris,
            'ringkas': [{'label': 'Murid menyetor', 'nilai': len(baris)},
                        {'label': 'Total setoran', 'nilai': sum(b['setoran'] or 0 for b in baris)},
                        {'label': 'Rata nilai',
                         'nilai': round(sum(b['nilai'] or 0 for b in baris) / (len(baris) or 1), 1)}],
            'catatan': 'Nilai 0-100 dari ustadzah pembimbing tahfidz.'}


def lap_asesmen_kelas():
    baris = _q("""SELECT COALESCE(c.name, '(tanpa kelas)') AS kelas,
                         COUNT(*) AS indikator,
                         SUM(CASE WHEN a.scale = 'BSB' THEN 1 ELSE 0 END) AS bsb,
                         SUM(CASE WHEN a.scale = 'BSH' THEN 1 ELSE 0 END) AS bsh,
                         SUM(CASE WHEN a.scale = 'MB' THEN 1 ELSE 0 END) AS mb,
                         SUM(CASE WHEN a.scale = 'BB' THEN 1 ELSE 0 END) AS bb
                    FROM assessments a
                    JOIN students s ON s.id = a.student_id
                    LEFT JOIN classes c ON c.id = s.class_id
                   GROUP BY c.name ORDER BY c.name""")
    for b in baris:
        b['pct'] = round(100 * ((b['bsb'] or 0) + (b['bsh'] or 0)) / (b['indikator'] or 1), 1)
    return {'judul': 'Capaian Asesmen per Kelas',
            'subjudul': 'Skala BB / MB / BSH / BSB',
            'kolom': _kolom(('kelas', 'Kelas'), ('indikator', 'Indikator', 'right', 'num'),
                            ('bb', 'BB', 'right', 'num'), ('mb', 'MB', 'right', 'num'),
                            ('bsh', 'BSH', 'right', 'num'), ('bsb', 'BSB', 'right', 'num'),
                            ('pct', 'BSH+BSB', 'right', 'pct')),
            'baris': baris,
            'ringkas': [{'label': 'Indikator dinilai', 'nilai': sum(b['indikator'] or 0 for b in baris)},
                        {'label': 'BSB', 'nilai': sum(b['bsb'] or 0 for b in baris)},
                        {'label': 'BB', 'nilai': sum(b['bb'] or 0 for b in baris)}],
            'catatan': 'BSH+BSB = indikator yang sudah berkembang baik ke atas.'}


def lap_rapor_kelas():
    baris = _q("""SELECT c.name AS kelas,
                         COUNT(s.id) AS murid,
                         SUM(CASE WHEN rc.id IS NOT NULL THEN 1 ELSE 0 END) AS tersusun,
                         SUM(CASE WHEN rc.status = 'final' THEN 1 ELSE 0 END) AS final
                    FROM classes c
                    LEFT JOIN students s ON s.class_id = c.id AND s.status = 'aktif'
                    LEFT JOIN report_cards rc ON rc.student_id = s.id
                   WHERE c.is_active = 1
                   GROUP BY c.id ORDER BY c.name""")
    for b in baris:
        b['belum'] = max(0, (b['murid'] or 0) - (b['tersusun'] or 0))
        b['pct'] = round(100 * (b['tersusun'] or 0) / (b['murid'] or 1), 1)
    return {'judul': 'Status Rapor Naratif per Kelas',
            'subjudul': 'Narasi rapor tersusun vs jumlah murid',
            'kolom': _kolom(('kelas', 'Kelas'), ('murid', 'Murid', 'right', 'num'),
                            ('tersusun', 'Narasi tersusun', 'right', 'num'),
                            ('final', 'Final', 'right', 'num'),
                            ('belum', 'Belum', 'right', 'num'),
                            ('pct', 'Cakupan', 'right', 'pct')),
            'baris': baris,
            'ringkas': [{'label': 'Kelas aktif', 'nilai': len(baris)},
                        {'label': 'Murid', 'nilai': sum(b['murid'] or 0 for b in baris)},
                        {'label': 'Narasi tersusun', 'nilai': sum(b['tersusun'] or 0 for b in baris)},
                        {'label': 'Belum', 'nilai': sum(b['belum'] for b in baris)}],
            'catatan': 'Narasi disusun otomatis dari asesmen lalu disunting ustadzah kelas.'}


def lap_agenda():
    baris = _q("""SELECT date_start AS tanggal, COALESCE(date_end, date_start) AS selesai,
                         title AS kegiatan, COALESCE(type, '-') AS jenis,
                         COALESCE(location, '-') AS lokasi, COALESCE(audience, '-') AS sasaran
                    FROM events ORDER BY date_start""")
    return {'judul': 'Agenda & Kalender Kegiatan',
            'subjudul': 'Seluruh kegiatan terjadwal',
            'kolom': _kolom(('tanggal', 'Tanggal', 'left', FMT_TGL), ('kegiatan', 'Kegiatan'),
                            ('jenis', 'Jenis'), ('lokasi', 'Lokasi'), ('sasaran', 'Sasaran')),
            'baris': baris,
            'ringkas': [{'label': 'Kegiatan', 'nilai': len(baris)},
                        {'label': 'Jenis', 'nilai': len({b['jenis'] for b in baris})}],
            'catatan': 'Sumber: menu Agenda. Cetak untuk ditempel di papan pengumuman.'}


# ------------------------------------------------------------------ keuangan
def lap_tagihan():
    baris = _q("""SELECT s.nis, s.full_name AS nama, COALESCE(c.name, '-') AS kelas,
                         i.invoice_no AS no_tagihan, i.period AS periode,
                         COALESCE(i.due_date, '-') AS jatuh_tempo,
                         i.total, COALESCE(i.paid_amount, 0) AS dibayar,
                         COALESCE(i.total, 0) - COALESCE(i.paid_amount, 0) AS sisa,
                         COALESCE(i.status, '-') AS status
                    FROM invoices i JOIN students s ON s.id = i.student_id
                    LEFT JOIN classes c ON c.id = s.class_id
                   WHERE COALESCE(i.status, '') <> 'lunas'
                   ORDER BY i.due_date, s.full_name""")
    for b in baris:
        b['sisa'] = max(0, b['sisa'] or 0)
    return {'judul': 'Daftar Tagihan Belum Lunas',
            'subjudul': 'Seluruh tagihan terbuka',
            'kolom': _kolom(('nis', 'NIS'), ('nama', 'Nama Murid'), ('kelas', 'Kelas'),
                            ('periode', 'Periode'), ('jatuh_tempo', 'Jatuh tempo', 'left', FMT_TGL),
                            ('total', 'Tagihan', 'right', 'rp'), ('dibayar', 'Dibayar', 'right', 'rp'),
                            ('sisa', 'Sisa', 'right', 'rp'), ('status', 'Status')),
            'baris': baris,
            'ringkas': [{'label': 'Tagihan terbuka', 'nilai': len(baris)},
                        {'label': 'Nilai tagihan', 'nilai': S.rupiah(sum(b['total'] or 0 for b in baris))},
                        {'label': 'Sudah dibayar', 'nilai': S.rupiah(sum(b['dibayar'] or 0 for b in baris))},
                        {'label': 'Sisa piutang', 'nilai': S.rupiah(sum(b['sisa'] or 0 for b in baris))}],
            'total': {'total': sum(b['total'] or 0 for b in baris),
                      'dibayar': sum(b['dibayar'] or 0 for b in baris),
                      'sisa': sum(b['sisa'] or 0 for b in baris)},
            'catatan': 'Dipakai untuk penagihan: diurutkan menurut jatuh tempo.'}


def lap_penerimaan():
    awal, akhir = _tahun_buku()
    baris = _q("""SELECT p.date AS tanggal, p.receipt_no AS kuitansi,
                         COALESCE(i.invoice_no, '-') AS no_tagihan,
                         s.full_name AS nama, COALESCE(c.name, '-') AS kelas,
                         COALESCE(p.method, '-') AS metode, p.amount AS jumlah
                    FROM payments p
                    JOIN students s ON s.id = p.student_id
                    LEFT JOIN invoices i ON i.id = p.invoice_id
                    LEFT JOIN classes c ON c.id = s.class_id
                   WHERE p.date BETWEEN ? AND ?
                   ORDER BY p.date, p.id""", (awal, akhir))
    return {'judul': 'Rekap Penerimaan Pembayaran',
            'subjudul': f'{awal} s.d. {akhir}',
            'kolom': _kolom(('tanggal', 'Tanggal', 'left', FMT_TGL), ('kuitansi', 'Kuitansi'),
                            ('nama', 'Nama Murid'), ('kelas', 'Kelas'),
                            ('no_tagihan', 'Tagihan'), ('metode', 'Metode'),
                            ('jumlah', 'Jumlah', 'right', 'rp')),
            'baris': baris,
            'ringkas': [{'label': 'Kuitansi', 'nilai': len(baris)},
                        {'label': 'Total diterima', 'nilai': S.rupiah(sum(b['jumlah'] or 0 for b in baris))},
                        {'label': 'Metode', 'nilai': len({b['metode'] for b in baris})}],
            'total': {'jumlah': sum(b['jumlah'] or 0 for b in baris)},
            'catatan': 'Sumber: Penerimaan Pembayaran (kuitansi).'}


def lap_pengeluaran():
    awal, akhir = _tahun_buku()
    baris = _q("""SELECT e.date AS tanggal, e.voucher_no AS voucher,
                         COALESCE(a.name, '-') AS akun,
                         COALESCE(v.name, '-') AS vendor,
                         e.description AS keterangan, e.amount AS jumlah,
                         COALESCE(e.status, '-') AS status
                    FROM expenses e
                    LEFT JOIN accounts a ON a.id = e.account_id
                    LEFT JOIN vendors v ON v.id = e.vendor_id
                   WHERE e.date BETWEEN ? AND ?
                   ORDER BY e.date, e.id""", (awal, akhir))
    return {'judul': 'Rekap Pengeluaran',
            'subjudul': f'{awal} s.d. {akhir}',
            'kolom': _kolom(('tanggal', 'Tanggal', 'left', FMT_TGL), ('voucher', 'Voucher'),
                            ('akun', 'Akun'), ('vendor', 'Vendor'), ('keterangan', 'Keterangan'),
                            ('jumlah', 'Jumlah', 'right', 'rp'), ('status', 'Status')),
            'baris': baris,
            'ringkas': [{'label': 'Voucher', 'nilai': len(baris)},
                        {'label': 'Total keluar', 'nilai': S.rupiah(sum(b['jumlah'] or 0 for b in baris))}],
            'total': {'jumlah': sum(b['jumlah'] or 0 for b in baris)},
            'catatan': 'Sumber: menu Pengeluaran (voucher).'}


def lap_laba_rugi():
    awal, akhir = _tahun_buku()
    pl = S.report_pl(awal, akhir)
    baris = ([{'kelompok': 'Pendapatan', 'kode': r.get('code'), 'akun': r['name'],
               'jumlah': r['amount']} for r in pl['revenue']]
             + [{'kelompok': 'Beban', 'kode': r.get('code'), 'akun': r['name'],
                 'jumlah': r['amount']} for r in pl['expense']])
    return {'judul': 'Laporan Laba Rugi',
            'subjudul': f'{awal} s.d. {akhir}',
            'kolom': _kolom(('kelompok', 'Kelompok'), ('kode', 'Kode'), ('akun', 'Akun'),
                            ('jumlah', 'Jumlah', 'right', 'rp')),
            'baris': baris,
            'ringkas': [{'label': 'Pendapatan', 'nilai': S.rupiah(pl['total_revenue'])},
                        {'label': 'Beban', 'nilai': S.rupiah(pl['total_expense'])},
                        {'label': 'Surplus (defisit)', 'nilai': S.rupiah(pl['surplus'])}],
            'total': {'jumlah': pl['surplus']},
            'catatan': 'Surplus = total pendapatan - total beban pada rentang tanggal ini.'}


def lap_neraca_saldo():
    tb = S.trial_balance()
    baris = [{'kode': r['code'], 'akun': r['name'], 'tipe': r['type'],
              'debit': r['total_debit'], 'kredit': r['total_credit'],
              'saldo': abs(r['balance']),
              'posisi': 'K' if (r['balance'] or 0) < 0 or r['normal_balance'] == 'K' else 'D'}
             for r in tb['rows']]
    return {'judul': 'Neraca Saldo',
            'subjudul': 'Seluruh akun buku besar',
            'kolom': _kolom(('kode', 'Kode'), ('akun', 'Nama Akun'), ('tipe', 'Tipe'),
                            ('debit', 'Debit', 'right', 'rp'), ('kredit', 'Kredit', 'right', 'rp'),
                            ('saldo', 'Saldo', 'right', 'rp'), ('posisi', 'D/K', 'right')),
            'baris': baris,
            'ringkas': [{'label': 'Akun', 'nilai': len(baris)},
                        {'label': 'Total debit', 'nilai': S.rupiah(tb['total_debit'] if 'total_debit' in tb else sum(r['total_debit'] for r in tb['rows']))},
                        {'label': 'Seimbang',
                         'nilai': 'ya' if abs(sum(r['total_debit'] for r in tb['rows'])
                                             - sum(r['total_credit'] for r in tb['rows'])) < 1 else 'tidak'}],
            'total': {'debit': sum(r['total_debit'] for r in tb['rows']),
                      'kredit': sum(r['total_credit'] for r in tb['rows'])},
            'catatan': 'Debit dan kredit harus sama. Saldo ditampilkan sebagai nilai positif dengan posisi D/K.'}


def lap_umur_piutang():
    rows = S.aging_report() or []

    def bucket(h):
        h = h or 0
        for batas, nama in ((30, '0-30 hari'), (60, '31-60 hari'),
                            (90, '61-90 hari'), (None, '> 90 hari')):
            if batas is None or h <= batas:
                return nama

    baris = [{'nama': r['full_name'], 'nis': r['nis'], 'program': r['program'] or '-',
              'tagihan': r['invoice_no'], 'periode': r['period'],
              'jatuh_tempo': r['due_date'], 'umur': r['days_overdue'] or 0,
              'kelompok': bucket(r['days_overdue']),
              'sisa': r['outstanding'] or 0} for r in rows]
    per = {}
    for b in baris:
        per.setdefault(b['kelompok'], 0)
        per[b['kelompok']] += b['sisa']
    ringkas = [{'label': 'Tagihan terbuka', 'nilai': len(baris)},
               {'label': 'Total piutang', 'nilai': S.rupiah(sum(b['sisa'] for b in baris))}]
    for nama in ('0-30 hari', '31-60 hari', '61-90 hari', '> 90 hari'):
        if nama in per:
            ringkas.append({'label': nama, 'nilai': S.rupiah(per[nama])})
    return {'judul': 'Umur Piutang (Aging)',
            'subjudul': 'Dikelompokkan menurut umur tunggakan',
            'kolom': _kolom(('nis', 'NIS'), ('nama', 'Nama Murid'), ('program', 'Program'),
                            ('tagihan', 'Tagihan'), ('periode', 'Periode'),
                            ('jatuh_tempo', 'Jatuh tempo', 'left', FMT_TGL),
                            ('umur', 'Umur (hari)', 'right', 'num'),
                            ('kelompok', 'Kelompok'), ('sisa', 'Sisa', 'right', 'rp')),
            'baris': baris,
            'ringkas': ringkas,
            'total': {'sisa': sum(b['sisa'] for b in baris)},
            'catatan': 'Semakin tua umur piutang, semakin sulit tertagih. '
                       'Sumber: view v_receivable (tagihan berstatus belum/lunas sebagian).'}


# ------------------------------------------------------------------ SDM
def lap_payroll():
    per = _q('SELECT period FROM payrolls ORDER BY period DESC LIMIT 1', one=True)
    p = (per or {}).get('period') or _acuan()[:7]
    baris = _q("""SELECT e.nip, e.full_name AS nama, COALESCE(e.position, '-') AS jabatan,
                         p.basic AS gaji_pokok,
                         COALESCE(p.allowance_role, 0) + COALESCE(p.allowance_transport, 0)
                       + COALESCE(p.allowance_meal, 0) + COALESCE(p.allowance_other, 0) AS tunjangan,
                         COALESCE(p.total_deduction, 0) AS potongan,
                         COALESCE(p.net, 0) AS diterima, COALESCE(p.status, '-') AS status
                    FROM payrolls p JOIN employees e ON e.id = p.employee_id
                   WHERE p.period = ? ORDER BY e.full_name""", (p,))
    return {'judul': 'Rekap Payroll Pegawai',
            'subjudul': f'Periode {S.bulan_id(p)}',
            'kolom': _kolom(('nip', 'NIP'), ('nama', 'Nama Pegawai'), ('jabatan', 'Jabatan'),
                            ('gaji_pokok', 'Gaji pokok', 'right', 'rp'),
                            ('tunjangan', 'Tunjangan', 'right', 'rp'),
                            ('potongan', 'Potongan', 'right', 'rp'),
                            ('diterima', 'Diterima', 'right', 'rp'), ('status', 'Status')),
            'baris': baris,
            'ringkas': [{'label': 'Pegawai', 'nilai': len(baris)},
                        {'label': 'Bruto',
                         'nilai': S.rupiah(sum((b['gaji_pokok'] or 0) + (b['tunjangan'] or 0)
                                               for b in baris))},
                        {'label': 'Potongan', 'nilai': S.rupiah(sum(b['potongan'] or 0 for b in baris))},
                        {'label': 'Total diterima', 'nilai': S.rupiah(sum(b['diterima'] or 0 for b in baris))}],
            'total': {'diterima': sum(b['diterima'] or 0 for b in baris)},
            'catatan': 'Potongan mencakup BPJS Kesehatan, BPJS Ketenagakerjaan, PPh 21, '
                       'dan potongan lain sesuai pengaturan payroll.'}


def lap_kehadiran_pegawai():
    baris = _q("""SELECT e.nip, e.full_name AS nama, e.department AS unit,
                         COUNT(a.id) AS hari,
                         SUM(CASE WHEN a.status = 'H' THEN 1 ELSE 0 END) AS hadir,
                         SUM(CASE WHEN a.status = 'I' THEN 1 ELSE 0 END) AS izin,
                         SUM(CASE WHEN a.status = 'S' THEN 1 ELSE 0 END) AS sakit,
                         SUM(COALESCE(a.late_minutes, 0)) AS terlambat_menit
                    FROM employees e LEFT JOIN employee_attendance a ON a.employee_id = e.id
                   WHERE e.status = 'aktif'
                   GROUP BY e.id ORDER BY e.full_name""")
    return {'judul': 'Rekap Kehadiran Pegawai',
            'subjudul': 'Pegawai aktif',
            'kolom': _kolom(('nip', 'NIP'), ('nama', 'Nama Pegawai'), ('unit', 'Unit'),
                            ('hari', 'Hari', 'right', 'num'), ('hadir', 'Hadir', 'right', 'num'),
                            ('izin', 'Izin', 'right', 'num'), ('sakit', 'Sakit', 'right', 'num'),
                            ('terlambat_menit', 'Terlambat (menit)', 'right', 'num')),
            'baris': baris,
            'ringkas': [{'label': 'Pegawai', 'nilai': len(baris)},
                        {'label': 'Total hadir', 'nilai': sum(b['hadir'] or 0 for b in baris)},
                        {'label': 'Total terlambat (menit)', 'nilai': sum(b['terlambat_menit'] or 0 for b in baris)}],
            'catatan': 'Terlambat dihitung dari selisih jam masuk terhadap batas jam masuk.'}


def lap_cuti():
    baris = _q("""SELECT l.date_start AS mulai, l.date_end AS selesai, e.full_name AS nama,
                         e.department AS unit, l.type AS jenis, COALESCE(l.days, 0) AS hari,
                         COALESCE(l.status, '-') AS status, COALESCE(l.reason, '-') AS alasan
                    FROM leave_requests l LEFT JOIN employees e ON e.id = l.employee_id
                   ORDER BY l.date_start DESC""")
    return {'judul': 'Rekap Izin & Cuti Pegawai',
            'subjudul': 'Seluruh pengajuan',
            'kolom': _kolom(('nama', 'Nama Pegawai'), ('unit', 'Unit'), ('jenis', 'Jenis'),
                            ('mulai', 'Mulai', 'left', FMT_TGL), ('selesai', 'Selesai', 'left', FMT_TGL),
                            ('hari', 'Hari', 'right', 'num'), ('status', 'Status'), ('alasan', 'Alasan')),
            'baris': baris,
            'ringkas': [{'label': 'Pengajuan', 'nilai': len(baris)},
                        {'label': 'Disetujui',
                         'nilai': sum(1 for b in baris if (b['status'] or '').lower() in ('disetujui', 'approved', 'setuju'))},
                        {'label': 'Total hari', 'nilai': sum(b['hari'] or 0 for b in baris)}],
            'catatan': 'Cuti yang disetujui otomatis memengaruhi rekap kehadiran pegawai.'}


# ------------------------------------------------------------------ operasional
def lap_stok():
    baris = _q("""SELECT i.sku, i.name AS barang, COALESCE(c.name, '-') AS kategori,
                         i.unit AS satuan, i.current_stock AS stok, i.min_stock AS minimum,
                         i.location AS lokasi,
                         CASE WHEN i.current_stock <= i.min_stock THEN 'PERLU BELI' ELSE 'aman' END AS status
                    FROM items i LEFT JOIN item_categories c ON c.id = i.category_id
                   WHERE i.is_active = 1 ORDER BY status, i.name""")
    return {'judul': 'Daftar Stok Barang & Alat',
            'subjudul': 'Barang aktif',
            'kolom': _kolom(('sku', 'SKU'), ('barang', 'Barang'), ('kategori', 'Kategori'),
                            ('satuan', 'Satuan'), ('stok', 'Stok', 'right', 'num'),
                            ('minimum', 'Minimum', 'right', 'num'), ('lokasi', 'Lokasi'),
                            ('status', 'Status')),
            'baris': baris,
            'ringkas': [{'label': 'Barang', 'nilai': len(baris)},
                        {'label': 'Perlu dibeli', 'nilai': sum(1 for b in baris if b['status'] == 'PERLU BELI')}],
            'catatan': 'Barang bertanda PERLU BELI sudah menyentuh atau di bawah stok minimum.'}


def lap_perpustakaan():
    baris = _q("""SELECT b.code AS kode, b.title AS judul, b.author AS pengarang,
                         b.copies AS salinan, b.available AS tersedia,
                         (SELECT COUNT(*) FROM v_book_loans l WHERE l.book_id = b.id
                           AND l.return_date IS NULL) AS dipinjam
                    FROM books b ORDER BY b.title""")
    return {'judul': 'Daftar Buku & Sirkulasi',
            'subjudul': 'Koleksi perpustakaan',
            'kolom': _kolom(('kode', 'Kode'), ('judul', 'Judul'), ('pengarang', 'Pengarang'),
                            ('salinan', 'Salinan', 'right', 'num'),
                            ('tersedia', 'Tersedia', 'right', 'num'),
                            ('dipinjam', 'Dipinjam', 'right', 'num')),
            'baris': baris,
            'ringkas': [{'label': 'Judul', 'nilai': len(baris)},
                        {'label': 'Total salinan', 'nilai': sum(b['salinan'] or 0 for b in baris)},
                        {'label': 'Sedang dipinjam', 'nilai': sum(b['dipinjam'] or 0 for b in baris)}],
            'catatan': 'Buku yang semua salinannya dipinjam tidak akan bisa dipinjam lagi.'}


def lap_kantin():
    awal, akhir = _tahun_buku()
    baris = _q("""SELECT cs.date AS tanggal, cs.sale_no AS nomor,
                         COALESCE(s.full_name, '-') AS murid,
                         COALESCE(p.name, '-') AS produk, cs.qty AS jumlah,
                         cs.unit_price AS harga, cs.total AS total,
                         COALESCE(cs.method, '-') AS metode
                    FROM canteen_sales cs
                    LEFT JOIN students s ON s.id = cs.student_id
                    LEFT JOIN canteen_products p ON p.id = cs.product_id
                   WHERE cs.date BETWEEN ? AND ?
                   ORDER BY cs.date DESC, cs.id DESC""", (awal, akhir))
    return {'judul': 'Rekap Penjualan Kantin',
            'subjudul': f'{awal} s.d. {akhir}',
            'kolom': _kolom(('tanggal', 'Tanggal', 'left', FMT_TGL), ('nomor', 'Nomor'),
                            ('murid', 'Murid'), ('produk', 'Produk'),
                            ('jumlah', 'Qty', 'right', 'num'), ('harga', 'Harga', 'right', 'rp'),
                            ('total', 'Total', 'right', 'rp'), ('metode', 'Metode')),
            'baris': baris,
            'ringkas': [{'label': 'Transaksi', 'nilai': len(baris)},
                        {'label': 'Omzet', 'nilai': S.rupiah(sum(b['total'] or 0 for b in baris))}],
            'total': {'total': sum(b['total'] or 0 for b in baris)},
            'catatan': 'Penjualan tunai maupun potong saldo murid.'}


def lap_aset():
    baris = _q("""SELECT a.asset_no AS nomor, a.name AS aset, COALESCE(a.category, '-') AS kategori,
                         COALESCE(a.location, '-') AS lokasi, a.acquisition_date AS perolehan,
                         a.acquisition_cost AS harga,
                         COALESCE(a.accumulated_dep, 0) AS penyusutan,
                         COALESCE(a.acquisition_cost, 0) - COALESCE(a.accumulated_dep, 0) AS nilai_buku,
                         COALESCE(a.condition, '-') AS kondisi
                    FROM assets a ORDER BY a.asset_no""")
    return {'judul': 'Daftar Aset Tetap & Nilai Buku',
            'subjudul': 'Seluruh aset tercatat',
            'kolom': _kolom(('nomor', 'No. Aset'), ('aset', 'Nama Aset'), ('kategori', 'Kategori'),
                            ('lokasi', 'Lokasi'), ('perolehan', 'Perolehan', 'left', FMT_TGL),
                            ('harga', 'Harga', 'right', 'rp'),
                            ('penyusutan', 'Penyusutan', 'right', 'rp'),
                            ('nilai_buku', 'Nilai buku', 'right', 'rp'), ('kondisi', 'Kondisi')),
            'baris': baris,
            'ringkas': [{'label': 'Aset', 'nilai': len(baris)},
                        {'label': 'Harga perolehan', 'nilai': S.rupiah(sum(b['harga'] or 0 for b in baris))},
                        {'label': 'Nilai buku', 'nilai': S.rupiah(sum(b['nilai_buku'] or 0 for b in baris))}],
            'total': {'harga': sum(b['harga'] or 0 for b in baris),
                      'nilai_buku': sum(b['nilai_buku'] or 0 for b in baris)},
            'catatan': 'Nilai buku = harga perolehan - akumulasi penyusutan.'}


def lap_sosialisasi_dokumen():
    data = S.sosialisasi_dokumen()
    baris = []
    for d in data['dokumen']:
        target = d.get('target') or 0
        dibaca = d.get('dibaca') or 0
        baris.append({'kode': d['kode'], 'judul': d['judul'],
                      'audiens': ', '.join(d.get('audiens') or []) or '-',
                      'target': target, 'dibaca': dibaca,
                      'belum': max(0, target - dibaca),
                      'cakupan': round(100 * dibaca / target, 1) if target else 0.0})
    rk = data.get('ringkas') or {}
    return {'judul': 'Status Sosialisasi Dokumen K1-K14',
            'subjudul': 'Bukti baca per dokumen',
            'kolom': _kolom(('kode', 'Kode'), ('judul', 'Dokumen'), ('audiens', 'Audiens'),
                            ('target', 'Sasaran', 'right', 'num'),
                            ('dibaca', 'Dibaca', 'right', 'num'),
                            ('belum', 'Belum', 'right', 'num'),
                            ('cakupan', 'Cakupan', 'right', 'pct')),
            'baris': baris,
            'ringkas': [{'label': 'Dokumen', 'nilai': rk.get('dokumen', len(baris))},
                        {'label': 'Kewajiban baca', 'nilai': rk.get('kewajiban', 0)},
                        {'label': 'Cakupan', 'nilai': f"{rk.get('cakupan', 0)}%"}],
            'catatan': 'Cakupan 100% berarti seluruh peran sasaran sudah menandai "sudah membaca".'}


# ------------------------------------------------------------------ katalog
LAPORAN = {
    # kode: (nama, modul, keterangan, peran, fungsi)
    'murid-kelas': ('Daftar Murid per Kelas', 'Akademik',
                    'NIS, nama, program, wali, dan telepon', ('super_admin', 'kepala_sekolah',
                    'akademik', 'ustadzah', 'bendahara'), lap_murid_kelas),
    'kehadiran-kelas': ('Rekap Kehadiran per Kelas', 'Akademik',
                        'Hadir, sakit, izin, alpa, dan persentase', ('super_admin', 'kepala_sekolah',
                        'akademik', 'ustadzah'), lap_kehadiran_kelas),
    'tahfidz': ('Rekap Setoran Tahfidz', 'Akademik',
                'Jumlah setoran, surah, rata nilai, terakhir setor', ('super_admin', 'kepala_sekolah',
                'akademik', 'ustadzah'), lap_tahfidz),
    'asesmen-kelas': ('Capaian Asesmen per Kelas', 'Akademik',
                      'Sebaran skala BB / MB / BSH / BSB', ('super_admin', 'kepala_sekolah',
                      'akademik', 'ustadzah'), lap_asesmen_kelas),
    'rapor-kelas': ('Status Rapor Naratif', 'Akademik',
                    'Narasi yang sudah dan belum disusun', ('super_admin', 'kepala_sekolah',
                    'akademik', 'ustadzah'), lap_rapor_kelas),
    'agenda': ('Agenda & Kalender Kegiatan', 'Akademik',
               'Jadwal kegiatan sekolah', ('super_admin', 'kepala_sekolah', 'akademik',
               'ustadzah', 'hrd'), lap_agenda),
    'tagihan': ('Daftar Tagihan Belum Lunas', 'Keuangan',
                'Per murid, urut jatuh tempo, sisa piutang', ('super_admin', 'kepala_sekolah',
                'bendahara'), lap_tagihan),
    'penerimaan': ('Rekap Penerimaan Pembayaran', 'Keuangan',
                   'Kuitansi tahun buku berjalan', ('super_admin', 'kepala_sekolah',
                   'bendahara'), lap_penerimaan),
    'pengeluaran': ('Rekap Pengeluaran', 'Keuangan',
                    'Voucher pengeluaran tahun buku berjalan', ('super_admin', 'kepala_sekolah',
                    'bendahara'), lap_pengeluaran),
    'laba-rugi': ('Laporan Laba Rugi', 'Keuangan',
                  'Pendapatan, beban, dan surplus', ('super_admin', 'kepala_sekolah',
                  'bendahara'), lap_laba_rugi),
    'neraca-saldo': ('Neraca Saldo', 'Keuangan',
                     'Seluruh akun buku besar, D = K', ('super_admin', 'kepala_sekolah',
                     'bendahara'), lap_neraca_saldo),
    'umur-piutang': ('Umur Piutang (Aging)', 'Keuangan',
                     'Tunggakan menurut umur', ('super_admin', 'kepala_sekolah',
                     'bendahara'), lap_umur_piutang),
    'payroll': ('Rekap Payroll Pegawai', 'SDM',
                'Gaji, tunjangan, potongan, diterima', ('super_admin', 'kepala_sekolah',
                'hrd', 'bendahara'), lap_payroll),
    'kehadiran-pegawai': ('Rekap Kehadiran Pegawai', 'SDM',
                          'Hadir, izin, sakit, keterlambatan', ('super_admin', 'kepala_sekolah',
                          'hrd'), lap_kehadiran_pegawai),
    'cuti': ('Rekap Izin & Cuti Pegawai', 'SDM',
             'Pengajuan cuti dan statusnya', ('super_admin', 'kepala_sekolah', 'hrd',
             'ustadzah'), lap_cuti),
    'stok': ('Daftar Stok Barang & Alat', 'Operasional',
             'Stok, minimum, dan tanda perlu beli', ('super_admin', 'kepala_sekolah',
             'inventaris', 'hrd'), lap_stok),
    'perpustakaan': ('Daftar Buku & Sirkulasi', 'Operasional',
                     'Salinan, tersedia, dipinjam', ('super_admin', 'kepala_sekolah',
                     'akademik', 'ustadzah'), lap_perpustakaan),
    'kantin': ('Rekap Penjualan Kantin', 'Operasional',
               'Transaksi dan omzet tahun buku', ('super_admin', 'kepala_sekolah',
               'bendahara'), lap_kantin),
    'aset': ('Daftar Aset Tetap', 'Operasional',
             'Harga perolehan, penyusutan, nilai buku', ('super_admin', 'kepala_sekolah',
             'inventaris', 'bendahara'), lap_aset),
    'sosialisasi-dokumen': ('Status Sosialisasi Dokumen', 'Dokumen',
                            'Bukti baca dokumen K1-K14', ('super_admin', 'kepala_sekolah',
                            'akademik', 'hrd', 'ustadzah'), lap_sosialisasi_dokumen),
}


def katalog(user=None):
    """Daftar laporan yang boleh dilihat peran pengguna."""
    peran = (user or {}).get('role') or 'super_admin'
    out = []
    for kode, (nama, modul, ket, peran_ok, _fn) in LAPORAN.items():
        if peran not in peran_ok and peran != 'super_admin':
            continue
        out.append({'kode': kode, 'nama': nama, 'modul': modul, 'keterangan': ket})
    urut_modul = ['Akademik', 'Keuangan', 'SDM', 'Operasional', 'Dokumen']
    out.sort(key=lambda x: (urut_modul.index(x['modul']) if x['modul'] in urut_modul else 9,
                            x['nama']))
    return out


def ambil(kode, user=None):
    """Ambil satu laporan lengkap. Mengembalikan (status, payload)."""
    item = LAPORAN.get(kode)
    if not item:
        return 404, {'error': 'Laporan tidak dikenal'}
    nama, modul, ket, peran_ok, fn = item
    peran = (user or {}).get('role') or ''
    if peran not in peran_ok and peran != 'super_admin':
        return 403, {'error': 'Peran Anda tidak berhak membuka laporan ini'}
    try:
        isi = fn()
    except Exception as e:                                  # laporan tidak boleh menjatuhkan server
        return 500, {'error': f'Laporan gagal disusun: {e}'}
    isi.update({'kode': kode, 'modul': modul, 'keterangan': ket, 'acuan': _acuan()})
    return 200, isi
