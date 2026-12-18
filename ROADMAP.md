# Roadmap Tahap 1–18
Satu tahap selesai dan diuji sebelum lanjut. Tahap besar boleh dipecah (mis. 12a, 12b). Judul Tahap 2 dan 3 ditetapkan pengguna; tahap 4–18 adalah usulan (disesuaikan setelah Tahap 3).

| T | Judul | Hasil utama | Selesai bila |
|---|---|---|---|
| 1 | Analisis dan perencanaan | SRS, arsitektur, roadmap | Dokumen lengkap dan konsisten |
| 2 | Riset kompetisi MLBB | Daftar region MPL, format, MSC, M Series, jalur dan slot; DATA_SOURCES.md, DATA_VALIDATION.md | Setiap klaim punya sumber dan status |
| 3 | Pengumpulan data organisasi dan pemain | organizations, players, coaches, rosters, player_statistics (JSON), validator | Validator lulus; data kosong ditandai |
| 4 | Fondasi proyek | Monorepo, tooling, CI, spike engine di Edge Function | Build, lint, test lulus; spike terbukti |
| 5 | Database dan impor data | Migrasi, RLS, impor dataset Tahap 2–3, data hero, DATABASE_SCHEMA.md | Test isolasi antar akun lulus; impor lolos validasi |
| 6 | Autentikasi dan deploy awal | Daftar/login, rute terlindungi, DEPLOYMENT_GUIDE.md | Login berjalan di URL publik |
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
