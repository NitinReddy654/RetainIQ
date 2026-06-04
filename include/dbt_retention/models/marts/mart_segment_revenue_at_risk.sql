-- mart_segment_revenue_at_risk.sql
SELECT
    segment,
    COUNT(DISTINCT customer_id) AS customers_at_risk,
    SUM(monthly_revenue_at_risk) AS total_monthly_revenue_at_risk,
    SUM(annual_revenue_at_risk) AS total_annual_revenue_at_risk,
    AVG(churn_probability) AS avg_churn_probability,
    AVG(health_score) AS avg_health_score
FROM {{ ref('mart_revenue_at_risk') }}
WHERE risk_category IN ('Medium', 'High', 'Critical')
GROUP BY segment
ORDER BY total_monthly_revenue_at_risk DESC
