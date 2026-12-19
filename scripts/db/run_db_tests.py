"""Menjalankan migration + seed + uji SQL pada klaster PostgreSQL sementara.
Prasyarat: paket postgresql terpasang. Jalankan sebagai root (memakai runuser -u postgres) atau sebagai pengguna postgres.
  python3 scripts/db/run_db_tests.py [--no-seed]
Catatan: ini PostgreSQL biasa + stub skema auth (supabase/tests/00_supabase_stub.sql), BUKAN stack Supabase penuh."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pgharness import ROOT, BIN, SQL, run, psql, prepare_sql, start, stop
passed = failed = 0; steps = []
def step(name, r):
    global passed, failed
    notices = re.findall(r'(PASS|FAIL): ([^\n]*)', r.stderr + r.stdout)
    p = sum(1 for k, _ in notices if k == 'PASS')
    ok = r.returncode == 0
    steps.append((name, ok, p)); passed += p
    print(f"{'OK  ' if ok else 'GAGAL'} {name}" + (f'  ({p} pengujian PASS)' if p else ''))
    if not ok:
        failed += 1; errs = [l for l in r.stderr.splitlines() if 'ERROR' in l or 'FAIL' in l or 'DETAIL' in l or 'HINT' in l or 'LINE' in l or 'CONTEXT' in l]; print('\n'.join('     ' + l for l in (errs or r.stderr.splitlines())[-10:]))
    return ok
def main():
    seed = '--no-seed' not in sys.argv
    prepare_sql()
    try: start()
    except RuntimeError as ex: print(ex); return 1
    try:
        v = psql(sql='select version()').stdout.strip(); print('Server:', v.split(',')[0])
        ok = step('harness stub (auth, role, helper uji)', psql(SQL / 'tests/00_supabase_stub.sql'))
        for m in sorted((SQL / 'migrations').glob('*.sql')):
            ok = ok and step(f'migration {m.name}', psql(m))
        if ok and seed and (SQL / 'seed.sql').exists(): ok = step('seed.sql', psql(SQL / 'seed.sql'))
        if ok:
            for t in sorted((SQL / 'tests').glob('[1-9]*.sql')):
                if not seed and 'seed' in t.name: continue
                step(f'uji {t.name}', psql(t))
        if ok and seed and (ROOT / 'supabase/seed_manifest.json').exists():
            import json
            man = json.loads((ROOT / 'supabase/seed_manifest.json').read_text()); bad = []
            for t, n in man['rowCounts'].items():
                got = psql(sql=f'select count(*) from {t}').stdout.strip()
                if got != str(n): bad.append(f'{t}: seed {n} != db {got}')
            class R: returncode = 1 if bad else 0; stderr = '\n'.join('ERROR: ' + b for b in bad) + ''.join(f'\nPASS: {t} = {n} baris' for t, n in man['rowCounts'].items() if not bad); stdout = ''
            step('jumlah baris seed = manifest', R)
    finally:
        stop()
    print(f'\nRINGKASAN: {passed} pengujian PASS, {failed} langkah gagal'); return 1 if failed else 0
sys.exit(main())
