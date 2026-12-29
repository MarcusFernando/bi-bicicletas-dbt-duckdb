from pathlib import Path
import duckdb
p=Path(__file__).resolve().parents[1]
out=p/'powerbi_input'
out.mkdir(exist_ok=True)
con=duckdb.connect(str(p/'bikes.duckdb'),read_only=True)
for name, key in {'mensal':'mes','anual':'ano','estacao':'estacao','clima':'clima','dia_semana':'dia_semana'}.items():
    target=str(out/(name+'.csv')).replace("'", "''")
    con.execute(f"copy (select {key}, viagens from main.{name} order by 1) to '{target}' (header, delimiter ',')")
con.close()
