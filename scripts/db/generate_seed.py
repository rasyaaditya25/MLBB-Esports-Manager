"""Membuat supabase/seed.sql dari data/normalized + data/competitions (hanya record berstatus ready / ready_with_flags).
Jalankan: python3 scripts/db/generate_seed.py   (deterministik; keluaran: supabase/seed.sql, supabase/seed_manifest.json)"""
import json, pathlib, re, hashlib, urllib.parse, collections
R = pathlib.Path(__file__).resolve().parents[2]; D = R / 'data'
L = lambda p: json.loads((D / p).read_text())
N = {n: L(f'normalized/{n}.json') for n in ('organizations', 'players', 'coaches', 'rosters', 'player_statistics', 'sources', 'import_readiness')}
FM, ED = L('competitions/competition_formats.json'), L('competitions/competition_editions.json')
TR = L('supplements/stage4_transfers.json')['transfers']
READY = {r['id']: r for r in N['import_readiness']['records']}
HOLD = {i for i, r in READY.items() if r['level'] == 'hold'}
DVL = 'v1-2026-12-17'; DV = f"(select id from ref.dataset_versions where label = '{DVL}')"
ST = {'resmi': 'verified_official', 'sekunder': 'verified_secondary', 'belum_terverifikasi': 'unverified', 'tidak_tersedia': 'unavailable', 'perlu_izin_aset': 'permission_required'}
st = lambda x: ST.get(x, x)
class J:
    def __init__(self, v): self.v = v
def q(v):
    if v is None: return 'NULL'
    if isinstance(v, J): return "'" + json.dumps(v.v, ensure_ascii=False).replace("'", "''") + "'::jsonb"
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, (list, dict)):
        if isinstance(v, list) and all(isinstance(x, str) for x in v): return ('ARRAY[' + ','.join(q(x) for x in v) + ']::text[]') if v else "'{}'::text[]"
        return "'" + json.dumps(v, ensure_ascii=False).replace("'", "''") + "'::jsonb"
    return "'" + str(v).replace("'", "''") + "'"
OUT, COUNTS = [], collections.OrderedDict()
def ins(table, cols, rows, suffix='', raw=()):
    if not rows: return
    COUNTS[table] = COUNTS.get(table, 0) + len(rows)
    OUT.append(f"insert into {table} ({', '.join(cols)}){' overriding system value' if suffix == 'OSV' else ''} values")
    OUT.append(',\n'.join('  (' + ', '.join(v if (i in raw) else q(v) for i, v in enumerate(r)) + ')' for r in rows) + ';\n')
RS = []   # record_sources: (type, id, source_id, relation)
def rs(t, i, sources, corr=()):
    for s in sources: RS.append((t, i, s['id'] if isinstance(s, dict) else s, 'corroborating' if (s['id'] if isinstance(s, dict) else s) in corr else 'primary'))

# ---- sumber (registri + sumber Tahap 2 yang belum punya id) ----
SRC = {s['id']: s for s in N['sources']['sources']}; BYURL = {s['url']: s['id'] for s in SRC.values()}
OFFICIAL = {'en.moonton.com', 'id-mpl.com'}; REL = {'en.moonton.com': 'high', 'id-mpl.com': 'high', 'dotesports.com': 'medium', 'en.wikipedia.org': 'medium', 'liquipedia.net': 'medium', 'bo3.gg': 'medium', 'esports.gg': 'medium'}
FETCHED = {f'https://en.moonton.com/news/{n}.html' for n in (299, 361, 362, 363, 388)}
def s2_source(o):
    if o['url'] in BYURL: return BYURL[o['url']]
    h = urllib.parse.urlparse(o['url']).netloc; sid = 's2_' + hashlib.sha1(o['url'].encode()).hexdigest()[:8]
    off = h in OFFICIAL and o['status'] == 'resmi'
    SRC[sid] = dict(id=sid, name=o['name'], url=o['url'], host=h, kind='official' if off else 'secondary', reliability=REL.get(h, 'low'),
                    access='fetched_full' if o['url'] in FETCHED else 'search_snippet', status='verified_official' if off else 'verified_secondary', pageDate=None, collectedAt=o['collectedAt'] if 'collectedAt' in o else '2026-12-17')
    BYURL[o['url']] = sid; return sid
