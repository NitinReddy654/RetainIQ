-- stg_transactions.sql
SELECT
    transaction_id,
    customer_id,
    PARSE_DATE('%Y-%m-%d', transaction_date) AS transaction_date,
    CAST(amount_usd AS FLOAT64) AS amount_usd,
    payment_status,
    payment_method,
    invoice_id
FROM {{ source('raw', 'raw_transactions') }}
