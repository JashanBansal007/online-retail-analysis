-- Lines remaining after each cleaning rule, in the order the view applies them.
-- Cancellations carry negative value, so a value column here would rise when they
-- are removed; the count of lines is the honest way to read the waterfall.
WITH step0 AS (SELECT count(*) AS n FROM retail),
step1 AS (SELECT count(*) AS n FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail)),
step2 AS (SELECT count(*) AS n FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail) WHERE invoice NOT LIKE 'C%'),
step3 AS (SELECT count(*) AS n FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail) WHERE invoice NOT LIKE 'C%' AND quantity > 0),
step4 AS (SELECT count(*) AS n FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail) WHERE invoice NOT LIKE 'C%' AND quantity > 0 AND price > 0),
step5 AS (SELECT count(*) AS n FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail) WHERE invoice NOT LIKE 'C%' AND quantity > 0 AND price > 0 AND regexp_matches(stock_code, '^[0-9]{5}[A-Za-z]{0,3}$')),
step6 AS (SELECT count(*) AS n FROM sales),
steps AS (
    SELECT 0 AS step_order, '0. raw lines' AS step, (SELECT n FROM step0) AS lines
    UNION ALL SELECT 1, '1. duplicate lines removed', (SELECT n FROM step1)
    UNION ALL SELECT 2, '2. cancellations removed', (SELECT n FROM step2)
    UNION ALL SELECT 3, '3. non-positive quantity removed', (SELECT n FROM step3)
    UNION ALL SELECT 4, '4. non-positive price removed', (SELECT n FROM step4)
    UNION ALL SELECT 5, '5. non-product codes removed', (SELECT n FROM step5)
    UNION ALL SELECT 6, '6. no customer ID removed', (SELECT n FROM step6)
)
SELECT
    step_order,
    step,
    lines,
    lag(lines, 1, lines) OVER (ORDER BY step_order) - lines AS lines_removed,
    round(100.0 * lines / first_value(lines) OVER (ORDER BY step_order), 1) AS share_of_raw_pct
FROM steps
ORDER BY step_order;
