-- dim_subscription.sql
SELECT
    {{ dbt_utils.generate_surrogate_key(['subscription_id']) }} AS subscription_key,
    subscription_id,
    customer_id,
    plan_tier,
    billing_cycle,
    mrr_amount,
    status,
    start_date,
    end_date,
    auto_renew
FROM {{ ref('stg_subscriptions') }}
