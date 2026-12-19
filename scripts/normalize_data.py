"""Normalisasi data mentah (data/*.json + data/supplements/*.json) -> data/normalized/*.json.
Deterministik dan idempoten. Data mentah tidak diubah. Jalankan: python3 scripts/normalize_data.py"""
import json, re, unicodedata, pathlib, collections, urllib.parse
B = pathlib.Path(__file__).resolve().parent.parent / 'data'
N = B / 'normalized'; N.mkdir(exist_ok=True)
J = lambda p: json.loads((B / p).read_text())
RAW = {k: J(f'{k}.json') for k in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics')}
ED = J('competitions/competition_editions.json')['editions']
SUP_STAFF, SUP_TR = J('supplements/stage4_staff.json'), J('supplements/stage4_transfers.json')
COLLECTED = '2026-12-17'

# ---------- kosakata ----------
STATUS = {'resmi': 'verified_official', 'sekunder': 'verified_secondary', 'belum_terverifikasi': 'unverified',
          'tidak_tersedia': 'unavailable', 'perlu_izin_aset': 'permission_required'}
LABEL = {'verified_official': 'Verified Official', 'verified_secondary': 'Verified Secondary', 'unverified': 'Unverified',
         'unavailable': 'Unavailable', 'permission_required': 'Permission Required'}
SLOT = {'starter': 'starter', 'sub': 'substitute', 'rotation': 'rotation', 'loan': 'loan', 'played': 'starter',
        'listed_no_games': 'unknown', 'unknown': 'unknown', '?': 'unknown'}
VOCAB = {'status': LABEL, 'lane': ['exp', 'jungle', 'mid', 'gold', 'roam', 'flex'], 'rosterSlot': ['starter', 'substitute', 'rotation', 'loan', 'unknown'],
         'staffRole': ['head_coach', 'assistant_coach', 'analyst', 'manager', 'coaching_team', 'staf_lain'],
         'dataClass': {'fact': 'Dilaporkan sumber', 'derived': 'Dihitung dari fakta (bisa dihitung ulang)', 'simulation': 'Atribut game; bukan fakta; tidak boleh ada di berkas faktual'}}
OFFICIAL_DOMAINS = {'en.moonton.com', 'id-mpl.com'}
RELIABILITY = {'en.moonton.com': 'high', 'id-mpl.com': 'high', 'dotesports.com': 'medium', 'en.wikipedia.org': 'medium',
               'liquipedia.net': 'medium', 'esports.gg': 'medium', 'duniagames.co.id': 'medium', 'www.medcom.id': 'medium',
               'www.vcgamers.com': 'low', 'www.joytify.com': 'low', 'www.esportsverse.live': 'low', 'bo3.gg': 'medium',
               'baike.baidu.com': 'low', 'mlbbhub.com': 'low'}
def st(x): return STATUS.get(x, x)
def key(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKC', s).lower())
def clean(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s)).strip()
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# ---------- registri sumber ----------
SRCREG = {}
ACCESS_FULL = {'dot_id', 'dot_ph', 'mplid_stat', 'joytify', 'wk_msc', 'mt363', 'dot_id_rost', 'dot_ph_rost'}
def reg_source(s, access=None, page_date=None):
    sid, url = s['id'], s['url']; host = urllib.parse.urlparse(url).netloc
    st_new = 'verified_official' if host in OFFICIAL_DOMAINS and st(s['status']) == 'verified_official' else \
             ('verified_secondary' if st(s['status']) in ('verified_official', 'verified_secondary') else st(s['status']))
    SRCREG[sid] = dict(id=sid, name=s['name'], url=url, host=host, status=st_new,
                       kind='official' if host in OFFICIAL_DOMAINS else 'secondary', reliability=RELIABILITY.get(host, 'low'),
                       access=access or ('fetched_full' if sid in ACCESS_FULL else 'search_snippet'), pageDate=page_date, collectedAt=COLLECTED)
for sid, s in SUP_STAFF['sources'].items():
    reg_source(dict(id=sid, name=s['name'], url=s['url'], status=s['status']), s['access'], s.get('pageDate'))
def srcs(lst):
    out = []
    for s in lst:
        if s['id'] not in SRCREG: reg_source(s)
        r = SRCREG[s['id']]; out.append(dict(id=r['id'], name=r['name'], url=r['url'], status=r['status']))
    return out
def rec_status(raw_status, sources):
    """Status record = status data mentah, diturunkan bila sumber tidak mendukung."""
    s = st(raw_status)
    if s == 'verified_official' and not all(x['status'] == 'verified_official' for x in sources): s = 'verified_secondary'
    return s

# ---------- peta ID: pecah Ryzaa (tidak terverifikasi), gabung Koyl/Koyly (pernyataan eksplisit) ----------
REMAP = {'pl-pro-kh-koyly': 'pl-rora-ph-koyl'}
SPLIT = {'pl-id-ryzaa': {'btr': 'pl-btr-ryzaa', 'evos': 'pl-evos-ryzaa'}}
def pmap(pid, org=None):
    if pid in SPLIT: return SPLIT[pid][org]
    return REMAP.get(pid, pid)

# ---------- organisasi ----------
BRANDS = {'onic': ('ONIC', ['onic-id', 'onic-ph']), 'team-liquid': ('Team Liquid', ['tlid', 'tlph']), 'team-falcons': ('Team Falcons', ['flcn-ph', 'flcn-mena']),
          'rrq': ('RRQ', ['rrq', 'rrq-tora']), 'bigetron': ('Bigetron', ['btr', 'btrm']), 'team-flash': ('Team Flash', ['flash-my', 'flash-kh'])}
RC = {'Indonesia': 'ID', 'Filipina': 'PH', 'Malaysia': 'MY', 'MENA': 'MENA', 'Kamboja': 'KH', 'Singapura': 'SG'}
ORG_BRAND = {o: b for b, (_, ids) in BRANDS.items() for o in ids}
EDITION_OF = {e['id']: e for e in ED}
orgs = []
for o in RAW['organizations']['organizations']:
    sources = srcs(o['sources']); fam = ORG_BRAND.get(o['id'])
    name = clean(o['name'])
    disp = f"{BRANDS[fam][0]} {RC[o['region']]}" if fam in ('onic', 'team-liquid', 'team-falcons', 'team-flash') else name
    rel = [dict(orgId=x, basis='name_similarity', status='unverified') for x in (BRANDS[fam][1] if fam else []) if x != o['id']]
    orgs.append(dict(id=o['id'], dataClass='fact', name=name, displayName=disp, slug=slug(disp), shortName=o['shortName'], brandKey=fam,
        region=o['region'], regionCode=RC[o['region']], league=o['league'], editionId=o.get('editionId'),
        country=dict(value=None, status='unavailable'), founded=dict(value=None, status='unavailable'),
        assets=dict(logo=dict(url=None, placeholder='default-org', status='permission_required')),
        relatedOrgs=rel,
        competitionHistory=[dict(competition=h['competition'], season=h['season'], result=h['result'], sources=srcs(h['sources']),
                                 status=rec_status(h['status'], srcs(h['sources'])), collectedAt=h['collectedAt']) for h in o['competitionHistory']],
        provenance=dict(sources=sources, collectedAt=o['collectedAt'], status=rec_status(o['status'], sources)), notes=list(o['notes'])))
ORGS = {o['id']: o for o in orgs}

# ---------- pemain ----------
def lev(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (ca != cb)))
        p = c
    return p[-1]
