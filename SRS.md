# SRS — MLBB Esports Manager
Versi 1.0 · 17 Desember 2026

## 1. Ruang lingkup
Game web single-player: pemain mengelola organisasi esports MLBB; organisasi lain dijalankan AI. Cakupan: seluruh MPL regional, MSC, M Series, dan jalur kualifikasinya. Acuan awal MPL Indonesia Season 18; format dan peserta diverifikasi di Tahap 2.

**Di luar cakupan:** kontrol pertandingan MOBA, multiplayer, monetisasi, liga non-MPL sebagai kompetisi utama, aplikasi native.

**Aktor:** Tamu (daftar/masuk), Manajer (pemain game), Admin data (impor lewat skrip lokal; tidak ada panel admin di versi 1).

## 2. Kebutuhan fungsional
Prioritas: **P0** wajib agar game bisa dimainkan · **P1** wajib untuk rilis 1.0 · **P2** setelah 1.0 bila waktu ada. Kolom T = tahap (lihat ROADMAP.md).

| ID | Kebutuhan | P | T |
|---|---|---|---|
| F01 | Registrasi, login, logout | P0 | 6 |
| F02 | Buat, simpan, lanjutkan karier di cloud (maks. 3 slot per akun) | P0 | 7 |
| F03 | Pilih organisasi MPL yang ada | P0 | 7 |
| F04 | Buat organisasi sendiri (nama, singkatan, warna, logo dari preset) | P0 | 7 |
| F05 | Unggah logo sendiri | P2 | — |
| F06 | Dashboard organisasi | P0 | 8 |
| F07 | Roster: starter, cadangan, role | P0 | 8 |
| F08 | Pelatih dan staf | P1 | 8 |
| F09 | Kontrak dan gaji | P0 | 9 |
| F10 | Keuangan: kas, pemasukan, pengeluaran, sponsor, hadiah | P0 | 9 |
| F11 | Transfer dan negosiasi (mengikuti jendela transfer) | P0 | 10 |
| F12 | Scouting dengan informasi tidak penuh | P1 | 10 |
| F13 | Training, moral, chemistry, kelelahan | P1 | 11 |
| F14 | Hero pool pemain | P0 | 12 |
| F15 | Strategi, komposisi, draft pick/ban | P0 | 12 |
| F16 | Simulasi series (BO3/BO5/BO7 sesuai format) di server | P0 | 12 |
| F17 | Statistik pertandingan dan evaluasi performa | P0 | 13 |
| F18 | Jadwal, hasil, klasemen, playoff MPL per region | P0 | 14 |
| F19 | AI: roster, transfer, training, strategi, kompetisi | P0 | 15 |
| F20 | MSC, M Series, slot dan kualifikasi per edisi | P1 | 16 |
| F21 | Pergantian musim, perubahan roster, penawaran kontrak | P1 | 17 |
| F22 | Trofi, riwayat, statistik karier, reputasi manajer | P1 | 17 |
| F23 | Halaman sumber data dan atribusi | P1 | 8 |
| F24 | Antarmuka Bahasa Inggris | P2 | — |

## 3. Kebutuhan nonfungsional
| ID | Kebutuhan | Ukuran penerimaan |
|---|---|---|
| N01 | Keamanan data | RLS aktif di semua tabel; pengujian membuktikan akun A tidak bisa membaca/mengubah karier akun B |
| N02 | Integritas progres | Klien tidak bisa menulis tabel karier secara langsung; semua perubahan lewat server |
| N03 | Rahasia | Service role key tidak ada di bundle frontend atau repo |
| N04 | Kinerja | Halaman awal tampil < 3 detik (4G); aksi biasa < 1 detik; simulasi series < 5 detik |
| N05 | Batas server | Tiap request Edge Function di bawah 2 detik CPU |
| N06 | Reproduksibilitas | Seed + versi engine + input yang sama menghasilkan hasil sama |
| N07 | Responsif | Layak dipakai pada lebar 360 px sampai desktop |
| N08 | Aksesibilitas | Navigasi keyboard, label form, kontras memadai |
| N09 | Pemeliharaan | TypeScript strict; lint dan test lulus di CI |
| N10 | Konfigurasi | Format kompetisi berupa data, bukan hardcode |
| N11 | Ketertelusuran data | Data faktual punya nama sumber, URL, musim, tanggal, status verifikasi |
| N12 | Biaya | Hanya paket gratis; tanpa kartu pembayaran |
| N13 | Bahasa | UI Bahasa Indonesia; teks dipusatkan agar bisa diterjemahkan |