# ---- kompetisi ----
COMPS = [('mpl-id', 'MPL Indonesia', 'league', 'ID'), ('mpl-ph', 'MPL Philippines', 'league', 'PH'), ('mpl-my', 'MPL Malaysia', 'league', 'MY'), ('mpl-mena', 'MPL MENA', 'league', 'MENA'),
         ('mpl-kh', 'MPL Cambodia', 'league', 'KH'), ('mpl-sg', 'MPL Singapore', 'league', 'SG'), ('mct-sea', 'MLBB Championship Tour SEA', 'qualifier', 'SEA'),
         ('msc', 'MLBB Mid Season Cup', 'international', 'INT'), ('m-series', 'M World Championship', 'international', 'INT')]
CID = {'MPL Indonesia': 'mpl-id', 'MPL Philippines': 'mpl-ph', 'MPL Malaysia': 'mpl-my', 'MPL MENA': 'mpl-mena', 'MPL Cambodia': 'mpl-kh', 'MPL Singapore': 'mpl-sg',
       'MLBB Championship Tour SEA': 'mct-sea', 'MLBB Mid Season Cup': 'msc', 'MSC': 'msc', 'M8 World Championship': 'm-series', 'M7 World Championship': 'm-series'}
def season_label(c, s): return f'S{s}' if isinstance(s, int) and c.startswith('mpl-') else str(s)
EDID = {(CID[e['competition']], season_label(CID[e['competition']], e['season'])): e['id'] for e in ED['editions']}

OUT.append('-- SEED DIHASILKAN OTOMATIS oleh scripts/db/generate_seed.py dari data/normalized. JANGAN diedit manual.\n-- Hanya record ready/ready_with_flags; record hold dikecualikan (lihat supabase/seed_manifest.json). Untuk database kosong (supabase db reset).\nbegin;\n')
ins('ref.dataset_versions', ['label', 'description', 'source_commit'], [[DVL, 'Dataset Tahap 2-4: kompetisi, organisasi, pemain, roster, statistik MPL ID S18', 'stage4-1dd7896']])
# ---- organisasi ----
orgs = [o for o in N['organizations']['organizations'] if o['id'] not in HOLD]; ORGIDS = {o['id'] for o in orgs}
NAME2ORG = {o['name']: o['id'] for o in orgs}
# ---- formats ----
fmt_rows = [[f['id'], f['name'], J(f['stages']), J(f['tiebreakers']) if f.get('tiebreakers') else None, st(f['status']), f.get('note')] for f in FM['formats']]
for f in FM['formats']: [rs('format', f['id'], [s2_source(x)]) for x in f['sources']]
ed_src = {}
for e in ED['editions']: ed_src[e['id']] = [s2_source(x) for x in e['sources']]
for sid in ed_src.values(): pass
# sumber harus dimasukkan sebelum record_sources
ins('ref.sources', ['id', 'name', 'url', 'host', 'kind', 'reliability', 'access_mode', 'status', 'page_date', 'collected_on'],
    [[s['id'], s['name'], s['url'], s['host'], s['kind'], s['reliability'], s['access'], s['status'], s.get('pageDate'), s['collectedAt']] for s in sorted(SRC.values(), key=lambda x: x['id'])])
ins('ref.competitions', ['id', 'name', 'kind', 'region_code'], [list(c) for c in COMPS])
ins('ref.competition_formats', ['id', 'name', 'stages', 'tiebreakers', 'status', 'note'], fmt_rows)
LG = {'Indonesia': 'mpl-id', 'Filipina': 'mpl-ph', 'Malaysia': 'mpl-my', 'MENA': 'mpl-mena', 'Kamboja': 'mpl-kh', 'Singapura': 'mpl-sg'}
ins('ref.organizations', ['id', 'name', 'display_name', 'slug', 'short_name', 'brand_key', 'region_code', 'league_competition_id', 'country', 'country_status', 'logo_url', 'logo_status', 'status', 'import_level', 'import_flags', 'notes', 'dataset_version_id'],
    [[o['id'], o['name'], o['displayName'], o['slug'], o['shortName'], o['brandKey'], o['regionCode'], LG[o['region']], o['country']['value'], o['country']['status'], None, 'permission_required', o['provenance']['status'],
      READY[o['id']]['level'], READY[o['id']]['reasons'], o['notes'], DV] for o in orgs], raw=(16,))