official_spell = {}   # playerId -> ejaan dari statistik resmi
for r in RAW['rosters']['rosters']:
    if r['id'].endswith('-statistik'):
        for m in r['members']: official_spell[m['playerId']] = m['nickname']
def display_nick(variants, official):
    vs = [clean(v) for v in variants]; keys = {key(v) for v in vs}
    conflict = len(keys) > 1
    if official:
        same = [v for v in vs if key(v) == key(official) and v != official and not v.isupper() and ' ' not in v]
        if same: return same[0], conflict, False
        if official.isupper() and len(official) > 4 and ' ' not in official: return official.title(), conflict, True
        return clean(official), conflict, False
    plain = [v for v in vs if re.fullmatch(r'(?:[A-Za-z]\s)+[A-Za-z]', v) is None]
    return (plain or vs)[0], conflict, False
players, hist_by_pid = {}, {}
def new_player(raw, pid, hist, org_id, rn=True):
    ingame = [m.group(1) for n in raw['notes'] for m in [re.match(r'Alias (\S+) dari', n)] if m]
    variants = [raw['nickname']] + [a for a in raw['aliases'] if a not in ingame]
    off = official_spell.get(raw['id'])
    disp, conflict, derived = display_nick(variants, off)
    sources = srcs(raw['sources'])
    rn_val = raw['realName'] if rn else None
    return dict(id=pid, dataClass='fact',
        nickname=dict(display=disp, key=key(disp), variants=sorted({clean(v) for v in variants}), inGameAliases=ingame, officialSpelling=off, caseDerived=derived,
                      confidence='medium' if conflict else 'high'),
        realName=dict(value=rn_val, status=('verified_secondary' if rn_val else 'unavailable'), note=raw.get('realNameCatatan') if rn_val else None),
        primaryRole=dict(value=raw['primaryRole'], status='verified_secondary' if raw['primaryRole'] else 'unavailable'),
        currentOrgId=org_id, orgHistory=hist, previousOrgs=[], possibleSameAs=[],
        assets=dict(photo=dict(url=None, placeholder='default-player', status='permission_required')),
        provenance=dict(sources=sources, collectedAt=raw['collectedAt'], status=rec_status(raw['status'], sources)), notes=list(raw['notes']))
