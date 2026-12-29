select estacao as estacao, sum(viagens)::bigint as viagens from {{ ref('stg_bikes') }} group by 1
