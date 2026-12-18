"""Validasi dataset organisasi/pemain/pelatih/roster/statistik. Jalankan: python3 scripts/validate_players.py"""
import json, pathlib, sys, collections
B = pathlib.Path(__file__).resolve().parent.parent / 'data'
L = lambda n: json.loads((B / n).read_text())
O, P, C, R, S = L('organizations.json'), L('players.json'), L('coaches.json'), L('rosters.json'), L('player_statistics.json')
E = L('competitions/competition_editions.json')
STATUS = set(O['statusValues']); LANES = {'exp', 'jungle', 'mid', 'gold', 'roam', 'flex', None}
errs, n = [], 0
def chk(ok, msg):
    global n; n += 1
    if not ok: errs.append(msg)
def prov(rec, rid):
    chk(rec.get('status') in STATUS, f'{rid}: status tidak sah')
    chk(rec.get('collectedAt'), f'{rid}: tanpa tanggal')
    if rec.get('status') != 'tidak_tersedia':
        chk(rec.get('sources'), f'{rid}: tanpa sumber')
    for s in rec.get('sources') or []:
        chk(s.get('name') and str(s.get('url', '')).startswith('https://') and s.get('status') in STATUS, f'{rid}: sumber tidak lengkap')
    if rec.get('status') == 'resmi':
        chk(all(s['status'] == 'resmi' for s in rec['sources']), f'{rid}: resmi tetapi ada sumber sekunder')
def uniq(rows, name):
    ids = [r['id'] for r in rows]; chk(len(ids) == len(set(ids)), f'id ganda di {name}'); return {r['id']: r for r in rows}
orgs, pls, coas, ros = uniq(O['organizations'], 'organizations'), uniq(P['players'], 'players'), uniq(C['coaches'], 'coaches'), uniq(R['rosters'], 'rosters')
for r in list(orgs.values()) + list(pls.values()) + list(coas.values()) + list(ros.values()):
    prov(r, r['id'])
for o in orgs.values():
    chk(o['identity']['logo']['url'] is None and o['identity']['logo']['status'] == 'perlu_izin_aset', f"{o['id']}: logo harus placeholder")
    for h in o['competitionHistory']: prov(h, o['id'] + ' riwayat')
for p in pls.values():
    chk(p['photo']['url'] is None and p['photo']['status'] == 'perlu_izin_aset', f"{p['id']}: foto harus placeholder")
    chk(p['orgId'] in orgs, f"{p['id']}: org tidak ada")
    chk(p['realName'] is not None or p['realNameStatus'] == 'tidak_tersedia', f"{p['id']}: status nama asli")
    chk(p['primaryRole'] in LANES, f"{p['id']}: role")
    chk(p['orgHistory'], f"{p['id']}: tanpa riwayat")
    for h in p['orgHistory']: chk(h['orgId'] in orgs and h['rosterId'] in ros, f"{p['id']}: riwayat merujuk data hilang")
for c in coas.values():
    chk(c['orgId'] in orgs, f"{c['id']}: org"); chk(c['rosterId'] is None or c['rosterId'] in ros, f"{c['id']}: roster")
for r in ros.values():
    chk(r['orgId'] in orgs, f"{r['id']}: org"); chk(r['members'], f"{r['id']}: kosong")
    seen = set()
    for m in r['members']:
        chk(m['playerId'] in pls, f"{r['id']}: pemain {m['nickname']} tidak ada"); chk(m['lane'] in LANES, f"{r['id']}: lane")
        chk(m['playerId'] not in seen, f"{r['id']}: pemain ganda {m['nickname']}"); seen.add(m['playerId'])
    for s in r['staffIds']: chk(s in coas, f"{r['id']}: staf {s} tidak ada")
    st = [m for m in r['members'] if m['status'] in ('starter',)]
    if r['completeness'] == 'lengkap_menurut_sumber' and r['id'].endswith(('awal', 'msc2026')):
        lanes = sorted(m['lane'] for m in st)
        chk(lanes == ['exp', 'gold', 'jungle', 'mid', 'roam'] or r['id'].endswith('msc2026'), f"{r['id']}: starter bukan 5 lane lengkap {lanes}")
        if r['id'].endswith('msc2026'):
            chk(sorted(m['lane'] for m in r['members'] if m['status'] != 'sub')[:5] == ['exp', 'gold', 'jungle', 'mid', 'roam'], f"{r['id']}: MSC lane")
# nama peserta edisi harus ada sebagai organisasi
names = collections.defaultdict(set)
for o in orgs.values(): names[o['region']].add(o['name'])
reg = {'mpl-id-s18': 'Indonesia', 'mpl-ph-s18': 'Filipina', 'mpl-my-s18': 'Malaysia'}
for e in E['editions']:
    if e['id'] in reg:
        chk(set(e['participants']) == names[reg[e['id']]], f"{e['id']}: peserta edisi != organisasi {set(e['participants']) ^ names[reg[e['id']]]}")
        chk(len(names[reg[e['id']]]) == e['teamCount'], f"{e['id']}: jumlah tim")
# statistik
sts = uniq(S['playerStatistics'], 'stats')
for s in sts.values():
    prov(s, s['id']); chk(s['playerId'] in pls and s['orgId'] in orgs, f"{s['id']}: rujukan")
    k, d, a, g = s['kills'], s['deaths'], s['assists'], s['games']
    if g: chk(d == 0 or abs((k + a) / d - s['avgKda']) <= 0.011, f"{s['id']}: KDA {(k+a)/d:.2f} != {s['avgKda']}")
    else: chk(k == d == a == 0, f"{s['id']}: 0 game tapi ada angka")
    chk(0 <= s['killParticipationPct'] <= 100, f"{s['id']}: KP")
    ph = pls[s['playerId']]
    chk(any(h['rosterId'] == f"ro-{s['orgId']}-statistik" for h in ph['orgHistory']), f"{s['id']}: tidak ada di roster statistik")
sumo = collections.defaultdict(lambda: [0, 0, 0])
for s in sts.values():
    for i, k in enumerate(('kills', 'deaths', 'assists')): sumo[s['orgId']][i] += s[k]
for t in S['teamStatistics']:
    prov(t, t['id']); chk(sumo[t['orgId']] == [t['kills'], t['deaths'], t['assists']], f"{t['id']}: jumlah pemain {sumo[t['orgId']]} != tim {[t['kills'], t['deaths'], t['assists']]}")
for a in S['awards']:
    prov(a, a['id']); chk(a['orgId'] in orgs, f"{a['id']}: org")
    if a['playerId']: chk(a['playerId'] in pls, f"{a['id']}: pemain")
    else: errs.append(f"{a['id']}: pemain {a['playerNickname']} tidak ditemukan di players.json")
# game tim (ID S18): total game pemain EXP+JUNGLE+... = 5 x game tim
tg = {'btr': 67, 'tlid': 53, 'navi': 53, 'ae': 49}
for o, g in tg.items():
    tot = sum(s['games'] for s in sts.values() if s['orgId'] == o)
    chk(tot == 5 * g, f'{o}: total game pemain {tot} != 5x{g}')
# kandidat homonim/duplikat: nickname sama dalam satu region
grp = collections.defaultdict(list)
for p in pls.values(): grp[(orgs[p['orgId']]['region'], ''.join(c for c in p['nickname'].lower() if c.isalnum()))].append(p['id'])
warn = {k: v for k, v in grp.items() if len(v) > 1}
for k, v in warn.items(): print('  PERINGATAN nickname sama:', k, v)
print(f'{n} pemeriksaan, {len(errs)} gagal')
for e in errs: print(' -', e)
sys.exit(1 if errs else 0)
