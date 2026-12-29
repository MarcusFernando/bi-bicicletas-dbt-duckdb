import csv
import subprocess
import sys
from pathlib import Path
import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT/'scripts'/'check_numbers.py'
DATA = {'mensal': ('mes', [('2011-01', 12)]), 'anual': ('ano', [('2011', 12)]), 'estacao': ('estacao', [('1', 12)]), 'clima': ('clima', [('2', 12)]), 'dia_semana': ('dia_semana', [('0', 12)])}

@pytest.fixture
def fixture(tmp_path):
    db = tmp_path/'test.duckdb'
    con = duckdb.connect(str(db))
    for name,(key,rows) in DATA.items():
        con.execute(f'create table {name} ({key} varchar, viagens bigint)')
        con.executemany(f'insert into {name} values (?, ?)', rows)
        with (tmp_path/(name+'.csv')).open('w', newline='', encoding='utf-8') as f:
            writer=csv.writer(f); writer.writerow([key,'viagens']); writer.writerows(rows)
    con.close()
    (tmp_path/'source.csv').write_text('dteday,cnt,season,weathersit,weekday\n2011-01-01,12,1,2,0\n')
    return db,tmp_path

def run(db, directory):
    return subprocess.run([sys.executable,str(SCRIPT),'--db',str(db),'--exports',str(directory),'--source',str(directory/'source.csv')],capture_output=True,text=True)

def test_correct_five_visuals(fixture):
    db,directory=fixture
    assert run(db,directory).returncode == 0

def test_corrupted_value_fails(fixture):
    db,directory=fixture
    (directory/'clima.csv').write_text('clima,viagens\n2,13\n')
    assert run(db,directory).returncode != 0

def test_duplicate_row_fails(fixture):
    db,directory=fixture
    (directory/'mensal.csv').write_text('mes,viagens\n2011-01,12\n2011-01,12\n')
    assert run(db,directory).returncode != 0

def test_empty_visual_fails(fixture):
    db,directory=fixture
    (directory/'anual.csv').write_text('ano,viagens\n')
    assert run(db,directory).returncode != 0

def test_missing_export_fails(fixture):
    db,directory=fixture
    (directory/'estacao.csv').unlink()
    assert run(db,directory).returncode != 0
