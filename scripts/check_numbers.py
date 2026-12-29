import argparse
import csv
import os
import re
import stat
import sys
from collections import Counter, defaultdict
from pathlib import Path
import duckdb

VISUALS = {'mensal': 'mes', 'anual': 'ano', 'estacao': 'estacao', 'clima': 'clima', 'dia_semana': 'dia_semana'}
SOURCE = Path(__file__).resolve().parents[1] / 'data' / 'day.csv'

def open_regular(path, *, reject_link=False):
    info = path.lstat() if reject_link else path.stat()
    if reject_link and stat.S_ISLNK(info.st_mode):
        raise ValueError(f'{path.name}: link simbólico não permitido')
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f'{path.name}: arquivo regular necessário')
    flags = os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0)
    if reject_link:
        flags |= getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f'{path.name}: arquivo regular necessário')
        f = os.fdopen(fd, encoding='utf-8-sig', newline='')
    except BaseException:
        os.close(fd)
        raise
    return f

def reference(source):
    groups = {name: defaultdict(int) for name in VISUALS}
    with open_regular(source) as f:
        reader = csv.DictReader(f, strict=True)
        required = {'dteday', 'cnt', 'season', 'weathersit', 'weekday'}
        if not reader.fieldnames or not required.issubset(reader.fieldnames) or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError('fonte: cabeçalho inválido')
        for row in reader:
            if None in row or any(row.get(k) is None for k in required):
                raise ValueError('fonte: linha incompleta ou excedente')
            d, v = row['dteday'], row['cnt']
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', d) or not re.fullmatch(r'[0-9]+', v):
                raise ValueError('fonte: data ou contagem inválida')
            keys = [d[:7], d[:4], row['season'], row['weathersit'], row['weekday']]
            if any(not re.fullmatch(r'[0-9]+', k) for k in keys[2:]):
                raise ValueError('fonte: categoria inválida')
            for name, key in zip(VISUALS, keys):
                groups[name][key] += int(v)
    if not groups['mensal']:
        raise ValueError('fonte vazia')
    return {n: Counter({(k, v): 1 for k, v in values.items()}) for n, values in groups.items()}

def check(db, exports, source=SOURCE):
    if not db.is_file():
        raise ValueError(f'banco não encontrado: {db}')
    oracle = reference(source)
    summaries = []
    con = duckdb.connect(str(db), read_only=True)
    try:
        for name, key in VISUALS.items():
            path = exports / (name + '.csv')
            with open_regular(path, reject_link=True) as f:
                reader = csv.DictReader(f, strict=True)
                if reader.fieldnames != [key, 'viagens']:
                    raise ValueError(f'{path.name}: cabeçalho inválido')
                actual = Counter()
                for row in reader:
                    if None in row or row[key] is None or row['viagens'] is None:
                        raise ValueError(f'{path.name}: campos ausentes ou excedentes')
                    k, v = row[key].strip(), row['viagens'].strip()
                    if not k or not re.fullmatch(r'[0-9]+', v):
                        raise ValueError(f'{path.name}: valor inválido')
                    actual[(k, int(v))] += 1
            expected = Counter()
            for k, v in con.execute(f'select {key}, viagens from main.{name}').fetchall():
                if not isinstance(k, str) or not k or type(v) is not int or v < 0:
                    raise ValueError(f'{name}: tipo ou valor inválido no banco')
                expected[(k, v)] += 1
            if not expected or expected != oracle[name] or actual != expected:
                raise ValueError(f'{name}: divergência entre fonte, banco e CSV')
            summaries.append(f'{name}: {sum(actual.values())} linhas; diferença 0')
    finally:
        con.close()
    for summary in summaries:
        print(summary)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--db', type=Path, required=True)
    p.add_argument('--exports', type=Path, required=True)
    p.add_argument('--source', type=Path, default=SOURCE)
    args = p.parse_args()
    try:
        check(args.db, args.exports, args.source)
    except (OSError, ValueError, TypeError, csv.Error, duckdb.Error) as e:
        print(f'ERRO: {e}', file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
