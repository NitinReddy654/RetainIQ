-- mart_customer_health.sql
SELECT
    hs.customer_id,
    dc.company_name,
    dc.segment,
    dc.industry,
    dc.region,
    hs.health_score,
    hs.health_segment,
    hs.current_mrr,
    hs.scored_at
FROM {{ source('ml', 'customer_health_scores') }} hs
LEFT JOIN {{ ref('dim_customer') }} dc ON hs.customer_id = dc.customer_id
