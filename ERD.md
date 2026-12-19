# ERD
Dibuat otomatis oleh `scripts/db/generate_docs.py` dari katalog PostgreSQL setelah migration diterapkan. Jangan diedit manual.

Hanya kolom kunci (PK, FK) dan kolom penanda yang ditampilkan; daftar kolom lengkap ada di `docs/DATABASE_REFERENCE.md`. Garis `||--o{` = satu-ke-banyak; `|o--o{` = FK boleh kosong. Tabel yang muncul tanpa kolom penanda adalah rujukan ke diagram lain.

## 1. Data faktual (`ref`)
25 tabel, 45 relasi FK.

```mermaid
erDiagram
  ref_awards {
    string id PK
    string competition_id FK
    string edition_id FK
    string player_id FK
    string org_id FK
    string status
  }
  ref_competition_editions {
    string id PK
    string competition_id FK
    string format_id FK
    string champion_org_id FK
    string runner_up_org_id FK
    string status
    int dataset_version_id FK
  }
  ref_competition_formats {
    string id PK
    string name
    string status
  }
  ref_competitions {
    string id PK
    string name
    string status
  }
  ref_data_verification {
    int id PK
    string evidence_source_id FK
  }
  ref_dataset_versions {
    int id PK
  }
  ref_edition_phases {
    string edition_id PK,FK
    string phase_key PK
  }
  ref_edition_slots {
    string edition_id PK,FK
    string stage PK
    string origin PK
    string status
  }
  ref_edition_teams {
    string edition_id PK,FK
    string org_id PK,FK
  }
  ref_heroes {
    string id PK
    string name
    string status
  }
  ref_org_competition_results {
    int id PK
    string org_id FK
    string competition_id FK
    string edition_id FK
    string status
  }
  ref_organization_relations {
    string org_a PK,FK
    string org_b PK,FK
    string status
  }
  ref_organizations {
    string id PK
    string name
    string display_name
    string league_competition_id FK
    string status
    int dataset_version_id FK
  }
  ref_player_aliases {
    string player_id PK,FK
    string alias PK
  }
  ref_player_identity_links {
    string player_a PK,FK
    string player_b PK,FK
    string status
  }
  ref_player_statistics {
    string id PK
    string player_id FK
    string org_id FK
    string edition_id FK
    string status
  }
  ref_players {
    string id PK
    string nickname
    string current_org_id FK
    string status
    int dataset_version_id FK
  }
  ref_record_sources {
    string entity_type PK
    string entity_id PK
    string source_id PK,FK
  }
  ref_roster_members {
    string snapshot_id PK,FK
    string player_id PK,FK
  }
  ref_roster_snapshots {
    string id PK
    string org_id FK
    string competition_id FK
    string edition_id FK
    string status
  }
  ref_roster_staff {
    string snapshot_id PK,FK
    string staff_id PK,FK
  }
  ref_sources {
    string id PK
    string name
    string status
  }
  ref_staff {
    string id PK
    string name
    string org_id FK
    string roster_snapshot_id FK
    string status
    int dataset_version_id FK
  }
  ref_stated_transfers {
    int id PK
    string player_id FK
    string from_org_id FK
    string to_org_id FK
    string status
  }
  ref_team_statistics {
    string org_id PK,FK
    string edition_id PK,FK
    string status
  }
  ref_competition_editions |o--o{ ref_awards : "edition_id"
  ref_competition_editions ||--o{ ref_edition_phases : "edition_id"
  ref_competition_editions ||--o{ ref_edition_slots : "edition_id"
  ref_competition_editions ||--o{ ref_edition_teams : "edition_id"
  ref_competition_editions |o--o{ ref_org_competition_results : "edition_id"
  ref_competition_editions ||--o{ ref_player_statistics : "edition_id"
  ref_competition_editions |o--o{ ref_roster_snapshots : "edition_id"
  ref_competition_editions ||--o{ ref_team_statistics : "edition_id"
  ref_competition_formats |o--o{ ref_competition_editions : "format_id"
  ref_competitions ||--o{ ref_awards : "competition_id"
  ref_competitions ||--o{ ref_competition_editions : "competition_id"
  ref_competitions ||--o{ ref_org_competition_results : "competition_id"
  ref_competitions |o--o{ ref_organizations : "league_competition_id"
  ref_competitions ||--o{ ref_roster_snapshots : "competition_id"
  ref_dataset_versions ||--o{ ref_competition_editions : "dataset_version_id"
  ref_dataset_versions ||--o{ ref_organizations : "dataset_version_id"
  ref_dataset_versions ||--o{ ref_players : "dataset_version_id"
  ref_dataset_versions ||--o{ ref_staff : "dataset_version_id"
  ref_organizations |o--o{ ref_awards : "org_id"
  ref_organizations |o--o{ ref_competition_editions : "champion_org_id"
  ref_organizations |o--o{ ref_competition_editions : "runner_up_org_id"
  ref_organizations ||--o{ ref_edition_teams : "org_id"
  ref_organizations ||--o{ ref_org_competition_results : "org_id"
  ref_organizations ||--o{ ref_organization_relations : "org_a"
  ref_organizations ||--o{ ref_organization_relations : "org_b"
  ref_organizations ||--o{ ref_player_statistics : "org_id"
  ref_organizations ||--o{ ref_players : "current_org_id"
  ref_organizations ||--o{ ref_roster_snapshots : "org_id"
  ref_organizations ||--o{ ref_staff : "org_id"
  ref_organizations ||--o{ ref_stated_transfers : "from_org_id"
  ref_organizations ||--o{ ref_stated_transfers : "to_org_id"
  ref_organizations ||--o{ ref_team_statistics : "org_id"
  ref_players |o--o{ ref_awards : "player_id"
  ref_players ||--o{ ref_player_aliases : "player_id"
  ref_players ||--o{ ref_player_identity_links : "player_a"
  ref_players ||--o{ ref_player_identity_links : "player_b"
  ref_players ||--o{ ref_player_statistics : "player_id"
  ref_players ||--o{ ref_roster_members : "player_id"
  ref_players ||--o{ ref_stated_transfers : "player_id"
  ref_roster_snapshots ||--o{ ref_roster_members : "snapshot_id"
  ref_roster_snapshots ||--o{ ref_roster_staff : "snapshot_id"
  ref_roster_snapshots |o--o{ ref_staff : "roster_snapshot_id"
  ref_sources |o--o{ ref_data_verification : "evidence_source_id"
  ref_sources ||--o{ ref_record_sources : "source_id"
  ref_staff ||--o{ ref_roster_staff : "staff_id"
```

