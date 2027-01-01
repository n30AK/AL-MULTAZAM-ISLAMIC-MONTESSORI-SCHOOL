-- ============================================================
-- SIMS Al-Multazam Montessori — Skema Basis Data
-- SQLite 3 / kompatibel PostgreSQL dengan sedikit penyesuaian
-- Semua nilai uang dalam RUPIAH BULAT (INTEGER)
-- ============================================================

PRAGMA foreign_keys = ON;

-- ---------- 1. IDENTITAS & KEAMANAN ----------
CREATE TABLE settings (
    key         TEXT PRIMARY KEY,
    value       TEXT,
    updated_at  TEXT DEFAULT (datetime('now'))
);

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN
                  ('super_admin','kepala_sekolah','bendahara','akademik','ustadzah','hrd','inventaris','orang_tua')),
    email         TEXT,
    phone         TEXT,
    employee_id   INTEGER,
    student_id    INTEGER,
    is_active     INTEGER DEFAULT 1,
    must_change_pw INTEGER DEFAULT 0,
    totp_secret   TEXT,
    totp_enabled  INTEGER DEFAULT 0,
    recovery_codes TEXT,
    last_login    TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    username   TEXT,
    action     TEXT NOT NULL,
    entity     TEXT,
    entity_id  INTEGER,
    detail     TEXT,
    ip         TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_audit_created ON audit_log(created_at DESC);

CREATE TABLE sessions (
    token       TEXT PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    created_at  TEXT DEFAULT (datetime('now')),
    expires_at  TEXT NOT NULL,
    ip          TEXT,
    user_agent  TEXT
);

-- ---------- 2. MASTER AKADEMIK ----------
CREATE TABLE academic_years (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,              -- 2027/2028
    start_date TEXT NOT NULL,
    end_date   TEXT NOT NULL,
    is_active  INTEGER DEFAULT 0,
    status     TEXT DEFAULT 'perencanaan'  -- perencanaan|aktif|tutup
);

CREATE TABLE terms (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    academic_year_id INTEGER NOT NULL REFERENCES academic_years(id),
    name             TEXT NOT NULL,        -- Semester 1 / 2
    start_date       TEXT NOT NULL,
    end_date         TEXT NOT NULL,
    is_active        INTEGER DEFAULT 0
);

CREATE TABLE programs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    code       TEXT UNIQUE NOT NULL,       -- TOD | TPQ | KINDY
    name       TEXT NOT NULL,
    age_min    INTEGER,
    age_max    INTEGER,
    monthly_fee INTEGER,                   -- SPP acuan
    entry_fee  INTEGER,                    -- uang pangkal
    reg_fee    INTEGER,                    -- pendaftaran
    capacity   INTEGER,
    is_active  INTEGER DEFAULT 1
);

CREATE TABLE classes (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    program_id          INTEGER NOT NULL REFERENCES programs(id),
    academic_year_id    INTEGER NOT NULL REFERENCES academic_years(id),
    name                TEXT NOT NULL,      -- Kinder A1
    level               TEXT,               -- TK A / TK B / Toddler / TPQ
    capacity            INTEGER DEFAULT 15,
    homeroom_employee_id INTEGER,
    room                TEXT,
    is_active           INTEGER DEFAULT 1
);

