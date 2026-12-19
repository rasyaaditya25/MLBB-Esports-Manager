-- Data faktual: sumber, kompetisi, format, organisasi, edisi.
create table ref.dataset_versions (
  id           int generated always as identity primary key,
  label        text not null unique,
  description  text,
  source_commit text,
  created_at   timestamptz not null default now()
);
comment on table ref.dataset_versions is 'Batch impor data. Setiap baris ref mencatat batch yang terakhir menulisnya; karier mencatat batch yang dipakai saat dibuat.';

create table ref.sources (
  id          text primary key check (id ~ '^[a-z0-9_]+$'),
  name        text not null,
  url         text not null unique check (url ~ '^https://[^ ]+$'),
  host        text not null check (host = lower(host)),
  kind        text not null check (kind in ('official','secondary')),
  reliability text not null check (reliability in ('high','medium','low')),
  access_mode text not null check (access_mode in ('fetched_full','search_snippet')),
  status      ref.verification_status not null,
  page_date   date,
  collected_on date not null,
  -- hanya sumber berstatus resmi yang boleh berjenis official, dan sebaliknya
  constraint sources_official_consistent check ((kind = 'official') = (status = 'verified_official'))
);

create table ref.record_sources (
  entity_type text not null check (entity_type in ('organization','player','staff','roster_snapshot','player_statistic','team_statistic','award','format','edition','edition_team','org_result','stated_transfer')),
  entity_id   text not null,
  source_id   text not null references ref.sources(id),
  relation    text not null default 'primary' check (relation in ('primary','corroborating')),
  primary key (entity_type, entity_id, source_id)
);
create index record_sources_source_idx on ref.record_sources(source_id);
comment on table ref.record_sources is 'Relasi polimorfik entitas->sumber. Tidak ada FK ke entitas; keutuhan diperiksa oleh ref.find_orphan_sources().';

create table ref.data_verification (
  id            bigint generated always as identity primary key,
  entity_type   text not null,
  entity_id     text not null,
  field_name    text,
  from_status   ref.verification_status,
  to_status     ref.verification_status not null,
  note          text,
  evidence_source_id text references ref.sources(id),
  verified_at   timestamptz not null default now(),
  verified_by   text not null default current_user
);
create index data_verification_entity_idx on ref.data_verification(entity_type, entity_id, verified_at desc);
comment on table ref.data_verification is 'Riwayat perubahan status verifikasi (append-only).';

create table ref.competitions (
  id          text primary key check (id ~ '^[a-z0-9-]+$'),
  name        text not null unique,
  kind        text not null check (kind in ('league','international','qualifier')),
  region_code text check (region_code in ('ID','PH','MY','MENA','KH','SG','SEA','INT')),
  organizer   text,
  status      ref.verification_status not null default 'verified_secondary'
);

create function ref.valid_format_stages(j jsonb) returns boolean language sql immutable as $$
  select j is not null and jsonb_typeof(j) = 'array' and jsonb_array_length(j) > 0
     and not exists (
       select 1 from jsonb_array_elements(j) e
       where jsonb_typeof(e) <> 'object' or not (e ? 'id') or not (e ? 'type')
          or (e->>'type') not in ('round_robin','bracket','bracket_unspecified','cross_group_gauntlet','single_elimination','double_elimination','double_elimination_group','swiss'));
$$;

create table ref.competition_formats (
  id           text primary key check (id ~ '^[a-z0-9-]+$'),
  name         text not null,
  spec_version smallint not null default 1 check (spec_version > 0),
  stages       jsonb not null,
  tiebreakers  jsonb,
  status       ref.verification_status not null,
  note         text,
  constraint formats_stages_valid check (ref.valid_format_stages(stages))
);
comment on table ref.competition_formats is 'Format sebagai data (tahap berurutan; bracket sebagai graf pertandingan). Edisi merujuk format, sehingga format dapat berbeda per edisi.';

create table ref.organizations (
  id            text primary key check (id ~ '^[a-z0-9-]+$'),
  name          text not null unique check (name = btrim(name) and name <> ''),
  display_name  text not null unique,
  slug          text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  short_name    text,
  brand_key     text,
  region_code   text not null check (region_code in ('ID','PH','MY','MENA','KH','SG')),
  league_competition_id text references ref.competitions(id),
  country       text,
  country_status ref.verification_status not null default 'unavailable',
  logo_url      text,
  logo_status   ref.verification_status not null default 'permission_required',
  status        ref.verification_status not null,
  import_level  ref.import_level not null,
  import_flags  text[] not null default '{}',
  notes         text[] not null default '{}',
  dataset_version_id int not null references ref.dataset_versions(id),
  constraint org_logo_needs_permission check (logo_url is null and logo_status = 'permission_required')
);
create index organizations_region_idx on ref.organizations(region_code);
create index organizations_brand_idx on ref.organizations(brand_key) where brand_key is not null;

create table ref.organization_relations (
  org_a text not null references ref.organizations(id),
  org_b text not null references ref.organizations(id),
  basis text not null check (basis in ('name_similarity','explicit')),
  status ref.verification_status not null default 'unverified',
  primary key (org_a, org_b),
  check (org_a < org_b)
);

create table ref.competition_editions (
  id              text primary key check (id ~ '^[a-z0-9-]+$'),
  competition_id  text not null references ref.competitions(id),
  season_label    text not null,
  host            text,
  format_id       text references ref.competition_formats(id),
  format_note     text,
  team_count      smallint check (team_count > 0),
  wildcard_to_main smallint check (wildcard_to_main >= 0),
  champion_name   text,
  champion_org_id text references ref.organizations(id),
  runner_up_name  text,
  runner_up_org_id text references ref.organizations(id),
  status          ref.verification_status not null,
  rules           text[] not null default '{}',
  dataset_version_id int not null references ref.dataset_versions(id),
  unique (competition_id, season_label),
  constraint edition_has_format_or_note check (format_id is not null or format_note is not null),
  constraint edition_champion_differs check (champion_org_id is null or champion_org_id is distinct from runner_up_org_id)
);
create index editions_competition_idx on ref.competition_editions(competition_id);
create index editions_format_idx on ref.competition_editions(format_id);

create table ref.edition_phases (
  edition_id text not null references ref.competition_editions(id) on delete cascade,
  phase_key  text not null,
  starts_on  date not null,
  ends_on    date not null,
  primary key (edition_id, phase_key),
  check (ends_on >= starts_on)
);

create table ref.edition_slots (
  edition_id text not null references ref.competition_editions(id) on delete cascade,
  stage      text not null check (stage in ('main','wildcard')),
  origin     text not null,
  slots      smallint not null check (slots > 0),
  status     ref.verification_status not null default 'verified_secondary',
  primary key (edition_id, stage, origin)
);
comment on table ref.edition_slots is 'Slot kualifikasi per edisi dan asal (jalur). Berubah antar edisi.';

create table ref.edition_teams (
  edition_id text not null references ref.competition_editions(id) on delete cascade,
  org_id     text not null references ref.organizations(id),
  result_text text,
  primary key (edition_id, org_id)
);
create index edition_teams_org_idx on ref.edition_teams(org_id);

create table ref.org_competition_results (
  id           bigint generated always as identity primary key,
  org_id       text not null references ref.organizations(id),
  competition_id text not null references ref.competitions(id),
  season_label text not null,
  edition_id   text references ref.competition_editions(id),
  result_text  text not null,
  status       ref.verification_status not null,
  unique (org_id, competition_id, season_label)
);
create index org_results_edition_idx on ref.org_competition_results(edition_id) where edition_id is not null;
