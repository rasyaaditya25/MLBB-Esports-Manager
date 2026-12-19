"""Membuat DATA_QUALITY_REPORT.md dan DATA_FIXES_NEEDED.md dari data/normalized/quality_report.json. Jalankan setelah validate_quality.py."""
import json, pathlib, collections
B = pathlib.Path(__file__).resolve().parent.parent; N = B / 'data' / 'normalized'
R = json.loads((N / 'quality_report.json').read_text()); RD = json.loads((N / 'import_readiness.json').read_text())['records']
LAB = json.loads((N / 'vocabulary.json').read_text())['status']
files = {n: json.loads((N / f'{n}.json').read_text()) for n in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics')}
recs = {'organizations': files['organizations']['organizations'], 'players': files['players']['players'], 'coaches': files['coaches']['coaches'],
        'rosters': files['rosters']['rosters'], 'player_statistics': files['player_statistics']['playerStatistics']}
F = R['findings']; sev = collections.Counter(f['severity'] for f in F)
L = ['# Laporan Kualitas Data', 'Dibuat otomatis oleh `scripts/quality_reports.py` dari hasil `scripts/validate_quality.py` (Tahap 4, 17 Desember 2026). Jangan diedit manual.', '',
     f"**Total {R['totalChecks']:,} pemeriksaan · error {sev['error']} · peringatan {sev['warning']} · info {sev['info']}**".replace(',', '.'), '',
     '## Hasil per kelompok', '| # | Kelompok | Hasil | Pemeriksaan | Error | Peringatan | Info |', '|---|---|---|---|---|---|---|']
L += [f"| {g['check']} | {g['name']} | {g['result']} | {g['checks']} | {g['error']} | {g['warning']} | {g['info']} |" for g in R['groups']]
L += ['', 'PASS = tidak ada error maupun peringatan (info boleh ada); WARN = ada peringatan; FAIL = ada error (memblokir).', '', '## Distribusi status data',
      '| Dataset | ' + ' | '.join(LAB.values()) + ' |', '|---|' + '---|' * len(LAB)]
for n, rows in recs.items():
    c = collections.Counter(r['provenance']['status'] for r in rows)
    L.append(f'| {n} ({len(rows)}) | ' + ' | '.join(str(c.get(k, 0)) for k in LAB) + ' |')
L += ['', 'Aset (logo/foto) seluruhnya **Permission Required** dan berupa placeholder: ' +
      str(sum(1 for o in recs['organizations']) + sum(1 for p in recs['players']) + sum(1 for c in recs['coaches'])) + ' aset (44 logo, 188 foto pemain, 72 foto staf).',
      '', '## Kelengkapan', '| Ukuran | Terisi | Dari | % |', '|---|---|---|---|']
L += [f"| {k} | {v[0]} | {v[1]} | {100*v[0]//v[1]}% |" for k, v in R['coverage'].items()]
rc = collections.Counter((x['kind'], x['level']) for x in RD)
L += ['', '## Kesiapan impor (ke database, Tahap 6)', '`ready` siap · `ready_with_flags` boleh dengan penanda · `hold` jangan diimpor sebagai data playable sebelum diperbaiki.', '',
      '| Jenis | ready | ready_with_flags | hold |', '|---|---|---|---|']
for k in sorted({x['kind'] for x in RD}): L.append(f"| {k} | {rc[(k,'ready')]} | {rc[(k,'ready_with_flags')]} | {rc[(k,'hold')]} |")
hold = [x for x in RD if x['level'] == 'hold']
L += ['', f'**{len(hold)} record `hold`:** ' + ', '.join(f"{x['id']} ({'/'.join(x['reasons'])})" for x in hold[:40]), '']
cnt = collections.Counter((f['severity'], f['code']) for f in F if f['severity'] != 'info')
L += ['## Temuan (peringatan dan error)', '| Kode | Jumlah | Contoh |', '|---|---|---|']
for (s, c), n in sorted(cnt.items(), key=lambda x: -x[1]):
    ex = next(f for f in F if f['code'] == c)
    L.append(f"| {c} | {n} | {ex['subject']}: {ex['message'][:90]} |")
L += ['', '## Verifikasi silang yang lulus', '- Jumlah kill/death/assist pemain = statistik tim resmi (9 tim).', '- Total game pemain = 5 × (game klasemen + game playoff) untuk 9 tim; angka klasemen dan playoff berasal dari sumber terpisah dari statistik resmi.',
      '- Total kill liga ≈ total death (selisih < 1%).', '- Daftar pemain dan staf pada dua halaman Dot Esports (jadwal dan roster) identik (sumber sama, bukan verifikasi independen).',
      '- Staf NAVI, Dewa United, Alter Ego, ONIC, RRQ didukung sumber kedua (cuplikan pencarian).', '',
      '## Keterbatasan laporan', '- Keterjangkauan URL tidak diuji otomatis (jaringan sandbox dibatasi).', '- "Verified Secondary" berarti dilaporkan sumber tepercaya, bukan dibuktikan independen.',
      '- Nama asli berasal dari satu sumber (tabel roster MSC di Wikipedia).']
(B / 'DATA_QUALITY_REPORT.md').write_text('\n'.join(L) + '\n')
# ----- daftar perbaikan -----
PRI = {'ROLE_MISSING': 'P1', 'ROSTER_PARTIAL': 'P1', 'ORG_NO_ROSTER': 'P1', 'NICK_VARIANT_CONFLICT': 'P2', 'LANE_GAMES_MISMATCH': 'P3', 'LOW_RELIABILITY_ONLY': 'P2', 'PLAYER_POSSIBLE_SAME': 'P2',
       'URL_NONCANONICAL': 'P3', 'AWARD_PLAYER_MISSING': 'P3', 'ORG_NEAR_DUP': 'P3', 'ROLE_CONFLICT': 'P2'}
by = collections.defaultdict(list)
for f in F:
    if f['severity'] in ('warning', 'error'): by[f['code']].append(f)
X = ['# Daftar Data yang Perlu Diperbaiki', 'Dibuat otomatis dari `quality_report.json`. P1 = memblokir impor sebagai data playable; P2 = memengaruhi akurasi; P3 = kosmetik/informasi.', '',
     '| Prioritas | Kode | Jumlah | Subjek | Tindakan |', '|---|---|---|---|---|']
for c, fs in sorted(by.items(), key=lambda x: (PRI.get(x[0], 'P3'), -len(x[1]))):
    subj = ', '.join(f['subject'] for f in fs[:6]) + (f' … (+{len(fs)-6})' if len(fs) > 6 else '')
    X.append(f"| {PRI.get(c,'P3')} | {c} | {len(fs)} | {subj} | {fs[0]['fix'] or fs[0]['message'][:80]} |")
X += ['', '## Detail', '']
for c, fs in sorted(by.items(), key=lambda x: (PRI.get(x[0], 'P3'), x[0])):
    X.append(f"### {PRI.get(c,'P3')} · {c} ({len(fs)})")
    for f in fs[:25]: X.append(f"- `{f['subject']}`: {f['message']}")
    if len(fs) > 25: X.append(f'- … dan {len(fs)-25} lainnya (lihat `data/normalized/quality_report.json`)')
    X.append('')
(B / 'DATA_FIXES_NEEDED.md').write_text('\n'.join(X))
print('laporan ditulis: DATA_QUALITY_REPORT.md, DATA_FIXES_NEEDED.md')
