import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'check_numbers.py'

@pytest.mark.skipif(not hasattr(os, 'mkfifo'), reason='FIFO indisponível')
@pytest.mark.parametrize('target', ['export', 'source'])
def test_fifo_sem_escritor_rejeitado_sem_travar(tmp_path, target):
    fifo = tmp_path / ('mensal.csv' if target == 'export' else 'source.csv')
    os.mkfifo(fifo)
    args = [sys.executable, str(SCRIPT), '--db', str(ROOT / 'bikes.duckdb'),
            '--exports', str(tmp_path if target == 'export' else ROOT / 'powerbi_input')]
    if target == 'source':
        args += ['--source', str(fifo)]
    result = subprocess.run(args, text=True, capture_output=True, timeout=3)
    assert result.returncode == 1
    assert 'ERRO:' in result.stderr and 'Traceback' not in result.stderr
    assert 'diferença 0' not in result.stdout
