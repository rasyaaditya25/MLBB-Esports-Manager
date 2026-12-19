# MLBB Esports Manager

Game web simulasi manajemen organisasi esports Mobile Legends: Bang Bang (MPL, MSC, M Series). Proyek penggemar, tidak resmi, tidak berafiliasi dengan MOONTON.

**Status:** perencanaan, riset, dan pengumpulan data (Tahap 4 dari 18). Belum ada kode aplikasi. Lihat `PROJECT_STATUS.md`.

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
| `DATA_QUALITY_REPORT.md`, `DATA_FIXES_NEEDED.md` | Laporan kualitas dan daftar perbaikan (dibuat otomatis) |

Seluruh validasi: `python3 scripts/run_validation.py`

Semua nama dan merek MLBB milik pemiliknya masing-masing.
