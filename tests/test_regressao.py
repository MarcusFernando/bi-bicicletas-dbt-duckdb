import subprocess, sys, shutil
from pathlib import Path
import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/check_numbers.py'

@pytest.fixture
def case(tmp_path):
    db = tmp_path/'bikes.duckdb'
    shutil.copyfile(ROOT/'bikes.duckdb', db)
    ex = tmp_path/'exports'
    shutil.copytree(ROOT/'powerbi_input', ex)
    return db, ex

def run(case):
    db, ex = case
    return subprocess.run([sys.executable, str(SCRIPT), '--db', str(db), '--exports', str(ex)], text=True, capture_output=True)

@pytest.mark.parametrize('mode', ['extra', 'missing', 'unicode', 'symlink', 'null', 'tamper'])
def test_rejeita_adversario(case, mode):
    db, ex = case
    path = ex/'anual.csv'
    lines = path.read_text().splitlines()
    if mode == 'extra': lines[1] += ',x'
    elif mode == 'missing': lines[1] = lines[1].split(',')[0]
    elif mode == 'unicode': lines[1] = lines[1].translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
    elif mode == 'symlink':
        path.unlink(); path.symlink_to(ROOT/'powerbi_input/anual.csv')
    elif mode in ('null', 'tamper'):
        con=duckdb.connect(str(db))
        if mode == 'null':
            con.execute('insert into anual values (NULL, 5)'); lines.append('None,5')
        else:
            con.execute('update anual set viagens=viagens+1'); lines[1:] = [f'{k},{int(v)+1}' for k,v in (line.split(',') for line in lines[1:])]
        con.close()
    if mode != 'symlink': path.write_text('\n'.join(lines)+'\n')
    p=run(case)
    assert p.returncode != 0 and 'ERRO:' in p.stderr and 'Traceback' not in p.stderr
    assert 'diferença 0' not in p.stdout

def test_controle_positivo(case):
    assert run(case).returncode == 0
