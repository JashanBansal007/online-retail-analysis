-- Revenue by customer decile, richest decile first.
WITH customer_value AS (
    SELECT customer_id, sum(quantity * price) AS revenue
    FROM sales
    GROUP BY 1
),
ranked AS (
    SELECT
        revenue,
        ntile(10) OVER (ORDER BY revenue DESC) AS decile,
        count(*) OVER () AS total_customers
    FROM customer_value
)
SELECT
    decile,
    count(*) AS customers,
    round(sum(revenue), 0) AS revenue,
    round(100.0 * sum(revenue) / sum(sum(revenue)) OVER (), 1) AS share_of_revenue_pct,
    round(100.0 * sum(sum(revenue)) OVER (ORDER BY decile) / sum(sum(revenue)) OVER (), 1) AS cumulative_share_pct
FROM ranked
GROUP BY 1
ORDER BY 1;
