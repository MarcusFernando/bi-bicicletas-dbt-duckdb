import subprocess, sys
from pathlib import Path

def test_missing_exports_fail(tmp_path):
    script = Path(__file__).resolve().parents[1] / 'scripts' / 'check_numbers.py'
    p = subprocess.run([sys.executable, str(script), '--db', str(tmp_path/'missing.duckdb'), '--exports', str(tmp_path)], capture_output=True, text=True)
    assert p.returncode != 0
    assert 'ERRO:' in p.stderr
