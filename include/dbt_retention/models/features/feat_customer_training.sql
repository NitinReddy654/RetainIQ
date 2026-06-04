-- feat_customer_training.sql
SELECT
    c.customer_id,
    c.segment,
    c.industry,
    c.region,
    c.is_churned,
    c.current_mrr,
    c.subscription_status,
    r.recency_days,
    r.frequency_days,
    r.monetary_value,
    r.total_sessions,
    e.avg_weekly_sessions,
    e.avg_weekly_active_minutes,
    COALESCE(e.session_trend_pct, 0) AS session_trend_pct,
    s.subscription_count,
    s.peak_mrr,
    s.mrr_expansion,
    s.has_cancelled_subscription,
    p.products_adopted,
    p.categories_adopted,
    p.total_feature_actions,
    p.avg_active_minutes,
    COALESCE(sp.total_tickets, 0) AS total_tickets,
    COALESCE(sp.high_priority_tickets, 0) AS high_priority_tickets,
    COALESCE(sp.avg_satisfaction_score, 3) AS avg_satisfaction_score,
    DATE_DIFF(CURRENT_DATE(), c.signup_date, DAY) AS tenure_days
FROM {{ ref('stg_customers') }} c
LEFT JOIN {{ ref('feat_rfm') }} r ON c.customer_id = r.customer_id
LEFT JOIN {{ ref('feat_engagement_trend') }} e ON c.customer_id = e.customer_id
LEFT JOIN {{ ref('feat_subscription_history') }} s ON c.customer_id = s.customer_id
LEFT JOIN {{ ref('feat_product_adoption') }} p ON c.customer_id = p.customer_id
LEFT JOIN {{ ref('feat_support_engagement') }} sp ON c.customer_id = sp.customer_id