for raw in RAW['players']['players']:
    if raw['id'] in SPLIT:
        for org, newid in SPLIT[raw['id']].items():
            h = [x for x in raw['orgHistory'] if x['orgId'] == org]
            rn = (org == 'btr')
            p = new_player(raw, newid, h, org, rn)
            p['notes'] = [n for n in p['notes'] if 'Satu orang dengan' not in n]
            other = [v for k, v in SPLIT[raw['id']].items() if k != org][0]
            p['possibleSameAs'].append(dict(playerId=other, basis='name_similarity', status='unverified', note='Nickname sama, region sama; tidak ada pernyataan sumber. Tidak digabung.'))
            p['provenance']['status'] = 'verified_secondary'   # klaim roster bersumber; yang tidak terverifikasi hanya tautan identitas
            if org == 'btr':
                p['provenance']['sources'] = [s for s in p['provenance']['sources'] if s['id'] == 'wk_msc'] or p['provenance']['sources']
            players[newid] = p
    elif raw['id'] in REMAP: continue
    else: players[raw['id']] = new_player(raw, raw['id'], list(raw['orgHistory']), raw['orgId'])
for old, new in REMAP.items():           # gabung Koyly -> Koyl
    r_old = next(p for p in RAW['players']['players'] if p['id'] == old); p = players[new]
    p['orgHistory'] = list(r_old['orgHistory']) + p['orgHistory']
    for v in [r_old['nickname']] + r_old['aliases']:
        if clean(v) not in p['nickname']['variants']: p['nickname']['variants'].append(clean(v))
    p['nickname']['variants'].sort(); p['realName'] = dict(value=r_old['realName'], status='verified_secondary', note=r_old.get('realNameCatatan'))
    p['provenance']['sources'] += [s for s in srcs(r_old['sources']) if s['id'] not in {x['id'] for x in p['provenance']['sources']}]
    p['notes'].append('Digabung dari catatan "Koyly" (PRO Esports, MSC 2026) berdasarkan pernyataan eksplisit Dot Esports.')
