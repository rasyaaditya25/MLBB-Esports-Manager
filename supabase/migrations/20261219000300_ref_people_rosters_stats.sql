-- Data faktual: pemain, staf, roster (snapshot bertanggal), statistik, penghargaan.
create table ref.players (
  id            text primary key check (id ~ '^[a-z0-9-]+$'),
  nickname      text not null check (nickname = btrim(nickname) and nickname <> ''),
  nickname_key  text not null check (nickname_key ~ '^[a-z0-9]+$'),
  nickname_confidence text not null check (nickname_confidence in ('high','medium')),
  nickname_case_derived boolean not null default false,
  official_spelling text,
  real_name     text,
  real_name_status ref.verification_status not null,
  real_name_note text,
  primary_role  ref.lane,
  primary_role_status ref.verification_status not null,
  current_org_id text not null references ref.organizations(id),
  photo_url     text,
  photo_status  ref.verification_status not null default 'permission_required',
  status        ref.verification_status not null,
  import_level  ref.import_level not null,
  import_flags  text[] not null default '{}',
  notes         text[] not null default '{}',
  dataset_version_id int not null references ref.dataset_versions(id),
  constraint player_photo_needs_permission check (photo_url is null and photo_status = 'permission_required'),
  constraint player_realname_consistent check ((real_name is not null) = (real_name_status <> 'unavailable'))
);
create index players_org_idx on ref.players(current_org_id);
create index players_key_idx on ref.players(nickname_key);

create table ref.player_aliases (
  player_id text not null references ref.players(id) on delete cascade,
  alias     text not null,
  kind      text not null check (kind in ('spelling_variant','ingame_alias')),
  primary key (player_id, alias)
);
create index player_aliases_alias_idx on ref.player_aliases(lower(alias));

create table ref.player_identity_links (
  player_a text not null references ref.players(id) on delete cascade,
  player_b text not null references ref.players(id) on delete cascade,
  basis    text not null check (basis in ('name_similarity','explicit')),
  status   ref.verification_status not null default 'unverified',
  note     text,
  primary key (player_a, player_b),
  check (player_a < player_b)
);
comment on table ref.player_identity_links is 'Dugaan orang yang sama. Berstatus unverified: JANGAN digabung otomatis.';

create table ref.roster_snapshots (
  id            text primary key check (id ~ '^ro-[a-z0-9-]+$'),
  org_id        text not null references ref.organizations(id),
  competition_id text not null references ref.competitions(id),
  edition_id    text references ref.competition_editions(id),
  season_label  text not null,
  snapshot_type ref.snapshot_type not null,
  snapshot_date date,
  as_of_note    text,
  completeness  ref.roster_completeness not null,
  status        ref.verification_status not null,
  import_level  ref.import_level not null,
  import_flags  text[] not null default '{}',
  unique (org_id, season_label, snapshot_type)
);
create index roster_snapshots_edition_idx on ref.roster_snapshots(edition_id) where edition_id is not null;
comment on table ref.roster_snapshots is 'Roster historis per musim dan tanggal. Snapshot tidak diubah; snapshot baru ditambahkan untuk perubahan roster.';

create table ref.roster_members (
  snapshot_id text not null references ref.roster_snapshots(id) on delete cascade,
  player_id   text not null references ref.players(id),
  lane        ref.lane,
  slot        ref.roster_slot not null,
  appearance  text check (appearance in ('played','no_games')),
  games       int check (games >= 0),
  nickname_in_source text not null,
  primary key (snapshot_id, player_id)
);
create index roster_members_player_idx on ref.roster_members(player_id);

create table ref.staff (
  id          text primary key check (id ~ '^co-[a-z0-9_-]+$'),
  name        text not null check (name = btrim(name) and name <> ''),
  role        ref.staff_role not null,
  org_id      text not null references ref.organizations(id),
  season_label text not null,
  roster_snapshot_id text references ref.roster_snapshots(id),
  photo_url   text,
  photo_status ref.verification_status not null default 'permission_required',
  status      ref.verification_status not null,
  import_level ref.import_level not null,
  import_flags text[] not null default '{}',
  notes       text[] not null default '{}',
  dataset_version_id int not null references ref.dataset_versions(id),
  constraint staff_photo_needs_permission check (photo_url is null and photo_status = 'permission_required')
);
create index staff_org_idx on ref.staff(org_id);
create index staff_snapshot_idx on ref.staff(roster_snapshot_id) where roster_snapshot_id is not null;

create table ref.roster_staff (
  snapshot_id text not null references ref.roster_snapshots(id) on delete cascade,
  staff_id    text not null references ref.staff(id) on delete cascade,
  primary key (snapshot_id, staff_id)
);

create table ref.stated_transfers (
  id          bigint generated always as identity primary key,
  player_id   text not null references ref.players(id),
  from_org_id text not null references ref.organizations(id),
  to_org_id   text not null references ref.organizations(id),
  basis       text not null check (basis in ('explicit','two_sources_combined','nickname_only')),
  status      ref.verification_status not null,
  statement   text not null,
  check (from_org_id <> to_org_id),
  unique (player_id, from_org_id, to_org_id)
);
comment on table ref.stated_transfers is 'Perpindahan yang DINYATAKAN sumber (fakta). Berbeda dari game.transfers (simulasi).';

create view ref.v_player_org_history with (security_invoker = true) as
  select m.player_id, s.org_id, s.season_label, s.snapshot_type, s.snapshot_date, s.id as snapshot_id, m.lane, m.slot
  from ref.roster_members m join ref.roster_snapshots s on s.id = m.snapshot_id;
comment on view ref.v_player_org_history is 'Riwayat organisasi pemain dari snapshot roster (roster_history faktual).';

