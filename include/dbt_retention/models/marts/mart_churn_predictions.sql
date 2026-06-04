-- mart_churn_predictions.sql
SELECT
    cp.customer_id,
    dc.company_name,
    dc.segment,
    dc.industry,
    dc.region,
    cp.current_mrr,
    cp.churn_probability,
    cp.risk_category,
    cp.retention_priority,
    cp.model_version,
    cp.scored_at
FROM {{ source('ml', 'churn_predictions') }} cp
LEFT JOIN {{ ref('dim_customer') }} dc ON cp.customer_id = dc.customer_id
