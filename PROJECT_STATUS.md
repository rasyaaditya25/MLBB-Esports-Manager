# Status Proyek
Diperbarui: 17 Desember 2026

- **Tahap terakhir selesai:** 4 — Validasi dan Normalisasi Data
- **Sedang dikerjakan:** tidak ada (menunggu perintah)
- **Berikutnya:** Tahap 5 — Fondasi proyek (penomoran roadmap disesuaikan; lihat ROADMAP.md)

## File utama
- Dokumen: SRS, ROADMAP, TECHNICAL_DECISIONS, COMPETITION_RESEARCH, DATA_SOURCES, DATA_VALIDATION, **DATA_QUALITY_REPORT**, **DATA_FIXES_NEEDED**, PROJECT_STATUS, DEVELOPMENT_LOG, NEXT_STEPS, README
- Data mentah: `data/*.json`, `data/competitions/*.json`
- Data Tahap 4: `data/supplements/` (staf, pernyataan transfer, hasil ID S18) dan `data/normalized/` (dataset ternormalisasi, sources, vocabulary, simulation_schema, identity_links, import_readiness, quality_report)
- Skrip: `scripts/run_validation.py` (menjalankan semuanya), normalize_data, validate_competitions, validate_players, validate_quality, quality_reports

## Jumlah data (ternormalisasi)
44 organisasi · 188 pemain · 44 roster · 72 staf · 66 statistik pemain, 9 statistik tim, 11 penghargaan · 24 sumber.

## Kesiapan impor
| Jenis | ready | ready_with_flags | hold |
|---|---|---|---|
| organisasi | 29 | 0 | 15 |
| pemain | 114 | 72 | 2 |
| roster | 27 | 16 | 1 |
| staf | 57 | 15 | 0 |
| statistik pemain | 66 | 0 | 0 |
| penghargaan | 11 | 0 | 0 |

**Belum layak diimpor (hold):** 15 organisasi KH/SG/MENA tanpa roster (absolute-zero-sg, cfu-kh, evil-sg, flash-kh, galaxy-legends-kh, galaxy-phoenix-kh, kingdom-sg, lefaucheux-sg, nexora-sg, rvz-kh, sindicate-sg, titan-mena, tnr-kh, valhalla-kh, vigor-apex-kh); pemain Nets dan Martzy (posisi tidak tersedia) beserta roster AC Esports (sebagian).

## Fitur selesai
Belum ada. Belum ada kode aplikasi.

## Pengujian
`python3 scripts/run_validation.py` → LULUS. Validator kualitas: 26.640 pemeriksaan, 0 error, 90 peringatan, 83 info. Validator Tahap 2 (202) dan Tahap 3 (4.706) lulus. 12 uji mutasi terdeteksi semua. Belum ada kode aplikasi yang diuji.

## Error belum selesai
Tidak ada error. Peringatan terbuka: lihat DATA_FIXES_NEEDED.md.

## Keputusan penting
TECHNICAL_DECISIONS.md (D01–D12). Tambahan: kosakata status baru (5 nilai); Ryzaa dipisah, Koyl/Koyly digabung; fakta dipisah dari simulasi; roadmap 18 tahap dipertahankan dengan menggabungkan database dan autentikasi di Tahap 6.

## Hal terbuka
| Hal | Diselesaikan di |
|---|---|
| Celah data (DATA_FIXES_NEEDED.md) | opsional sebelum Tahap 6 |
| Data hero (belum dikumpulkan) | Tahap 6 |
| Jalur organisasi buatan sendiri (keputusan pengguna) | sebelum Tahap 7 |
| Izin logo/foto/gambar hero (kebijakan tidak ditemukan) | placeholder sampai ada izin |
| Batas Supabase dari halaman harga resmi | Tahap 5 |
| Login Google atau SMTP untuk reset password | Tahap 6 |
| Token GitHub di chat masih aktif: hapus | pengguna |
