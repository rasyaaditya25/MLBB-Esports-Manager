-- Kompetisi dalam karier, keuangan (ledger), transfer, negosiasi, scouting, training, riwayat.
create table game.career_editions (
  id            uuid primary key default gen_random_uuid(),
  career_id     uuid not null references game.careers(id) on delete cascade,
  ref_edition_id text references ref.competition_editions(id),
  season_no     smallint not null check (season_no >= 1),
  name          text not null,
  format_spec   jsonb not null,
  status        text not null default 'scheduled' check (status in ('scheduled','in_progress','completed')),
  starts_on     date,
  ends_on       date,
  unique (career_id, id),
  constraint edition_format_valid check (ref.valid_format_stages(format_spec -> 'stages')),
  constraint edition_dates check (starts_on is null or ends_on is null or ends_on >= starts_on)
);
create unique index career_editions_unique on game.career_editions(career_id, ref_edition_id, season_no) where ref_edition_id is not null;
comment on column game.career_editions.format_spec is 'SALINAN format saat edisi dibuat: perubahan ref.competition_formats tidak mengubah karier yang berjalan.';

create table game.career_edition_teams (
  career_id  uuid not null,
  edition_id uuid not null,
  org_id     uuid not null,
  seed       smallint check (seed > 0),
  qualified_via text,
  primary key (edition_id, org_id),
  foreign key (career_id, edition_id) references game.career_editions(career_id, id) on delete cascade,
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  unique (career_id, edition_id, org_id)
);

create table game.matches (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  edition_id  uuid not null,
  stage_key   text not null,
  group_key   text not null default '',
  round_no    smallint not null check (round_no >= 1),
  slot_key    text,
  org_a       uuid not null,
  org_b       uuid not null,
  best_of     smallint not null check (best_of in (1,3,5,7)),
  scheduled_on date not null,
  status      text not null default 'scheduled' check (status in ('scheduled','completed','forfeit','cancelled')),
  foreign key (career_id, edition_id, org_a) references game.career_edition_teams(career_id, edition_id, org_id) on delete cascade,
  foreign key (career_id, edition_id, org_b) references game.career_edition_teams(career_id, edition_id, org_id) on delete cascade,
  unique (career_id, id),
  constraint match_distinct_teams check (org_a <> org_b)
);
create index matches_edition_idx on game.matches(edition_id, stage_key, scheduled_on);
create index matches_org_a_idx on game.matches(career_id, org_a, scheduled_on);
create index matches_org_b_idx on game.matches(career_id, org_b, scheduled_on);

create table game.match_results (
  match_id    uuid primary key,
  career_id   uuid not null,
  winner_side char(1) not null check (winner_side in ('a','b')),
  score_a     smallint not null check (score_a >= 0),
  score_b     smallint not null check (score_b >= 0),
  played_on   date not null,
  engine_version text not null,
  rng_commit  text not null check (rng_commit ~ '^[0-9a-f]{64}$'),
  summary     jsonb not null default '{}',
  foreign key (career_id, match_id) references game.matches(career_id, id) on delete cascade,
  constraint result_winner_scores check ((winner_side = 'a' and score_a > score_b) or (winner_side = 'b' and score_b > score_a))
);
comment on column game.match_results.rng_commit is 'Hash seed per pertandingan (komitmen). Seed asli tidak pernah dikirim ke klien.';

create table game.match_games (
  id          bigint generated always as identity primary key,
  career_id   uuid not null,
  match_id    uuid not null,
  game_no     smallint not null check (game_no between 1 and 7),
  winner_side char(1) not null check (winner_side in ('a','b')),
  duration_seconds int not null check (duration_seconds between 120 and 5400),
  draft       jsonb not null default '{}',
  player_lines jsonb not null default '[]' check (jsonb_typeof(player_lines) = 'array'),
  foreign key (career_id, match_id) references game.matches(career_id, id) on delete cascade,
  unique (match_id, game_no)
);

create table game.standings (
  career_id   uuid not null,
  edition_id  uuid not null,
  stage_key   text not null,
  group_key   text not null default '',
  org_id      uuid not null,
  played      smallint not null default 0 check (played >= 0),
  wins        smallint not null default 0 check (wins >= 0),
  losses      smallint not null default 0 check (losses >= 0),
  game_wins   smallint not null default 0 check (game_wins >= 0),
  game_losses smallint not null default 0 check (game_losses >= 0),
  points      numeric(6,2) not null default 0,
  rank        smallint check (rank >= 1),
  primary key (edition_id, stage_key, group_key, org_id),
  foreign key (career_id, edition_id, org_id) references game.career_edition_teams(career_id, edition_id, org_id) on delete cascade,
  constraint standings_played check (played = wins + losses)
);

