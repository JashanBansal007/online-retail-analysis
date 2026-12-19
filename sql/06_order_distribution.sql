-- How many orders does a customer place, and where does the revenue sit?
WITH per_customer AS (
    SELECT customer_id, count(DISTINCT invoice) AS orders, sum(quantity * price) AS revenue
    FROM sales
    GROUP BY 1
),
bucketed AS (
    SELECT
        CASE WHEN orders = 1 THEN '1. one order'
             WHEN orders <= 3 THEN '2. two to three'
             WHEN orders <= 9 THEN '3. four to nine'
             ELSE '4. ten or more' END AS order_band,
        revenue
    FROM per_customer
)
SELECT
    order_band,
    count(*) AS customers,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_of_customers_pct,
    round(sum(revenue), 0) AS revenue,
    round(100.0 * sum(revenue) / sum(sum(revenue)) OVER (), 1) AS share_of_revenue_pct,
    round(avg(revenue), 0) AS avg_revenue_per_customer
FROM bucketed
GROUP BY 1
ORDER BY 1;
