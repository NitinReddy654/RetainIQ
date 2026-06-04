-- mart_revenue_at_risk.sql
SELECT
    rar.customer_id,
    dc.company_name,
    dc.segment,
    dc.industry,
    dc.region,
    rar.current_mrr,
    rar.churn_probability,
    rar.risk_category,
    rar.health_score,
    rar.health_segment,
    rar.monthly_revenue_at_risk,
    rar.annual_revenue_at_risk,
    rar.calculated_at
FROM {{ source('ml', 'revenue_at_risk') }} rar
LEFT JOIN {{ ref('dim_customer') }} dc ON rar.customer_id = dc.customer_id
