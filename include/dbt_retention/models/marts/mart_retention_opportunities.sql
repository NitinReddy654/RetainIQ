-- mart_retention_opportunities.sql
WITH ranked AS (
    SELECT
        rar.customer_id,
        dc.company_name,
        dc.segment,
        dc.industry,
        rar.churn_probability,
        rar.risk_category,
        rar.health_score,
        rar.health_segment,
        rar.monthly_revenue_at_risk,
        rar.retention_priority,
        ft.session_trend_pct,
        ft.total_tickets,
        ft.high_priority_tickets,
        CASE
            WHEN ft.session_trend_pct < -0.20 THEN 'Rapid engagement decline'
            WHEN ft.high_priority_tickets >= 3 THEN 'Increased support volume'
            WHEN rar.health_score < 50 THEN 'Low customer health score'
            WHEN rar.churn_probability >= 0.65 THEN 'Elevated churn probability'
            ELSE 'Revenue concentration risk'
        END AS primary_reason,
        CASE
            WHEN rar.risk_category IN ('High', 'Critical') AND rar.monthly_revenue_at_risk >= 1000 THEN 'High'
            WHEN rar.risk_category IN ('Medium', 'High') THEN 'Medium'
            ELSE 'Low'
        END AS campaign_priority
    FROM {{ source('ml', 'revenue_at_risk') }} rar
    LEFT JOIN {{ ref('dim_customer') }} dc ON rar.customer_id = dc.customer_id
    LEFT JOIN {{ ref('feat_customer_training') }} ft ON rar.customer_id = ft.customer_id
)
SELECT
    customer_id,
    company_name,
    segment,
    industry,
    churn_probability,
    risk_category,
    health_score,
    health_segment,
    monthly_revenue_at_risk,
    retention_priority,
    primary_reason,
    campaign_priority,
    CONCAT(
        'Customer Segment: ', segment, ' | Reason: ', primary_reason,
        ' | Monthly Revenue at Risk: $', CAST(ROUND(monthly_revenue_at_risk, 2) AS STRING),
        ' | Priority: ', campaign_priority
    ) AS retention_recommendation
FROM ranked
WHERE risk_category IN ('Medium', 'High', 'Critical')
ORDER BY retention_priority DESC