create table ref.player_statistics (
  id          text primary key check (id ~ '^st-[a-z0-9-]+$'),
  player_id   text not null references ref.players(id),
  org_id      text not null references ref.organizations(id),
  edition_id  text not null references ref.competition_editions(id),
  scope       text not null,
  lane        ref.lane not null,
  games       int not null check (games >= 0),
  kills       int not null check (kills >= 0),
  deaths      int not null check (deaths >= 0),
  assists     int not null check (assists >= 0),
  avg_kda     numeric(5,2) not null check (avg_kda >= 0),
  kill_participation_pct numeric(5,2) not null check (kill_participation_pct between 0 and 100),
  -- kolom turunan (dihitung dari fakta, bukan atribut simulasi)
  avg_kills   numeric(6,2) generated always as (case when games > 0 then round(kills::numeric / games, 2) end) stored,
  avg_deaths  numeric(6,2) generated always as (case when games > 0 then round(deaths::numeric / games, 2) end) stored,
  avg_assists numeric(6,2) generated always as (case when games > 0 then round(assists::numeric / games, 2) end) stored,
  status      ref.verification_status not null,
  unique (player_id, edition_id, scope),
  constraint stat_zero_games_zero_values check (games > 0 or (kills = 0 and deaths = 0 and assists = 0)),
  constraint stat_kda_consistent check (games = 0 or deaths = 0 or abs((kills + assists)::numeric / deaths - avg_kda) <= 0.011)
);
create index player_stats_edition_idx on ref.player_statistics(edition_id);
create index player_stats_org_idx on ref.player_statistics(org_id, edition_id);

create table ref.team_statistics (
  org_id      text not null references ref.organizations(id),
  edition_id  text not null references ref.competition_editions(id),
  kills       int not null check (kills >= 0),
  deaths      int not null check (deaths >= 0),
  assists     int not null check (assists >= 0),
  gold        bigint not null check (gold >= 0),
  damage      bigint not null check (damage >= 0),
  lords       int not null check (lords >= 0),
  tortoises   int not null check (tortoises >= 0),
  towers      int not null check (towers >= 0),
  status      ref.verification_status not null,
  primary key (org_id, edition_id)
);

create table ref.awards (
  id             text primary key check (id ~ '^aw-[a-z0-9-]+$'),
  competition_id text not null references ref.competitions(id),
  edition_id     text references ref.competition_editions(id),
  season_label   text not null,
  award          text not null,
  player_id      text references ref.players(id),
  player_nickname text,
  org_id         text references ref.organizations(id),
  note           text,
  status         ref.verification_status not null,
  constraint award_has_subject check (player_id is not null or org_id is not null or player_nickname is not null)
);
create index awards_player_idx on ref.awards(player_id) where player_id is not null;

create table ref.heroes (
  id           text primary key check (id ~ '^[a-z0-9-]+$'),
  name         text not null unique,
  primary_role text,
  status       ref.verification_status not null default 'unverified'
);
comment on table ref.heroes is 'Belum diisi: data hero belum dikumpulkan (dijadwalkan sebelum Tahap simulasi pertandingan).';

create table ref.change_log (
  id         bigint generated always as identity primary key,
  table_name text not null,
  record_id  text not null,
  op         text not null,
  old_row    jsonb,
  new_row    jsonb,
  changed_at timestamptz not null default now(),
  changed_by text not null default current_user
);
create index change_log_idx on ref.change_log(table_name, record_id);
comment on table ref.change_log is 'Audit UPDATE/DELETE pada tabel ref inti. Hanya untuk admin (tanpa akses klien).';

create function ref.log_change() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into ref.change_log(table_name, record_id, op, old_row, new_row)
  values (tg_table_name, coalesce(to_jsonb(old)->>'id', to_jsonb(old)->>'snapshot_id', '?'), tg_op, to_jsonb(old), case when tg_op = 'UPDATE' then to_jsonb(new) end);
  return coalesce(new, old);
end $$;
do $$ declare t text; begin
  foreach t in array array['organizations','players','staff','roster_snapshots','competition_editions','competition_formats','player_statistics','awards'] loop
    execute format('create trigger %I after update or delete on ref.%I for each row execute function ref.log_change()', t || '_audit', t);
  end loop;
end $$;

create function ref.find_orphan_sources() returns table(entity_type text, entity_id text) language sql stable as $$
  select rs.entity_type, rs.entity_id from ref.record_sources rs
  where not case rs.entity_type
    when 'organization' then exists (select 1 from ref.organizations x where x.id = rs.entity_id)
    when 'player' then exists (select 1 from ref.players x where x.id = rs.entity_id)
    when 'staff' then exists (select 1 from ref.staff x where x.id = rs.entity_id)
    when 'roster_snapshot' then exists (select 1 from ref.roster_snapshots x where x.id = rs.entity_id)
    when 'player_statistic' then exists (select 1 from ref.player_statistics x where x.id = rs.entity_id)
    when 'team_statistic' then exists (select 1 from ref.team_statistics x where x.org_id || ':' || x.edition_id = rs.entity_id)
    when 'award' then exists (select 1 from ref.awards x where x.id = rs.entity_id)
    when 'format' then exists (select 1 from ref.competition_formats x where x.id = rs.entity_id)
    when 'edition' then exists (select 1 from ref.competition_editions x where x.id = rs.entity_id)
    when 'edition_team' then exists (select 1 from ref.edition_teams x where x.edition_id || ':' || x.org_id = rs.entity_id)
    when 'stated_transfer' then exists (select 1 from ref.stated_transfers x where x.id::text = rs.entity_id)
    when 'org_result' then exists (select 1 from ref.org_competition_results x where x.id::text = rs.entity_id)
    else false end;
$$;
