-- 1. MONTHLY REVENUE TREND
SELECT
    strftime('%Y-%m', order_date) AS month,
    SUM(revenue)                  AS total_revenue,
    SUM(profit)                   AS total_profit,
    COUNT(DISTINCT order_id)      AS total_orders,
    COUNT(DISTINCT customer_id)   AS active_customers
FROM orders
WHERE status = 'Delivered'
GROUP BY 1
ORDER BY 1;

-- 2. RFM SEGMENTATION
SELECT
    customer_id,
    MAX(order_date)          AS last_purchase,
    COUNT(DISTINCT order_id) AS frequency,
    SUM(revenue)             AS monetary
FROM orders
WHERE status = 'Delivered'
GROUP BY customer_id
ORDER BY monetary DESC;

-- 3. CATEGORY PERFORMANCE
SELECT
    p.category,
    COUNT(DISTINCT o.order_id)                     AS orders,
    ROUND(SUM(o.revenue), 2)                       AS revenue,
    ROUND(SUM(o.profit), 2)                        AS profit,
    ROUND(SUM(o.profit)*100.0/SUM(o.revenue), 2)  AS margin_pct
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.status = 'Delivered'
GROUP BY p.category
ORDER BY revenue DESC;

-- 4. CUSTOMER LIFETIME VALUE
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)    AS customers,
    ROUND(AVG(sub.total_revenue), 2) AS avg_clv,
    ROUND(AVG(sub.order_count), 2)   AS avg_orders
FROM customers c
JOIN (
    SELECT customer_id,
           SUM(revenue)            AS total_revenue,
           COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE status = 'Delivered'
    GROUP BY customer_id
) sub ON c.customer_id = sub.customer_id
GROUP BY c.segment;

-- 5. RETURN RATE BY CATEGORY
SELECT
    p.category,
    COUNT(CASE WHEN o.status = 'Returned' THEN 1 END)          AS returns,
    COUNT(o.order_id)                                           AS total_orders,
    ROUND(COUNT(CASE WHEN o.status = 'Returned' THEN 1 END) 
          * 100.0 / COUNT(o.order_id), 2)                      AS return_rate_pct
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY return_rate_pct DESC;