for p in players.values(): p['orgHistory'].sort(key=lambda h: 0 if str(h['season']).startswith('MSC') else 1)
# pernyataan transfer
for t in SUP_TR['transfers']:
    cands = [p for p in players.values() if key(t['player']) in {key(v) for v in p['nickname']['variants']} and p['currentOrgId'] == t['toOrg']]
    if t['basis'] == 'nickname_only' and t['player'] == 'Ryzaa': continue
    for p in cands:
        p['previousOrgs'].append(dict(orgId=t['fromOrg'], basis=t['basis'], status=st(t['status']), statement=t['text'], sources=[dict(id=i, url=SRCREG[i]['url']) if i in SRCREG else dict(id=i) for i in t['sources']]))
for t in SUP_TR['transfers']:
    for i in t['sources']:
        if i not in SRCREG: pass

# ---------- roster ----------
SNAP = {'awal': 'early_season', 'statistik': 'official_stats_cumulative', 'msc2026': 'tournament_roster'}
ASOF = {'ro-id-awal': '2026-08-20', 'ro-ph-awal': '2026-08-20', 'ro-my-awal': '2026-08-12'}
rosters = []
for r in RAW['rosters']['rosters']:
    kind = r['id'].rsplit('-', 1)[1]; league_key = {'MPL Indonesia': 'id', 'MPL Philippines': 'ph', 'MPL Malaysia': 'my'}.get(r['league'], r['league'])
    sources = srcs(r['sources'])
    snapdate = None
    if kind == 'awal': snapdate = {'id': '2026-08-20', 'ph': '2026-08-20', 'my': '2026-08-12'}[league_key]
    if kind == 'awal' and league_key in ('id', 'ph'):    # tambah sumber halaman roster khusus
        extra = {'id': 'dot_id_rost', 'ph': 'dot_ph_rost'}[league_key]; sources = sources + srcs([dict(id=extra, name=SRCREG[extra]['name'], url=SRCREG[extra]['url'], status='sekunder')])
    ed = {'id': 'mpl-id-s18', 'ph': 'mpl-ph-s18', 'my': 'mpl-my-s18'}.get(league_key) if kind != 'msc2026' else 'msc-2026'
    mem = []
    for m in r['members']:
        mem.append(dict(playerId=pmap(m['playerId'], r['orgId']), nickname=clean(m['nickname']), lane=m['lane'], slot=SLOT[m['status']],
                        appearance=('played' if m.get('games', 0) > 0 else 'no_games') if kind == 'statistik' else None, games=m.get('games')))
    rosters.append(dict(id=r['id'], dataClass='fact', orgId=r['orgId'], editionId=ed, league=r['league'], season=r['season'], snapshotType=SNAP[kind],
        snapshotDate=snapdate, asOfNote=r['asOf'], completeness=r['completeness'], members=mem, staffIds=list(r['staffIds']),
        provenance=dict(sources=sources, collectedAt=r['collectedAt'], status=rec_status(r['status'], sources))))
# ---------- staf ----------
coaches = []
for c in RAW['coaches']['coaches']:
    sources = srcs(c['sources'])
    coaches.append(dict(id=c['id'], dataClass='fact', name=clean(c['name']), role=c['role'], orgId=c['orgId'], season=c['season'], rosterId=c['rosterId'],
        history=dict(value=None, status='unavailable'), assets=dict(photo=dict(url=None, placeholder='default-person', status='permission_required')),
        corroboratedBy=[], provenance=dict(sources=sources, collectedAt=c['collectedAt'], status=rec_status(c['status'], sources)), notes=list(c['notes'])))
for s in SUP_STAFF['staff']:
    cid = f"co-{s['orgId']}-s18-{slug(s['name'])}-{s['role'].split('_')[0]}"
    ro = f"ro-{s['orgId']}-awal"; src_ids = [s['source']] + s['corroboratedBy']
    for i in src_ids:
        if i not in SRCREG: reg_source(dict(id=i, name=i, url='https://invalid', status='sekunder'))
    sources = [dict(id=i, name=SRCREG[i]['name'], url=SRCREG[i]['url'], status=SRCREG[i]['status']) for i in src_ids]
    coaches.append(dict(id=cid, dataClass='fact', name=clean(s['name']), role=s['role'], orgId=s['orgId'], season=s['season'], rosterId=ro,
        history=dict(value=None, status='unavailable'), assets=dict(photo=dict(url=None, placeholder='default-person', status='permission_required')),
        corroboratedBy=s['corroboratedBy'], provenance=dict(sources=sources, collectedAt=COLLECTED, status='verified_secondary'), notes=[s['note']] if s['note'] else []))
    next(r for r in rosters if r['id'] == ro)['staffIds'].append(cid)
