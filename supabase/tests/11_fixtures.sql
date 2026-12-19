-- Fixture uji (di-commit ke database uji): dua pengguna, tiga karier (u1: aktif + terhapus-lunak; u2: aktif).
begin;
insert into auth.users(id, email) values ('11111111-1111-1111-1111-111111111111', 'u1@test'), ('22222222-2222-2222-2222-222222222222', 'u2@test');
insert into game.careers(id, user_id, name, manager_name, path, start_ref_org_id, dataset_version_id, engine_version, game_date) values
  ('a1000000-0000-0000-0000-000000000001', '11111111-1111-1111-1111-111111111111', 'Karier U1', 'Manajer Satu', 'existing_org', 'btr', (select id from ref.dataset_versions limit 1), 'test-0', '2026-12-20'),
  ('b2000000-0000-0000-0000-000000000002', '22222222-2222-2222-2222-222222222222', 'Karier U2', 'Manajer Dua', 'custom_org', null, (select id from ref.dataset_versions limit 1), 'test-0', '2026-12-20');
insert into game.careers(id, user_id, name, manager_name, path, dataset_version_id, engine_version, game_date, deleted_at) values
  ('d1000000-0000-0000-0000-00000000000d', '11111111-1111-1111-1111-111111111111', 'Karier U1 terhapus', 'Manajer Satu', 'custom_org', (select id from ref.dataset_versions limit 1), 'test-0', '2026-12-20', now());
insert into game.career_secrets values ('a1000000-0000-0000-0000-000000000001', decode(repeat('ab', 32), 'hex')), ('b2000000-0000-0000-0000-000000000002', decode(repeat('cd', 32), 'hex'));