create table game.qualifications (
  id            uuid primary key default gen_random_uuid(),
  career_id     uuid not null,
  to_edition_id uuid not null,
  org_id        uuid not null,
  from_edition_id uuid,
  stage         text not null check (stage in ('main','wildcard')),
  origin        text not null,
  qualified_on  date not null,
  foreign key (career_id, to_edition_id) references game.career_editions(career_id, id) on delete cascade,
  foreign key (career_id, from_edition_id) references game.career_editions(career_id, id) on delete cascade,
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  unique (to_edition_id, org_id)
);

-- Keuangan: ledger append-only; saldo = jumlah entri.
create table game.ledger_entries (
  id         bigint generated always as identity primary key,
  career_id  uuid not null,
  org_id     uuid not null,
  game_date  date not null,
  category   text not null check (category in ('initial_capital','salary','staff_salary','transfer_fee_in','transfer_fee_out','sponsorship','prize','merchandise','facility','scouting','training','other')),
  amount     bigint not null check (amount <> 0),
  description text,
  ref_type   text,
  ref_id     text,
  command_id uuid,
  created_at timestamptz not null default now(),
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade
);
create index ledger_org_date_idx on game.ledger_entries(career_id, org_id, game_date);
create index ledger_ref_idx on game.ledger_entries(ref_type, ref_id) where ref_id is not null;
create view game.org_balances with (security_invoker = true) as
  select career_id, org_id, sum(amount)::bigint as balance, count(*) as entries from game.ledger_entries group by career_id, org_id;

create table game.negotiations (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  kind        text not null check (kind in ('transfer','free_agent','renewal')),
  subject_player_id uuid,
  subject_staff_id  uuid,
  from_org_id uuid,
  to_org_id   uuid not null,
  status      text not null default 'open' check (status in ('open','accepted','rejected','expired','withdrawn','completed')),
  opened_on   date not null,
  closes_on   date not null,
  resolved_on date,
  foreign key (career_id, subject_player_id) references game.career_players(career_id, id) on delete cascade,
  foreign key (career_id, subject_staff_id)  references game.career_staff(career_id, id) on delete cascade,
  foreign key (career_id, from_org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, to_org_id)   references game.career_orgs(career_id, id) on delete cascade,
  unique (career_id, id),
  constraint neg_one_subject check (num_nonnulls(subject_player_id, subject_staff_id) = 1),
  constraint neg_dates check (closes_on >= opened_on),
  constraint neg_resolved_iff_closed check ((status = 'open') = (resolved_on is null)),
  constraint neg_orgs_differ check (from_org_id is distinct from to_org_id)
);
create index negotiations_open_idx on game.negotiations(career_id, status, closes_on);

create table game.negotiation_offers (
  id          bigint generated always as identity primary key,
  career_id   uuid not null,
  negotiation_id uuid not null,
  round_no    smallint not null check (round_no >= 1),
  offered_by_org_id uuid not null,
  monthly_salary bigint not null check (monthly_salary >= 0),
  transfer_fee   bigint not null default 0 check (transfer_fee >= 0),
  contract_years smallint not null check (contract_years between 1 and 5),
  clauses     jsonb not null default '{}',
  game_date   date not null,
  response    text not null default 'pending' check (response in ('pending','accepted','countered','rejected')),
  foreign key (career_id, negotiation_id) references game.negotiations(career_id, id) on delete cascade,
  foreign key (career_id, offered_by_org_id) references game.career_orgs(career_id, id) on delete cascade,
  unique (negotiation_id, round_no, offered_by_org_id)
);

create table game.transfers (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  player_id   uuid not null,
  from_org_id uuid,
  to_org_id   uuid,
  kind        text not null check (kind in ('transfer','free_agent_signing','release','loan','retirement')),
  fee         bigint not null default 0 check (fee >= 0),
  game_date   date not null,
  status      text not null default 'pending' check (status in ('pending','completed','cancelled')),
  negotiation_id uuid,
  contract_id uuid,
  completed_at timestamptz,
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade,
  foreign key (career_id, from_org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, to_org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, negotiation_id) references game.negotiations(career_id, id) on delete cascade,
  foreign key (career_id, contract_id) references game.contracts(career_id, id) on delete cascade,
  unique (career_id, id),
  constraint transfer_has_party check (from_org_id is not null or to_org_id is not null),
  constraint transfer_orgs_differ check (from_org_id is distinct from to_org_id),
  constraint transfer_completed_stamp check ((status = 'completed') = (completed_at is not null)),
  constraint transfer_fee_needs_both check (fee = 0 or (from_org_id is not null and to_org_id is not null))
);
create index transfers_player_idx on game.transfers(career_id, player_id, game_date desc);
create index transfers_pending_idx on game.transfers(career_id) where status = 'pending';

create table game.scouting_reports (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  scout_org_id uuid not null,
  target_player_id uuid not null,
  game_date   date not null,
  knowledge   smallint not null check (knowledge between 0 and 100),
  est_overall_min smallint check (est_overall_min between 1 and 100),
  est_overall_max smallint check (est_overall_max between 1 and 100),
  notes       jsonb not null default '{}',
  foreign key (career_id, scout_org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, target_player_id) references game.career_players(career_id, id) on delete cascade,
  constraint scouting_range check (est_overall_min is null or est_overall_max is null or est_overall_min <= est_overall_max)
);
create index scouting_target_idx on game.scouting_reports(career_id, target_player_id, game_date desc);

