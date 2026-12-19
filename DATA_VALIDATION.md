# Validasi Data
Diperiksa 17 Desember 2026.

## Pemeriksaan otomatis
`python3 scripts/validate_competitions.py` → 202 pemeriksaan, 0 gagal. Meliputi kelengkapan sumber, status, rujukan format, jumlah peserta, urutan tanggal, hitungan slot MSC 2026 dan M8, serta uji bracket hybrid terhadap hasil playoff MPL ID S18.

Pemeriksaan ini menguji **konsistensi**, bukan kebenaran sumber.

## Status per kelompok
| Data | Status |
|---|---|
| Format M8 | Terverifikasi resmi |
| MCT SEA 2026, Title Defender | Terverifikasi resmi |
| MPL MY S18: tanggal reguler, 8 tim, 2 slot M8 | Terverifikasi resmi; format dan daftar tim sekunder |
| Daftar tim M8 dan slot per region | Sekunder (merujuk rilis resmi) |
| MPL ID, PH, MENA, KH, SG | Sekunder |
| MSC 2026 | Sekunder; rilis format resmi hanya terbaca sebagian |
| Tiebreaker MPL | Belum terverifikasi |
| Logo, foto, gambar hero | Memerlukan izin penggunaan aset |

## Konflik antar sumber
| Hal | Konflik | Penanganan |
|---|---|---|
| Hadiah MSC 2026 | US$3.000.000 vs US$3.025.000 | Tidak dimasukkan ke JSON |
| Wild Card MSC 2026 | Wikipedia menyebut Bo1 dan Bo3 untuk fase grup | Dipakai Bo1, sesuai hasil pertandingan |
| Seri reguler MPL SG S12 | Bo1 vs Bo2 | `null`; asumsi game Bo1 |
| Playoff MPL ID dan KH | "Double elimination" vs "hybrid" | Dipakai hybrid, sesuai rincian bracket |

## Belum ditemukan
- Peserta MPL MENA S10, KH S11, SG S12; juara KH S11 dan SG S12.
- Struktur playoff SG S12.
- Tanggal playoff MPL MY S18.
- Jadwal MPL musim paruh pertama 2026 yang lengkap untuk semua region.
- Jadwal per pertandingan MPL (game akan membuat jadwal sendiri).
- Tiebreaker resmi MPL 2026, aturan roster, jendela transfer, jumlah pemain terdaftar.
- Panjang seri Swiss M8; hasil Wild Card M8.
- Format 2027 untuk semua MPL dan MSC.
- Kebijakan aset atau proyek penggemar MOONTON.

# Tahap 3 — organisasi, pemain, pelatih, roster, statistik
Diperiksa 17 Desember 2026.

## Pemeriksaan otomatis
`python3 scripts/validate_players.py` → 4.706 pemeriksaan, 0 gagal, 1 peringatan. Cakupan: kelengkapan sumber/status/tanggal, rujukan antar-file, logo dan foto wajib placeholder, 5 lane starter pada roster lengkap, nama peserta edisi MPL ID/PH/MY sama dengan nama organisasi, KDA dihitung ulang, dan **jumlah kill/death/assist pemain harus sama dengan statistik tim resmi** (9 tim, lolos semua), serta total game pemain = 5 × game tim (4 tim diuji).
Uji sensitivitas validator: 5 kesalahan sengaja (angka kill, sumber dihapus, logo diisi, rujukan hilang, lane ganda) semuanya terdeteksi.

**Peringatan:** nickname "Joshua" muncul pada dua pemain ID berbeda (RRQ Hoshi EXP; Natus Vincere jungler, ditulis "Joshuaa" di sumber resmi). Keduanya sengaja tidak digabung.