insert into game.career_orgs(id, career_id, ref_org_id, name, short_name, region_code, is_player_org, is_custom) values
  ('a1a00000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'btr', 'Bigetron by Vitality', 'BTR', 'ID', true, false),
  ('a1b00000-0000-0000-0000-000000000002', 'a1000000-0000-0000-0000-000000000001', 'onic-id', 'ONIC', 'ONIC', 'ID', false, false),
  ('b2a00000-0000-0000-0000-000000000001', 'b2000000-0000-0000-0000-000000000002', null, 'Org Dua', 'ODU', 'ID', true, true),
  ('b2b00000-0000-0000-0000-000000000002', 'b2000000-0000-0000-0000-000000000002', 'tlid', 'Team Liquid ID', 'TLID', 'ID', false, false);
insert into game.career_players(id, career_id, ref_player_id, nickname, primary_role) values
  ('a1c00000-0000-0000-0000-00000000000a', 'a1000000-0000-0000-0000-000000000001', null, 'Alpha', 'exp'),
  ('a1c00000-0000-0000-0000-00000000000b', 'a1000000-0000-0000-0000-000000000001', null, 'Beta', 'mid'),
  ('a1c00000-0000-0000-0000-00000000000c', 'a1000000-0000-0000-0000-000000000001', null, 'Gamma', 'jungle'),
  ('b2c00000-0000-0000-0000-00000000000a', 'b2000000-0000-0000-0000-000000000002', null, 'Delta', 'gold');
update game.career_players set status = 'free_agent' where id = 'a1c00000-0000-0000-0000-00000000000c';
insert into game.player_sim_attributes(career_id, player_id, overall, potential, updated_on) values
  ('a1000000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000a', 70, 80, '2026-12-20'), ('a1000000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000b', 65, 75, '2026-12-20'),
  ('b2000000-0000-0000-0000-000000000002', 'b2c00000-0000-0000-0000-00000000000a', 60, 70, '2026-12-20');
insert into game.career_staff(id, career_id, name, role) values ('a1d00000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'Coach Satu', 'head_coach'), ('b2d00000-0000-0000-0000-000000000001', 'b2000000-0000-0000-0000-000000000002', 'Coach Dua', 'head_coach');
insert into game.roster_entries(career_id, org_id, player_id, lane, slot, joined_on) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000a', 'exp', 'starter', '2026-08-01'),
  ('a1000000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 'a1c00000-0000-0000-0000-00000000000b', 'mid', 'starter', '2026-08-01'),
  ('b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', 'b2c00000-0000-0000-0000-00000000000a', 'gold', 'starter', '2026-08-01');
insert into game.contracts(id, career_id, org_id, player_id, monthly_salary, signed_on, starts_on, ends_on, status) values
  ('a1e00000-0000-0000-0000-00000000000a', 'a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000a', 10000, '2026-08-01', '2026-08-01', '2027-08-01', 'active'),
  ('a1e00000-0000-0000-0000-00000000000b', 'a1000000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 'a1c00000-0000-0000-0000-00000000000b', 9000, '2026-08-01', '2026-08-01', '2027-08-01', 'active'),
  ('b2e00000-0000-0000-0000-00000000000a', 'b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', 'b2c00000-0000-0000-0000-00000000000a', 8000, '2026-08-01', '2026-08-01', '2027-08-01', 'active');
-- draft kontrak untuk uji transfer
insert into game.contracts(id, career_id, org_id, player_id, monthly_salary, starts_on, ends_on, status) values
  ('a1e10000-0000-0000-0000-00000000000b', 'a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000b', 12000, '2026-12-20', '2027-12-20', 'draft'),
  ('a1e10000-0000-0000-0000-00000000000a', 'a1000000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 'a1c00000-0000-0000-0000-00000000000a', 12000, '2026-12-20', '2027-12-20', 'draft'),
  ('a1e10000-0000-0000-0000-00000000000c', 'a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000c', 7000, '2026-12-20', '2027-12-20', 'draft');
insert into game.ledger_entries(career_id, org_id, game_date, category, amount, description) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', '2026-08-01', 'initial_capital', 1000000, 'Modal awal'),
  ('a1000000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', '2026-08-01', 'initial_capital', 200000, 'Modal awal'),
  ('b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', '2026-08-01', 'initial_capital', 500000, 'Modal awal');
insert into game.negotiations(id, career_id, kind, subject_player_id, from_org_id, to_org_id, status, opened_on, closes_on, resolved_on) values
  ('a1f00000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'transfer', 'a1c00000-0000-0000-0000-00000000000b', 'a1b00000-0000-0000-0000-000000000002', 'a1a00000-0000-0000-0000-000000000001', 'accepted', '2026-12-10', '2026-12-30', '2026-12-18');
update game.negotiations set resolved_on = '2026-12-18' where id = 'a1f00000-0000-0000-0000-000000000001';
insert into game.negotiation_offers(career_id, negotiation_id, round_no, offered_by_org_id, monthly_salary, transfer_fee, contract_years, game_date, response) values
  ('a1000000-0000-0000-0000-000000000001', 'a1f00000-0000-0000-0000-000000000001', 1, 'a1a00000-0000-0000-0000-000000000001', 12000, 500000, 1, '2026-12-10', 'accepted');
insert into game.transfers(id, career_id, player_id, from_org_id, to_org_id, kind, fee, game_date, status, negotiation_id, contract_id) values
  ('a1f10000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000b', 'a1b00000-0000-0000-0000-000000000002', 'a1a00000-0000-0000-0000-000000000001', 'transfer', 500000, '2026-12-20', 'pending', 'a1f00000-0000-0000-0000-000000000001', 'a1e10000-0000-0000-0000-00000000000b'),
  ('a1f10000-0000-0000-0000-000000000002', 'a1000000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000a', 'a1a00000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 'transfer', 5000000, '2026-12-20', 'pending', null, 'a1e10000-0000-0000-0000-00000000000a'),
  ('a1f10000-0000-0000-0000-000000000003', 'a1000000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000c', null, 'a1a00000-0000-0000-0000-000000000001', 'free_agent_signing', 0, '2026-12-20', 'pending', null, 'a1e10000-0000-0000-0000-00000000000c');
insert into game.career_editions(id, career_id, ref_edition_id, season_no, name, format_spec, status) values
  ('a1ed0000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'mpl-id-s18', 1, 'MPL ID (karier)', '{"stages":[{"id":"regular","type":"round_robin"}]}', 'in_progress'),
  ('b2ed0000-0000-0000-0000-000000000001', 'b2000000-0000-0000-0000-000000000002', 'mpl-id-s18', 1, 'MPL ID (karier)', '{"stages":[{"id":"regular","type":"round_robin"}]}', 'in_progress');
insert into game.career_edition_teams(career_id, edition_id, org_id, seed) values
  ('a1000000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 1), ('a1000000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 2),
  ('b2000000-0000-0000-0000-000000000002', 'b2ed0000-0000-0000-0000-000000000001', 'b2a00000-0000-0000-0000-000000000001', 1), ('b2000000-0000-0000-0000-000000000002', 'b2ed0000-0000-0000-0000-000000000001', 'b2b00000-0000-0000-0000-000000000002', 2);
insert into game.matches(id, career_id, edition_id, stage_key, round_no, org_a, org_b, best_of, scheduled_on, status) values
  ('a1aa0000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 'regular', 1, 'a1a00000-0000-0000-0000-000000000001', 'a1b00000-0000-0000-0000-000000000002', 3, '2026-12-21', 'completed'),
  ('b2aa0000-0000-0000-0000-000000000001', 'b2000000-0000-0000-0000-000000000002', 'b2ed0000-0000-0000-0000-000000000001', 'regular', 1, 'b2a00000-0000-0000-0000-000000000001', 'b2b00000-0000-0000-0000-000000000002', 3, '2026-12-21', 'scheduled');
insert into game.match_results(match_id, career_id, winner_side, score_a, score_b, played_on, engine_version, rng_commit) values
  ('a1aa0000-0000-0000-0000-000000000001', 'a1000000-0000-0000-0000-000000000001', 'a', 2, 1, '2026-12-21', 'test-0', repeat('0', 64));
insert into game.match_games(career_id, match_id, game_no, winner_side, duration_seconds) values ('a1000000-0000-0000-0000-000000000001', 'a1aa0000-0000-0000-0000-000000000001', 1, 'a', 900);
insert into game.standings(career_id, edition_id, stage_key, org_id, played, wins, losses, game_wins, game_losses, points, rank) values
  ('a1000000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 'regular', 'a1a00000-0000-0000-0000-000000000001', 1, 1, 0, 2, 1, 1, 1),
  ('b2000000-0000-0000-0000-000000000002', 'b2ed0000-0000-0000-0000-000000000001', 'regular', 'b2a00000-0000-0000-0000-000000000001', 0, 0, 0, 0, 0, 0, 1);
insert into game.scouting_reports(career_id, scout_org_id, target_player_id, game_date, knowledge, est_overall_min, est_overall_max) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000b', '2026-12-01', 40, 60, 70),
  ('b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', 'b2c00000-0000-0000-0000-00000000000a', '2026-12-01', 40, 50, 60);
insert into game.training_sessions(career_id, org_id, player_id, week_start, focus, intensity) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1c00000-0000-0000-0000-00000000000a', '2026-12-14', 'laning', 3),
  ('b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', null, '2026-12-14', 'rest', 1);
insert into game.career_history(career_id, org_id, started_on, reputation_start) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', '2026-08-01', 50), ('b2000000-0000-0000-0000-000000000002', 'b2a00000-0000-0000-0000-000000000001', '2026-08-01', 50);
insert into game.season_results(career_id, season_no, org_id, edition_id, final_rank, result_text) values
  ('a1000000-0000-0000-0000-000000000001', 1, 'a1a00000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 1, 'Juara');
insert into game.trophies(career_id, org_id, edition_id, season_no, name, awarded_on) values
  ('a1000000-0000-0000-0000-000000000001', 'a1a00000-0000-0000-0000-000000000001', 'a1ed0000-0000-0000-0000-000000000001', 1, 'Juara MPL ID', '2026-12-21');
insert into game.inbox_messages(career_id, game_date, kind, subject, body) values
  ('a1000000-0000-0000-0000-000000000001', '2026-12-20', 'info', 'Halo', 'Selamat datang'), ('b2000000-0000-0000-0000-000000000002', '2026-12-20', 'info', 'Halo', 'Selamat datang');
insert into game.career_events(career_id, revision, type, payload, game_date) values
  ('a1000000-0000-0000-0000-000000000001', 0, 'career.created', '{}', '2026-12-20'), ('b2000000-0000-0000-0000-000000000002', 0, 'career.created', '{}', '2026-12-20');
commit;
