# Desain Database Supabase (Tahap 5)
PostgreSQL via Supabase. Narasi dan alasan desain ada di sini; ERD di [ERD.md](ERD.md); daftar kolom/constraint/indeks/policy lengkap (dibuat otomatis dari katalog) di [docs/DATABASE_REFERENCE.md](docs/DATABASE_REFERENCE.md).

**Ringkasan:** 56 tabel, 3 view, 100 foreign key, 167 CHECK, 3 exclusion constraint, 145 indeks, 55 policy RLS, 15 fungsi, 7 migration, seed 24 tabel (1.822 baris data faktual tervalidasi).

## 1. Prinsip desain
| Kebutuhan | Cara pemenuhan |
|---|---|
| Pengguna hanya mengakses kariernya | RLS: setiap tabel karier punya `career_id`; policy `select_own_career` memanggil `private.owns_career()`. FK **komposit** `(career_id, id)` membuat baris satu karier tidak mungkin merujuk karier lain |
| Data historis terjaga | Roster/kontrak temporal (periode ditutup, bukan dihapus); ledger, event, command log **append-only** (trigger); karier = soft delete (`deleted_at`), purge hanya lewat fungsi terkontrol; perubahan data faktual masuk `ref.change_log` |
| Fakta terpisah dari simulasi | Dua skema: `ref` (fakta bersumber, baca-saja) dan `game` (simulasi + state). Atribut simulasi hanya di `game.player_sim_attributes`, `game.career_staff.sim_skill`, dan `game.engine_defaults`; diuji otomatis tidak ada kolom simulasi di `ref` |
| Format kompetisi berubah per edisi | Format = data (`ref.competition_formats.stages` jsonb, divalidasi `ref.valid_format_stages`); edisi merujuk format; slot kualifikasi per edisi di `ref.edition_slots`; karier menyimpan **salinan** format (`game.career_editions.format_spec`) |
| Transaksi penting aman dan konsisten | Mutasi hanya lewat fungsi `SECURITY DEFINER` untuk `service_role`: kunci baris karier, cek pemilik, **optimistic concurrency** (`revision`), **idempotensi** (`command_log`), semuanya satu transaksi; contoh lengkap `game.complete_transfer` |

## 2. Skema
| Skema | Isi | Akses klien |
|---|---|---|
| `ref` | fakta: sumber, kompetisi, format, edisi, organisasi, pemain, staf, roster, statistik, penghargaan | `SELECT` (anon + authenticated) |
| `game` | simulasi: karier, dunia karier, roster, kontrak, ledger, pertandingan, transfer, riwayat | `SELECT` milik sendiri (authenticated) |
| `public` | `profiles` (1:1 dengan `auth.users`, dibuat trigger) | `SELECT` + `UPDATE(display_name)` milik sendiri |
| `private` | fungsi bantu (`owns_career`, trigger) | tidak diekspos |

## 3. Pemetaan entitas yang diminta → tabel
| Diminta | Tabel aktual | Catatan |
|---|---|---|
| profiles | `public.profiles` | |
| organizations | `ref.organizations`, `game.career_orgs` | fakta vs salinan per karier (termasuk organisasi buatan sendiri) |
| players | `ref.players`, `ref.player_aliases`, `ref.player_identity_links`, `game.career_players`, `game.player_sim_attributes`, `game.player_hero_pool` | |
| coaches + staff | `ref.staff`, `game.career_staff` | **digabung**: peran dibedakan kolom `role` |
| rosters | `ref.roster_snapshots` + `ref.roster_members`; `game.roster_entries` + view `game.v_current_rosters` | |
| roster_history | view `ref.v_player_org_history`; periode tertutup di `game.roster_entries` | tidak perlu tabel terpisah: tabel temporal |
| player_statistics | `ref.player_statistics`, `ref.team_statistics`, `ref.awards` | kolom turunan `avg_*` bertipe generated |
| competitions | `ref.competitions`, `ref.competition_formats` | |
| competition_editions | `ref.competition_editions`, `ref.edition_phases`, `ref.edition_slots` | |
| competition_teams | `ref.edition_teams`; `game.career_edition_teams` | |
| matches / match_results | `game.matches`, `game.match_results`, `game.match_games` | |
| standings | `game.standings` | |
| transfers | `game.transfers` (simulasi); `ref.stated_transfers` (fakta yang dinyatakan sumber) | |
| contracts | `game.contracts` | |
| negotiations | `game.negotiations`, `game.negotiation_offers` | |
| finances | `game.ledger_entries` + view `game.org_balances` | saldo = jumlah ledger |
| scouting_reports / training_sessions | `game.scouting_reports`, `game.training_sessions` | |
| game_saves | `game.careers` (slot, maks. 3 aktif) + `game.career_events` + `game.command_log` | tidak ada snapshot terpisah: state tersimpan langsung di server |
| career_history / trophies | `game.career_history`, `game.season_results`, `game.trophies` | |
| data_sources / data_verification | `ref.sources`, `ref.record_sources`, `ref.data_verification`; kolom `status` di setiap entitas | |
| (tambahan) | `game.career_secrets`, `game.engine_defaults`, `game.inbox_messages`, `ref.dataset_versions`, `ref.heroes` (kosong), `ref.change_log` | |