## Jumlah record
| File | Jumlah |
|---|---|
| organizations.json | 44 organisasi (ID 9, PH 8, MY 8, MENA 3, KH 9, SG 7) |
| players.json | 188 pemain (ID 67, PH 49, MY 48, MENA 12, KH 6, SG 6); 60 punya nama asli |
| rosters.json | 44 roster: 25 awal musim, 9 statistik resmi ID, 10 roster MSC 2026 |
| coaches.json | 33 catatan staf (16 head coach, 7 manajer, 5 asisten, 3 analis, 1 staf lain, 1 tim pelatih) |
| player_statistics.json | 66 statistik pemain, 9 statistik tim, 11 penghargaan |

Status pemain: 179 sekunder, 8 resmi (hanya muncul di statistik resmi), 1 belum terverifikasi (Ryzaa).

## Keterbatasan dan catatan kualitas
- **Roster adalah snapshot**, bukan riwayat lengkap. Roster ID dan PH berasal dari daftar awal musim; untuk ID, statistik resmi menambah 8 pemain yang bergabung/diaktifkan selama musim. Perubahan tengah musim PH dan MY tidak tercakup.
- **Nama asli** hanya ada untuk 60 pemain dari tabel roster MSC 2026 (Wikipedia). Ejaan dipertahankan apa adanya dan dapat mengandung salah eja. Tidak diperluas ke pemain lain. Kolom nama asli pemain yang tidak dipublikasikan sumber: `tidak_tersedia`.
- **Gabungan identitas:** satu-satunya tautan antar-organisasi adalah Ryzaa (Vitality di MSC 2026 → EVOS di ID S18), berdasarkan nickname yang sama, belum terverifikasi. Pemain lain yang pindah organisasi tidak terdeteksi karena riwayat sebelum 2026 tidak dikumpulkan.
- **Alias ARFY (Dingarai) dan YAZUKEE (Affan)** dari halaman statistik resmi dicocokkan lewat angka kill yang sama (194 dan 187), bukan keterangan eksplisit.
- **Statistik ID S18** mencakup reguler + playoff (total game tim cocok dengan jumlah seri). Tidak ada statistik pemain untuk PH, MY, MENA, KH, SG.
- **Roster AC Esports** hanya dua nama (Nets, Martzy) tanpa posisi.
- Persentase kontribusi (`killParticipationPct`) dan KDA disalin dari sumber; rata-rata kill/death/assist dihitung ulang di `derived`.
- Status "resmi" pada `players.json` berarti hanya bersumber dari halaman statistik resmi, bukan bahwa seluruh data pemain itu diverifikasi MPL.

## Tidak tersedia / belum ditemukan
- Nama asli ±128 pemain, usia, kewarganegaraan, tanggal lahir.
- Staf pelatih sebagian besar tim ID dan PH (hanya ONIC, Vitality/BTR, TLPH, Falcons PH dan tim pelatih NAVI), serta Team Flash dan Invictus Gaming (MY).
- Roster MENA S10, KH S11, SG S12 untuk seluruh peserta (hanya 4 tim lewat roster MSC 2026); daftar lengkap peserta KH dan SG.
- Juara KH S11 dan SG S12.
- Statistik pemain di luar ID S18, statistik karier, riwayat organisasi sebelum 2026.
- Negara asal, tahun berdiri, warna, dan identitas visual organisasi.
- Halaman tim resmi tiap liga (`/teams`) belum dibaca; kemungkinan menjadi sumber roster resmi.
- Logo dan foto: 44 logo dan 188 foto seluruhnya placeholder (`perlu_izin_aset`).

# Tahap 4 — validasi dan normalisasi
Diperiksa 17 Desember 2026. Hasil rinci: DATA_QUALITY_REPORT.md; tindakan: DATA_FIXES_NEEDED.md.

