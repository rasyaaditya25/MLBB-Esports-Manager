-- Data SIMULASI dan state karier. Setiap tabel karier membawa career_id; relasi antar tabel karier memakai FK KOMPOSIT (career_id, id)
-- sehingga data satu karier tidak mungkin merujuk data karier lain.
create table public.profiles (
  id           uuid primary key references auth.users(id) on delete cascade,
  display_name text check (display_name is null or char_length(display_name) between 1 and 40),
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now()
);

create table game.engine_defaults (
  key   text primary key,
  value jsonb not null,
  note  text not null
);
comment on table game.engine_defaults is 'ASUMSI simulasi global (bukan fakta), mis. tiebreaker yang belum terverifikasi.';

create table game.careers (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references public.profiles(id) on delete cascade,
  name          text not null check (char_length(name) between 1 and 60),
  manager_name  text not null check (char_length(manager_name) between 1 and 40),
  path          text not null check (path in ('existing_org','custom_org')),
  start_ref_org_id text references ref.organizations(id),
  dataset_version_id int not null references ref.dataset_versions(id),
  engine_version text not null,
  game_date     date not null,
  season_no     smallint not null default 1 check (season_no >= 1),
  status        text not null default 'active' check (status in ('active','ended','fired','bankrupt')),
  manager_reputation smallint not null default 50 check (manager_reputation between 0 and 100),
  revision      bigint not null default 0 check (revision >= 0),
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  deleted_at    timestamptz,
  constraint career_path_org check ((path = 'existing_org') = (start_ref_org_id is not null))
);
create index careers_user_idx on game.careers(user_id) where deleted_at is null;
comment on table game.careers is 'Slot karier (maks. 3 aktif per pengguna). revision = penghitung optimistic concurrency. Penghapusan = soft delete (deleted_at).';

create table game.career_secrets (
  career_id uuid primary key references game.careers(id) on delete cascade,
  sim_seed  bytea not null check (octet_length(sim_seed) = 32)
);
comment on table game.career_secrets is 'Seed simulasi. TIDAK PERNAH dapat dibaca klien (RLS aktif tanpa policy, tanpa grant).';

create table game.career_orgs (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null references game.careers(id) on delete cascade,
  ref_org_id  text references ref.organizations(id),
  name        text not null check (char_length(name) between 1 and 60),
  short_name  text check (char_length(short_name) between 1 and 8),
  region_code text not null check (region_code in ('ID','PH','MY','MENA','KH','SG')),
  is_player_org boolean not null default false,
  is_custom   boolean not null,
  brand_color text check (brand_color ~ '^#[0-9a-fA-F]{6}$'),
  logo_preset text,
  ai_profile  jsonb not null default '{}' check (jsonb_typeof(ai_profile) = 'object'),
  created_at  timestamptz not null default now(),
  unique (career_id, id),
  constraint org_custom_has_no_ref check (is_custom = (ref_org_id is null))
);
create unique index career_orgs_one_player_org on game.career_orgs(career_id) where is_player_org;
create unique index career_orgs_ref_unique on game.career_orgs(career_id, ref_org_id) where ref_org_id is not null;
create unique index career_orgs_name_unique on game.career_orgs(career_id, lower(name));

create table game.career_players (
  id            uuid primary key default gen_random_uuid(),
  career_id     uuid not null references game.careers(id) on delete cascade,
  ref_player_id text references ref.players(id),
  nickname      text not null check (char_length(nickname) between 1 and 30),
  real_name     text,
  primary_role  ref.lane not null,
  status        text not null default 'active' check (status in ('active','free_agent','retired')),
  created_at    timestamptz not null default now(),
  unique (career_id, id)
);
create unique index career_players_ref_unique on game.career_players(career_id, ref_player_id) where ref_player_id is not null;
create index career_players_career_idx on game.career_players(career_id, status);