# ---------- statistik ----------
S = RAW['player_statistics']
pstats = []
for s in S['playerStatistics']:
    sources = srcs(s['sources'])
    pstats.append(dict(id=s['id'], dataClass='fact', playerId=pmap(s['playerId'], s['orgId']), orgId=s['orgId'], competition=s['competition'], season=s['season'], scope=s['scope'],
        lane=s['lane'], games=s['games'], kills=s['kills'], deaths=s['deaths'], assists=s['assists'], avgKda=s['avgKda'], killParticipationPct=s['killParticipationPct'],
        derived=dict(dataClass='derived', **s['derived']), provenance=dict(sources=sources, collectedAt=s['collectedAt'], status=rec_status(s['status'], sources))))
tstats = [dict(t, dataClass='fact', provenance=dict(sources=srcs(t['sources']), collectedAt=t['collectedAt'], status=rec_status(t['status'], srcs(t['sources']))))
          for t in S['teamStatistics']]
for t in tstats:
    for k in ('sources', 'collectedAt', 'status'): t.pop(k, None)
awards = []
for a in S['awards']:
    sources = srcs(a['sources'])
    awards.append(dict(id=a['id'], dataClass='fact', competition=a['competition'], season=a['season'], award=a['award'], playerId=pmap(a['playerId'], a['orgId']) if a['playerId'] else None,
        playerNickname=a['playerNickname'], orgId=a['orgId'], note=a['note'], provenance=dict(sources=sources, collectedAt=a['collectedAt'], status=rec_status(a['status'], sources))))
# ---------- tulis ----------
meta = dict(schemaVersion=2, generatedFrom='data/*.json + data/supplements/*.json', collectedAt=COLLECTED, statusLabels=LABEL)
def dump(name, **kw): (N / f'{name}.json').write_text(json.dumps({**meta, **kw}, ensure_ascii=False, indent=1))
dump('organizations', organizations=orgs); dump('players', players=list(players.values())); dump('coaches', coaches=coaches); dump('rosters', rosters=rosters)
dump('player_statistics', playerStatistics=pstats, teamStatistics=tstats, awards=awards)
dump('sources', sources=list(SRCREG.values()))
dump('vocabulary', **VOCAB)
dump('simulation_schema', note='Skema atribut SIMULASI. Nilai belum dibuat. Atribut ini bukan fakta dan harus disimpan di tabel/berkas terpisah dari data faktual.',
     attributes=[dict(name=n, dataClass='simulation', range=r, origin='game_generated', requires='belum ditentukan (Tahap desain game)') for n, r in
                 [('overallRating', '1-100'), ('potential', '1-100'), ('laneSkill', '1-100 per lane'), ('heroProficiency', '0-100 per hero'), ('morale', '0-100'), ('chemistry', '0-100 per pasangan'), ('fatigue', '0-100'),
                  ('form', '-10..10'), ('salary', 'mata uang game'), ('marketValue', 'mata uang game'), ('contractEnd', 'tanggal game'), ('personality', 'enum')]],
     rules=['Tidak ada atribut simulasi di berkas faktual (divalidasi otomatis).', 'Statistik nyata boleh menjadi masukan awal rating, tetapi hasilnya tetap berlabel simulasi.', 'Gaji dan nilai kontrak selalu simulasi (SRS bagian 6).'])
dump('identity_links', links=[dict(t, status=st(t['status'])) for t in SUP_TR['transfers']])
print(dict(orgs=len(orgs), players=len(players), coaches=len(coaches), rosters=len(rosters), playerStats=len(pstats), sources=len(SRCREG)))
