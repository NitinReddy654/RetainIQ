-- dim_date.sql
WITH date_spine AS (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('2023-01-01' as date)",
        end_date="cast('2025-12-31' as date)"
    ) }}
)
SELECT
    CAST(date_day AS DATE) AS date_key,
    EXTRACT(YEAR FROM date_day) AS year,
    EXTRACT(MONTH FROM date_day) AS month,
    EXTRACT(DAY FROM date_day) AS day,
    EXTRACT(QUARTER FROM date_day) AS quarter,
    FORMAT_DATE('%Y-%m', date_day) AS year_month,
    FORMAT_DATE('%B', date_day) AS month_name
FROM date_spine
