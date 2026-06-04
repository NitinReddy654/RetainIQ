-- mart_retention_recommendations.sql
SELECT
    rr.customer_id,
    dc.company_name,
    rr.segment,
    dc.industry,
    rr.churn_probability,
    rr.customer_health_score,
    rr.revenue_at_risk,
    rr.recommendation,
    rr.recommendation_reason,
    rr.priority,
    rr.confidence_level,
    rr.estimated_revenue_recovery,
    rr.generated_at
FROM {{ source('ml', 'retention_recommendations') }} rr
LEFT JOIN {{ ref('dim_customer') }} dc
    ON rr.customer_id = dc.customer_id
