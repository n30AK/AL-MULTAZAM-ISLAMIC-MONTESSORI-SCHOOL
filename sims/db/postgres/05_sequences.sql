-- setel urutan identity id agar penambahan berikutnya tidak bentrok
do $$
declare r record;
begin
  for r in select c.relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
           where n.nspname = 'public' and c.relkind = 'r' loop
    if exists (select 1 from information_schema.columns
               where table_schema = 'public' and table_name = r.relname
                 and column_name = 'id' and is_identity = 'YES') then
      execute format('select setval(pg_get_serial_sequence(%L, %L), coalesce((select max(id) from %I), 0) + 1, false)',
                     'public.' || r.relname, 'id', r.relname);
    end if;
  end loop;
end $$;
