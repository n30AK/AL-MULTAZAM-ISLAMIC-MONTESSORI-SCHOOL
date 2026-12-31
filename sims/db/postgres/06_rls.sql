-- Row Level Security aktif di semua tabel, tanpa policy:
-- kunci anon/publishable tidak dapat membaca apa pun; backend memakai
-- service role key atau koneksi Postgres langsung.
do $$
declare r record;
begin
  for r in select tablename from pg_tables where schemaname = 'public' loop
    execute format('alter table public.%I enable row level security', r.tablename);
  end loop;
end $$;
