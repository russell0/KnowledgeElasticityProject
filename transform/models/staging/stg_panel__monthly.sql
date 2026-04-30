with raw as (
    select
        domain_id,
        month,
        effort_primary,
        effort_indexed,
        effort_secondary_a,
        effort_secondary_b,
        capability_index,
        capability_benchmark,
        capability_adoption,
        capability_expert,
        is_post_ai
    from {{ source('synthetic_panel', 'mart_monthly_panel') }}
)

select * from raw