## 4. Kunci dan relasi
- **`ref`**: PK `text` berupa slug stabil dari dataset (mis. `btr`, `pl-onic-id-lutpi`). Alasannya impor idempoten dan rujukan (lineage) dari karier tetap terbaca. Kunci komposit untuk tabel asosiasi (`roster_members`, `edition_teams`).
- **`game`**: PK `uuid`. Setiap anak karier punya `career_id` dan `unique (career_id, id)` sehingga FK anak memakai `(career_id, x_id)`. Contoh: kontrak karier A tidak dapat memuat pemain karier B (diuji `23503`).
- Lineage: `game.career_players.ref_player_id` → `ref.players` hanya menandai asal salinan; nilai game (atribut, kontrak) tidak berubah bila data `ref` dikoreksi.
- `ref.record_sources` bersifat polimorfik (tanpa FK ke entitas). Kompensasinya `ref.find_orphan_sources()` yang diuji kosong.

## 5. Constraint penting
| Jenis | Contoh |
|---|---|
| Domain | skor, rating 1–100, morale 0–100, `best_of in (1,3,5,7)`, gaji ≥ 0, `ends_on > starts_on` |
| Konsistensi | pemenang seri sesuai skor (+ trigger skor vs `best_of`), `played = wins + losses`, negosiasi selesai ⇔ `resolved_on` terisi, transfer selesai ⇔ `completed_at`, biaya transfer butuh dua pihak |
| Temporal (EXCLUDE gist) | pemain tidak di dua roster pada periode yang sama; satu kontrak aktif per pemain/staf |
| Unik parsial | satu organisasi pemain per karier; satu starter per lane per organisasi; satu riwayat manajer terbuka |
| Izin aset | `logo_url`, `photo_url` wajib `NULL` selama status `permission_required` (CHECK) |
| Kualitas data | sumber resmi ⇔ `verified_official`; KDA konsisten dengan K/D/A; nama asli ⇔ status; edisi tanpa format wajib berkatalog catatan |
| Batas | maks. 3 karier aktif per pengguna (trigger + advisory lock) |

## 6. Indeks
FK ke tabel besar, kolom filter utama (`org_id`, `edition_id`, tanggal), dan **setiap tabel karier punya indeks berawalan `career_id`** (predikat RLS dan cascade purge; diuji). 145 indeks total. FK pada tabel `ref` kecil/baca-saja sengaja sebagian tidak diindeks; beberapa FK komposit pada tabel karier kecil juga belum (suite mencatat jumlahnya sebagai informasi). Tinjau setelah ada data nyata (`pg_stat_user_indexes`).

## 7. Migration
Urutan di `supabase/migrations/`: `…0100` skema+enum · `…0200` ref kompetisi/organisasi · `…0300` ref pemain/roster/statistik · `…0400` game inti · `…0500` game kompetisi/keuangan · `…0600` fungsi/trigger/transaksi · `…0700` RLS+grant. Migration bersifat maju-saja (tanpa skrip down); perubahan berikutnya = migration baru.

## 8. Seed (`supabase/seed.sql`)
Dihasilkan `scripts/db/generate_seed.py` dari `data/normalized` (tidak diedit manual). Hanya record `ready`/`ready_with_flags`; **18 record `hold` dikecualikan** (15 organisasi KH/SG/MENA tanpa roster, pemain Nets dan Martzy, roster AC Esports), tercatat di `supabase/seed_manifest.json`. Isi: 35 sumber, 9 kompetisi, 6 format, 12 edisi (+19 fase, 33 slot, 35 tim), 29 organisasi, 186 pemain, 43 roster (280 anggota), 72 staf, 66 statistik pemain, 9 statistik tim, 11 penghargaan, 772 tautan sumber. `ref.heroes` kosong sampai data hero dikumpulkan. Seed untuk database kosong (`supabase db reset`); bukan upsert.

