import logging
import re
import sys
from datetime import datetime
import pandas as pd
from sqlalchemy import create_engine, text
from config import DATABASE_URL, EXCEL_PATH, OUTPUT_DIR

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("retailiq_pipeline.log", encoding="utf-8")]
)
log = logging.getLogger("RetailIQ")

REQUIRED = {"Invoice", "StockCode", "Description", "Quantity",
            "InvoiceDate", "Price", "Customer ID", "Country"}

def extract(path):
    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {path}")
    book = pd.ExcelFile(path)
    frames = []
    for sheet in book.sheet_names:
        sample = pd.read_excel(path, sheet_name=sheet, nrows=5)
        sample.columns = [str(c).strip() for c in sample.columns]
        if REQUIRED.issubset(set(sample.columns)):
            log.info("Reading worksheet: %s", sheet)
            df = pd.read_excel(path, sheet_name=sheet)
            df.columns = [str(c).strip() for c in df.columns]
            df["source_sheet"] = sheet
            frames.append(df)
    if not frames:
        raise ValueError(f"No worksheet found with required columns. Sheets: {book.sheet_names}")
    data = pd.concat(frames, ignore_index=True)
    data["source_row_id"] = range(1, len(data) + 1)
    log.info("Extracted %s rows from %s worksheet(s)", f"{len(data):,}", len(frames))
    return data

def transform(df):
    df = df.copy()
    df["Invoice"] = df["Invoice"].astype("string").str.strip()
    df["StockCode"] = df["StockCode"].astype("string").str.strip()
    df["Description"] = df["Description"].astype("string").str.strip()
    df["Country"] = df["Country"].astype("string").str.strip()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["Customer ID"] = pd.to_numeric(df["Customer ID"], errors="coerce").astype("Int64")

    df["invoice_is_cancelled"] = df["Invoice"].str.upper().str.startswith("C", na=False)
    df["transaction_type"] = "SALE"
    df.loc[df["Quantity"] < 0, "transaction_type"] = "RETURN"
    df.loc[df["invoice_is_cancelled"], "transaction_type"] = "CANCELLATION"
    df["line_amount"] = (df["Quantity"] * df["Price"]).round(2)

    # Exact duplicate source rows are identified and excluded from the accepted dataset.
    business_cols = ["Invoice", "StockCode", "Quantity", "InvoiceDate",
                     "Price", "Customer ID", "Country"]
    duplicate_mask = df.duplicated(subset=business_cols, keep="first")

    invalid_mask = (
        df["Invoice"].isna() | df["StockCode"].isna() |
        df["InvoiceDate"].isna() | df["Quantity"].isna() |
        df["Price"].isna() | (df["Price"] <= 0) |
        (df["Quantity"] == 0)
    )
    df["reject_reason"] = ""
    df.loc[duplicate_mask, "reject_reason"] = "Exact duplicate transaction row"
    df.loc[~duplicate_mask & invalid_mask, "reject_reason"] = "Missing/invalid required transaction field"
    rejected = df[duplicate_mask | invalid_mask].copy()
    accepted = df[~(duplicate_mask | invalid_mask)].copy()

    accepted["customer_id"] = accepted["Customer ID"].astype("string")
    accepted["customer_id"] = accepted["customer_id"].where(
        accepted["Customer ID"].notna(), None
    )
    accepted["invoice_no"] = accepted["Invoice"]
    accepted["stock_code"] = accepted["StockCode"]
    accepted["product_name"] = accepted["Description"].fillna("Unknown product")
    accepted["country"] = accepted["Country"].fillna("Unknown")
    accepted["quantity"] = accepted["Quantity"].astype("int64")
    accepted["unit_price"] = accepted["Price"].astype(float)
    accepted["gross_amount"] = accepted["line_amount"].astype(float)

    log.info("Accepted %s rows; rejected %s rows", f"{len(accepted):,}", f"{len(rejected):,}")
    return accepted, rejected, df