## Alur dan skrip
`python3 scripts/run_validation.py` menjalankan: `normalize_data.py` (mentah → `data/normalized/`) → `validate_competitions.py` → `validate_players.py` → `validate_quality.py --write-reports`. Hasil: **26.640 pemeriksaan kualitas, 0 error, 90 peringatan, 83 info**; validator Tahap 2 dan 3 tetap lulus. Uji sensitivitas: 12 kesalahan sengaja (angka statistik, KDA, status resmi palsu, URL logo, atribut simulasi, nama ganda, lane ganda, pemain di dua organisasi, URL http, domain resmi palsu, tanpa sumber) semuanya terdeteksi.

## Status data (kosakata baru)
| Lama | Baru | Aturan |
|---|---|---|
| resmi | Verified Official | hanya bila semua sumber berdomain resmi (`en.moonton.com`, `id-mpl.com`) |
| sekunder | Verified Secondary | dilaporkan sumber tepercaya; bukan bukti independen |
| belum_terverifikasi | Unverified | klaim ambigu |
| tidak_tersedia | Unavailable | tidak ditemukan |
| perlu_izin_aset | Permission Required | semua logo, foto; hanya placeholder |
Data mentah tetap memakai istilah lama; yang dinormalisasi memakai kode `verified_official`, `verified_secondary`, `unverified`, `unavailable`, `permission_required`.

## Keputusan normalisasi
- **Ryzaa dipisah** menjadi dua record (Vitality/MSC dan EVOS/S18) dengan `possibleSameAs` berstatus Unverified. Penggabungan di Tahap 3 dibatalkan karena tidak ada pernyataan sumber.
- **Koyl digabung dengan Koyly** (PRO Esports di MSC → Aurora PH): Dot Esports menyatakannya eksplisit.
- **Nama organisasi:** nama sumber dipertahankan (dibutuhkan untuk mencocokkan peserta edisi); `displayName` memberi kode region pada merek lintas region (ONIC ID/PH, Team Liquid ID/PH, Team Falcons PH/MENA, Team Flash MY/KH). Hubungan antar-organisasi satu merek berstatus Unverified dan tidak digabung.
- **Nickname:** `display` memakai ejaan statistik resmi bila ada; kapitalisasi seluruhnya huruf besar diturunkan ke Title Case dan ditandai `caseDerived`. Alias dalam game (ARFY, YAZUKEE) disimpan terpisah (`inGameAliases`). 7 nickname memiliki varian berbeda huruf dan ditandai `confidence: medium`.
- **Roster:** nama kolom dibuat konsisten (`snapshotType`, `snapshotDate`, `slot`); roster ID/PH kini bersumber dua halaman Dot Esports dengan tanggal 20 Agu 2026. Untuk ID, tanggal itu setelah musim dimulai (14 Agu), jadi bukan roster pra-musim murni.
- **Fakta vs simulasi:** berkas faktual tidak boleh memuat atribut simulasi (rating, potential, morale, chemistry, gaji, nilai pasar, dsb.), divalidasi otomatis. Skema atribut simulasi ada di `simulation_schema.json` tanpa nilai. Angka turunan (rata-rata kill, dll.) diberi label `derived`.

## Data yang ditambahkan di Tahap 4 (penutup celah)
- 39 staf pelatih S18 (20 ID, 19 PH) dari dua halaman roster Dot Esports; 10 di antaranya didukung sumber kedua.
- 9 pernyataan transfer di `data/supplements/stage4_transfers.json`: 3 eksplisit, 2 gabungan dua sumber, 4 hanya kesamaan nickname (Unverified).
- Klasemen dan hasil playoff ID S18 (`id_s18_results.json`) hanya untuk validasi silang statistik.

## Temuan yang tidak dapat diselesaikan dari sumber yang ada
Lihat DATA_FIXES_NEEDED.md. Ringkas: 15 organisasi KH/SG/MENA tanpa roster; roster AC Esports sebagian; 59 record hanya bersumber situs berkeandalan rendah (terutama roster MY); 7 ejaan nickname meragukan; 4 label lane pada statistik resmi tidak cocok dengan jumlah game tim (EVOS, ONIC).
