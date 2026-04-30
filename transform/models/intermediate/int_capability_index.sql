select
    domain_id,
    month,
    least(
        greatest(
            (capability_benchmark + capability_adoption + capability_expert) / 3.0,
            0.0
        ),
        1.0
    ) as capability_index
from {{ ref('int_capability_components') }}
