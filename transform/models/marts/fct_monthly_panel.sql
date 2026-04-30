with effort as (
    select * from {{ ref('int_effort_indexed') }}
),
capability as (
    select * from {{ ref('int_capability_index') }}
),
components as (
    select * from {{ ref('int_capability_components') }}
)

select
    e.domain_id,
    e.month,
    e.effort_primary,
    e.effort_indexed,
    c.capability_index,
    co.capability_benchmark,
    co.capability_adoption,
    co.capability_expert,
    e.is_post_ai
from effort e
join capability c on e.domain_id = c.domain_id and e.month = c.month
join components co on e.domain_id = co.domain_id and e.month = co.month
