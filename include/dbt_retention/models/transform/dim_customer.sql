-- dim_customer.sql
SELECT
    {{ dbt_utils.generate_surrogate_key(['customer_id']) }} AS customer_key,
    customer_id,
    company_name,
    segment,
    industry,
    region,
    signup_date,
    churn_date,
    is_churned,
    subscription_status,
    current_mrr,
    DATE_DIFF(CURRENT_DATE(), signup_date, DAY) AS tenure_days
FROM {{ ref('stg_customers') }}
