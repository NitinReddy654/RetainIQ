-- stg_support_tickets.sql
SELECT
    ticket_id,
    customer_id,
    PARSE_DATE('%Y-%m-%d', created_at) AS created_at,
    category,
    priority,
    status,
    CAST(resolution_hours AS INT64) AS resolution_hours,
    CAST(satisfaction_score AS INT64) AS satisfaction_score
FROM {{ source('raw', 'raw_support_tickets') }}