## 2. Karier: organisasi, pemain, staf, roster, kontrak (`game`)
10 tabel, 18 relasi FK.

```mermaid
erDiagram
  game_career_orgs {
    uuid id PK
    uuid career_id FK
    string ref_org_id FK
    string name
  }
  game_career_players {
    uuid id PK
    uuid career_id FK
    string ref_player_id FK
    string nickname
    string status
  }
  game_career_secrets {
    uuid career_id PK,FK
  }
  game_career_staff {
    uuid id PK
    uuid career_id FK
    string ref_staff_id FK
    string name
    string status
  }
  game_careers {
    uuid id PK
    uuid user_id FK
    string name
    string start_ref_org_id FK
    int dataset_version_id FK
    string status
  }
  game_contracts {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
    uuid player_id FK
    uuid staff_id FK
    string status
  }
  game_player_hero_pool {
    uuid career_id PK,FK
    uuid player_id PK,FK
    string hero_id PK,FK
  }
  game_player_sim_attributes {
    uuid career_id PK,FK
    uuid player_id PK,FK
  }
  game_roster_entries {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
    uuid player_id FK
  }
  public_profiles {
    uuid id PK,FK
    string display_name
  }
  ref_dataset_versions {
    int id PK
  }
  ref_organizations {
    string id PK
    string league_competition_id FK
    int dataset_version_id FK
  }
  ref_players {
    string id PK
    string current_org_id FK
    int dataset_version_id FK
  }
  ref_staff {
    string id PK
    string org_id FK
    string roster_snapshot_id FK
    int dataset_version_id FK
  }
  ref_heroes {
    string id PK
  }
  game_career_orgs ||--o{ game_contracts : "career_id,org_id"
  game_career_orgs ||--o{ game_roster_entries : "career_id,org_id"
  game_career_players |o--o{ game_contracts : "career_id,player_id"
  game_career_players ||--o{ game_player_hero_pool : "career_id,player_id"
  game_career_players ||--o{ game_player_sim_attributes : "career_id,player_id"
  game_career_players ||--o{ game_roster_entries : "career_id,player_id"
  game_career_staff |o--o{ game_contracts : "career_id,staff_id"
  game_careers ||--o{ game_career_orgs : "career_id"
  game_careers ||--o{ game_career_players : "career_id"
  game_careers ||--o{ game_career_secrets : "career_id"
  game_careers ||--o{ game_career_staff : "career_id"
  public_profiles ||--o{ game_careers : "user_id"
  ref_dataset_versions ||--o{ game_careers : "dataset_version_id"
  ref_heroes ||--o{ game_player_hero_pool : "hero_id"
  ref_organizations |o--o{ game_career_orgs : "ref_org_id"
  ref_organizations |o--o{ game_careers : "start_ref_org_id"
  ref_players |o--o{ game_career_players : "ref_player_id"
  ref_staff |o--o{ game_career_staff : "ref_staff_id"
```