CREATE TABLE students (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nis            TEXT UNIQUE,
    nisn           TEXT,
    full_name      TEXT NOT NULL,
    nickname       TEXT,
    gender         TEXT CHECK (gender IN ('L','P')),
    birth_place    TEXT,
    birth_date     TEXT,
    religion       TEXT DEFAULT 'Islam',
    blood_type     TEXT,
    allergies      TEXT,
    address        TEXT,
    program_id     INTEGER REFERENCES programs(id),
    class_id       INTEGER REFERENCES classes(id),
    entry_year_id  INTEGER REFERENCES academic_years(id),
    entry_date     TEXT,
    status         TEXT DEFAULT 'aktif'
                   CHECK (status IN ('calon','aktif','cuti','lulus','keluar','nonaktif')),
    sibling_count  INTEGER DEFAULT 0,
    scholarship_pct INTEGER DEFAULT 0,
    photo          TEXT,
    notes          TEXT,
    created_at     TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_students_status ON students(status);
CREATE INDEX idx_students_class  ON students(class_id);

CREATE TABLE guardians (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id   INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    relation     TEXT NOT NULL,             -- Ayah | Ibu | Wali
    full_name    TEXT NOT NULL,
    nik          TEXT,
    occupation   TEXT,
    company      TEXT,
    phone        TEXT,
    whatsapp     TEXT,
    email        TEXT,
    address      TEXT,
    is_primary   INTEGER DEFAULT 0,
    is_billing   INTEGER DEFAULT 0
);
CREATE INDEX idx_guardians_student ON guardians(student_id);

CREATE TABLE employees (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    nip              TEXT UNIQUE,
    full_name        TEXT NOT NULL,
    nickname         TEXT,
    gender           TEXT CHECK (gender IN ('L','P')),
    birth_place      TEXT,
    birth_date       TEXT,
    nik              TEXT,
    npwp             TEXT,
    religion         TEXT DEFAULT 'Islam',
    address          TEXT,
    phone            TEXT,
    email            TEXT,
    position         TEXT NOT NULL,          -- Kepala Sekolah, Ustadzah Kelas, ...
    department       TEXT,                   -- Akademik | Keuangan | Umum
    employment_type  TEXT DEFAULT 'tetap'
                     CHECK (employment_type IN ('tetap','kontrak','harian','magang','relawan')),
    join_date        TEXT,
    end_date         TEXT,
    education        TEXT,
    major            TEXT,
    certifications   TEXT,                   -- JSON array
    basic_salary     INTEGER DEFAULT 0,
    allowance_role   INTEGER DEFAULT 0,
    allowance_transport INTEGER DEFAULT 0,
    allowance_meal   INTEGER DEFAULT 0,
    bpjs_kes_no      TEXT,
    bpjs_tk_no       TEXT,
    bank_name        TEXT,
    bank_account     TEXT,
    status           TEXT DEFAULT 'aktif'
                     CHECK (status IN ('aktif','cuti','berhenti','nonaktif')),
    created_at       TEXT DEFAULT (datetime('now'))
);

CREATE TABLE teacher_skills (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    skill       TEXT NOT NULL,             -- Practical Life, Sensorial, Tahsin, ...
    level       TEXT,                      -- dasar|terampil|mahir
    certified   INTEGER DEFAULT 0,
    cert_year   INTEGER
);

CREATE TABLE subjects (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    code    TEXT UNIQUE NOT NULL,
    name    TEXT NOT NULL,
    area    TEXT,                          -- 5 area Montessori / 8 Stars
    kind    TEXT DEFAULT 'akademik'        -- akademik|keislaman|karakter|keterampilan
);

CREATE TABLE learning_objectives (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    code     TEXT UNIQUE NOT NULL,         -- NABP.1, JD.3, DLM.4
    name     TEXT NOT NULL,
    domain   TEXT,                          -- NABP | JD | DLM
    level    TEXT                           -- TK A | TK B
);

-- ---------- 3. AKADEMIK OPERASIONAL ----------
CREATE TABLE lesson_plans (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id    INTEGER NOT NULL REFERENCES classes(id),
    term_id     INTEGER REFERENCES terms(id),
    week_no     INTEGER NOT NULL,
    theme       TEXT,
    sub_theme   TEXT,
    date_start  TEXT,
    date_end    TEXT,
    tp_codes    TEXT,
    opening     TEXT,
    core_activity TEXT,
    closing     TEXT,
    media       TEXT,
    assessment_plan TEXT,
    status      TEXT DEFAULT 'draf' CHECK (status IN ('draf','review','disetujui')),
    created_by  INTEGER REFERENCES employees(id)
);

CREATE TABLE attendance (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    date        TEXT NOT NULL,
    status      TEXT NOT NULL CHECK (status IN ('H','S','I','A','L')),
    check_in    TEXT,
    check_out   TEXT,
    note        TEXT,
    recorded_by INTEGER REFERENCES employees(id),
    created_at  TEXT DEFAULT (datetime('now')),
    UNIQUE (student_id, date)
);
CREATE INDEX idx_att_date ON attendance(date);

CREATE TABLE assessments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    term_id     INTEGER NOT NULL REFERENCES terms(id),
    tp_code     TEXT NOT NULL,
    scale       TEXT NOT NULL CHECK (scale IN ('BB','MB','BSH','BSB')),
    evidence    TEXT,
    assessed_by INTEGER REFERENCES employees(id),
    assessed_on TEXT DEFAULT (date('now'))
);
CREATE INDEX idx_assess_student ON assessments(student_id, term_id);

