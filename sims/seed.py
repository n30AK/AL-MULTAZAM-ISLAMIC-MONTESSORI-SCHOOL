#!/usr/bin/env python3
"""Membangun dan mengisi basis data SIMS Al-Multazam dengan data contoh realistis."""
import sqlite3, random, hashlib, os, json, datetime as dt

DB = os.environ.get('SIMS_DB') or os.path.join(os.path.dirname(__file__), 'sims.db')
SCHEMA = os.path.join(os.path.dirname(__file__), 'schema.sql')
random.seed(2027)

# ---------------------------------------------------------------- utils
def hash_pw(pw, salt=None):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac('sha256', pw.encode(), salt.encode(), 120000).hex()
    return h, salt

def d(s):
    return dt.date.fromisoformat(s)

def school_days(start, end):
    out, cur = [], d(start)
    while cur <= d(end):
        if cur.weekday() < 5:
            out.append(cur.isoformat())
        cur += dt.timedelta(days=1)
    return out

def rp_round(x, unit=1000):
    return int(round(x / unit) * unit)

# ---------------------------------------------------------------- build
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.executescript(open(SCHEMA).read())
cur = con.cursor()

def insert(table, row):
    cols = ', '.join(row)
    ph = ', '.join('?' * len(row))
    cur.execute(f'INSERT INTO {table} ({cols}) VALUES ({ph})', list(row.values()))
    return cur.lastrowid

def many(table, rows):
    for r in rows:
        insert(table, r)

# ---------- settings ----------
many('settings', [
    {'key': 'school_name', 'value': 'TK Al-Multazam Islamic Montessori School'},
    {'key': 'school_short', 'value': 'Al-Multazam Montessori'},
    {'key': 'foundation', 'value': 'Yayasan Pendidikan Islam Al-Multazam Mojokerto'},
    {'key': 'tagline', 'value': 'Where Sholih & Sholihah Begin'},
    {'key': 'address', 'value': 'Jl. Raya Kepuhanyar No. 24, Mojoanyar, Kabupaten Mojokerto, Jawa Timur 61364'},
    {'key': 'phone', 'value': '+62 856-7300-519'},
    {'key': 'email', 'value': 'almultazammojokerto@gmail.com'},
    {'key': 'npsn', 'value': '(menunggu penerbitan)'},
    {'key': 'currency', 'value': 'IDR'},
    {'key': 'fiscal_year_start', 'value': '07'},
    {'key': 'attendance_cutoff', 'value': '07:45'},
    {'key': 'data_reference_date', 'value': ''},
    {'key': 'bank_name', 'value': 'Bank Syariah Indonesia (BSI)'},
    {'key': 'bank_account', 'value': '7211 8899 30'},
    {'key': 'bank_holder', 'value': 'Yayasan Pendidikan Islam Al-Multazam'},
    {'key': 'payment_note', 'value': 'Cantumkan nama murid dan periode SPP pada berita transfer.'},
    {'key': 'qris_note', 'value': 'Pindai QRIS di kantor sekolah atau minta kode kepada bendahara.'},
    {'key': 'app_secret', 'value': os.urandom(24).hex()},
    {'key': 'late_fine_per_day', 'value': '1000'},
    # --- integrasi (isi kunci lewat Pengaturan atau variabel lingkungan)
    {'key': 'wa_driver', 'value': 'manual'},
    {'key': 'wa_token', 'value': ''},
    {'key': 'wa_sender', 'value': ''},
    {'key': 'wa_endpoint', 'value': ''},
    {'key': 'pg_driver', 'value': 'manual'},
    {'key': 'pg_mode', 'value': 'sandbox'},
    {'key': 'pg_server_key', 'value': ''},
    {'key': 'pg_client_key', 'value': ''},
    {'key': 'pg_qris_enabled', 'value': '1'},
    # --- penjadwal dan pencadangan
    {'key': 'scheduler_enabled', 'value': '1'},
    {'key': 'job_interval_minutes', 'value': '5'},
    {'key': 'backup_retention', 'value': '14'},
    {'key': 'reminder_days_before', 'value': '3'},
    {'key': 'reminder_after_due', 'value': '1'},
    {'key': 'dokumen_review_days', 'value': '30'},
    # --- CMS pengaturan website sekolah & kiosk
    {'key': 'web_hero_judul', 'value': 'TK Islam Montessori pertama di Mojokerto'},
    {'key': 'web_hero_sub', 'value': "Kurikulum Qur'an & Sunnah dengan metode Montessori, "
                                     "naungan Pondok Pesantren Al-Multazam sejak 1994."},
    {'key': 'web_cta_teks', 'value': 'Daftar PPDB 2027/2028'},
    {'key': 'web_ppdb_status', 'value': 'dibuka'},
    {'key': 'web_ppdb_info', 'value': 'Gelombang 1: 1 Nov - 31 Des 2026 · Gelombang 2: 1 Feb - 30 Apr 2027'},
    {'key': 'web_jam', 'value': 'Senin-Jumat 07.30-15.00 WIB'},
    {'key': 'web_wa', 'value': '628567300519'},
    {'key': 'web_instagram', 'value': 'https://instagram.com/almultazam.mojokerto'},
    {'key': 'web_facebook', 'value': ''},
    {'key': 'web_youtube', 'value': ''},
    {'key': 'web_kepsek_nama', 'value': 'Ustadzah Siti Nurhalizah'},
    {'key': 'web_kepsek_sambutan', 'value': "Bismillah. Al-Multazam Montessori tumbuh dari satu "
                                            "keyakinan sederhana: anak sholih lahir dari lingkungan "
                                            "yang sholih. Kami menemani setiap anak dengan adab, "
                                            "bahasa cinta, dan kemandirian Montessori."},
    {'key': 'web_running_text', 'value': 'PPDB 2027/2028 dibuka · Fieldtrip Trowulan 18 Agustus 2027 '
                                         '· Parenting Day setiap Sabtu pekan ke-2'},
    {'key': 'web_kiosk_judul', 'value': 'Papan Informasi Digital Al-Multazam'},
    {'key': 'web_kiosk_detik', 'value': '12'},
    {'key': 'web_kiosk_aktif', 'value': '1'},
])

# ---------- academic ----------
ay_id = insert('academic_years', {'name': '2027/2028', 'start_date': '2027-07-01',
                                  'end_date': '2028-06-30', 'is_active': 1, 'status': 'aktif'})
ay2 = insert('academic_years', {'name': '2026/2027', 'start_date': '2026-07-01',
                                'end_date': '2027-06-30', 'is_active': 0, 'status': 'tutup'})
t1 = insert('terms', {'academic_year_id': ay_id, 'name': 'Semester 1',
                      'start_date': '2027-07-01', 'end_date': '2027-12-31', 'is_active': 1})
t2 = insert('terms', {'academic_year_id': ay_id, 'name': 'Semester 2',
                      'start_date': '2028-01-03', 'end_date': '2028-06-30', 'is_active': 0})

prog = {}
for code, name, amin, amax, fee, entry, reg, cap in [
        ('KINDY', 'Kindergarten', 3, 6, 700000, 1500000, 300000, 90),
        ('TOD',   'Toddler Class', 1, 3, 500000, 1000000, 300000, 40),
        ('TPQ',   'TPQ Class', 3, 13, 300000, 400000, 150000, 160)]:
    prog[code] = insert('programs', {'code': code, 'name': name, 'age_min': amin, 'age_max': amax,
                                     'monthly_fee': fee, 'entry_fee': entry, 'reg_fee': reg,
                                     'capacity': cap, 'is_active': 1})

# ---------- employees ----------
EMP = [
    ('Ustadzah Siti Nurhalizah, S.Pd.', 'Ustadzah Liza', 'P', 'Kepala Sekolah', 'Manajemen', 3000000, 900000, 400000, 400000, '2015-07-01', 'S1 PAUD'),
    ('Ustadzah Nur Aini Rahmawati, S.Pd.', 'Ustadzah Aini', 'P', 'Ustadzah Kelas', 'Akademik', 2000000, 350000, 350000, 350000, '2019-07-01', 'S1 PAUD'),
    ('Ustadzah Dewi Masitoh', 'Ustadzah Dewi', 'P', 'Ustadzah Kelas', 'Akademik', 2000000, 350000, 350000, 350000, '2020-07-01', 'D2 PAUD'),
    ('Ustadzah Rizky Amalia Putri', 'Ustadzah Rizky', 'P', 'Ustadzah Kelas', 'Akademik', 2000000, 350000, 350000, 350000, '2021-07-01', 'S1 Psikologi'),
    ('Ustadzah Fatimah Zahra', 'Ustadzah Fatimah', 'P', 'Ustadzah Toddler', 'Akademik', 1900000, 300000, 350000, 350000, '2022-01-01', 'SMA + sertifikat'),
    ('Ustadzah Aisyah Nur Fadhilah', 'Ustadzah Aisyah', 'P', 'Ustadzah Pendamping', 'Akademik', 1500000, 200000, 300000, 300000, '2023-07-01', 'SMA'),
    ('Ustadzah Hanifah Wulandari', 'Ustadzah Hanifah', 'P', 'Ustadzah Pendamping', 'Akademik', 1500000, 200000, 300000, 300000, '2023-07-01', 'SMA'),
    ('Ustadz Muhammad Fauzan', 'Ustadz Fauzan', 'L', 'Ustadz TPQ', 'Akademik', 1700000, 250000, 350000, 350000, '2021-07-01', 'S1 Agama'),
    ('Ustadzah Lailatul Munawaroh', 'Ustadzah Laila', 'P', 'Ustadz TPQ', 'Akademik', 1600000, 250000, 300000, 300000, '2022-07-01', 'S1 Agama'),
    ('Ibu Endang Sri Wahyuni', 'Bu Endang', 'P', 'Bendahara', 'Keuangan', 2200000, 400000, 350000, 350000, '2018-07-01', 'D3 Akuntansi'),
    ('Bapak Hendra Kusuma', 'Pak Hendra', 'L', 'Admin & AE PPDB', 'Umum', 1800000, 250000, 350000, 350000, '2020-01-01', 'S1 Manajemen'),
    ('Bapak Yusuf Ramadhan', 'Pak Yusuf', 'L', 'Operator Dapodik & IT', 'Umum', 900000, 150000, 250000, 250000, '2023-01-01', 'SMK TKJ'),
    ('Bapak Suparman', 'Pak Parman', 'L', 'Petugas Kebersihan & Keamanan', 'Umum', 1300000, 100000, 250000, 250000, '2019-07-01', 'SMP'),
    ('Ibu Sriyatun', 'Bu Sri', 'P', 'Juru Masak', 'Umum', 1400000, 100000, 250000, 250000, '2021-07-01', 'SMP'),
]
emp_ids = []
for i, (name, nick, g, pos, dept, basic, ar, at, am, join, edu) in enumerate(EMP, 1):
    eid = insert('employees', {
        'nip': f'AM-{join[:4]}-{i:03d}', 'full_name': name, 'nickname': nick, 'gender': g,
        'birth_place': random.choice(['Mojokerto', 'Jombang', 'Sidoarjo', 'Gresik']),
        'birth_date': f'{random.randint(1985, 2000)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
        'religion': 'Islam', 'address': 'Mojokerto, Jawa Timur',
        'phone': f'0812{random.randint(10000000,99999999)}',
        'email': f'staff{i}@almultazam.sch.id',
        'position': pos, 'department': dept, 'employment_type': 'tetap' if i <= 11 else 'kontrak',
        'join_date': join, 'education': edu,
        'basic_salary': basic, 'allowance_role': ar, 'allowance_transport': at, 'allowance_meal': am,
        'bpjs_kes_no': f'000{random.randint(1000000,9999999)}',
        'bank_name': random.choice(['BSI', 'Mandiri', 'BRI']),
        'bank_account': f'{random.randint(1000000000,9999999999)}',
        'status': 'aktif'})
    emp_ids.append(eid)

