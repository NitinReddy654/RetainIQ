-- dim_product.sql
SELECT DISTINCT
    {{ dbt_utils.generate_surrogate_key(['product_code']) }} AS product_key,
    product_code,
    product_name,
    product_category
FROM {{ ref('stg_usage_events') }}
