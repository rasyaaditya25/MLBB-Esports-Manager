-- Fungsi, trigger, dan transaksi aman. Kode error kustom (SQLSTATE):
--   MG001 revision conflict | MG002 tidak ditemukan/bukan milik pengguna | MG003 dana tidak cukup | MG004 status tidak valid
--   MG010 tabel append-only  | MG011 batas slot karier | MG012 hasil pertandingan tidak konsisten
create function private.touch_updated_at() returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;

create trigger profiles_touch before update on public.profiles for each row execute function private.touch_updated_at();

create function private.handle_new_user() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles(id) values (new.id) on conflict do nothing;
  return new;
end $$;
create trigger on_auth_user_created after insert on auth.users for each row execute function private.handle_new_user();

-- careers: user_id tidak boleh berubah, revision hanya naik
create function game.careers_guard() returns trigger language plpgsql as $$
begin
  if tg_op = 'INSERT' then
    perform pg_advisory_xact_lock(hashtextextended(new.user_id::text, 0));
    if (select count(*) from game.careers where user_id = new.user_id and deleted_at is null) >= 3 and new.deleted_at is null then
      raise exception 'batas 3 slot karier aktif per pengguna' using errcode = 'MG011';
    end if;
    return new;
  end if;
  if new.user_id <> old.user_id then raise exception 'user_id tidak boleh diubah' using errcode = 'MG004'; end if;
  if new.revision < old.revision then raise exception 'revision tidak boleh turun' using errcode = 'MG004'; end if;
  new.updated_at := now();
  return new;
end $$;
create trigger careers_guard_ins before insert on game.careers for each row execute function game.careers_guard();
create trigger careers_guard_upd before update on game.careers for each row execute function game.careers_guard();

-- append-only; penghapusan hanya lewat game.purge_career (flag transaksi)
create function private.prevent_mutation() returns trigger language plpgsql as $$
begin
  if tg_op = 'DELETE' and coalesce(current_setting('game.allow_purge', true), '') = 'on' then return old; end if;
  raise exception '% bersifat append-only (% ditolak)', tg_table_name, tg_op using errcode = 'MG010';
end $$;
do $$ declare t text; begin
  foreach t in array array['ledger_entries','career_events','command_log'] loop
    execute format('create trigger %I before update or delete on game.%I for each row execute function private.prevent_mutation()', t || '_append_only', t);
  end loop;
end $$;

-- skor hasil seri harus cocok dengan best_of
create function game.validate_match_result() returns trigger language plpgsql as $$
declare bo smallint; need smallint;
begin
  select best_of into bo from game.matches where id = new.match_id and career_id = new.career_id;
  need := (bo + 1) / 2;
  if greatest(new.score_a, new.score_b) <> need or least(new.score_a, new.score_b) >= need then
    raise exception 'skor %-% tidak sah untuk best_of %', new.score_a, new.score_b, bo using errcode = 'MG012';
  end if;
  return new;
end $$;
create trigger match_results_validate before insert or update on game.match_results for each row execute function game.validate_match_result();

create function private.owns_career(p_career uuid) returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from game.careers c where c.id = p_career and c.user_id = (select auth.uid()) and c.deleted_at is null)
$$;

create function game.org_balance(p_career uuid, p_org uuid) returns bigint language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::bigint from game.ledger_entries where career_id = p_career and org_id = p_org
$$;

-- ===== transaksi: kunci karier, idempotensi, optimistic concurrency =====
create function game.lock_career(p_user uuid, p_career uuid) returns game.careers language plpgsql security definer set search_path = '' as $$
declare c game.careers;
begin
  select * into c from game.careers where id = p_career and user_id = p_user and deleted_at is null for update;
  if not found then raise exception 'karier tidak ditemukan atau bukan milik pengguna' using errcode = 'MG002'; end if;
  if c.status <> 'active' then raise exception 'karier tidak aktif (%)', c.status using errcode = 'MG004'; end if;
  return c;
end $$;

create function game.finish_command(p_career uuid, p_command uuid, p_type text, p_expected bigint, p_payload jsonb) returns bigint language plpgsql security definer set search_path = '' as $$
declare v_rev bigint; v_date date;
begin
  update game.careers set revision = revision + 1 where id = p_career returning revision, game_date into v_rev, v_date;
  insert into game.command_log(career_id, command_id, type, expected_revision, result_revision) values (p_career, p_command, p_type, p_expected, v_rev);
  insert into game.career_events(career_id, revision, command_id, type, payload, game_date) values (p_career, v_rev, p_command, p_type, p_payload, v_date);
  return v_rev;
