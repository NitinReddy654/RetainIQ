-- stg_usage_events.sql
SELECT
    event_id,
    customer_id,
    product_code,
    product_name,
    product_category,
    PARSE_DATE('%Y-%m-%d', event_date) AS event_date,
    CAST(session_count AS INT64) AS session_count,
    CAST(active_minutes AS INT64) AS active_minutes,
    CAST(feature_actions AS INT64) AS feature_actions
FROM {{ source('raw', 'raw_usage_events') }}
