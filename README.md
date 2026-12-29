# Bicicletas compartilhadas: dbt e DuckDB com números conferidos

[![testes](https://github.com/MarcusFernando/bi-bicicletas-dbt-duckdb/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/MarcusFernando/bi-bicicletas-dbt-duckdb/actions/workflows/testes.yml)

Um projeto pequeno de BI que vai do arquivo público até as tabelas prontas para o painel. Um
verificador separado refaz as contas e acusa qualquer diferença entre a fonte, o banco e os arquivos.

## Como funciona

1. O dbt carrega `seeds/day.csv` no DuckDB e padroniza os tipos em `stg_bikes`.
2. Cinco modelos somam as viagens por mês, ano, estação, clima e dia da semana.
3. `scripts/export_powerbi.py` grava um CSV por tabela em `powerbi_input/`.
4. `scripts/check_numbers.py` recalcula os cinco totais a partir de `data/day.csv`, sem usar o dbt, e
   compara com o banco e com os CSVs.

| Ano | Viagens |
|---|---|
| 2011 | 1.243.103 |
| 2012 | 2.049.576 |

## Rodar

Com Python 3.12, no Linux:

```
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/gate.sh
```

O `gate.sh` confere a soma dos dados, monta o banco, exporta os CSVs, roda os testes e compara os
números. É o mesmo comando que roda no GitHub.

Para ver o dbt falhar de propósito:

```
dbt build --profiles-dir . --vars '{canary: true}'
```

## O que os testes provam

- 22 testes do dbt: chaves únicas, campos preenchidos, datas dentro de 2011 e 2012 e a soma de
  usuários casuais e cadastrados igual ao total.
- 18 testes do verificador: ele recusa valor alterado, linha repetida ou faltando, coluna a mais, tipo
  errado no banco, link simbólico e arquivo especial que faria a leitura travar.

## Limites

- **Nunca foi aberto no Power BI Desktop.** Os CSVs de `powerbi_input/` são gerados pelo próprio
  DuckDB. Falta exportar uma planilha real de um painel e passar pelo verificador.
- O verificador confia em `data/day.csv`. Se a fonte, o banco e os CSVs forem alterados do mesmo jeito,
  ele não percebe.
- Só foi testado no Linux.
- Os dados são de 2011 e 2012 e contam viagens por dia. Não dizem quantas pessoas pedalaram nem provam
  que o clima causou a diferença.

Se for montar o painel: importe os cinco CSVs como UTF-8, com as chaves como texto e `viagens` como
inteiro, sem criar relacionamento entre eles. Exporte cada tabela com o mesmo nome e as mesmas colunas
para uma pasta `exports` e rode:

```
python scripts/check_numbers.py --db bikes.duckdb --exports exports
```

## Dados

Fanaee-T, H. (2013). *Bike Sharing* [conjunto de dados]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5W894

`day.csv` foi extraído sem alteração do
[arquivo original](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip), baixado em
09/11/2026. O ZIP não está aqui; a soma SHA-256 dele é
`b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401`. As cinco agregações são deste
projeto. Os dados usam a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Os autores pedem também esta citação: Fanaee-T, H.; Gama, J. (2013). *Event labeling combining ensemble
detectors and background knowledge*. Progress in Artificial Intelligence.
https://doi.org/10.1007/s13748-013-0040-3

## Licença

Código em MIT, no arquivo `LICENSE`. Os dados seguem a licença deles, acima.
