"""Uji mutasi: merusak migration satu per satu pada salinan sementara dan memastikan suite uji gagal. Sekitar 30 detik.
Jalankan: python3 scripts/db/mutation_check.py   (exit 1 bila ada mutasi yang lolos)"""
import shutil, subprocess, pathlib, re, sys
SRC = pathlib.Path(__file__).resolve().parents[2]; W = pathlib.Path('/tmp/mutdb')
M = {
 'policy dihapus (contracts)': ('20261219000700_rls_grants.sql', lambda s: s.replace("using (private.owns_career(career_id))", "using (private.owns_career(career_id) and career_id <> career_id)", 1)),
 'policy dibuka (using true) semua tabel karier': ('20261219000700_rls_grants.sql', lambda s: s.replace("using (private.owns_career(career_id))", "using (true)")),
 'INSERT diberikan ke authenticated': ('20261219000700_rls_grants.sql', lambda s: s.replace("grant select on all tables in schema game to authenticated;", "grant select, insert on all tables in schema game to authenticated;")),
 'career_secrets dibuka': ('20261219000700_rls_grants.sql', lambda s: s.replace("revoke all on game.career_secrets from authenticated;", "")),
 'EXECUTE fungsi transaksi ke authenticated': ('20261219000700_rls_grants.sql', lambda s: s.replace("grant execute on function private.owns_career(uuid) to authenticated;", "grant execute on function private.owns_career(uuid) to authenticated; grant execute on all functions in schema game to authenticated;")),
 'view tanpa security_invoker': ('20261219000400_game_core.sql', lambda s: s.replace("create view game.v_current_rosters with (security_invoker = true)", "create view game.v_current_rosters")),
 'FK komposit jadi FK tunggal (contracts.player)': ('20261219000400_game_core.sql', lambda s: s.replace("foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade,\n  foreign key (career_id, staff_id)", "foreign key (player_id) references game.career_players(id) on delete cascade,\n  foreign key (career_id, staff_id)")),
 'exclusion roster dihapus': ('20261219000400_game_core.sql', lambda s: re.sub(r",\n  constraint roster_no_overlap exclude[^\n]*", "", s)),
 'exclusion kontrak pemain dihapus': ('20261219000400_game_core.sql', lambda s: re.sub(r"  constraint contract_player_no_overlap exclude[^\n]*\n", "", s)),
 'trigger append-only ledger dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("array['ledger_entries','career_events','command_log']", "array['career_events','command_log']")),
 'pemeriksaan dana dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("if v_bal < t.fee then", "if false then")),
 'pemeriksaan revision dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("if c.revision <> p_expected_revision then", "if false then")),
 'idempotensi dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("if found then return jsonb_build_object('duplicate', true, 'revision', v_prev); end if;", "")),
 'search_path SECURITY DEFINER dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("create function game.org_balance(p_career uuid, p_org uuid) returns bigint language sql stable security definer set search_path = '' as", "create function game.org_balance(p_career uuid, p_org uuid) returns bigint language sql stable security definer as")),
 'batas slot karier dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace(">= 3 and new.deleted_at is null", ">= 99 and new.deleted_at is null")),
 'validasi skor seri dihapus': ('20261219000600_functions_triggers.sql', lambda s: s.replace("create trigger match_results_validate before insert or update", "create trigger match_results_validate_off before delete")),
 'check URL logo dihapus': ('20261219000200_ref_competitions_orgs.sql', lambda s: s.replace("constraint org_logo_needs_permission check (logo_url is null and logo_status = 'permission_required')", "constraint org_logo_needs_permission check (true)")),
 'RLS dimatikan pada ref.sources': ('20261219000700_rls_grants.sql', lambda s: s.replace("where schemaname in ('ref','game') or", "where (schemaname in ('ref','game') and tablename <> 'sources') or")),
}
res = []
for name, (f, fn) in M.items():
    shutil.rmtree(W, ignore_errors=True); shutil.copytree(SRC, W, ignore=shutil.ignore_patterns('.git', 'data', '__pycache__', 'docs'))
    p = W / 'supabase/migrations' / f; old = p.read_text(); new = fn(old)
    if new == old: res.append((name, 'MUTASI TIDAK TERPASANG')); continue
    p.write_text(new)
    r = subprocess.run([sys.executable, str(W / 'scripts/db/run_db_tests.py')], capture_output=True, text=True)
    out = r.stdout; g=[l for l in out.splitlines() if l.startswith('GAGAL')]; res.append((name, ('TERDETEKSI oleh ' + g[0][6:60]) if r.returncode != 0 else 'LOLOS (tidak terdeteksi!)'))
for n, v in res: print(f'{n:48} -> {v}')
sys.exit(1 if any(not v.startswith('TERDETEKSI') for _, v in res) else 0)
