# Where the revenue comes from: a two-year retail analysis

An analysis of 1.07 million invoice lines from a UK online giftware wholesaler, December 2009 to December 2011. The question: with a customer base this size, where does the money actually come from, and do customers come back?

Short answer: from very few customers, and not often enough. The top 10% of customers bring in 64% of revenue. A quarter of the customer base has bought once and never returned. The business is a wholesale Christmas business, and its revenue follows the season, not a smooth growth line.

![Monthly revenue](figures/fig1_monthly_revenue.png)

## What the data says

1. **After cleaning there are 776,577 sales lines worth £17.07 million, from 36,594 orders and 5,852 identified customers.** The average order is £466 and 287 items, which is wholesale, not consumer retail.

2. **Revenue is extremely concentrated.** The top 10% of customers, 586 accounts, account for 63.9% of revenue. The top 1%, 58 accounts, account for 31.9%. The bottom half of the customer base accounts for 6.5%.

3. **Most customers do not come back.** 27.6% of customers placed exactly one order in two years, and together they produced 3.3% of revenue. At the other end, 16.4% of customers placed ten or more orders and produced 66.6% of revenue.

![Customer concentration](figures/fig2_customer_concentration.png)

4. **Retention is not a decay curve, it is a seasonal rhythm.** On average 19.8% of a signup cohort buys again the following month, and 17.9% is still buying twelve months later. Those two numbers are close because customers who join in one November come back for the next November. The November 2010 cohort is at 25% in month 12; the October 2010 cohort is at 19% in month 12, which is October 2011.

![Cohort retention](figures/fig3_cohort_retention.png)

5. **RFM segmentation tells the same story with names on it.** "Champions", the customers who bought recently and often, are 25.3% of the base and 69.3% of revenue, averaging 15.5 orders each. The "Lost" group, 26.7% of the base, contributes 3.8%.

![RFM segments](figures/fig4_rfm_segments.png)

6. **The business is one country and one season.** The UK is 83.7% of revenue. November is the peak both years, at £1.16M in 2010 and £1.14M in 2011, roughly double an average month. A handful of wholesale accounts abroad matter more than their number suggests: three customers in Ireland placed 528 orders.

7. **Returns are steady, with a January hangover.** Cancellations are 8.9% of sales across the two years, and they spike after Christmas: 15.6% of December 2010 sales and 23.3% of January 2011 sales came back.

## The data

- **Source:** [UCI Machine Learning Repository, Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), a public dataset (CC BY 4.0) of transactions from a UK-based online retailer of giftware. It is anonymised; there is no company name, no product category taxonomy and no cost data.
- **Size:** two worksheets, 1,067,371 lines, 8 columns: invoice number, stock code, description, quantity, invoice date, unit price, customer ID, country.
- **Period:** 1 December 2009 to 9 December 2011. The last month is a part month.
- **What is missing:** cost of goods, so no margin. Marketing spend, so no customer acquisition cost. Channel, so no way to split online from wholesale orders. Cancellation reasons, so returns cannot be attributed.

## Cleaning, shown as work

The cleaning is part of the analysis, not a preprocessing step hidden in a notebook. `sql/01_cleaning_waterfall.sql` counts what each rule removes, in order.

![Cleaning waterfall](figures/fig5_cleaning_waterfall.png)

| Rule | Lines removed | Why |
| --- | --- | --- |
| Duplicate lines | 34,335 | The two worksheets overlap for the first nine days of December 2010, so the same invoice lines appear in both |
| Cancellations | 19,104 | Invoice numbers starting with `C` are returns, not sales |
| Non-positive quantity | 3,393 | Negative lines are adjustments, damages and write-offs |
| Non-positive price | 2,626 | Free items, samples and accounting entries |
| Non-product stock codes | 4,700 | Postage (`POST`, `DOT`, `C2`), manual entries (`M`), bank charges, Amazon fees, gift vouchers |
| No customer ID | 226,636 | 23% of the lines that survive the other rules cannot be tied to a customer, so they cannot enter any customer analysis |

Two decisions worth naming:

- **Duplicates are removed on the eight data columns, not on the sheet name.** Keeping the sheet name in the deduplication key would have left 22,000 duplicate lines in place, because the overlap rows differ only by which sheet they came from. This is the kind of thing that quietly inflates a revenue number.
- **Lines with no customer ID are dropped, not guessed.** They are 22.6% of the lines that survive the other rules and probably skew towards one-off and guest buyers, so every customer-level finding here describes identified customers only. Revenue totals are therefore a floor, not the retailer's full turnover.

## Method

SQL over DuckDB, one query per question, and the analysis logic lives in `sql/` rather than in Python. Python downloads the workbook, flattens the two sheets into one table, and draws the figures.

Definitions used throughout:

- **Revenue** is quantity times unit price, on cleaned lines only.
- **Order** is a distinct invoice number. A customer can have several orders in a month.
- **Customer** is a non-null customer ID. There is no other identifier in the data.
- **Cohort** is the calendar month of a customer's first purchase. Cohorts run from January 2010 to November 2010: December 2009 is excluded because the data starts there, which makes every customer look new, and later cohorts are excluded because they do not have twelve months of follow-up before the data ends.
- **RFM scores** are quintiles within the dataset, so a score of 5 means "top fifth of this customer base", not an absolute standard.

| File | What it answers |
| --- | --- |
| `sql/00_sales_view.sql` | The cleaning rules, as a view every other query reads |
| `sql/01_cleaning_waterfall.sql` | How many lines each rule removes |
| `sql/01b_non_product_codes.sql` | Which stock codes are not products, and their value |
| `sql/02_monthly_revenue.sql` | Revenue, orders, customers and average order value by month |
| `sql/03_customer_concentration.sql` | Revenue by customer decile |
| `sql/03b_top_customers.sql` | The top 1% and 5% share of revenue |
| `sql/04_cohort_retention.sql` | Retention matrix by signup cohort |
| `sql/05_rfm_segments.sql` | RFM scoring and named segments |
| `sql/06_order_distribution.sql` | Orders per customer, and where the revenue sits |
| `sql/07_country_split.sql` | Revenue by country |
| `sql/08_returns.sql` | Cancellations against sales, by month |

## What I would do next

- Split the "no customer ID" lines from the identified ones and compare their basket size. If they look like guest retail orders, the wholesale and retail sides of this business are different businesses with different economics, and they should be reported separately.
- Build a simple repeat-purchase probability model: given a customer's first order value, month and country, how likely is a second order within 90 days? With 5,852 customers there is enough data to try it.
- Add a stock-keeping analysis: which products appear in the first order of customers who go on to become Champions? That is the actionable version of the RFM finding.
- Test whether the January return spike is seasonal or product-specific by looking at which stock codes come back.

## How to run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run_all.py
```

`run_all.py` downloads the workbook (45 MB zip), parses both sheets into `data/retail.duckdb`, runs every query, writes results to `results/`, figures to `figures/` and the web page to `docs/`. Parsing the xlsx takes about a minute; the rest is seconds.

The findings page is published from `docs/` with GitHub Pages: https://jashanbansal007.github.io/online-retail-analysis/

## Layout

```
data/            downloaded workbook and the DuckDB file (gitignored)
sql/             one file per question, plain SQL
src/fetch.py     download the UCI workbook
src/build_db.py  parse both sheets into one table
src/report.py    run every query, save results, draw the figures
src/publish.py   build the GitHub Pages site in docs/
results/         query output as CSV, plus findings.md
figures/         the charts used in this README
docs/            the published findings page
run_all.py       the whole pipeline in order
```

## Attribution

Data: [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0. Code in this repository is MIT licensed.
