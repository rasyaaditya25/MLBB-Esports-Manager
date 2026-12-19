-- Uji RLS: isolasi karier antar pengguna, klien hanya-baca, rahasia tidak terbaca. Memakai fixture dari 11_fixtures.sql.
begin;
-- ===== anon =====
set local role anon;
select test.assert((select count(*) from ref.organizations) = 29, 'anon: data faktual publik terbaca (29 organisasi)');
select test.assert((select count(*) from ref.sources) > 0, 'anon: sumber data terbaca');
select test.expect_error($$select * from game.careers$$, array['42501'], 'anon: tidak punya akses ke game.careers');
select test.expect_error($$select * from public.profiles$$, array['42501'], 'anon: tidak punya akses ke profiles');
select test.expect_error($$select * from ref.change_log$$, array['42501'], 'anon: audit ref tertutup');
select test.expect_error($$insert into ref.organizations(id) values ('x')$$, array['42501'], 'anon: tidak dapat menulis data faktual');
select test.expect_error($$select game.complete_transfer(gen_random_uuid(), gen_random_uuid(), 0, gen_random_uuid(), gen_random_uuid())$$, array['42501'], 'anon: tidak dapat memanggil fungsi transaksi');
reset role;

-- ===== authenticated sebagai u1 =====
set local role authenticated;
select set_config('request.jwt.claim.sub', '11111111-1111-1111-1111-111111111111', true);
select test.assert((select count(*) from game.careers) = 1, 'u1: hanya melihat 1 karier (karier u2 dan karier terhapus-lunak tersembunyi)');
select test.assert((select name from game.careers) = 'Karier U1', 'u1: karier yang terlihat adalah miliknya');
select test.expect_rows($$select 1 from game.careers where id = 'd1000000-0000-0000-0000-00000000000d'$$, 0, 'u1: karier yang diarsipkan tidak terlihat');
select test.expect_rows($$select 1 from game.career_orgs where career_id = 'd1000000-0000-0000-0000-00000000000d'$$, 0, 'u1: turunan karier yang diarsipkan tidak terlihat');
-- isolasi generik di SEMUA tabel berkolom career_id
do $$ declare r record; n bigint; mine bigint; tables_with_rows int := 0; begin
  for r in select c.table_name from information_schema.columns c join pg_tables t on t.schemaname = c.table_schema and t.tablename = c.table_name
           where c.table_schema = 'game' and c.column_name = 'career_id' and c.table_name <> 'career_secrets' order by 1 loop
    execute format('select count(*) from game.%I where career_id = %L', r.table_name, 'b2000000-0000-0000-0000-000000000002') into n;
    if n <> 0 then raise exception 'FAIL: u1 melihat % baris karier u2 di game.%', n, r.table_name; end if;
    execute format('select count(*) from game.%I where career_id = %L', r.table_name, 'a1000000-0000-0000-0000-000000000001') into mine; if mine > 0 then tables_with_rows := tables_with_rows + 1; end if;
    raise notice 'PASS: u1 tidak melihat baris karier lain di game.% (miliknya: %)', r.table_name, mine;
  end loop;
  if tables_with_rows < 18 then raise exception 'FAIL: fixture u1 hanya terbaca di % tabel', tables_with_rows; end if;
end $$;
select test.expect_error($$select * from game.career_secrets$$, array['42501'], 'u1: seed simulasi tidak dapat dibaca');
select test.assert((select count(*) from game.org_balances) = 2 and (select sum(balance) from game.org_balances) = 1200000, 'u1: view org_balances menghormati RLS (hanya 2 organisasi miliknya)');
select test.assert((select count(*) from game.v_current_rosters) = 2, 'u1: view roster saat ini menghormati RLS');
select test.assert((select count(*) from ref.organizations) = 29, 'u1: data faktual tetap terbaca');
-- penulisan ditolak di setiap tabel game dan ref
do $$ declare r record; begin
  for r in select schemaname, tablename from pg_tables where schemaname in ('game','ref') order by 1, 2 loop
    begin execute format('insert into %I.%I default values', r.schemaname, r.tablename); raise exception 'FAIL: INSERT berhasil di %.%', r.schemaname, r.tablename;
    exception when insufficient_privilege then null; end;
    begin execute format('update %I.%I set ctid = ctid where false', r.schemaname, r.tablename);
    exception when insufficient_privilege then null; when others then null; end;
    begin execute format('delete from %I.%I where false', r.schemaname, r.tablename); raise exception 'FAIL: DELETE diizinkan di %.%', r.schemaname, r.tablename;
    exception when insufficient_privilege then null; end;
  end loop;
  raise notice 'PASS: klien tidak dapat INSERT/DELETE pada seluruh tabel game dan ref (42501)';