CREATE TABLE tahfidz_records (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    date        TEXT NOT NULL,
    kind        TEXT DEFAULT 'tahfidz' CHECK (kind IN ('tahfidz','tahsin','murajaah')),
    surah       TEXT,
    ayah_from   INTEGER,
    ayah_to     INTEGER,
    juz         INTEGER,
    fluency     TEXT,                       -- lancar | terbata | perlu diulang
    tajwid      TEXT,
    score       INTEGER,
    note        TEXT,
    teacher_id  INTEGER REFERENCES employees(id),
    parent_notified INTEGER DEFAULT 0
);

CREATE TABLE report_cards (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    term_id     INTEGER NOT NULL REFERENCES terms(id),
    narrative   TEXT,
    strengths   TEXT,
    growth_areas TEXT,
    attendance_h INTEGER, attendance_s INTEGER, attendance_i INTEGER, attendance_a INTEGER,
    final_note  TEXT,
    status      TEXT DEFAULT 'draf' CHECK (status IN ('draf','final','terkirim')),
    published_at TEXT,
    UNIQUE (student_id, term_id)
);

-- ---------- 4. KEUANGAN & AKUNTANSI ----------
CREATE TABLE accounts (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    code           TEXT UNIQUE NOT NULL,
    name           TEXT NOT NULL,
    type           TEXT NOT NULL CHECK (type IN ('aset','kewajiban','ekuitas','pendapatan','beban')),
    subtype        TEXT,
    normal_balance TEXT NOT NULL CHECK (normal_balance IN ('D','K')),
    parent_code    TEXT,
    is_active      INTEGER DEFAULT 1
);

