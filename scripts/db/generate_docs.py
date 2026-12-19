"""Membuat ERD.md (Mermaid) dan docs/DATABASE_REFERENCE.md dari katalog PostgreSQL setelah migration diterapkan.
Jalankan: python3 scripts/db/generate_docs.py  (membutuhkan postgresql terpasang; sama seperti run_db_tests.py)"""
import json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pgharness import ROOT, SQL, psql, prepare_sql, start, stop
def q(sql):
    r = psql(sql=f"select coalesce(json_agg(t), '[]') from ({sql}) t"); 
    if r.returncode: raise RuntimeError(r.stderr)
    return json.loads(r.stdout)
prepare_sql(); start()
try:
    for f in ['tests/00_supabase_stub.sql'] + sorted(p.name and 'migrations/' + p.name for p in (SQL / 'migrations').glob('*.sql')):
        r = psql(SQL / f)
        if r.returncode: raise RuntimeError(f + ': ' + r.stderr)
    SCH = "('ref','game')"
    tables = q(f"""select n.nspname as sch, c.relname as name, c.relkind as kind, obj_description(c.oid) as comment, c.oid::int as oid from pg_class c join pg_namespace n on n.oid=c.relnamespace
        where (n.nspname in {SCH} or (n.nspname='public' and c.relname='profiles')) and c.relkind in ('r','v') order by 1,2""")
    cols = q(f"""select c.oid::int as oid, a.attnum as n, a.attname as name, format_type(a.atttypid,a.atttypmod) as type, a.attnotnull as notnull, pg_get_expr(d.adbin,d.adrelid) as def, a.attgenerated as gen, col_description(c.oid,a.attnum) as comment
        from pg_class c join pg_attribute a on a.attrelid=c.oid and a.attnum>0 and not a.attisdropped left join pg_attrdef d on d.adrelid=c.oid and d.adnum=a.attnum
        join pg_namespace n on n.oid=c.relnamespace where (n.nspname in {SCH} or (n.nspname='public' and c.relname='profiles')) and c.relkind in ('r','v') order by 1,2""")
    cons = q(f"""select c.conrelid::int as oid, c.conname as name, c.contype as type, pg_get_constraintdef(c.oid) as def, c.confrelid::regclass::text as ref, c.confrelid::int as refoid,
        (select array_agg(a.attname order by k.ord) from unnest(c.conkey) with ordinality k(n,ord) join pg_attribute a on a.attrelid=c.conrelid and a.attnum=k.n) as cols,
        (select array_agg(a.attname order by k.ord) from unnest(c.confkey) with ordinality k(n,ord) join pg_attribute a on a.attrelid=c.confrelid and a.attnum=k.n) as refcols
        from pg_constraint c join pg_namespace n on n.oid=c.connamespace where n.nspname in ('ref','game','public') and c.contype in ('p','u','f','c','x') and c.conrelid::regclass::text !~ '^(auth|test)' order by 1,2""")
    idx = q(f"select schemaname||'.'||tablename as tbl, indexname as name, indexdef as def from pg_indexes where schemaname in {SCH} or (schemaname='public' and tablename='profiles') order by 1,2")
    pol = q("select schemaname||'.'||tablename as tbl, policyname as name, cmd, roles::text as roles, qual from pg_policies order by 1,2")
    trg = q(f"select c.oid::int as oid, t.tgname as name, p.proname as fn, pg_get_triggerdef(t.oid) as def from pg_trigger t join pg_class c on c.oid=t.tgrelid join pg_namespace n on n.oid=c.relnamespace join pg_proc p on p.oid=t.tgfoid where not t.tgisinternal and (n.nspname in {SCH} or n.nspname='public') order by 1,2")
    fns = q("select n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||')' as sig, p.prosecdef as secdef, obj_description(p.oid,'pg_proc') as comment, p.proacl::text as acl from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('ref','game','private') and p.prokind='f' order by 1")
finally:
    stop()
