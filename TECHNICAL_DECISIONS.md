# Keputusan Teknis
Versi dan batas layanan dicek 17 Desember 2026. Cek ulang sebelum instalasi dan deployment.

## Keputusan
| ID | Keputusan | Alasan |
|---|---|---|
| D01 | React 19 + Vite 8 + TypeScript **6.0** (strict) | TS 7 sudah terbit, tetapi typescript-eslint 8.76 baru mendukung < 6.1 |
| D02 | Tailwind 4, shadcn/ui, Lucide | Diwajibkan Master Prompt; komponen aksesibel dan bisa diubah |
| D03 | SPA statis + Supabase, tanpa server sendiri | Gratis dan sederhana; SEO tidak penting untuk game di balik login |
| D04 | npm workspaces: `apps/web` + `packages/engine` | Aturan game satu sumber; engine bisa diuji tanpa database |
| D05 | Klien hanya membaca (RLS); semua mutasi lewat Edge Function, disimpan atomik via fungsi Postgres dengan nomor `revision` | Mencegah curang, data setengah tersimpan, dan bentrok dua perangkat |
| D06 | Email + password, konfirmasi email dimatikan di versi awal | SMTP bawaan tidak bisa melayani publik. Konsekuensi: email tidak terverifikasi dan reset password belum tersedia. Tinjau Google OAuth atau SMTP gratis di Tahap 6 |
| D07 | Simulasi deterministik dengan PRNG ber-seed; seed hanya di server | Bisa diuji dan diulang; hasil tidak bisa ditebak klien |
| D08 | Dataset faktual global berversi, terpisah dari status per karier | Pembaruan data tidak merusak karier lama |
| D09 | Format kompetisi sebagai JSON tervalidasi Zod | Tiap edisi berbeda |
| D10 | Dunia disimulasikan bertahap per batch | Batas CPU 2 detik per request |
| D11 | Pipeline data Python → CSV/JSON → validasi → SQL | Bisa diaudit dan diulang |
| D12 | Hosting Vercel Hobby | Gratis untuk penggunaan pribadi non-komersial |

## Keputusan database (Tahap 5)
| ID | Keputusan | Alasan |
|---|---|---|
| D13 | Dua skema: `ref` (fakta, baca-saja) dan `game` (simulasi/state per karier) | pemisahan fakta/simulasi dapat ditegakkan lewat grant dan diuji otomatis |
| D14 | PK `text` slug di `ref`, `uuid` di `game` | impor idempoten dan lineage stabil; ID karier tidak dapat ditebak |
| D15 | FK komposit `(career_id, id)` untuk seluruh relasi dalam karier | mustahil merujuk data karier lain, terlepas dari bug aplikasi |
| D16 | Roster/kontrak temporal dengan EXCLUDE (gist) | histori tersimpan dan tumpang tindih dicegah database |
| D17 | Ledger append-only, saldo dihitung dari ledger | jejak audit dan konsistensi uang |
| D18 | Perintah idempoten + `revision` + kunci baris, fungsi `SECURITY DEFINER` hanya untuk `service_role`; kode error `MG0xx` | transaksi aman terhadap ulang dan konflik (memperinci D05) |
| D19 | Karier menyalin fakta dan format saat dibuat; data `ref` diperbaiki di tempat dengan `change_log` (bukan versi per baris) | karier berjalan tidak berubah oleh koreksi data; skema lebih sederhana |
| D20 | Klien hanya `SELECT`; tidak ada policy tulis | seluruh logika dan validasi di server |
| D21 | Karier di-soft-delete; purge lewat fungsi yang membuka flag transaksi | riwayat terjaga, penghapusan data pengguna tetap mungkin |

## Batas paket gratis
| Layanan | Batas | Sumber |
|---|---|---|
| Edge Functions | 2 detik CPU/request, 150 detik wall clock, 256 MB | https://supabase.com/docs/guides/functions/limits |
| Supabase Free | DB 500 MB, file 1 GB, egress 5 GB, 500 ribu invocation, 2 proyek aktif, dijeda setelah 1 minggu idle | Sumber sekunder: https://engineerfoodie.in/blog/supabase-free-tier-limits/ — cocokkan dengan halaman harga resmi |
| Email bawaan | 2 email/jam | https://supabase.com/docs/guides/platform/rate-limits |
| Vercel Hobby | Non-komersial saja | https://vercel.com/docs/limits/fair-use-guidelines |