create table game.training_sessions (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  org_id      uuid not null,
  player_id   uuid,
  week_start  date not null,
  focus       text not null check (focus in ('laning','teamfight','macro','hero_pool','communication','rest')),
  intensity   smallint not null check (intensity between 1 and 5),
  applied     boolean not null default false,
  result      jsonb,
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, player_id) references game.career_players(career_id, id) on delete cascade,
  constraint training_applied_has_result check (not applied or result is not null)
);
create unique index training_unique on game.training_sessions(career_id, org_id, coalesce(player_id, '00000000-0000-0000-0000-000000000000'::uuid), week_start);

create table game.career_history (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  org_id      uuid not null,
  started_on  date not null,
  ended_on    date,
  end_reason  text check (end_reason in ('resigned','fired','contract_end','bankrupt')),
  reputation_start smallint not null check (reputation_start between 0 and 100),
  reputation_end   smallint check (reputation_end between 0 and 100),
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  constraint history_closed_consistent check ((ended_on is null) = (end_reason is null)),
  constraint history_period check (ended_on is null or ended_on >= started_on)
);
create unique index career_history_one_open on game.career_history(career_id) where ended_on is null;

create table game.season_results (
  career_id   uuid not null,
  season_no   smallint not null check (season_no >= 1),
  org_id      uuid not null,
  edition_id  uuid not null,
  final_rank  smallint check (final_rank >= 1),
  result_text text,
  primary key (career_id, season_no, org_id, edition_id),
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, edition_id) references game.career_editions(career_id, id) on delete cascade
);

create table game.trophies (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null,
  org_id      uuid not null,
  edition_id  uuid not null,
  season_no   smallint not null check (season_no >= 1),
  name        text not null,
  awarded_on  date not null,
  foreign key (career_id, org_id) references game.career_orgs(career_id, id) on delete cascade,
  foreign key (career_id, edition_id) references game.career_editions(career_id, id) on delete cascade,
  unique (edition_id, org_id, name)
);

create table game.inbox_messages (
  id          uuid primary key default gen_random_uuid(),
  career_id   uuid not null references game.careers(id) on delete cascade,
  game_date   date not null,
  kind        text not null,
  subject     text not null,
  body        text not null,
  read_at     timestamptz
);
create index inbox_unread_idx on game.inbox_messages(career_id, game_date desc) where read_at is null;

create table game.career_events (
  id          bigint generated always as identity primary key,
  career_id   uuid not null references game.careers(id) on delete cascade,
  revision    bigint not null,
  command_id  uuid,
  type        text not null,
  payload     jsonb not null default '{}',
  game_date   date not null,
  created_at  timestamptz not null default now()
);
create index career_events_idx on game.career_events(career_id, revision);
comment on table game.career_events is 'Log kejadian append-only: jejak audit dan dasar replay.';

create table game.command_log (
  career_id   uuid not null references game.careers(id) on delete cascade,
  command_id  uuid not null,
  type        text not null,
  expected_revision bigint not null,
  result_revision   bigint not null,
  created_at  timestamptz not null default now(),
  primary key (career_id, command_id)
);
comment on table game.command_log is 'Idempotensi: perintah yang sama (command_id) tidak dieksekusi dua kali.';

-- Indeks pendukung: setiap tabel karier punya indeks berawalan career_id (predikat RLS, cascade purge, join komposit).
create index career_edition_teams_org_idx    on game.career_edition_teams(career_id, org_id);
create index match_results_match_idx         on game.match_results(career_id, match_id);
create index match_games_match_idx           on game.match_games(career_id, match_id);
create index standings_edition_idx           on game.standings(career_id, edition_id);
create index qualifications_org_idx          on game.qualifications(career_id, org_id);
create index negotiation_offers_neg_idx      on game.negotiation_offers(career_id, negotiation_id);
create index negotiations_subject_idx        on game.negotiations(career_id, subject_player_id) where subject_player_id is not null;
create index negotiations_to_org_idx         on game.negotiations(career_id, to_org_id);
create index transfers_to_org_idx            on game.transfers(career_id, to_org_id, game_date desc);
create index transfers_from_org_idx          on game.transfers(career_id, from_org_id, game_date desc) where from_org_id is not null;
create index scouting_scout_org_idx          on game.scouting_reports(career_id, scout_org_id);
create index training_player_idx             on game.training_sessions(career_id, player_id) where player_id is not null;
create index trophies_org_idx                on game.trophies(career_id, org_id);
create index contracts_staff_idx             on game.contracts(career_id, staff_id) where staff_id is not null;
create index career_history_org_idx          on game.career_history(career_id, org_id);
