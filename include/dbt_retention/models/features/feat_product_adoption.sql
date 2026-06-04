-- feat_product_adoption.sql
SELECT
    customer_id,
    COUNT(DISTINCT product_code) AS products_adopted,
    COUNT(DISTINCT product_category) AS categories_adopted,
    SUM(feature_actions) AS total_feature_actions,
    AVG(active_minutes) AS avg_active_minutes,
    MAX(event_date) AS last_product_usage_date
FROM {{ ref('stg_usage_events') }}
GROUP BY customer_id
