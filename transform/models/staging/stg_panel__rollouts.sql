select
    rollout_date,
    rollout_name
from {{ source('synthetic_panel', 'dim_ai_rollouts') }}
