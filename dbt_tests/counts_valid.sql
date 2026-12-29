select * from {{ ref('stg_bikes') }} where viagens < 0 or casual + registered != viagens or data < date '2011-01-01' or data > date '2012-12-31'
