-- How much of the revenue sits with the top 1% and top 5% of customers.
WITH customer_value AS (
    SELECT customer_id, sum(quantity * price) AS revenue
    FROM sales
    GROUP BY 1
),
ranked AS (
    SELECT
        revenue,
        row_number() OVER (ORDER BY revenue DESC) AS position,
        count(*) OVER () AS total_customers
    FROM customer_value
)
SELECT
    'top 1%' AS band,
    count(*) AS customers,
    round(sum(revenue), 0) AS revenue,
    round(100.0 * sum(revenue) / (SELECT sum(revenue) FROM customer_value), 1) AS share_of_revenue_pct
FROM ranked
WHERE position <= total_customers * 0.01
UNION ALL
SELECT
    'top 5%',
    count(*),
    round(sum(revenue), 0),
    round(100.0 * sum(revenue) / (SELECT sum(revenue) FROM customer_value), 1)
FROM ranked
WHERE position <= total_customers * 0.05;
