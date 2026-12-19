# Laporan Kualitas Data
Dibuat otomatis oleh `scripts/quality_reports.py` dari hasil `scripts/validate_quality.py` (Tahap 4, 17 Desember 2026). Jangan diedit manual.

**Total 26.640 pemeriksaan · error 0 · peringatan 90 · info 83**

## Hasil per kelompok
| # | Kelompok | Hasil | Pemeriksaan | Error | Peringatan | Info |
|---|---|---|---|---|---|---|
| 1 | Validasi sumber | WARN | 2335 | 0 | 59 | 16 |
| 2 | Duplikasi organisasi | PASS | 59 | 0 | 0 | 2 |
| 3 | Duplikasi pemain | WARN | 63 | 0 | 1 | 3 |
| 4 | Normalisasi nama organisasi | PASS | 176 | 0 | 0 | 22 |
| 5 | Normalisasi nickname | WARN | 564 | 0 | 7 | 7 |
| 6 | Validasi posisi | WARN | 770 | 0 | 6 | 2 |
| 7 | Validasi roster per musim | WARN | 829 | 0 | 16 | 21 |
| 8 | Validasi statistik | PASS | 363 | 0 | 0 | 7 |
| 9 | Pemeriksaan URL sumber | WARN | 72 | 0 | 1 | 3 |
| 10 | Kelengkapan metadata | PASS | 2798 | 0 | 0 | 0 |
| 11 | Izin foto dan logo | PASS | 977 | 0 | 0 | 0 |
| 12 | Fakta vs atribut simulasi | PASS | 17634 | 0 | 0 | 0 |

PASS = tidak ada error maupun peringatan (info boleh ada); WARN = ada peringatan; FAIL = ada error (memblokir).

## Distribusi status data
| Dataset | Verified Official | Verified Secondary | Unverified | Unavailable | Permission Required |
|---|---|---|---|---|---|
| organizations (44) | 0 | 44 | 0 | 0 | 0 |
| players (188) | 8 | 180 | 0 | 0 | 0 |
| coaches (72) | 0 | 72 | 0 | 0 | 0 |
| rosters (44) | 9 | 35 | 0 | 0 | 0 |
| player_statistics (66) | 66 | 0 | 0 | 0 | 0 |

Aset (logo/foto) seluruhnya **Permission Required** dan berupa placeholder: 304 aset (44 logo, 188 foto pemain, 72 foto staf).

## Kelengkapan
| Ukuran | Terisi | Dari | % |
|---|---|---|---|
| pemain: nama asli | 60 | 188 | 31% |
| pemain: posisi | 186 | 188 | 98% |
| pemain: ≥2 sumber | 83 | 188 | 44% |
| organisasi: negara | 0 | 44 | 0% |
| organisasi: riwayat kompetisi | 33 | 44 | 75% |
| organisasi: punya roster | 29 | 44 | 65% |
| organisasi: punya staf | 27 | 44 | 61% |
| pemain: statistik | 66 | 188 | 35% |

## Kesiapan impor (ke database, Tahap 6)
`ready` siap · `ready_with_flags` boleh dengan penanda · `hold` jangan diimpor sebagai data playable sebelum diperbaiki.

| Jenis | ready | ready_with_flags | hold |
|---|---|---|---|
| award | 11 | 0 | 0 |
| organization | 29 | 0 | 15 |
| player | 114 | 72 | 2 |
| player_stat | 66 | 0 | 0 |
| roster | 27 | 16 | 1 |
| staff | 57 | 15 | 0 |

**18 record `hold`:** absolute-zero-sg (ORG_NO_ROSTER), cfu-kh (ORG_NO_ROSTER), evil-sg (ORG_NO_ROSTER), flash-kh (ORG_NO_ROSTER), galaxy-legends-kh (ORG_NO_ROSTER), galaxy-phoenix-kh (ORG_NO_ROSTER), kingdom-sg (ORG_NO_ROSTER), lefaucheux-sg (ORG_NO_ROSTER), nexora-sg (ORG_NO_ROSTER), rvz-kh (ORG_NO_ROSTER), sindicate-sg (ORG_NO_ROSTER), titan-mena (ORG_NO_ROSTER), tnr-kh (ORG_NO_ROSTER), valhalla-kh (ORG_NO_ROSTER), vigor-apex-kh (ORG_NO_ROSTER), pl-ac-my-martzy (LOW_RELIABILITY_ONLY/ROLE_MISSING/ROSTER_PARTIAL), pl-ac-my-nets (LOW_RELIABILITY_ONLY/ROLE_MISSING/ROSTER_PARTIAL), ro-ac-my-awal (LOW_RELIABILITY_ONLY/ROSTER_PARTIAL)

## Temuan (peringatan dan error)
| Kode | Jumlah | Contoh |
|---|---|---|
| LOW_RELIABILITY_ONLY | 59 | pl-vms-sizkaa: seluruh sumber berkeandalan rendah: joytify |
| ORG_NO_ROSTER | 15 | titan-mena: organisasi tanpa roster sama sekali (tidak bisa dimainkan) |
| NICK_VARIANT_CONFLICT | 7 | pl-btr-morenooo: varian berbeda huruf: ['MORENOOO', 'Moreno'] (tampilan "Morenooo") |
| LANE_GAMES_MISMATCH | 4 | evos:exp: total game lane exp = 50, game tim = 45 |
| ROLE_MISSING | 2 | pl-ac-my-nets: posisi tidak tersedia |
| PLAYER_POSSIBLE_SAME | 1 | pl-btr-ryzaa,pl-evos-ryzaa: nickname sama, kemungkinan orang yang sama, tidak terbukti; dipisah |
| ROSTER_PARTIAL | 1 | ro-ac-my-awal: roster hanya sebagian |
| URL_NONCANONICAL | 1 | vcg_onic: URL hanya berparameter (https://www.vcgamers.com/news/?p=225080) |

## Verifikasi silang yang lulus
- Jumlah kill/death/assist pemain = statistik tim resmi (9 tim).
- Total game pemain = 5 × (game klasemen + game playoff) untuk 9 tim; angka klasemen dan playoff berasal dari sumber terpisah dari statistik resmi.
- Total kill liga ≈ total death (selisih < 1%).
- Daftar pemain dan staf pada dua halaman Dot Esports (jadwal dan roster) identik (sumber sama, bukan verifikasi independen).
- Staf NAVI, Dewa United, Alter Ego, ONIC, RRQ didukung sumber kedua (cuplikan pencarian).

## Keterbatasan laporan
- Keterjangkauan URL tidak diuji otomatis (jaringan sandbox dibatasi).
- "Verified Secondary" berarti dilaporkan sumber tepercaya, bukan dibuktikan independen.
- Nama asli berasal dari satu sumber (tabel roster MSC di Wikipedia).
