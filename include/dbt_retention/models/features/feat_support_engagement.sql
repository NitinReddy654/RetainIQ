-- feat_support_engagement.sql
SELECT
    customer_id,
    COUNT(*) AS total_tickets,
    COUNTIF(priority IN ('High', 'Critical')) AS high_priority_tickets,
    AVG(resolution_hours) AS avg_resolution_hours,
    AVG(satisfaction_score) AS avg_satisfaction_score,
    MAX(created_at) AS latest_ticket_date
FROM {{ ref('stg_support_tickets') }}
GROUP BY customer_id
