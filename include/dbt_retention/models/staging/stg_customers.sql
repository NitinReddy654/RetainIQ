-- stg_customers.sql
WITH subscription_base AS (
    SELECT
        customer_id,
        MIN(start_date) AS signup_date,
        MAX(CASE WHEN status = 'cancelled' THEN end_date END) AS churn_date
    FROM {{ ref('stg_subscriptions') }}
    GROUP BY customer_id
),
latest_subscription AS (
    SELECT
        customer_id,
        plan_tier,
        mrr_amount,
        status,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY start_date DESC) AS rn
    FROM {{ ref('stg_subscriptions') }}
)
SELECT
    sb.customer_id,
    CONCAT('RetainIQ Client ', SUBSTR(sb.customer_id, 6)) AS company_name,
    ls.plan_tier,
    ls.mrr_amount AS current_mrr,
    CASE
        WHEN ls.plan_tier = 'Enterprise' THEN 'Enterprise'
        WHEN ls.plan_tier = 'Professional' THEN 'Mid-Market'
        WHEN ls.plan_tier = 'Growth' THEN 'SMB'
        ELSE 'Startup'
    END AS segment,
    CASE
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 5) = 0 THEN 'FinTech'
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 5) = 1 THEN 'HealthTech'
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 5) = 2 THEN 'E-Commerce'
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 5) = 3 THEN 'EdTech'
        ELSE 'SaaS'
    END AS industry,
    CASE
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 4) = 0 THEN 'North America'
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 4) = 1 THEN 'Europe'
        WHEN MOD(ABS(FARM_FINGERPRINT(sb.customer_id)), 4) = 2 THEN 'APAC'
        ELSE 'LATAM'
    END AS region,
    sb.signup_date,
    sb.churn_date,
    CASE WHEN sb.churn_date IS NOT NULL THEN TRUE ELSE FALSE END AS is_churned,
    ls.status AS subscription_status
FROM subscription_base sb
LEFT JOIN latest_subscription ls
    ON sb.customer_id = ls.customer_id AND ls.rn = 1