create table game.player_sim_attributes (
  career_id  uuid not null,
  player_id  uuid not null,
  overall    smallint not null check (overall between 1 and 100),
  potential  smallint not null check (potential between 1 and 100),
  morale     smallint not null default 50 check (morale between 0 and 100),
  fatigue    smallint not null default 0 check (fatigue between 0 and 100),
  form       smallint not null default 0 check (form between -10 and 10),
  lane_skill jsonb not null default '{}' check (jsonb_typeof(lane_skill) = 'object'),
  personality text,
  updated_on date not null,
  primary key (career_id, player_id),
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade
);
comment on table game.player_sim_attributes is 'ATRIBUT SIMULASI (bukan fakta). Dipisah dari identitas pemain.';

create table game.player_hero_pool (
  career_id   uuid not null,
  player_id   uuid not null,
  hero_id     text not null references ref.heroes(id),
  proficiency smallint not null check (proficiency between 0 and 100),
  primary key (career_id, player_id, hero_id),
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade
);

create table game.career_staff (
  id           uuid primary key default gen_random_uuid(),
  career_id    uuid not null references game.careers(id) on delete cascade,
  ref_staff_id text references ref.staff(id),
  name         text not null check (char_length(name) between 1 and 40),
  role         ref.staff_role not null,
  sim_skill    smallint not null default 50 check (sim_skill between 1 and 100),
  status       text not null default 'active' check (status in ('active','free_agent','retired')),
  unique (career_id, id)
);
create unique index career_staff_ref_unique on game.career_staff(career_id, ref_staff_id) where ref_staff_id is not null;

-- Roster temporal: satu tabel = roster saat ini (left_on null) + roster_history (periode yang sudah ditutup).
create table game.roster_entries (
  id        uuid primary key default gen_random_uuid(),
  career_id uuid not null,
  org_id    uuid not null,
  player_id uuid not null,
  lane      ref.lane not null,
  slot      text not null check (slot in ('starter','substitute')),
  joined_on date not null,
  left_on   date,
  end_reason text check (end_reason in ('transferred','released','retired','loan_end','season_end','contract_end')),
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade,
  unique (career_id, id),
  constraint roster_period_valid check (left_on is null or left_on > joined_on),
  constraint roster_reason_iff_closed check ((left_on is null) = (end_reason is null)),
  constraint roster_no_overlap exclude using gist (career_id with =, player_id with =, daterange(joined_on, coalesce(left_on, 'infinity'::date), '[)') with &&)
);
create unique index roster_one_starter_per_lane on game.roster_entries(org_id, lane) where slot = 'starter' and left_on is null;
create index roster_entries_org_idx on game.roster_entries(career_id, org_id) where left_on is null;
create index roster_entries_player_idx on game.roster_entries(career_id, player_id, joined_on desc);
create view game.v_current_rosters with (security_invoker = true) as
  select * from game.roster_entries where left_on is null;

create table game.contracts (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  org_id      uuid not null,
  player_id   uuid,
  staff_id    uuid,
  monthly_salary bigint not null check (monthly_salary >= 0),
  signing_bonus  bigint not null default 0 check (signing_bonus >= 0),
  release_clause bigint check (release_clause >= 0),
  signed_on   date,
  starts_on   date not null,
  ends_on     date not null,
  status      text not null default 'draft' check (status in ('draft','active','expired','terminated')),
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade,
  foreign key (career_id, staff_id) references game.career_staff(career_id, id) on delete cascade,
  unique (career_id, id),
  constraint contract_one_subject check (num_nonnulls(player_id, staff_id) = 1),
  constraint contract_period check (ends_on > starts_on),
  constraint contract_signed_when_active check (status = 'draft' or signed_on is not null),
  constraint contract_player_no_overlap exclude using gist (player_id with =, daterange(starts_on, ends_on, '[)') with &&) where (status = 'active' and player_id is not null),
  constraint contract_staff_no_overlap exclude using gist (staff_id with =, daterange(starts_on, ends_on, '[)') with &&) where (status = 'active' and staff_id is not null)
);
create index contracts_org_idx on game.contracts(career_id, org_id, status);
create index contracts_player_idx on game.contracts(career_id, player_id) where player_id is not null;
