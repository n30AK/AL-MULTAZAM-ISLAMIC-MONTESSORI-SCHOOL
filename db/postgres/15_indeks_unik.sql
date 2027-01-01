-- ============================================================
-- 15 — Indeks unik yang hilang di cermin PostgreSQL (v1.5.1)
--
-- LATAR: `schema.sql` (SQLite) memakai UNIQUE tingkat tabel/kolom
-- (mis. students.nis, report_cards(student_id, term_id),
-- message_templates.code). Cermin PostgreSQL dibangkitkan lewat
-- `gen_pg.py` yang membaca `pragma table_info` — dan pragma itu
-- TIDAK membawa CONSTRAINT UNIQUE. Akibatnya di Supabase:
--
--   * rapor massal gagal: `INSERT ... ON CONFLICT (student_id, term_id)`
--     ditolak 42P10 "no unique or exclusion constraint matching…";
--   * keunikan NIS, nomor kuitansi, kode akun, kode templat tidak
--     dijaga basis data (data ganda bisa lolos diam-diam).
--
-- Berkas ini menambahkan indeks unik tersebut. Setiap indeks dibuat
-- di dalam blok penjaga: bila ada data ganda, indeks itu DILEWATI
-- (bukan menggagalkan seluruh skrip) dan penyebabnya dicatat di
-- tabel laporan `_laporan_indeks_unik` yang ditampilkan di akhir.
--
-- Idempoten: aman dijalankan berulang.
-- Setelah ini, `gen_pg.py` v1.5.1 juga ikut membangkitkan indeks unik,
-- jadi instalasi baru tidak perlu berkas ini lagi.
-- ============================================================

drop table if exists _laporan_indeks_unik;
create table _laporan_indeks_unik (
    indeks     text,
    tabel      text,
    kolom      text,
    hasil      text,
    keterangan text
);

do $$
declare
    r record;
begin
    for r in
        select * from (values
            ('ux_accounts_code', 'create unique index if not exists ux_accounts_code on accounts (code)', 'accounts', 'code'),
            ('ux_employees_nip', 'create unique index if not exists ux_employees_nip on employees (nip)', 'employees', 'nip'),
            ('ux_invoices_invoice_no', 'create unique index if not exists ux_invoices_invoice_no on invoices (invoice_no)', 'invoices', 'invoice_no'),
            ('ux_journals_journal_no', 'create unique index if not exists ux_journals_journal_no on journals (journal_no)', 'journals', 'journal_no'),
            ('ux_message_templates_code', 'create unique index if not exists ux_message_templates_code on message_templates (code)', 'message_templates', 'code'),
            ('ux_payments_receipt_no', 'create unique index if not exists ux_payments_receipt_no on payments (receipt_no)', 'payments', 'receipt_no'),
            ('ux_report_cards_student_id_term_id', 'create unique index if not exists ux_report_cards_student_id_term_id on report_cards (student_id, term_id)', 'report_cards', 'student_id, term_id'),
            ('ux_students_nis', 'create unique index if not exists ux_students_nis on students (nis)', 'students', 'nis'),
            ('ux_users_username', 'create unique index if not exists ux_users_username on users (username)', 'users', 'username'),
            ('ux_assets_asset_no', 'create unique index if not exists ux_assets_asset_no on assets (asset_no)', 'assets', 'asset_no'),
            ('ux_attendance_student_id_date', 'create unique index if not exists ux_attendance_student_id_date on attendance (student_id, date)', 'attendance', 'student_id, date'),
            ('ux_books_code', 'create unique index if not exists ux_books_code on books (code)', 'books', 'code'),
            ('ux_budgets_account_id_academic_year_id', 'create unique index if not exists ux_budgets_account_id_academic_year_id on budgets (account_id, academic_year_id)', 'budgets', 'account_id, academic_year_id'),
            ('ux_canteen_products_code', 'create unique index if not exists ux_canteen_products_code on canteen_products (code)', 'canteen_products', 'code'),
            ('ux_canteen_sales_sale_no', 'create unique index if not exists ux_canteen_sales_sale_no on canteen_sales (sale_no)', 'canteen_sales', 'sale_no'),
            ('ux_document_sections_document_id_seq', 'create unique index if not exists ux_document_sections_document_id_seq on document_sections (document_id, seq)', 'document_sections', 'document_id, seq'),
            ('ux_documents_code', 'create unique index if not exists ux_documents_code on documents (code)', 'documents', 'code'),
            ('ux_employee_attendance_employee_id_date', 'create unique index if not exists ux_employee_attendance_employee_id_date on employee_attendance (employee_id, date)', 'employee_attendance', 'employee_id, date'),
            ('ux_expenses_voucher_no', 'create unique index if not exists ux_expenses_voucher_no on expenses (voucher_no)', 'expenses', 'voucher_no'),
            ('ux_items_sku', 'create unique index if not exists ux_items_sku on items (sku)', 'items', 'sku'),
            ('ux_leads_reg_no', 'create unique index if not exists ux_leads_reg_no on leads (reg_no)', 'leads', 'reg_no'),
            ('ux_learning_objectives_code', 'create unique index if not exists ux_learning_objectives_code on learning_objectives (code)', 'learning_objectives', 'code'),
            ('ux_pages_slug', 'create unique index if not exists ux_pages_slug on pages (slug)', 'pages', 'slug'),
            ('ux_payroll_components_code', 'create unique index if not exists ux_payroll_components_code on payroll_components (code)', 'payroll_components', 'code'),
            ('ux_payrolls_period_employee_id', 'create unique index if not exists ux_payrolls_period_employee_id on payrolls (period, employee_id)', 'payrolls', 'period, employee_id'),
            ('ux_payrolls_payroll_no', 'create unique index if not exists ux_payrolls_payroll_no on payrolls (payroll_no)', 'payrolls', 'payroll_no'),
            ('ux_posts_slug', 'create unique index if not exists ux_posts_slug on posts (slug)', 'posts', 'slug'),
            ('ux_programs_code', 'create unique index if not exists ux_programs_code on programs (code)', 'programs', 'code'),
            ('ux_subjects_code', 'create unique index if not exists ux_subjects_code on subjects (code)', 'subjects', 'code')
        ) as v(indeks, ddl, tabel, kolom)
    loop
        begin
            execute r.ddl;
            insert into _laporan_indeks_unik values (r.indeks, r.tabel, r.kolom, 'ok', null);
        exception when others then
            insert into _laporan_indeks_unik values (r.indeks, r.tabel, r.kolom, 'gagal', sqlerrm);
        end;
    end loop;
end $$;

-- Laporan: semua baris harus 'ok'. Bila ada 'gagal' (biasanya karena data ganda),
-- bersihkan duplikatnya lalu jalankan ulang berkas ini. Contoh pemeriksa:
--   select nis, count(*) from students group by nis having count(*) > 1;
--   select student_id, term_id, count(*) from report_cards
--    group by 1,2 having count(*) > 1;
select indeks, tabel, kolom, hasil, keterangan
  from _laporan_indeks_unik
 order by (hasil = 'ok'), indeks;
