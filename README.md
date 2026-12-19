# MLBB Esports Manager

Game web simulasi manajemen organisasi esports Mobile Legends: Bang Bang (MPL, MSC, M Series). Proyek penggemar, tidak resmi, tidak berafiliasi dengan MOONTON.

**Status:** perencanaan, riset, dan pengumpulan data (Tahap 5 dari 18). Belum ada kode aplikasi. Lihat `PROJECT_STATUS.md`.

| Dokumen | Isi |
|---|---|
| `SRS.md` | Kebutuhan fungsional dan nonfungsional |
| `TECHNICAL_DECISIONS.md` | Arsitektur dan keputusan teknis |
| `ROADMAP.md` | Roadmap Tahap 1–18 |
| `COMPETITION_RESEARCH.md` | Riset format kompetisi |
| `DATA_SOURCES.md`, `DATA_VALIDATION.md` | Sumber dan validasi data |
| `data/competitions/` | Format dan edisi kompetisi (JSON) |
| `data/*.json` | Data mentah: organisasi, pemain, pelatih, roster, statistik |
| `data/normalized/` | Data ternormalisasi, laporan kualitas, kesiapan impor |
| `DATABASE_SCHEMA.md`, `ERD.md`, `docs/DATABASE_REFERENCE.md` | Desain database Supabase, ERD, referensi skema |
| `supabase/` | Migration SQL, seed, uji SQL |
| `DATA_QUALITY_REPORT.md`, `DATA_FIXES_NEEDED.md` | Laporan kualitas dan daftar perbaikan (dibuat otomatis) |

Validasi data: `python3 scripts/run_validation.py` · Uji database: `python3 scripts/db/run_db_tests.py` (perlu PostgreSQL)

Semua nama dan merek MLBB milik pemiliknya masing-masing.
