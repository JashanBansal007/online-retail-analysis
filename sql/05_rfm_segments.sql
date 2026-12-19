-- Recency, frequency, monetary scoring, then named segments.
-- Scores are quintiles: 5 is the best fifth of customers on that measure.
WITH snapshot AS (
    SELECT max(invoice_date) + INTERVAL 1 DAY AS as_of FROM sales
),
customer_value AS (
    SELECT
        customer_id,
        date_diff('day', max(invoice_date), (SELECT as_of FROM snapshot)) AS recency_days,
        count(DISTINCT invoice) AS orders,
        sum(quantity * price) AS revenue
    FROM sales
    GROUP BY 1
),
scored AS (
    SELECT
        customer_id, recency_days, orders, revenue,
        ntile(5) OVER (ORDER BY recency_days DESC) AS r_score,
        ntile(5) OVER (ORDER BY orders) AS f_score,
        ntile(5) OVER (ORDER BY revenue) AS m_score
    FROM customer_value
),
segmented AS (
    SELECT
        *,
        CASE WHEN r_score >= 4 AND f_score >= 4 THEN '1. Champions'
             WHEN r_score >= 3 AND f_score >= 3 THEN '2. Loyal'
             WHEN r_score >= 4 AND f_score <= 2 THEN '3. New or one-off'
             WHEN r_score <= 2 AND f_score >= 3 THEN '4. At risk'
             WHEN r_score <= 2 AND f_score <= 2 THEN '5. Lost'
             ELSE '6. Occasional' END AS segment
    FROM scored
)
SELECT
    segment,
    count(*) AS customers,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_of_customers_pct,
    round(avg(recency_days), 0) AS avg_days_since_last_order,
    round(avg(orders), 1) AS avg_orders,
    round(sum(revenue), 0) AS revenue,
    round(100.0 * sum(revenue) / sum(sum(revenue)) OVER (), 1) AS share_of_revenue_pct,
    round(avg(revenue), 0) AS avg_revenue_per_customer
FROM segmented
GROUP BY 1
ORDER BY 1;
