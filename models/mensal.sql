select strftime(data, '%Y-%m') as mes, sum(viagens)::bigint as viagens from {{ ref('stg_bikes') }} group by 1
