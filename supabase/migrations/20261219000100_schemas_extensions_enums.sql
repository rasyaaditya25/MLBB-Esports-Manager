-- Tahap 5: skema dasar. ref = fakta (baca-saja untuk klien), game = simulasi/state karier, private = fungsi bantu (tidak diekspos).
create schema if not exists ref;
create schema if not exists game;
create schema if not exists private;
create extension if not exists btree_gist with schema extensions;

comment on schema ref  is 'Data FAKTUAL dari riset (organisasi, pemain, kompetisi, statistik). Klien hanya membaca.';
comment on schema game is 'Data SIMULASI dan state karier per pengguna. Klien hanya membaca; semua perubahan lewat Edge Function (service_role).';
comment on schema private is 'Fungsi bantu internal. Tidak diekspos lewat API.';

create type ref.verification_status as enum ('verified_official','verified_secondary','unverified','unavailable','permission_required');
create type ref.lane                as enum ('exp','jungle','mid','gold','roam','flex');
create type ref.roster_slot         as enum ('starter','substitute','rotation','loan','unknown');
create type ref.snapshot_type       as enum ('early_season','official_stats_cumulative','tournament_roster');
create type ref.roster_completeness as enum ('complete','complete_with_alternatives','partial');
create type ref.staff_role          as enum ('head_coach','assistant_coach','analyst','manager','coaching_team','other');
create type ref.import_level        as enum ('ready','ready_with_flags');
