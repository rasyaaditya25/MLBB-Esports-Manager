# Referensi Skema Database
Dibuat otomatis oleh `scripts/db/generate_docs.py` dari katalog PostgreSQL. Jangan diedit manual. Narasi dan alasan desain: `DATABASE_SCHEMA.md`.

**56 tabel, 3 view, 100 foreign key, 167 CHECK, 3 exclusion constraint, 145 indeks, 55 policy RLS, 15 fungsi.**

## Daftar tabel
| Tabel | Jenis | Keterangan |
|---|---|---|
| [game.career_edition_teams](#gamecareer_edition_teams) | tabel |  |
| [game.career_editions](#gamecareer_editions) | tabel |  |
| [game.career_events](#gamecareer_events) | tabel | Log kejadian append-only: jejak audit dan dasar replay. |
| [game.career_history](#gamecareer_history) | tabel |  |
| [game.career_orgs](#gamecareer_orgs) | tabel |  |
| [game.career_players](#gamecareer_players) | tabel |  |
| [game.career_secrets](#gamecareer_secrets) | tabel | Seed simulasi. TIDAK PERNAH dapat dibaca klien (RLS aktif tanpa policy, tanpa grant). |
| [game.career_staff](#gamecareer_staff) | tabel |  |
| [game.careers](#gamecareers) | tabel | Slot karier (maks. 3 aktif per pengguna). revision = penghitung optimistic concurrency. Penghapusan = soft delete (deleted_at). |
| [game.command_log](#gamecommand_log) | tabel | Idempotensi: perintah yang sama (command_id) tidak dieksekusi dua kali. |
| [game.contracts](#gamecontracts) | tabel |  |
| [game.engine_defaults](#gameengine_defaults) | tabel | ASUMSI simulasi global (bukan fakta), mis. tiebreaker yang belum terverifikasi. |
| [game.inbox_messages](#gameinbox_messages) | tabel |  |
| [game.ledger_entries](#gameledger_entries) | tabel |  |
| [game.match_games](#gamematch_games) | tabel |  |
| [game.match_results](#gamematch_results) | tabel |  |
| [game.matches](#gamematches) | tabel |  |
| [game.negotiation_offers](#gamenegotiation_offers) | tabel |  |
| [game.negotiations](#gamenegotiations) | tabel |  |
| [game.org_balances](#gameorg_balances) | view |  |
| [game.player_hero_pool](#gameplayer_hero_pool) | tabel |  |
| [game.player_sim_attributes](#gameplayer_sim_attributes) | tabel | ATRIBUT SIMULASI (bukan fakta). Dipisah dari identitas pemain. |
| [game.qualifications](#gamequalifications) | tabel |  |
| [game.roster_entries](#gameroster_entries) | tabel |  |
| [game.scouting_reports](#gamescouting_reports) | tabel |  |
| [game.season_results](#gameseason_results) | tabel |  |
| [game.standings](#gamestandings) | tabel |  |
| [game.training_sessions](#gametraining_sessions) | tabel |  |
| [game.transfers](#gametransfers) | tabel |  |
| [game.trophies](#gametrophies) | tabel |  |
| [game.v_current_rosters](#gamev_current_rosters) | view |  |
| [public.profiles](#publicprofiles) | tabel |  |
| [ref.awards](#refawards) | tabel |  |
| [ref.change_log](#refchange_log) | tabel | Audit UPDATE/DELETE pada tabel ref inti. Hanya untuk admin (tanpa akses klien). |
| [ref.competition_editions](#refcompetition_editions) | tabel |  |
| [ref.competition_formats](#refcompetition_formats) | tabel | Format sebagai data (tahap berurutan; bracket sebagai graf pertandingan). Edisi merujuk format, sehingga format dapat berbeda per edisi. |
| [ref.competitions](#refcompetitions) | tabel |  |
| [ref.data_verification](#refdata_verification) | tabel | Riwayat perubahan status verifikasi (append-only). |
| [ref.dataset_versions](#refdataset_versions) | tabel | Batch impor data. Setiap baris ref mencatat batch yang terakhir menulisnya; karier mencatat batch yang dipakai saat dibuat. |
| [ref.edition_phases](#refedition_phases) | tabel |  |
| [ref.edition_slots](#refedition_slots) | tabel | Slot kualifikasi per edisi dan asal (jalur). Berubah antar edisi. |
| [ref.edition_teams](#refedition_teams) | tabel |  |
| [ref.heroes](#refheroes) | tabel | Belum diisi: data hero belum dikumpulkan (dijadwalkan sebelum Tahap simulasi pertandingan). |
| [ref.org_competition_results](#reforg_competition_results) | tabel |  |
| [ref.organization_relations](#reforganization_relations) | tabel |  |
| [ref.organizations](#reforganizations) | tabel |  |
| [ref.player_aliases](#refplayer_aliases) | tabel |  |
| [ref.player_identity_links](#refplayer_identity_links) | tabel | Dugaan orang yang sama. Berstatus unverified: JANGAN digabung otomatis. |
| [ref.player_statistics](#refplayer_statistics) | tabel |  |
| [ref.players](#refplayers) | tabel |  |
| [ref.record_sources](#refrecord_sources) | tabel | Relasi polimorfik entitas->sumber. Tidak ada FK ke entitas; keutuhan diperiksa oleh ref.find_orphan_sources(). |
| [ref.roster_members](#refroster_members) | tabel |  |
| [ref.roster_snapshots](#refroster_snapshots) | tabel | Roster historis per musim dan tanggal. Snapshot tidak diubah; snapshot baru ditambahkan untuk perubahan roster. |
| [ref.roster_staff](#refroster_staff) | tabel |  |
| [ref.sources](#refsources) | tabel |  |
| [ref.staff](#refstaff) | tabel |  |
| [ref.stated_transfers](#refstated_transfers) | tabel | Perpindahan yang DINYATAKAN sumber (fakta). Berbeda dari game.transfers (simulasi). |
| [ref.team_statistics](#refteam_statistics) | tabel |  |
| [ref.v_player_org_history](#refv_player_org_history) | view | Riwayat organisasi pemain dari snapshot roster (roster_history faktual). |

## game.career_edition_teams


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | FK |
| edition_id | uuid |  |  | PK,FK |
| org_id | uuid |  |  | PK,FK |
| seed | smallint | ya |  |  |
| qualified_via | text | ya |  |  |

- **FK `career_edition_teams_career_id_edition_id_fkey`**: `FOREIGN KEY (career_id, edition_id) REFERENCES game.career_editions(career_id, id) ON DELETE CASCADE`

- **UNIQUE `career_edition_teams_career_id_edition_id_org_id_key`**: `UNIQUE (career_id, edition_id, org_id)`

- **FK `career_edition_teams_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `career_edition_teams_seed_check`**: `CHECK ((seed > 0))`
- indeks `career_edition_teams_career_id_edition_id_org_id_key`: `btree (career_id, edition_id, org_id)` (UNIQUE)
- indeks `career_edition_teams_org_idx`: `btree (career_id, org_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.career_editions


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| ref_edition_id | text | ya |  | FK |
| season_no | smallint |  |  |  |
| name | text |  |  |  |
| format_spec | jsonb |  |  |  |
| status | text |  | 'scheduled'::text |  |
| starts_on | date | ya |  |  |
| ends_on | date | ya |  |  |

- **FK `career_editions_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`

- **UNIQUE `career_editions_career_id_id_key`**: `UNIQUE (career_id, id)`

- **FK `career_editions_ref_edition_id_fkey`**: `FOREIGN KEY (ref_edition_id) REFERENCES ref.competition_editions(id)`

- **CHECK `career_editions_season_no_check`**: `CHECK ((season_no >= 1))`

- **CHECK `career_editions_status_check`**: `CHECK ((status = ANY (ARRAY['scheduled'::text, 'in_progress'::text, 'completed'::text])))`

- **CHECK `edition_dates`**: `CHECK (((starts_on IS NULL) OR (ends_on IS NULL) OR (ends_on >= starts_on)))`

- **CHECK `edition_format_valid`**: `CHECK (ref.valid_format_stages((format_spec -> 'stages'::text)))`
- indeks `career_editions_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `career_editions_unique`: `btree (career_id, ref_edition_id, season_no) WHERE (ref_edition_id IS NOT NULL)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.career_events
Log kejadian append-only: jejak audit dan dasar replay.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| career_id | uuid |  |  | FK |
| revision | bigint |  |  |  |
| command_id | uuid | ya |  |  |
| type | text |  |  |  |
| payload | jsonb |  | '{}'::jsonb |  |
| game_date | date |  |  |  |
| created_at | timestamp with time zone |  | now() |  |

- **FK `career_events_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`
- indeks `career_events_idx`: `btree (career_id, revision)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`
- trigger `career_events_append_only` → `prevent_mutation()`

## game.career_history


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| started_on | date |  |  |  |
| ended_on | date | ya |  |  |
| end_reason | text | ya |  |  |
| reputation_start | smallint |  |  |  |
| reputation_end | smallint | ya |  |  |

- **FK `career_history_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `career_history_end_reason_check`**: `CHECK ((end_reason = ANY (ARRAY['resigned'::text, 'fired'::text, 'contract_end'::text, 'bankrupt'::text])))`

- **CHECK `career_history_reputation_end_check`**: `CHECK (((reputation_end >= 0) AND (reputation_end <= 100)))`

- **CHECK `career_history_reputation_start_check`**: `CHECK (((reputation_start >= 0) AND (reputation_start <= 100)))`

- **CHECK `history_closed_consistent`**: `CHECK (((ended_on IS NULL) = (end_reason IS NULL)))`

- **CHECK `history_period`**: `CHECK (((ended_on IS NULL) OR (ended_on >= started_on)))`
- indeks `career_history_one_open`: `btree (career_id) WHERE (ended_on IS NULL)` (UNIQUE)
- indeks `career_history_org_idx`: `btree (career_id, org_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.career_orgs


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| ref_org_id | text | ya |  | FK |
| name | text |  |  |  |
| short_name | text | ya |  |  |
| region_code | text |  |  |  |
| is_player_org | boolean |  | false |  |
| is_custom | boolean |  |  |  |
| brand_color | text | ya |  |  |
| logo_preset | text | ya |  |  |
| ai_profile | jsonb |  | '{}'::jsonb |  |
| created_at | timestamp with time zone |  | now() |  |

- **CHECK `career_orgs_ai_profile_check`**: `CHECK ((jsonb_typeof(ai_profile) = 'object'::text))`

- **CHECK `career_orgs_brand_color_check`**: `CHECK ((brand_color ~ '^#[0-9a-fA-F]{6}$'::text))`

- **FK `career_orgs_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`

- **UNIQUE `career_orgs_career_id_id_key`**: `UNIQUE (career_id, id)`

- **CHECK `career_orgs_name_check`**: `CHECK (((char_length(name) >= 1) AND (char_length(name) <= 60)))`

- **FK `career_orgs_ref_org_id_fkey`**: `FOREIGN KEY (ref_org_id) REFERENCES ref.organizations(id)`

- **CHECK `career_orgs_region_code_check`**: `CHECK ((region_code = ANY (ARRAY['ID'::text, 'PH'::text, 'MY'::text, 'MENA'::text, 'KH'::text, 'SG'::text])))`

- **CHECK `career_orgs_short_name_check`**: `CHECK (((char_length(short_name) >= 1) AND (char_length(short_name) <= 8)))`

- **CHECK `org_custom_has_no_ref`**: `CHECK ((is_custom = (ref_org_id IS NULL)))`
- indeks `career_orgs_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `career_orgs_name_unique`: `btree (career_id, lower(name))` (UNIQUE)
- indeks `career_orgs_one_player_org`: `btree (career_id) WHERE is_player_org` (UNIQUE)
- indeks `career_orgs_ref_unique`: `btree (career_id, ref_org_id) WHERE (ref_org_id IS NOT NULL)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.career_players


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| ref_player_id | text | ya |  | FK |
| nickname | text |  |  |  |
| real_name | text | ya |  |  |
| primary_role | ref.lane |  |  |  |
| status | text |  | 'active'::text |  |
| created_at | timestamp with time zone |  | now() |  |

- **FK `career_players_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`

- **UNIQUE `career_players_career_id_id_key`**: `UNIQUE (career_id, id)`

- **CHECK `career_players_nickname_check`**: `CHECK (((char_length(nickname) >= 1) AND (char_length(nickname) <= 30)))`

- **FK `career_players_ref_player_id_fkey`**: `FOREIGN KEY (ref_player_id) REFERENCES ref.players(id)`

- **CHECK `career_players_status_check`**: `CHECK ((status = ANY (ARRAY['active'::text, 'free_agent'::text, 'retired'::text])))`
- indeks `career_players_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `career_players_career_idx`: `btree (career_id, status)`
- indeks `career_players_ref_unique`: `btree (career_id, ref_player_id) WHERE (ref_player_id IS NOT NULL)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.career_secrets
Seed simulasi. TIDAK PERNAH dapat dibaca klien (RLS aktif tanpa policy, tanpa grant).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | PK,FK |
| sim_seed | bytea |  |  |  |

- **FK `career_secrets_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`

- **CHECK `career_secrets_sim_seed_check`**: `CHECK ((octet_length(sim_seed) = 32))`

## game.career_staff


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| ref_staff_id | text | ya |  | FK |
| name | text |  |  |  |
| role | ref.staff_role |  |  |  |
| sim_skill | smallint |  | 50 |  |
| status | text |  | 'active'::text |  |

- **FK `career_staff_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`

- **UNIQUE `career_staff_career_id_id_key`**: `UNIQUE (career_id, id)`

- **CHECK `career_staff_name_check`**: `CHECK (((char_length(name) >= 1) AND (char_length(name) <= 40)))`

- **FK `career_staff_ref_staff_id_fkey`**: `FOREIGN KEY (ref_staff_id) REFERENCES ref.staff(id)`

- **CHECK `career_staff_sim_skill_check`**: `CHECK (((sim_skill >= 1) AND (sim_skill <= 100)))`

- **CHECK `career_staff_status_check`**: `CHECK ((status = ANY (ARRAY['active'::text, 'free_agent'::text, 'retired'::text])))`
- indeks `career_staff_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `career_staff_ref_unique`: `btree (career_id, ref_staff_id) WHERE (ref_staff_id IS NOT NULL)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.careers
Slot karier (maks. 3 aktif per pengguna). revision = penghitung optimistic concurrency. Penghapusan = soft delete (deleted_at).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| user_id | uuid |  |  | FK |
| name | text |  |  |  |
| manager_name | text |  |  |  |
| path | text |  |  |  |
| start_ref_org_id | text | ya |  | FK |
| dataset_version_id | integer |  |  | FK |
| engine_version | text |  |  |  |
| game_date | date |  |  |  |
| season_no | smallint |  | 1 |  |
| status | text |  | 'active'::text |  |
| manager_reputation | smallint |  | 50 |  |
| revision | bigint |  | 0 |  |
| created_at | timestamp with time zone |  | now() |  |
| updated_at | timestamp with time zone |  | now() |  |
| deleted_at | timestamp with time zone | ya |  |  |

- **CHECK `career_path_org`**: `CHECK (((path = 'existing_org'::text) = (start_ref_org_id IS NOT NULL)))`

- **FK `careers_dataset_version_id_fkey`**: `FOREIGN KEY (dataset_version_id) REFERENCES ref.dataset_versions(id)`

- **CHECK `careers_manager_name_check`**: `CHECK (((char_length(manager_name) >= 1) AND (char_length(manager_name) <= 40)))`

- **CHECK `careers_manager_reputation_check`**: `CHECK (((manager_reputation >= 0) AND (manager_reputation <= 100)))`

- **CHECK `careers_name_check`**: `CHECK (((char_length(name) >= 1) AND (char_length(name) <= 60)))`

- **CHECK `careers_path_check`**: `CHECK ((path = ANY (ARRAY['existing_org'::text, 'custom_org'::text])))`

- **CHECK `careers_revision_check`**: `CHECK ((revision >= 0))`

- **CHECK `careers_season_no_check`**: `CHECK ((season_no >= 1))`

- **FK `careers_start_ref_org_id_fkey`**: `FOREIGN KEY (start_ref_org_id) REFERENCES ref.organizations(id)`

- **CHECK `careers_status_check`**: `CHECK ((status = ANY (ARRAY['active'::text, 'ended'::text, 'fired'::text, 'bankrupt'::text])))`

- **FK `careers_user_id_fkey`**: `FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE`
- indeks `careers_user_idx`: `btree (user_id) WHERE (deleted_at IS NULL)`
- policy `careers_select_own` (SELECT, {authenticated}): `((user_id = ( SELECT auth.uid() AS uid)) AND (deleted_at IS NULL))`
- trigger `careers_guard_ins` → `careers_guard()`
- trigger `careers_guard_upd` → `careers_guard()`

## game.command_log
Idempotensi: perintah yang sama (command_id) tidak dieksekusi dua kali.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | PK,FK |
| command_id | uuid |  |  | PK |
| type | text |  |  |  |
| expected_revision | bigint |  |  |  |
| result_revision | bigint |  |  |  |
| created_at | timestamp with time zone |  | now() |  |

- **FK `command_log_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`
- trigger `command_log_append_only` → `prevent_mutation()`

## game.contracts


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| player_id | uuid | ya |  | FK |
| staff_id | uuid | ya |  | FK |
| monthly_salary | bigint |  |  |  |
| signing_bonus | bigint |  | 0 |  |
| release_clause | bigint | ya |  |  |
| signed_on | date | ya |  |  |
| starts_on | date |  |  |  |
| ends_on | date |  |  |  |
| status | text |  | 'draft'::text |  |

- **CHECK `contract_one_subject`**: `CHECK ((num_nonnulls(player_id, staff_id) = 1))`

- **CHECK `contract_period`**: `CHECK ((ends_on > starts_on))`

- **EXCLUDE `contract_player_no_overlap`**: `EXCLUDE USING gist (player_id WITH =, daterange(starts_on, ends_on, '[)'::text) WITH &&) WHERE (((status = 'active'::text) AND (player_id IS NOT NULL)))`

- **CHECK `contract_signed_when_active`**: `CHECK (((status = 'draft'::text) OR (signed_on IS NOT NULL)))`

- **EXCLUDE `contract_staff_no_overlap`**: `EXCLUDE USING gist (staff_id WITH =, daterange(starts_on, ends_on, '[)'::text) WITH &&) WHERE (((status = 'active'::text) AND (staff_id IS NOT NULL)))`

- **UNIQUE `contracts_career_id_id_key`**: `UNIQUE (career_id, id)`

- **FK `contracts_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **FK `contracts_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **FK `contracts_career_id_staff_id_fkey`**: `FOREIGN KEY (career_id, staff_id) REFERENCES game.career_staff(career_id, id) ON DELETE CASCADE`

- **CHECK `contracts_monthly_salary_check`**: `CHECK ((monthly_salary >= 0))`

- **CHECK `contracts_release_clause_check`**: `CHECK ((release_clause >= 0))`

- **CHECK `contracts_signing_bonus_check`**: `CHECK ((signing_bonus >= 0))`

- **CHECK `contracts_status_check`**: `CHECK ((status = ANY (ARRAY['draft'::text, 'active'::text, 'expired'::text, 'terminated'::text])))`
- indeks `contract_player_no_overlap`: `gist (player_id, daterange(starts_on, ends_on, '[)'::text)) WHERE ((status = 'active'::text) AND (player_id IS NOT NULL))`
- indeks `contract_staff_no_overlap`: `gist (staff_id, daterange(starts_on, ends_on, '[)'::text)) WHERE ((status = 'active'::text) AND (staff_id IS NOT NULL))`
- indeks `contracts_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `contracts_org_idx`: `btree (career_id, org_id, status)`
- indeks `contracts_player_idx`: `btree (career_id, player_id) WHERE (player_id IS NOT NULL)`
- indeks `contracts_staff_idx`: `btree (career_id, staff_id) WHERE (staff_id IS NOT NULL)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.engine_defaults
ASUMSI simulasi global (bukan fakta), mis. tiebreaker yang belum terverifikasi.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| key | text |  |  | PK |
| value | jsonb |  |  |  |
| note | text |  |  |  |
- policy `engine_defaults_read` (SELECT, {authenticated}): `true`

## game.inbox_messages


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| game_date | date |  |  |  |
| kind | text |  |  |  |
| subject | text |  |  |  |
| body | text |  |  |  |
| read_at | timestamp with time zone | ya |  |  |

- **FK `inbox_messages_career_id_fkey`**: `FOREIGN KEY (career_id) REFERENCES game.careers(id) ON DELETE CASCADE`
- indeks `inbox_unread_idx`: `btree (career_id, game_date DESC) WHERE (read_at IS NULL)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.ledger_entries


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| game_date | date |  |  |  |
| category | text |  |  |  |
| amount | bigint |  |  |  |
| description | text | ya |  |  |
| ref_type | text | ya |  |  |
| ref_id | text | ya |  |  |
| command_id | uuid | ya |  |  |
| created_at | timestamp with time zone |  | now() |  |

- **CHECK `ledger_entries_amount_check`**: `CHECK ((amount <> 0))`

- **FK `ledger_entries_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `ledger_entries_category_check`**: `CHECK ((category = ANY (ARRAY['initial_capital'::text, 'salary'::text, 'staff_salary'::text, 'transfer_fee_in'::text, 'transfer_fee_out'::text, 'sponsorship'::text, 'prize'::text, 'merchandise'::text, 'facility'::text, 'scouting'::text, 'training'::text, 'other'::text])))`
- indeks `ledger_org_date_idx`: `btree (career_id, org_id, game_date)`
- indeks `ledger_ref_idx`: `btree (ref_type, ref_id) WHERE (ref_id IS NOT NULL)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`
- trigger `ledger_entries_append_only` → `prevent_mutation()`

## game.match_games


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| career_id | uuid |  |  | FK |
| match_id | uuid |  |  | FK |
| game_no | smallint |  |  |  |
| winner_side | character(1) |  |  |  |
| duration_seconds | integer |  |  |  |
| draft | jsonb |  | '{}'::jsonb |  |
| player_lines | jsonb |  | '[]'::jsonb |  |

- **FK `match_games_career_id_match_id_fkey`**: `FOREIGN KEY (career_id, match_id) REFERENCES game.matches(career_id, id) ON DELETE CASCADE`

- **CHECK `match_games_duration_seconds_check`**: `CHECK (((duration_seconds >= 120) AND (duration_seconds <= 5400)))`

- **CHECK `match_games_game_no_check`**: `CHECK (((game_no >= 1) AND (game_no <= 7)))`

- **UNIQUE `match_games_match_id_game_no_key`**: `UNIQUE (match_id, game_no)`

- **CHECK `match_games_player_lines_check`**: `CHECK ((jsonb_typeof(player_lines) = 'array'::text))`

- **CHECK `match_games_winner_side_check`**: `CHECK ((winner_side = ANY (ARRAY['a'::bpchar, 'b'::bpchar])))`
- indeks `match_games_match_id_game_no_key`: `btree (match_id, game_no)` (UNIQUE)
- indeks `match_games_match_idx`: `btree (career_id, match_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.match_results


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| match_id | uuid |  |  | PK,FK |
| career_id | uuid |  |  | FK |
| winner_side | character(1) |  |  |  |
| score_a | smallint |  |  |  |
| score_b | smallint |  |  |  |
| played_on | date |  |  |  |
| engine_version | text |  |  |  |
| rng_commit | text |  |  |  |
| summary | jsonb |  | '{}'::jsonb |  |

- **FK `match_results_career_id_match_id_fkey`**: `FOREIGN KEY (career_id, match_id) REFERENCES game.matches(career_id, id) ON DELETE CASCADE`

- **CHECK `match_results_rng_commit_check`**: `CHECK ((rng_commit ~ '^[0-9a-f]{64}$'::text))`

- **CHECK `match_results_score_a_check`**: `CHECK ((score_a >= 0))`

- **CHECK `match_results_score_b_check`**: `CHECK ((score_b >= 0))`

- **CHECK `match_results_winner_side_check`**: `CHECK ((winner_side = ANY (ARRAY['a'::bpchar, 'b'::bpchar])))`

- **CHECK `result_winner_scores`**: `CHECK ((((winner_side = 'a'::bpchar) AND (score_a > score_b)) OR ((winner_side = 'b'::bpchar) AND (score_b > score_a))))`
- indeks `match_results_match_idx`: `btree (career_id, match_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`
- trigger `match_results_validate` → `validate_match_result()`

## game.matches


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| edition_id | uuid |  |  | FK |
| stage_key | text |  |  |  |
| group_key | text |  | ''::text |  |
| round_no | smallint |  |  |  |
| slot_key | text | ya |  |  |
| org_a | uuid |  |  | FK |
| org_b | uuid |  |  | FK |
| best_of | smallint |  |  |  |
| scheduled_on | date |  |  |  |
| status | text |  | 'scheduled'::text |  |

- **CHECK `match_distinct_teams`**: `CHECK ((org_a <> org_b))`

- **CHECK `matches_best_of_check`**: `CHECK ((best_of = ANY (ARRAY[1, 3, 5, 7])))`

- **FK `matches_career_id_edition_id_org_a_fkey`**: `FOREIGN KEY (career_id, edition_id, org_a) REFERENCES game.career_edition_teams(career_id, edition_id, org_id) ON DELETE CASCADE`

- **FK `matches_career_id_edition_id_org_b_fkey`**: `FOREIGN KEY (career_id, edition_id, org_b) REFERENCES game.career_edition_teams(career_id, edition_id, org_id) ON DELETE CASCADE`

- **UNIQUE `matches_career_id_id_key`**: `UNIQUE (career_id, id)`

- **CHECK `matches_round_no_check`**: `CHECK ((round_no >= 1))`

- **CHECK `matches_status_check`**: `CHECK ((status = ANY (ARRAY['scheduled'::text, 'completed'::text, 'forfeit'::text, 'cancelled'::text])))`
- indeks `matches_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `matches_edition_idx`: `btree (edition_id, stage_key, scheduled_on)`
- indeks `matches_org_a_idx`: `btree (career_id, org_a, scheduled_on)`
- indeks `matches_org_b_idx`: `btree (career_id, org_b, scheduled_on)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.negotiation_offers


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| career_id | uuid |  |  | FK |
| negotiation_id | uuid |  |  | FK |
| round_no | smallint |  |  |  |
| offered_by_org_id | uuid |  |  | FK |
| monthly_salary | bigint |  |  |  |
| transfer_fee | bigint |  | 0 |  |
| contract_years | smallint |  |  |  |
| clauses | jsonb |  | '{}'::jsonb |  |
| game_date | date |  |  |  |
| response | text |  | 'pending'::text |  |

- **FK `negotiation_offers_career_id_negotiation_id_fkey`**: `FOREIGN KEY (career_id, negotiation_id) REFERENCES game.negotiations(career_id, id) ON DELETE CASCADE`

- **FK `negotiation_offers_career_id_offered_by_org_id_fkey`**: `FOREIGN KEY (career_id, offered_by_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `negotiation_offers_contract_years_check`**: `CHECK (((contract_years >= 1) AND (contract_years <= 5)))`

- **CHECK `negotiation_offers_monthly_salary_check`**: `CHECK ((monthly_salary >= 0))`

- **UNIQUE `negotiation_offers_negotiation_id_round_no_offered_by_org_i_key`**: `UNIQUE (negotiation_id, round_no, offered_by_org_id)`

- **CHECK `negotiation_offers_response_check`**: `CHECK ((response = ANY (ARRAY['pending'::text, 'accepted'::text, 'countered'::text, 'rejected'::text])))`

- **CHECK `negotiation_offers_round_no_check`**: `CHECK ((round_no >= 1))`

- **CHECK `negotiation_offers_transfer_fee_check`**: `CHECK ((transfer_fee >= 0))`
- indeks `negotiation_offers_neg_idx`: `btree (career_id, negotiation_id)`
- indeks `negotiation_offers_negotiation_id_round_no_offered_by_org_i_key`: `btree (negotiation_id, round_no, offered_by_org_id)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.negotiations


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| kind | text |  |  |  |
| subject_player_id | uuid | ya |  | FK |
| subject_staff_id | uuid | ya |  | FK |
| from_org_id | uuid | ya |  | FK |
| to_org_id | uuid |  |  | FK |
| status | text |  | 'open'::text |  |
| opened_on | date |  |  |  |
| closes_on | date |  |  |  |
| resolved_on | date | ya |  |  |

- **CHECK `neg_dates`**: `CHECK ((closes_on >= opened_on))`

- **CHECK `neg_one_subject`**: `CHECK ((num_nonnulls(subject_player_id, subject_staff_id) = 1))`

- **CHECK `neg_orgs_differ`**: `CHECK ((from_org_id IS DISTINCT FROM to_org_id))`

- **CHECK `neg_resolved_iff_closed`**: `CHECK (((status = 'open'::text) = (resolved_on IS NULL)))`

- **FK `negotiations_career_id_from_org_id_fkey`**: `FOREIGN KEY (career_id, from_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **UNIQUE `negotiations_career_id_id_key`**: `UNIQUE (career_id, id)`

- **FK `negotiations_career_id_subject_player_id_fkey`**: `FOREIGN KEY (career_id, subject_player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **FK `negotiations_career_id_subject_staff_id_fkey`**: `FOREIGN KEY (career_id, subject_staff_id) REFERENCES game.career_staff(career_id, id) ON DELETE CASCADE`

- **FK `negotiations_career_id_to_org_id_fkey`**: `FOREIGN KEY (career_id, to_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `negotiations_kind_check`**: `CHECK ((kind = ANY (ARRAY['transfer'::text, 'free_agent'::text, 'renewal'::text])))`

- **CHECK `negotiations_status_check`**: `CHECK ((status = ANY (ARRAY['open'::text, 'accepted'::text, 'rejected'::text, 'expired'::text, 'withdrawn'::text, 'completed'::text])))`
- indeks `negotiations_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `negotiations_open_idx`: `btree (career_id, status, closes_on)`
- indeks `negotiations_subject_idx`: `btree (career_id, subject_player_id) WHERE (subject_player_id IS NOT NULL)`
- indeks `negotiations_to_org_idx`: `btree (career_id, to_org_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.org_balances


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid | ya |  |  |
| org_id | uuid | ya |  |  |
| balance | bigint | ya |  |  |
| entries | bigint | ya |  |  |

## game.player_hero_pool


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | PK,FK |
| player_id | uuid |  |  | PK,FK |
| hero_id | text |  |  | PK,FK |
| proficiency | smallint |  |  |  |

- **FK `player_hero_pool_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **FK `player_hero_pool_hero_id_fkey`**: `FOREIGN KEY (hero_id) REFERENCES ref.heroes(id)`

- **CHECK `player_hero_pool_proficiency_check`**: `CHECK (((proficiency >= 0) AND (proficiency <= 100)))`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.player_sim_attributes
ATRIBUT SIMULASI (bukan fakta). Dipisah dari identitas pemain.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | PK,FK |
| player_id | uuid |  |  | PK,FK |
| overall | smallint |  |  |  |
| potential | smallint |  |  |  |
| morale | smallint |  | 50 |  |
| fatigue | smallint |  | 0 |  |
| form | smallint |  | 0 |  |
| lane_skill | jsonb |  | '{}'::jsonb |  |
| personality | text | ya |  |  |
| updated_on | date |  |  |  |

- **FK `player_sim_attributes_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **CHECK `player_sim_attributes_fatigue_check`**: `CHECK (((fatigue >= 0) AND (fatigue <= 100)))`

- **CHECK `player_sim_attributes_form_check`**: `CHECK (((form >= '-10'::integer) AND (form <= 10)))`

- **CHECK `player_sim_attributes_lane_skill_check`**: `CHECK ((jsonb_typeof(lane_skill) = 'object'::text))`

- **CHECK `player_sim_attributes_morale_check`**: `CHECK (((morale >= 0) AND (morale <= 100)))`

- **CHECK `player_sim_attributes_overall_check`**: `CHECK (((overall >= 1) AND (overall <= 100)))`

- **CHECK `player_sim_attributes_potential_check`**: `CHECK (((potential >= 1) AND (potential <= 100)))`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.qualifications


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| to_edition_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| from_edition_id | uuid | ya |  | FK |
| stage | text |  |  |  |
| origin | text |  |  |  |
| qualified_on | date |  |  |  |

- **FK `qualifications_career_id_from_edition_id_fkey`**: `FOREIGN KEY (career_id, from_edition_id) REFERENCES game.career_editions(career_id, id) ON DELETE CASCADE`

- **FK `qualifications_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **FK `qualifications_career_id_to_edition_id_fkey`**: `FOREIGN KEY (career_id, to_edition_id) REFERENCES game.career_editions(career_id, id) ON DELETE CASCADE`

- **CHECK `qualifications_stage_check`**: `CHECK ((stage = ANY (ARRAY['main'::text, 'wildcard'::text])))`

- **UNIQUE `qualifications_to_edition_id_org_id_key`**: `UNIQUE (to_edition_id, org_id)`
- indeks `qualifications_org_idx`: `btree (career_id, org_id)`
- indeks `qualifications_to_edition_id_org_id_key`: `btree (to_edition_id, org_id)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.roster_entries


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| player_id | uuid |  |  | FK |
| lane | ref.lane |  |  |  |
| slot | text |  |  |  |
| joined_on | date |  |  |  |
| left_on | date | ya |  |  |
| end_reason | text | ya |  |  |

- **UNIQUE `roster_entries_career_id_id_key`**: `UNIQUE (career_id, id)`

- **FK `roster_entries_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **FK `roster_entries_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **CHECK `roster_entries_end_reason_check`**: `CHECK ((end_reason = ANY (ARRAY['transferred'::text, 'released'::text, 'retired'::text, 'loan_end'::text, 'season_end'::text, 'contract_end'::text])))`

- **CHECK `roster_entries_slot_check`**: `CHECK ((slot = ANY (ARRAY['starter'::text, 'substitute'::text])))`

- **EXCLUDE `roster_no_overlap`**: `EXCLUDE USING gist (career_id WITH =, player_id WITH =, daterange(joined_on, COALESCE(left_on, 'infinity'::date), '[)'::text) WITH &&)`

- **CHECK `roster_period_valid`**: `CHECK (((left_on IS NULL) OR (left_on > joined_on)))`

- **CHECK `roster_reason_iff_closed`**: `CHECK (((left_on IS NULL) = (end_reason IS NULL)))`
- indeks `roster_entries_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `roster_entries_org_idx`: `btree (career_id, org_id) WHERE (left_on IS NULL)`
- indeks `roster_entries_player_idx`: `btree (career_id, player_id, joined_on DESC)`
- indeks `roster_no_overlap`: `gist (career_id, player_id, daterange(joined_on, COALESCE(left_on, 'infinity'::date), '[)'::text))`
- indeks `roster_one_starter_per_lane`: `btree (org_id, lane) WHERE ((slot = 'starter'::text) AND (left_on IS NULL))` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.scouting_reports


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| scout_org_id | uuid |  |  | FK |
| target_player_id | uuid |  |  | FK |
| game_date | date |  |  |  |
| knowledge | smallint |  |  |  |
| est_overall_min | smallint | ya |  |  |
| est_overall_max | smallint | ya |  |  |
| notes | jsonb |  | '{}'::jsonb |  |

- **CHECK `scouting_range`**: `CHECK (((est_overall_min IS NULL) OR (est_overall_max IS NULL) OR (est_overall_min <= est_overall_max)))`

- **FK `scouting_reports_career_id_scout_org_id_fkey`**: `FOREIGN KEY (career_id, scout_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **FK `scouting_reports_career_id_target_player_id_fkey`**: `FOREIGN KEY (career_id, target_player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **CHECK `scouting_reports_est_overall_max_check`**: `CHECK (((est_overall_max >= 1) AND (est_overall_max <= 100)))`

- **CHECK `scouting_reports_est_overall_min_check`**: `CHECK (((est_overall_min >= 1) AND (est_overall_min <= 100)))`

- **CHECK `scouting_reports_knowledge_check`**: `CHECK (((knowledge >= 0) AND (knowledge <= 100)))`
- indeks `scouting_scout_org_idx`: `btree (career_id, scout_org_id)`
- indeks `scouting_target_idx`: `btree (career_id, target_player_id, game_date DESC)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.season_results


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | PK,FK |
| season_no | smallint |  |  | PK |
| org_id | uuid |  |  | PK,FK |
| edition_id | uuid |  |  | PK,FK |
| final_rank | smallint | ya |  |  |
| result_text | text | ya |  |  |

- **FK `season_results_career_id_edition_id_fkey`**: `FOREIGN KEY (career_id, edition_id) REFERENCES game.career_editions(career_id, id) ON DELETE CASCADE`

- **FK `season_results_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `season_results_final_rank_check`**: `CHECK ((final_rank >= 1))`

- **CHECK `season_results_season_no_check`**: `CHECK ((season_no >= 1))`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.standings


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| career_id | uuid |  |  | FK |
| edition_id | uuid |  |  | PK,FK |
| stage_key | text |  |  | PK |
| group_key | text |  | ''::text | PK |
| org_id | uuid |  |  | PK,FK |
| played | smallint |  | 0 |  |
| wins | smallint |  | 0 |  |
| losses | smallint |  | 0 |  |
| game_wins | smallint |  | 0 |  |
| game_losses | smallint |  | 0 |  |
| points | numeric(6,2) |  | 0 |  |
| rank | smallint | ya |  |  |

- **FK `standings_career_id_edition_id_org_id_fkey`**: `FOREIGN KEY (career_id, edition_id, org_id) REFERENCES game.career_edition_teams(career_id, edition_id, org_id) ON DELETE CASCADE`

- **CHECK `standings_game_losses_check`**: `CHECK ((game_losses >= 0))`

- **CHECK `standings_game_wins_check`**: `CHECK ((game_wins >= 0))`

- **CHECK `standings_losses_check`**: `CHECK ((losses >= 0))`

- **CHECK `standings_played`**: `CHECK ((played = (wins + losses)))`

- **CHECK `standings_played_check`**: `CHECK ((played >= 0))`

- **CHECK `standings_rank_check`**: `CHECK ((rank >= 1))`

- **CHECK `standings_wins_check`**: `CHECK ((wins >= 0))`
- indeks `standings_edition_idx`: `btree (career_id, edition_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.training_sessions


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| player_id | uuid | ya |  | FK |
| week_start | date |  |  |  |
| focus | text |  |  |  |
| intensity | smallint |  |  |  |
| applied | boolean |  | false |  |
| result | jsonb | ya |  |  |

- **CHECK `training_applied_has_result`**: `CHECK (((NOT applied) OR (result IS NOT NULL)))`

- **FK `training_sessions_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **FK `training_sessions_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **CHECK `training_sessions_focus_check`**: `CHECK ((focus = ANY (ARRAY['laning'::text, 'teamfight'::text, 'macro'::text, 'hero_pool'::text, 'communication'::text, 'rest'::text])))`

- **CHECK `training_sessions_intensity_check`**: `CHECK (((intensity >= 1) AND (intensity <= 5)))`
- indeks `training_player_idx`: `btree (career_id, player_id) WHERE (player_id IS NOT NULL)`
- indeks `training_unique`: `btree (career_id, org_id, COALESCE(player_id, '00000000-0000-0000-0000-000000000000'::uuid), week_start)` (UNIQUE)
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.transfers


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| player_id | uuid |  |  | FK |
| from_org_id | uuid | ya |  | FK |
| to_org_id | uuid | ya |  | FK |
| kind | text |  |  |  |
| fee | bigint |  | 0 |  |
| game_date | date |  |  |  |
| status | text |  | 'pending'::text |  |
| negotiation_id | uuid | ya |  | FK |
| contract_id | uuid | ya |  | FK |
| completed_at | timestamp with time zone | ya |  |  |

- **CHECK `transfer_completed_stamp`**: `CHECK (((status = 'completed'::text) = (completed_at IS NOT NULL)))`

- **CHECK `transfer_fee_needs_both`**: `CHECK (((fee = 0) OR ((from_org_id IS NOT NULL) AND (to_org_id IS NOT NULL))))`

- **CHECK `transfer_has_party`**: `CHECK (((from_org_id IS NOT NULL) OR (to_org_id IS NOT NULL)))`

- **CHECK `transfer_orgs_differ`**: `CHECK ((from_org_id IS DISTINCT FROM to_org_id))`

- **FK `transfers_career_id_contract_id_fkey`**: `FOREIGN KEY (career_id, contract_id) REFERENCES game.contracts(career_id, id) ON DELETE CASCADE`

- **FK `transfers_career_id_from_org_id_fkey`**: `FOREIGN KEY (career_id, from_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **UNIQUE `transfers_career_id_id_key`**: `UNIQUE (career_id, id)`

- **FK `transfers_career_id_negotiation_id_fkey`**: `FOREIGN KEY (career_id, negotiation_id) REFERENCES game.negotiations(career_id, id) ON DELETE CASCADE`

- **FK `transfers_career_id_player_id_fkey`**: `FOREIGN KEY (career_id, player_id) REFERENCES game.career_players(career_id, id) ON DELETE CASCADE`

- **FK `transfers_career_id_to_org_id_fkey`**: `FOREIGN KEY (career_id, to_org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **CHECK `transfers_fee_check`**: `CHECK ((fee >= 0))`

- **CHECK `transfers_kind_check`**: `CHECK ((kind = ANY (ARRAY['transfer'::text, 'free_agent_signing'::text, 'release'::text, 'loan'::text, 'retirement'::text])))`

- **CHECK `transfers_status_check`**: `CHECK ((status = ANY (ARRAY['pending'::text, 'completed'::text, 'cancelled'::text])))`
- indeks `transfers_career_id_id_key`: `btree (career_id, id)` (UNIQUE)
- indeks `transfers_from_org_idx`: `btree (career_id, from_org_id, game_date DESC) WHERE (from_org_id IS NOT NULL)`
- indeks `transfers_pending_idx`: `btree (career_id) WHERE (status = 'pending'::text)`
- indeks `transfers_player_idx`: `btree (career_id, player_id, game_date DESC)`
- indeks `transfers_to_org_idx`: `btree (career_id, to_org_id, game_date DESC)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.trophies


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  | gen_random_uuid() | PK |
| career_id | uuid |  |  | FK |
| org_id | uuid |  |  | FK |
| edition_id | uuid |  |  | FK |
| season_no | smallint |  |  |  |
| name | text |  |  |  |
| awarded_on | date |  |  |  |

- **FK `trophies_career_id_edition_id_fkey`**: `FOREIGN KEY (career_id, edition_id) REFERENCES game.career_editions(career_id, id) ON DELETE CASCADE`

- **FK `trophies_career_id_org_id_fkey`**: `FOREIGN KEY (career_id, org_id) REFERENCES game.career_orgs(career_id, id) ON DELETE CASCADE`

- **UNIQUE `trophies_edition_id_org_id_name_key`**: `UNIQUE (edition_id, org_id, name)`

- **CHECK `trophies_season_no_check`**: `CHECK ((season_no >= 1))`
- indeks `trophies_edition_id_org_id_name_key`: `btree (edition_id, org_id, name)` (UNIQUE)
- indeks `trophies_org_idx`: `btree (career_id, org_id)`
- policy `select_own_career` (SELECT, {authenticated}): `private.owns_career(career_id)`

## game.v_current_rosters


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid | ya |  |  |
| career_id | uuid | ya |  |  |
| org_id | uuid | ya |  |  |
| player_id | uuid | ya |  |  |
| lane | ref.lane | ya |  |  |
| slot | text | ya |  |  |
| joined_on | date | ya |  |  |
| left_on | date | ya |  |  |
| end_reason | text | ya |  |  |

## public.profiles


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | uuid |  |  | PK,FK |
| display_name | text | ya |  |  |
| created_at | timestamp with time zone |  | now() |  |
| updated_at | timestamp with time zone |  | now() |  |

- **CHECK `profiles_display_name_check`**: `CHECK (((display_name IS NULL) OR ((char_length(display_name) >= 1) AND (char_length(display_name) <= 40))))`

- **FK `profiles_id_fkey`**: `FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE`
- policy `profiles_select_own` (SELECT, {authenticated}): `(id = ( SELECT auth.uid() AS uid))`
- policy `profiles_update_own` (UPDATE, {authenticated}): `(id = ( SELECT auth.uid() AS uid))`
- trigger `profiles_touch` → `touch_updated_at()`

## ref.awards


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| competition_id | text |  |  | FK |
| edition_id | text | ya |  | FK |
| season_label | text |  |  |  |
| award | text |  |  |  |
| player_id | text | ya |  | FK |
| player_nickname | text | ya |  |  |
| org_id | text | ya |  | FK |
| note | text | ya |  |  |
| status | ref.verification_status |  |  |  |

- **CHECK `award_has_subject`**: `CHECK (((player_id IS NOT NULL) OR (org_id IS NOT NULL) OR (player_nickname IS NOT NULL)))`

- **FK `awards_competition_id_fkey`**: `FOREIGN KEY (competition_id) REFERENCES ref.competitions(id)`

- **FK `awards_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id)`

- **CHECK `awards_id_check`**: `CHECK ((id ~ '^aw-[a-z0-9-]+$'::text))`

- **FK `awards_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`

- **FK `awards_player_id_fkey`**: `FOREIGN KEY (player_id) REFERENCES ref.players(id)`
- indeks `awards_player_idx`: `btree (player_id) WHERE (player_id IS NOT NULL)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `awards_audit` → `log_change()`

## ref.change_log
Audit UPDATE/DELETE pada tabel ref inti. Hanya untuk admin (tanpa akses klien).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| table_name | text |  |  |  |
| record_id | text |  |  |  |
| op | text |  |  |  |
| old_row | jsonb | ya |  |  |
| new_row | jsonb | ya |  |  |
| changed_at | timestamp with time zone |  | now() |  |
| changed_by | text |  | CURRENT_USER |  |
- indeks `change_log_idx`: `btree (table_name, record_id)`

## ref.competition_editions


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| competition_id | text |  |  | FK |
| season_label | text |  |  |  |
| host | text | ya |  |  |
| format_id | text | ya |  | FK |
| format_note | text | ya |  |  |
| team_count | smallint | ya |  |  |
| wildcard_to_main | smallint | ya |  |  |
| champion_name | text | ya |  |  |
| champion_org_id | text | ya |  | FK |
| runner_up_name | text | ya |  |  |
| runner_up_org_id | text | ya |  | FK |
| status | ref.verification_status |  |  |  |
| rules | text[] |  | '{}'::text[] |  |
| dataset_version_id | integer |  |  | FK |

- **FK `competition_editions_champion_org_id_fkey`**: `FOREIGN KEY (champion_org_id) REFERENCES ref.organizations(id)`

- **FK `competition_editions_competition_id_fkey`**: `FOREIGN KEY (competition_id) REFERENCES ref.competitions(id)`

- **UNIQUE `competition_editions_competition_id_season_label_key`**: `UNIQUE (competition_id, season_label)`

- **FK `competition_editions_dataset_version_id_fkey`**: `FOREIGN KEY (dataset_version_id) REFERENCES ref.dataset_versions(id)`

- **FK `competition_editions_format_id_fkey`**: `FOREIGN KEY (format_id) REFERENCES ref.competition_formats(id)`

- **CHECK `competition_editions_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **FK `competition_editions_runner_up_org_id_fkey`**: `FOREIGN KEY (runner_up_org_id) REFERENCES ref.organizations(id)`

- **CHECK `competition_editions_team_count_check`**: `CHECK ((team_count > 0))`

- **CHECK `competition_editions_wildcard_to_main_check`**: `CHECK ((wildcard_to_main >= 0))`

- **CHECK `edition_champion_differs`**: `CHECK (((champion_org_id IS NULL) OR (champion_org_id IS DISTINCT FROM runner_up_org_id)))`

- **CHECK `edition_has_format_or_note`**: `CHECK (((format_id IS NOT NULL) OR (format_note IS NOT NULL)))`
- indeks `competition_editions_competition_id_season_label_key`: `btree (competition_id, season_label)` (UNIQUE)
- indeks `editions_competition_idx`: `btree (competition_id)`
- indeks `editions_format_idx`: `btree (format_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `competition_editions_audit` → `log_change()`

## ref.competition_formats
Format sebagai data (tahap berurutan; bracket sebagai graf pertandingan). Edisi merujuk format, sehingga format dapat berbeda per edisi.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| spec_version | smallint |  | 1 |  |
| stages | jsonb |  |  |  |
| tiebreakers | jsonb | ya |  |  |
| status | ref.verification_status |  |  |  |
| note | text | ya |  |  |

- **CHECK `competition_formats_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **CHECK `competition_formats_spec_version_check`**: `CHECK ((spec_version > 0))`

- **CHECK `formats_stages_valid`**: `CHECK (ref.valid_format_stages(stages))`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `competition_formats_audit` → `log_change()`

## ref.competitions


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| kind | text |  |  |  |
| region_code | text | ya |  |  |
| organizer | text | ya |  |  |
| status | ref.verification_status |  | 'verified_secondary'::ref.verification_status |  |

- **CHECK `competitions_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **CHECK `competitions_kind_check`**: `CHECK ((kind = ANY (ARRAY['league'::text, 'international'::text, 'qualifier'::text])))`

- **UNIQUE `competitions_name_key`**: `UNIQUE (name)`

- **CHECK `competitions_region_code_check`**: `CHECK ((region_code = ANY (ARRAY['ID'::text, 'PH'::text, 'MY'::text, 'MENA'::text, 'KH'::text, 'SG'::text, 'SEA'::text, 'INT'::text])))`
- indeks `competitions_name_key`: `btree (name)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.data_verification
Riwayat perubahan status verifikasi (append-only).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| entity_type | text |  |  |  |
| entity_id | text |  |  |  |
| field_name | text | ya |  |  |
| from_status | ref.verification_status | ya |  |  |
| to_status | ref.verification_status |  |  |  |
| note | text | ya |  |  |
| evidence_source_id | text | ya |  | FK |
| verified_at | timestamp with time zone |  | now() |  |
| verified_by | text |  | CURRENT_USER |  |

- **FK `data_verification_evidence_source_id_fkey`**: `FOREIGN KEY (evidence_source_id) REFERENCES ref.sources(id)`
- indeks `data_verification_entity_idx`: `btree (entity_type, entity_id, verified_at DESC)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.dataset_versions
Batch impor data. Setiap baris ref mencatat batch yang terakhir menulisnya; karier mencatat batch yang dipakai saat dibuat.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | integer |  |  | PK |
| label | text |  |  |  |
| description | text | ya |  |  |
| source_commit | text | ya |  |  |
| created_at | timestamp with time zone |  | now() |  |

- **UNIQUE `dataset_versions_label_key`**: `UNIQUE (label)`
- indeks `dataset_versions_label_key`: `btree (label)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.edition_phases


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| edition_id | text |  |  | PK,FK |
| phase_key | text |  |  | PK |
| starts_on | date |  |  |  |
| ends_on | date |  |  |  |

- **CHECK `edition_phases_check`**: `CHECK ((ends_on >= starts_on))`

- **FK `edition_phases_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id) ON DELETE CASCADE`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.edition_slots
Slot kualifikasi per edisi dan asal (jalur). Berubah antar edisi.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| edition_id | text |  |  | PK,FK |
| stage | text |  |  | PK |
| origin | text |  |  | PK |
| slots | smallint |  |  |  |
| status | ref.verification_status |  | 'verified_secondary'::ref.verification_status |  |

- **FK `edition_slots_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id) ON DELETE CASCADE`

- **CHECK `edition_slots_slots_check`**: `CHECK ((slots > 0))`

- **CHECK `edition_slots_stage_check`**: `CHECK ((stage = ANY (ARRAY['main'::text, 'wildcard'::text])))`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.edition_teams


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| edition_id | text |  |  | PK,FK |
| org_id | text |  |  | PK,FK |
| result_text | text | ya |  |  |

- **FK `edition_teams_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id) ON DELETE CASCADE`

- **FK `edition_teams_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`
- indeks `edition_teams_org_idx`: `btree (org_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.heroes
Belum diisi: data hero belum dikumpulkan (dijadwalkan sebelum Tahap simulasi pertandingan).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| primary_role | text | ya |  |  |
| status | ref.verification_status |  | 'unverified'::ref.verification_status |  |

- **CHECK `heroes_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **UNIQUE `heroes_name_key`**: `UNIQUE (name)`
- indeks `heroes_name_key`: `btree (name)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.org_competition_results


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| org_id | text |  |  | FK |
| competition_id | text |  |  | FK |
| season_label | text |  |  |  |
| edition_id | text | ya |  | FK |
| result_text | text |  |  |  |
| status | ref.verification_status |  |  |  |

- **FK `org_competition_results_competition_id_fkey`**: `FOREIGN KEY (competition_id) REFERENCES ref.competitions(id)`

- **FK `org_competition_results_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id)`

- **UNIQUE `org_competition_results_org_id_competition_id_season_label_key`**: `UNIQUE (org_id, competition_id, season_label)`

- **FK `org_competition_results_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`
- indeks `org_competition_results_org_id_competition_id_season_label_key`: `btree (org_id, competition_id, season_label)` (UNIQUE)
- indeks `org_results_edition_idx`: `btree (edition_id) WHERE (edition_id IS NOT NULL)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.organization_relations


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| org_a | text |  |  | PK,FK |
| org_b | text |  |  | PK,FK |
| basis | text |  |  |  |
| status | ref.verification_status |  | 'unverified'::ref.verification_status |  |

- **CHECK `organization_relations_basis_check`**: `CHECK ((basis = ANY (ARRAY['name_similarity'::text, 'explicit'::text])))`

- **CHECK `organization_relations_check`**: `CHECK ((org_a < org_b))`

- **FK `organization_relations_org_a_fkey`**: `FOREIGN KEY (org_a) REFERENCES ref.organizations(id)`

- **FK `organization_relations_org_b_fkey`**: `FOREIGN KEY (org_b) REFERENCES ref.organizations(id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.organizations


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| display_name | text |  |  |  |
| slug | text |  |  |  |
| short_name | text | ya |  |  |
| brand_key | text | ya |  |  |
| region_code | text |  |  |  |
| league_competition_id | text | ya |  | FK |
| country | text | ya |  |  |
| country_status | ref.verification_status |  | 'unavailable'::ref.verification_status |  |
| logo_url | text | ya |  |  |
| logo_status | ref.verification_status |  | 'permission_required'::ref.verification_status |  |
| status | ref.verification_status |  |  |  |
| import_level | ref.import_level |  |  |  |
| import_flags | text[] |  | '{}'::text[] |  |
| notes | text[] |  | '{}'::text[] |  |
| dataset_version_id | integer |  |  | FK |

- **CHECK `org_logo_needs_permission`**: `CHECK (((logo_url IS NULL) AND (logo_status = 'permission_required'::ref.verification_status)))`

- **FK `organizations_dataset_version_id_fkey`**: `FOREIGN KEY (dataset_version_id) REFERENCES ref.dataset_versions(id)`

- **UNIQUE `organizations_display_name_key`**: `UNIQUE (display_name)`

- **CHECK `organizations_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **FK `organizations_league_competition_id_fkey`**: `FOREIGN KEY (league_competition_id) REFERENCES ref.competitions(id)`

- **CHECK `organizations_name_check`**: `CHECK (((name = btrim(name)) AND (name <> ''::text)))`

- **UNIQUE `organizations_name_key`**: `UNIQUE (name)`

- **CHECK `organizations_region_code_check`**: `CHECK ((region_code = ANY (ARRAY['ID'::text, 'PH'::text, 'MY'::text, 'MENA'::text, 'KH'::text, 'SG'::text])))`

- **CHECK `organizations_slug_check`**: `CHECK ((slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'::text))`

- **UNIQUE `organizations_slug_key`**: `UNIQUE (slug)`
- indeks `organizations_brand_idx`: `btree (brand_key) WHERE (brand_key IS NOT NULL)`
- indeks `organizations_display_name_key`: `btree (display_name)` (UNIQUE)
- indeks `organizations_name_key`: `btree (name)` (UNIQUE)
- indeks `organizations_region_idx`: `btree (region_code)`
- indeks `organizations_slug_key`: `btree (slug)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `organizations_audit` → `log_change()`

## ref.player_aliases


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| player_id | text |  |  | PK,FK |
| alias | text |  |  | PK |
| kind | text |  |  |  |

- **CHECK `player_aliases_kind_check`**: `CHECK ((kind = ANY (ARRAY['spelling_variant'::text, 'ingame_alias'::text])))`

- **FK `player_aliases_player_id_fkey`**: `FOREIGN KEY (player_id) REFERENCES ref.players(id) ON DELETE CASCADE`
- indeks `player_aliases_alias_idx`: `btree (lower(alias))`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.player_identity_links
Dugaan orang yang sama. Berstatus unverified: JANGAN digabung otomatis.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| player_a | text |  |  | PK,FK |
| player_b | text |  |  | PK,FK |
| basis | text |  |  |  |
| status | ref.verification_status |  | 'unverified'::ref.verification_status |  |
| note | text | ya |  |  |

- **CHECK `player_identity_links_basis_check`**: `CHECK ((basis = ANY (ARRAY['name_similarity'::text, 'explicit'::text])))`

- **CHECK `player_identity_links_check`**: `CHECK ((player_a < player_b))`

- **FK `player_identity_links_player_a_fkey`**: `FOREIGN KEY (player_a) REFERENCES ref.players(id) ON DELETE CASCADE`

- **FK `player_identity_links_player_b_fkey`**: `FOREIGN KEY (player_b) REFERENCES ref.players(id) ON DELETE CASCADE`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.player_statistics


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| player_id | text |  |  | FK |
| org_id | text |  |  | FK |
| edition_id | text |  |  | FK |
| scope | text |  |  |  |
| lane | ref.lane |  |  |  |
| games | integer |  |  |  |
| kills | integer |  |  |  |
| deaths | integer |  |  |  |
| assists | integer |  |  |  |
| avg_kda | numeric(5,2) |  |  |  |
| kill_participation_pct | numeric(5,2) |  |  |  |
| avg_kills | numeric(6,2) | ya | 
CASE
    WHEN (games > 0) THEN round(((kills)::numeric / (games)::numeric), 2)
    ELSE NULL::numeric
END *(generated)* |  |
| avg_deaths | numeric(6,2) | ya | 
CASE
    WHEN (games > 0) THEN round(((deaths)::numeric / (games)::numeric), 2)
    ELSE NULL::numeric
END *(generated)* |  |
| avg_assists | numeric(6,2) | ya | 
CASE
    WHEN (games > 0) THEN round(((assists)::numeric / (games)::numeric), 2)
    ELSE NULL::numeric
END *(generated)* |  |
| status | ref.verification_status |  |  |  |

- **CHECK `player_statistics_assists_check`**: `CHECK ((assists >= 0))`

- **CHECK `player_statistics_avg_kda_check`**: `CHECK ((avg_kda >= (0)::numeric))`

- **CHECK `player_statistics_deaths_check`**: `CHECK ((deaths >= 0))`

- **FK `player_statistics_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id)`

- **CHECK `player_statistics_games_check`**: `CHECK ((games >= 0))`

- **CHECK `player_statistics_id_check`**: `CHECK ((id ~ '^st-[a-z0-9-]+$'::text))`

- **CHECK `player_statistics_kill_participation_pct_check`**: `CHECK (((kill_participation_pct >= (0)::numeric) AND (kill_participation_pct <= (100)::numeric)))`

- **CHECK `player_statistics_kills_check`**: `CHECK ((kills >= 0))`

- **FK `player_statistics_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`

- **UNIQUE `player_statistics_player_id_edition_id_scope_key`**: `UNIQUE (player_id, edition_id, scope)`

- **FK `player_statistics_player_id_fkey`**: `FOREIGN KEY (player_id) REFERENCES ref.players(id)`

- **CHECK `stat_kda_consistent`**: `CHECK (((games = 0) OR (deaths = 0) OR (abs(((((kills + assists))::numeric / (deaths)::numeric) - avg_kda)) <= 0.011)))`

- **CHECK `stat_zero_games_zero_values`**: `CHECK (((games > 0) OR ((kills = 0) AND (deaths = 0) AND (assists = 0))))`
- indeks `player_statistics_player_id_edition_id_scope_key`: `btree (player_id, edition_id, scope)` (UNIQUE)
- indeks `player_stats_edition_idx`: `btree (edition_id)`
- indeks `player_stats_org_idx`: `btree (org_id, edition_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `player_statistics_audit` → `log_change()`

## ref.players


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| nickname | text |  |  |  |
| nickname_key | text |  |  |  |
| nickname_confidence | text |  |  |  |
| nickname_case_derived | boolean |  | false |  |
| official_spelling | text | ya |  |  |
| real_name | text | ya |  |  |
| real_name_status | ref.verification_status |  |  |  |
| real_name_note | text | ya |  |  |
| primary_role | ref.lane | ya |  |  |
| primary_role_status | ref.verification_status |  |  |  |
| current_org_id | text |  |  | FK |
| photo_url | text | ya |  |  |
| photo_status | ref.verification_status |  | 'permission_required'::ref.verification_status |  |
| status | ref.verification_status |  |  |  |
| import_level | ref.import_level |  |  |  |
| import_flags | text[] |  | '{}'::text[] |  |
| notes | text[] |  | '{}'::text[] |  |
| dataset_version_id | integer |  |  | FK |

- **CHECK `player_photo_needs_permission`**: `CHECK (((photo_url IS NULL) AND (photo_status = 'permission_required'::ref.verification_status)))`

- **CHECK `player_realname_consistent`**: `CHECK (((real_name IS NOT NULL) = (real_name_status <> 'unavailable'::ref.verification_status)))`

- **FK `players_current_org_id_fkey`**: `FOREIGN KEY (current_org_id) REFERENCES ref.organizations(id)`

- **FK `players_dataset_version_id_fkey`**: `FOREIGN KEY (dataset_version_id) REFERENCES ref.dataset_versions(id)`

- **CHECK `players_id_check`**: `CHECK ((id ~ '^[a-z0-9-]+$'::text))`

- **CHECK `players_nickname_check`**: `CHECK (((nickname = btrim(nickname)) AND (nickname <> ''::text)))`

- **CHECK `players_nickname_confidence_check`**: `CHECK ((nickname_confidence = ANY (ARRAY['high'::text, 'medium'::text])))`

- **CHECK `players_nickname_key_check`**: `CHECK ((nickname_key ~ '^[a-z0-9]+$'::text))`
- indeks `players_key_idx`: `btree (nickname_key)`
- indeks `players_org_idx`: `btree (current_org_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `players_audit` → `log_change()`

## ref.record_sources
Relasi polimorfik entitas->sumber. Tidak ada FK ke entitas; keutuhan diperiksa oleh ref.find_orphan_sources().

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| entity_type | text |  |  | PK |
| entity_id | text |  |  | PK |
| source_id | text |  |  | PK,FK |
| relation | text |  | 'primary'::text |  |

- **CHECK `record_sources_entity_type_check`**: `CHECK ((entity_type = ANY (ARRAY['organization'::text, 'player'::text, 'staff'::text, 'roster_snapshot'::text, 'player_statistic'::text, 'team_statistic'::text, 'award'::text, 'format'::text, 'edition'::text, 'edition_team'::text, 'org_result'::text, 'stated_transfer'::text])))`

- **CHECK `record_sources_relation_check`**: `CHECK ((relation = ANY (ARRAY['primary'::text, 'corroborating'::text])))`

- **FK `record_sources_source_id_fkey`**: `FOREIGN KEY (source_id) REFERENCES ref.sources(id)`
- indeks `record_sources_source_idx`: `btree (source_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.roster_members


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| snapshot_id | text |  |  | PK,FK |
| player_id | text |  |  | PK,FK |
| lane | ref.lane | ya |  |  |
| slot | ref.roster_slot |  |  |  |
| appearance | text | ya |  |  |
| games | integer | ya |  |  |
| nickname_in_source | text |  |  |  |

- **CHECK `roster_members_appearance_check`**: `CHECK ((appearance = ANY (ARRAY['played'::text, 'no_games'::text])))`

- **CHECK `roster_members_games_check`**: `CHECK ((games >= 0))`

- **FK `roster_members_player_id_fkey`**: `FOREIGN KEY (player_id) REFERENCES ref.players(id)`

- **FK `roster_members_snapshot_id_fkey`**: `FOREIGN KEY (snapshot_id) REFERENCES ref.roster_snapshots(id) ON DELETE CASCADE`
- indeks `roster_members_player_idx`: `btree (player_id)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.roster_snapshots
Roster historis per musim dan tanggal. Snapshot tidak diubah; snapshot baru ditambahkan untuk perubahan roster.

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| org_id | text |  |  | FK |
| competition_id | text |  |  | FK |
| edition_id | text | ya |  | FK |
| season_label | text |  |  |  |
| snapshot_type | ref.snapshot_type |  |  |  |
| snapshot_date | date | ya |  |  |
| as_of_note | text | ya |  |  |
| completeness | ref.roster_completeness |  |  |  |
| status | ref.verification_status |  |  |  |
| import_level | ref.import_level |  |  |  |
| import_flags | text[] |  | '{}'::text[] |  |

- **FK `roster_snapshots_competition_id_fkey`**: `FOREIGN KEY (competition_id) REFERENCES ref.competitions(id)`

- **FK `roster_snapshots_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id)`

- **CHECK `roster_snapshots_id_check`**: `CHECK ((id ~ '^ro-[a-z0-9-]+$'::text))`

- **FK `roster_snapshots_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`

- **UNIQUE `roster_snapshots_org_id_season_label_snapshot_type_key`**: `UNIQUE (org_id, season_label, snapshot_type)`
- indeks `roster_snapshots_edition_idx`: `btree (edition_id) WHERE (edition_id IS NOT NULL)`
- indeks `roster_snapshots_org_id_season_label_snapshot_type_key`: `btree (org_id, season_label, snapshot_type)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `roster_snapshots_audit` → `log_change()`

## ref.roster_staff


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| snapshot_id | text |  |  | PK,FK |
| staff_id | text |  |  | PK,FK |

- **FK `roster_staff_snapshot_id_fkey`**: `FOREIGN KEY (snapshot_id) REFERENCES ref.roster_snapshots(id) ON DELETE CASCADE`

- **FK `roster_staff_staff_id_fkey`**: `FOREIGN KEY (staff_id) REFERENCES ref.staff(id) ON DELETE CASCADE`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.sources


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| url | text |  |  |  |
| host | text |  |  |  |
| kind | text |  |  |  |
| reliability | text |  |  |  |
| access_mode | text |  |  |  |
| status | ref.verification_status |  |  |  |
| page_date | date | ya |  |  |
| collected_on | date |  |  |  |

- **CHECK `sources_access_mode_check`**: `CHECK ((access_mode = ANY (ARRAY['fetched_full'::text, 'search_snippet'::text])))`

- **CHECK `sources_host_check`**: `CHECK ((host = lower(host)))`

- **CHECK `sources_id_check`**: `CHECK ((id ~ '^[a-z0-9_]+$'::text))`

- **CHECK `sources_kind_check`**: `CHECK ((kind = ANY (ARRAY['official'::text, 'secondary'::text])))`

- **CHECK `sources_official_consistent`**: `CHECK (((kind = 'official'::text) = (status = 'verified_official'::ref.verification_status)))`

- **CHECK `sources_reliability_check`**: `CHECK ((reliability = ANY (ARRAY['high'::text, 'medium'::text, 'low'::text])))`

- **CHECK `sources_url_check`**: `CHECK ((url ~ '^https://[^ ]+$'::text))`

- **UNIQUE `sources_url_key`**: `UNIQUE (url)`
- indeks `sources_url_key`: `btree (url)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.staff


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | text |  |  | PK |
| name | text |  |  |  |
| role | ref.staff_role |  |  |  |
| org_id | text |  |  | FK |
| season_label | text |  |  |  |
| roster_snapshot_id | text | ya |  | FK |
| photo_url | text | ya |  |  |
| photo_status | ref.verification_status |  | 'permission_required'::ref.verification_status |  |
| status | ref.verification_status |  |  |  |
| import_level | ref.import_level |  |  |  |
| import_flags | text[] |  | '{}'::text[] |  |
| notes | text[] |  | '{}'::text[] |  |
| dataset_version_id | integer |  |  | FK |

- **FK `staff_dataset_version_id_fkey`**: `FOREIGN KEY (dataset_version_id) REFERENCES ref.dataset_versions(id)`

- **CHECK `staff_id_check`**: `CHECK ((id ~ '^co-[a-z0-9_-]+$'::text))`

- **CHECK `staff_name_check`**: `CHECK (((name = btrim(name)) AND (name <> ''::text)))`

- **FK `staff_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`

- **CHECK `staff_photo_needs_permission`**: `CHECK (((photo_url IS NULL) AND (photo_status = 'permission_required'::ref.verification_status)))`

- **FK `staff_roster_snapshot_id_fkey`**: `FOREIGN KEY (roster_snapshot_id) REFERENCES ref.roster_snapshots(id)`
- indeks `staff_org_idx`: `btree (org_id)`
- indeks `staff_snapshot_idx`: `btree (roster_snapshot_id) WHERE (roster_snapshot_id IS NOT NULL)`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`
- trigger `staff_audit` → `log_change()`

## ref.stated_transfers
Perpindahan yang DINYATAKAN sumber (fakta). Berbeda dari game.transfers (simulasi).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| id | bigint |  |  | PK |
| player_id | text |  |  | FK |
| from_org_id | text |  |  | FK |
| to_org_id | text |  |  | FK |
| basis | text |  |  |  |
| status | ref.verification_status |  |  |  |
| statement | text |  |  |  |

- **CHECK `stated_transfers_basis_check`**: `CHECK ((basis = ANY (ARRAY['explicit'::text, 'two_sources_combined'::text, 'nickname_only'::text])))`

- **CHECK `stated_transfers_check`**: `CHECK ((from_org_id <> to_org_id))`

- **FK `stated_transfers_from_org_id_fkey`**: `FOREIGN KEY (from_org_id) REFERENCES ref.organizations(id)`

- **FK `stated_transfers_player_id_fkey`**: `FOREIGN KEY (player_id) REFERENCES ref.players(id)`

- **UNIQUE `stated_transfers_player_id_from_org_id_to_org_id_key`**: `UNIQUE (player_id, from_org_id, to_org_id)`

- **FK `stated_transfers_to_org_id_fkey`**: `FOREIGN KEY (to_org_id) REFERENCES ref.organizations(id)`
- indeks `stated_transfers_player_id_from_org_id_to_org_id_key`: `btree (player_id, from_org_id, to_org_id)` (UNIQUE)
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.team_statistics


| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| org_id | text |  |  | PK,FK |
| edition_id | text |  |  | PK,FK |
| kills | integer |  |  |  |
| deaths | integer |  |  |  |
| assists | integer |  |  |  |
| gold | bigint |  |  |  |
| damage | bigint |  |  |  |
| lords | integer |  |  |  |
| tortoises | integer |  |  |  |
| towers | integer |  |  |  |
| status | ref.verification_status |  |  |  |

- **CHECK `team_statistics_assists_check`**: `CHECK ((assists >= 0))`

- **CHECK `team_statistics_damage_check`**: `CHECK ((damage >= 0))`

- **CHECK `team_statistics_deaths_check`**: `CHECK ((deaths >= 0))`

- **FK `team_statistics_edition_id_fkey`**: `FOREIGN KEY (edition_id) REFERENCES ref.competition_editions(id)`

- **CHECK `team_statistics_gold_check`**: `CHECK ((gold >= 0))`

- **CHECK `team_statistics_kills_check`**: `CHECK ((kills >= 0))`

- **CHECK `team_statistics_lords_check`**: `CHECK ((lords >= 0))`

- **FK `team_statistics_org_id_fkey`**: `FOREIGN KEY (org_id) REFERENCES ref.organizations(id)`

- **CHECK `team_statistics_tortoises_check`**: `CHECK ((tortoises >= 0))`

- **CHECK `team_statistics_towers_check`**: `CHECK ((towers >= 0))`
- policy `ref_read` (SELECT, {anon,authenticated}): `true`

## ref.v_player_org_history
Riwayat organisasi pemain dari snapshot roster (roster_history faktual).

| Kolom | Tipe | Null | Default / turunan | Kunci |
|---|---|---|---|---|
| player_id | text | ya |  |  |
| org_id | text | ya |  |  |
| season_label | text | ya |  |  |
| snapshot_type | ref.snapshot_type | ya |  |  |
| snapshot_date | date | ya |  |  |
| snapshot_id | text | ya |  |  |
| lane | ref.lane | ya |  |  |
| slot | ref.roster_slot | ya |  |  |

## Fungsi
| Fungsi | SECURITY DEFINER | Hak eksekusi |
|---|---|---|
| `game.archive_career(p_user uuid, p_career uuid)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.careers_guard()` | tidak | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.complete_transfer(p_user uuid, p_career uuid, p_expected_revision bigint, p_command uuid, p_transfer uuid)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.finish_command(p_career uuid, p_command uuid, p_type text, p_expected bigint, p_payload jsonb)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.lock_career(p_user uuid, p_career uuid)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.org_balance(p_career uuid, p_org uuid)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.purge_career(p_user uuid, p_career uuid)` | ya | `{postgres=X/postgres,service_role=X/postgres}` |
| `game.validate_match_result()` | tidak | `{postgres=X/postgres,service_role=X/postgres}` |
| `private.handle_new_user()` | ya | `{postgres=X/postgres}` |
| `private.owns_career(p_career uuid)` | ya | `{postgres=X/postgres,authenticated=X/postgres}` |
| `private.prevent_mutation()` | tidak | `{postgres=X/postgres}` |
| `private.touch_updated_at()` | tidak | `{postgres=X/postgres}` |
| `ref.find_orphan_sources()` | tidak | `{=X/postgres,postgres=X/postgres,service_role=X/postgres}` |
| `ref.log_change()` | ya | `(PUBLIC bawaan)` |
| `ref.valid_format_stages(j jsonb)` | tidak | `{=X/postgres,postgres=X/postgres,anon=X/postgres,authenticated=X/postgres}` |
