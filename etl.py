"""Superstore ETL Pipeline
"""
import pandas as pd
import sqlite3
import os
RAW_FILE = "data/superstore_raw.csv"
CLEAN_CSV_OUTPUT = "output/superstore_clean.csv"
SQLITE_DB_OUTPUT = "output/superstore.db"
TABLE_NAME = "sales"
def extract(path: str) -> pd.DataFrame:
    """Step 1: EXTRACT - read the raw CSV into a DataFrame."""
    print(f"[EXTRACT] Reading raw file: {path}")
    df = pd.read_csv(path, encoding="latin1")
    print(f"[EXTRACT] Loaded {len(df)} rows, {len(df.columns)} columns")
    return df
def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Step 2: TRANSFORM - clean and enrich the data."""
    print("[TRANSFORM] Cleaning column names...")
    # Make column names consistent: lowercase, no spaces
    df.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns]
    print("[TRANSFORM] Removing exact duplicate rows...")
    before = len(df)
    df = df.drop_duplicates()
    print(f"  -> removed {before - len(df)} duplicate rows")
    print("[TRANSFORM] Fixing date columns...")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["ship_date"] = pd.to_datetime(df["ship_date"], errors="coerce")
    print("[TRANSFORM] Dropping rows with missing critical values...")
    before = len(df)
    df = df.dropna(subset=["order_date", "sales", "profit"])
    print(f"  -> removed {before - len(df)} rows with missing key data")
    print("[TRANSFORM] Creating calculated columns...")
    # Profit margin = profit / sales (a common BI metric)
    df["profit_margin"] = (df["profit"] / df["sales"]).round(3)
    # Shipping delay in days (order -> ship)
    df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days
    # Extract useful date parts for Power BI (year, month, month name)
    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.month
    df["order_month_name"] = df["order_date"].dt.strftime("%b")
    # Flag: was this order sold at a loss?
    df["is_loss_making"] = df["profit"] < 0
    print(f"[TRANSFORM] Final shape: {df.shape[0]} rows, {df.shape[1]} columns")
    return df
def load(df: pd.DataFrame, csv_path: str, db_path: str, table_name: str) -> None:
    """Step 3: LOAD - save cleaned data to CSV and SQLite."""
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    print(f"[LOAD] Writing cleaned CSV -> {csv_path}")
    df.to_csv(csv_path, index=False)
    print(f"[LOAD] Writing to SQLite database -> {db_path} (table: {table_name})")
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
    print("[LOAD] Done.")
def run_pipeline():
    df_raw = extract(RAW_FILE)
    df_clean = transform(df_raw)
    load(df_clean, CLEAN_CSV_OUTPUT, SQLITE_DB_OUTPUT, TABLE_NAME)

    # A few quick sanity-check stats printed to console
    print("\n--- Quick Summary ---")
    print(f"Total Sales: {df_clean['sales'].sum():,.2f}")
    print(f"Total Profit: {df_clean['profit'].sum():,.2f}")
    print(f"Loss-making orders: {int(df_clean['is_loss_making'].sum())}")
    print(f"Date range: {df_clean['order_date'].min().date()} to {df_clean['order_date'].max().date()}")
if __name__ == "__main__":
    run_pipeline()
