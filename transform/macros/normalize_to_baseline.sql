{% macro normalize_to_baseline(value_col, group_col, date_col, baseline_end='2022-10-01') %}
    100.0 * {{ value_col }} / avg({{ value_col }}) over (
        partition by {{ group_col }}
        order by case when {{ date_col }} <= date '{{ baseline_end }}' then 0 else 1 end
        rows between unbounded preceding and current row
    )
{% endmacro %}
