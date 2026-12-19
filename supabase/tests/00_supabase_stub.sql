-- HARNESS UJI SAJA (bukan migration): meniru bagian Supabase yang dibutuhkan migration pada PostgreSQL biasa.
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
end $$;
create schema if not exists extensions;
create schema if not exists auth;
grant usage on schema extensions, auth to anon, authenticated, service_role;
create table auth.users (id uuid primary key default gen_random_uuid(), email text unique, created_at timestamptz default now());
create function auth.uid() returns uuid language sql stable as $$
  select coalesce(nullif(current_setting('request.jwt.claim.sub', true), ''), (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub'))::uuid
$$;
grant execute on function auth.uid() to anon, authenticated, service_role;
create schema if not exists test;
create function test.pass(msg text) returns void language plpgsql as $$ begin raise notice 'PASS: %', msg; end $$;
create function test.assert(cond boolean, msg text) returns void language plpgsql as $$
begin if cond is true then raise notice 'PASS: %', msg; else raise exception 'FAIL: %', msg; end if; end $$;
-- menjalankan SQL dan mengharapkan error dengan SQLSTATE tertentu (subtransaksi, aman terhadap rollback)
create function test.expect_error(sql text, states text[], msg text) returns void language plpgsql as $$
begin
  begin execute sql;
  exception when others then
    if sqlstate = any(states) then raise notice 'PASS: % [%]', msg, sqlstate; return; end if;
    raise exception 'FAIL: % (SQLSTATE % tidak diharapkan: %)', msg, sqlstate, sqlerrm;
  end;
  raise exception 'FAIL: % (seharusnya error, tetapi berhasil)', msg;
end $$;
-- Mengharapkan hasil nol baris/ditolak diam-diam oleh RLS
create function test.expect_rows(sql text, expected bigint, msg text) returns void language plpgsql as $$
declare n bigint;
begin execute 'select count(*) from (' || sql || ') q' into n;
  if n = expected then raise notice 'PASS: % (%)', msg, n; else raise exception 'FAIL: % (diharapkan %, dapat %)', msg, expected, n; end if;
end $$;
grant usage on schema test to anon, authenticated, service_role;
grant execute on all functions in schema test to anon, authenticated, service_role;