CREATE TABLE journals (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    journal_no  TEXT UNIQUE NOT NULL,
    date        TEXT NOT NULL,
    description TEXT NOT NULL,
    source      TEXT,                        -- SPP | PAYROLL | PURCHASE | MANUAL | DEPRECIATION
    ref_table   TEXT,
    ref_id      INTEGER,
    total_debit INTEGER NOT NULL DEFAULT 0,
    total_credit INTEGER NOT NULL DEFAULT 0,
    posted      INTEGER DEFAULT 1,
    created_by  INTEGER REFERENCES users(id),
    created_at  TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_journal_date ON journals(date);

CREATE TABLE journal_lines (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    journal_id INTEGER NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    debit      INTEGER DEFAULT 0,
    credit     INTEGER DEFAULT 0,
    memo       TEXT
);
CREATE INDEX idx_jline_account ON journal_lines(account_id);

CREATE TABLE invoices (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no   TEXT UNIQUE NOT NULL,
    student_id   INTEGER NOT NULL REFERENCES students(id),
    term_id      INTEGER REFERENCES terms(id),
    period       TEXT NOT NULL,              -- 2027-07
    due_date     TEXT NOT NULL,
    description  TEXT,
    amount       INTEGER NOT NULL,
    discount     INTEGER DEFAULT 0,
    total        INTEGER NOT NULL,
    paid_amount  INTEGER DEFAULT 0,
    status       TEXT DEFAULT 'belum'
                 CHECK (status IN ('belum','sebagian','lunas','batal')),
    created_at   TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_invoice_status ON invoices(status);
CREATE INDEX idx_invoice_period ON invoices(period);

CREATE TABLE payments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_no  TEXT UNIQUE NOT NULL,
    invoice_id  INTEGER REFERENCES invoices(id),
    student_id  INTEGER NOT NULL REFERENCES students(id),
    date        TEXT NOT NULL,
    amount      INTEGER NOT NULL,
    method      TEXT DEFAULT 'transfer' CHECK (method IN ('tunai','transfer','qris','va','lainnya')),
    bank        TEXT,
    reference   TEXT,
    received_by INTEGER REFERENCES users(id),
    note        TEXT,
    created_at  TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_payment_date ON payments(date);

CREATE TABLE vendors (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL,
    category TEXT,
    contact  TEXT,
    phone    TEXT,
    email    TEXT,
    address  TEXT,
    npwp     TEXT,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE expenses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    voucher_no   TEXT UNIQUE NOT NULL,
    date         TEXT NOT NULL,
    account_id   INTEGER NOT NULL REFERENCES accounts(id),
    amount       INTEGER NOT NULL,
    description  TEXT NOT NULL,
    vendor_id    INTEGER REFERENCES vendors(id),
    payment_method TEXT,
    status       TEXT DEFAULT 'draft'
                 CHECK (status IN ('draft','diajukan','disetujui','dibayar','void')),
    requested_by INTEGER REFERENCES users(id),
    approved_by  INTEGER REFERENCES users(id),
    approved_at  TEXT,
    attachment   TEXT,
    created_at   TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_expense_date ON expenses(date);

CREATE TABLE budgets (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    academic_year_id INTEGER NOT NULL REFERENCES academic_years(id),
    amount    INTEGER NOT NULL,
    note      TEXT,
    UNIQUE (account_id, academic_year_id)
);

-- ---------- 5. HRD & PAYROLL ----------
CREATE TABLE employee_attendance (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id  INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    date         TEXT NOT NULL,
    status       TEXT NOT NULL CHECK (status IN ('H','S','I','A','C')), -- C=cuti
    check_in     TEXT,
    check_out    TEXT,
    late_minutes INTEGER DEFAULT 0,
    overtime_min INTEGER DEFAULT 0,
    note         TEXT,
    UNIQUE (employee_id, date)
);

CREATE TABLE leave_requests (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    type        TEXT NOT NULL,              -- tahunan|sakit|melahirkan|izin|penting
    date_start  TEXT NOT NULL,
    date_end    TEXT NOT NULL,
    days        INTEGER NOT NULL,
    reason      TEXT,
    status      TEXT DEFAULT 'diajukan'
                CHECK (status IN ('diajukan','disetujui','ditolak','dibatalkan')),
    approved_by INTEGER REFERENCES employees(id),
    decided_at  TEXT,
    created_at  TEXT DEFAULT (datetime('now'))
);

CREATE TABLE payroll_components (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    code     TEXT UNIQUE NOT NULL,
    name     TEXT NOT NULL,
    type     TEXT NOT NULL CHECK (type IN ('tunjangan','potongan','penerimaan')),
    formula  TEXT,
    is_fixed INTEGER DEFAULT 1,
    taxable  INTEGER DEFAULT 1,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE payrolls (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    payroll_no    TEXT UNIQUE NOT NULL,
    period        TEXT NOT NULL,            -- 2027-07
    employee_id   INTEGER NOT NULL REFERENCES employees(id),
    basic         INTEGER NOT NULL DEFAULT 0,
    allowance_role INTEGER DEFAULT 0,
    allowance_transport INTEGER DEFAULT 0,
    allowance_meal INTEGER DEFAULT 0,
    allowance_other INTEGER DEFAULT 0,
    gross         INTEGER NOT NULL DEFAULT 0,
    deduction_bpjs_kes INTEGER DEFAULT 0,
    deduction_bpjs_tk  INTEGER DEFAULT 0,
    deduction_pph21    INTEGER DEFAULT 0,
    deduction_absence  INTEGER DEFAULT 0,
    deduction_other    INTEGER DEFAULT 0,
    total_deduction INTEGER DEFAULT 0,
    net           INTEGER NOT NULL DEFAULT 0,
    employer_bpjs INTEGER DEFAULT 0,
    status        TEXT DEFAULT 'draft'
                  CHECK (status IN ('draft','disetujui','dibayar','void')),
    paid_date     TEXT,
    approved_by   INTEGER REFERENCES users(id),
    created_at    TEXT DEFAULT (datetime('now')),
    UNIQUE (period, employee_id)
);

CREATE TABLE employee_kpi (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    term_id     INTEGER REFERENCES terms(id),
    aspect      TEXT NOT NULL,              -- Presentasi apparatus, Kedisiplinan, ...
    weight      INTEGER DEFAULT 10,
    score       REAL,
    note        TEXT,
    assessed_by INTEGER REFERENCES employees(id)
);

-- ---------- 6. INVENTARIS & ASET ----------
CREATE TABLE item_categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    kind TEXT DEFAULT 'habis_pakai' CHECK (kind IN ('habis_pakai','aset','buku','media'))
);

CREATE TABLE items (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    sku          TEXT UNIQUE NOT NULL,
    name         TEXT NOT NULL,
    category_id  INTEGER REFERENCES item_categories(id),
    unit         TEXT DEFAULT 'pcs',
    min_stock    INTEGER DEFAULT 0,
    current_stock INTEGER DEFAULT 0,
    unit_cost    INTEGER DEFAULT 0,
    location     TEXT,
    is_active    INTEGER DEFAULT 1
);

CREATE TABLE stock_moves (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id   INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    date      TEXT NOT NULL,
    type      TEXT NOT NULL CHECK (type IN ('masuk','keluar','penyesuaian')),
    qty       INTEGER NOT NULL,
    unit_cost INTEGER DEFAULT 0,
    ref       TEXT,
    note      TEXT,
    user_id   INTEGER REFERENCES users(id),
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE assets (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_no        TEXT UNIQUE NOT NULL,
    name            TEXT NOT NULL,
    category        TEXT,                  -- apparatus|elektronik|furnitur|kendaraan|gedung
    location        TEXT,
    acquisition_date TEXT,
    acquisition_cost INTEGER DEFAULT 0,
    useful_life_years INTEGER DEFAULT 5,
    salvage_value   INTEGER DEFAULT 0,
    accumulated_dep INTEGER DEFAULT 0,
    condition       TEXT DEFAULT 'baik' CHECK (condition IN ('baik','rusak_ringan','rusak_berat','dihapus')),
    assigned_to     INTEGER REFERENCES employees(id),
    vendor_id       INTEGER REFERENCES vendors(id),
    warranty_until  TEXT,
    note            TEXT
);

-- ---------- 7. CRM / PPDB ----------
CREATE TABLE leads (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    reg_no         TEXT UNIQUE NOT NULL,
    child_name     TEXT NOT NULL,
    child_birth_date TEXT,
    child_gender   TEXT,
    parent_name    TEXT NOT NULL,
    relation       TEXT DEFAULT 'Ayah',
    phone          TEXT NOT NULL,
    whatsapp       TEXT,
    email          TEXT,
    address        TEXT,
    source         TEXT,                   -- instagram|wa|referral|walkin|google|brosur
    program_id     INTEGER REFERENCES programs(id),
    academic_year_id INTEGER REFERENCES academic_years(id),
    stage          TEXT DEFAULT 'baru'
                   CHECK (stage IN ('baru','dihubungi','survei','trial','mendaftar','daftar_ulang','murid','batal','dingin')),
    score          INTEGER DEFAULT 0,
    owner_id       INTEGER REFERENCES users(id),
    next_action    TEXT,
    next_action_date TEXT,
    lost_reason    TEXT,
    converted_student_id INTEGER REFERENCES students(id),
    created_at     TEXT DEFAULT (datetime('now')),
    updated_at     TEXT DEFAULT (datetime('now'))
);
CREATE INDEX idx_lead_stage ON leads(stage);

CREATE TABLE lead_activities (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id   INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    date      TEXT NOT NULL,
    channel   TEXT,                        -- telepon|whatsapp|kunjungan|email
    summary   TEXT,
    outcome   TEXT,
    next_action TEXT,
    user_id   INTEGER REFERENCES users(id)
);

CREATE TABLE campaigns (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    channel    TEXT,
    date_start TEXT,
    date_end   TEXT,
    budget     INTEGER DEFAULT 0,
    spend      INTEGER DEFAULT 0,
    leads_count INTEGER DEFAULT 0,
    conversions INTEGER DEFAULT 0,
    status     TEXT DEFAULT 'berjalan'
);

-- ---------- 8. CMS & KOMUNIKASI ----------
CREATE TABLE posts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    slug         TEXT UNIQUE NOT NULL,
    title        TEXT NOT NULL,
    excerpt      TEXT,
    body         TEXT,
    category     TEXT,
    tags         TEXT,
    status       TEXT DEFAULT 'draf' CHECK (status IN ('draf','review','terbit','arsip')),
    author_id    INTEGER REFERENCES users(id),
    views        INTEGER DEFAULT 0,
    published_at TEXT,
    created_at   TEXT DEFAULT (datetime('now'))
);

CREATE TABLE pages (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    slug      TEXT UNIQUE NOT NULL,
    title     TEXT NOT NULL,
    body      TEXT,
    status    TEXT DEFAULT 'draf' CHECK (status IN ('draf','terbit','arsip')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE announcements (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    body       TEXT NOT NULL,
    audience   TEXT DEFAULT 'semua'
               CHECK (audience IN ('semua','orang_tua','pegawai','kelas')),
    class_id   INTEGER REFERENCES classes(id),
    channel    TEXT DEFAULT 'portal',      -- portal|wa|email
    publish_at TEXT,
    expire_at  TEXT,
    author_id  INTEGER REFERENCES users(id),
    status     TEXT DEFAULT 'draf'
);

CREATE TABLE message_templates (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    code    TEXT UNIQUE NOT NULL,
    name    TEXT NOT NULL,
    channel TEXT DEFAULT 'wa',
    body    TEXT NOT NULL
);

CREATE TABLE events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    type        TEXT,                      -- fieldtrip|ekskul|asesmen|libur|rapat|ppdb
    date_start  TEXT NOT NULL,
    date_end    TEXT,
    location    TEXT,
    description TEXT,
    audience    TEXT,
    class_id    INTEGER REFERENCES classes(id),
    cost_per_student INTEGER DEFAULT 0,
    status      TEXT DEFAULT 'rencana'
);

-- ---------- 9. ALUR PERSETUJUAN ----------
CREATE TABLE approvals (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    module       TEXT NOT NULL,            -- expense|payroll|leave|procurement
    ref_id       INTEGER NOT NULL,
    amount       INTEGER DEFAULT 0,
    title        TEXT,
    requested_by INTEGER REFERENCES users(id),
    requested_at TEXT DEFAULT (datetime('now')),
    status       TEXT DEFAULT 'menunggu'
                 CHECK (status IN ('menunggu','disetujui','ditolak','dibatalkan')),
    approver_id  INTEGER REFERENCES users(id),
    decided_at   TEXT,
    note         TEXT
);

-- ---------- 10. PANDANGAN (VIEW) PELAPORAN ----------
CREATE VIEW v_student_full AS
SELECT s.id, s.nis, s.full_name, s.gender, s.birth_date, s.status,
       p.name AS program, c.name AS class_name, c.level,
       g_parent.full_name AS parent_name, g_parent.phone AS parent_phone,
       g_parent.whatsapp AS parent_wa
FROM students s
LEFT JOIN programs p ON p.id = s.program_id
LEFT JOIN classes  c ON c.id = s.class_id
LEFT JOIN guardians g_parent ON g_parent.student_id = s.id AND g_parent.is_primary = 1;

CREATE VIEW v_trial_balance AS
SELECT a.id AS account_id, a.code, a.name, a.type, a.normal_balance,
       COALESCE(SUM(jl.debit),0)  AS total_debit,
       COALESCE(SUM(jl.credit),0) AS total_credit,
       CASE a.normal_balance
            WHEN 'D' THEN COALESCE(SUM(jl.debit),0) - COALESCE(SUM(jl.credit),0)
            ELSE COALESCE(SUM(jl.credit),0) - COALESCE(SUM(jl.debit),0)
       END AS balance
FROM accounts a
LEFT JOIN journal_lines jl ON jl.account_id = a.id
LEFT JOIN journals j ON j.id = jl.journal_id AND j.posted = 1
GROUP BY a.id;

CREATE VIEW v_receivable AS
SELECT i.id, i.student_id, i.invoice_no, i.period, i.due_date, i.total, i.paid_amount,
       (i.total - i.paid_amount) AS outstanding, i.status,
       s.nis, s.full_name, p.name AS program,
       CAST(julianday((SELECT value FROM settings WHERE key='data_reference_date'))
            - julianday(i.due_date) AS INTEGER) AS days_overdue
FROM invoices i
JOIN students s ON s.id = i.student_id
LEFT JOIN programs p ON p.id = s.program_id
WHERE i.status IN ('belum','sebagian');


-- ================================================================
-- 11. PERPUSTAKAAN
-- ================================================================
CREATE TABLE books (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    code      TEXT UNIQUE NOT NULL,
    title     TEXT NOT NULL,
    author    TEXT,
    category  TEXT,
    isbn      TEXT,
    year      INTEGER,
    copies    INTEGER DEFAULT 1,
    available INTEGER DEFAULT 1,
    shelf     TEXT,
    note      TEXT
);

CREATE TABLE book_loans (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id     INTEGER NOT NULL REFERENCES books(id),
    student_id  INTEGER NOT NULL REFERENCES students(id),
    loan_date   TEXT NOT NULL,
    due_date    TEXT NOT NULL,
    return_date TEXT,
    status      TEXT DEFAULT 'dipinjam'
                CHECK (status IN ('dipinjam','kembali','hilang')),
    fine        INTEGER DEFAULT 0,
    note        TEXT
);

-- ================================================================
-- 12. KANTIN DAN SALDO MURID
-- ================================================================
CREATE TABLE canteen_products (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    code      TEXT UNIQUE NOT NULL,
    name      TEXT NOT NULL,
    category  TEXT,
    price     INTEGER NOT NULL,
    stock     INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE canteen_sales (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_no    TEXT UNIQUE NOT NULL,
    date       TEXT NOT NULL,
    student_id INTEGER REFERENCES students(id),
    product_id INTEGER NOT NULL REFERENCES canteen_products(id),
    qty        INTEGER DEFAULT 1,
    unit_price INTEGER NOT NULL,
    total      INTEGER NOT NULL,
    method     TEXT DEFAULT 'tunai' CHECK (method IN ('tunai','saldo')),
    seller_id  INTEGER REFERENCES users(id),
    note       TEXT
);

CREATE TABLE wallet_txns (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id),
    date       TEXT NOT NULL,
    kind       TEXT NOT NULL CHECK (kind IN ('topup','belanja','koreksi')),
    amount     INTEGER NOT NULL,
    note       TEXT,
    ref_id     INTEGER
);

-- ================================================================
-- 13. PEMBAYARAN DARING (halaman publik tanpa login)
-- ================================================================
CREATE TABLE payment_requests (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id  INTEGER REFERENCES invoices(id),
    student_id  INTEGER REFERENCES students(id),
    amount      INTEGER NOT NULL,
    method      TEXT DEFAULT 'transfer',
    sender_name TEXT,
    phone       TEXT,
    note        TEXT,
    proof       TEXT,
    status      TEXT DEFAULT 'menunggu'
                CHECK (status IN ('menunggu','diverifikasi','ditolak')),
    token       TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    verified_by INTEGER REFERENCES users(id),
    verified_at TEXT,
    payment_id  INTEGER REFERENCES payments(id),
    pg_provider TEXT,
    pg_ref      TEXT,
    qr_string   TEXT,
    paid_at     TEXT
);

CREATE TABLE job_runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    status      TEXT DEFAULT 'jalan' CHECK (status IN ('jalan','sukses','gagal')),
    detail      TEXT
);


-- ================================================================
-- 15. PERPUSTAKAAN DOKUMEN (kurikulum, SOP, legal, komersial)
-- ================================================================
CREATE TABLE documents (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,          -- K1, K2, ... P1, M1
    title       TEXT NOT NULL,
    category    TEXT,                          -- Kurikulum / Pendirian / Pemasaran / Legal / Komersial
    file_path   TEXT,                          -- lokasi berkas di repo (dokumen/...)
    file_kind   TEXT,                          -- docx / xlsx / pdf / md / html
    audience    TEXT,                          -- peran yang berhak membaca (dipisah koma)
    owner_role  TEXT,                          -- pemilik/penanggung jawab dokumen
    version     TEXT DEFAULT '1.0',
    status      TEXT DEFAULT 'berlaku' CHECK (status IN ('draf','berlaku','arsip')),
    review_on   TEXT,                          -- tanggal tinjau ulang berikutnya
    summary     TEXT,
    updated_at  TEXT
);

CREATE TABLE document_reads (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    read_at     TEXT NOT NULL,
    note        TEXT
);

CREATE TABLE biaya_referensi (
    code         TEXT PRIMARY KEY,            -- kode program (TOD/TPQ/KINDY)
    program_name TEXT NOT NULL,               -- nama program pada dokumen P3
    monthly_fee  INTEGER,
    entry_fee    INTEGER,
    reg_fee      INTEGER,
    sumber       TEXT,                        -- berkas asal angka acuan
    diperiksa    TEXT
);

CREATE TABLE document_sections (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    seq         INTEGER NOT NULL,              -- urutan bagian dalam dokumen
    title       TEXT NOT NULL,                 -- nama bab / lembar / sesi
    detail      TEXT,                          -- isi ringkas bagian itu
    ref         TEXT,                          -- rujukan halaman / pekan / lembar
    UNIQUE (document_id, seq)
);

-- riwayat tindak lanjut tinjauan dokumen (menutup lingkaran pengingat WA)
CREATE TABLE document_reviews (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id    INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    reviewed_at    TEXT NOT NULL,
    reviewer_id    INTEGER REFERENCES users(id),
    reviewer_name  TEXT,
    version_from   TEXT,
    version_to     TEXT,
    next_review_on TEXT,
    note           TEXT
);

-- kode sekali pakai: portal wali → kiosk (tanpa mengetik NIS di layar umum)
CREATE TABLE kiosk_codes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    code       TEXT NOT NULL UNIQUE,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used_at    TEXT
);

CREATE UNIQUE INDEX ix_document_reads_unique ON document_reads (document_id, user_id);
CREATE INDEX ix_kiosk_codes_code ON kiosk_codes (code);
CREATE INDEX ix_document_reviews_doc ON document_reviews (document_id, reviewed_at DESC);
CREATE INDEX ix_document_sections_doc ON document_sections (document_id, seq);
CREATE INDEX ix_documents_category ON documents (category);

CREATE UNIQUE INDEX ix_assess_unique ON assessments (student_id, term_id, tp_code);

-- ================================================================
-- 14. NOTIFIKASI WHATSAPP DAN LOG IMPOR
-- ================================================================
CREATE TABLE wa_outbox (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT DEFAULT (datetime('now')),
    user_id    INTEGER REFERENCES users(id),
    student_id INTEGER REFERENCES students(id),
    phone      TEXT,
    kind       TEXT,
    body       TEXT,
    status     TEXT DEFAULT 'siap' CHECK (status IN ('siap','terkirim','gagal')),
    sent_at    TEXT,
    ref_table  TEXT,
    ref_id     INTEGER,
    provider   TEXT,
    attempts   INTEGER DEFAULT 0,
    last_error TEXT
);

CREATE TABLE import_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT DEFAULT (datetime('now')),
    user_id    INTEGER REFERENCES users(id),
    resource   TEXT,
    filename   TEXT,
    total      INTEGER,
    created    INTEGER,
    failed     INTEGER,
    note       TEXT
);

-- ---------- pandangan tambahan ----------
CREATE VIEW v_book_loans AS
SELECT l.id, l.book_id, l.student_id, l.loan_date, l.due_date, l.return_date,
       l.status, l.fine, l.note,
       b.code AS book_code, b.title, b.author,
       s.nis, s.full_name AS student_name,
       c.name AS class_name,
       CAST(julianday((SELECT value FROM settings WHERE key='data_reference_date'))
            - julianday(l.due_date) AS INTEGER) AS days_late,
       CASE WHEN l.return_date IS NULL
             AND julianday((SELECT value FROM settings WHERE key='data_reference_date'))
                 > julianday(l.due_date) THEN 1 ELSE 0 END AS overdue
FROM book_loans l
JOIN books b ON b.id = l.book_id
JOIN students s ON s.id = l.student_id
LEFT JOIN classes c ON c.id = s.class_id;

CREATE VIEW v_canteen_sales AS
SELECT cs.*, p.name AS product_name, p.category, s.nis, s.full_name AS student_name
FROM canteen_sales cs
JOIN canteen_products p ON p.id = cs.product_id
LEFT JOIN students s ON s.id = cs.student_id;

CREATE VIEW v_student_wallet AS
SELECT s.id AS student_id, s.nis, s.full_name,
       COALESCE((SELECT SUM(CASE w.kind WHEN 'belanja' THEN -w.amount ELSE w.amount END)
                 FROM wallet_txns w WHERE w.student_id = s.id), 0) AS balance
FROM students s;

CREATE VIEW v_payment_request AS
SELECT pr.*, i.invoice_no, i.period, i.total AS invoice_total,
       s.nis, s.full_name AS student_name
FROM payment_requests pr
LEFT JOIN invoices i ON i.id = pr.invoice_id
LEFT JOIN students s ON s.id = pr.student_id;
