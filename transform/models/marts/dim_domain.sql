select
    domain_id,
    name,
    description,
    primary_effort_proxy,
    capability_anchor,
    sort_order,
    target_epsilon
from {{ ref('domains') }}
