# Status Proyek
Diperbarui: 17 Desember 2026

- **Tahap terakhir selesai:** 3 — Pengumpulan Data Organisasi dan Pemain
- **Sedang dikerjakan:** tidak ada (menunggu perintah)
- **Berikutnya:** Tahap 4 — Fondasi proyek (penomoran roadmap disesuaikan; lihat ROADMAP.md)

## File
- Dokumen: SRS.md, ROADMAP.md, TECHNICAL_DECISIONS.md, COMPETITION_RESEARCH.md, DATA_SOURCES.md, DATA_VALIDATION.md, PROJECT_STATUS.md, DEVELOPMENT_LOG.md, NEXT_STEPS.md, README.md
- Data kompetisi: data/competitions/competition_formats.json, competition_editions.json
- Data Tahap 3: data/organizations.json, players.json, coaches.json, rosters.json, player_statistics.json
- Skrip: scripts/validate_competitions.py, scripts/validate_players.py

## Jumlah data (Tahap 3)
44 organisasi · 188 pemain · 44 roster · 33 catatan staf · 66 statistik pemain, 9 statistik tim, 11 penghargaan.

## Fitur selesai
Belum ada. Belum ada kode aplikasi.

## Pengujian
Validator kompetisi 202 pemeriksaan lulus; validator pemain 4.706 pemeriksaan lulus (1 peringatan homonim yang disengaja). Belum ada kode aplikasi yang diuji.

## Error belum selesai
Tidak ada.

## Keputusan penting
TECHNICAL_DECISIONS.md (D01–D12). Tambahan Tahap 3: logo/foto selalu placeholder; nama asli hanya dari roster turnamen yang dipublikasikan; roster disimpan sebagai snapshot bersumber, bukan riwayat lengkap.

## Hal terbuka
| Hal | Diselesaikan di |
|---|---|
| Daftar data yang belum ditemukan (DATA_VALIDATION.md) | sebelum/di Tahap 5 |
| Data hero (belum dikumpulkan) | Tahap 5 |
| Jalur organisasi buatan sendiri (keputusan pengguna) | sebelum Tahap 7 |
| Izin logo/foto/gambar hero (kebijakan tidak ditemukan) | placeholder sampai ada izin |
| Batas Supabase dari halaman harga resmi | Tahap 4 |
| Login Google atau SMTP untuk reset password | Tahap 6 |
| Token GitHub yang dibagikan di chat masih aktif (terbukti dipakai untuk push Tahap 3): hapus setelah tahap ini | pengguna |
