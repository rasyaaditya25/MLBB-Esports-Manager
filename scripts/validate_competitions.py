"""Validasi data kompetisi. Jalankan: python3 scripts/validate_competitions.py"""
import json, pathlib, sys
base = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'competitions'
F = json.loads((base / 'competition_formats.json').read_text())
E = json.loads((base / 'competition_editions.json').read_text())
STATUS = set(F['statusValues'])
errors, checks = [], 0

def check(ok, msg):
    global checks
    checks += 1
    if not ok:
        errors.append(msg)

formats = {f['id']: f for f in F['formats']}
editions = {e['id']: e for e in E['editions']}
check(len(formats) == len(F['formats']), 'id format ganda')
check(len(editions) == len(E['editions']), 'id edisi ganda')

for item in F['formats'] + E['editions']:
    check(item['status'] in STATUS, f"{item['id']}: status tidak dikenal")
    check(bool(item['sources']), f"{item['id']}: tanpa sumber")
    for s in item['sources']:
        check(all(s.get(k) for k in ('name', 'url', 'status', 'collectedAt')) and s['url'].startswith('https://'), f"{item['id']}: sumber tidak lengkap")
    if item['status'] == 'resmi':
        check(any(s['status'] == 'resmi' for s in item['sources']), f"{item['id']}: berstatus resmi tanpa sumber resmi")

for f in F['formats']:
    for a in f['appliesTo']:
        check(editions.get(a, {}).get('formatId') == f['id'], f"{f['id']}: appliesTo {a} tidak cocok")

for e in E['editions']:
    for k in ('competition', 'region', 'season', 'formatName', 'collectedAt'):
        check(bool(e.get(k)), f"{e['id']}: {k} kosong")
    check(e['formatId'] is None or e['formatId'] in formats, f"{e['id']}: format tidak ada")
    if e.get('participants'):
        check(len(e['participants']) == e['teamCount'] == len(set(e['participants'])), f"{e['id']}: jumlah peserta tidak cocok")
        for k in ('champion', 'runnerUp'):
            check(e[k] in e['participants'], f"{e['id']}: {k} bukan peserta")
    for rng in (e.get('dates') or {}).values():
        if rng:
            check(rng[0] <= rng[1], f"{e['id']}: tanggal terbalik")

def total(d): return sum(d.values())
s = editions['msc-2026']['slots']
check(total(s['main']) + s['fromWildcardToMain'] == 16, 'MSC: main stage bukan 16')
check(total(s['wildcard']) == 10, 'MSC: wild card bukan 10')
check(total(s['main']) + total(s['wildcard']) == editions['msc-2026']['teamCount'], 'MSC: total tim')
s = editions['m8']['slots']
check(total(s['main']) + s['fromWildcardToMain'] == 16, 'M8: main stage bukan 16')
check(total(s['wildcard']) == 10, 'M8: wild card bukan 10')
check(total(s['main']) + total(s['wildcard']) == editions['m8']['teamCount'], 'M8: total tim')

def play(bracket, seeds, winners):
    """Jalankan bracket deklaratif; winners = {idMatch: nama pemenang}."""
    res = {}
    def who(ref):
        if 'seed' in ref: return seeds[ref['seed'] - 1]
        kind, mid = next(iter(ref.items()))
        return res[mid][0 if kind == 'winnerOf' else 1]
    for m in bracket['matches']:
        a, b = who(m['a']), who(m['b'])
        check(a != b and winners[m['id']] in (a, b), f"bracket {m['id']}: {a} vs {b} tidak cocok")
        res[m['id']] = (winners[m['id']], b if winners[m['id']] == a else a)
    return res[bracket['championMatch']]

# Uji template dengan hasil asli MPL ID S18
ID = editions['mpl-id-s18']
bracket = formats[ID['formatId']]['stages'][1]
T, N, A, B, V, O = ID['participants'][:6]
got = play(bracket, [T, N, A, B, V, O], dict(R1A=A, R1B=B, UBSF1=T, UBSF2=N, LBSF=B, UBF=N, LBF=B, GF=B))
check(got == (ID['champion'], ID['runnerUp']), 'bracket ID S18 tidak menghasilkan juara/runner-up asli')

print(f'{checks} pemeriksaan, {len(errors)} gagal')
for x in errors: print(' -', x)
sys.exit(1 if errors else 0)
