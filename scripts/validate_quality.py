"""Validasi kualitas data ternormalisasi (Tahap 4). 12 kelompok pemeriksaan sesuai daftar tugas.
Jalankan: python3 scripts/validate_quality.py [--write-reports]   (exit 1 bila ada error)"""
import json, re, sys, pathlib, collections, difflib, datetime, urllib.parse
B = pathlib.Path(__file__).resolve().parent.parent
D = B / 'data'; N = D / 'normalized'
L = lambda p: json.loads((D / p).read_text())
ORG, PLY, COA, ROS, STA, SRC, VOC = (L(f'normalized/{n}.json') for n in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics', 'sources', 'vocabulary'))
ED = {e['id']: e for e in L('competitions/competition_editions.json')['editions']}
RES = L('supplements/id_s18_results.json'); TR = L('supplements/stage4_transfers.json')['transfers']
orgs = {o['id']: o for o in ORG['organizations']}; pls = {p['id']: p for p in PLY['players']}; coas = {c['id']: c for c in COA['coaches']}
ros = {r['id']: r for r in ROS['rosters']}; srcs = {s['id']: s for s in SRC['sources']}
pst = STA['playerStatistics']; tst = {t['orgId']: t for t in STA['teamStatistics']}; awd = STA['awards']
STATUS = set(VOC['status']); LANES = set(VOC['lane']); SLOTS = set(VOC['rosterSlot']); ROLES = set(VOC['staffRole'])
F = []   # temuan
def add(check, sev, code, subject, msg, fix=None): F.append(dict(check=check, severity=sev, code=code, subject=subject, message=msg, fix=fix))
COUNT = collections.Counter()
def chk(check, ok, code, subject, msg, fix=None, sev='error'):
    COUNT[check] += 1
    if not ok: add(check, sev, code, subject, msg, fix)
key = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
ALL = [('organization', o) for o in orgs.values()] + [('player', p) for p in pls.values()] + [('staff', c) for c in coas.values()] + \
      [('roster', r) for r in ros.values()] + [('player_stat', s) for s in pst] + [('award', a) for a in awd]

# ===== 1. validasi sumber =====
C = 1
for s in srcs.values():
    chk(C, s['status'] in STATUS and s['reliability'] in ('high', 'medium', 'low'), 'SRC_FIELDS', s['id'], 'field sumber tidak sah')
    host = urllib.parse.urlparse(s['url']).netloc
    chk(C, (s['status'] == 'verified_official') == (host in ('en.moonton.com', 'id-mpl.com')), 'SRC_OFFICIAL_DOMAIN', s['id'], f'status {s["status"]} tidak sesuai domain {host}')
for kind, r in ALL:
    prov = r.get('provenance'); rid = r['id']
    chk(C, bool(prov and prov['sources']) or kind == 'award', 'REC_NO_SOURCE', rid, 'record tanpa sumber')
    if not prov: continue
    chk(C, prov['status'] in STATUS, 'REC_STATUS', rid, f'status {prov["status"]}')
    chk(C, re.fullmatch(r'\d{4}-\d\d-\d\d', prov['collectedAt'] or ''), 'REC_DATE', rid, 'tanggal pengumpulan tidak sah')
    for s in prov['sources']:
        reg = srcs.get(s['id'])
        chk(C, reg and reg['url'] == s['url'] and reg['status'] == s['status'], 'SRC_MISMATCH', rid, f'sumber {s["id"]} berbeda dari registri')
    chk(C, prov['status'] != 'verified_official' or all(s['status'] == 'verified_official' for s in prov['sources']), 'OFFICIAL_WITHOUT_OFFICIAL_SRC', rid, 'status Verified Official tanpa semua sumber resmi')
    if prov['sources'] and all(srcs[s['id']]['reliability'] == 'low' for s in prov['sources']):
        add(C, 'warning', 'LOW_RELIABILITY_ONLY', rid, 'seluruh sumber berkeandalan rendah: ' + ', '.join(s['id'] for s in prov['sources']), 'cari sumber kedua atau sumber resmi')
for sid, s in srcs.items():
    if s['access'] == 'search_snippet': add(C, 'info', 'SRC_SNIPPET_ONLY', sid, 'hanya dibaca lewat cuplikan pencarian, halaman penuh belum dibaca')

# ===== 2. duplikasi organisasi =====
C = 2
ks = collections.defaultdict(list)
for o in orgs.values(): ks[key(o['name'])].append(o['id'])
for k, v in ks.items(): chk(C, len(v) == 1, 'ORG_DUP_NAME', ','.join(v), 'nama organisasi ternormalisasi sama')
fam = lambda o: o['brandKey']
ol = list(orgs.values())
for i, a in enumerate(ol):
    for b in ol[i + 1:]:
        r = difflib.SequenceMatcher(None, key(a['name']), key(b['name'])).ratio()
        if r >= 0.85 and min(len(key(a['name'])), len(key(b['name']))) >= 6:
            if fam(a) and fam(a) == fam(b): add(C, 'info', 'ORG_SAME_BRAND', f"{a['id']}/{b['id']}", f'merek mirip ({a["name"]} / {b["name"]}); dipisah sebagai organisasi berbeda, hubungan Unverified')
            else: add(C, 'warning', 'ORG_NEAR_DUP', f"{a['id']}/{b['id']}", f'nama sangat mirip ({r:.2f}): {a["name"]} / {b["name"]}', 'konfirmasi apakah organisasi yang sama')
for o in orgs.values():
    for rel in o['relatedOrgs']: chk(C, rel['orgId'] in orgs and rel['status'] == 'unverified', 'ORG_REL', o['id'], 'relasi merek harus merujuk org ada dan berstatus Unverified')
for e in ('mpl-id-s18', 'mpl-ph-s18', 'mpl-my-s18'):
    names = {o['name'] for o in orgs.values() if o['editionId'] == e}
    chk(C, names == set(ED[e]['participants']), 'ORG_EDITION_MISMATCH', e, f'peserta edisi != organisasi: {names ^ set(ED[e]["participants"])}')

# ===== 3. duplikasi pemain =====
C = 3
reg_of = lambda p: orgs[p['currentOrgId']]['region']
ALLOW = {('Indonesia', 'joshua'): 'Joshua (RRQ EXP) dan Joshuaa (NAVI jungler) pemain berbeda: lane berbeda, keduanya main di musim yang sama'}
grp = collections.defaultdict(list)
for p in pls.values():
    for v in p['nickname']['variants'] + [p['nickname']['display']]: grp[(reg_of(p), key(v))].append(p['id'])
seen_pairs = set()
for (reg, k), ids in grp.items():
    ids = sorted(set(ids))
    if len(ids) > 1 and tuple(ids) not in seen_pairs:
        seen_pairs.add(tuple(ids))
        if (reg, k) in ALLOW: add(C, 'info', 'PLAYER_HOMONYM_ALLOWED', ','.join(ids), ALLOW[(reg, k)])
        elif all(pls[i]['possibleSameAs'] for i in ids): add(C, 'warning', 'PLAYER_POSSIBLE_SAME', ','.join(ids), 'nickname sama, kemungkinan orang yang sama, tidak terbukti; dipisah', 'cari sumber yang menyatakan transfer')
        else: add(C, 'warning', 'PLAYER_HOMONYM', ','.join(ids), f'nickname "{k}" ganda di {reg}', 'tambahkan bukti perbedaan atau gabungkan')
byorg = collections.defaultdict(list)
for p in pls.values(): byorg[p['currentOrgId']].append(p)
for o, lst in byorg.items():
    for i, a in enumerate(lst):
        for b in lst[i + 1:]:
            ka, kb = a['nickname']['key'], b['nickname']['key']
            d = sum(x != y for x, y in zip(ka, kb)) + abs(len(ka) - len(kb)) if abs(len(ka) - len(kb)) <= 1 else 9
            if d <= 1 and ka != kb:
                sa = {s['lane'] for s in pst if s['playerId'] == a['id']}; sb = {s['lane'] for s in pst if s['playerId'] == b['id']}
                same_game = any(s['playerId'] == a['id'] and s['games'] > 0 for s in pst) and any(s['playerId'] == b['id'] and s['games'] > 0 for s in pst)
                chk(C, same_game or (sa and sb and sa != sb), 'PLAYER_NEAR_DUP', f'{a["id"]}/{b["id"]}', f'nickname nyaris sama dalam satu organisasi ({ka}/{kb}) tanpa bukti terpisah', 'verifikasi manual')
                if same_game: add(C, 'info', 'PLAYER_NEAR_DISTINCT', f'{a["id"]}/{b["id"]}', f'{ka} dan {kb} berbeda: keduanya punya statistik bermain di tim yang sama')
rn = collections.defaultdict(list)
for p in pls.values():
    if p['realName']['value']: rn[key(re.sub(r'"[^"]*"', '', p['realName']['value']))].append(p['id'])
for k, ids in rn.items(): chk(C, len(ids) == 1, 'PLAYER_DUP_REALNAME', ','.join(ids), 'nama asli sama pada beberapa record')
for p in pls.values():
    for q in p['possibleSameAs']: chk(C, q['playerId'] in pls and q['status'] == 'unverified', 'PLAYER_SAMEAS', p['id'], 'possibleSameAs tidak sah')
cross = collections.defaultdict(list)
for p in pls.values(): cross[p['nickname']['key']].append(p)
for k, lst in cross.items():
    if len(lst) > 1 and len({reg_of(p) for p in lst}) > 1:
        rns = [p['realName']['value'] for p in lst]
        if all(rns) and len(set(rns)) == len(rns): add(C, 'info', 'PLAYER_CROSS_REGION_DISTINCT', ','.join(p['id'] for p in lst), 'nickname sama di region berbeda, nama asli berbeda: orang berbeda')
        else: add(C, 'warning', 'PLAYER_CROSS_REGION', ','.join(p['id'] for p in lst), 'nickname sama di region berbeda; belum bisa dibuktikan berbeda', 'cek nama asli')

# ===== 4. normalisasi nama organisasi =====
C = 4
dn = collections.Counter(o['displayName'] for o in orgs.values()); sl = collections.Counter(o['slug'] for o in orgs.values())
for o in orgs.values():
    chk(C, o['name'] == re.sub(r'\s+', ' ', o['name']).strip(), 'ORG_NAME_WS', o['id'], 'spasi nama tidak ternormalisasi')
    chk(C, dn[o['displayName']] == 1 and sl[o['slug']] == 1, 'ORG_DISPLAY_UNIQUE', o['id'], 'displayName/slug tidak unik')
    chk(C, re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', o['slug']) is not None, 'ORG_SLUG', o['id'], 'slug tidak sah')
    chk(C, o['regionCode'] in ('ID', 'PH', 'MY', 'MENA', 'KH', 'SG'), 'ORG_REGION', o['id'], 'kode region')
    if o['name'] != o['displayName']: add(C, 'info', 'ORG_DISPLAY_DIFFERS', o['id'], f'nama sumber "{o["name"]}" -> tampilan "{o["displayName"]}" (merek lintas region diberi kode region)')
    if o['shortName'] is None: add(C, 'info', 'ORG_NO_SHORTNAME', o['id'], 'singkatan tidak tersedia')

# ===== 5. normalisasi nickname =====
C = 5
for p in pls.values():
    n = p['nickname']
    chk(C, n['display'] == re.sub(r'\s+', ' ', n['display']).strip() and n['key'] == key(n['display']), 'NICK_FORMAT', p['id'], 'nickname tidak ternormalisasi')
    chk(C, n['display'] in n['variants'] or n['caseDerived'], 'NICK_DISPLAY_NOT_VARIANT', p['id'], 'tampilan bukan salah satu varian sumber')
    if n['confidence'] == 'medium': add(C, 'warning', 'NICK_VARIANT_CONFLICT', p['id'], f'varian berbeda huruf: {n["variants"]} (tampilan "{n["display"]}")', 'konfirmasi ejaan IGN dari sumber resmi')
    if n['caseDerived']: add(C, 'info', 'NICK_CASE_DERIVED', p['id'], f'kapitalisasi diturunkan dari ejaan resmi {n["officialSpelling"]}')
for o, lst in byorg.items():
    c = collections.Counter(p['nickname']['key'] for p in lst)
    for k, v in c.items(): chk(C, v == 1, 'NICK_DUP_IN_ORG', f'{o}:{k}', 'nickname ganda dalam organisasi')

# ===== 6. posisi =====
C = 6
for p in pls.values():
    rv = p['primaryRole']['value']
    chk(C, rv in LANES or rv is None, 'ROLE_INVALID', p['id'], f'role {rv}')
    if rv is None: add(C, 'warning', 'ROLE_MISSING', p['id'], 'posisi tidak tersedia', 'cari posisi dari sumber roster')
lane_by = collections.defaultdict(set)
for r in ros.values():
    for m in r['members']:
        chk(C, m['lane'] in LANES or m['lane'] is None, 'LANE_INVALID', r['id'], f'lane {m["lane"]}'); chk(C, m['slot'] in SLOTS, 'SLOT_INVALID', r['id'], f'slot {m["slot"]}')
        if m['lane']: lane_by[m['playerId']].add((m['lane'], r['id']))
for pid, ls in lane_by.items():
    specific = {l for l, _ in ls if l != 'flex'}
    if len(specific) > 1: add(C, 'warning', 'ROLE_CONFLICT', pid, f'lane berbeda antar snapshot: {sorted(specific)}', 'cek apakah pemain pindah role')
    if 'flex' in {l for l, _ in ls} and specific: add(C, 'info', 'ROLE_FLEX_VS_SPECIFIC', pid, f'flex di satu sumber, {sorted(specific)} di sumber lain')
for r in ros.values():
    if r['id'].endswith('-awal') and r['completeness'] == 'lengkap_menurut_sumber':
        st = sorted(m['lane'] for m in r['members'] if m['slot'] == 'starter')
        chk(C, st == ['exp', 'gold', 'jungle', 'mid', 'roam'], 'STARTER_LANES', r['id'], f'starter bukan 5 lane unik: {st}')
# jumlah game per lane harus sama dengan game tim
TEAMGAMES = {}
for s in RES['regularStandings']: TEAMGAMES[s['orgId']] = s['gameW'] + s['gameL']
for q in RES['playoffSeries']:
    for o in (q['winner'], q['loser']): TEAMGAMES[o] += q['winnerGames'] + q['loserGames'] - (0)
bylane = collections.defaultdict(int)
for s in pst: bylane[(s['orgId'], s['lane'])] += s['games']
for o, g in TEAMGAMES.items():
    for lane in ('exp', 'jungle', 'mid', 'gold', 'roam'):
        got = bylane[(o, lane)]
        if got != g: add(C, 'warning', 'LANE_GAMES_MISMATCH', f'{o}:{lane}', f'total game lane {lane} = {got}, game tim = {g}', 'label lane pada statistik resmi bersifat tetap; pemain mungkin bermain di lane lain')

# ===== 7. roster per musim =====
C = 7
mem_by = collections.defaultdict(list)
for r in ros.values():
    chk(C, r['orgId'] in orgs and r['members'], 'ROSTER_REF', r['id'], 'org/anggota')
    ids = [m['playerId'] for m in r['members']]
    chk(C, len(ids) == len(set(ids)), 'ROSTER_DUP_MEMBER', r['id'], 'pemain ganda dalam roster')
    chk(C, 5 <= len(ids) <= 9 or r['completeness'] == 'sebagian', 'ROSTER_SIZE', r['id'], f'{len(ids)} anggota')
    for m in r['members']:
        chk(C, m['playerId'] in pls, 'ROSTER_PLAYER', r['id'], f'pemain {m["playerId"]} tidak ada')
        mem_by[(r['editionId'], r['snapshotType'], m['playerId'])].append(r['orgId'])
    for sid in r['staffIds']: chk(C, sid in coas and coas[sid]['orgId'] == r['orgId'], 'ROSTER_STAFF', r['id'], f'staf {sid}')
    if r['editionId'] in ED and r['snapshotDate'] and ED[r['editionId']].get('dates'):
        reg = ED[r['editionId']]['dates']['regular']; po = ED[r['editionId']]['dates'].get('playoffs') or [None, reg[1]]
        lo = (datetime.date.fromisoformat(reg[0]) - datetime.timedelta(days=30)).isoformat()
        chk(C, lo <= r['snapshotDate'] <= (po[1] or reg[1]), 'ROSTER_DATE', r['id'], f'snapshot {r["snapshotDate"]} di luar jendela edisi')
        if r['snapshotType'] == 'early_season' and r['snapshotDate'] > reg[0]: add(C, 'info', 'ROSTER_AFTER_START', r['id'], f'snapshot {r["snapshotDate"]} setelah musim dimulai ({reg[0]}); bukan roster pra-musim murni')
    if r['editionId'] in ED and r['snapshotType'] != 'tournament_roster' and 'participants' in ED[r['editionId']]:
        chk(C, orgs[r['orgId']]['name'] in ED[r['editionId']]['participants'], 'ROSTER_NOT_PARTICIPANT', r['id'], 'organisasi bukan peserta edisi')
for (e, t, pid), lst in mem_by.items(): chk(C, len(set(lst)) == 1, 'ROSTER_PLAYER_TWO_ORGS', pid, f'pemain di dua organisasi pada snapshot {t} {e}: {lst}')
for e in ('mpl-id-s18', 'mpl-ph-s18', 'mpl-my-s18'):
    have = {r['orgId'] for r in ros.values() if r['editionId'] == e and r['snapshotType'] == 'early_season'}
    chk(C, {orgs[o]['name'] for o in have} == set(ED[e]['participants']), 'EDITION_NO_ROSTER', e, 'ada peserta tanpa roster awal')
for o in orgs:
    if not any(r['orgId'] == o for r in ros.values()): add(C, 'warning', 'ORG_NO_ROSTER', o, 'organisasi tanpa roster sama sekali (tidak bisa dimainkan)', 'kumpulkan roster atau jangan impor sebagai tim playable')
for r in ros.values():
    if r['snapshotType'] == 'official_stats_cumulative':
        aw = ros.get(r['id'].replace('-statistik', '-awal'))
        if aw:
            only = {m['nickname'] for m in r['members']} - {m['nickname'] for m in aw['members']}
            gone = {m['playerId'] for m in aw['members']} - {m['playerId'] for m in r['members']}
            if gone: add(C, 'info', 'ROSTER_DROPPED_IN_STATS', r['orgId'], f'ada di roster awal, tidak di statistik: {sorted(pls[g]["nickname"]["display"] for g in gone)}')
            if {m['playerId'] for m in r['members']} - {m['playerId'] for m in aw['members']}: add(C, 'info', 'ROSTER_ADDED_MID_SEASON', r['orgId'], 'pemain tambahan di statistik resmi: ' + ', '.join(sorted(pls[x]['nickname']['display'] for x in {m['playerId'] for m in r['members']} - {m['playerId'] for m in aw['members']})))
for r in ros.values():
    if r['completeness'] == 'sebagian': add(C, 'warning', 'ROSTER_PARTIAL', r['id'], 'roster hanya sebagian', 'lengkapi dari sumber')
    if r['completeness'] == 'lengkap_dengan_alternatif': add(C, 'info', 'ROSTER_ALTERNATIVES', r['id'], 'pemain starter ambigu (rotasi/loan tercantum)')

# ===== 8. statistik =====
C = 8
sumo = collections.defaultdict(lambda: [0, 0, 0, 0])
for s in pst:
    chk(C, s['playerId'] in pls and s['orgId'] in orgs, 'STAT_REF', s['id'], 'rujukan')
    g, k, d, a = s['games'], s['kills'], s['deaths'], s['assists']
    chk(C, min(g, k, d, a) >= 0, 'STAT_NEG', s['id'], 'nilai negatif')
    if g: chk(C, d == 0 or abs((k + a) / d - s['avgKda']) <= 0.011, 'STAT_KDA', s['id'], f'KDA hitung {(k+a)/d:.2f} != {s["avgKda"]}')
    else: chk(C, k == d == a == 0, 'STAT_ZERO_GAMES', s['id'], '0 game tetapi ada angka')
    chk(C, 0 <= s['killParticipationPct'] <= 100, 'STAT_KP', s['id'], 'KP di luar 0-100')
    if g: chk(C, abs(s['derived']['avgKills'] - k / g) < 0.006, 'STAT_DERIVED', s['id'], 'avgKills turunan salah')
    for i, x in enumerate((g, k, d, a)): sumo[s['orgId']][i] += x
    if s['games'] == 0: add(C, 'info', 'STAT_NO_GAMES', s['id'], 'terdaftar tetapi tidak bermain')
tk = td = 0
for o, t in tst.items():
    chk(C, sumo[o][1:] == [t['kills'], t['deaths'], t['assists']], 'STAT_TEAM_SUM', o, f'jumlah pemain {sumo[o][1:]} != tim {[t["kills"], t["deaths"], t["assists"]]}')
    chk(C, sumo[o][0] % 5 == 0, 'STAT_GAMES_DIV5', o, 'total game pemain bukan kelipatan 5')
    chk(C, sumo[o][0] == 5 * TEAMGAMES[o], 'STAT_VS_STANDINGS', o, f'total game {sumo[o][0]} != 5 x ({TEAMGAMES[o]} game klasemen+playoff)', 'cek transkripsi atau klasemen')
    tk += t['kills']; td += t['deaths']
chk(C, abs(tk - td) / tk < 0.01, 'STAT_LEAGUE_KD', 'ID S18', f'total kill {tk} vs death {td} selisih >1%')
for a in awd:
    if a['playerId']: chk(C, a['playerId'] in pls, 'AWARD_PLAYER', a['id'], 'pemain penghargaan tidak ada')
    else: add(C, 'warning', 'AWARD_PLAYER_MISSING', a['id'], f'{a["playerNickname"]} belum ada di players.json', 'tambah pemain atau biarkan teks')
for p in pls.values():
    if p['currentOrgId'] in tst and not any(s['playerId'] == p['id'] for s in pst) and any(h['season'] == 'S18' for h in p['orgHistory']):
        add(C, 'info', 'PLAYER_NO_STATS', p['id'], 'pemain ID S18 tanpa baris statistik (tidak dicantumkan di statistik resmi)')

# ===== 9. URL sumber =====
C = 9
byurl = collections.defaultdict(list)
for s in srcs.values():
    u = urllib.parse.urlparse(s['url'])
    chk(C, u.scheme == 'https' and u.netloc and ' ' not in s['url'] and not u.fragment, 'URL_SYNTAX', s['id'], f'URL tidak sah {s["url"]}')
    chk(C, u.netloc == u.netloc.lower(), 'URL_HOST_CASE', s['id'], 'host huruf besar')
    if u.query and not u.path.strip('/').count('/'): add(C, 'warning', 'URL_NONCANONICAL', s['id'], f'URL hanya berparameter ({s["url"]})', 'ganti dengan URL kanonik')
    if '/amp/' in u.path: add(C, 'info', 'URL_AMP', s['id'], 'halaman AMP; URL kanonik mungkin berbeda')
    byurl[s['url'].rstrip('/').lower()].append(s['id'])
for u, ids in byurl.items(): chk(C, len(ids) == 1, 'URL_DUP', ','.join(ids), 'URL sama dengan id sumber berbeda')
add(C, 'info', 'URL_NOT_PROBED', 'semua', 'keterjangkauan URL tidak diuji dari sandbox (akses jaringan dibatasi); yang terbukti: ' + str(sum(s['access'] == 'fetched_full' for s in srcs.values())) + ' URL dibaca penuh, ' + str(sum(s['access'] == 'search_snippet' for s in srcs.values())) + ' hanya muncul di hasil pencarian')

# ===== 10. kelengkapan metadata =====
C = 10
REQ = {'organization': ['id', 'name', 'displayName', 'slug', 'region', 'league', 'provenance'], 'player': ['id', 'nickname', 'primaryRole', 'currentOrgId', 'orgHistory', 'provenance'],
       'staff': ['id', 'name', 'role', 'orgId', 'season', 'provenance'], 'roster': ['id', 'orgId', 'editionId', 'season', 'snapshotType', 'members', 'completeness', 'provenance'],
       'player_stat': ['id', 'playerId', 'games', 'kills', 'deaths', 'assists', 'provenance'], 'award': ['id', 'award', 'season', 'provenance']}
for kind, r in ALL:
    for f in REQ[kind]: chk(C, f in r and r[f] is not None or f == 'primaryRole', 'META_MISSING', r['id'], f'field {f} kosong')
    if kind == 'staff': chk(C, r['role'] in ROLES, 'STAFF_ROLE', r['id'], f'role {r["role"]}')
cov = {}
def cover(name, items, fn): cov[name] = (sum(1 for x in items if fn(x)), len(items))
cover('pemain: nama asli', list(pls.values()), lambda p: p['realName']['value']); cover('pemain: posisi', list(pls.values()), lambda p: p['primaryRole']['value'])
cover('pemain: ≥2 sumber', list(pls.values()), lambda p: len(p['provenance']['sources']) >= 2); cover('organisasi: negara', list(orgs.values()), lambda o: o['country']['value'])
cover('organisasi: riwayat kompetisi', list(orgs.values()), lambda o: o['competitionHistory']); cover('organisasi: punya roster', list(orgs.values()), lambda o: any(r['orgId'] == o['id'] for r in ros.values()))
cover('organisasi: punya staf', list(orgs.values()), lambda o: any(c['orgId'] == o['id'] for c in coas.values()))
cover('pemain: statistik', list(pls.values()), lambda p: any(s['playerId'] == p['id'] for s in pst))

# ===== 11. izin foto/logo =====
C = 11
IMG = re.compile(r'\.(png|jpe?g|webp|gif|svg)(\?|$)|imagekit|cloudinary|/uploads?/', re.I)
for kind, r in ALL:
    for an, a in (r.get('assets') or {}).items():
        chk(C, a['url'] is None and a['status'] == 'permission_required' and a['placeholder'], 'ASSET_PERMISSION', r['id'], f'aset {an} harus placeholder + Permission Required')
for fn in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics'):
    txt = (N / f'{fn}.json').read_text()
    for u in re.findall(r'https?://[^\s"]+', txt):
        chk(C, not IMG.search(u), 'ASSET_URL_IN_DATA', fn, f'URL gambar dalam data: {u}')
COUNT[C] += 0
for kind, r in ALL:
    if kind in ('organization', 'player', 'staff'): COUNT[C] += 0
# ===== 12. fakta vs simulasi =====
C = 12
FORBID = {'rating', 'overall', 'overallrating', 'potential', 'morale', 'chemistry', 'fatigue', 'form', 'salary', 'marketvalue', 'contractend', 'personality', 'laneskill', 'heroproficiency', 'wage', 'ovr'}
def walk(x, path, fn):
    if isinstance(x, dict):
        for k, v in x.items(): fn(k, path); walk(v, path + [k], fn)
    elif isinstance(x, list):
        for v in x: walk(v, path, fn)
for name in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics'):
    data = json.loads((N / f'{name}.json').read_text())
    def f(k, path, name=name): chk(C, key(k) not in FORBID, 'SIM_KEY_IN_FACT', name, f'atribut simulasi "{k}" di berkas faktual ({"/".join(path)})')
    walk(data, [], f)
for kind, r in ALL: chk(C, r.get('dataClass') == 'fact', 'DATACLASS', r['id'], 'dataClass harus fact')
for s in pst: chk(C, s['derived']['dataClass'] == 'derived', 'DATACLASS_DERIVED', s['id'], 'turunan harus berlabel derived')
sim = json.loads((N / 'simulation_schema.json').read_text())
chk(C, sim['attributes'] and all(a['dataClass'] == 'simulation' for a in sim['attributes']), 'SIM_SCHEMA', 'simulation_schema', 'skema simulasi tidak sah')
chk(C, {key(a['name']) for a in sim['attributes']} <= FORBID, 'SIM_SCHEMA_KEYS', 'simulation_schema', 'atribut simulasi belum terdaftar di daftar larangan')

# ===== kesiapan impor =====
READY = {}
def mark(rid, kind, level, reason): 
    cur = READY.setdefault(rid, dict(id=rid, kind=kind, level='ready', reasons=[]))
    order = {'ready': 0, 'ready_with_flags': 1, 'hold': 2}
    if order[level] > order[cur['level']]: cur['level'] = level
    cur['reasons'].append(reason)
for kind, r in ALL: READY.setdefault(r['id'], dict(id=r['id'], kind=kind, level='ready', reasons=[]))
KIND = {r['id']: k for k, r in ALL}
for f in F:
    for sid in re.split(r'[,/]', f['subject']):
        sid = sid.split(':')[0]
        if sid not in READY: continue
        lvl = {'LOW_RELIABILITY_ONLY': 'ready_with_flags', 'NICK_VARIANT_CONFLICT': 'ready_with_flags', 'ROLE_CONFLICT': 'ready_with_flags', 'PLAYER_POSSIBLE_SAME': 'ready_with_flags',
               'ROLE_MISSING': 'hold', 'ROSTER_PARTIAL': 'hold', 'ROSTER_ALTERNATIVES': 'ready_with_flags', 'ORG_NO_ROSTER': 'hold', 'AWARD_PLAYER_MISSING': 'ready_with_flags', 'ROSTER_AFTER_START': 'ready_with_flags'}.get(f['code'])
        if lvl: mark(sid, KIND[sid], lvl, f['code'])
for r in ros.values():
    if r['completeness'] == 'sebagian':
        for m in r['members']: mark(m['playerId'], 'player', 'hold', 'ROSTER_PARTIAL')
    if r['completeness'] == 'lengkap_dengan_alternatif':
        for m in r['members']: mark(m['playerId'], 'player', 'ready_with_flags', 'ROSTER_ALTERNATIVES')
for p in pls.values():
    if len(p['orgHistory']) and all(orgs[h['orgId']]['regionCode'] in ('MENA', 'KH', 'SG') for h in p['orgHistory']): mark(p['id'], 'player', 'ready_with_flags', 'ROSTER_MSC_ONLY')
for o in orgs.values():
    if READY[o['id']]['level'] != 'hold' and not any(r['orgId'] == o['id'] for r in ros.values()): mark(o['id'], 'organization', 'hold', 'ORG_NO_ROSTER')
for p in pls.values():
    if p['possibleSameAs']: mark(p['id'], 'player', 'ready_with_flags', 'IDENTITY_UNVERIFIED')
for r in ros.values():
    if r['snapshotType'] == 'early_season' and r['editionId'] == 'mpl-id-s18': mark(r['id'], 'roster', 'ready_with_flags', 'SNAPSHOT_SUPERSEDED_BY_STATS')
READY = sorted(READY.values(), key=lambda x: (x['kind'], x['id']))
for x in READY: x['reasons'] = sorted(set(x['reasons']))
(N / 'import_readiness.json').write_text(json.dumps(dict(schemaVersion=1, rules={'ready': 'siap diimpor', 'ready_with_flags': 'boleh diimpor dengan penanda (kualitas sumber/ambiguitas)', 'hold': 'jangan diimpor sebagai data playable sebelum diperbaiki'}, records=READY), ensure_ascii=False, indent=1))

# ===== ringkasan =====
NAMES = {1: 'Validasi sumber', 2: 'Duplikasi organisasi', 3: 'Duplikasi pemain', 4: 'Normalisasi nama organisasi', 5: 'Normalisasi nickname', 6: 'Validasi posisi',
         7: 'Validasi roster per musim', 8: 'Validasi statistik', 9: 'Pemeriksaan URL sumber', 10: 'Kelengkapan metadata', 11: 'Izin foto dan logo', 12: 'Fakta vs atribut simulasi'}
groups = []
for c in range(1, 13):
    fs = [f for f in F if f['check'] == c]; sev = collections.Counter(f['severity'] for f in fs)
    groups.append(dict(check=c, name=NAMES[c], checks=COUNT[c], error=sev['error'], warning=sev['warning'], info=sev['info'], result='FAIL' if sev['error'] else ('WARN' if sev['warning'] else 'PASS')))
rd = collections.Counter((x['kind'], x['level']) for x in READY)
report = dict(generatedFor='data/normalized', totalChecks=sum(COUNT.values()), groups=groups, coverage={k: list(v) for k, v in cov.items()}, findings=F,
              readiness={f'{k}:{l}': n for (k, l), n in sorted(rd.items())})
(N / 'quality_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1))
errs = [f for f in F if f['severity'] == 'error']
print(f"{report['totalChecks']} pemeriksaan | error {len(errs)} | warning {sum(f['severity']=='warning' for f in F)} | info {sum(f['severity']=='info' for f in F)}")
for g in groups: print(f"  {g['check']:>2}. {g['name']:<32} {g['result']:<4} cek={g['checks']:<5} E{g['error']} W{g['warning']} I{g['info']}")
for e in errs[:25]: print(' ERROR', e['code'], e['subject'], '-', e['message'])
if '--write-reports' in sys.argv:
    import subprocess; subprocess.run([sys.executable, str(B / 'scripts' / 'quality_reports.py')], check=True)
sys.exit(1 if errs else 0)