for eid in emp_ids[:9]:
    for sk in random.sample(['Practical Life', 'Sensorial', 'Language', 'Mathematics', 'Culture',
                             'Tahsin Tilawati', 'Tahfidz', 'Manajemen Kelas'], 3):
        insert('teacher_skills', {'employee_id': eid, 'skill': sk,
                                  'level': random.choice(['dasar', 'terampil', 'mahir']),
                                  'certified': random.choice([0, 1]), 'cert_year': random.choice([2023, 2024, 2025])})

# ---------- classes ----------
CLS = [
    ('KINDY', 'Kinder A1', 'TK A', 15, emp_ids[1], 'Ruang 1'),
    ('KINDY', 'Kinder A2', 'TK A', 15, emp_ids[2], 'Ruang 2'),
    ('KINDY', 'Kinder B1', 'TK B', 15, emp_ids[3], 'Ruang 3'),
    ('TOD', 'Toddler T1', 'Toddler', 10, emp_ids[4], 'Ruang Toddler'),
    ('TOD', 'Toddler T2', 'Toddler', 10, emp_ids[5], 'Ruang Toddler 2'),
    ('TPQ', 'TPQ Pagi', 'TPQ', 20, emp_ids[7], 'Aula'),
    ('TPQ', 'TPQ Sore', 'TPQ', 20, emp_ids[8], 'Aula'),
]
cls_ids = {}
for code, name, level, cap, hr, room in CLS:
    cid = insert('classes', {'program_id': prog[code], 'academic_year_id': ay_id, 'name': name,
                             'level': level, 'capacity': cap, 'homeroom_employee_id': hr,
                             'room': room, 'is_active': 1})
    cls_ids[name] = cid

# ---------- students ----------
FIRST_L = ['Muhammad', 'Ahmad', 'Abdullah', 'Yusuf', 'Ibrahim', 'Ali', 'Umar', 'Hamzah', 'Zaid', 'Bilal',
           'Hasan', 'Husain', 'Rafi', 'Adnan', 'Faris', 'Naufal', 'Rizqy', 'Azka', 'Ghani', 'Syafiq']
FIRST_P = ['Aisyah', 'Khadijah', 'Fatimah', 'Zahra', 'Maryam', 'Hafshah', 'Sumayyah', 'Nadia', 'Salma',
           'Alya', 'Hana', 'Naila', 'Safira', 'Kirana', 'Latifah', 'Maitsa', 'Zulfa', 'Adiba', 'Raihana', 'Syifa']
LAST = ['Al-Farizi', 'Pratama', 'Ramadhan', 'Hidayat', 'Nugroho', 'Saputra', 'Wijaya', 'Maulana',
        'Firdaus', 'Hakim', 'Syahputra', 'Anwar', 'Rahman', 'Zulkarnain', 'Iskandar']
OCC = ['Guru', 'Wiraswasta', 'Karyawan Swasta', 'PNS', 'Bidan', 'Perawat', 'Petani', 'Pedagang',
       'TNI/Polri', 'Karyawan Pabrik', 'Honorer', 'Ibu Rumah Tangga']

CLASS_DIST = [('Kinder A1', 14), ('Kinder A2', 14), ('Kinder B1', 12),
              ('Toddler T1', 10), ('Toddler T2', 10), ('TPQ Pagi', 18), ('TPQ Sore', 18)]
PROG_OF = {'Kinder': 'KINDY', 'Toddler': 'TOD', 'TPQ': 'TPQ'}

students = []
nis = 24001
for cname, count in CLASS_DIST:
    for _ in range(count):
        g = random.choice(['L', 'P'])
        first = random.choice(FIRST_L if g == 'L' else FIRST_P)
        last = random.choice(LAST)
        full = f'{first} {last}'
        prog_code = PROG_OF[cname.split()[0]]
        if prog_code == 'KINDY':
            age = random.randint(3, 6)
        elif prog_code == 'TOD':
            age = random.randint(1, 3)
        else:
            age = random.randint(4, 11)
        byear = 2027 - age
        sid = insert('students', {
            'nis': f'AM{nis}', 'nisn': f'00{random.randint(10000000,99999999)}',
            'full_name': full, 'nickname': first, 'gender': g,
            'birth_place': 'Mojokerto',
            'birth_date': f'{byear}-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
            'religion': 'Islam', 'blood_type': random.choice(['A', 'B', 'O', 'AB', '-']),
            'allergies': random.choice(['-', '-', '-', 'Kacang', 'Seafood', 'Debu']),
            'address': f'Desa {random.choice(["Kepuhanyar","Kwaron","Sumberwuluh","Kauman","Mojogeneng"])}, '
                       f'{random.choice(["Mojoanyar","Sooko","Puri","Kota Mojokerto"])}',
            'program_id': prog[prog_code], 'class_id': cls_ids[cname],
            'entry_year_id': ay_id, 'entry_date': '2027-07-01',
            'status': 'aktif',
            'sibling_count': random.choice([0, 0, 0, 1, 1, 2]),
            'scholarship_pct': random.choices([0, 0, 0, 0, 0, 10, 15, 25, 50], k=1)[0],
            'notes': ''})
        nis += 1
        students.append({'id': sid, 'class': cname, 'prog': prog_code, 'gender': g, 'name': full})

        father = f'Bapak {random.choice(FIRST_L)} {last}'
        mother = f'Ibu {random.choice(FIRST_P)} {random.choice(LAST)}'
        phone = f'08{random.choice([11,12,13,21,22,56,57])}{random.randint(1000000,9999999)}'
        insert('guardians', {'student_id': sid, 'relation': 'Ayah', 'full_name': father,
                             'occupation': random.choice(OCC), 'phone': phone, 'whatsapp': phone,
                             'email': f'wali{sid}@gmail.com', 'address': 'Mojokerto',
                             'is_primary': 1, 'is_billing': 1})
        insert('guardians', {'student_id': sid, 'relation': 'Ibu', 'full_name': mother,
                             'occupation': random.choice(OCC),
                             'phone': f'08{random.choice([11,12,13,21,22])}{random.randint(1000000,9999999)}',
                             'address': 'Mojokerto', 'is_primary': 0, 'is_billing': 0})

# ---------- academic content ----------
for code, name, area, kind in [
        ('NABP', 'Nilai Agama & Budi Pekerti', '8 Stars', 'keislaman'),
        ('JD', 'Jati Diri', '8 Stars', 'karakter'),
        ('DLM', 'Dasar Literasi & Matematika', '8 Stars', 'akademik')]:
    insert('subjects', {'code': code, 'name': name, 'area': area, 'kind': kind})

TP = [('NABP.1', 'Mengenal Allah melalui Asmaul Husna', 'NABP'), ('NABP.2', 'Membiasakan adab harian', 'NABP'),
      ('NABP.3', 'Mempraktikkan ibadah dasar', 'NABP'), ('NABP.4', 'Menceritakan kisah Nabi', 'NABP'),
      ('NABP.5', 'Membaca huruf hijaiyah', 'NABP'), ('NABP.6', 'Menghafal surah pendek', 'NABP'),
      ('JD.1', 'Mengenal identitas diri', 'JD'), ('JD.2', 'Mengelola emosi', 'JD'),
      ('JD.3', 'Kemandirian', 'JD'), ('JD.4', 'Keterampilan sosial', 'JD'), ('JD.5', 'Motorik kasar-halus', 'JD'),
      ('DLM.1', 'Menyimak dan berbicara', 'DLM'), ('DLM.2', 'Mengenal huruf dan menulis awal', 'DLM'),
      ('DLM.3', 'Kosakata Inggris-Arab', 'DLM'), ('DLM.4', 'Konsep bilangan', 'DLM'),
      ('DLM.5', 'Bentuk, pola, klasifikasi', 'DLM'), ('DLM.6', 'Gejala alam', 'DLM'),
      ('DLM.7', 'Sosial dan sejarah lokal', 'DLM'), ('DLM.8', 'Seni dan kreativitas', 'DLM')]
for code, name, dom in TP:
    insert('learning_objectives', {'code': code, 'name': name, 'domain': dom, 'level': 'TK A & TK B'})

THEMES = ['Diriku & Keluargaku', 'Masjid & Adab Ibadah', 'Hewan Ciptaan Allah', 'Tubuhku & Kebersihan',
          'Buah & Makanan Halal', 'Kendaraan & Adab Jalan', 'Cuaca & Alam Semesta', 'Lingkungan Sekolahku']
for wk in range(1, 9):
    date_start = d('2027-07-05') + dt.timedelta(days=7 * (wk - 1))
    insert('lesson_plans', {'class_id': cls_ids['Kinder A1'], 'term_id': t1, 'week_no': wk,
                            'theme': THEMES[wk - 1], 'sub_theme': 'Pengenalan',
                            'date_start': date_start.isoformat(),
                            'date_end': (date_start + dt.timedelta(days=4)).isoformat(),
                            'tp_codes': 'NABP.1, JD.3, DLM.1',
                            'opening': 'Circle time 15 menit: salam, doa, absensi, kalender',
                            'core_activity': 'Montessori I 45 menit, Montessori II 45 menit',
                            'closing': 'Refleksi 10 menit dan doa penutup',
                            'media': 'Aparatus Practical Life, kartu hijaiyah',
                            'assessment_plan': 'Observasi harian dan anekdot',
                            'status': 'disetujui', 'created_by': emp_ids[1]})

# ---------- users ----------
PW = 'Almultazam2027!'
USERS = [
    ('admin', 'Administrator Sistem', 'super_admin', None, None, '6281234500000'),
    ('kepsek', 'Ustadzah Siti Nurhalizah', 'kepala_sekolah', emp_ids[0], None, '6281234500001'),
    ('bendahara', 'Ibu Endang Sri Wahyuni', 'bendahara', emp_ids[9], None, '6281234500002'),
    ('akademik', 'Ustadzah Nur Aini Rahmawati', 'akademik', emp_ids[1], None, '6281234500003'),
    ('ustadzah', 'Ustadzah Dewi Masitoh', 'ustadzah', emp_ids[2], None, '6281234500004'),
    ('hrd', 'Bapak Hendra Kusuma', 'hrd', emp_ids[10], None, '6281234500005'),
    ('inventaris', 'Bapak Yusuf Ramadhan', 'inventaris', emp_ids[11], None, '6281234500006'),
    ('orangtua', 'Bapak Wali Murid (contoh)', 'orang_tua', None, students[0]['id'], '6281234500007'),
]
for uname, name, role, eid, sid, phone in USERS:
    h, s = hash_pw(PW)
    insert('users', {'username': uname, 'password_hash': h, 'salt': s, 'full_name': name,
                     'role': role, 'email': f'{uname}@almultazam.sch.id', 'phone': phone,
                     'employee_id': eid, 'student_id': sid, 'is_active': 1})

