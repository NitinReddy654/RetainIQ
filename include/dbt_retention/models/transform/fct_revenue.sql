-- fct_revenue.sql
SELECT
    t.transaction_id,
    dc.customer_key,
    t.customer_id,
    dd.date_key,
    t.transaction_date,
    FORMAT_DATE('%Y-%m', t.transaction_date) AS revenue_month,
    t.amount_usd,
    t.payment_status,
    t.payment_method,
    CASE WHEN t.payment_status = 'success' THEN t.amount_usd ELSE 0 END AS recognized_revenue
FROM {{ ref('stg_transactions') }} t
INNER JOIN {{ ref('dim_customer') }} dc ON t.customer_id = dc.customer_id
INNER JOIN {{ ref('dim_date') }} dd ON t.transaction_date = dd.date_key
