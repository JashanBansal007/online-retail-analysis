-- Monthly retention by signup cohort: of the customers whose first purchase was
-- in month M, how many bought again in month M+k?
-- Cohorts run from January 2010 to November 2010. December 2009 is left out
-- because the data starts there, so everyone's "first" purchase is left-censored,
-- and December 2011 is left out because the data ends on the 9th.
WITH orders AS (
    SELECT customer_id, date_trunc('month', invoice_date) AS order_month
    FROM sales
    GROUP BY 1, 2
),
first_month AS (
    SELECT customer_id, min(order_month) AS cohort
    FROM orders
    GROUP BY 1
),
cohort_sizes AS (
    SELECT cohort, count(*) AS cohort_size
    FROM first_month
    WHERE cohort BETWEEN DATE '2010-01-01' AND DATE '2010-11-01'
    GROUP BY 1
),
activity AS (
    SELECT
        f.cohort,
        date_diff('month', f.cohort, o.order_month) AS month_offset,
        o.customer_id
    FROM first_month f
    JOIN orders o USING (customer_id)
    JOIN cohort_sizes s USING (cohort)
)
SELECT
    strftime(a.cohort, '%Y-%m') AS cohort,
    s.cohort_size,
    a.month_offset,
    count(DISTINCT a.customer_id) AS customers_active,
    round(100.0 * count(DISTINCT a.customer_id) / s.cohort_size, 1) AS retention_pct
FROM activity a
JOIN cohort_sizes s USING (cohort)
WHERE a.month_offset BETWEEN 0 AND 12
GROUP BY 1, 2, 3
ORDER BY 1, 3;
