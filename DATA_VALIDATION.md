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
