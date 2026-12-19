-- Audit katalog: memastikan konfigurasi RLS/grant tidak bocor, terlepas dari data.
begin;
select test.assert((select count(*) from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname in ('ref','game') and c.relkind in ('r','p') and not c.relrowsecurity) = 0, 'RLS aktif di semua tabel ref dan game');
select test.assert((select relrowsecurity from pg_class where oid = 'public.profiles'::regclass), 'RLS aktif di public.profiles');
select test.assert((select count(*) from pg_policies where schemaname in ('game','ref','public') and cmd <> 'SELECT' and not (schemaname = 'public' and tablename = 'profiles')) = 0, 'semua policy ref/game hanya SELECT (tanpa INSERT/UPDATE/DELETE/ALL untuk klien)');
select test.assert((select count(*) from pg_policies where schemaname = 'public' and tablename = 'profiles' and cmd not in ('SELECT','UPDATE')) = 0, 'profiles: hanya policy SELECT dan UPDATE');
select test.assert((select count(*) from pg_policies where schemaname in ('game','ref','public') and (roles && array['public']::name[])) = 0, 'tidak ada policy untuk peran PUBLIC');
select test.assert((select count(*) from pg_tables t where t.schemaname = 'game' and t.tablename not in ('careers','career_secrets','engine_defaults') and not exists (select 1 from pg_policies p where p.schemaname = 'game' and p.tablename = t.tablename and p.policyname = 'select_own_career')) = 0, 'setiap tabel karier punya policy select_own_career');
select test.assert((select count(*) from pg_policies where schemaname = 'game' and tablename = 'career_secrets') = 0, 'career_secrets tanpa policy');
select test.assert((select count(*) from pg_policies where schemaname = 'ref' and tablename = 'change_log') = 0, 'ref.change_log tanpa policy');
select test.assert((select count(*) from information_schema.table_privileges where grantee = 'anon' and table_schema in ('game','public')) = 0, 'anon tanpa grant pada game/public');
select test.assert((select count(*) from information_schema.table_privileges where grantee = 'anon' and table_schema = 'ref' and privilege_type <> 'SELECT') = 0, 'anon hanya SELECT pada ref');
select test.assert((select count(*) from information_schema.table_privileges where grantee = 'authenticated' and table_schema in ('game','ref') and privilege_type <> 'SELECT') = 0, 'authenticated hanya SELECT pada game dan ref');
select test.assert((select count(*) from information_schema.table_privileges where grantee = 'authenticated' and table_name in ('career_secrets','change_log')) = 0, 'authenticated tanpa grant pada career_secrets dan change_log');
select test.assert((select count(*) from information_schema.column_privileges where grantee = 'authenticated' and table_schema = 'public' and table_name = 'profiles' and privilege_type = 'UPDATE') = 1, 'authenticated hanya boleh UPDATE satu kolom profiles');
select test.assert((select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname in ('game','private','ref') and p.prosecdef and not exists (select 1 from unnest(coalesce(p.proconfig, '{}')) c where c like 'search_path=%')) = 0, 'setiap fungsi SECURITY DEFINER menetapkan search_path');
select test.assert((select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'game' and p.prokind = 'f' and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) = 0, 'tidak ada fungsi skema game yang dapat dieksekusi anon/authenticated');
select test.assert((select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'game' and p.prokind = 'f' and p.prosecdef and not has_function_privilege('service_role', p.oid, 'execute')) = 0, 'service_role dapat menjalankan semua fungsi transaksi');
select test.assert((select count(*) from pg_views v where v.schemaname in ('game','ref') and not exists (select 1 from pg_class c where c.oid = (v.schemaname || '.' || v.viewname)::regclass and c.reloptions @> array['security_invoker=true'])) = 0, 'semua view memakai security_invoker (RLS tabel dasar berlaku)');
select test.assert((select count(*) from information_schema.columns c where c.table_schema = 'game' and c.table_name in (select tablename from pg_tables where schemaname = 'game') and c.table_name not in ('careers','career_secrets','engine_defaults') and c.column_name = 'career_id' and c.is_nullable = 'YES') = 0, 'career_id tidak pernah nullable');
-- ketiadaan kolom sensitif yang terbaca klien
select test.assert((select count(*) from information_schema.column_privileges where grantee = 'authenticated' and table_schema = 'game' and column_name in ('sim_seed')) = 0, 'sim_seed tidak terbaca klien');
-- kinerja RLS/cascade: setiap tabel karier punya indeks yang diawali career_id
select test.assert((select count(*) from pg_class c join pg_namespace n on n.oid = c.relnamespace
  where n.nspname = 'game' and c.relkind = 'r' and c.relname not in ('careers','engine_defaults')
  and not exists (select 1 from pg_index i join pg_attribute a on a.attrelid = i.indrelid and a.attnum = (i.indkey::int2[])[0]
                  where i.indrelid = c.oid and a.attname = 'career_id')) = 0, 'setiap tabel karier punya indeks berawalan career_id');
do $$ declare n int; begin
  select count(*) into n from pg_constraint c where c.contype = 'f' and c.connamespace::regnamespace::text = 'game' and array_length(c.conkey, 1) > 1
    and not exists (select 1 from pg_index i where i.indrelid = c.conrelid and (i.indkey::int2[])[0:array_length(c.conkey,1)-1] = c.conkey);
  raise notice 'INFO: % FK komposit game tanpa indeks awalan-sama (diterima: tabel kecil per karier; lihat DATABASE_SCHEMA.md)', n;
end $$;
rollback;
