-- 7 view

create or replace view v_student_full as
select s.id, s.nis, s.full_name, s.gender, s.birth_date, s.status,
       p.name as program, c.name as class_name, c.level,
       g_parent.full_name as parent_name, g_parent.phone as parent_phone,
       g_parent.whatsapp as parent_wa
from students s
left join programs p on p.id = s.program_id
left join classes  c on c.id = s.class_id
left join guardians g_parent on g_parent.student_id = s.id and g_parent.is_primary = 1;


create or replace view v_trial_balance as
select a.id as account_id, a.code, a.name, a.type, a.normal_balance,
       coalesce(sum(jl.debit), 0)  as total_debit,
       coalesce(sum(jl.credit), 0) as total_credit,
       case a.normal_balance
            when 'D' then coalesce(sum(jl.debit), 0) - coalesce(sum(jl.credit), 0)
            else coalesce(sum(jl.credit), 0) - coalesce(sum(jl.debit), 0)
       end as balance
from accounts a
left join journal_lines jl on jl.account_id = a.id
left join journals j on j.id = jl.journal_id and j.posted = 1
group by a.id, a.code, a.name, a.type, a.normal_balance;


create or replace view v_receivable as
select i.id, i.student_id, i.invoice_no, i.period, i.due_date, i.total, i.paid_amount,
       (i.total - i.paid_amount) as outstanding, i.status,
       s.nis, s.full_name, p.name as program,
       ((select value::date from settings where key = 'data_reference_date') - i.due_date::date)
           as days_overdue
from invoices i
join students s on s.id = i.student_id
left join programs p on p.id = s.program_id
where i.status in ('belum', 'sebagian');


create or replace view v_book_loans as
select l.id, l.book_id, l.student_id, l.loan_date, l.due_date, l.return_date,
       l.status, l.fine, l.note,
       b.code as book_code, b.title, b.author,
       s.nis, s.full_name as student_name,
       c.name as class_name,
       ((select value::date from settings where key = 'data_reference_date') - l.due_date::date)
           as days_late,
       case when l.return_date is null
             and (select value::date from settings where key = 'data_reference_date') > l.due_date::date
            then 1 else 0 end as overdue
from book_loans l
join books b on b.id = l.book_id
join students s on s.id = l.student_id
left join classes c on c.id = s.class_id;


create or replace view v_canteen_sales as
select cs.*, p.name as product_name, p.category, s.nis, s.full_name as student_name
from canteen_sales cs
join canteen_products p on p.id = cs.product_id
left join students s on s.id = cs.student_id;


create or replace view v_student_wallet as
select s.id as student_id, s.nis, s.full_name,
       coalesce((select sum(case w.kind when 'belanja' then -w.amount else w.amount end)
                 from wallet_txns w where w.student_id = s.id), 0) as balance
from students s;


create or replace view v_payment_request as
select pr.*, i.invoice_no, i.period, i.total as invoice_total,
       s.nis, s.full_name as student_name
from payment_requests pr
left join invoices i on i.id = pr.invoice_id
left join students s on s.id = pr.student_id;