## Arsitektur
```
React SPA ──baca (anon key + JWT, RLS)──► PostgreSQL
    │                                        ▲
    └──perintah──► Edge Functions ──RPC──────┘
                        └── packages/engine (TypeScript murni)
Skrip Python (lokal) ──migrasi/seed──► PostgreSQL
```

**Frontend:** React Router (routing), TanStack Query (data server), state lokal React, React Hook Form + Zod (form). Lapisan: halaman → hook fitur → repository Supabase. Komponen tidak memanggil Supabase langsung.

**Backend:** fungsi per domain (`career`, `roster`, `transfer`, `match`, `advance`). Tiap fungsi: verifikasi JWT → validasi Zod → cek kepemilikan → jalankan engine → commit RPC → log terstruktur. Error memakai kode tetap (mis. `REVISION_CONFLICT`).

**Game engine:** tanpa I/O. Modul: `rng`, `ratings`, `draft`, `match`, `competition`, `finance`, `transfer`, `training`, `ai`, `season`. Bentuk umum: `(state, command, rng) → (newState, events)`.

Model pertandingan (rancangan awal): kekuatan tim = atribut pemain × kecocokan role × penguasaan hero + sinergi/counter draft + strategi + chemistry + moral − kelelahan; disimulasikan per fase (early, mid, late) dengan peluang dan unsur acak.

**AI:** berbasis aturan dan skor utilitas, punya kepribadian (hemat, agresif, pembina muda) dan anggaran sama ketat dengan pemain. Tanpa API AI.

## Rancangan database (konseptual; skema final: DATABASE_SCHEMA.md (Tahap 5))
| Kelompok | Entitas |
|---|---|
| Akun | profiles |
| Referensi | dataset_versions, sources, regions, organizations, people, rosters, heroes, competition_editions |
| Karier | careers, career_teams, career_players, career_staff, contracts |
| Kompetisi | stages, fixtures, series, games, standings, qualifications |
| Aktivitas | transfer_offers, scouting_reports, training_plans, ledger_entries, inbox_messages, achievements |

Aturan: `career_id` di semua tabel karier; RLS `careers.user_id = auth.uid()`; referensi hanya-baca; uang berupa bilangan bulat; kas dihitung dari ledger.

**Perkiraan ukuran (asumsi, belum diukur):** 2–3 MB per karier-musim, sehingga 500 MB menampung sekitar seratusan karier-musim setelah data referensi dan indeks. Kebijakan pemangkasan statistik lama ditetapkan di Tahap 17.

## Struktur folder
```
mlbb-esports-manager/
├─ apps/web/src/
│  ├─ app/            # router, provider, layout
│  ├─ features/       # auth, career, roster, transfer, match, league, finance
│  ├─ components/ui/  # shadcn
│  └─ lib/            # supabase client, util, i18n
├─ packages/engine/src/   # + tests/
├─ supabase/
│  ├─ migrations/  functions/  seed/  tests/
├─ data/  (raw/, processed/, schemas/)
├─ scripts/          # Python
├─ e2e/
├─ docs/             # dokumentasi (dipindah ke sini di Tahap 6)
└─ .github/workflows/
```

## Dependensi
| Jenis | Paket (versi terbaru saat dicek) |
|---|---|
| Inti | react 19.3, react-router 8.5, @supabase/supabase-js 2.120, @tanstack/react-query 5.108, zod 4.6 |
| UI | tailwindcss 4.3, shadcn 4.24, lucide-react 1.94, react-hook-form |
| Dev | vite 8.4, typescript 6.0, eslint, prettier, vitest 5.1, Testing Library, @playwright/test 1.66, supabase CLI 3.6 |
| Data | Python 3, pydantic; pustaka pengambilan data dipilih di Tahap 6 |

**Node:** minimal 22.22 (syarat react-router 8 dan supabase-js). Docker diperlukan untuk Supabase lokal; tanpa Docker gunakan proyek cloud gratis khusus pengembangan.

Belum dipakai: state manager global, Realtime, Storage (baru diperlukan jika F05 atau aset berizin ada).