## 9. RLS dan grant
- Klien (`anon`, `authenticated`) **hanya membaca**; tidak ada policy/grant INSERT/UPDATE/DELETE pada `ref` dan `game`. Semua mutasi lewat Edge Function (keputusan D05).
- `game.career_secrets` (seed simulasi) RLS aktif tanpa policy dan tanpa grant; hanya `service_role`.
- View memakai `security_invoker`; fungsi `SECURITY DEFINER` menetapkan `search_path` dan tidak dapat dieksekusi `anon`/`authenticated` (kecuali `private.owns_career`).
- **Risiko yang diterima dan harus ditangani di kode:** `service_role` melewati RLS. Edge Function wajib (1) memverifikasi JWT, (2) memakai `auth.uid()` hasil verifikasi sebagai `p_user`, (3) tidak pernah menerima `user_id` dari klien. Fungsi transaksi menolak (`MG002`) bila karier bukan milik `p_user`. Service role key tidak boleh ada di frontend.
- Data faktual publik berisi nama asli pemain yang dipublikasikan di roster turnamen; sediakan jalur penghapusan bila diminta.

## 10. Protokol transaksi (Edge Function → database)
1. Klien mengirim `command_id` (uuid baru) dan `expected_revision` yang terakhir diketahui.
2. Edge Function memverifikasi JWT, memanggil fungsi `game.*` memakai `service_role` dengan `p_user = auth.uid()`.
3. Fungsi mengunci baris karier (`FOR UPDATE`), memeriksa `command_log` (ulang ⇒ hasil lama, tanpa efek ganda), lalu `revision`, lalu aturan bisnis; semua perubahan dalam satu transaksi; `finish_command` menaikkan `revision`, mencatat `command_log` dan `career_events`.
4. Kegagalan di langkah mana pun membatalkan seluruh perubahan (diuji dengan menyuntikkan kegagalan di langkah terakhir).

Kode error: `MG001` revision conflict · `MG002` tidak ditemukan/bukan milik · `MG003` dana tidak cukup · `MG004` status tidak valid · `MG010` tabel append-only · `MG011` batas slot karier · `MG012` skor seri tidak sah.
Fungsi yang ada: `complete_transfer`, `archive_career`, `purge_career`, `lock_career`, `finish_command`, `org_balance`. Fungsi untuk simulasi pertandingan, pergantian musim, dan lain-lain ditambahkan pada tahap fiturnya memakai pola yang sama.

## 11. Pengujian
`python3 scripts/db/run_db_tests.py` (PostgreSQL 16 sementara + stub skema `auth`): **202 pengujian PASS, 0 gagal**: 7 berkas migration diterapkan, seed (30 + 24 cocok dengan manifest), constraint dan transaksi (67), RLS (61), audit katalog (20). `python3 scripts/db/mutation_check.py`: **18 dari 18 kerusakan sengaja pada migration terdeteksi** oleh suite. `python3 scripts/db/generate_docs.py` membuat ERD dan referensi; kelima blok Mermaid divalidasi dengan parser Mermaid.

**Belum diuji / keterbatasan jujur:**
- Belum dijalankan di Supabase asli (CLI/Docker tidak tersedia). Yang ditiru oleh stub: peran `anon/authenticated/service_role`, `auth.users`, `auth.uid()`, skema `extensions`. Perbedaan perilaku dengan platform mungkin ada (versi PostgreSQL 15/17 di Supabase, ekstensi, grant default).
- `supabase/config.toml` belum diverifikasi dengan CLI.
- Konkurensi multi-sesi (dua transaksi bersamaan) belum diuji; mekanismenya (`FOR UPDATE`, advisory lock) hanya diuji secara logika satu sesi.
- Tidak ada uji beban/kinerja pada volume besar; estimasi ukuran (2–3 MB per karier-musim) belum diukur.
- Belum ada fungsi Edge dan klien; pola panggilan di bagian 10 belum dijalankan melalui PostgREST/JWT sungguhan.

## 12. Cara menjalankan
Lokal tanpa Supabase: `python3 scripts/db/run_db_tests.py` (perlu paket `postgresql`). Dengan Supabase CLI (Tahap 6): `supabase start && supabase db reset` (menerapkan migration lalu `seed.sql`). Regenerasi: `python3 scripts/db/generate_seed.py` (setelah `python3 scripts/run_validation.py`), `python3 scripts/db/generate_docs.py`.
