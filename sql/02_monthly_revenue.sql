-- Revenue, orders and customers by month.
SELECT
    strftime(date_trunc('month', invoice_date), '%Y-%m') AS month,
    count(DISTINCT invoice) AS orders,
    count(DISTINCT customer_id) AS customers,
    sum(quantity) AS units,
    round(sum(quantity * price), 0) AS revenue,
    round(sum(quantity * price) / count(DISTINCT invoice), 2) AS avg_order_value
FROM sales
GROUP BY 1
ORDER BY 1;
