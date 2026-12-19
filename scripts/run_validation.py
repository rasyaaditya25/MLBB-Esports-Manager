"""Menjalankan seluruh validasi berurutan: normalisasi -> validator mentah -> validator kualitas (+laporan). Exit 1 bila ada yang gagal."""
import subprocess, sys, pathlib
S = pathlib.Path(__file__).resolve().parent
steps = [('normalize_data.py', []), ('validate_competitions.py', []), ('validate_players.py', []), ('validate_quality.py', ['--write-reports'])]
bad = 0
for f, a in steps:
    print(f'\n=== {f} ===', flush=True)
    bad |= subprocess.run([sys.executable, str(S / f), *a]).returncode != 0
print('\nHASIL AKHIR:', 'GAGAL' if bad else 'LULUS'); sys.exit(1 if bad else 0)
