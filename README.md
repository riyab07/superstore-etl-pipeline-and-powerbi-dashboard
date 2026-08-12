# Superstore Sales — Python ETL + Power BI Dashboard
An end-to-end mini data engineering project: a Python **ETL pipeline** cleans and
enriches raw retail sales data and loads it into a SQLite database, which is then
connected to **Power BI** for an interactive sales dashboard.
## Architecture
```
Raw CSV (10,800 rows)
      |
      v
Python ETL (etl.py)
  - remove duplicates
  - fix data types (dates)
  - handle missing values
  - create calculated columns (profit margin, shipping days, etc.)
      |
      v
Cleaned CSV + SQLite DB (output/)
      |
      v
Power BI Dashboard
```

## Project structure

```
superstore_etl/
  data/
    superstore_raw.csv      <- raw input data
  output/
    superstore_clean.csv    <- cleaned data (generated)
    superstore.db           <- SQLite database (generated)
  etl.py                     <- the ETL script
  requirements.txt
  README.md
```

## How to run it

1. Install dependency:
   ```
   pip install -r requirements.txt
   ```
2. Run the pipeline:
   ```
   python etl.py
   ```
3. Check `output/superstore_clean.csv` and `output/superstore.db` — both are
   ready to plug into Power BI.

## What the ETL script actually does (so you can explain it in an interview)

- **Extract**: reads the raw CSV with `pandas.read_csv`
- **Transform**:
  - standardizes column names (lowercase, underscores)
  - drops exact duplicate rows (there were 504 in the raw file)
  - converts `order_date`/`ship_date` to real datetime types
  - drops rows missing critical fields (date/sales/profit)
  - adds calculated columns: `profit_margin`, `shipping_days`, `order_year`,
    `order_month`, `order_month_name`, `is_loss_making`
- **Load**: writes the cleaned data to both a CSV (for BI tools) and a SQLite
  table (to show you can load into an actual database, not just files)

Result: 10,800 raw rows -> 9,994 clean rows (the well-known "Sample Superstore"
dataset size, confirming the cleaning logic is correct).

## Connecting to Power BI (step-by-step)

1. Open Power BI Desktop -> **Get Data** -> **Text/CSV** -> select
   `output/superstore_clean.csv` (simplest option), OR
   **Get Data** -> **SQLite database** -> select `output/superstore.db` if you
   want to show you can connect BI tools directly to a database (slightly more
   impressive in an interview).
2. Click **Load** (no transforms needed — the cleaning already happened in
   Python, which is itself a good talking point: "I do transformation in the
   pipeline, not in the BI tool").
3. Build these visuals:
   - **KPI cards**: Total Sales, Total Profit, Order Count
   - **Bar chart**: Profit by Category / Sub-Category
   - **Line chart**: Sales trend by `order_month_name`, sliced by `order_year`
   - **Map**: Sales by State
   - **Table**: Top 10 loss-making products (filter `is_loss_making = TRUE`,
     sort by profit ascending)

## Useful DAX measures to add

```DAX
Total Sales = SUM(sales[sales])

Total Profit = SUM(sales[profit])

Profit Margin % = DIVIDE([Total Profit], [Total Sales], 0)

Loss Making Orders = CALCULATE(COUNTROWS(sales), sales[is_loss_making] = TRUE)

YoY Sales Growth % =
VAR CurrentYearSales = [Total Sales]
VAR PreviousYearSales =
    CALCULATE([Total Sales], SAMEPERIODLASTYEAR(sales[order_date]))
RETURN
    DIVIDE(CurrentYearSales - PreviousYearSales, PreviousYearSales, 0)
```