byoid = {t['oid']: t for t in tables}; full = lambda t: f"{t['sch']}.{t['name']}"
colsby = collections.defaultdict(list)
for c in cols: colsby[c['oid']].append(c)
consby = collections.defaultdict(list)
for c in cons: consby[c['oid']].append(c)
pk = collections.defaultdict(set, {o: set(next((c['cols'] for c in v if c['type'] == 'p'), [])) for o, v in consby.items()})
fkcols = collections.defaultdict(set, {o: set(sum([c['cols'] for c in v if c['type'] == 'f'], [])) for o, v in consby.items()})
def tt(t):
    t = t.split('(')[0]
    return {'text': 'string', 'uuid': 'uuid', 'integer': 'int', 'bigint': 'int', 'smallint': 'int', 'boolean': 'bool', 'jsonb': 'json', 'date': 'date', 'numeric': 'decimal', 'bytea': 'bytes', 'character': 'string'}.get(t.split(' ')[0], 'string' if 'timestamp' not in t else 'datetime') if not t.endswith('[]') else 'array'
ent = lambda t: f"{t['sch']}_{t['name']}"
def diagram(title, pick, extra_parents=True):
    ts = [t for t in tables if pick(t)]; ids = {t['oid'] for t in ts}; out = ['```mermaid', 'erDiagram']
    stubs = set()
    rels = []
    for t in ts:
        for c in consby[t['oid']]:
            if c['type'] == 'f' and c['refoid'] in byoid:
                if c['refoid'] not in ids: stubs.add(c['refoid'])
                nullable = any(not next(x for x in colsby[t['oid']] if x['name'] == n)['notnull'] for n in c['cols'])
                rels.append((byoid[c['refoid']], t, nullable, ','.join(c['cols'])))
    for t in ts + [byoid[o] for o in sorted(stubs)]:
        out.append(f"  {ent(t)} {{")
        for c in colsby[t['oid']]:
            keys = [k for k, ok in (('PK', c['name'] in pk[t['oid']]), ('FK', c['name'] in fkcols[t['oid']])) if ok]
            if keys or t['oid'] in ids and c['name'] in ('name', 'status', 'display_name', 'nickname') and not stubs & {t['oid']}:
                out.append(f"    {tt(c['type'])} {c['name']}" + (f" {','.join(keys)}" if keys else ''))
        out.append('  }')
    for p, ch, nl, lab in sorted(rels, key=lambda r: (ent(r[0]), ent(r[1]), r[3])):
        out.append(f"  {ent(p)} {'|o' if nl else '||'}--o{{ {ent(ch)} : \"{lab}\"")
    out.append('```'); return '\n'.join(out), len(ts), len(rels)
groups = [('1. Data faktual (`ref`)', lambda t: t['sch'] == 'ref' and t['kind'] == 'r' and t['name'] != 'change_log'),
          ('2. Karier: organisasi, pemain, staf, roster, kontrak (`game`)', lambda t: t['name'] in ('careers', 'career_secrets', 'career_orgs', 'career_players', 'player_sim_attributes', 'player_hero_pool', 'career_staff', 'roster_entries', 'contracts', 'profiles')),
          ('3. Kompetisi dalam karier (`game`)', lambda t: t['name'] in ('careers', 'career_editions', 'career_edition_teams', 'matches', 'match_results', 'match_games', 'standings', 'qualifications', 'season_results', 'trophies')),
          ('4. Keuangan, transfer, negosiasi, riwayat (`game`)', lambda t: t['name'] in ('careers', 'career_orgs', 'career_players', 'ledger_entries', 'negotiations', 'negotiation_offers', 'transfers', 'contracts', 'scouting_reports', 'training_sessions', 'career_history', 'inbox_messages', 'career_events', 'command_log'))]
E = ['# ERD', 'Dibuat otomatis oleh `scripts/db/generate_docs.py` dari katalog PostgreSQL setelah migration diterapkan. Jangan diedit manual.', '',
     'Hanya kolom kunci (PK, FK) dan kolom penanda yang ditampilkan; daftar kolom lengkap ada di `docs/DATABASE_REFERENCE.md`. Garis `||--o{` = satu-ke-banyak; `|o--o{` = FK boleh kosong. Tabel yang muncul tanpa kolom penanda adalah rujukan ke diagram lain.', '']
tot = 0
for title, pick in groups:
    d, nt, nr = diagram(title, pick); tot += nr; E += [f'## {title}', f'{nt} tabel, {nr} relasi FK.', '', d, '']
