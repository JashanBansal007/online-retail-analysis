-- Cancellations by month, against that month's sales.
WITH cancellations AS (
    SELECT
        strftime(date_trunc('month', invoice_date), '%Y-%m') AS month,
        count(*) AS cancelled_lines,
        round(-sum(quantity * price), 0) AS cancelled_value
    FROM retail
    WHERE invoice LIKE 'C%'
    GROUP BY 1
),
monthly_sales AS (
    SELECT
        strftime(date_trunc('month', invoice_date), '%Y-%m') AS month,
        round(sum(quantity * price), 0) AS sales_value
    FROM sales
    GROUP BY 1
)
SELECT
    s.month,
    s.sales_value,
    coalesce(c.cancelled_value, 0) AS cancelled_value,
    coalesce(c.cancelled_lines, 0) AS cancelled_lines,
    round(100.0 * coalesce(c.cancelled_value, 0) / s.sales_value, 1) AS cancellations_pct_of_sales
FROM monthly_sales s
LEFT JOIN cancellations c USING (month)
ORDER BY s.month;
