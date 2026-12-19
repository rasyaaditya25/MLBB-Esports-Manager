-- RLS dan grant. Prinsip: klien (anon/authenticated) hanya MEMBACA; semua mutasi lewat Edge Function (service_role).
do $$ declare r record; begin
  for r in select schemaname, tablename from pg_tables where schemaname in ('ref','game') or (schemaname = 'public' and tablename = 'profiles') loop
    execute format('alter table %I.%I enable row level security', r.schemaname, r.tablename);
  end loop;
end $$;

-- ref: baca publik, kecuali audit internal
do $$ declare r record; begin
  for r in select tablename from pg_tables where schemaname = 'ref' and tablename <> 'change_log' loop
    execute format('create policy ref_read on ref.%I for select to anon, authenticated using (true)', r.tablename);
  end loop;
end $$;

-- game: hanya karier milik sendiri
create policy careers_select_own on game.careers for select to authenticated using (user_id = (select auth.uid()) and deleted_at is null);
do $$ declare r record; begin
  for r in
    select c.table_name from information_schema.columns c join pg_tables t on t.schemaname = c.table_schema and t.tablename = c.table_name
    where c.table_schema = 'game' and c.column_name = 'career_id' and c.table_name not in ('careers','career_secrets')
  loop
    execute format('create policy select_own_career on game.%I for select to authenticated using (private.owns_career(career_id))', r.table_name);
  end loop;
end $$;
create policy engine_defaults_read on game.engine_defaults for select to authenticated using (true);
-- game.career_secrets: RLS aktif TANPA policy dan tanpa grant => tidak terbaca klien

create policy profiles_select_own on public.profiles for select to authenticated using (id = (select auth.uid()));
create policy profiles_update_own on public.profiles for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));

-- grant
revoke all on schema ref, game, private from public, anon, authenticated;
revoke all on all tables in schema ref, game from public, anon, authenticated;
revoke all on all functions in schema game, private from public, anon, authenticated;
grant usage on schema ref to anon, authenticated;
grant usage on schema game, private to authenticated;
grant select on all tables in schema ref to anon, authenticated;
revoke all on ref.change_log from anon, authenticated;
grant select on all tables in schema game to authenticated;
revoke all on game.career_secrets from authenticated;
grant select on public.profiles to authenticated;
grant update (display_name) on public.profiles to authenticated;
grant execute on function private.owns_career(uuid) to authenticated;
grant execute on function ref.valid_format_stages(jsonb) to anon, authenticated;

-- service_role (Edge Function)
grant usage on schema ref, game, private to service_role;
grant all on all tables in schema ref, game to service_role;
grant all on all sequences in schema ref, game to service_role;
grant select, insert, update on public.profiles to service_role;
grant execute on all functions in schema game to service_role;
grant execute on function ref.find_orphan_sources() to service_role;

-- objek baru di masa depan: tertutup secara bawaan
alter default privileges in schema ref, game revoke all on tables from anon, authenticated;
alter default privileges in schema game, private revoke execute on functions from public;
