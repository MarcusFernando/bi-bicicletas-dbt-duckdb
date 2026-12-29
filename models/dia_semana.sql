select dia_semana as dia_semana, sum(viagens)::bigint as viagens from {{ ref('stg_bikes') }} group by 1
