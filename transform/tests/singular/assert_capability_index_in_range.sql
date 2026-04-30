-- The composite κ must lie in [0, 1] on every row.
select domain_id, month, capability_index
from {{ ref('fct_monthly_panel') }}
where capability_index < 0 or capability_index > 1
