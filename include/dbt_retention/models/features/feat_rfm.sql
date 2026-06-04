-- feat_rfm.sql
WITH customer_activity AS (
    SELECT
        customer_id,
        MAX(event_date) AS last_usage_date,
        COUNT(DISTINCT event_date) AS usage_frequency_days,
        SUM(session_count) AS total_sessions
    FROM {{ ref('stg_usage_events') }}
    GROUP BY customer_id
),
customer_revenue AS (
    SELECT
        customer_id,
        SUM(CASE WHEN payment_status = 'success' THEN amount_usd ELSE 0 END) AS total_revenue,
        AVG(CASE WHEN payment_status = 'success' THEN amount_usd END) AS avg_transaction_value
    FROM {{ ref('stg_transactions') }}
    GROUP BY customer_id
)
SELECT
    c.customer_id,
    DATE_DIFF(CURRENT_DATE(), COALESCE(a.last_usage_date, c.signup_date), DAY) AS recency_days,
    COALESCE(a.usage_frequency_days, 0) AS frequency_days,
    COALESCE(r.total_revenue, 0) AS monetary_value,
    COALESCE(a.total_sessions, 0) AS total_sessions,
    COALESCE(r.avg_transaction_value, 0) AS avg_transaction_value
FROM {{ ref('stg_customers') }} c
LEFT JOIN customer_activity a ON c.customer_id = a.customer_id
LEFT JOIN customer_revenue r ON c.customer_id = r.customer_id