## 3. Kompetisi dalam karier (`game`)
10 tabel, 19 relasi FK.

```mermaid
erDiagram
  game_career_edition_teams {
    uuid career_id FK
    uuid edition_id PK,FK
    uuid org_id PK,FK
  }
  game_career_editions {
    uuid id PK
    uuid career_id FK
    string ref_edition_id FK
    string name
    string status
  }
  game_careers {
    uuid id PK
    uuid user_id FK
    string name
    string start_ref_org_id FK
    int dataset_version_id FK
    string status
  }
  game_match_games {
    int id PK
    uuid career_id FK
    uuid match_id FK
  }
  game_match_results {
    uuid match_id PK,FK
    uuid career_id FK
  }
  game_matches {
    uuid id PK
    uuid career_id FK
    uuid edition_id FK
    uuid org_a FK
    uuid org_b FK
    string status
  }
  game_qualifications {
    uuid id PK
    uuid career_id FK
    uuid to_edition_id FK
    uuid org_id FK
    uuid from_edition_id FK
  }
  game_season_results {
    uuid career_id PK,FK
    int season_no PK
    uuid org_id PK,FK
    uuid edition_id PK,FK
  }
  game_standings {
    uuid career_id FK
    uuid edition_id PK,FK
    string stage_key PK
    string group_key PK
    uuid org_id PK,FK
  }
  game_trophies {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
    uuid edition_id FK
    string name
  }
  ref_dataset_versions {
    int id PK
  }
  ref_organizations {
    string id PK
    string league_competition_id FK
    int dataset_version_id FK
  }
  ref_competition_editions {
    string id PK
    string competition_id FK
    string format_id FK
    string champion_org_id FK
    string runner_up_org_id FK
    int dataset_version_id FK
  }
  public_profiles {
    uuid id PK,FK
  }
  game_career_orgs {
    uuid id PK
    uuid career_id FK
    string ref_org_id FK
  }
  game_career_edition_teams ||--o{ game_matches : "career_id,edition_id,org_a"
  game_career_edition_teams ||--o{ game_matches : "career_id,edition_id,org_b"
  game_career_edition_teams ||--o{ game_standings : "career_id,edition_id,org_id"
  game_career_editions ||--o{ game_career_edition_teams : "career_id,edition_id"
  game_career_editions |o--o{ game_qualifications : "career_id,from_edition_id"
  game_career_editions ||--o{ game_qualifications : "career_id,to_edition_id"
  game_career_editions ||--o{ game_season_results : "career_id,edition_id"
  game_career_editions ||--o{ game_trophies : "career_id,edition_id"
  game_career_orgs ||--o{ game_career_edition_teams : "career_id,org_id"
  game_career_orgs ||--o{ game_qualifications : "career_id,org_id"
  game_career_orgs ||--o{ game_season_results : "career_id,org_id"
  game_career_orgs ||--o{ game_trophies : "career_id,org_id"
  game_careers ||--o{ game_career_editions : "career_id"
  game_matches ||--o{ game_match_games : "career_id,match_id"
  game_matches ||--o{ game_match_results : "career_id,match_id"
  public_profiles ||--o{ game_careers : "user_id"
  ref_competition_editions |o--o{ game_career_editions : "ref_edition_id"
  ref_dataset_versions ||--o{ game_careers : "dataset_version_id"
  ref_organizations |o--o{ game_careers : "start_ref_org_id"
```

## 4. Keuangan, transfer, negosiasi, riwayat (`game`)
14 tabel, 30 relasi FK.

