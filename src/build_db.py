"""Load both sheets of the workbook into DuckDB as one line-level table.

The workbook has one sheet per year with identical columns. Parsing the xlsx is
the slow part of the pipeline (about a minute), so the database is kept once
built. Renames follow snake_case and drop the ambiguity in "Customer ID".
"""
import pathlib

import duckdb
import pandas as pd

RAW = pathlib.Path("data/raw/online_retail_II.xlsx")
DB = pathlib.Path("data/retail.duckdb")

RENAME = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def main():
    if not RAW.exists():
        raise SystemExit("no raw data: run src/fetch.py first")
    if DB.exists():
        print(f"database already built: {DB}")
        return
    print("reading both sheets, this takes about a minute")
    book = pd.ExcelFile(RAW)
    frames = []
    for sheet in book.sheet_names:
        frame = book.parse(sheet)
        frame["source_sheet"] = sheet
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True).rename(columns=RENAME)
    data["invoice_date"] = pd.to_datetime(data["invoice_date"])
    data["customer_id"] = data["customer_id"].astype("Int64")

    con = duckdb.connect(str(DB))
    con.register("raw_frame", data)
    con.execute("""
        CREATE TABLE retail AS
        SELECT
            CAST(invoice AS VARCHAR)      AS invoice,
            CAST(stock_code AS VARCHAR)   AS stock_code,
            CAST(description AS VARCHAR)  AS description,
            CAST(quantity AS BIGINT)      AS quantity,
            CAST(invoice_date AS TIMESTAMP) AS invoice_date,
            CAST(price AS DOUBLE)         AS price,
            CAST(customer_id AS BIGINT)   AS customer_id,
            CAST(country AS VARCHAR)      AS country,
            CAST(source_sheet AS VARCHAR) AS source_sheet
        FROM raw_frame
    """)
    rows, first, last = con.execute(
        "SELECT count(*), min(invoice_date), max(invoice_date) FROM retail"
    ).fetchone()
    con.close()
    print(f"built {DB}: {rows} lines, {first} to {last}")


if __name__ == "__main__":
    main()
