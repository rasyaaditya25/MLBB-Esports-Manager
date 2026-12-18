# MLBB Esports Manager

Game web simulasi manajemen organisasi esports Mobile Legends: Bang Bang (MPL, MSC, M Series). Proyek penggemar, tidak resmi, tidak berafiliasi dengan MOONTON.

**Status:** perencanaan, riset, dan pengumpulan data (Tahap 3 dari 18). Belum ada kode aplikasi. Lihat `PROJECT_STATUS.md`.

| Dokumen | Isi |
|---|---|
| `SRS.md` | Kebutuhan fungsional dan nonfungsional |
| `TECHNICAL_DECISIONS.md` | Arsitektur dan keputusan teknis |
| `ROADMAP.md` | Roadmap Tahap 1–18 |
| `COMPETITION_RESEARCH.md` | Riset format kompetisi |
| `DATA_SOURCES.md`, `DATA_VALIDATION.md` | Sumber dan validasi data |
| `data/competitions/` | Format dan edisi kompetisi (JSON) |
| `data/*.json` | Organisasi, pemain, pelatih, roster, statistik |

Validasi data: `python3 scripts/validate_competitions.py` dan `python3 scripts/validate_players.py`

Semua nama dan merek MLBB milik pemiliknya masing-masing.
