import subprocess
import sys
from pathlib import Path
import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT/'scripts/check_numbers.py'

@pytest.mark.parametrize('sql', [
    'alter table anual alter column viagens type double',
    'alter table anual alter column viagens type varchar',
    'alter table anual alter column ano type integer',
])
def test_tipo_do_banco_rejeitado(tmp_path, sql):
    import shutil
    db = tmp_path/'db.duckdb'
    shutil.copyfile(ROOT/'bikes.duckdb', db)
    con = duckdb.connect(str(db)); con.execute(sql); con.close()
    result = subprocess.run([sys.executable, str(SCRIPT), '--db', str(db), '--exports', str(ROOT/'powerbi_input')], capture_output=True, text=True)
    assert result.returncode != 0 and 'ERRO:' in result.stderr and 'Traceback' not in result.stderr
    assert 'diferença 0' not in result.stdout