E += ['## Pemisahan fakta dan simulasi', '```mermaid', 'flowchart LR', '  subgraph ref["ref — FAKTA (baca-saja untuk klien)"]', '    RP[ref.players] --- RO[ref.organizations] --- RR[ref.roster_snapshots] --- RS[ref.player_statistics]', '  end',
      '  subgraph game["game — SIMULASI & state karier (milik pengguna)"]', '    GP[game.career_players] --- GA[game.player_sim_attributes]', '    GO[game.career_orgs] --- GR[game.roster_entries]', '  end',
      '  RP -. "ref_player_id (lineage, salinan saat karier dibuat)" .-> GP', '  RO -. "ref_org_id" .-> GO', '```', '']
(ROOT / 'ERD.md').write_text('\n'.join(E))
# ---- referensi ----
L = ['# Referensi Skema Database', 'Dibuat otomatis oleh `scripts/db/generate_docs.py` dari katalog PostgreSQL. Jangan diedit manual. Narasi dan alasan desain: `DATABASE_SCHEMA.md`.', '']
pols = collections.defaultdict(list)
for p in pol: pols[p['tbl']].append(p)
idxs = collections.defaultdict(list)
for i in idx: idxs[i['tbl']].append(i)
trgs = collections.defaultdict(list)
for t in trg: trgs[t['oid']].append(t)
L += [f"**{len([t for t in tables if t['kind']=='r'])} tabel, {len([t for t in tables if t['kind']=='v'])} view, {sum(1 for c in cons if c['type']=='f')} foreign key, {sum(1 for c in cons if c['type']=='c')} CHECK, {sum(1 for c in cons if c['type']=='x')} exclusion constraint, {len(idx)} indeks, {len(pol)} policy RLS, {len(fns)} fungsi.**", '']
L += ['## Daftar tabel', '| Tabel | Jenis | Keterangan |', '|---|---|---|'] + [f"| [{full(t)}](#{full(t).replace('.', '')}) | {'view' if t['kind']=='v' else 'tabel'} | {(t['comment'] or '').replace('|', '/')} |" for t in tables] + ['']
for t in tables:
    L += [f"## {full(t)}", (t['comment'] or '') + ('' if not t['comment'] else ''), '', '| Kolom | Tipe | Null | Default / turunan | Kunci |', '|---|---|---|---|---|']
    for c in colsby[t['oid']]:
        k = ','.join(x for x, ok in (('PK', c['name'] in pk[t['oid']]), ('FK', c['name'] in fkcols[t['oid']])) if ok)
        d = (c['def'] or '').replace('|', '/') + (' *(generated)*' if c['gen'] == 's' else '')
        L.append(f"| {c['name']} | {c['type']} | {'' if c['notnull'] else 'ya'} | {d} | {k} |")
    for c in consby[t['oid']]:
        if c['type'] in ('u', 'c', 'x', 'f'): L.append(f"\n- **{ {'u': 'UNIQUE', 'c': 'CHECK', 'x': 'EXCLUDE', 'f': 'FK'}[c['type']] } `{c['name']}`**: `{c['def']}`")
    for i in idxs[full(t)]:
        if not i['name'].endswith('_pkey'): L.append(f"- indeks `{i['name']}`: `{i['def'].split(' USING ')[1] if ' USING ' in i['def'] else i['def']}`" + (' (UNIQUE)' if 'UNIQUE' in i['def'].split(' ON ')[0] else ''))
    for p in pols[full(t)]: L.append(f"- policy `{p['name']}` ({p['cmd']}, {p['roles']}): `{p['qual']}`")
    for g in trgs[t['oid']]: L.append(f"- trigger `{g['name']}` → `{g['fn']}()`")
    L.append('')
L += ['## Fungsi', '| Fungsi | SECURITY DEFINER | Hak eksekusi |', '|---|---|---|'] + [f"| `{f['sig']}` | {'ya' if f['secdef'] else 'tidak'} | `{f['acl'] or '(PUBLIC bawaan)'}` |" for f in fns]
(ROOT / 'docs').mkdir(exist_ok=True); (ROOT / 'docs/DATABASE_REFERENCE.md').write_text('\n'.join(L) + '\n')
print(f'ERD.md: {len(groups)} diagram, {tot} relasi; DATABASE_REFERENCE.md: {len(tables)} tabel/view, {len(fns)} fungsi')
