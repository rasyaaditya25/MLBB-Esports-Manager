# Roadmap Tahap 1–18
Satu tahap selesai dan diuji sebelum lanjut. Tahap besar boleh dipecah (mis. 12a, 12b). Judul Tahap 2–5 ditetapkan pengguna; tahap 6–18 adalah usulan (disesuaikan setelah Tahap 5).

| T | Judul | Hasil utama | Selesai bila |
|---|---|---|---|
| 1 | Analisis dan perencanaan | SRS, arsitektur, roadmap | Dokumen lengkap dan konsisten |
| 2 | Riset kompetisi MLBB | Daftar region MPL, format, MSC, M Series, jalur dan slot; DATA_SOURCES.md, DATA_VALIDATION.md | Setiap klaim punya sumber dan status |
| 3 | Pengumpulan data organisasi dan pemain | organizations, players, coaches, rosters, player_statistics (JSON), validator | Validator lulus; data kosong ditandai |
| 4 | Validasi dan normalisasi data | Dataset ternormalisasi, validator 12 kelompok, laporan kualitas, daftar perbaikan, penanda kesiapan impor | Validator lulus tanpa error; data belum layak impor ditandai |
| 5 | Desain database Supabase | ERD, migration SQL, seed tervalidasi, RLS, DATABASE_SCHEMA.md, suite uji database | Migration, seed, RLS lulus uji pada PostgreSQL; uji mutasi mendeteksi kerusakan |
| 6 | Fondasi proyek, autentikasi, dan deploy awal | Monorepo, tooling, CI, spike engine di Edge Function, penerapan migration + seed ke proyek Supabase, login, URL publik, data hero, DEPLOYMENT_GUIDE.md | Build/lint/test lulus; uji isolasi lewat JWT sungguhan; login berjalan di URL publik |
| 7 | Career Mode | Karier baru, dua jalur, simpan/lanjut | Lanjut dari perangkat lain berhasil |
| 8 | Dashboard, roster, staf | UI organisasi, halaman sumber | Perubahan lineup tersimpan dan tervalidasi |
| 9 | Kontrak dan keuangan | Gaji, ledger, sponsor | Saldo konsisten dengan ledger |
| 10 | Transfer dan scouting | Negosiasi, jendela transfer | Transaksi atomik; aturan teruji |
| 11 | Training, moral, chemistry | Perkembangan pemain | Efek terukur dalam test |
| 12 | Draft dan engine pertandingan | Pick/ban, simulasi server | Deterministik; uji keseimbangan lulus |
| 13 | UI pertandingan dan statistik | Alur hari pertandingan, evaluasi | Satu series bisa dimainkan penuh |
| 14 | Liga MPL | Jadwal, klasemen, playoff | Satu musim tiap region selesai otomatis |
| 15 | AI organisasi | Roster, transfer, strategi AI | Simulasi multi-musim tanpa roster tidak sah |
| 16 | MSC, M Series, kualifikasi | Slot per edisi | Jalur lolos sesuai konfigurasi |
| 17 | Progresi karier | Musim baru, trofi, reputasi | Dua musim berturut-turut berjalan |
| 18 | Pengujian akhir dan rilis | E2E, audit keamanan, deployment final | Semua P0 dan P1 lulus di URL publik |

**Tonggak:** bisa login (T6) · bisa punya tim (T8) · bisa bertanding (T13) · satu musim penuh (T15) · rilis 1.0 (T18).
