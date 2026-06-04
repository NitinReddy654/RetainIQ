-- stg_subscriptions.sql
SELECT
    subscription_id,
    customer_id,
    plan_tier,
    billing_cycle,
    CAST(mrr_amount AS FLOAT64) AS mrr_amount,
    status,
    PARSE_DATE('%Y-%m-%d', start_date) AS start_date,
    NULLIF(end_date, '') AS end_date_raw,
    SAFE.PARSE_DATE('%Y-%m-%d', NULLIF(end_date, '')) AS end_date,
    CAST(auto_renew AS INT64) AS auto_renew
FROM {{ source('raw', 'raw_subscriptions') }}