## 4. Alur Career Mode
1. Daftar/masuk → daftar slot karier.
2. Karier baru → nama manajer → pilih jalur:
   - **Organisasi MPL:** pilih region lalu tim; roster, anggaran simulasi, dan target pemilik ditetapkan.
   - **Organisasi sendiri:** identitas → modal awal → rekrut minimal 5 pemain (satu per role) dan 1 pelatih.
3. Server membuat salinan status dunia untuk karier itu dari versi dataset tertentu.
4. Masuk dashboard. Simpan terjadi otomatis setiap aksi.

**Aturan masuk kompetisi untuk organisasi baru** belum diputuskan: liga MPL umumnya bersistem peserta tetap/franchise di sebagian region. Opsi: (a) mode "slot ekspansi" fiktif yang diberi label jelas, atau (b) mulai dari jalur kualifikasi bila region memilikinya. Diputuskan setelah riset Tahap 2.

## 5. Gameplay loop
**Harian/mingguan:** cek kotak masuk → atur training, roster, transfer → siapkan strategi → "Lanjutkan" sampai agenda berikutnya.
**Hari pertandingan:** pilih lineup → draft pick/ban → simulasi per game (penyesuaian strategi antar game) → statistik dan evaluasi → moral, chemistry, keuangan diperbarui.
**Musim:** pramusim/transfer → reguler → playoff → MSC atau M Series bila lolos (urutan mengikuti kalender edisi) → akhir musim: hadiah, penilaian pemilik, kontrak, perkembangan pemain → musim baru.
**Gagal karier:** kas negatif berkepanjangan atau target pemilik gagal berulang → dipecat/bangkrut; manajer bisa menerima tawaran lain.

## 6. Aturan data
- Faktual (nama, roster, hasil) dipisah dari simulasi (rating, potensi, moral, gaji, nilai transfer).
- Gaji dan nilai kontrak selalu dianggap **simulasi**, kecuali ada sumber resmi.
- Data yang tidak ditemukan ditandai "Tidak tersedia".
- Peristiwa fiktif tentang orang nyata dibatasi pada urusan permainan (performa, transfer, kontrak). Tidak ada skandal, pelanggaran, atau masalah pribadi.

## 7. Risiko
| Kategori | Risiko | Mitigasi |
|---|---|---|
| Teknis | CPU Edge Function 2 detik tidak cukup untuk simulasi dunia | Proses bertahap per batch dengan kursor; uji beban di Tahap 5 |
| Teknis | Berbagi kode engine antara Vite dan Deno bermasalah | Uji coba (spike) di Tahap 5 sebelum engine ditulis |
| Teknis | Database 500 MB cepat penuh | Simpan ringkasan + seed, bukan log tiap kejadian; batas slot; ukur di Tahap 7 dan 15 |
| Teknis | Keseimbangan simulasi buruk | Uji ribuan simulasi otomatis dengan batas statistik |
| Data | Sumber resmi tidak lengkap atau berubah | Dataset berversi, status verifikasi, placeholder |
| Data | Format tiap region/edisi berbeda | Format sebagai konfigurasi (N10) |
| Biaya | Proyek Supabase gratis dijeda setelah 1 minggu tidak aktif | Dokumentasikan cara mengaktifkan kembali |
| Biaya | Paket gratis tanpa backup | Skrip ekspor manual berkala |
| Biaya | Vercel Hobby hanya non-komersial | Tanpa iklan/monetisasi; cadangan hosting statis lain |
| Keamanan | SMTP bawaan hanya mengirim ke email anggota tim proyek, 2 email/jam | Lihat keputusan D06 |
| Keamanan | Edge Function memakai service role (melewati RLS) | Verifikasi JWT dan kepemilikan di setiap fungsi, ditambah test |
| Keamanan | Spam pendaftaran, penyalahgunaan kuota | Rate limit, batas slot, validasi input |
| Aset | Merek MPL/MLBB, logo, foto pemain, gambar hero berhak cipta | Placeholder sampai ada izin; disclaimer proyek penggemar tidak resmi |
| Hukum | Data pribadi tokoh nyata | Hanya data publik yang relevan dengan kompetisi; sediakan jalur penghapusan |

Catatan: penilaian aset dan hukum di atas bukan nasihat hukum.
