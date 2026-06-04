-- feat_engagement_trend.sql
WITH weekly_usage AS (
    SELECT
        customer_id,
        DATE_TRUNC(event_date, WEEK) AS usage_week,
        SUM(session_count) AS weekly_sessions,
        SUM(active_minutes) AS weekly_active_minutes
    FROM {{ ref('stg_usage_events') }}
    GROUP BY customer_id, usage_week
),
trend AS (
    SELECT
        customer_id,
        usage_week,
        weekly_sessions,
        weekly_active_minutes,
        LAG(weekly_sessions) OVER (PARTITION BY customer_id ORDER BY usage_week) AS prior_week_sessions
    FROM weekly_usage
)
SELECT
    customer_id,
    AVG(weekly_sessions) AS avg_weekly_sessions,
    AVG(weekly_active_minutes) AS avg_weekly_active_minutes,
    AVG(SAFE_DIVIDE(weekly_sessions - prior_week_sessions, NULLIF(prior_week_sessions, 0))) AS session_trend_pct,
    MAX(usage_week) AS latest_usage_week
FROM trend
GROUP BY customer_id