end $$;
select test.expect_error($$update game.careers set revision = 999 where id = 'a1000000-0000-0000-0000-000000000001'$$, array['42501'], 'u1: tidak dapat mengubah revision sendiri');
select test.expect_error($$update game.ledger_entries set amount = amount + 1000000$$, array['42501'], 'u1: tidak dapat memanipulasi ledger');
select test.expect_error($$update game.player_sim_attributes set overall = 100$$, array['42501'], 'u1: tidak dapat mengubah atribut pemain');
-- profiles
select test.assert((select count(*) from public.profiles) = 1, 'u1: hanya melihat profilnya sendiri');
update public.profiles set display_name = 'Satu';
select test.assert((select display_name from public.profiles) = 'Satu', 'u1: dapat mengubah display_name sendiri');
select test.expect_error($$update public.profiles set id = gen_random_uuid()$$, array['42501'], 'u1: tidak dapat mengubah id profil');
select test.expect_error($$insert into public.profiles(id) values (gen_random_uuid())$$, array['42501'], 'u1: tidak dapat membuat profil sembarang');
-- fungsi
select test.expect_error($$select game.complete_transfer('11111111-1111-1111-1111-111111111111', 'a1000000-0000-0000-0000-000000000001', 0, gen_random_uuid(), 'a1f10000-0000-0000-0000-000000000001')$$, array['42501'], 'u1: tidak dapat memanggil fungsi transaksi langsung (hanya service_role)');
select test.expect_error($$select game.lock_career('11111111-1111-1111-1111-111111111111', 'a1000000-0000-0000-0000-000000000001')$$, array['42501'], 'u1: tidak dapat memanggil lock_career');
select test.expect_error($$select game.purge_career('11111111-1111-1111-1111-111111111111', 'a1000000-0000-0000-0000-000000000001')$$, array['42501'], 'u1: tidak dapat memanggil purge_career');
reset role;
update public.profiles set display_name = null;

-- ===== authenticated sebagai u2 =====
set local role authenticated;
select set_config('request.jwt.claim.sub', '22222222-2222-2222-2222-222222222222', true);
select test.assert((select count(*) from game.careers) = 1 and (select name from game.careers) = 'Karier U2', 'u2: hanya melihat kariernya');
select test.expect_rows($$select 1 from game.ledger_entries where career_id = 'a1000000-0000-0000-0000-000000000001'$$, 0, 'u2: tidak melihat ledger u1');
select test.expect_rows($$select 1 from game.contracts where career_id = 'a1000000-0000-0000-0000-000000000001'$$, 0, 'u2: tidak melihat kontrak u1');
select test.expect_rows($$select 1 from game.transfers where career_id = 'a1000000-0000-0000-0000-000000000001'$$, 0, 'u2: tidak melihat transfer u1');
update public.profiles set display_name = 'Dua' where id = '11111111-1111-1111-1111-111111111111';
reset role;
select test.assert((select coalesce(display_name, '-') from public.profiles where id = '11111111-1111-1111-1111-111111111111') = '-', 'u2: update profil u1 tidak berefek (0 baris)');

-- ===== token tanpa sub / disusupi =====
set local role authenticated;
select set_config('request.jwt.claim.sub', '', true);
select test.expect_rows($$select 1 from game.careers$$, 0, 'authenticated tanpa sub: tidak melihat karier apa pun');
select set_config('request.jwt.claim.sub', '33333333-3333-3333-3333-333333333333', true);
select test.expect_rows($$select 1 from game.ledger_entries$$, 0, 'pengguna tak dikenal: tidak melihat apa pun');
reset role;

-- ===== service_role melewati RLS (dicatat sebagai risiko: Edge Function wajib memverifikasi pemilik) =====
set local role service_role;
select test.assert((select count(*) from game.careers) >= 3, 'service_role melihat semua karier (BYPASSRLS): verifikasi kepemilikan wajib di server');
select test.assert((select count(*) from game.career_secrets) = 2, 'service_role dapat membaca seed simulasi');
reset role;
rollback;
