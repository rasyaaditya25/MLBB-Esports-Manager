# Log Pengembangan

## 17 Desember 2026 — Tahap 1
- Memeriksa lingkungan: tidak ada file proyek sebelumnya. Node 22.23.5, npm 10.9.9.
- Mengecek versi paket di registry npm dan batas Supabase/Vercel/email lewat pencarian web.
- Menulis SRS, keputusan teknis (arsitektur, database, folder, dependensi), dan roadmap.
- Temuan: (1) TypeScript 7 belum didukung typescript-eslint; (2) SMTP bawaan Supabase tidak cocok untuk pendaftaran publik; (3) Vercel Hobby melarang penggunaan komersial.
- Pemeriksaan dokumen: 24 kebutuhan fungsional ada, semua P0/P1 menunjuk tahap yang sah; 18 tahap di roadmap; semua rujukan keputusan D terdefinisi.
- Belum dilakukan: instalasi proyek, penulisan kode, riset kompetisi.

## 17 Desember 2026 — Tahap 2
- Meriset liga MPL, MSC, M8, dan jalur kualifikasi; rilis MOONTON diutamakan.
- Membuat format dan edisi sebagai JSON, validator, dan tiga dokumen riset.
- Validator: 202 pemeriksaan lulus, termasuk uji bracket dengan hasil MPL ID S18.
- Kendala: Liquipedia menolak pengambilan halaman (hanya cuplikan); halaman resmi per liga tidak terbaca; kebijakan aset tidak ditemukan.

## 17 Desember 2026 — Tahap 3 (pengumpulan data organisasi dan pemain)
- Membaca halaman penuh: statistik resmi MPL ID S18, roster ID dan PH (Dot Esports), pratinjau MY S18, tabel roster MSC 2026 (Wikipedia).
- Membangun lima dataset JSON dengan sumber, URL, musim, tanggal, dan status per record.
- Validator baru `scripts/validate_players.py`; hasil 4.706 pemeriksaan lulus. Uji sensitivitas: 5 kesalahan sengaja terdeteksi.
- Menemukan dan memperbaiki bug tautan identitas (Ryzaa tercatat dua kali sebelum perbaikan).
- Pengecekan silang: total kill/death/assist pemain = statistik tim resmi untuk 9 tim.
- ROADMAP disesuaikan: Tahap 3 = data (selesai); fondasi → 4; database dan impor data → 5; auth dan deploy → 6; Tahap 7–18 tidak berubah.
- Kendala: Liquipedia tidak bisa diambil penuh; halaman tim resmi MPL tidak dibaca; kebijakan aset MOONTON tidak ditemukan.
- Aturan kerja baru dari pengguna: setiap tahap langsung di-commit dan di-push ke `main`; tanpa ZIP. Hasil Tahap 3 dikirim lewat satu commit (termasuk penghapusan file `.probe` sisa uji akses tulis).

## 17 Desember 2026 — Tahap 4 (validasi dan normalisasi data)
- Menutup celah Tahap 3: membaca dua halaman roster Dot Esports (staf 17 tim, pernyataan transfer) → `data/supplements/`.
- `scripts/normalize_data.py`: data mentah → `data/normalized/` (kosakata status baru, registri sumber, pemisahan fakta/turunan/simulasi, kesiapan impor).
- `scripts/validate_quality.py`: 12 kelompok pemeriksaan, 26.640 pemeriksaan, 0 error. `scripts/quality_reports.py` membuat laporan; `scripts/run_validation.py` menjalankan semua.
- Temuan penting: (1) penggabungan Ryzaa di Tahap 3 tidak berdasar sumber, dibatalkan; (2) label lane statistik resmi EVOS/ONIC tidak cocok dengan jumlah game tim; (3) roster "awal musim" ID bertanggal setelah musim mulai; (4) 59 record hanya bersumber situs berkeandalan rendah.
- Uji mutasi pada validator: 12/12 terdeteksi.
- ROADMAP disesuaikan: Tahap 4 = validasi; fondasi → 5; database + impor + autentikasi + deploy awal → 6; Tahap 7–18 tetap.
- Keterbatasan: keterjangkauan URL tidak diuji otomatis; 16 dari 24 sumber hanya dibaca lewat cuplikan pencarian; tidak ada pengumpulan data baru selain staf dan transfer.

## 19 Desember 2026 — Tahap 5 (desain database Supabase)
- Merancang skema `ref` (fakta) dan `game` (simulasi) + `public.profiles`; 7 migration; 56 tabel, RLS pada semuanya.
- `scripts/db/generate_seed.py`: seed dari dataset ternormalisasi (1.822 baris; 18 record `hold` dikecualikan, dicatat di manifest).
- Suite uji SQL (`supabase/tests`, `scripts/db/run_db_tests.py`): PostgreSQL 16 sementara dengan stub `auth`; 202 PASS. Termasuk atomisitas (kegagalan disuntikkan di langkah terakhir), idempotensi, isolasi karier, hak klien hanya-baca, audit katalog.
- `scripts/db/mutation_check.py`: 18 kerusakan sengaja pada migration, semua terdeteksi. Satu mutasi awal tidak valid (regex salah) dan diperbaiki.
- ERD dan referensi skema dibuat dari katalog database (`generate_docs.py`); sintaks Mermaid diverifikasi dengan parser Mermaid.
- Temuan selama pengerjaan: 53 FK tanpa indeks → ditambahkan 15 indeks berawalan `career_id` dan audit "setiap tabel karier punya indeks career_id"; pola id staf mengandung underscore (regex dilonggarkan).
- ROADMAP: Tahap 5 = desain database; Tahap 6 = fondasi + autentikasi + deploy awal; Tahap 7–18 tetap.
- Keterbatasan: belum diuji di Supabase asli; config.toml belum diverifikasi CLI; konkurensi multi-sesi belum diuji.