# ---------- attendance ----------
days = school_days('2027-07-05', '2027-09-30')
att_rows = []
for s in students:
    # tiap murid punya kecenderungan hadir
    p_h = random.uniform(0.84, 0.96)
    for day in days:
        r = random.random()
        st = 'H' if r < p_h else ('S' if r < p_h + 0.05 else ('I' if r < p_h + 0.08 else 'A'))
        att_rows.append({'student_id': s['id'], 'date': day, 'status': st,
                         'check_in': '07:20' if st == 'H' else None,
                         'recorded_by': emp_ids[1]})
con.executemany('INSERT INTO attendance (student_id,date,status,check_in,recorded_by) VALUES (?,?,?,?,?)',
                [(a['student_id'], a['date'], a['status'], a['check_in'], a['recorded_by']) for a in att_rows])
print(f'  kehadiran murid : {len(att_rows)} baris')

# ---------- assessments ----------
scales = ['BB', 'MB', 'BSH', 'BSB']
aw = [0.05, 0.2, 0.5, 0.25]
ass = []
for s in students:
    for code, _, _ in TP:
        ass.append((s['id'], t1, code, random.choices(scales, aw)[0], emp_ids[1], '2027-09-29'))
con.executemany('INSERT INTO assessments (student_id,term_id,tp_code,scale,assessed_by,assessed_on) VALUES (?,?,?,?,?,?)', ass)
print(f'  asesmen TP      : {len(ass)} baris')

# ---------- tahfidz ----------
SURAH = [('An-Nas', 6), ('Al-Falaq', 5), ('Al-Ikhlas', 4), ('Al-Lahab', 5), ('An-Nasr', 3),
         ('Al-Kafirun', 6), ('Al-Kautsar', 3), ('Al-Maun', 7)]
th = []
for s in students:
    for i in range(4):
        su, ay = random.choice(SURAH)
        frm = random.randint(1, max(1, ay - 1))
        th.append((s['id'], f'2027-09-{random.randint(1,29):02d}', 'tahfidz', su, frm,
                   min(ay, frm + random.randint(0, 2)),
                   random.choice(['lancar', 'lancar', 'terbata', 'perlu diulang']),
                   random.choice(['baik', 'baik', 'cukup']), random.randint(70, 100),
                   emp_ids[random.choice([1, 7, 8])], random.choice([0, 1])))
con.executemany('INSERT INTO tahfidz_records (student_id,date,kind,surah,ayah_from,ayah_to,fluency,tajwid,score,teacher_id,parent_notified) VALUES (?,?,?,?,?,?,?,?,?,?,?)', th)

# ---------- COA ----------
COA = [
    ('1000', 'Kas', 'aset', 'aset lancar', 'D'), ('1010', 'Bank BSI', 'aset', 'aset lancar', 'D'),
    ('1020', 'Bank Mandiri', 'aset', 'aset lancar', 'D'),
    ('1100', 'Piutang SPP', 'aset', 'aset lancar', 'D'),
    ('1200', 'Perlengkapan', 'aset', 'aset lancar', 'D'),
    ('1300', 'Sewa Dibayar Dimuka', 'aset', 'aset lancar', 'D'),
    ('1500', 'Peralatan Montessori', 'aset', 'aset tetap', 'D'),
    ('1510', 'Akumulasi Penyusutan Peralatan', 'aset', 'aset tetap', 'K'),
    ('2000', 'Utang Usaha', 'kewajiban', 'jangka pendek', 'K'),
    ('2100', 'Uang Pangkal Diterima Dimuka', 'kewajiban', 'jangka pendek', 'K'),
    ('2200', 'Utang Pajak', 'kewajiban', 'jangka pendek', 'K'),
    ('2300', 'Utang Gaji', 'kewajiban', 'jangka pendek', 'K'),
    ('3000', 'Modal Yayasan', 'ekuitas', 'modal', 'K'),
    ('3100', 'Surplus Tahun Lalu', 'ekuitas', 'saldo laba', 'K'),
    ('4000', 'Pendapatan SPP Kindergarten', 'pendapatan', 'pendapatan usaha', 'K'),
    ('4010', 'Pendapatan SPP Toddler', 'pendapatan', 'pendapatan usaha', 'K'),
    ('4020', 'Pendapatan SPP TPQ', 'pendapatan', 'pendapatan usaha', 'K'),
    ('4030', 'Pendapatan Uang Pangkal', 'pendapatan', 'pendapatan usaha', 'K'),
    ('4040', 'Pendapatan Pendaftaran', 'pendapatan', 'pendapatan usaha', 'K'),
    ('4050', 'Pendapatan Ekstrakurikuler', 'pendapatan', 'pendapatan lain', 'K'),
    ('4060', 'Pendapatan Fieldtrip', 'pendapatan', 'pendapatan lain', 'K'),
    ('4090', 'Pendapatan Donasi & Infaq', 'pendapatan', 'pendapatan lain', 'K'),
    ('5000', 'Honor Ustadzah', 'beban', 'beban SDM', 'D'),
    ('5010', 'Honor Tenaga Kependidikan', 'beban', 'beban SDM', 'D'),
    ('5020', 'BPJS & Jaminan Sosial', 'beban', 'beban SDM', 'D'),
    ('5100', 'Sewa Gedung', 'beban', 'beban operasional', 'D'),
    ('5110', 'Listrik & Air', 'beban', 'beban operasional', 'D'),
    ('5120', 'Internet & Telepon', 'beban', 'beban operasional', 'D'),
    ('5130', 'Bahan Habis Pakai', 'beban', 'beban operasional', 'D'),
    ('5140', 'Konsumsi & Snack', 'beban', 'beban operasional', 'D'),
    ('5200', 'Pemasaran & PPDB', 'beban', 'beban usaha', 'D'),
    ('5210', 'Kegiatan & Fieldtrip', 'beban', 'beban usaha', 'D'),
    ('5300', 'Perawatan & Perbaikan', 'beban', 'beban operasional', 'D'),
    ('5310', 'Transportasi', 'beban', 'beban operasional', 'D'),
    ('5400', 'Penyusutan', 'beban', 'beban non-kas', 'D'),
    ('5900', 'Beban Lain-lain', 'beban', 'beban lain', 'D'),
]
acc = {}
for code, name, typ, sub, nb in COA:
    acc[code] = insert('accounts', {'code': code, 'name': name, 'type': typ, 'subtype': sub,
                                    'normal_balance': nb, 'is_active': 1})

# saldo awal
OPENING_LINES = [('1010', 180000000, 0), ('1000', 15000000, 0), ('1500', 72510000, 0),
                 ('3000', 0, 267510000)]
_od = sum(dr for _c, dr, _cr in OPENING_LINES)
_oc = sum(cr for _c, _dr, cr in OPENING_LINES)
assert _od == _oc, 'saldo awal tidak seimbang'
insert('journals', {'journal_no': 'JU-2027-07-0001', 'date': '2027-07-01',
                    'description': 'Saldo awal yayasan per 1 Juli 2027',
                    'source': 'MANUAL', 'total_debit': _od, 'total_credit': _oc, 'posted': 1})
j0 = cur.lastrowid
for code, dr, cr in OPENING_LINES:
    cur.execute('INSERT INTO journal_lines (journal_id,account_id,debit,credit) VALUES (?,?,?,?)',
                (j0, acc[code], dr, cr))

# ---------- invoices & payments ----------
PERIODS = ['2027-07', '2027-08', '2027-09']
inv_ids = []
inv_by_period = {p: [] for p in PERIODS}
n_inv = 0
for period in PERIODS:
    yy, mm = period.split('-')
    due = f'{yy}-{mm}-10'
    for s in students:
        fee = {'KINDY': 700000, 'TOD': 500000, 'TPQ': 300000}[s['prog']]
        disc = int(fee * random.choice([0, 0, 0, 0, 0, 0.05, 0.15])) if random.random() < 0.2 else 0
        n_inv += 1
        iid = insert('invoices', {'invoice_no': f'INV/{yy}{mm}/{n_inv:05d}', 'student_id': s['id'],
                                  'term_id': t1, 'period': period, 'due_date': due,
                                  'description': f'SPP {s["prog"]} {period}',
                                  'amount': fee, 'discount': disc, 'total': fee - disc,
                                  'status': 'belum'})
        inv_by_period[period].append((iid, s, fee - disc))

# pembayaran: Juli 92%, Agustus 85%, September 70% (yang terbaru belum lunas semua)
pay_rows = 0
for period, ratio in [('2027-07', 0.95), ('2027-08', 0.88), ('2027-09', 0.68)]:
    for iid, s, total in inv_by_period[period]:
        if random.random() > ratio:
            continue
        partial = random.random() < 0.08 and period != '2027-07'
        amt = int(total * 0.5) if partial else total
        method = random.choices(['transfer', 'tunai', 'qris', 'va'], [0.62, 0.18, 0.12, 0.08])[0]
        pay_rows += 1
        pid = insert('payments', {
            'receipt_no': f'KWT/{period.replace("-","")}/{pay_rows:05d}', 'invoice_id': iid,
            'student_id': s['id'], 'date': f'{period}-{random.randint(2,25):02d}',
            'amount': amt, 'method': method,
            'bank': 'BSI' if method == 'transfer' else None,
            'received_by': 3, 'note': ''})
        cur.execute('UPDATE invoices SET paid_amount = paid_amount + ?, status = ? WHERE id = ?',
                    (amt, 'lunas' if amt >= total else 'sebagian', iid))

# ---------- jurnal dari penagihan & penerimaan ----------
jseq = 1
def jv(date, desc, source, lines, ref_table=None, ref_id=None):
    global jseq
    jseq += 1
    dr = sum(l[1] for l in lines); cr = sum(l[2] for l in lines)
    assert dr == cr, f'jurnal tidak balance: {dr} vs {cr}'
    jid = insert('journals', {'journal_no': f'JU-{date[:7]}-{jseq:04d}', 'date': date,
                              'description': desc, 'source': source, 'total_debit': dr,
                              'total_credit': cr, 'posted': 1,
                              'ref_table': ref_table, 'ref_id': ref_id})
    for code, d_, c_ in lines:
        cur.execute('INSERT INTO journal_lines (journal_id,account_id,debit,credit) VALUES (?,?,?,?)',
                    (jid, acc[code], d_, c_))
    return jid

for period in PERIODS:
    by_prog = {'KINDY': 0, 'TOD': 0, 'TPQ': 0}
    for iid, s, total in inv_by_period[period]:
        by_prog[s['prog']] += total
    tot = sum(by_prog.values())
    jv(f'{period}-01', f'Penagihan SPP {period}', 'SPP',
       [('1100', tot, 0), ('4000', 0, by_prog['KINDY']), ('4010', 0, by_prog['TOD']), ('4020', 0, by_prog['TPQ'])])

    cur.execute('''SELECT p.method, SUM(p.amount) FROM payments p
                   WHERE substr(p.date,1,7)=? GROUP BY p.method''', (period,))
    rows = cur.fetchall()
    if rows:
        lines, total_cash = [], 0
        bucket = {'transfer': '1010', 'va': '1010', 'tunai': '1000', 'qris': '1020'}
        sums = {}
        for m, amt in rows:
            sums[bucket.get(m, '1000')] = sums.get(bucket.get(m, '1000'), 0) + amt
            total_cash += amt
        for code, amt in sums.items():
            lines.append((code, amt, 0))
        lines.append(('1100', 0, total_cash))
        jv(f'{period}-28', f'Penerimaan pembayaran SPP {period}', 'SPP', lines)

