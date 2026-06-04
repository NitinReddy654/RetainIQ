-- feat_subscription_history.sql
SELECT
    customer_id,
    COUNT(*) AS subscription_count,
    MAX(mrr_amount) AS peak_mrr,
    MIN(mrr_amount) AS min_mrr,
    MAX(mrr_amount) - MIN(mrr_amount) AS mrr_expansion,
    MAX(CASE WHEN status = 'active' THEN mrr_amount END) AS current_mrr,
    MAX(start_date) AS latest_subscription_start,
    MAX(end_date) AS latest_subscription_end,
    MAX(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS has_cancelled_subscription
FROM {{ ref('stg_subscriptions') }}
GROUP BY customer_id
