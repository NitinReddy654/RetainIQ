-- fct_retention.sql
WITH monthly_activity AS (
    SELECT
        customer_id,
        FORMAT_DATE('%Y-%m', event_date) AS activity_month,
        COUNT(DISTINCT event_date) AS active_days,
        SUM(session_count) AS total_sessions
    FROM {{ ref('stg_usage_events') }}
    GROUP BY customer_id, activity_month
),
monthly_revenue AS (
    SELECT
        customer_id,
        revenue_month,
        SUM(recognized_revenue) AS monthly_revenue
    FROM {{ ref('fct_revenue') }}
    GROUP BY customer_id, revenue_month
),
customer_months AS (
    SELECT DISTINCT
        c.customer_id,
        c.customer_key,
        c.signup_date,
        c.churn_date,
        c.is_churned,
        c.current_mrr,
        m.activity_month AS snapshot_month
    FROM {{ ref('dim_customer') }} c
    CROSS JOIN (
        SELECT DISTINCT FORMAT_DATE('%Y-%m', date_key) AS activity_month
        FROM {{ ref('dim_date') }}
        WHERE date_key BETWEEN DATE '2023-01-01' AND CURRENT_DATE()
    ) m
    WHERE PARSE_DATE('%Y-%m', m.activity_month) >= DATE_TRUNC(c.signup_date, MONTH)
)
SELECT
    cm.customer_key,
    cm.customer_id,
    cm.snapshot_month,
    COALESCE(ma.active_days, 0) AS active_days,
    COALESCE(ma.total_sessions, 0) AS total_sessions,
    COALESCE(mr.monthly_revenue, 0) AS monthly_revenue,
    CASE
        WHEN cm.is_churned AND FORMAT_DATE('%Y-%m', cm.churn_date) = cm.snapshot_month THEN TRUE
        ELSE FALSE
    END AS churned_in_month,
    CASE
        WHEN cm.is_churned AND cm.snapshot_month >= FORMAT_DATE('%Y-%m', cm.churn_date) THEN FALSE
        WHEN COALESCE(ma.active_days, 0) > 0 OR COALESCE(mr.monthly_revenue, 0) > 0 THEN TRUE
        ELSE FALSE
    END AS is_active
FROM customer_months cm
LEFT JOIN monthly_activity ma
    ON cm.customer_id = ma.customer_id AND cm.snapshot_month = ma.activity_month
LEFT JOIN monthly_revenue mr
    ON cm.customer_id = mr.customer_id AND cm.snapshot_month = mr.revenue_month
