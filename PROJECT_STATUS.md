# Status Proyek
Diperbarui: 19 Desember 2026

- **Tahap terakhir selesai:** 5 — Desain Database Supabase
- **Sedang dikerjakan:** tidak ada (menunggu perintah)
- **Berikutnya:** Tahap 6 — Fondasi proyek, autentikasi, dan deploy awal (penomoran roadmap disesuaikan; lihat ROADMAP.md)

## File utama
- Database: `DATABASE_SCHEMA.md`, `ERD.md`, `docs/DATABASE_REFERENCE.md` (dua terakhir dibuat otomatis), `supabase/config.toml`, `supabase/migrations/` (7), `supabase/seed.sql` (dibuat otomatis), `supabase/seed_manifest.json`, `supabase/tests/` (6 berkas SQL)
- Skrip database: `scripts/db/run_db_tests.py`, `generate_seed.py`, `generate_docs.py`, `mutation_check.py`, `pgharness.py`
- Data dan validasi (Tahap 2–4): `data/`, `data/normalized/`, `scripts/run_validation.py`, DATA_QUALITY_REPORT.md, DATA_FIXES_NEEDED.md
- Dokumen: SRS, ROADMAP, TECHNICAL_DECISIONS (D01–D21), COMPETITION_RESEARCH, DATA_SOURCES, DATA_VALIDATION, README

## Database (ringkas)
56 tabel · 3 view · 100 FK · 167 CHECK · 3 exclusion · 145 indeks · 55 policy RLS · 15 fungsi. Seed 1.822 baris di 24 tabel (29 organisasi, 186 pemain, 43 roster, 72 staf, 66 statistik pemain, 12 edisi, 6 format). 18 record `hold` dikecualikan.

## Fitur selesai
Belum ada fitur aplikasi. Selesai: desain dan implementasi skema database, RLS, seed, transaksi `complete_transfer`.

## Pengujian
- `python3 scripts/db/run_db_tests.py` → 202 pengujian PASS, 0 gagal (PostgreSQL 16 + stub `auth`).
- `python3 scripts/db/mutation_check.py` → 18 dari 18 kerusakan sengaja terdeteksi.
- Validator data Tahap 2–4: lulus (`python3 scripts/run_validation.py`).
- Mermaid ERD: 5 blok valid menurut parser Mermaid.
- **Belum diuji:** Supabase asli/CLI, JWT dan PostgREST sungguhan, konkurensi multi-sesi, kinerja pada volume besar.

## Error belum selesai
Tidak ada. Keterbatasan: lihat DATABASE_SCHEMA.md bagian 11.

## Keputusan penting
D13–D21 (TECHNICAL_DECISIONS.md): skema `ref`/`game`, PK slug vs uuid, FK komposit per karier, roster/kontrak temporal, ledger append-only, perintah idempoten + revision, klien hanya-baca, soft delete + purge terkontrol. Roadmap tetap 18 tahap: Tahap 6 kini mencakup fondasi, autentikasi, dan deploy awal.

## Hal terbuka
| Hal | Diselesaikan di |
|---|---|
| Uji pada Supabase asli (CLI/cloud), uji isolasi lewat JWT, uji konkurensi | Tahap 6 |
| Data hero (`ref.heroes` kosong) | Tahap 6 |
| Celah data (DATA_FIXES_NEEDED.md; 18 record `hold`) | opsional |
| Jalur organisasi buatan sendiri (keputusan pengguna) | sebelum Tahap 7 |
| Izin logo/foto/gambar hero (kebijakan tidak ditemukan) | placeholder sampai ada izin |
| Batas Supabase dari halaman harga resmi | Tahap 6 |
| Login Google atau SMTP untuk reset password | Tahap 6 |
| Token GitHub di chat masih aktif: hapus | pengguna |
