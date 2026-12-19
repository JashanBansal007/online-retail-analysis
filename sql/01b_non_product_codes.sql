-- What rule 5 removes: the stock codes that are not products.
SELECT
    stock_code,
    count(*) AS lines,
    round(sum(quantity * price), 0) AS value
FROM (SELECT DISTINCT invoice, stock_code, description, quantity, invoice_date, price, customer_id, country FROM retail)
WHERE invoice NOT LIKE 'C%'
  AND quantity > 0
  AND price > 0
  AND NOT regexp_matches(stock_code, '^[0-9]{5}[A-Za-z]{0,3}$')
GROUP BY 1
ORDER BY lines DESC
LIMIT 15;
