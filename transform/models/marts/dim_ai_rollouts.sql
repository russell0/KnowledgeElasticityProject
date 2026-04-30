select
    rollout_date,
    rollout_name
from {{ ref('ai_rollouts') }}
