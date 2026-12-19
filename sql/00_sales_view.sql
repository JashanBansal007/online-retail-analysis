-- The analysis table. Every rule below removes lines for a stated reason, and
-- sql/01_cleaning_waterfall.sql counts how many each rule removes.
CREATE OR REPLACE VIEW sales AS
WITH deduped AS (
    -- The two workbook sheets overlap: both cover the first days of December 2010,
    -- so the same line can appear in each with a different source_sheet. Deduplicate
    -- on the eight data columns, not on the sheet name.
    SELECT DISTINCT
        invoice, stock_code, description, quantity, invoice_date, price, customer_id, country
    FROM retail
)
SELECT *
FROM deduped
WHERE invoice NOT LIKE 'C%'                              -- cancellations and returns
  AND quantity > 0                                        -- negative lines are adjustments or returns
  AND price > 0                                           -- free items, samples, write-offs
  AND regexp_matches(stock_code, '^[0-9]{5}[A-Za-z]{0,3}$')  -- postage, discounts, bank charges, fees
  AND customer_id IS NOT NULL                             -- unidentified customers cannot be tracked
;