# ---------- tagihan sekali bayar: uang pangkal + pendaftaran ----------
ONE_TIME = {'KINDY': (1500000, 300000), 'TOD': (1000000, 300000), 'TPQ': (400000, 150000)}
tot_pangkal = tot_daftar = 0
n_one = 0
for s_ in students:
    pangkal, daftar = ONE_TIME[s_['prog']]
    total = pangkal + daftar
    n_one += 1
    iid = insert('invoices', {
        'invoice_no': f'INV/{2027}07/9{n_one:04d}', 'student_id': s_['id'], 'term_id': t1,
        'period': '2027-07', 'due_date': '2027-07-05',
        'description': 'Uang pangkal & biaya pendaftaran',
        'amount': total, 'discount': 0, 'total': total,
        'paid_amount': total, 'status': 'lunas'})
    pay_rows += 1
    insert('payments', {'receipt_no': f'KWT/202707/9{pay_rows:04d}', 'invoice_id': iid,
                        'student_id': s_['id'], 'date': f'2027-07-{random.randint(2,9):02d}',
                        'amount': total, 'method': 'transfer', 'bank': 'BSI',
                        'received_by': 3, 'note': 'Registrasi murid baru'})
    tot_pangkal += pangkal
    tot_daftar += daftar

jv('2027-07-05', 'Penerimaan uang pangkal & pendaftaran', 'SPP',
   [('1010', tot_pangkal + tot_daftar, 0), ('4030', 0, tot_pangkal), ('4040', 0, tot_daftar)])

# ---------- expenses ----------
vendors = []
for name, cat in [('CV Media Edukasi Surabaya', 'media'), ('Toko Bangunan Mojokerto Jaya', 'material'),
                  ('Katering Bu Siti', 'konsumsi'), ('PLN & PDAM', 'utilitas'),
                  ('Toko Alat Tulis Barokah', 'ATK'), ('Bengkel Service AC Sejuk', 'perawatan'),
                  ('Percetakan Aneka Jaya', 'cetak'), ('Telkom IndiHome', 'internet')]:
    vendors.append(insert('vendors', {'name': name, 'category': cat, 'phone': f'081{random.randint(10000000,99999999)}',
                                      'address': 'Mojokerto', 'is_active': 1}))

EXP_PLAN = [
    ('5100', 5000000, 'Sewa gedung bulanan', 0), ('5000', 0, 'Honor ustadzah', 0),
    ('5110', 1800000, 'Listrik & PDAM', 3), ('5120', 800000, 'Internet IndiHome', 7),
    ('5130', 2400000, 'Bahan habis pakai kelas', 1), ('5140', 1500000, 'Konsumsi rapat & snack tamu', 2),
    ('5200', 1200000, 'Iklan Instagram & cetak brosur', 6), ('5300', 900000, 'Service AC dan perbaikan', 5),
    ('5310', 600000, 'Transportasi operasional', 0), ('5130', 1400000, 'ATK dan kertas', 4),
]
n_exp = 0
for period in PERIODS:
    for code, base, desc, vidx in EXP_PLAN:
        if code == '5000':
            continue
        n_exp += 1
        amt = rp_round(base * random.uniform(0.9, 1.15), 50000)
        vid = vendors[vidx] if vidx else None
        eid_ = insert('expenses', {
            'voucher_no': f'VCH/{period.replace("-","")}/{n_exp:04d}', 'date': f'{period}-{random.randint(3,26):02d}',
            'account_id': acc[code], 'amount': amt, 'description': desc, 'vendor_id': vid,
            'payment_method': 'transfer', 'status': 'dibayar',
            'requested_by': 3, 'approved_by': 2,
            'approved_at': f'{period}-05'})
        jv(f'{period}-{random.randint(3,26):02d}', desc + f' ({period})', 'PURCHASE',
           [(code, amt, 0), ('1010', 0, amt)], 'expenses', eid_)

# ---------- payroll ----------
comp_codes = [('TUNJ_ROLE', 'Tunjangan Jabatan', 'tunjangan'), ('TUNJ_TRANSPORT', 'Tunjangan Transport', 'tunjangan'),
              ('TUNJ_MEAL', 'Tunjangan Makan', 'tunjangan'), ('POT_BPJS_KES', 'Potongan BPJS Kesehatan', 'potongan'),
              ('POT_BPJS_TK', 'Potongan BPJS Ketenagakerjaan', 'potongan'), ('POT_PPH21', 'PPh 21', 'potongan')]
for code, name, typ in comp_codes:
    insert('payroll_components', {'code': code, 'name': name, 'type': typ, 'is_fixed': 1})

n_pay = 0
for period in PERIODS:
    total_gross = total_net = total_er = 0
    for i, eid in enumerate(emp_ids, 1):
        name, nick, g, pos, dept, basic, ar, at, am, join, edu = EMP[i - 1]
        gross = basic + ar + at + am
        kes = int(gross * 0.01)
        tk = int(gross * 0.02)
        pph = 0 if gross < 4500000 else int((gross - 4500000) * 0.05)
        absent = 0
        ded = kes + tk + pph + absent
        net = gross - ded
        er = int(gross * 0.04) + int(gross * 0.037)
        n_pay += 1
        insert('payrolls', {
            'payroll_no': f'PRL/{period.replace("-","")}/{i:04d}', 'period': period, 'employee_id': eid,
            'basic': basic, 'allowance_role': ar, 'allowance_transport': at, 'allowance_meal': am,
            'gross': gross, 'deduction_bpjs_kes': kes, 'deduction_bpjs_tk': tk, 'deduction_pph21': pph,
            'total_deduction': ded, 'net': net, 'employer_bpjs': er,
            'status': 'dibayar', 'paid_date': f'{period}-28', 'approved_by': 2})
        total_gross += gross; total_net += net; total_er += er
    jv(f'{period}-28', f'Beban gaji & tunjangan {period}', 'PAYROLL',
       [('5000', total_gross, 0), ('5020', total_er, 0), ('2300', 0, total_gross + total_er)])
    jv(f'{period}-28', f'Pembayaran gaji {period}', 'PAYROLL',
       [('2300', total_gross + total_er, 0), ('1010', 0, total_gross + total_er)])

# ---------- KPI pegawai ----------
ASPECTS = [('Presentasi apparatus', 20), ('Memberi ruang pada anak', 20), ('Instruksi & bahasa', 15),
           ('Penerapan 8 Stars', 15), ('Kedisiplinan & ketepatan waktu', 15), ('Kerja sama tim', 15)]
for eid in emp_ids:
    for asp, w in ASPECTS:
        insert('employee_kpi', {'employee_id': eid, 'term_id': t1, 'aspect': asp, 'weight': w,
                                'score': round(random.uniform(3.0, 4.0), 2), 'assessed_by': emp_ids[0]})

# ---------- kehadiran pegawai ----------
ea = []
for eid in emp_ids:
    for day in days:
        r = random.random()
        st = 'H' if r < 0.94 else ('C' if r < 0.965 else ('S' if r < 0.98 else 'I'))
        ea.append((eid, day, st, '07:05' if st == 'H' else None,
                   '14:05' if st == 'H' else None, random.choice([0, 0, 0, 5, 10, 15]) if st == 'H' else 0, 0))
con.executemany('INSERT INTO employee_attendance (employee_id,date,status,check_in,check_out,late_minutes,overtime_min) VALUES (?,?,?,?,?,?,?)', ea)

# ---------- izin ----------
for i, eid in enumerate(random.sample(emp_ids, 6)):
    ds = d('2027-08-01') + dt.timedelta(days=random.randint(0, 40))
    days_n = random.randint(1, 3)
    insert('leave_requests', {'employee_id': eid, 'type': random.choice(['tahunan', 'sakit', 'izin', 'penting']),
                              'date_start': ds.isoformat(),
                              'date_end': (ds + dt.timedelta(days=days_n - 1)).isoformat(),
                              'days': days_n, 'reason': random.choice(['Acara keluarga', 'Sakit demam', 'Urusan administrasi', 'Mengantar orang tua berobat']),
                              'status': random.choice(['disetujui', 'disetujui', 'diajukan']),
                              'approved_by': emp_ids[0]})

# ---------- inventaris ----------
cats = {}
for name, kind in [('Aparatus Montessori', 'aset'), ('Media & Buku', 'buku'), ('ATK & Habis Pakai', 'habis_pakai'),
                   ('Kebersihan', 'habis_pakai'), ('Elektronik', 'aset'), ('Furnitur', 'aset')]:
    cats[name] = insert('item_categories', {'name': name, 'kind': kind})

ITEMS = [
    ('APR-001', 'Cylinder Blocks', 'Aparatus Montessori', 'set', 1, 1850000),
    ('APR-002', 'Pink Tower', 'Aparatus Montessori', 'set', 1, 950000),
    ('APR-003', 'Brown Stairs', 'Aparatus Montessori', 'set', 1, 875000),
    ('APR-004', 'Knobbed Cylinders', 'Aparatus Montessori', 'set', 2, 1250000),
    ('APR-005', 'Colour Tablets', 'Aparatus Montessori', 'set', 1, 320000),
    ('APR-006', 'Sandpaper Letters', 'Aparatus Montessori', 'set', 2, 450000),
    ('APR-007', 'Moveable Alphabet', 'Aparatus Montessori', 'set', 2, 520000),
    ('APR-008', 'Number Rods', 'Aparatus Montessori', 'set', 1, 780000),
    ('APR-009', 'Spindle Boxes', 'Aparatus Montessori', 'set', 1, 410000),
    ('APR-010', 'Land & Water Form', 'Aparatus Montessori', 'set', 1, 690000),
    ('MED-001', 'Buku Tilawati jilid 1-6', 'Media & Buku', 'set', 20, 45000),
    ('MED-002', 'Kartu hijaiyah', 'Media & Buku', 'pak', 30, 25000),
    ('MED-003', 'Buku cerita Islami', 'Media & Buku', 'pcs', 60, 35000),
    ('MED-004', 'Puzzle hewan', 'Media & Buku', 'pcs', 15, 55000),
    ('ATK-001', 'Kertas HVS A4 80gr', 'ATK & Habis Pakai', 'rim', 20, 58000),
    ('ATK-002', 'Krayon 12 warna', 'ATK & Habis Pakai', 'pak', 40, 22000),
    ('ATK-003', 'Lem stick', 'ATK & Habis Pakai', 'pcs', 25, 8000),
    ('ATK-004', 'Spidol whiteboard', 'ATK & Habis Pakai', 'pcs', 24, 12000),
    ('KBR-001', 'Sabun cuci tangan', 'Kebersihan', 'botol', 12, 18000),
    ('KBR-002', 'Tisu gulung', 'Kebersihan', 'pak', 24, 15000),
    ('KBR-003', 'Pembersih lantai', 'Kebersihan', 'jerigen', 4, 65000),
    ('ELK-001', 'Laptop admin', 'Elektronik', 'unit', 2, 7500000),
    ('ELK-002', 'Printer inkjet', 'Elektronik', 'unit', 1, 1850000),
    ('ELK-003', 'Proyektor mini', 'Elektronik', 'unit', 1, 3200000),
    ('ELK-004', 'CCTV 4 channel', 'Elektronik', 'set', 1, 4500000),
    ('FRN-001', 'Rak apparatus rendah', 'Furnitur', 'unit', 8, 850000),
    ('FRN-002', 'Meja anak 6 seat', 'Furnitur', 'unit', 8, 1200000),
    ('FRN-003', 'Kursi anak', 'Furnitur', 'unit', 48, 185000),
    ('FRN-004', 'Lemari arsip', 'Furnitur', 'unit', 2, 1650000),
    ('FRN-005', 'Meja ustadzah', 'Furnitur', 'unit', 4, 750000),
]
item_ids = []
for sku, name, cat, unit, minst, cost in ITEMS:
    minst = minst * (4 if cat in ('ATK & Habis Pakai', 'Kebersihan') else 1)
    iid = insert('items', {'sku': sku, 'name': name, 'category_id': cats[cat], 'unit': unit,
                           'min_stock': minst, 'current_stock': 0, 'unit_cost': cost,
                           'location': random.choice(['Gudang', 'Ruang Kelas', 'Ruang Guru', 'Aula']),
                           'is_active': 1})
    item_ids.append(iid)
    # stok masuk awal
    qty_in = max(minst * 2, random.randint(minst + 2, minst + 12))
    cur.execute('INSERT INTO stock_moves (item_id,date,type,qty,unit_cost,ref,note,user_id) VALUES (?,?,?,?,?,?,?,?)',
                (iid, '2027-07-01', 'masuk', qty_in, cost, 'SALDO-AWAL', 'Stok awal tahun ajaran', 1))
    cur.execute('UPDATE items SET current_stock=? WHERE id=?', (qty_in, iid))

