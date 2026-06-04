-- mart_retention_kpis.sql
SELECT
    FORMAT_DATE('%Y-%m', CURRENT_DATE()) AS report_month,
    COUNT(DISTINCT dc.customer_id) AS total_customers,
    COUNTIF(dc.is_churned) AS churned_customers,
    SAFE_DIVIDE(COUNTIF(dc.is_churned), COUNT(DISTINCT dc.customer_id)) AS churn_rate,
    AVG(hs.health_score) AS avg_health_score,
    SUM(rar.monthly_revenue_at_risk) AS total_monthly_revenue_at_risk,
    COUNTIF(cp.risk_category IN ('High', 'Critical')) AS high_risk_customers
FROM {{ ref('dim_customer') }} dc
LEFT JOIN {{ ref('mart_customer_health') }} hs ON dc.customer_id = hs.customer_id
LEFT JOIN {{ ref('mart_churn_predictions') }} cp ON dc.customer_id = cp.customer_id
LEFT JOIN {{ ref('mart_revenue_at_risk') }} rar ON dc.customer_id = rar.customer_id