```mermaid
erDiagram
  game_career_events {
    int id PK
    uuid career_id FK
  }
  game_career_history {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
  }
  game_career_orgs {
    uuid id PK
    uuid career_id FK
    string ref_org_id FK
    string name
  }
  game_career_players {
    uuid id PK
    uuid career_id FK
    string ref_player_id FK
    string nickname
    string status
  }
  game_careers {
    uuid id PK
    uuid user_id FK
    string name
    string start_ref_org_id FK
    int dataset_version_id FK
    string status
  }
  game_command_log {
    uuid career_id PK,FK
    uuid command_id PK
  }
  game_contracts {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
    uuid player_id FK
    uuid staff_id FK
    string status
  }
  game_inbox_messages {
    uuid id PK
    uuid career_id FK
  }
  game_ledger_entries {
    int id PK
    uuid career_id FK
    uuid org_id FK
  }
  game_negotiation_offers {
    int id PK
    uuid career_id FK
    uuid negotiation_id FK
    uuid offered_by_org_id FK
  }
  game_negotiations {
    uuid id PK
    uuid career_id FK
    uuid subject_player_id FK
    uuid subject_staff_id FK
    uuid from_org_id FK
    uuid to_org_id FK
    string status
  }
  game_scouting_reports {
    uuid id PK
    uuid career_id FK
    uuid scout_org_id FK
    uuid target_player_id FK
  }
  game_training_sessions {
    uuid id PK
    uuid career_id FK
    uuid org_id FK
    uuid player_id FK
  }
  game_transfers {
    uuid id PK
    uuid career_id FK
    uuid player_id FK
    uuid from_org_id FK
    uuid to_org_id FK
    string status
    uuid negotiation_id FK
    uuid contract_id FK
  }
  ref_dataset_versions {
    int id PK
  }
  ref_organizations {
    string id PK
    string league_competition_id FK
    int dataset_version_id FK
  }
  ref_players {
    string id PK
    string current_org_id FK
    int dataset_version_id FK
  }
  public_profiles {
    uuid id PK,FK
  }
  game_career_staff {
    uuid id PK
    uuid career_id FK
    string ref_staff_id FK
  }
  game_career_orgs ||--o{ game_career_history : "career_id,org_id"
  game_career_orgs ||--o{ game_contracts : "career_id,org_id"
  game_career_orgs ||--o{ game_ledger_entries : "career_id,org_id"
  game_career_orgs ||--o{ game_negotiation_offers : "career_id,offered_by_org_id"
  game_career_orgs |o--o{ game_negotiations : "career_id,from_org_id"
  game_career_orgs ||--o{ game_negotiations : "career_id,to_org_id"
  game_career_orgs ||--o{ game_scouting_reports : "career_id,scout_org_id"
  game_career_orgs ||--o{ game_training_sessions : "career_id,org_id"
  game_career_orgs |o--o{ game_transfers : "career_id,from_org_id"
  game_career_orgs |o--o{ game_transfers : "career_id,to_org_id"
  game_career_players |o--o{ game_contracts : "career_id,player_id"
  game_career_players |o--o{ game_negotiations : "career_id,subject_player_id"
  game_career_players ||--o{ game_scouting_reports : "career_id,target_player_id"
  game_career_players |o--o{ game_training_sessions : "career_id,player_id"
  game_career_players ||--o{ game_transfers : "career_id,player_id"
  game_career_staff |o--o{ game_contracts : "career_id,staff_id"
  game_career_staff |o--o{ game_negotiations : "career_id,subject_staff_id"
  game_careers ||--o{ game_career_events : "career_id"
  game_careers ||--o{ game_career_orgs : "career_id"
  game_careers ||--o{ game_career_players : "career_id"
  game_careers ||--o{ game_command_log : "career_id"
  game_careers ||--o{ game_inbox_messages : "career_id"
  game_contracts |o--o{ game_transfers : "career_id,contract_id"
  game_negotiations ||--o{ game_negotiation_offers : "career_id,negotiation_id"
  game_negotiations |o--o{ game_transfers : "career_id,negotiation_id"
  public_profiles ||--o{ game_careers : "user_id"
  ref_dataset_versions ||--o{ game_careers : "dataset_version_id"
  ref_organizations |o--o{ game_career_orgs : "ref_org_id"
  ref_organizations |o--o{ game_careers : "start_ref_org_id"
  ref_players |o--o{ game_career_players : "ref_player_id"
```

## Pemisahan fakta dan simulasi
```mermaid
flowchart LR
  subgraph ref["ref — FAKTA (baca-saja untuk klien)"]
    RP[ref.players] --- RO[ref.organizations] --- RR[ref.roster_snapshots] --- RS[ref.player_statistics]
  end
  subgraph game["game — SIMULASI & state karier (milik pengguna)"]
    GP[game.career_players] --- GA[game.player_sim_attributes]
    GO[game.career_orgs] --- GR[game.roster_entries]
  end
  RP -. "ref_player_id (lineage, salinan saat karier dibuat)" .-> GP
  RO -. "ref_org_id" .-> GO
```