for o in orgs: rs('organization', o['id'], o['provenance']['sources'])
pairs = sorted({tuple(sorted((o['id'], r['orgId']))) for o in orgs for r in o['relatedOrgs'] if r['orgId'] in ORGIDS})
ins('ref.organization_relations', ['org_a', 'org_b', 'basis', 'status'], [[a, b, 'name_similarity', 'unverified'] for a, b in pairs])
# ---- edisi ----
def org_by_name(n): return NAME2ORG.get(n)
ed_rows, phases, slots, eteams = [], [], [], []
HIST = {(o['id'], CID[h['competition']], h['season']): h for o in orgs for h in o['competitionHistory']}
for e in ED['editions']:
    c = CID[e['competition']]; lab = season_label(c, e['season'])
    ed_rows.append([e['id'], c, lab, e.get('host'), e['formatId'], e['formatName'] if e['formatId'] is None else None, e.get('teamCount'), (e.get('slots') or {}).get('fromWildcardToMain'),
                    e.get('champion'), org_by_name(e.get('champion')), e.get('runnerUp'), org_by_name(e.get('runnerUp')), st(e['status']), e.get('rules') or [], DV])
    for k, v in (e.get('dates') or {}).items():
        if v: phases.append([e['id'], k, v[0], v[1]])
    for stage, d in ((e.get('slots') or {}).items()):
        if stage in ('main', 'wildcard'):
            for origin, n in d.items(): slots.append([e['id'], stage, origin, n, st(e.get('slotsStatus', e['status']))])
    for n in (e.get('participants') or []):
        oid = org_by_name(n); h = HIST.get((oid, c, lab)); eteams.append([e['id'], oid, h['result'] if h else None])
for o in orgs:
    for h in o['competitionHistory']:
        if CID[h['competition']] == 'msc' and h['season'] == '2026': eteams.append(['msc-2026', o['id'], h['result']])
ins('ref.competition_editions', ['id', 'competition_id', 'season_label', 'host', 'format_id', 'format_note', 'team_count', 'wildcard_to_main', 'champion_name', 'champion_org_id', 'runner_up_name', 'runner_up_org_id', 'status', 'rules', 'dataset_version_id'], ed_rows, raw=(14,))
ins('ref.edition_phases', ['edition_id', 'phase_key', 'starts_on', 'ends_on'], phases)
ins('ref.edition_slots', ['edition_id', 'stage', 'origin', 'slots', 'status'], slots)
ins('ref.edition_teams', ['edition_id', 'org_id', 'result_text'], eteams)
for e in ED['editions']:
    rs('edition', e['id'], ed_src[e['id']])
for e, oid, _ in eteams: rs('edition_team', f'{e}:{oid}', ed_src[e])
# ---- hasil organisasi ----
res, rid = [], 0
for o in orgs:
    for h in o['competitionHistory']:
        c = CID[h['competition']]; rid += 1
        res.append([rid, o['id'], c, h['season'], EDID.get((c, h['season'])), h['result'], h['status']]); rs('org_result', str(rid), h['sources'])
