# Daftar Data yang Perlu Diperbaiki
Dibuat otomatis dari `quality_report.json`. P1 = memblokir impor sebagai data playable; P2 = memengaruhi akurasi; P3 = kosmetik/informasi.

| Prioritas | Kode | Jumlah | Subjek | Tindakan |
|---|---|---|---|---|
| P1 | ORG_NO_ROSTER | 15 | titan-mena, galaxy-legends-kh, cfu-kh, vigor-apex-kh, valhalla-kh, flash-kh … (+9) | kumpulkan roster atau jangan impor sebagai tim playable |
| P1 | ROLE_MISSING | 2 | pl-ac-my-nets, pl-ac-my-martzy | cari posisi dari sumber roster |
| P1 | ROSTER_PARTIAL | 1 | ro-ac-my-awal | lengkapi dari sumber |
| P2 | LOW_RELIABILITY_ONLY | 59 | pl-vms-sizkaa, pl-vms-eyymal, pl-rrq-tora-lehtzy, pl-rrq-tora-superkenn, pl-rrq-tora-yehezkiel, pl-rrq-tora-aj … (+53) | cari sumber kedua atau sumber resmi |
| P2 | NICK_VARIANT_CONFLICT | 7 | pl-btr-morenooo, pl-onic-id-lutpi, pl-onic-id-ssamuel, pl-geek-id-aboyy, pl-evos-rendyyy, pl-navi-aprho … (+1) | konfirmasi ejaan IGN dari sumber resmi |
| P2 | PLAYER_POSSIBLE_SAME | 1 | pl-btr-ryzaa,pl-evos-ryzaa | cari sumber yang menyatakan transfer |
| P3 | LANE_GAMES_MISMATCH | 4 | evos:exp, evos:jungle, onic-id:mid, onic-id:roam | label lane pada statistik resmi bersifat tetap; pemain mungkin bermain di lane lain |
| P3 | URL_NONCANONICAL | 1 | vcg_onic | ganti dengan URL kanonik |

## Detail

### P1 · ORG_NO_ROSTER (15)
- `titan-mena`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `galaxy-legends-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `cfu-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `vigor-apex-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `valhalla-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `flash-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `tnr-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `rvz-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `galaxy-phoenix-kh`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `absolute-zero-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `evil-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `kingdom-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `lefaucheux-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `sindicate-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)
- `nexora-sg`: organisasi tanpa roster sama sekali (tidak bisa dimainkan)

### P1 · ROLE_MISSING (2)
- `pl-ac-my-nets`: posisi tidak tersedia
- `pl-ac-my-martzy`: posisi tidak tersedia

### P1 · ROSTER_PARTIAL (1)
- `ro-ac-my-awal`: roster hanya sebagian

### P2 · LOW_RELIABILITY_ONLY (59)
- `pl-vms-sizkaa`: seluruh sumber berkeandalan rendah: joytify
- `pl-vms-eyymal`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-lehtzy`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-superkenn`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-yehezkiel`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-aj`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-izzshiki`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-loleal`: seluruh sumber berkeandalan rendah: joytify
- `pl-rrq-tora-addboy`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-jeymz`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-chibii`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-zieyy`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-cikugais`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-amzziq`: seluruh sumber berkeandalan rendah: joytify
- `pl-btrm-grboy`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-3mar`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-garyy`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-uk1r`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-vanix`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-xorn`: seluruh sumber berkeandalan rendah: joytify
- `pl-flash-my-osker`: seluruh sumber berkeandalan rendah: joytify
- `pl-ig-my-ye3`: seluruh sumber berkeandalan rendah: joytify
- `pl-ig-my-rezza`: seluruh sumber berkeandalan rendah: joytify
- `pl-ig-my-lunnn`: seluruh sumber berkeandalan rendah: joytify
- `pl-ig-my-treacky`: seluruh sumber berkeandalan rendah: joytify
- … dan 34 lainnya (lihat `data/normalized/quality_report.json`)

### P2 · NICK_VARIANT_CONFLICT (7)
- `pl-btr-morenooo`: varian berbeda huruf: ['MORENOOO', 'Moreno'] (tampilan "Morenooo")
- `pl-onic-id-lutpi`: varian berbeda huruf: ['LUTPI', 'Lutpi', 'Lutpiii'] (tampilan "Lutpi")
- `pl-onic-id-ssamuel`: varian berbeda huruf: ['SSAMUEL', 'SamueL', 'Ssamuel'] (tampilan "Ssamuel")
- `pl-geek-id-aboyy`: varian berbeda huruf: ['A B O Y', 'ABOYY'] (tampilan "Aboyy")
- `pl-evos-rendyyy`: varian berbeda huruf: ['RENDYYY', 'Rendyy'] (tampilan "Rendyyy")
- `pl-navi-aprho`: varian berbeda huruf: ['APHRO', 'APRHO'] (tampilan "Aprho")
- `pl-navi-joshuaa`: varian berbeda huruf: ['Joshua', 'Joshuaa'] (tampilan "Joshuaa")

### P2 · PLAYER_POSSIBLE_SAME (1)
- `pl-btr-ryzaa,pl-evos-ryzaa`: nickname sama, kemungkinan orang yang sama, tidak terbukti; dipisah

### P3 · LANE_GAMES_MISMATCH (4)
- `evos:exp`: total game lane exp = 50, game tim = 45
- `evos:jungle`: total game lane jungle = 40, game tim = 45
- `onic-id:mid`: total game lane mid = 39, game tim = 44
- `onic-id:roam`: total game lane roam = 49, game tim = 44

### P3 · URL_NONCANONICAL (1)
- `vcg_onic`: URL hanya berparameter (https://www.vcgamers.com/news/?p=225080)
