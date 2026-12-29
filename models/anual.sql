select strftime(data, '%Y') as ano, sum(viagens)::bigint as viagens from {{ ref('stg_bikes') }} group by 1
