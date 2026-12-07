# RetailIQ — Project Architecture (v1)

## End-to-end flow

```text
UCI Online Retail II workbook
            |
            v
     Python / Pandas
       Extraction
            |
            v
   Transformation & QA
   - type conversion
   - duplicate detection
   - transaction classification
   - accepted / rejected split
            |
            v
        PostgreSQL
   +----------------------+
   | raw                  |
   | staging              |
   | warehouse            |
   | mart                 |
   +----------------------+
            |
            v
   SQL reporting views and analytical queries
            |
       +----+----+
       |         |
       v         v
    Power BI   Excel report
```

## Schema responsibilities

| Schema | Responsibility | Main objects |
|---|---|---|
| `raw` | Preserve extracted input | `retail_transactions` |
| `staging` | Store accepted and rejected records | `sales_clean`, `rejected_records` |
| `warehouse` | Analytical fact/dimension model | `fact_sales`, `dim_product`, `dim_customer`, `dim_country`, `dim_date` |
| `mart` | Business-facing reporting layer | Monthly, product, country, customer views |

## Fact and dimensions

`warehouse.fact_sales` is transaction-line grain. It contains invoice, product/customer/country/date keys, quantity, unit price, signed line amount, and transaction type. Dimension tables provide descriptive product, customer, country, and date attributes.

## ETL behavior

- Source worksheets are selected by checking for the expected column set.
- The transform stage converts dates/numeric values and identifies duplicate/invalid records.
- The load stage currently replaces raw, staging, and warehouse tables on a complete run.
- Existing mart views are explicitly dropped before replacing their dependent warehouse tables, then recreated.

## Known design caveats

See the individual issues in `docs/issues/`. In particular, the transaction classification rule and customer-country dimension behavior need business validation. The current full-refresh pattern is not an incremental production load.
