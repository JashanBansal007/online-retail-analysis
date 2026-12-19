-- Revenue by country, top 10.
SELECT
    country,
    count(DISTINCT customer_id) AS customers,
    count(DISTINCT invoice) AS orders,
    round(sum(quantity * price), 0) AS revenue,
    round(100.0 * sum(quantity * price) / sum(sum(quantity * price)) OVER (), 1) AS share_of_revenue_pct,
    round(sum(quantity * price) / count(DISTINCT invoice), 2) AS avg_order_value
FROM sales
GROUP BY 1
ORDER BY revenue DESC
LIMIT 10;
