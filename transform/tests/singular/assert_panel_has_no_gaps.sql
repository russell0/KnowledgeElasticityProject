-- Each domain has a row for every month from min to max in the panel.
with bounds as (
    select min(month) as min_m, max(month) as max_m
    from {{ ref('fct_monthly_panel') }}
),
expected as (
    select d.domain_id, m.month
    from {{ ref('dim_domain') }} d
    cross join (
        select unnest(generate_series(
            (select min_m from bounds),
            (select max_m from bounds),
            interval 1 month
        ))::date as month
    ) m
),
missing as (
    select e.domain_id, e.month
    from expected e
    left join {{ ref('fct_monthly_panel') }} p
        on p.domain_id = e.domain_id and p.month = e.month
    where p.month is null
)
select * from missing
