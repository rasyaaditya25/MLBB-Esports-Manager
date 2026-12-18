# Riset Kompetisi MLBB
Dikumpulkan 17 Desember 2026. Sumber dan status per data ada di `data/competitions/*.json` dan DATA_SOURCES.md.

## 1. Struktur ekosistem 2026
- Lima region: SEA, EECA, EMEA, East Asia, Americas, di samping liga franchise/mitra. (resmi)
- **MPL aktif:** Indonesia, Filipina, Malaysia, Singapura, Kamboja, MENA.
- **MPL LATAM dihentikan**, digantikan MCT Americas, yang juga mencakup Brasil. (sekunder)
- Liga non-MPL (MCC, MTC, MSL, MCT, MLMS, MDL, MAL) diperlakukan sebagai **jalur kualifikasi**, bukan kompetisi utama.
- Acuan game: musim paruh kedua 2026 (bersamaan dengan MPL ID S18).

## 2. Liga MPL (musim acuan)
| Liga | Tim | Reguler | Seri dan poin | Playoff (6 tim) | Juara / runner-up |
|---|---|---|---|---|---|
| ID S18 | 9 | 14 Agu–18 Okt, double RR | Bo3, menang 1 | 4–8 Nov, hybrid; Bo5, LBF dan GF Bo7 | Bigetron by Vitality / Natus Vincere |
| PH S18 | 8 | 21 Agu–11 Okt, double RR | Bo3, menang 1 | 21–25 Okt, sama dengan ID | Aurora Gaming PH / Team Falcons PH |
| MY S18 | 8 | 14 Agu–18 Okt, double RR | Bo3, menang 1 | Sama dengan ID; tanggal tidak tersedia | Selangor Red Giants / Team Rey |
| MENA S10 | tidak tersedia | 11 Sep–3 Okt, single RR | Bo3, poin 3/2/1/0 | 9–23 Okt, hybrid; Bo5, GF Bo7 | Team Falcons / Titan Esports Club |
| KH S11 | 10 | 18 Sep–1 Nov, single RR | Bo3, menang 1 | 12–15 Nov, hybrid; Bo5, GF Bo7 | tidak tersedia |
| SG S12 | 10 | 17–18 Okt, 2 grup, double RR | Bo1 atau Bo2 (bertentangan) | 23–25 Okt, 3 teratas tiap grup | tidak tersedia |

**Playoff hybrid 6 tim:** R1 unggulan 3v6 dan 4v5 (gugur). Unggulan 1 melawan pemenang 4v5, unggulan 2 melawan pemenang 3v6, lalu double elimination sampai grand final. Grand final tanpa bracket reset.

**Klasemen:** poin sesuai tabel. Urutan tiebreaker musim 2026 **belum terverifikasi**; game memakai asumsi poin → selisih game → head-to-head → laga penentu.

**Akses peserta:** ID, PH tertutup (franchise); MY tertutup (8 mitra sejak 2026); SG memiliki kualifikasi terbuka (4 slot); KH dan MENA tidak tersedia.

**Catatan MENA:** mulai 2027 bermarkas di Qiddiya City (resmi).

## 3. MSC 2026 (Paris, 1 Juli–1 Agustus)
- 25 tim: 15 langsung ke main stage, 10 di Wild Card untuk 1 tempat.
- Slot langsung: ID, PH, MY masing-masing 2; SG, KH, Myanmar, MENA, Turki, EECA, East Asia, Americas, India masing-masing 1.
- Wild Card: 2 grup isi 5 (Bo1) → gauntlet lintas grup (Bo3) → 4 tim single elimination (Bo3).
- Grup: 2 grup isi 8, double elimination Bo3, 4 teratas lolos.
- Knockout: single elimination Bo5, ada perebutan juara 3, GF Bo7.
- Hasil: Team Spirit 4–3 Yangon Galacticos.
- **MSC 2027:** mekanisme Title Defender (juara dapat slot main stage, runner-up slot Wild Card). Format lain belum diumumkan.

## 4. M8 (Bangkok dan Istanbul, 17 Desember 2026–23 Januari 2027)
- Wild Card: 10 tim, 2 grup Bo1; juara grup lolos; peringkat 2–3 bracket silang Bo5 untuk 1 tempat.
- Swiss: 16 tim, 5 ronde, 3 menang lolos, 3 kalah gugur. Panjang seri belum diumumkan.
- Knockout: 8 tim double elimination; awal Bo3, lanjutan Bo5, GF Bo7.
- Main stage langsung (13): ID, PH, MY, MCT SEA, EMEA masing-masing 2; EECA, East Asia, Americas masing-masing 1.
- Wild Card (10): SEA 3, EMEA 2, EECA 2, East Asia 2, Americas 1.
- Wild Card dimulai pada tanggal pengumpulan; hasilnya belum tersedia.

## 5. Jalur kualifikasi
| Asal | MSC 2026 | M8 |
|---|---|---|
| MPL ID, PH, MY | 2 tim terbaik paruh pertama | 2 tim terbaik paruh kedua |
| MPL SG, KH | Juara → main stage | Lewat MCT SEA |
| MPL MENA | Juara → main stage, runner-up → Wild Card | Champion → main stage, runner-up → Wild Card |
| MDL ID, MDL PH, MAL MY | tidak tersedia | Juara bersaing di grup khusus MCT SEA (1 slot knockout) |

**MCT SEA** (9–13 Des, 12 tim): 2 teratas ke main stage M8, peringkat 3–4 ke Wild Card. Peringkat 5 (Tenacity) menggantikan tim yang berhalangan karena visa.

## 6. Perbedaan antar edisi
| Edisi | Perbedaan |
|---|---|
| MSC 2025 | 23 tim, grup dipecah menjadi 4 bracket GSL, Riyadh |
| MSC 2026 | 25 tim, Wild Card 10 tim, 2 bracket grup berisi 8, slot Americas berkurang, MPL LATAM diganti MCT |
| MSC 2027 | Title Defender |
| M7 | 22 tim, Wild Card 8 tim untuk 2 slot |
| M8 | 23 tim, Wild Card 10 tim untuk 3 slot, dua kota |

## 7. Implikasi untuk mesin kompetisi
- Format adalah daftar tahap berurutan; bracket ditulis sebagai graf pertandingan (`seed`, `winnerOf`, `loserOf`).
- Tipe tahap: round robin, gauntlet, single/double elimination, grup double elimination, Swiss.
- Slot dan jalur disimpan per edisi. Musim baru dalam game menyalin edisi acuan.
- `gameAssumptions` menampung aturan yang belum terverifikasi agar tidak tercampur fakta.

## 8. Kalender siklus dalam game (penyederhanaan)
Jan: M Series → Mar–Jun: MPL paruh 1 → Jul–Agu: MSC → Agu–Nov: MPL paruh 2 → Des: MCT dan kualifikasi → Jan: M Series.

## 9. Usulan untuk organisasi buatan sendiri
1. **Slot ekspansi fiktif (bawaan):** organisasi baru ditambahkan ke liga MPL pilihan, diberi label "fiktif". Berlaku sama di semua region.
2. **Jalur terbuka (opsi):** mulai dari kualifikasi terbuka MPL SG, satu-satunya yang terverifikasi.

Perlu keputusan pengguna sebelum Tahap 7.
