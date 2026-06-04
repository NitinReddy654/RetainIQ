-- fct_usage.sql
SELECT
    u.event_id,
    dc.customer_key,
    u.customer_id,
    dp.product_key,
    u.product_code,
    dd.date_key,
    u.event_date,
    u.session_count,
    u.active_minutes,
    u.feature_actions
FROM {{ ref('stg_usage_events') }} u
INNER JOIN {{ ref('dim_customer') }} dc ON u.customer_id = dc.customer_id
INNER JOIN {{ ref('dim_product') }} dp ON u.product_code = dp.product_code
INNER JOIN {{ ref('dim_date') }} dd ON u.event_date = dd.date_key
