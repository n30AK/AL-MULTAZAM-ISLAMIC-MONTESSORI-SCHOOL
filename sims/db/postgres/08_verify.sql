-- Pemeriksaan setelah pemuatan data: semua angka harus sama dengan laporan SIMS
select 'murid' as objek, count(*) as jumlah from students
union all select 'wali murid', count(*) from guardians
union all select 'tagihan', count(*) from invoices
union all select 'kuitansi', count(*) from payments
union all select 'kehadiran', count(*) from attendance
union all select 'asesmen', count(*) from assessments
union all select 'jurnal', count(*) from journals
union all select 'baris jurnal', count(*) from journal_lines
union all select 'pengguna', count(*) from users
order by 1;

-- 1) neraca saldo: debit harus sama dengan kredit
select sum(total_debit) as debit, sum(total_credit) as kredit,
       case when sum(total_debit) = sum(total_credit) then 'seimbang' else 'TIDAK SEIMBANG' end as status
from v_trial_balance;

-- 2) header jurnal harus sama dengan jumlah barisnya (harus 0)
select count(*) as jurnal_tidak_konsisten from journals j
where j.total_debit <> (select coalesce(sum(l.debit), 0) from journal_lines l where l.journal_id = j.id);

-- 3) piutang dan saldo murid
select (select count(*) from v_receivable) as tagihan_belum_lunas,
       (select sum(outstanding) from v_receivable) as nilai_piutang,
       (select sum(balance) from v_student_wallet) as saldo_murid;

-- 4) baris yatim (harus 0 semua)
select
  (select count(*) from invoices i where not exists (select 1 from students s where s.id = i.student_id)) as invoice_tanpa_murid,
  (select count(*) from payments p where not exists (select 1 from students s where s.id = p.student_id)) as kuitansi_tanpa_murid,
  (select count(*) from journal_lines l where not exists (select 1 from accounts a where a.id = l.account_id)) as baris_jurnal_tanpa_akun,
  (select count(*) from guardians g where not exists (select 1 from students s where s.id = g.student_id)) as wali_tanpa_murid;

-- 5) urutan id sudah disetel (nextval tidak akan bentrok)
select 'students' as tabel, max(id) as id_tertinggi,
       (select last_value from pg_sequences where sequencename = 'students_id_seq') as urutan_berikutnya
from students;
