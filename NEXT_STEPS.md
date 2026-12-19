# Langkah Berikutnya

**Pekerjaan berikutnya adalah Tahap 6 — Fondasi proyek, autentikasi, dan deploy awal.** Jangan dimulai sebelum ada perintah pengguna.

## Cakupan Tahap 6 (lihat ROADMAP.md)
Monorepo + tooling (lint, typecheck, test, build), CI, spike `packages/engine` di Edge Function, pindahkan dokumen ke `docs/`, membuat proyek Supabase gratis dan menerapkan migration + seed, login/daftar, URL publik (Vercel Hobby), data hero. Ulangi uji isolasi RLS memakai JWT sungguhan dan uji konkurensi dua sesi.

## Tindakan pengguna yang dibutuhkan di Tahap 6
Membuat akun dan proyek Supabase (gratis), memberikan URL proyek dan anon key (bukan service role key) untuk frontend, dan menyimpan service role key hanya sebagai secret Edge Function.

## Keputusan yang ditunggu
- Jalur organisasi buatan sendiri (COMPETITION_RESEARCH.md bagian 9), paling lambat sebelum Tahap 7.
- Apakah celah data (DATA_FIXES_NEEDED.md) dikejar sebelum karier dibuat dari data itu.

## GitHub
Setiap tahap berakhir dengan satu commit konvensional ke `main`, diverifikasi di GitHub, tanpa ZIP. Di percakapan baru: clone repo dan minta token (Contents: Read and write, satu repo, masa berlaku pendek).