end $$;

create function game.complete_transfer(p_user uuid, p_career uuid, p_expected_revision bigint, p_command uuid, p_transfer uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c game.careers; t game.transfers; k game.contracts; v_prev bigint; v_rev bigint; v_bal bigint; v_role ref.lane;
begin
  c := game.lock_career(p_user, p_career);
  select result_revision into v_prev from game.command_log where career_id = p_career and command_id = p_command;
  if found then return jsonb_build_object('duplicate', true, 'revision', v_prev); end if;
  if c.revision <> p_expected_revision then
    raise exception 'revision conflict: diharapkan %, sebenarnya %', p_expected_revision, c.revision using errcode = 'MG001';
  end if;
  select * into t from game.transfers where id = p_transfer and career_id = p_career for update;
  if not found then raise exception 'transfer tidak ditemukan' using errcode = 'MG002'; end if;
  if t.status <> 'pending' or t.kind not in ('transfer','free_agent_signing') or t.to_org_id is null or t.contract_id is null then
    raise exception 'transfer tidak dapat diselesaikan (status %, jenis %)', t.status, t.kind using errcode = 'MG004';
  end if;
  select * into k from game.contracts where id = t.contract_id and career_id = p_career for update;
  if not found or k.status <> 'draft' or k.player_id is distinct from t.player_id or k.org_id <> t.to_org_id then
    raise exception 'kontrak tidak cocok dengan transfer' using errcode = 'MG004';
  end if;
  if exists (select 1 from game.roster_entries where career_id = p_career and player_id = t.player_id and left_on is null and joined_on >= c.game_date) then
    raise exception 'entri roster pemain baru dibuka pada tanggal game ini' using errcode = 'MG004';
  end if;
  if t.fee > 0 then
    v_bal := game.org_balance(p_career, t.to_org_id);
    if v_bal < t.fee then raise exception 'dana tidak cukup: saldo %, biaya %', v_bal, t.fee using errcode = 'MG003'; end if;
    insert into game.ledger_entries(career_id, org_id, game_date, category, amount, description, ref_type, ref_id, command_id)
      values (p_career, t.to_org_id, c.game_date, 'transfer_fee_out', -t.fee, 'Biaya transfer', 'transfer', t.id::text, p_command),
             (p_career, t.from_org_id, c.game_date, 'transfer_fee_in', t.fee, 'Biaya transfer', 'transfer', t.id::text, p_command);
  end if;
  update game.contracts set status = 'terminated' where career_id = p_career and player_id = t.player_id and status = 'active';
  update game.contracts set status = 'active', signed_on = c.game_date where id = k.id;
  update game.roster_entries set left_on = c.game_date, end_reason = 'transferred' where career_id = p_career and player_id = t.player_id and left_on is null;
  select primary_role into v_role from game.career_players where id = t.player_id;
  insert into game.roster_entries(career_id, org_id, player_id, lane, slot, joined_on) values (p_career, t.to_org_id, t.player_id, v_role, 'substitute', c.game_date);
  update game.career_players set status = 'active' where id = t.player_id;
  update game.transfers set status = 'completed', completed_at = now() where id = t.id;
  update game.negotiations set status = 'completed', resolved_on = c.game_date where id = t.negotiation_id and career_id = p_career and status = 'accepted';
  v_rev := game.finish_command(p_career, p_command, 'transfer.complete', p_expected_revision, jsonb_build_object('transfer_id', t.id, 'player_id', t.player_id, 'to_org_id', t.to_org_id, 'fee', t.fee));
  return jsonb_build_object('duplicate', false, 'revision', v_rev, 'transfer_id', t.id);
end $$;

create function game.archive_career(p_user uuid, p_career uuid) returns void language plpgsql security definer set search_path = '' as $$
begin
  update game.careers set deleted_at = now() where id = p_career and user_id = p_user and deleted_at is null;
  if not found then raise exception 'karier tidak ditemukan atau bukan milik pengguna' using errcode = 'MG002'; end if;
end $$;

create function game.purge_career(p_user uuid, p_career uuid) returns void language plpgsql security definer set search_path = '' as $$
begin
  perform set_config('game.allow_purge', 'on', true);
  delete from game.careers where id = p_career and user_id = p_user;
  if not found then raise exception 'karier tidak ditemukan atau bukan milik pengguna' using errcode = 'MG002'; end if;
end $$;
