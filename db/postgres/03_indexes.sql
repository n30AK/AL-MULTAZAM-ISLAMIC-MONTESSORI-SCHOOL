-- indeks
create index if not exists idx_assess_student on assessments(student_id, term_id);
create index if not exists idx_att_date on attendance(date);
create index if not exists idx_audit_created on audit_log(created_at DESC);
create index if not exists idx_expense_date on expenses(date);
create index if not exists idx_guardians_student on guardians(student_id);
create index if not exists idx_invoice_period on invoices(period);
create index if not exists idx_invoice_status on invoices(status);
create index if not exists idx_jline_account on journal_lines(account_id);
create index if not exists idx_journal_date on journals(date);
create index if not exists idx_lead_stage on leads(stage);
create index if not exists idx_payment_date on payments(date);
create index if not exists idx_students_class  on students(class_id);
create index if not exists idx_students_status on students(status);
create unique index if not exists ix_assess_unique on assessments (student_id, term_id, tp_code);