ins('ref.org_competition_results', ['id', 'org_id', 'competition_id', 'season_label', 'edition_id', 'result_text', 'status'], res, 'OSV')
# ---- pemain ----
plys = [p for p in N['players']['players'] if p['id'] not in HOLD]; PIDS = {p['id'] for p in plys}
LANE = lambda x: x
ins('ref.players', ['id', 'nickname', 'nickname_key', 'nickname_confidence', 'nickname_case_derived', 'official_spelling', 'real_name', 'real_name_status', 'real_name_note', 'primary_role', 'primary_role_status', 'current_org_id', 'photo_url', 'photo_status', 'status', 'import_level', 'import_flags', 'notes', 'dataset_version_id'],
    [[p['id'], p['nickname']['display'], p['nickname']['key'], p['nickname']['confidence'], p['nickname']['caseDerived'], p['nickname']['officialSpelling'], p['realName']['value'], p['realName']['status'], p['realName']['note'],
      p['primaryRole']['value'], p['primaryRole']['status'], p['currentOrgId'], None, 'permission_required', p['provenance']['status'], READY[p['id']]['level'], READY[p['id']]['reasons'], p['notes'], DV] for p in plys], raw=(18,))
for p in plys: rs('player', p['id'], p['provenance']['sources'])
al = [[p['id'], a, 'spelling_variant'] for p in plys for a in p['nickname']['variants'] if a != p['nickname']['display']] + [[p['id'], a, 'ingame_alias'] for p in plys for a in p['nickname']['inGameAliases']]
ins('ref.player_aliases', ['player_id', 'alias', 'kind'], al)
links = sorted({tuple(sorted((p['id'], x['playerId']))) + (x['basis'], x['status']) for p in plys for x in p['possibleSameAs'] if x['playerId'] in PIDS})
ins('ref.player_identity_links', ['player_a', 'player_b', 'basis', 'status', 'note'], [[a, b, bs, s, 'Dugaan; tidak digabung'] for a, b, bs, s in links])
# ---- roster ----
SLOTM = {'starter': 'starter', 'substitute': 'substitute', 'rotation': 'rotation', 'loan': 'loan', 'unknown': 'unknown'}
COMPL = {'lengkap_menurut_sumber': 'complete', 'lengkap_dengan_alternatif': 'complete_with_alternatives', 'sebagian': 'partial'}
EDC = {e['id']: CID[e['competition']] for e in ED['editions']}
rosters = [r for r in N['rosters']['rosters'] if r['id'] not in HOLD]; RIDS = {r['id'] for r in rosters}
ins('ref.roster_snapshots', ['id', 'org_id', 'competition_id', 'edition_id', 'season_label', 'snapshot_type', 'snapshot_date', 'as_of_note', 'completeness', 'status', 'import_level', 'import_flags'],
    [[r['id'], r['orgId'], EDC[r['editionId']], r['editionId'], r['season'], r['snapshotType'], r['snapshotDate'], r['asOfNote'], COMPL[r['completeness']], r['provenance']['status'], READY[r['id']]['level'], READY[r['id']]['reasons']] for r in rosters])
for r in rosters: rs('roster_snapshot', r['id'], r['provenance']['sources'])
mem = [[r['id'], m['playerId'], m['lane'], SLOTM[m['slot']], m['appearance'], m['games'], m['nickname']] for r in rosters for m in r['members']]
assert all(m[1] in PIDS for m in mem), 'anggota roster merujuk pemain yang dikecualikan'
ins('ref.roster_members', ['snapshot_id', 'player_id', 'lane', 'slot', 'appearance', 'games', 'nickname_in_source'], mem)
# ---- staf ----
staff = [c for c in N['coaches']['coaches'] if c['id'] not in HOLD]; SIDS = {c['id'] for c in staff}
ROLE = {'staf_lain': 'other'}
ins('ref.staff', ['id', 'name', 'role', 'org_id', 'season_label', 'roster_snapshot_id', 'photo_url', 'photo_status', 'status', 'import_level', 'import_flags', 'notes', 'dataset_version_id'],
    [[c['id'], c['name'], ROLE.get(c['role'], c['role']), c['orgId'], c['season'], c['rosterId'] if c['rosterId'] in RIDS else None, None, 'permission_required', c['provenance']['status'], READY[c['id']]['level'], READY[c['id']]['reasons'], c['notes'], DV] for c in staff], raw=(12,))
