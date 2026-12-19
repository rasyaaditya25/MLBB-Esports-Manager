-- Uji data seed (fakta): keutuhan relasi, konsistensi angka, pemisahan fakta dari simulasi.
begin;
select test.assert((select count(*) from ref.find_orphan_sources()) = 0, 'tidak ada record_sources yatim');
select test.assert((select count(*) from ref.organizations o where not exists (select 1 from ref.record_sources r where r.entity_type = 'organization' and r.entity_id = o.id and r.relation = 'primary')) = 0, 'setiap organisasi punya sumber utama');
select test.assert((select count(*) from ref.players p where not exists (select 1 from ref.record_sources r where r.entity_type = 'player' and r.entity_id = p.id)) = 0, 'setiap pemain punya sumber');
select test.assert((select count(*) from ref.staff p where not exists (select 1 from ref.record_sources r where r.entity_type = 'staff' and r.entity_id = p.id)) = 0, 'setiap staf punya sumber');
select test.assert((select count(*) from ref.roster_snapshots p where not exists (select 1 from ref.record_sources r where r.entity_type = 'roster_snapshot' and r.entity_id = p.id)) = 0, 'setiap roster punya sumber');
select test.assert((select count(*) from ref.player_statistics p where not exists (select 1 from ref.record_sources r where r.entity_type = 'player_statistic' and r.entity_id = p.id)) = 0, 'setiap statistik punya sumber');
select test.assert((select count(*) from ref.competition_editions p where not exists (select 1 from ref.record_sources r where r.entity_type = 'edition' and r.entity_id = p.id)) = 0, 'setiap edisi punya sumber');
select test.assert((select count(*) from ref.competition_formats p where not exists (select 1 from ref.record_sources r where r.entity_type = 'format' and r.entity_id = p.id)) = 0, 'setiap format punya sumber');
select test.assert((select count(*) from ref.players p where not exists (select 1 from ref.roster_members m where m.player_id = p.id)) = 0, 'setiap pemain ada di minimal satu roster');
select test.assert((select count(*) from ref.roster_snapshots s where (select count(*) from ref.roster_members m where m.snapshot_id = s.id) < 5) = 0, 'setiap roster punya minimal 5 anggota');
select test.assert((select count(*) from ref.roster_snapshots s where s.completeness = 'partial') = 0, 'tidak ada roster sebagian di seed');
select test.assert((select count(*) from ref.organizations where import_level::text not in ('ready','ready_with_flags')) = 0, 'tidak ada organisasi hold');
select test.assert((select count(*) from ref.organizations where logo_url is not null) = 0 and (select count(*) from ref.players where photo_url is not null) = 0 and (select count(*) from ref.staff where photo_url is not null) = 0, 'tidak ada URL logo/foto (Permission Required)');
select test.assert((select count(*) from ref.organizations where logo_status <> 'permission_required') = 0, 'semua logo berstatus permission_required');
-- konsistensi angka
select test.assert((select sum(kills) from ref.player_statistics where org_id = 'btr') = (select kills from ref.team_statistics where org_id = 'btr' and edition_id = 'mpl-id-s18'), 'kill pemain BTR = kill tim BTR (843)');
select test.assert((select count(*) from ref.team_statistics t where (select coalesce(sum(kills),0) from ref.player_statistics s where s.org_id = t.org_id and s.edition_id = t.edition_id) <> t.kills
                      or (select coalesce(sum(deaths),0) from ref.player_statistics s where s.org_id = t.org_id and s.edition_id = t.edition_id) <> t.deaths
                      or (select coalesce(sum(assists),0) from ref.player_statistics s where s.org_id = t.org_id and s.edition_id = t.edition_id) <> t.assists) = 0, 'jumlah K/D/A pemain = statistik tim untuk 9 tim');
select test.assert((select avg_kills from ref.player_statistics where id = 'st-pl-btr-morenooo-id18') = 2.31, 'kolom turunan avg_kills dihitung (155/67 = 2.31)');
select test.assert((select count(*) from ref.player_statistics where games = 0 and avg_kills is not null) = 0, 'avg_* null bila 0 game');
-- slot kualifikasi
select test.assert((select sum(slots) from ref.edition_slots where edition_id = 'msc-2026' and stage = 'main') = 15 and (select sum(slots) from ref.edition_slots where edition_id = 'msc-2026' and stage = 'wildcard') = 10, 'slot MSC 2026: 15 langsung + 10 wild card');
select test.assert((select sum(slots) from ref.edition_slots where edition_id = 'm8' and stage = 'main') + (select wildcard_to_main from ref.competition_editions where id = 'm8') = 16 and (select sum(slots) from ref.edition_slots where edition_id = 'm8' and stage = 'wildcard') = 10, 'slot M8: 13 langsung + 3 dari wild card = 16; wild card 10');
select test.assert((select count(*) from ref.competition_editions e where e.id in ('mpl-id-s18','mpl-ph-s18','mpl-my-s18') and e.team_count <> (select count(*) from ref.edition_teams t where t.edition_id = e.id)) = 0, 'jumlah peserta edisi MPL = team_count');
select test.assert((select count(distinct format_id) from ref.competition_editions where format_id is not null) >= 4, 'format dipakai bersama antar edisi (format berbeda per edisi dapat dibedakan)');
select test.assert((select count(*) from ref.competition_editions where format_id is null and format_note is null) = 0, 'edisi tanpa format wajib punya catatan');
-- identitas tidak digabung diam-diam
select test.assert((select count(*) from ref.player_identity_links where status = 'unverified') = 1, 'dugaan identitas Ryzaa tersimpan sebagai unverified');
select test.assert((select count(*) from ref.players where nickname_key = 'ryzaa') = 2, 'Ryzaa tetap dua record (tidak digabung)');
select test.assert((select count(*) from ref.stated_transfers where basis = 'nickname_only') = 3 and (select count(*) from ref.stated_transfers where status = 'unverified') = 3, 'transfer berbasis kesamaan nickname bertanda unverified');
-- fakta vs simulasi: tidak ada kolom simulasi di skema ref
select test.assert((select count(*) from information_schema.columns where table_schema = 'ref' and lower(column_name) ~ '(rating|potential|morale|chemistry|fatigue|salary|market_?value|overall$)') = 0, 'skema ref tidak memiliki kolom atribut simulasi');
select test.assert((select count(*) from information_schema.columns where table_schema = 'game' and table_name = 'player_sim_attributes' and column_name in ('overall','potential','morale','fatigue','form')) = 5, 'atribut simulasi hanya di game.player_sim_attributes');
-- riwayat
select test.assert((select count(*) from ref.v_player_org_history where player_id = 'pl-onic-id-lutpi') >= 3, 'riwayat roster pemain tersedia lewat view (MSC + S18)');
-- audit perubahan data ref
update ref.organizations set short_name = 'XX' where id = 'btr';
select test.assert((select count(*) from ref.change_log where table_name = 'organizations' and record_id = 'btr' and op = 'UPDATE') = 1, 'perubahan ref tercatat di change_log');
rollback;
