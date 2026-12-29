{% if var('canary', false) %}
select 1 as forced_failure
{% else %}
select 1 as forced_failure where 1=0
{% endif %}
