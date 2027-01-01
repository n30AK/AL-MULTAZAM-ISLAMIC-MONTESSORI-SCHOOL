#!/usr/bin/env python3
"""Manifest sumber daya SIMS — mendefinisikan tabel, kolom, formulir, dan hak akses."""


def F(name, label, typ='text', **kw):
    d = {'name': name, 'label': label, 'type': typ}
    d.update(kw)
    return d


MONEY = 'money'
DATE = 'date'

# ---------------------------------------------------------------- resources
RES = {}

def R(key, **kw):
    kw['key'] = key
    RES[key] = kw

# ============================ MASTER DATA ============================
R('students', label='Murid', module='master', table='students', icon='users',
  sql="""SELECT s.id, s.nis, s.full_name, s.nickname, s.gender, s.birth_date, s.program_id,
                s.class_id, s.status, s.scholarship_pct, s.address, s.blood_type, s.allergies,
                p.name AS program_name, c.name AS class_name,
                g.full_name AS parent_name, g.phone AS parent_phone
         FROM students s
         LEFT JOIN programs p ON p.id = s.program_id
         LEFT JOIN classes  c ON c.id = s.class_id
         LEFT JOIN guardians g ON g.student_id = s.id AND g.is_primary = 1""",
  search=['s.full_name', 's.nis', 'g.full_name', 'g.phone'],
  order='s.full_name',
  cols=[('nis', 'NIS'), ('full_name', 'Nama Murid'), ('class_name', 'Kelas'),
        ('program_name', 'Program'), ('parent_name', 'Wali'), ('status', 'Status')],
  fields=[F('nis', 'NIS'), F('full_name', 'Nama Lengkap', req=True), F('nickname', 'Nama Panggilan'),
          F('gender', 'Jenis Kelamin', 'select', opts=[('L', 'Laki-laki'), ('P', 'Perempuan')]),
          F('birth_place', 'Tempat Lahir'), F('birth_date', 'Tanggal Lahir', DATE),
          F('blood_type', 'Gol. Darah', 'select', opts=['A', 'B', 'AB', 'O', '-']),
          F('allergies', 'Alergi'), F('address', 'Alamat', 'textarea'),
          F('program_id', 'Program', 'lookup', lookup='programs', req=True, in_list=False),
          F('class_id', 'Kelas', 'lookup', lookup='classes', in_list=False),
          F('status', 'Status', 'select', in_list=False,
            opts=['calon', 'aktif', 'cuti', 'lulus', 'keluar', 'nonaktif']),
          F('scholarship_pct', 'Beasiswa (%)', 'number', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah'],
  write_roles=['super_admin', 'akademik'])

R('guardians', label='Orang Tua / Wali', module='master', table='guardians', icon='user-group',
  sql="""SELECT g.id, g.student_id, s.full_name AS student_name, g.relation, g.full_name,
                g.occupation, g.phone, g.whatsapp, g.email, g.is_primary, g.is_billing
         FROM guardians g JOIN students s ON s.id = g.student_id""",
  search=['g.full_name', 's.full_name', 'g.phone'], order='s.full_name',
  cols=[('student_name', 'Murid'), ('relation', 'Hubungan'), ('full_name', 'Nama Wali'),
        ('occupation', 'Pekerjaan'), ('phone', 'Telepon'), ('is_primary', 'Utama')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('relation', 'Hubungan', 'select', opts=['Ayah', 'Ibu', 'Wali'], req=True),
          F('full_name', 'Nama Lengkap', req=True), F('nik', 'NIK', in_list=False),
          F('occupation', 'Pekerjaan'), F('phone', 'Telepon', req=True), F('whatsapp', 'WhatsApp'),
          F('email', 'Email', in_list=False), F('address', 'Alamat', 'textarea', in_list=False),
          F('is_primary', 'Wali Utama', 'bool', in_list=False),
          F('is_billing', 'Penanggung Jawab Tagihan', 'bool', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'bendahara', 'ustadzah'],
  write_roles=['super_admin', 'akademik'])

R('employees', label='Pegawai & Ustadzah', module='master', table='employees', icon='badge',
  sql="""SELECT id, nip, full_name, nickname, gender, position, department, employment_type,
                join_date, phone, email, basic_salary, status, education
         FROM employees""",
  search=['full_name', 'nip', 'position', 'phone'], order='full_name',
  cols=[('nip', 'NIP'), ('full_name', 'Nama'), ('position', 'Jabatan'), ('department', 'Unit'),
        ('employment_type', 'Status Kerja'), ('join_date', 'Mulai'), ('status', 'Aktif')],
  fields=[F('nip', 'NIP'), F('full_name', 'Nama Lengkap', req=True), F('nickname', 'Panggilan'),
          F('gender', 'Jenis Kelamin', 'select', opts=[('L', 'Laki-laki'), ('P', 'Perempuan')]),
          F('birth_place', 'Tempat Lahir', in_list=False), F('birth_date', 'Tanggal Lahir', DATE, in_list=False),
          F('nik', 'NIK', in_list=False), F('npwp', 'NPWP', in_list=False),
          F('address', 'Alamat', 'textarea', in_list=False),
          F('phone', 'Telepon'), F('email', 'Email', in_list=False),
          F('position', 'Jabatan', req=True),
          F('department', 'Unit', 'select', opts=['Akademik', 'Keuangan', 'Umum', 'Manajemen']),
          F('employment_type', 'Status Kerja', 'select',
            opts=['tetap', 'kontrak', 'harian', 'magang', 'relawan']),
          F('join_date', 'Tanggal Masuk', DATE),
          F('education', 'Pendidikan Terakhir', in_list=False),
          F('basic_salary', 'Gaji Pokok', MONEY, in_list=False),
          F('allowance_role', 'Tunjangan Jabatan', MONEY, in_list=False),
          F('allowance_transport', 'Tunjangan Transport', MONEY, in_list=False),
          F('allowance_meal', 'Tunjangan Makan', MONEY, in_list=False),
          F('bpjs_kes_no', 'No. BPJS Kesehatan', in_list=False),
          F('bpjs_tk_no', 'No. BPJS Ketenagakerjaan', in_list=False),
          F('bank_name', 'Bank', in_list=False), F('bank_account', 'No. Rekening', in_list=False),
          F('status', 'Status', 'select', opts=['aktif', 'cuti', 'berhenti', 'nonaktif'])],
  roles=['super_admin', 'kepala_sekolah', 'hrd'],
  write_roles=['super_admin', 'hrd'])

R('classes', label='Kelas', module='master', table='classes', icon='door',
  sql="""SELECT c.id, c.name, c.level, c.capacity, c.room, c.program_id, c.homeroom_employee_id,
                c.is_active, p.name AS program_name, e.full_name AS homeroom_name,
                (SELECT COUNT(*) FROM students s WHERE s.class_id = c.id AND s.status='aktif') AS enrolled
         FROM classes c
         LEFT JOIN programs p ON p.id = c.program_id
         LEFT JOIN employees e ON e.id = c.homeroom_employee_id""",
  search=['c.name', 'p.name', 'e.full_name'], order='c.name',
  cols=[('name', 'Kelas'), ('program_name', 'Program'), ('level', 'Tingkat'),
        ('homeroom_name', 'Wali Kelas'), ('enrolled', 'Terisi'), ('capacity', 'Kapasitas'), ('room', 'Ruang')],
  fields=[F('program_id', 'Program', 'lookup', lookup='programs', req=True),
          F('name', 'Nama Kelas', req=True), F('level', 'Tingkat'),
          F('capacity', 'Kapasitas', 'number'), F('room', 'Ruang'),
          F('homeroom_employee_id', 'Wali Kelas', 'lookup', lookup='employees'),
          F('is_active', 'Aktif', 'bool')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'hrd'],
  write_roles=['super_admin', 'akademik'])

R('programs', label='Program', module='master', table='programs', icon='stack',
  sql="""SELECT p.id, p.code, p.name, p.age_min, p.age_max, p.monthly_fee, p.entry_fee,
                p.reg_fee, p.capacity,
                (SELECT COUNT(*) FROM students s WHERE s.program_id=p.id AND s.status='aktif') AS enrolled
         FROM programs p""",
  search=['p.name', 'p.code'], order='p.code',
  cols=[('code', 'Kode'), ('name', 'Program'), ('age_min', 'Usia Min'), ('age_max', 'Usia Maks'),
        ('monthly_fee', 'SPP/Bulan'), ('enrolled', 'Murid'), ('capacity', 'Kapasitas')],
  fields=[F('code', 'Kode', req=True), F('name', 'Nama Program', req=True),
          F('age_min', 'Usia Minimum', 'number'), F('age_max', 'Usia Maksimum', 'number'),
          F('monthly_fee', 'SPP per Bulan', MONEY), F('entry_fee', 'Uang Pangkal', MONEY, in_list=False),
          F('reg_fee', 'Biaya Pendaftaran', MONEY, in_list=False),
          F('capacity', 'Kapasitas', 'number')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'bendahara'],
  write_roles=['super_admin'])

R('users', label='Akun Pengguna', module='master', table='users', icon='shield',
  sql="""SELECT u.id, u.username, u.full_name, u.role, u.email, u.phone, u.is_active, u.last_login
         FROM users u""",
  search=['u.username', 'u.full_name', 'u.role'], order='u.username',
  cols=[('username', 'Username'), ('full_name', 'Nama'), ('role', 'Peran'),
        ('email', 'Email'), ('is_active', 'Aktif'), ('last_login', 'Login Terakhir')],
  fields=[F('username', 'Username', req=True), F('full_name', 'Nama Lengkap', req=True),
          F('role', 'Peran', 'select', req=True,
            opts=['super_admin', 'kepala_sekolah', 'bendahara', 'akademik', 'ustadzah',
                  'hrd', 'inventaris', 'orang_tua']),
          F('email', 'Email'), F('phone', 'Telepon', in_list=False),
          F('is_active', 'Aktif', 'bool'),
          F('password', 'Kata Sandi (isi bila ganti)', 'password', in_list=False, virtual=True)],
  roles=['super_admin'], write_roles=['super_admin'])

# ============================ AKADEMIK ============================
R('attendance', label='Kehadiran Murid', module='akademik', table='attendance', icon='check-square',
  sql="""SELECT a.id, a.student_id, a.date, a.status, a.note, s.full_name AS student_name,
                c.name AS class_name
         FROM attendance a
         JOIN students s ON s.id = a.student_id
         LEFT JOIN classes c ON c.id = s.class_id""",
  search=['s.full_name', 'a.date'], order='a.date DESC',
  cols=[('date', 'Tanggal'), ('student_name', 'Murid'), ('class_name', 'Kelas'),
        ('status', 'Status'), ('note', 'Catatan')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('date', 'Tanggal', DATE, req=True),
          F('status', 'Status', 'select', req=True,
            opts=[('H', 'Hadir'), ('S', 'Sakit'), ('I', 'Izin'), ('A', 'Alpa'), ('L', 'Libur')]),
          F('note', 'Catatan')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah'],
  write_roles=['super_admin', 'akademik', 'ustadzah'])

R('assessments', label='Asesmen Perkembangan', module='akademik', table='assessments', icon='chart',
  sql="""SELECT a.id, a.student_id, a.tp_code, a.scale, a.evidence, a.assessed_on,
                s.full_name AS student_name, c.name AS class_name
         FROM assessments a
         JOIN students s ON s.id = a.student_id
         LEFT JOIN classes c ON c.id = s.class_id""",
  search=['s.full_name', 'a.tp_code'], order='a.assessed_on DESC',
  cols=[('assessed_on', 'Tanggal'), ('student_name', 'Murid'), ('class_name', 'Kelas'),
        ('tp_code', 'Kode TP'), ('scale', 'Capaian'), ('evidence', 'Bukti')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('tp_code', 'Kode TP', req=True),
          F('scale', 'Capaian', 'select', req=True,
            opts=[('BB', 'BB — Belum Berkembang'), ('MB', 'MB — Mulai Berkembang'),
                  ('BSH', 'BSH — Berkembang Sesuai Harapan'), ('BSB', 'BSB — Berkembang Sangat Baik')]),
          F('assessed_on', 'Tanggal', DATE), F('evidence', 'Bukti / Catatan', 'textarea')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah'],
  write_roles=['super_admin', 'akademik', 'ustadzah'])

R('tahfidz', label='Setoran Tahfidz & Tahsin', module='akademik', table='tahfidz_records', icon='book',
  sql="""SELECT t.id, t.student_id, t.date, t.kind, t.surah, t.ayah_from, t.ayah_to,
                t.fluency, t.score, s.full_name AS student_name, c.name AS class_name
         FROM tahfidz_records t
         JOIN students s ON s.id = t.student_id
         LEFT JOIN classes c ON c.id = s.class_id""",
  search=['s.full_name', 't.surah'], order='t.date DESC',
  cols=[('date', 'Tanggal'), ('student_name', 'Murid'), ('kind', 'Jenis'), ('surah', 'Surah'),
        ('ayah_from', 'Ayat'), ('fluency', 'Kelancaran'), ('score', 'Nilai')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('date', 'Tanggal', DATE, req=True),
          F('kind', 'Jenis', 'select', opts=['tahfidz', 'tahsin', 'murajaah']),
          F('surah', 'Surah', req=True), F('ayah_from', 'Dari Ayat', 'number'),
          F('ayah_to', 'Sampai Ayat', 'number'),
          F('fluency', 'Kelancaran', 'select', opts=['lancar', 'terbata', 'perlu diulang']),
          F('tajwid', 'Tajwid', in_list=False), F('score', 'Nilai', 'number'),
          F('note', 'Catatan', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'orang_tua'],
  write_roles=['super_admin', 'akademik', 'ustadzah'])

R('lesson_plans', label='RPPH / Modul Ajar', module='akademik', table='lesson_plans', icon='file-text',
  sql="""SELECT l.id, l.class_id, l.week_no, l.theme, l.sub_theme, l.date_start, l.status,
                c.name AS class_name
         FROM lesson_plans l LEFT JOIN classes c ON c.id = l.class_id""",
  search=['l.theme', 'c.name'], order='l.week_no',
  cols=[('week_no', 'Pekan'), ('class_name', 'Kelas'), ('theme', 'Tema'),
        ('sub_theme', 'Sub Tema'), ('date_start', 'Mulai'), ('status', 'Status')],
  fields=[F('class_id', 'Kelas', 'lookup', lookup='classes', req=True),
          F('week_no', 'Pekan Ke-', 'number', req=True), F('theme', 'Tema', req=True),
          F('sub_theme', 'Sub Tema'), F('date_start', 'Tanggal Mulai', DATE),
          F('tp_codes', 'Kode TP', in_list=False), F('opening', 'Kegiatan Pembuka', 'textarea', in_list=False),
          F('core_activity', 'Kegiatan Inti', 'textarea', in_list=False),
          F('closing', 'Kegiatan Penutup', 'textarea', in_list=False),
          F('media', 'Media', in_list=False),
          F('status', 'Status', 'select', opts=['draf', 'review', 'disetujui'])],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah'],
  write_roles=['super_admin', 'akademik', 'ustadzah'])

R('report_cards', label='Rapor Naratif', module='akademik', table='report_cards', icon='award',
  sql="""SELECT r.id, r.student_id, r.term_id, r.narrative, r.status, r.published_at,
                s.full_name AS student_name, c.name AS class_name
         FROM report_cards r
         JOIN students s ON s.id = r.student_id
         LEFT JOIN classes c ON c.id = s.class_id""",
  search=['s.full_name'], order='s.full_name',
  cols=[('student_name', 'Murid'), ('class_name', 'Kelas'), ('status', 'Status'),
        ('published_at', 'Diterbitkan')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('term_id', 'Semester', 'lookup', lookup='terms', req=True),
          F('narrative', 'Narasi Perkembangan', 'textarea'),
          F('strengths', 'Kekuatan', 'textarea', in_list=False),
          F('growth_areas', 'Area Pertumbuhan', 'textarea', in_list=False),
          F('final_note', 'Catatan Penutup', 'textarea', in_list=False),
          F('status', 'Status', 'select', opts=['draf', 'final', 'terkirim'])],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'orang_tua'],
  write_roles=['super_admin', 'akademik', 'ustadzah'])

# ============================ KEUANGAN ============================
R('invoices', label='Tagihan SPP', module='keuangan', table='invoices', icon='receipt',
  sql="""SELECT i.id, i.invoice_no, i.student_id, i.period, i.due_date, i.description,
                i.amount, i.discount, i.total, i.paid_amount,
                (i.total - i.paid_amount) AS outstanding, i.status,
                s.nis, s.full_name AS student_name, c.name AS class_name
         FROM invoices i
         JOIN students s ON s.id = i.student_id
         LEFT JOIN classes c ON c.id = s.class_id""",
  search=['s.full_name', 'i.invoice_no', 'i.period'], order='i.period DESC, s.full_name',
  cols=[('invoice_no', 'No. Tagihan'), ('student_name', 'Murid'), ('period', 'Periode'),
        ('total', 'Tagihan'), ('paid_amount', 'Dibayar'), ('outstanding', 'Sisa'), ('status', 'Status')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('period', 'Periode (YYYY-MM)', req=True), F('due_date', 'Jatuh Tempo', DATE),
          F('description', 'Keterangan'), F('amount', 'Jumlah', MONEY, req=True),
          F('discount', 'Diskon', MONEY)],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'],
  write_roles=['super_admin', 'bendahara'])

R('payments', label='Penerimaan Pembayaran', module='keuangan', table='payments', icon='wallet',
  sql="""SELECT p.id, p.receipt_no, p.date, p.student_id, p.invoice_id, p.amount, p.method,
                p.bank, p.reference, p.note, s.full_name AS student_name
         FROM payments p JOIN students s ON s.id = p.student_id""",
  search=['s.full_name', 'p.receipt_no'], order='p.date DESC',
  cols=[('receipt_no', 'No. Kuitansi'), ('date', 'Tanggal'), ('student_name', 'Murid'),
        ('amount', 'Jumlah'), ('method', 'Metode'), ('bank', 'Bank'), ('reference', 'Referensi')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('invoice_id', 'Tagihan', 'lookup', lookup='invoices'),
          F('date', 'Tanggal', DATE, req=True), F('amount', 'Jumlah', MONEY, req=True),
          F('method', 'Metode', 'select', opts=['tunai', 'transfer', 'qris', 'va', 'lainnya']),
          F('bank', 'Bank'), F('reference', 'No. Referensi'), F('note', 'Catatan', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'],
  write_roles=['super_admin', 'bendahara'])

R('expenses', label='Pengeluaran', module='keuangan', table='expenses', icon='arrow-up-circle',
  sql="""SELECT e.id, e.voucher_no, e.date, e.amount, e.description, e.status, e.account_id,
                a.code AS account_code, a.name AS account_name, v.name AS vendor_name
         FROM expenses e
         LEFT JOIN accounts a ON a.id = e.account_id
         LEFT JOIN vendors v ON v.id = e.vendor_id""",
  search=['e.description', 'e.voucher_no', 'a.name', 'v.name'], order='e.date DESC',
  cols=[('date', 'Tanggal'), ('voucher_no', 'No. Voucher'), ('description', 'Uraian'),
        ('account_name', 'Akun'), ('amount', 'Jumlah'), ('status', 'Status')],
  fields=[F('date', 'Tanggal', DATE, req=True), F('description', 'Uraian', req=True),
          F('account_id', 'Akun Beban', 'lookup', lookup='accounts', req=True),
          F('vendor_id', 'Vendor', 'lookup', lookup='vendors'),
          F('amount', 'Jumlah', MONEY, req=True),
          F('payment_method', 'Metode', 'select', opts=['tunai', 'transfer']),
          F('status', 'Status', 'select', opts=['draft', 'diajukan', 'disetujui', 'dibayar', 'void'])],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'],
  write_roles=['super_admin', 'bendahara'])

R('accounts', label='Bagan Akun (COA)', module='keuangan', table='accounts', icon='list',
  sql="""SELECT id, code, name, type, subtype, normal_balance, is_active FROM accounts""",
  search=['name', 'code'], order='code',
  cols=[('code', 'Kode'), ('name', 'Nama Akun'), ('type', 'Tipe'), ('subtype', 'Kelompok'),
        ('normal_balance', 'Saldo Normal'), ('is_active', 'Aktif')],
  fields=[F('code', 'Kode Akun', req=True), F('name', 'Nama Akun', req=True),
          F('type', 'Tipe', 'select', opts=['aset', 'kewajiban', 'ekuitas', 'pendapatan', 'beban']),
          F('subtype', 'Kelompok'),
          F('normal_balance', 'Saldo Normal', 'select', opts=[('D', 'Debit'), ('K', 'Kredit')]),
          F('is_active', 'Aktif', 'bool')],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'], write_roles=['super_admin', 'bendahara'])

R('budgets', label='Anggaran', module='keuangan', table='budgets', icon='target',
  sql="""SELECT b.id, b.account_id, b.amount, b.note, a.code, a.name AS account_name,
                COALESCE((SELECT SUM(e.amount) FROM expenses e
                          WHERE e.account_id=b.account_id AND e.status='dibayar'),0) AS realized
         FROM budgets b JOIN accounts a ON a.id = b.account_id""",
  search=['a.name', 'a.code'], order='a.code',
  cols=[('account_name', 'Akun'), ('amount', 'Anggaran'), ('realized', 'Realisasi'), ('note', 'Catatan')],
  fields=[F('account_id', 'Akun', 'lookup', lookup='accounts', req=True),
          F('academic_year_id', 'Tahun Ajaran', 'lookup', lookup='academic_years', req=True),
          F('amount', 'Jumlah Anggaran', MONEY, req=True), F('note', 'Catatan')],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'], write_roles=['super_admin', 'bendahara'])

R('vendors', label='Vendor', module='keuangan', table='vendors', icon='truck',
  sql="SELECT id, name, category, contact, phone, email, address, is_active FROM vendors",
  search=['name', 'category', 'phone'], order='name',
  cols=[('name', 'Nama Vendor'), ('category', 'Kategori'), ('phone', 'Telepon'),
        ('email', 'Email'), ('is_active', 'Aktif')],
  fields=[F('name', 'Nama Vendor', req=True), F('category', 'Kategori'),
          F('contact', 'Kontak', in_list=False), F('phone', 'Telepon'),
          F('email', 'Email'), F('address', 'Alamat', 'textarea', in_list=False),
          F('npwp', 'NPWP', in_list=False), F('is_active', 'Aktif', 'bool')],
  roles=['super_admin', 'bendahara'], write_roles=['super_admin', 'bendahara'])

# ============================ HRD ============================
R('payrolls', label='Payroll', module='hrd', table='payrolls', icon='banknote',
  sql="""SELECT p.id, p.payroll_no, p.period, p.employee_id, p.gross, p.total_deduction,
                p.net, p.status, p.paid_date, e.full_name AS employee_name, e.position
         FROM payrolls p JOIN employees e ON e.id = p.employee_id""",
  search=['e.full_name', 'p.period'], order='p.period DESC, e.full_name',
  cols=[('period', 'Periode'), ('employee_name', 'Pegawai'), ('position', 'Jabatan'),
        ('gross', 'Bruto'), ('total_deduction', 'Potongan'), ('net', 'Diterima'), ('status', 'Status')],
  fields=[F('period', 'Periode'), F('employee_id', 'Pegawai', 'lookup', lookup='employees'),
          F('gross', 'Bruto', MONEY), F('net', 'Diterima', MONEY)],
  roles=['super_admin', 'kepala_sekolah', 'hrd', 'bendahara'],
  write_roles=['super_admin', 'hrd'])

R('leave_requests', label='Izin & Cuti', module='hrd', table='leave_requests', icon='calendar',
  sql="""SELECT l.id, l.employee_id, l.type, l.date_start, l.date_end, l.days, l.reason,
                l.status, e.full_name AS employee_name
         FROM leave_requests l JOIN employees e ON e.id = l.employee_id""",
  search=['e.full_name', 'l.type'], order='l.date_start DESC',
  cols=[('employee_name', 'Pegawai'), ('type', 'Jenis'), ('date_start', 'Mulai'),
        ('date_end', 'Selesai'), ('days', 'Hari'), ('status', 'Status')],
  fields=[F('employee_id', 'Pegawai', 'lookup', lookup='employees', req=True),
          F('type', 'Jenis', 'select', opts=['tahunan', 'sakit', 'melahirkan', 'izin', 'penting']),
          F('date_start', 'Mulai', DATE, req=True), F('date_end', 'Selesai', DATE, req=True),
          F('days', 'Jumlah Hari', 'number'), F('reason', 'Alasan', 'textarea'),
          F('status', 'Status', 'select', opts=['diajukan', 'disetujui', 'ditolak', 'dibatalkan'])],
  roles=['super_admin', 'kepala_sekolah', 'hrd'], write_roles=['super_admin', 'hrd', 'kepala_sekolah'])

R('employee_attendance', label='Kehadiran Pegawai', module='hrd', table='employee_attendance', icon='clock',
  sql="""SELECT a.id, a.employee_id, a.date, a.status, a.check_in, a.check_out, a.late_minutes,
                a.overtime_min, e.full_name AS employee_name
         FROM employee_attendance a JOIN employees e ON e.id = a.employee_id""",
  search=['e.full_name', 'a.date'], order='a.date DESC',
  cols=[('date', 'Tanggal'), ('employee_name', 'Pegawai'), ('status', 'Status'),
        ('check_in', 'Masuk'), ('check_out', 'Pulang'), ('late_minutes', 'Terlambat (mnt)')],
  fields=[F('employee_id', 'Pegawai', 'lookup', lookup='employees', req=True),
          F('date', 'Tanggal', DATE, req=True),
          F('status', 'Status', 'select', opts=[('H', 'Hadir'), ('S', 'Sakit'), ('I', 'Izin'),
                                                ('A', 'Alpa'), ('C', 'Cuti')]),
          F('check_in', 'Jam Masuk'), F('check_out', 'Jam Pulang'),
          F('late_minutes', 'Terlambat (menit)', 'number')],
  roles=['super_admin', 'kepala_sekolah', 'hrd'], write_roles=['super_admin', 'hrd'])

R('employee_kpi', label='KPI Pegawai', module='hrd', table='employee_kpi', icon='activity',
  sql="""SELECT k.id, k.employee_id, k.aspect, k.weight, k.score, k.note,
                e.full_name AS employee_name
         FROM employee_kpi k JOIN employees e ON e.id = k.employee_id""",
  search=['e.full_name', 'k.aspect'], order='e.full_name',
  cols=[('employee_name', 'Pegawai'), ('aspect', 'Aspek'), ('weight', 'Bobot (%)'), ('score', 'Skor')],
  fields=[F('employee_id', 'Pegawai', 'lookup', lookup='employees', req=True),
          F('aspect', 'Aspek', req=True), F('weight', 'Bobot (%)', 'number'),
          F('score', 'Skor (1-4)', 'number'), F('note', 'Catatan', 'textarea', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'hrd'], write_roles=['super_admin', 'hrd'])

# ============================ INVENTARIS ============================
R('items', label='Barang & Stok', module='inventaris', table='items', icon='box',
  sql="""SELECT i.id, i.sku, i.name, i.category_id, i.unit, i.min_stock, i.current_stock,
                i.unit_cost, i.location, i.is_active, c.name AS category_name,
                (i.current_stock * i.unit_cost) AS stock_value,
                CASE WHEN i.current_stock <= i.min_stock THEN 1 ELSE 0 END AS is_low
         FROM items i LEFT JOIN item_categories c ON c.id = i.category_id""",
  search=['i.name', 'i.sku', 'c.name'], order='i.name',
  cols=[('sku', 'SKU'), ('name', 'Nama Barang'), ('category_name', 'Kategori'),
        ('current_stock', 'Stok'), ('min_stock', 'Min'), ('unit', 'Satuan'), ('unit_cost', 'Harga Satuan')],
  fields=[F('sku', 'SKU', req=True), F('name', 'Nama Barang', req=True),
          F('category_id', 'Kategori', 'lookup', lookup='item_categories'),
          F('unit', 'Satuan'), F('min_stock', 'Stok Minimum', 'number'),
          F('unit_cost', 'Harga Satuan', MONEY), F('location', 'Lokasi'),
          F('is_active', 'Aktif', 'bool', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'inventaris'], write_roles=['super_admin', 'inventaris'])

R('stock_moves', label='Mutasi Stok', module='inventaris', table='stock_moves', icon='repeat',
  sql="""SELECT m.id, m.item_id, m.date, m.type, m.qty, m.unit_cost, m.ref, m.note,
                i.name AS item_name, i.unit
         FROM stock_moves m JOIN items i ON i.id = m.item_id""",
  search=['i.name', 'm.ref'], order='m.date DESC',
  cols=[('date', 'Tanggal'), ('item_name', 'Barang'), ('type', 'Jenis'), ('qty', 'Jumlah'),
        ('ref', 'Referensi'), ('note', 'Catatan')],
  fields=[F('item_id', 'Barang', 'lookup', lookup='items', req=True),
          F('date', 'Tanggal', DATE, req=True),
          F('type', 'Jenis', 'select', opts=['masuk', 'keluar', 'penyesuaian'], req=True),
          F('qty', 'Jumlah (keluar = negatif)', 'number', req=True),
          F('unit_cost', 'Harga Satuan', MONEY), F('ref', 'Referensi'), F('note', 'Catatan')],
  roles=['super_admin', 'kepala_sekolah', 'inventaris'], write_roles=['super_admin', 'inventaris'],
  after_write='recalc_stock')

R('assets', label='Aset Tetap', module='inventaris', table='assets', icon='home',
  sql="""SELECT id, asset_no, name, category, location, acquisition_date, acquisition_cost,
                useful_life_years, condition,
                (acquisition_cost / useful_life_years / 12) AS monthly_dep,
                (acquisition_cost - accumulated_dep) AS book_value
         FROM assets""",
  search=['name', 'asset_no', 'location'], order='asset_no',
  cols=[('asset_no', 'No. Aset'), ('name', 'Nama Aset'), ('category', 'Kategori'),
        ('acquisition_cost', 'Perolehan'), ('book_value', 'Nilai Buku'), ('condition', 'Kondisi')],
  fields=[F('asset_no', 'No. Aset', req=True), F('name', 'Nama Aset', req=True),
          F('category', 'Kategori', 'select',
            opts=['apparatus', 'elektronik', 'furnitur', 'kendaraan', 'gedung']),
          F('location', 'Lokasi'), F('acquisition_date', 'Tanggal Perolehan', DATE),
          F('acquisition_cost', 'Nilai Perolehan', MONEY),
          F('useful_life_years', 'Umur Ekonomis (tahun)', 'number'),
          F('condition', 'Kondisi', 'select', opts=['baik', 'rusak_ringan', 'rusak_berat', 'dihapus'])],
  roles=['super_admin', 'kepala_sekolah', 'inventaris', 'bendahara'],
  write_roles=['super_admin', 'inventaris'])

# ============================ CRM ============================
R('leads', label='Calon Murid (PPDB)', module='crm', table='leads', icon='funnel',
  sql="""SELECT l.id, l.reg_no, l.child_name, l.child_birth_date, l.parent_name, l.phone,
                l.source, l.stage, l.score, l.program_id, l.next_action, l.next_action_date,
                l.created_at, p.name AS program_name
         FROM leads l LEFT JOIN programs p ON p.id = l.program_id""",
  search=['l.child_name', 'l.parent_name', 'l.phone', 'l.reg_no'], order='l.created_at DESC',
  cols=[('reg_no', 'No. Daftar'), ('child_name', 'Nama Anak'), ('parent_name', 'Orang Tua'),
        ('program_name', 'Program'), ('source', 'Sumber'), ('stage', 'Tahap'), ('score', 'Skor')],
  fields=[F('child_name', 'Nama Anak', req=True), F('child_birth_date', 'Tanggal Lahir Anak', DATE),
          F('child_gender', 'Jenis Kelamin', 'select', opts=[('L', 'Laki-laki'), ('P', 'Perempuan')]),
          F('parent_name', 'Nama Orang Tua', req=True), F('phone', 'Telepon', req=True),
          F('whatsapp', 'WhatsApp', in_list=False), F('email', 'Email', in_list=False),
          F('address', 'Alamat', 'textarea', in_list=False),
          F('source', 'Sumber', 'select',
            opts=['instagram', 'wa', 'referral', 'walkin', 'google', 'brosur']),
          F('program_id', 'Program Diminati', 'lookup', lookup='programs'),
          F('stage', 'Tahap', 'select',
            opts=['baru', 'dihubungi', 'survei', 'trial', 'mendaftar', 'daftar_ulang',
                  'murid', 'batal', 'dingin']),
          F('score', 'Skor Prioritas', 'number'), F('next_action', 'Aksi Berikutnya'),
          F('next_action_date', 'Tanggal Aksi', DATE, in_list=False),
          F('lost_reason', 'Alasan Batal', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'crm', 'akademik', 'hrd'],
  write_roles=['super_admin', 'akademik', 'hrd', 'kepala_sekolah'])

R('campaigns', label='Kampanye Pemasaran', module='crm', table='campaigns', icon='megaphone',
  sql="""SELECT id, name, channel, date_start, date_end, budget, spend, leads_count,
                conversions, status FROM campaigns""",
  search=['name', 'channel'], order='date_start DESC',
  cols=[('name', 'Kampanye'), ('channel', 'Kanal'), ('budget', 'Anggaran'), ('spend', 'Terpakai'),
        ('leads_count', 'Leads'), ('conversions', 'Konversi')],
  fields=[F('name', 'Nama Kampanye', req=True), F('channel', 'Kanal'),
          F('date_start', 'Mulai', DATE), F('date_end', 'Selesai', DATE),
          F('budget', 'Anggaran', MONEY), F('spend', 'Realisasi Biaya', MONEY),
          F('leads_count', 'Jumlah Leads', 'number'), F('conversions', 'Konversi', 'number'),
          F('status', 'Status', 'select', opts=['rencana', 'berjalan', 'selesai'])],
  roles=['super_admin', 'kepala_sekolah', 'hrd'], write_roles=['super_admin', 'hrd'])

# ============================ CMS & KOMUNIKASI ============================
R('posts', label='Artikel Blog', module='cms', table='posts', icon='edit',
  sql="SELECT id, slug, title, category, status, views, published_at, created_at FROM posts",
  search=['title', 'slug', 'category'], order='created_at DESC',
  cols=[('title', 'Judul'), ('category', 'Kategori'), ('status', 'Status'),
        ('views', 'Dibaca'), ('published_at', 'Terbit')],
  fields=[F('title', 'Judul', req=True), F('slug', 'Slug URL', req=True),
          F('category', 'Kategori'), F('excerpt', 'Ringkasan', 'textarea', in_list=False),
          F('body', 'Isi Artikel', 'textarea', in_list=False), F('tags', 'Tag', in_list=False),
          F('status', 'Status', 'select', opts=['draf', 'review', 'terbit', 'arsip']),
          F('published_at', 'Tanggal Terbit', DATE)],
  roles=['super_admin', 'kepala_sekolah', 'hrd'], write_roles=['super_admin', 'hrd', 'kepala_sekolah'])

R('announcements', label='Pengumuman', module='cms', table='announcements', icon='bell',
  sql="SELECT id, title, body, audience, channel, publish_at, status FROM announcements",
  search=['title', 'body'], order='publish_at DESC',
  cols=[('title', 'Judul'), ('audience', 'Audiens'), ('channel', 'Kanal'),
        ('publish_at', 'Terbit'), ('status', 'Status')],
  fields=[F('title', 'Judul', req=True), F('body', 'Isi Pengumuman', 'textarea', req=True),
          F('audience', 'Audiens', 'select', opts=['semua', 'orang_tua', 'pegawai', 'kelas']),
          F('channel', 'Kanal', 'select', opts=['portal', 'wa', 'email']),
          F('publish_at', 'Tanggal Terbit', DATE),
          F('status', 'Status', 'select', opts=['draf', 'terbit', 'arsip'])],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'hrd'],
  write_roles=['super_admin', 'kepala_sekolah', 'akademik', 'hrd'])

R('events', label='Agenda & Kegiatan', module='cms', table='events', icon='calendar',
  sql="""SELECT e.id, e.title, e.type, e.date_start, e.date_end, e.location, e.cost_per_student,
                e.status, c.name AS class_name
         FROM events e LEFT JOIN classes c ON c.id = e.class_id""",
  search=['e.title', 'e.location'], order='e.date_start DESC',
  cols=[('date_start', 'Tanggal'), ('title', 'Kegiatan'), ('type', 'Jenis'),
        ('location', 'Lokasi'), ('cost_per_student', 'Biaya/Anak'), ('status', 'Status')],
  fields=[F('title', 'Nama Kegiatan', req=True),
          F('type', 'Jenis', 'select',
            opts=['fieldtrip', 'ekskul', 'asesmen', 'libur', 'rapat', 'ppdb']),
          F('date_start', 'Tanggal Mulai', DATE, req=True), F('date_end', 'Tanggal Selesai', DATE),
          F('location', 'Lokasi'), F('cost_per_student', 'Biaya per Anak', MONEY),
          F('description', 'Deskripsi', 'textarea', in_list=False),
          F('status', 'Status', 'select', opts=['rencana', 'berjalan', 'selesai', 'batal'])],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'hrd'],
  write_roles=['super_admin', 'akademik', 'hrd'])

R('pages', label='Halaman Website', module='cms', table='pages', icon='layout',
  sql="SELECT id, slug, title, status, updated_at FROM pages",
  search=['title', 'slug'], order='title',
  cols=[('title', 'Judul'), ('slug', 'Slug'), ('status', 'Status'), ('updated_at', 'Diperbarui')],
  fields=[F('slug', 'Slug', req=True), F('title', 'Judul', req=True),
          F('body', 'Isi', 'textarea', in_list=False),
          F('status', 'Status', 'select', opts=['draf', 'terbit', 'arsip'])],
  roles=['super_admin', 'kepala_sekolah'], write_roles=['super_admin', 'kepala_sekolah'])


# ============================ PERPUSTAKAAN ============================
R('books', label='Buku', module='perpustakaan', table='books', icon='book',
  sql="""SELECT id, code, title, author, category, isbn, year, copies, available, shelf
         FROM books""",
  search=['title', 'author', 'code', 'category'], order='title',
  cols=[('code', 'Kode'), ('title', 'Judul'), ('author', 'Pengarang'),
        ('category', 'Kategori'), ('available', 'Tersedia'), ('copies', 'Eksemplar')],
  fields=[F('code', 'Kode Buku', req=True), F('title', 'Judul', req=True),
          F('author', 'Pengarang'), F('category', 'Kategori', 'select',
            opts=['Montessori', 'Agama', 'Tahfidz', 'Bahasa', 'Numerasi', 'Kognitif',
                  'Karakter', 'Parenting', 'Sains', 'Kesenian', 'Panduan', 'Umum']),
          F('isbn', 'ISBN', in_list=False), F('year', 'Tahun', 'number', in_list=False),
          F('copies', 'Jumlah Eksemplar', 'number', req=True),
          F('shelf', 'Rak', in_list=False), F('note', 'Catatan', 'textarea', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'bendahara'],
  write_roles=['super_admin', 'akademik', 'ustadzah', 'kepala_sekolah'])

R('book_loans', label='Peminjaman Buku', module='perpustakaan', table='book_loans', icon='repeat',
  sql="""SELECT * FROM v_book_loans""",
  search=['student_name', 'title', 'nis', 'book_code'], order='loan_date DESC',
  cols=[('loan_date', 'Tanggal Pinjam'), ('student_name', 'Peminjam'), ('title', 'Judul'),
        ('due_date', 'Jatuh Tempo'), ('return_date', 'Dikembalikan'),
        ('status', 'Status'), ('overdue', 'Terlambat')],
  fields=[F('book_id', 'Buku', 'lookup', lookup='books', req=True),
          F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('loan_date', 'Tanggal Pinjam', DATE, req=True),
          F('due_date', 'Jatuh Tempo', DATE, req=True),
          F('return_date', 'Tanggal Kembali', DATE, in_list=False),
          F('status', 'Status', 'select', opts=['dipinjam', 'kembali', 'hilang']),
          F('fine', 'Denda', MONEY, in_list=False),
          F('note', 'Catatan', 'textarea', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah'],
  write_roles=['super_admin', 'akademik', 'ustadzah', 'kepala_sekolah'])

# ============================ KANTIN ============================
R('canteen_products', label='Produk Kantin', module='kantin', table='canteen_products', icon='box',
  sql="""SELECT id, code, name, category, price, stock, is_active FROM canteen_products""",
  search=['name', 'code', 'category'], order='name',
  cols=[('code', 'Kode'), ('name', 'Produk'), ('category', 'Kategori'),
        ('price', 'Harga'), ('stock', 'Stok'), ('is_active', 'Aktif')],
  fields=[F('code', 'Kode', req=True), F('name', 'Nama Produk', req=True),
          F('category', 'Kategori', 'select', opts=['Makanan', 'Minuman', 'Snack', 'Alat Tulis', 'Lainnya']),
          F('price', 'Harga', MONEY, req=True), F('stock', 'Stok', 'number'),
          F('is_active', 'Aktif Dijual', 'bool')],
  roles=['super_admin', 'kepala_sekolah', 'bendahara', 'inventaris'],
  write_roles=['super_admin', 'bendahara', 'inventaris'])

R('canteen_sales', label='Penjualan Kantin', module='kantin', table='canteen_sales', icon='wallet',
  sql="""SELECT * FROM v_canteen_sales""",
  search=['sale_no', 'product_name', 'student_name', 'nis'], order='date DESC, id DESC',
  cols=[('date', 'Tanggal'), ('sale_no', 'No. Jual'), ('product_name', 'Produk'),
        ('student_name', 'Pembeli'), ('qty', 'Qty'), ('total', 'Total'), ('method', 'Bayar')],
  fields=[F('date', 'Tanggal', DATE, req=True),
          F('product_id', 'Produk', 'lookup', lookup='canteen_products', req=True),
          F('student_id', 'Murid (opsional)', 'lookup', lookup='students'),
          F('qty', 'Jumlah', 'number', req=True),
          F('unit_price', 'Harga Satuan', MONEY, in_list=False),
          F('method', 'Cara Bayar', 'select', opts=['tunai', 'saldo']),
          F('note', 'Catatan', 'textarea', in_list=False)],
  roles=['super_admin', 'kepala_sekolah', 'bendahara', 'inventaris'],
  write_roles=['super_admin', 'bendahara', 'inventaris'])

R('wallet_txns', label='Saldo Murid', module='kantin', table='wallet_txns', icon='banknote',
  sql="""SELECT w.id, w.date, w.kind, w.amount, w.note, s.nis, s.full_name AS student_name
         FROM wallet_txns w JOIN students s ON s.id = w.student_id""",
  search=['s.full_name', 's.nis', 'w.note'], order='w.date DESC, w.id DESC',
  cols=[('date', 'Tanggal'), ('student_name', 'Murid'), ('kind', 'Jenis'),
        ('amount', 'Nominal'), ('note', 'Keterangan')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students', req=True),
          F('date', 'Tanggal', DATE, req=True),
          F('kind', 'Jenis', 'select', opts=['topup', 'belanja', 'koreksi'], req=True),
          F('amount', 'Nominal', MONEY, req=True), F('note', 'Keterangan')],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'],
  write_roles=['super_admin', 'bendahara'])

# ============================ PEMBAYARAN DARING ============================
R('payment_requests', label='Konfirmasi Bayar Online', module='keuangan', table='payment_requests',
  icon='banknote',
  sql="""SELECT * FROM v_payment_request""",
  search=['invoice_no', 'student_name', 'sender_name', 'phone'], order='created_at DESC',
  cols=[('created_at', 'Waktu'), ('invoice_no', 'Tagihan'), ('student_name', 'Murid'),
        ('amount', 'Nominal'), ('method', 'Metode'), ('status', 'Status')],
  fields=[F('invoice_id', 'Tagihan', 'lookup', lookup='invoices'),
          F('amount', 'Nominal', MONEY, req=True),
          F('method', 'Metode', 'select', opts=['transfer', 'va', 'qris']),
          F('sender_name', 'Nama Pengirim', in_list=False), F('phone', 'Telepon', in_list=False),
          F('note', 'Catatan', 'textarea', in_list=False),
          F('status', 'Status', 'select', opts=['menunggu', 'diverifikasi', 'ditolak'])],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'],
  write_roles=['super_admin', 'bendahara'])

# ============================ NOTIFIKASI WHATSAPP ============================
R('wa_outbox', label='Outbox WhatsApp', module='cms', table='wa_outbox', icon='bell',
  sql="""SELECT w.id, w.created_at, w.kind, w.phone, w.status, w.sent_at, w.body,
                s.full_name AS student_name
         FROM wa_outbox w LEFT JOIN students s ON s.id = w.student_id""",
  search=['w.phone', 'w.kind', 's.full_name'], order='w.created_at DESC',
  cols=[('created_at', 'Waktu'), ('kind', 'Jenis'), ('student_name', 'Murid'),
        ('phone', 'Nomor'), ('status', 'Status')],
  fields=[F('student_id', 'Murid', 'lookup', lookup='students'),
          F('phone', 'Nomor WhatsApp', req=True),
          F('kind', 'Jenis', 'select', opts=['kuitansi', 'tagihan', 'pengumuman', 'hafalan', 'absen']),
          F('body', 'Isi Pesan', 'textarea'),
          F('status', 'Status', 'select', opts=['siap', 'terkirim', 'gagal'])],
  roles=['super_admin', 'kepala_sekolah', 'bendahara', 'akademik', 'hrd'],
  write_roles=['super_admin', 'kepala_sekolah', 'bendahara', 'akademik', 'hrd'])


# ============================ DOKUMEN & KURIKULUM ============================
R('documents', label='Perpustakaan Dokumen', module='dokumen', table='documents', icon='file',
  sql="""SELECT d.id, d.code, d.title, d.category, d.audience, d.owner_role, d.version,
                d.status, d.review_on, d.file_kind, d.file_path, d.summary,
                (SELECT COUNT(*) FROM document_reads r WHERE r.document_id = d.id) AS dibaca
         FROM documents d""",
  search=['d.code', 'd.title', 'd.category', 'd.summary'], order='d.code',
  cols=[('code', 'Kode'), ('title', 'Judul Dokumen'), ('category', 'Kategori'),
        ('version', 'Versi'), ('status', 'Status'), ('review_on', 'Tinjau Ulang'),
        ('dibaca', 'Sudah Dibaca'), ('audience', 'Untuk Peran')],
  fields=[F('code', 'Kode', req=True), F('title', 'Judul Dokumen', req=True),
          F('category', 'Kategori', 'select', opts=['Kurikulum', 'Pendirian', 'Pemasaran',
                                                    'Legal', 'Komersial', 'Operasional']),
          F('audience', 'Audiens (peran, pisah koma)'),
          F('owner_role', 'Penanggung Jawab', 'select',
            opts=['kepala_sekolah', 'akademik', 'bendahara', 'hrd', 'inventaris']),
          F('version', 'Versi'), F('status', 'Status', 'select', opts=['draf', 'berlaku', 'arsip']),
          F('review_on', 'Tinjau Ulang', DATE), F('file_kind', 'Jenis Berkas'),
          F('file_path', 'Lokasi Berkas (dokumen/...)', 'textarea'),
          F('summary', 'Ringkasan', 'textarea')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'bendahara', 'hrd', 'inventaris'],
  write_roles=['super_admin', 'kepala_sekolah', 'akademik'])

R('document_reads', label='Catatan Dokumen Dibaca', module='dokumen', table='document_reads',
  icon='check', sql="""SELECT r.id, r.document_id, d.code AS doc_code, d.title AS doc_title,
                              u.full_name AS user_name, u.role AS user_role, r.read_at, r.note
                       FROM document_reads r
                       JOIN documents d ON d.id = r.document_id
                       JOIN users u ON u.id = r.user_id""",
  search=['d.title', 'd.code', 'u.full_name'], order='r.read_at DESC',
  cols=[('doc_code', 'Kode'), ('doc_title', 'Dokumen'), ('user_name', 'Pembaca'),
        ('user_role', 'Peran'), ('read_at', 'Dibaca Pada'), ('note', 'Catatan')],
  fields=[F('document_id', 'Dokumen', 'lookup', lookup='documents', req=True),
          F('user_id', 'Pengguna', 'lookup', lookup='users', req=True),
          F('read_at', 'Dibaca Pada', DATE, req=True), F('note', 'Catatan', 'textarea')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'bendahara', 'hrd', 'inventaris'],
  write_roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'bendahara', 'hrd', 'inventaris'])


R('document_sections', label='Rincian Isi Dokumen', module='dokumen', table='document_sections',
  icon='list', sql="""SELECT s.id, s.document_id, d.code AS doc_code, d.title AS doc_title,
                             s.seq, s.title, s.detail, s.ref
                      FROM document_sections s JOIN documents d ON d.id = s.document_id""",
  search=['d.code', 'd.title', 's.title', 's.detail'], order='d.code, s.seq',
  cols=[('doc_code', 'Kode'), ('doc_title', 'Dokumen'), ('seq', 'No'),
        ('title', 'Bab / Lembar / Sesi'), ('detail', 'Isi Ringkas'), ('ref', 'Rujukan')],
  fields=[F('document_id', 'Dokumen', 'lookup', lookup='documents', req=True),
          F('seq', 'Urutan', 'number', req=True), F('title', 'Judul Bagian', req=True),
          F('detail', 'Isi Ringkas', 'textarea'), F('ref', 'Rujukan')],
  roles=['super_admin', 'kepala_sekolah', 'akademik', 'ustadzah', 'bendahara', 'hrd', 'inventaris'],
  write_roles=['super_admin', 'kepala_sekolah', 'akademik'])


R('biaya_referensi', label='Acuan Biaya (P3)', module='dokumen', table='biaya_referensi',
  icon='dollar', sql="""SELECT b.code, b.program_name, b.monthly_fee, b.entry_fee, b.reg_fee,
                              b.sumber, b.diperiksa,
                              (SELECT p.monthly_fee FROM programs p WHERE p.code = b.code) AS fee_sekarang
                         FROM biaya_referensi b""",
  search=['b.code', 'b.program_name'], order='b.code',
  cols=[('code', 'Kode'), ('program_name', 'Program'), ('monthly_fee', 'SPP Acuan'),
        ('fee_sekarang', 'SPP di SIMS'), ('entry_fee', 'Uang Pangkal'), ('reg_fee', 'Formulir'),
        ('diperiksa', 'Diperiksa')],
  fields=[F('code', 'Kode Program', req=True), F('program_name', 'Nama Program', req=True),
          F('monthly_fee', 'SPP Acuan', MONEY), F('entry_fee', 'Uang Pangkal', MONEY),
          F('reg_fee', 'Biaya Formulir', MONEY), F('sumber', 'Berkas Sumber'),
          F('diperiksa', 'Tanggal Diperiksa')],
  roles=['super_admin', 'kepala_sekolah', 'bendahara'], write_roles=['super_admin'])

# ---------------------------------------------------------------- modules
MODULES = [
    {'key': 'dashboard', 'label': 'Dashboard', 'icon': 'grid'},
    {'key': 'master', 'label': 'Master Data', 'icon': 'database',
     'res': ['students', 'guardians', 'employees', 'classes', 'programs', 'users']},
    {'key': 'akademik', 'label': 'Akademik', 'icon': 'book-open',
     'res': ['attendance', 'assessments', 'tahfidz', 'lesson_plans', 'report_cards']},
    {'key': 'keuangan', 'label': 'Keuangan & Akuntansi', 'icon': 'dollar',
     'res': ['invoices', 'payments', 'payment_requests', 'expenses', 'accounts', 'budgets',
             'vendors']},
    {'key': 'hrd', 'label': 'HRD & Payroll', 'icon': 'users',
     'res': ['employees', 'payrolls', 'leave_requests', 'employee_attendance', 'employee_kpi']},
    {'key': 'inventaris', 'label': 'Inventaris & Aset', 'icon': 'box',
     'res': ['items', 'stock_moves', 'assets']},
    {'key': 'crm', 'label': 'CRM & PPDB', 'icon': 'funnel',
     'res': ['leads', 'campaigns']},
    {'key': 'cms', 'label': 'CMS & Komunikasi', 'icon': 'edit',
     'res': ['posts', 'pages', 'announcements', 'events', 'wa_outbox']},
    {'key': 'perpustakaan', 'label': 'Perpustakaan', 'icon': 'book',
     'res': ['books', 'book_loans']},
    {'key': 'kantin', 'label': 'Kantin & Saldo', 'icon': 'wallet',
     'res': ['canteen_products', 'canteen_sales', 'wallet_txns']},
    {'key': 'dokumen', 'label': 'Dokumen & Kurikulum', 'icon': 'file',
     'res': ['documents', 'document_sections', 'document_reads', 'biaya_referensi']},
]

ROLE_LABEL = {
    'super_admin': 'Administrator Sistem', 'kepala_sekolah': 'Kepala Sekolah',
    'bendahara': 'Bendahara', 'akademik': 'Admin Akademik', 'ustadzah': 'Ustadzah',
    'hrd': 'HRD & Umum', 'inventaris': 'Petugas Inventaris', 'orang_tua': 'Orang Tua',
}

ROLE_MODULES = {
    'super_admin': ['dashboard', 'master', 'akademik', 'keuangan', 'hrd', 'inventaris',
                    'crm', 'cms', 'perpustakaan', 'kantin', 'dokumen'],
    'kepala_sekolah': ['dashboard', 'master', 'akademik', 'keuangan', 'hrd', 'inventaris',
                       'crm', 'cms', 'perpustakaan', 'kantin', 'dokumen'],
    'bendahara': ['dashboard', 'keuangan', 'inventaris', 'master', 'kantin', 'dokumen'],
    'akademik': ['dashboard', 'master', 'akademik', 'crm', 'cms', 'perpustakaan', 'dokumen'],
    'ustadzah': ['dashboard', 'akademik', 'master', 'perpustakaan', 'dokumen'],
    'hrd': ['dashboard', 'master', 'hrd', 'crm', 'cms', 'inventaris', 'perpustakaan', 'dokumen'],
    'inventaris': ['dashboard', 'inventaris', 'kantin', 'dokumen'],
    'orang_tua': ['portal'],
}

for r in RES.values():
    if 'crm' in r.get('roles', []) and 'crm' not in [m['key'] for m in MODULES]:
        r['roles'].remove('crm')
