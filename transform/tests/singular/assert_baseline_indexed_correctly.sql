-- Pre-AI baseline period mean of effort_indexed should be ~100 per domain.
with mean_baseline as (
    select domain_id, avg(effort_indexed) as m
    from {{ ref('fct_monthly_panel') }}
    where month <= date '2022-10-01'
    group by domain_id
)
select domain_id, m
from mean_baseline
where abs(m - 100.0) > 1.0