def load_to_postgres(accepted, rejected, source):
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL missing. Copy .env.example to .env and set password.")
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.begin() as conn:
        for schema in ["raw", "staging", "warehouse", "mart"]:
            conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))

    # Store the source extract and data-quality outputs for traceability.
    source.to_sql("retail_transactions", engine, schema="raw",
                  if_exists="replace", index=False, chunksize=1000, method="multi")
    accepted.to_sql("sales_clean", engine, schema="staging",
                    if_exists="replace", index=False, chunksize=1000, method="multi")
    rejected.to_sql("rejected_records", engine, schema="staging",
                    if_exists="replace", index=False, chunksize=1000, method="multi")

    # Build dimensions and a transaction-line fact table.
    products = accepted[["stock_code", "product_name"]].drop_duplicates("stock_code").copy()
    products = products.sort_values("stock_code").reset_index(drop=True)
    products["product_key"] = range(1, len(products) + 1)

    customers = accepted[["customer_id", "country"]].dropna(subset=["customer_id"]).drop_duplicates("customer_id")
    customers = customers.sort_values("customer_id").reset_index(drop=True)
    customers["customer_key"] = range(1, len(customers) + 1)

    countries = accepted[["country"]].drop_duplicates().sort_values("country").reset_index(drop=True)
    countries["country_key"] = range(1, len(countries) + 1)

    dates = accepted[["InvoiceDate"]].drop_duplicates().copy()
    dates["full_date"] = pd.to_datetime(dates["InvoiceDate"]).dt.date
    dates = dates[["full_date"]].drop_duplicates().sort_values("full_date").reset_index(drop=True)
    dates["date_key"] = pd.to_datetime(dates["full_date"]).dt.strftime("%Y%m%d").astype(int)
    d = pd.to_datetime(dates["full_date"])
    dates["day"] = d.dt.day
    dates["month"] = d.dt.month
    dates["month_name"] = d.dt.month_name()
    dates["quarter"] = d.dt.quarter
    dates["year"] = d.dt.year
    dates["day_name"] = d.dt.day_name()
    dates["is_weekend"] = d.dt.dayofweek >= 5

    fact = accepted[[
        "source_row_id", "invoice_no", "stock_code", "customer_id", "country",
        "InvoiceDate", "quantity", "unit_price", "gross_amount", "transaction_type"
    ]].copy()
    fact = fact.merge(products[["stock_code", "product_key"]], on="stock_code", how="left")
    fact = fact.merge(customers[["customer_id", "customer_key"]], on="customer_id", how="left")
    fact = fact.merge(countries, on="country", how="left")
    fact["date_key"] = pd.to_datetime(fact["InvoiceDate"]).dt.strftime("%Y%m%d").astype(int)
    fact["date"] = pd.to_datetime(fact["InvoiceDate"]).dt.date
    fact = fact[[
        "source_row_id", "invoice_no", "product_key", "customer_key",
        "country_key", "date_key", "date", "quantity", "unit_price",
        "gross_amount", "transaction_type"
    ]]
        # Drop reporting views before replacing their dependent warehouse tables
    with engine.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS mart.vw_monthly_sales"))
        conn.execute(text("DROP VIEW IF EXISTS mart.vw_product_performance"))
        conn.execute(text("DROP VIEW IF EXISTS mart.vw_country_performance"))
        conn.execute(text("DROP VIEW IF EXISTS mart.vw_customer_performance"))

    products.to_sql("dim_product", engine, schema="warehouse", if_exists="replace", index=False, chunksize=1000)
    customers.to_sql("dim_customer", engine, schema="warehouse", if_exists="replace", index=False, chunksize=1000)
    countries.to_sql("dim_country", engine, schema="warehouse", if_exists="replace", index=False)
    dates.to_sql("dim_date", engine, schema="warehouse", if_exists="replace", index=False)
    fact.to_sql("fact_sales", engine, schema="warehouse", if_exists="replace", index=False, chunksize=1000, method="multi")

    with engine.begin() as conn:
        conn.execute(text("""
        CREATE OR REPLACE VIEW mart.vw_monthly_sales AS
        SELECT d.year, d.month, d.month_name,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount ELSE 0 END) AS gross_sales,
               SUM(CASE WHEN f.transaction_type='RETURN' THEN ABS(f.gross_amount) ELSE 0 END) AS returns_value,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount
                        WHEN f.transaction_type='RETURN' THEN f.gross_amount ELSE 0 END) AS net_revenue,
               COUNT(DISTINCT CASE WHEN f.transaction_type='SALE' THEN f.invoice_no END) AS orders
        FROM warehouse.fact_sales f
        JOIN warehouse.dim_date d ON d.date_key=f.date_key
        GROUP BY d.year,d.month,d.month_name
        """))
        conn.execute(text("""
        CREATE OR REPLACE VIEW mart.vw_product_performance AS
        SELECT p.stock_code,p.product_name,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.quantity ELSE 0 END) AS units_sold,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount ELSE 0 END) AS gross_sales,
               SUM(CASE WHEN f.transaction_type='RETURN' THEN ABS(f.gross_amount) ELSE 0 END) AS returns_value
        FROM warehouse.fact_sales f
        JOIN warehouse.dim_product p ON p.product_key=f.product_key
        GROUP BY p.stock_code,p.product_name
        """))
        conn.execute(text("""
        CREATE OR REPLACE VIEW mart.vw_country_performance AS
        SELECT c.country,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount ELSE 0 END) AS gross_sales,
               COUNT(DISTINCT CASE WHEN f.transaction_type='SALE' THEN f.invoice_no END) AS orders,
               COUNT(DISTINCT f.customer_key) AS identifiable_customers
        FROM warehouse.fact_sales f
        JOIN warehouse.dim_country c ON c.country_key=f.country_key
        GROUP BY c.country
        """))
        conn.execute(text("""
        CREATE OR REPLACE VIEW mart.vw_customer_performance AS
        SELECT cu.customer_id,
               COUNT(DISTINCT CASE WHEN f.transaction_type='SALE' THEN f.invoice_no END) AS orders,
               SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount
                        WHEN f.transaction_type='RETURN' THEN f.gross_amount ELSE 0 END) AS net_revenue
        FROM warehouse.fact_sales f
        JOIN warehouse.dim_customer cu ON cu.customer_key=f.customer_key
        GROUP BY cu.customer_id
        """))

    # Export compact Excel workbook for business reporting/reconciliation.
    summary = pd.DataFrame({
        "Metric": ["Source rows", "Accepted rows", "Rejected rows", "Unique products",
                   "Identifiable customers", "Sale rows", "Return rows", "Cancellation rows"],
        "Value": [len(source), len(accepted), len(rejected), len(products), len(customers),
                  int((accepted.transaction_type=="SALE").sum()),
                  int((accepted.transaction_type=="RETURN").sum()),
                  int((accepted.transaction_type=="CANCELLATION").sum())]
    })
    monthly = pd.read_sql("SELECT * FROM mart.vw_monthly_sales ORDER BY year,month", engine)
    top_products = pd.read_sql("SELECT * FROM mart.vw_product_performance ORDER BY gross_sales DESC LIMIT 20", engine)
    summary.to_excel(OUTPUT_DIR / "RetailIQ_Excel_Report.xlsx", index=False, sheet_name="Summary")
    with pd.ExcelWriter(OUTPUT_DIR / "RetailIQ_Excel_Report.xlsx", engine="openpyxl", mode="a") as writer:
        monthly.to_excel(writer, index=False, sheet_name="Monthly Sales")
        top_products.to_excel(writer, index=False, sheet_name="Top Products")
        rejected.head(5000).to_excel(writer, index=False, sheet_name="Rejected Sample")

    engine.dispose()
    return len(fact), len(products), len(customers)

def main():
    start = datetime.now()
    log.info("RetailIQ pipeline started")
    source = extract(EXCEL_PATH)
    accepted, rejected, all_rows = transform(source)
    fact_rows, product_count, customer_count = load_to_postgres(accepted, rejected, source)
    log.info("Loaded %s fact rows | %s products | %s identifiable customers",
             f"{fact_rows:,}", f"{product_count:,}", f"{customer_count:,}")
    log.info("Excel report: output/RetailIQ_Excel_Report.xlsx")
    log.info("Completed in %.1f seconds", (datetime.now()-start).total_seconds())

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        log.exception("Pipeline failed: %s", exc)
        sys.exit(1)