for c in staff: rs('staff', c['id'], c['provenance']['sources'], c['corroboratedBy'])
ins('ref.roster_staff', ['snapshot_id', 'staff_id'], [[r['id'], s] for r in rosters for s in r['staffIds'] if s in SIDS])
# ---- transfer yang dinyatakan ----
tr, n = [], 0
for t in TR:
    if t['basis'] == 'nickname_only' and t['player'] == 'Ryzaa': continue
    key = re.sub(r'[^a-z0-9]', '', t['player'].lower())
    c = [p for p in plys if p['currentOrgId'] == t['toOrg'] and key in {re.sub(r'[^a-z0-9]', '', v.lower()) for v in p['nickname']['variants']}]
    if not c or t['fromOrg'] not in ORGIDS: continue
    n += 1; tr.append([n, c[0]['id'], t['fromOrg'], t['toOrg'], t['basis'], st(t['status']), t['text']])
    rs('stated_transfer', str(n), [{'id': s} for s in t['sources']])
ins('ref.stated_transfers', ['id', 'player_id', 'from_org_id', 'to_org_id', 'basis', 'status', 'statement'], tr, 'OSV')
# ---- statistik ----
S = N['player_statistics']
ps = [s for s in S['playerStatistics'] if s['playerId'] in PIDS]
ins('ref.player_statistics', ['id', 'player_id', 'org_id', 'edition_id', 'scope', 'lane', 'games', 'kills', 'deaths', 'assists', 'avg_kda', 'kill_participation_pct', 'status'],
    [[s['id'], s['playerId'], s['orgId'], 'mpl-id-s18', s['scope'], s['lane'], s['games'], s['kills'], s['deaths'], s['assists'], s['avgKda'], s['killParticipationPct'], s['provenance']['status']] for s in ps])
for s in ps: rs('player_statistic', s['id'], s['provenance']['sources'])
ins('ref.team_statistics', ['org_id', 'edition_id', 'kills', 'deaths', 'assists', 'gold', 'damage', 'lords', 'tortoises', 'towers', 'status'],
    [[t['orgId'], 'mpl-id-s18', t['kills'], t['deaths'], t['assists'], t['gold'], t['damage'], t['lords'], t['tortoises'], t['towers'], t['provenance']['status']] for t in S['teamStatistics']])
for t in S['teamStatistics']: rs('team_statistic', f"{t['orgId']}:mpl-id-s18", t['provenance']['sources'])
ins('ref.awards', ['id', 'competition_id', 'edition_id', 'season_label', 'award', 'player_id', 'player_nickname', 'org_id', 'note', 'status'],
    [[a['id'], CID[a['competition']], EDID.get((CID[a['competition']], a['season'])), a['season'], a['award'], a['playerId'] if a['playerId'] in PIDS else None, a['playerNickname'], a['orgId'], a['note'], a['provenance']['status']] for a in S['awards']])
for a in S['awards']: rs('award', a['id'], a['provenance']['sources'])
# ---- record_sources & engine defaults ----
RS_U = sorted(set(RS)); ins('ref.record_sources', ['entity_type', 'entity_id', 'source_id', 'relation'], [list(x) for x in RS_U])
GA = FM['gameAssumptions']
ins('game.engine_defaults', ['key', 'value', 'note'], [[k, J(v), 'ASUMSI simulasi, bukan fakta resmi'] for k, v in GA.items() if not k.startswith('_')])
OUT.append("select setval(pg_get_serial_sequence('ref.org_competition_results','id'), (select max(id) from ref.org_competition_results));")
OUT.append("select setval(pg_get_serial_sequence('ref.stated_transfers','id'), (select max(id) from ref.stated_transfers));\ncommit;")
(R / 'supabase' / 'seed.sql').write_text('\n'.join(OUT) + '\n')
man = dict(datasetVersion=DVL, rowCounts=COUNTS, excludedHold={'ids': sorted(HOLD), 'reason': 'import_readiness = hold (lihat data/normalized/import_readiness.json)'},
           sourcesTotal=len(SRC), recordSources=len(RS_U), seededOrgs=sorted(ORGIDS), seededPlayers=len(PIDS), seededRosters=len(RIDS))
(R / 'supabase' / 'seed_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1))
print({k: v for k, v in COUNTS.items()}); print('hold dikecualikan:', len(HOLD), '| sumber:', len(SRC))
