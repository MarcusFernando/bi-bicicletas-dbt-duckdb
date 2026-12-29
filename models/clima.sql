select clima as clima, sum(viagens)::bigint as viagens from {{ ref('stg_bikes') }} group by 1
