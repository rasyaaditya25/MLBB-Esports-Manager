"""Pembantu klaster PostgreSQL sementara (dipakai run_db_tests.py dan generate_docs.py)."""
import glob, os, pathlib, shutil, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[2]
BIN = sorted(glob.glob('/usr/lib/postgresql/*/bin'))[-1]
TMP = pathlib.Path('/tmp/mlbb_pg'); SQL = pathlib.Path('/tmp/mlbb_sql'); PORT = '54329'; DB = 'mlbb'
AS = ['runuser', '-u', 'postgres', '--'] if os.geteuid() == 0 else []
ENV = {**os.environ, 'PGOPTIONS': '-c search_path=public,extensions'}
def run(cmd, **kw): return subprocess.run(AS + cmd, capture_output=True, text=True, env=ENV, **kw)
def psql(path=None, sql=None, db=DB, extra=()):
    args = [f'{BIN}/psql', '-h', '/tmp', '-p', PORT, '-d', db, '-X', '-v', 'ON_ERROR_STOP=1', *extra]
    args += ['-f', str(path)] if path else ['-At', '-c', sql]
    return run(args)
def prepare_sql():
    shutil.rmtree(SQL, ignore_errors=True); SQL.mkdir()
    for p in (ROOT / 'supabase').glob('**/*.sql'):
        d = SQL / p.relative_to(ROOT / 'supabase'); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, d)
    os.chmod(SQL, 0o755)
    for d in SQL.rglob('*'): os.chmod(d, 0o755)
def start():
    shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
    if os.geteuid() == 0: shutil.chown(TMP, 'postgres')
    r = run([f'{BIN}/initdb', '-D', str(TMP), '-A', 'trust', '--no-sync', '-E', 'UTF8'])
    if r.returncode: raise RuntimeError(r.stderr)
    r = run([f'{BIN}/pg_ctl', '-D', str(TMP), '-o', f"-p {PORT} -k /tmp -c listen_addresses=''", '-w', '-l', str(TMP / 'log.txt'), 'start'])
    if r.returncode: raise RuntimeError(r.stderr + r.stdout)
    run([f'{BIN}/createdb', '-h', '/tmp', '-p', PORT, DB])
def stop(): run([f'{BIN}/pg_ctl', '-D', str(TMP), '-m', 'fast', 'stop'])
