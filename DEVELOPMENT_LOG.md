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
