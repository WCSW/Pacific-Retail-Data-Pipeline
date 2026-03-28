USE PACIFICRETAIL_DB.AZURE_FINAL_DATA;

CREATE OR REPLACE VIEW VW_CUSTOMER_SUMMARY AS
SELECT
    o.customer_id,
    c.customer_type,
    COUNT(DISTINCT o.transaction_id) AS total_orders,
    SUM(o.total_amount) AS total_spent,
    AVG(o.total_amount) AS avg_order_value,
    MIN(o.transaction_date) AS first_purchase,
    MAX(o.transaction_date) AS last_purchase,
    DATEDIFF('DAY', MAX(o.transaction_date), CURRENT_DATE) AS recency_days
FROM PACIFICRETAIL_DB.AZURE_TL_DATA.ORDERS o
JOIN PACIFICRETAIL_DB.AZURE_TL_DATA.CUSTOMER c
    ON o.customer_id = c.customer_id
GROUP BY o.customer_id, c.customer_type;
