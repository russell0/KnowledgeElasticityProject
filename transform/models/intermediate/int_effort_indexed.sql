with panel as (
    select * from {{ ref('stg_panel__monthly') }}
),

baseline as (
    select
        domain_id,
        avg(effort_primary) as baseline_mean
    from panel
    where month <= date '2022-10-01'
    group by domain_id
)

select
    p.domain_id,
    p.month,
    p.effort_primary,
    100.0 * p.effort_primary / b.baseline_mean as effort_indexed,
    p.is_post_ai
from panel p
join baseline b using (domain_id)
