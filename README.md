<<<<<<< HEAD
# RetailIQ — Retail Sales Intelligence

**Version:** v1.0.0 (baseline release)

RetailIQ is an end-to-end retail analytics portfolio project demonstrating Python-based ETL, PostgreSQL data warehousing, SQL analysis, Power BI reporting assets, and Excel outputs.

> **Release scope:** v1 documents and packages the work completed so far. Known issues are recorded separately and are not represented as fixed. This is a reproducible portfolio prototype, not a deployed production system.

## Project contents

```text
RetailIQ/
├── data/                 # Instructions for obtaining the source workbook
├── docs/
│   ├── issues/            # Individually documented known issues
│   ├── KNOWN_ISSUES.md    # Consolidated issue register
│   └── PROJECT_ARCHITECTURE.md
├── output/                # Existing Excel report
├── powerbi/               # Existing PBIX and DAX measures
├── sql/                   # Analytical SQL queries
├── src/                   # Python ETL pipeline and configuration
├── .env.example           # Safe configuration template
├── .gitignore
├── CHANGELOG.md
├── requirements.txt
└── README.md
```

## Technology stack

- Python, Pandas, NumPy
- PostgreSQL, SQLAlchemy, psycopg2
- SQL (CTEs, aggregations, joins, window functions)
- Power BI and DAX
- Excel / openpyxl

## Dataset

The project uses the historical **UCI Online Retail II** dataset. The source workbook is not included in this repository; download it from [UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii) and save it as `data/online_retail_II.xlsx`.

The original execution report recorded 1,067,371 source rows, 1,027,015 accepted rows, and 40,356 rejected rows. These are results from the supplied run log/report, not a guarantee that every rerun will produce identical counts under modified inputs or code.

## Setup

### 1. Create a PostgreSQL database

Create a database named `retailiq_db` in PostgreSQL.

### 2. Configure environment variables

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set your own PostgreSQL password. **Never commit `.env` or real credentials.**

### 3. Download the dataset

Download Online Retail II from UCI and place the workbook at `data/online_retail_II.xlsx`.

### 4. Install dependencies and run

```bash
python -m venv .venv
```

Activate the environment, then:

```bash
pip install -r requirements.txt
python src/pipeline.py
```

The project was originally run on Windows. The current code imports `config` from the `src` directory when invoked as `python src/pipeline.py`.

## Pipeline overview

1. **Extract:** reads workbook sheets containing the expected Online Retail II columns and combines them.
2. **Transform:** normalizes fields, converts data types, classifies transactions, identifies duplicate rows, and separates accepted/rejected records.
3. **Load:** creates PostgreSQL schemas (`raw`, `staging`, `warehouse`, `mart`), loads source and cleaned data, builds fact/dimension tables, and creates reporting views.
4. **Report:** exports a multi-sheet Excel workbook.

## PostgreSQL model

- `raw.retail_transactions` — extracted source rows
- `staging.sales_clean` — accepted rows
- `staging.rejected_records` — rejected rows and reasons
- `warehouse.fact_sales` — transaction-line fact table
- `warehouse.dim_product`, `dim_customer`, `dim_country`, `dim_date` — dimensions
- `mart.vw_monthly_sales`, `vw_product_performance`, `vw_country_performance`, `vw_customer_performance` — reporting views

## SQL and Power BI

Run `sql/analysis_queries.sql` after a successful pipeline run. The Power BI file is in `powerbi/RetailIQ.pbix`; suggested measures are in `powerbi/measures.dax`.

The monthly sales view contains monthly distinct order counts. Do not sum distinct customer counts across months to derive period-wide unique customers. Review the known-issues register before relying on KPI totals, especially transaction classification and aggregation semantics.

## Current limitations

- The loader uses full table replacement (`if_exists="replace"`); incremental loading is not implemented.
- Return/cancellation classification requires business-rule validation; the supplied report recorded zero rows classified as `RETURN`.
- Customer dimension currently stores one country per customer based on the first retained customer-country pair.
- The run log recorded a long execution time of approximately 2,200–2,285 seconds in the supplied environment.
- Automated unit/integration tests are not included in this v1 package.
- The project does not contain inventory, supplier costs, or store-level data; it does not calculate actual profit or inventory metrics.

See [`docs/KNOWN_ISSUES.md`](docs/KNOWN_ISSUES.md) and the individual issue files in `docs/issues/`.

## Portfolio description

Describe RetailIQ as an **end-to-end retail sales analytics prototype** using Python, SQL, PostgreSQL, Power BI, and Excel. Do not claim production deployment, live ingestion, incremental loading, actual profit analysis, or inventory management.
=======
# RetailIQ
>>>>>>> 36511af995aea95e9d77dedd197ceef02e64c4e0
