select
    domain_id,
    month,
    capability_benchmark,
    capability_adoption,
    capability_expert
from {{ ref('stg_panel__monthly') }}