# pemakaian bulanan (tidak boleh melebihi stok yang tersedia)
for period in PERIODS:
    for iid in item_ids:
        tersedia = cur.execute('SELECT COALESCE(SUM(qty),0) FROM stock_moves WHERE item_id=?',
                               (iid,)).fetchone()[0]
        if random.random() < 0.55 and tersedia > 1:
            q = min(random.randint(1, 4), tersedia - 1)
            if q <= 0:
                continue
            cur.execute('INSERT INTO stock_moves (item_id,date,type,qty,unit_cost,ref,note,user_id) VALUES (?,?,?,?,?,?,?,?)',
                        (iid, f'{period}-{random.randint(2,26):02d}', 'keluar', -q, 0,
                         'PAKAI', 'Pemakaian rutin', 3))

# stock opname akhir periode: beberapa barang ditemukan di bawah minimum
for sku in ['ATK-002', 'KBR-001', 'MED-002', 'ATK-004', 'KBR-003']:
    row = cur.execute('''SELECT i.id, i.min_stock,
        COALESCE((SELECT SUM(qty) FROM stock_moves WHERE item_id=i.id),0) AS current_stock
        FROM items i WHERE i.sku=?''', (sku,)).fetchone()
    if not row:
        continue
    target = max(0, int(row[1] * random.uniform(0.2, 0.55)))
    delta = target - row[2]
    if delta != 0:
        cur.execute("""INSERT INTO stock_moves (item_id,date,type,qty,unit_cost,ref,note,user_id)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    (row[0], '2027-09-30', 'penyesuaian', delta, 0, 'OPNAME-2027-09',
                     'Hasil stock opname akhir September', 4))
# current_stock disinkronkan di akhir

# sinkronkan stok dari seluruh mutasi
cur.execute('''UPDATE items SET current_stock = COALESCE(
    (SELECT SUM(qty) FROM stock_moves WHERE item_id = items.id), 0)''')

# ---------- aset tetap ----------
ASSETS = [
    ('AST-2027-001', 'Peralatan Montessori lima area (paket)', 'apparatus', 'Ruang Kelas', 72510000, 8, '2027-07-01'),
    ('AST-2027-002', 'Laptop admin', 'elektronik', 'Ruang Guru', 7500000, 4, '2027-07-01'),
    ('AST-2027-003', 'CCTV & keamanan', 'elektronik', 'Gedung', 4500000, 5, '2027-07-01'),
    ('AST-2027-004', 'Proyektor mini', 'elektronik', 'Aula', 3200000, 4, '2027-07-01'),
    ('AST-2027-005', 'Meja & kursi anak (48 set)', 'furnitur', 'Ruang Kelas', 9600000, 8, '2027-07-01'),
    ('AST-2027-006', 'Rak apparatus (8 unit)', 'furnitur', 'Ruang Kelas', 6800000, 8, '2027-07-01'),
    ('AST-2027-007', 'Printer inkjet', 'elektronik', 'Ruang Guru', 1850000, 4, '2027-07-01'),
    ('AST-2027-008', 'Playground outdoor', 'gedung', 'Halaman', 15000000, 10, '2027-08-01'),
]
for no, name, cat, loc, cost, life, acq in ASSETS:
    insert('assets', {'asset_no': no, 'name': name, 'category': cat, 'location': loc,
                      'acquisition_date': acq, 'acquisition_cost': cost, 'useful_life_years': life,
                      'salvage_value': 0, 'accumulated_dep': 0, 'condition': 'baik'})

# ---------- budget ----------
BUDGET = [('5000', 168000000), ('5010', 0), ('5020', 12000000), ('5100', 60000000), ('5110', 18000000),
          ('5120', 6000000), ('5130', 36000000), ('5140', 6000000), ('5200', 12000000),
          ('5210', 18000000), ('5300', 6000000), ('5310', 6000000), ('5900', 5000000)]
for code, amt in BUDGET:
    if amt:
        insert('budgets', {'account_id': acc[code], 'academic_year_id': ay_id, 'amount': amt,
                           'note': 'Anggaran tahun ajaran 2027/2028'})

# ---------- CRM ----------
STAGES = ['baru', 'dihubungi', 'survei', 'trial', 'mendaftar', 'daftar_ulang', 'murid', 'batal', 'dingin']
STAGE_W = [0.28, 0.2, 0.14, 0.1, 0.09, 0.05, 0.06, 0.05, 0.03]
SOURCES = ['instagram', 'wa', 'referral', 'walkin', 'google', 'brosur']
for i in range(1, 65):
    g = random.choice(['L', 'P'])
    child = f'{random.choice(FIRST_L if g == "L" else FIRST_P)} {random.choice(LAST)}'
    stage = random.choices(STAGES, STAGE_W)[0]
    created = d('2027-07-01') + dt.timedelta(days=random.randint(0, 88))
    lid = insert('leads', {
        'reg_no': f'PPDB/2027/{i:04d}', 'child_name': child,
        'child_birth_date': f'{random.randint(2021,2026)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
        'child_gender': g,
        'parent_name': f'Bapak {random.choice(FIRST_L)} {random.choice(LAST)}',
        'phone': f'08{random.choice([11,12,13,21,22,56])}{random.randint(1000000,9999999)}',
        'source': random.choice(SOURCES),
        'program_id': prog[random.choice(['KINDY', 'KINDY', 'TOD', 'TPQ'])],
        'academic_year_id': ay_id, 'stage': stage,
        'score': random.randint(20, 95),
        'owner_id': random.choice([3, 4, 6]),
        'next_action': random.choice(['Kirim brosur', 'Jadwalkan survei', 'Follow up WA', 'Konfirmasi daftar ulang', None]),
        'next_action_date': (created + dt.timedelta(days=random.randint(1, 14))).isoformat(),
        'lost_reason': random.choice(['Biaya', 'Jarak', 'Memilih sekolah lain', None]) if stage in ('batal', 'dingin') else None,
        'created_at': created.isoformat() + ' 09:00:00',
        'updated_at': created.isoformat() + ' 15:00:00'})
    for k in range(random.randint(1, 3)):
        insert('lead_activities', {'lead_id': lid, 'date': (created + dt.timedelta(days=k * 3)).isoformat(),
                                   'channel': random.choice(['telepon', 'whatsapp', 'kunjungan']),
                                   'summary': random.choice(['Menanyakan biaya', 'Minta jadwal survei',
                                                             'Sudah survei, minta formulir', 'Menunggu keputusan ayah']),
                                   'outcome': random.choice(['tertarik', 'menunda', 'lanjut']),
                                   'next_action': 'Follow up 3 hari', 'user_id': random.choice([3, 4])})

for i, (name, ch, budget, spend, leads_c, conv) in enumerate([
        ('PPDB Gelombang 1 2027', 'instagram', 6000000, 5400000, 28, 9),
        ('Open House Juli', 'event', 3000000, 2750000, 19, 7),
        ('Iklan Google Ads', 'google', 4500000, 4100000, 12, 3),
        ('Referral Wali Murid', 'referral', 1500000, 900000, 14, 6)], 1):
    insert('campaigns', {'name': name, 'channel': ch, 'date_start': '2027-07-01',
                         'date_end': '2027-09-30', 'budget': budget, 'spend': spend,
                         'leads_count': leads_c, 'conversions': conv, 'status': 'selesai'})

# ---------- CMS ----------
POSTS = [
    ('memilih-tk-montessori-mojokerto', 'Memilih TK Montessori di Mojokerto: 7 Hal yang Perlu Diperiksa Orang Tua', 'Parenting'),
    ('mengajari-anak-hafal-quran-sejak-usia-3-tahun', 'Mengajari Anak Hafal Al-Qur\'an Sejak Usia 3 Tahun', 'Tahfidz'),
    ('anak-kecanduan-hp', 'Anak Kecanduan HP? Ini Pendekatan Montessori', 'Parenting'),
    ('adab-sebelum-ilmu', 'Adab Sebelum Ilmu: Urutan Mendidik yang Sering Terlewat', 'Tauhid'),
    ('rutinitas-pagi-anak', 'Membangun Rutinitas Pagi yang Tenang untuk Anak Usia Dini', 'Parenting'),
    ('fieldtrip-trowulan', 'Belajar Sejarah di Trowulan Bersama Anak Usia Dini', 'Kegiatan'),
]
for i, (slug, title, cat) in enumerate(POSTS, 1):
    insert('posts', {'slug': slug, 'title': title, 'excerpt': 'Ringkasan artikel untuk halaman daftar dan mesin pencari.',
                     'body': 'Isi lengkap artikel.', 'category': cat, 'status': 'terbit',
                     'author_id': 1, 'views': random.randint(120, 1800),
                     'published_at': f'2027-0{random.randint(7,9)}-{random.randint(10,28)}'})

for slug, title in [('beranda', 'Beranda'), ('biaya', 'Biaya Pendidikan'), ('profil', 'Profil Sekolah'),
                    ('ppdb', 'Penerimaan Murid Baru')]:
    insert('pages', {'slug': slug, 'title': title, 'body': 'Konten halaman.', 'status': 'terbit'})

ANN = [
    ('Pembayaran SPP Bulan September 2027', 'Mohon pembayaran SPP bulan September paling lambat tanggal 10.', 'orang_tua'),
    ('Jadwal Asesmen Tengah Semester', 'Asesmen tengah semester dilaksanakan 25-29 September 2027.', 'orang_tua'),
    ('Rapat Evaluasi Pegawai', 'Rapat evaluasi bulanan diadakan Jumat pukul 13.00 di ruang guru.', 'pegawai'),
    ('Peringatan Maulid Nabi', 'Kegiatan Maulid Nabi akan dilaksanakan di aula pesantren.', 'semua'),
    ('Libur Tahun Baru Hijriah', 'Sekolah libur pada 1 Muharram 1449 H.', 'semua'),
    ('Pembukaan Pendaftaran Gelombang 2', 'Pendaftaran gelombang 2 dibuka mulai 1 Oktober 2027.', 'semua'),
]
for title, body, aud in ANN:
    insert('announcements', {'title': title, 'body': body, 'audience': aud, 'channel': 'portal',
                             'publish_at': '2027-09-01', 'author_id': 2, 'status': 'terbit'})

for code, name, body in [
        ('WA_TAGIHAN', 'Pengingat tagihan SPP', 'Assalamualaikum {{nama_wali}}, SPP {{nama_anak}} periode {{periode}} sebesar {{jumlah}} belum kami terima. Mohon konfirmasi. Terima kasih.'),
        ('WA_SETORAN', 'Laporan setoran hafalan', 'Alhamdulillah, hari ini {{nama_anak}} menyetorkan hafalan {{surah}} ayat {{ayat}}. Barakallahu fiikum.'),
        ('WA_ABSEN', 'Pemberitahuan ketidakhadiran', 'Assalamualaikum, kami informasikan {{nama_anak}} tidak hadir hari ini dengan status {{status}}.'),
        ('WA_UNDANGAN', 'Undangan pertemuan orang tua', 'Assalamualaikum, kami mengundang Bapak/Ibu pada {{acara}} tanggal {{tanggal}} di {{lokasi}}.'),
        ('WA_KUITANSI', 'Bukti penerimaan pembayaran', 'Assalamualaikum {{nama_wali}}, pembayaran SPP {{nama_anak}} periode {{periode}} sebesar {{jumlah}} telah kami terima. Kuitansi resmi dapat diambil di kantor {{sekolah}}. Jazakumullahu khairan.'),
        ('WA_REVIEW', 'Pengingat tinjauan dokumen', 'Assalamualaikum {{nama}}, dokumen {{kode}} - {{judul}} dijadwalkan tinjau ulang {{tanggal}} ({{waktu}}). Mohon diperiksa dan diperbarui di SIMS - Dokumen & Kurikulum. Terima kasih. - {{sekolah}}'),
        ('WA_SOSIALISASI', 'Permintaan bukti baca dokumen', 'Assalamualaikum {{nama}}, ada {{jumlah}} dokumen sekolah yang belum tercatat Anda baca: {{daftar}}. Mohon dibuka di SIMS - Dokumen & Kurikulum, lalu tekan "Saya sudah membaca" sebagai bukti sosialisasi. Terima kasih. - {{sekolah}}'),
        ('WA_PENGUMUMAN', 'Sebaran pengumuman sekolah', 'Assalamualaikum {{nama_wali}}, pengumuman sekolah: {{judul}}. {{isi}} Selengkapnya di Portal Wali SIMS. Terima kasih. - {{sekolah}}')]:
    insert('message_templates', {'code': code, 'name': name, 'channel': 'wa', 'body': body})

EVENTS = [
    ('Fieldtrip Museum Trowulan', 'fieldtrip', '2027-08-18', 'Trowulan', 40000),
    ('Renang Sesi 1', 'ekskul', '2027-08-25', 'Kolam Renang Mojokerto', 150000),
    ('Berkuda Sesi 1', 'ekskul', '2027-09-08', 'Stable Kuda Puri', 200000),
    ('Asesmen Tengah Semester', 'asesmen', '2027-09-25', 'Sekolah', 0),
    ('Pertemuan Orang Tua', 'rapat', '2027-09-30', 'Aula Pesantren', 0),
    ('Maulid Nabi', 'libur', '2027-09-16', 'Aula Pesantren', 0),
    ('Fieldtrip Kebun Buah', 'fieldtrip', '2027-09-22', 'Pacet', 35000),
    ('Open House PPDB', 'ppdb', '2027-09-10', 'Sekolah', 0),
]
EVENTS += [
    ('Fieldtrip Museum MPU Tantular', 'fieldtrip', '2027-10-13', 'Sidoarjo', 45000),
    ('Renang Sesi 5', 'ekskul', '2027-10-20', 'Kolam Renang Mojokerto', 150000),
    ('Asesmen Akhir Semester', 'asesmen', '2027-12-06', 'Sekolah', 0),
    ('Pertemuan Orang Tua Semester 1', 'rapat', '2027-12-18', 'Aula Pesantren', 0),
    ('Pentas Seni & Wisuda Tahfidz', 'libur', '2027-12-20', 'Aula Pesantren', 0),
    ('Libur Semester 1', 'libur', '2027-12-24', 'Sekolah', 0),
]

for title, typ, ds, loc, cost in EVENTS:
    insert('events', {'title': title, 'type': typ, 'date_start': ds, 'date_end': ds,
                      'location': loc, 'audience': 'orang_tua', 'cost_per_student': cost,
                      'status': 'selesai' if ds < '2027-09-30' else 'rencana'})

# ---------- approvals ----------
for iid, amt, title in [(1, 4500000, 'Pembelian apparatus tambahan'), (2, 1800000, 'Service AC ruang kelas'),
                        (3, 7500000, 'Perpanjangan domain dan hosting')]:
    insert('approvals', {'module': 'expense', 'ref_id': iid, 'amount': amt, 'title': title,
                         'requested_by': 3, 'status': 'menunggu'})

# ---------- audit ----------
for i in range(30):
    insert('audit_log', {'user_id': random.randint(1, 8), 'username': 'demo', 'action': 'login',
                         'entity': 'session', 'detail': 'Login berhasil',
                         'ip': '127.0.0.1', 'created_at': f'2027-09-{random.randint(1,29):02d} 07:{random.randint(10,59)}:00'})


# ================================================================
# PERPUSTAKAAN
# ================================================================
BOOKS = [
    ('BK-001', 'The Absorbent Mind', 'Maria Montessori', 'Montessori', 9780805041563, 1995, 3, 'R1-A'),
    ('BK-002', 'The Discovery of the Child', 'Maria Montessori', 'Montessori', 9780345330137, 1988, 3, 'R1-A'),
    ('BK-003', 'Montessori from the Start', 'Paula Polk Lillard', 'Montessori', 9780805211127, 2003, 2, 'R1-A'),
    ('BK-004', 'Anakku, Doa & Adab', 'Tim Darul Ilmi', 'Parenting', 9786020000001, 2019, 5, 'R1-B'),
    ('BK-005', 'Kisah 25 Nabi untuk Anak', 'Ummu Amirah', 'Agama', 9786020000002, 2020, 6, 'R1-B'),
    ('BK-006', 'Hafalan Juz 30 Bergambar', 'Tim Al-Multazam', 'Tahfidz', 9786020000003, 2021, 10, 'R1-B'),
    ('BK-007', 'Alphabet & Phonics Workbook', 'Hannah Baker', 'Bahasa', 9786020000004, 2018, 4, 'R1-C'),
    ('BK-008', 'Berhitung Ceria 1-20', 'Ustadzah Nur Aini', 'Numerasi', 9786020000005, 2021, 6, 'R1-C'),
    ('BK-009', 'Little Muslim Encyclopedia', 'Sara Khan', 'Agama', 9786020000006, 2022, 2, 'R1-B'),
    ('BK-010', 'Cerita Hewan dalam Quran', 'Eka Wardhana', 'Agama', 9786020000007, 2020, 5, 'R1-B'),
    ('BK-011', 'Sensorial Album', 'Montessori Indonesia', 'Montessori', 9786020000008, 2017, 2, 'R1-A'),
    ('BK-012', 'Practical Life Album', 'Montessori Indonesia', 'Montessori', 9786020000009, 2017, 2, 'R1-A'),
    ('BK-013', 'Aku Bisa Mandiri', 'Ratna Dewi', 'Karakter', 9786020000010, 2019, 4, 'R1-C'),
    ('BK-014', 'Doa Harian Anak Sholih', 'Tim Al-Multazam', 'Agama', 9786020000011, 2021, 8, 'R1-B'),
    ('BK-015', 'Story of the Prophets', 'Ayesha Rafi', 'Agama', 9786020000012, 2018, 3, 'R1-B'),
    ('BK-016', 'Warna dan Bentuk', 'Tika Pratiwi', 'Kognitif', 9786020000013, 2022, 5, 'R1-C'),
    ('BK-017', 'Buku Guru: KOSP Montessori', 'Tim Al-Multazam', 'Panduan', 9786020000014, 2027, 4, 'R2-A'),
    ('BK-018', 'Panduan Observasi Anak', 'Tim Al-Multazam', 'Panduan', 9786020000015, 2027, 4, 'R2-A'),
    ('BK-019', 'Seni Bersyukur', 'Ustadzah Siti Nurhalizah', 'Karakter', 9786020000016, 2026, 3, 'R1-C'),
    ('BK-020', 'Ensiklopedia Tubuh Manusia', 'DK Publishing', 'Sains', 9786020000017, 2017, 2, 'R2-B'),
    ('BK-021', 'Bertani Kecil di Rumah', 'Agus Salim', 'Sains', 9786020000018, 2020, 2, 'R2-B'),
    ('BK-022', 'Kumpulan Lagu Anak Islami', 'Tim Nada Madu', 'Kesenian', 9786020000019, 2021, 4, 'R2-B'),
    ('BK-023', 'Gypsum Montessori Catalogue', 'Yayasan Al-Multazam', 'Panduan', 9786020000020, 2026, 1, 'R2-A'),
    ('BK-024', 'Rahasia Anak Berkembang Pesat', 'Maria Fauziah', 'Parenting', 9786020000021, 2019, 3, 'R1-A'),
]

book_ids = []
for code, title, author, cat, isbn, year, copies, shelf in BOOKS:
    bid = insert('books', {'code': code, 'title': title, 'author': author, 'category': cat,
                           'isbn': str(isbn), 'year': year, 'copies': copies,
                           'available': copies, 'shelf': shelf})
    book_ids.append((bid, copies))

REF = '2027-09-30'
loans = 0
for _ in range(58):
    bid, copies = random.choice(book_ids)
    st = random.choice(students)
    loan = dt.date(2027, 7, 1) + dt.timedelta(days=random.randint(0, 88))
    due = loan + dt.timedelta(days=14)
    returned = random.random() < 0.78
    ret = (loan + dt.timedelta(days=random.randint(2, 13))).isoformat() if returned else None
    status = 'kembali' if returned else 'dipinjam'
    fine = 0
    if not returned and due.isoformat() < REF:
        late = (d(REF) - due).days
        fine = min(late, 20) * 1000
    insert('book_loans', {'book_id': bid, 'student_id': st['id'], 'loan_date': loan.isoformat(),
                          'due_date': due.isoformat(), 'return_date': ret, 'status': status,
                          'fine': fine, 'note': ''})
    loans += 1

# sinkronkan stok tersedia
cur.execute("""UPDATE books SET available = copies - (
                   SELECT COUNT(*) FROM book_loans l
                   WHERE l.book_id = books.id AND l.return_date IS NULL)""")

# ================================================================
# KANTIN DAN SALDO MURID
# ================================================================
PRODUCTS = [
    ('KTN-01', 'Air Mineral 330 ml', 'Minuman', 3000, 240),
    ('KTN-02', 'Susu UHT Cokelat', 'Minuman', 6000, 120),
    ('KTN-03', 'Jus Buah Segar', 'Minuman', 8000, 60),
    ('KTN-04', 'Nasi Bungkus Ayam', 'Makanan', 12000, 40),
    ('KTN-05', 'Roti Isi Keju', 'Makanan', 7000, 80),
    ('KTN-06', 'Buah Potong Segar', 'Makanan', 5000, 90),
    ('KTN-07', 'Puding Susu', 'Makanan', 5000, 60),
    ('KTN-08', 'Biskuit Gandum', 'Snack', 4000, 150),
    ('KTN-09', 'Kurma Madu 3 pcs', 'Snack', 6000, 100),
    ('KTN-10', 'Keripik Jagung', 'Snack', 4000, 120),
    ('KTN-11', 'Buku Tulis Bergambar', 'Alat Tulis', 5000, 70),
    ('KTN-12', 'Pensil Warna 12', 'Alat Tulis', 15000, 30),
    ('KTN-13', 'Penghapus Lucu', 'Alat Tulis', 2500, 90),
    ('KTN-14', 'Masker Anak', 'Lainnya', 2000, 200),
]
product_ids = []
for code, name, cat, price, stock in PRODUCTS:
    pid = insert('canteen_products', {'code': code, 'name': name, 'category': cat,
                                      'price': price, 'stock': stock, 'is_active': 1})
    product_ids.append((pid, price))

canteen_days = school_days('2027-07-01', '2027-09-30')
sale_seq = 0
sum_tunai = sum_saldo = 0
for day in canteen_days:
    for _ in range(random.randint(2, 6)):
        pid, price = random.choice(product_ids)
        qty = random.randint(1, 2)
        total = price * qty
        method = 'tunai' if random.random() < 0.45 else 'saldo'
        st = random.choice(students)
        sale_seq += 1
        insert('canteen_sales', {'sale_no': f'KTN/2027/{sale_seq:05d}', 'date': day,
                                 'student_id': st['id'], 'product_id': pid, 'qty': qty,
                                 'unit_price': price, 'total': total, 'method': method,
                                 'seller_id': 3, 'note': ''})
        if method == 'tunai':
            sum_tunai += total
        else:
            sum_saldo += total
            insert('wallet_txns', {'student_id': st['id'], 'date': day, 'kind': 'belanja',
                                   'amount': total, 'note': 'Pembelian kantin', 'ref_id': sale_seq})

# top up saldo
sum_topup = 0
for st in students:
    for _ in range(random.randint(0, 2)):
        day = random.choice(canteen_days)
        amt = random.choice([50000, 100000, 100000, 150000, 200000])
        sum_topup += amt
        insert('wallet_txns', {'student_id': st['id'], 'date': day, 'kind': 'topup',
                               'amount': amt, 'note': 'Top up saldo kantin'})

# akun baru + jurnal ringkas kantin
acc['2350'] = insert('accounts', {'code': '2350', 'name': 'Titipan Saldo Murid Kantin',
                                  'type': 'kewajiban', 'subtype': 'jangka pendek', 'normal_balance': 'K'})
acc['4070'] = insert('accounts', {'code': '4070', 'name': 'Pendapatan Kantin',
                                  'type': 'pendapatan', 'subtype': 'pendapatan lain', 'normal_balance': 'K'})
jv('2027-09-30', 'Rekap penjualan kantin Jul-Sep 2027', 'KANTIN',
   [('1000', sum_tunai + sum_topup, 0), ('2350', 0, sum_topup),
    ('2350', sum_saldo, 0), ('4070', 0, sum_tunai + sum_saldo)])

# ================================================================
# PEMBAYARAN DARING — permintaan konfirmasi dari wali
# ================================================================
open_inv = cur.execute("""SELECT id, student_id, total, paid_amount, period FROM invoices
                          WHERE status IN ('belum','sebagian') ORDER BY id LIMIT 7""").fetchall()
for k, (iid, sid, total, paid, period) in enumerate(open_inv):
    st = 'diverifikasi' if k >= 5 else 'menunggu'
    insert('payment_requests', {
        'invoice_id': iid, 'student_id': sid, 'amount': total - paid,
        'method': random.choice(['transfer', 'va', 'qris']),
        'sender_name': f'Wali {sid}', 'phone': f'08{random.randint(1000000, 9999999)}',
        'note': f'Transfer SPP {period}', 'proof': '',
        'status': st, 'token': os.urandom(12).hex(),
        'created_at': f'2027-09-{20 + k:02d} 09:1{k}:00',
        'verified_by': 3 if st == 'diverifikasi' else None,
        'verified_at': f'2027-09-{21 + k:02d} 10:00:00' if st == 'diverifikasi' else None})

# ================================================================
# OUTBOX WHATSAPP (contoh riwayat)
# ================================================================
WAC = [('tagihan', 'siap', 2), ('tagihan', 'terkirim', 2), ('kuitansi', 'terkirim', 3),
       ('kuitansi', 'terkirim', 3), ('tagihan', 'terkirim', 1), ('pengumuman', 'siap', 4),
       ('kuitansi', 'terkirim', 5), ('tagihan', 'gagal', 6)]
for kind, status, uid in WAC:
    st = random.choice(students)
    insert('wa_outbox', {'created_at': f'2027-09-{random.randint(1, 29):02d} 08:00:00',
                         'user_id': uid, 'student_id': st['id'],
                         'phone': f'62{random.choice([811,812,813,856,857])}{random.randint(1000000, 9999999)}',
                         'kind': kind, 'body': f'Contoh pesan {kind} untuk {st["name"]}',
                         'status': status,
                         'sent_at': f'2027-09-29 08:05:00' if status == 'terkirim' else None})


# ================================================================
# PERPUSTAKAAN DOKUMEN — 14 dokumen kurikulum, pendirian, legal, komersial
# ================================================================
DOK = [
    ('K1', 'KOSP — Kurikulum Operasional Satuan Pendidikan', 'Kurikulum',
     'dokumen/KOSP_Kurikulum_Operasional_AlMultazam.docx', 'docx', 'kepala_sekolah,akademik,ustadzah',
     'kepala_sekolah', '11 bab + 4 lampiran: dasar hukum, struktur kurikulum, CP-TP, program tahunan, modul ajar, asesmen, pengelolaan kelas, SDM, kemitraan orang tua, evaluasi'),
    ('K2', 'ATP 32 Pekan TK A & TK B', 'Kurikulum',
     'dokumen/ATP_32_Pekan_TKA_TKB.xlsx', 'xlsx', 'kepala_sekolah,akademik,ustadzah',
     'akademik', 'Alur Tujuan Pembelajaran per pekan, 6 lembar, 19 butir kode TP, rekap ketercapaian'),
    ('K3', 'RPPH 32 Pekan TK A & TK B', 'Kurikulum',
     'dokumen/RPPH_32_Pekan_TKA_TKB_AlMultazam.docx', 'docx', 'akademik,ustadzah',
     'akademik', 'Rencana harian 32 pekan, template RPPH, rubrik BB/MB/BSH/BSB'),
    ('K4', 'Modul Toddler, TPQ & Kindergarten', 'Kurikulum',
     'dokumen/Modul_Toddler_TPQ_Kindy_AlMultazam.md', 'md', 'akademik,ustadzah',
     'akademik', 'Toddler 3 tema x 12 pertemuan, TPQ Tilawati 6 level + Tahfidz 24 bulan, Kindergarten'),
    ('K5', 'Buku Panduan Ustadzah', 'Kurikulum',
     'dokumen/Buku_Panduan_Ustadzah.docx', 'docx', 'kepala_sekolah,akademik,ustadzah',
     'kepala_sekolah', 'Rutinitas pagi, presentasi 3 tahap, bahasa yang menumbuhkan, penanganan perilaku, 30 hari pertama'),
    ('K6', 'Formulir Cetak (5 formulir)', 'Kurikulum',
     'dokumen/Formulir_Cetak_AlMultazam_Montessori.pdf', 'pdf', 'akademik,ustadzah,kepala_sekolah',
     'akademik', 'Kartu tahfidz, kartu tahsin, observasi harian, pembiasaan ibadah, rekap kelas'),
    ('K7', 'Inventaris Aparatus Montessori & Anggaran', 'Kurikulum',
     'dokumen/Inventaris_Aparatus_dan_Anggaran.xlsx', 'xlsx', 'kepala_sekolah,inventaris',
     'inventaris', '41 apparatus + media + sarpras dengan harga, rekap anggaran Rp72,5 juta'),
    ('K8', 'Poster Kalender Akademik 2027/2028', 'Kurikulum',
     'dokumen/Poster_Kalender_Akademik_2027_2028.pdf', 'pdf', 'kepala_sekolah,akademik,ustadzah',
     'akademik', 'Poster A3: 32 pekan tema, tanggal penting, alur harian, agenda orang tua'),
    ('K9', 'Silabus Ekstrakurikuler Berenang & Berkuda', 'Kurikulum',
     'dokumen/Silabus_Ekstrakurikuler_Berenang_Berkuda.docx', 'docx', 'kepala_sekolah,akademik',
     'akademik', '10 sesi berenang + 10 sesi berkuda: adab-fiqih, keselamatan, rubrik, anggaran'),
    ('K10', 'Panduan 17 Fieldtrip', 'Kurikulum',
     'dokumen/Panduan_17_Fieldtrip.docx', 'docx', 'kepala_sekolah,akademik',
     'akademik', '17 lokasi: rute, jarak, biaya, perizinan, risiko, lembar kerja anak'),
    ('K11', 'Panduan Anak Berkebutuhan Khusus (ABK)', 'Kurikulum',
     'dokumen/Panduan_Anak_Berkebutuhan_Khusus.docx', 'docx', 'kepala_sekolah,akademik,ustadzah',
     'kepala_sekolah', '7 bab + 3 lampiran: non-labeling, alur 7 tahap, akomodasi, RPI 9 komponen, kapasitas inklusi'),
    ('K12', 'Modul Pelatihan Montessori 12 Pertemuan', 'Kurikulum',
     'dokumen/Modul_Pelatihan_Montessori_12_Pertemuan.docx', 'docx', 'kepala_sekolah,hrd',
     'kepala_sekolah', '12 sesi x 90 menit selama 6 pekan, rubrik micro teaching 7 aspek, anggaran Rp6,3 juta'),
    ('K13', 'Template Laporan Keuangan Sekolah', 'Kurikulum',
     'dokumen/Template_Laporan_Keuangan_Sekolah.xlsx', 'xlsx', 'bendahara,kepala_sekolah',
     'bendahara', '11 lembar berformula: daftar siswa, SPP, penerimaan, pengeluaran, kas, rekap, anggaran vs realisasi, tunggakan'),
    ('K14', 'Rencana Bisnis 5 Tahun', 'Pendirian',
     'dokumen/Rencana_Bisnis_5_Tahun.docx', 'docx', 'kepala_sekolah',
     'kepala_sekolah', 'Proyeksi 2027/28-2031/32, 3 grafik, kebutuhan dana Rp180 juta, NPV/IRR/payback, sensitivitas, peta jalan'),
    ('P1', 'Kebijakan Privasi', 'Legal',
     'dokumen/Kebijakan_Privasi_AlMultazam.docx', 'docx', 'kepala_sekolah,akademik',
     'kepala_sekolah', '9 bagian: kategori data, dasar pemrosesan, masa simpan, hak subjek data (UU 27/2022)'),
    ('P2', 'Syarat dan Ketentuan', 'Legal',
     'dokumen/Syarat_dan_Ketentuan_AlMultazam.docx', 'docx', 'kepala_sekolah,bendahara,akademik',
     'kepala_sekolah', '9 bagian: PPDB, biaya, keterlambatan, pengunduran diri, keselamatan, sengketa'),
    ('P3', 'Daftar Biaya & Simulasi 2027/2028', 'Komersial',
     'dokumen/Daftar_Biaya_dan_Simulasi_2027_2028.xlsx', 'xlsx', 'kepala_sekolah,bendahara',
     'bendahara', '4 lembar berformula: biaya 3 program, simulasi pembayaran, beasiswa, target & titik impas'),
]
# jadwal tinjau ulang per dokumen (acuan data: 30 September 2027)
REVIEW_ON = {
    'K1': '2027-10-14', 'K3': '2027-09-20', 'K4': '2027-10-27', 'K5': '2028-01-15',
    'K7': '2027-10-05', 'K9': '2027-10-20', 'K11': '2027-11-15', 'K13': '2027-10-31',
    'P1': '2027-09-30', 'P3': '2027-07-15',
}
for kode, judul, kategori, path, jenis, audiens, pemilik, ringkas in DOK:
    insert('documents', {
        'code': kode, 'title': judul, 'category': kategori, 'file_path': path,
        'file_kind': jenis, 'audience': audiens, 'owner_role': pemilik,
        'version': '1.0', 'status': 'berlaku',
        'review_on': REVIEW_ON.get(kode, '2028-06-30'),
        'summary': ringkas, 'updated_at': '2027-01-01 08:00:00'})


# --- rincian isi dokumen (hasil ekstraksi struktur berkas asli) ---
_STRUKTUR = os.path.join(os.path.dirname(__file__), '..', 'repo_almultazam', 'dokumen', '_struktur_dokumen.json')
if not os.path.exists(_STRUKTUR):
    _STRUKTUR = os.path.join(os.path.dirname(__file__), 'db', '_struktur_dokumen.json')
if os.path.exists(_STRUKTUR):
    _struktur = json.load(open(_STRUKTUR, encoding='utf-8'))
    for kode, info in _struktur.items():
        baris = cur.execute('SELECT id FROM documents WHERE code = ?', (kode,)).fetchone()
        if not baris:
            continue
        for b in info.get('bagian', []):
            insert('document_sections', {
                'document_id': baris[0], 'seq': b['no'], 'title': b['judul'][:180],
                'detail': (b.get('detail') or '')[:400] or None,
                'ref': f"{info.get('jenis', '')} · {info.get('meta', '')}"})


# --- acuan biaya resmi (dari dokumen P3), dipakai pemeriksa konsistensi ---
_ACUAN = os.path.join(os.path.dirname(__file__), 'db', 'biaya_referensi.json')
if os.path.exists(_ACUAN):
    _acuan = json.load(open(_ACUAN, encoding='utf-8'))
    for kode, b in _acuan.get('program', {}).items():
        insert('biaya_referensi', {'code': kode, 'program_name': b['program_name'],
                                   'monthly_fee': b['monthly_fee'], 'entry_fee': b['entry_fee'],
                                   'reg_fee': b['reg_fee'], 'sumber': _acuan['sumber'],
                                   'diperiksa': _acuan['diperiksa']})

# --- bukti sosialisasi dokumen: catatan baca + riwayat tinjau ulang (v1.6.0) ---
# Tanpa contoh ini, pemeriksa dokumen selalu melaporkan "17 dokumen belum pernah
# dibaca" dan dua tinjauan yang lewat — padahal fiturnya sudah ada.
PERAN_NAMA = {r[2]: r[1] for r in USERS}
_peran_ke_id = {}
for uname, nama, role, eid, sid, phone in USERS:
    _peran_ke_id.setdefault(role, []).append(
        cur.execute('SELECT id FROM users WHERE username = ?', (uname,)).fetchone()[0])

DOK_BACA = {  # kode -> (hari setelah 1 Juli 2027, keterangan opsional)
    'K1': [2, 5, 9], 'K2': [3, 6], 'K3': [4, 7, 12, 20], 'K4': [5, 8, 15],
    'K5': [6, 9, 14, 21], 'K6': [7, 10], 'K7': [8, 16], 'K8': [9, 13, 22],
    'K9': [10, 17], 'K10': [11], 'K11': [12, 19], 'K12': [13, 24],
    'K13': [14, 18], 'K14': [15], 'P1': [16, 23], 'P2': [17, 25], 'P3': [18, 26],
}
CATATAN = ['Sudah dibaca, dipahami.', 'Perlu sosialisasi ke tim.', 'Catatan: poin biaya dicek ulang.',
           'Siap dijalankan semester ini.', None, None, None]
_acuan_tgl = d('2027-07-01')
for kode, hari in DOK_BACA.items():
    baris = cur.execute('SELECT id, audience, owner_role FROM documents WHERE code = ?',
                        (kode,)).fetchone()
    if not baris:
        continue
    did, audiens, pemilik = baris
    aud = [x.strip() for x in (audiens or '').split(',') if x.strip()]
    wajib = []
    for role in [pemilik] + aud:
        for uid in _peran_ke_id.get(role, []):
            if uid not in wajib:
                wajib.append(uid)
    if not wajib:
        wajib = [_peran_ke_id['kepala_sekolah'][0]]
    # tidak semua kewajiban dibaca (supaya halaman sosialisasi punya sisa nyata)
    jumlah = max(1, min(len(hari), round(len(wajib) * 0.55)))
    for i, uid in enumerate(wajib[:jumlah]):
        insert('document_reads', {
            'document_id': did, 'user_id': uid,
            'read_at': (_acuan_tgl + dt.timedelta(days=hari[i % len(hari)])).isoformat()
                       + ' 09:%02d:00' % (7 + i),
            'note': CATATAN[(hari[i % len(hari)] + i) % len(CATATAN)]})

# dua dokumen yang jadwal tinjau ulangnya sudah lewat: dicatat sudah ditinjau
# (versi naik 1.0 -> 1.1, jadwal berikutnya +12 bulan)
TINJAU = [
    ('K3', '2027-09-22', 'Rubrik BB/MB/BSH/BSB diselaraskan dengan asesmen 4 skala.'),
    ('P3', '2027-09-24', 'Angka SPP Kindergarten disamakan dengan P3 revisi YPI.'),
]
for kode, tgl_tinjau, catatan in TINJAU:
    baris = cur.execute('SELECT id, version, review_on FROM documents WHERE code = ?',
                        (kode,)).fetchone()
    if not baris:
        continue
    did, versi, jadwal = baris
    baru = '1.1'
    berikut = (d(jadwal) + dt.timedelta(days=365)).isoformat()
    insert('document_reviews', {
        'document_id': did, 'reviewed_at': tgl_tinjau + ' 10:30:00',
        'reviewer_id': _peran_ke_id['kepala_sekolah'][0],
        'reviewer_name': PERAN_NAMA['kepala_sekolah'],
        'version_from': versi, 'version_to': baru,
        'next_review_on': berikut, 'note': catatan})
    cur.execute('UPDATE documents SET version = ?, review_on = ? WHERE id = ?',
                (baru, berikut, did))

# wajib ganti sandi untuk satu akun contoh
cur.execute("UPDATE users SET must_change_pw = 1 WHERE username = 'ustadzah'")

# ---------- rapor naratif (modul akademik) ----------
# Sebelum v1.7.3 tabel report_cards dibiarkan kosong sehingga menu "Rapor Naratif"
# tampak rusak (0 data). Narasi disusun dengan penulis yang sama dengan aplikasi
# (server._compose_narrative) agar hasil seed = hasil tombol "Susun narasi" di aplikasi.
con.commit()
try:
    import server as _srv
    import datetime as _dt
    _term = cur.execute("SELECT id FROM terms WHERE is_active=1").fetchone()
    _term = _term[0] if _term else 1
    _kelas = [r[0] for r in cur.execute(
        "SELECT id FROM classes WHERE is_active=1 AND name IN ('Kinder A1','Kinder B1')"
        " ORDER BY name").fetchall()]
    _admin = {'id': 1, 'username': 'admin', 'role': 'super_admin'}
    for _cid in _kelas:
        _srv.rapor_generate(_cid, _term, _admin)
    # mayoritas difinalkan (tayang di kiosk & portal wali), dua dibiarkan draf
    cur.execute("UPDATE report_cards SET status='final', published_at=?",
                (str(d('2027-09-30')) + ' 16:00:00',))
    _draf = cur.execute(
        "SELECT r.id FROM report_cards r JOIN students s ON s.id=r.student_id "
        "JOIN classes c ON c.id=s.class_id WHERE c.name='Kinder B1' "
        "ORDER BY r.id DESC LIMIT 2").fetchall()
    for (_id,) in _draf:
        cur.execute("UPDATE report_cards SET status='draf', published_at=NULL WHERE id=?", (_id,))
    con.commit()
    _tot = cur.execute('SELECT COUNT(*) FROM report_cards').fetchone()[0]
    print(f'  rapor naratif  : {_tot} baris ({len(_draf)} draf, sisanya final)')
except Exception as _e:      # seeding tetap jalan bila penulis narasi berubah
    print('  ! rapor naratif dilewati:', _e)

# ---------- tanggal acuan ----------
cur.execute("UPDATE settings SET value = (SELECT MAX(date) FROM attendance) WHERE key='data_reference_date'")
con.commit()

# ---------- ringkasan ----------
print('\n=== BASIS DATA SIMS DIBANGUN ===')
for tbl in ['students', 'guardians', 'employees', 'classes', 'attendance', 'assessments',
            'report_cards',
            'tahfidz_records', 'invoices', 'payments', 'journals', 'journal_lines', 'expenses',
            'payrolls', 'items', 'stock_moves', 'assets', 'leads', 'posts',
            'books', 'book_loans', 'canteen_products', 'canteen_sales', 'wallet_txns',
            'payment_requests', 'wa_outbox']:
    n = cur.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0]
    print(f'  {tbl:<18} {n:>6}')
tb = cur.execute("SELECT SUM(total_debit) d, SUM(total_credit) c FROM journals").fetchone()
print(f'  jurnal total D={tb[0]:,} K={tb[1]:,} balance={tb[0]==tb[1]}')
con.close()
print(f'\n  Login: admin / {PW}  (juga: kepsek, bendahara, akademik, ustadzah, hrd, inventaris, orangtua)')
