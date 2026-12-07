-- RetailIQ: business analysis queries
-- Run after src/pipeline.py completes.

-- 1. Monthly revenue, returns and orders
SELECT * FROM mart.vw_monthly_sales ORDER BY year, month;

-- 2. Top 10 products by gross sales
SELECT * FROM mart.vw_product_performance
ORDER BY gross_sales DESC LIMIT 10;

-- 3. Top 10 countries by sales
SELECT * FROM mart.vw_country_performance
ORDER BY gross_sales DESC LIMIT 10;

-- 4. Top 10 identifiable customers by net revenue
SELECT * FROM mart.vw_customer_performance
ORDER BY net_revenue DESC LIMIT 10;

-- 5. Return value by month
SELECT d.year, d.month, SUM(ABS(f.gross_amount)) AS return_value
FROM warehouse.fact_sales f
JOIN warehouse.dim_date d ON d.date_key=f.date_key
WHERE f.transaction_type='RETURN'
GROUP BY d.year,d.month ORDER BY d.year,d.month;

-- 6. Month-over-month sales growth
WITH m AS (
  SELECT d.year,d.month,
         SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount ELSE 0 END) revenue
  FROM warehouse.fact_sales f
  JOIN warehouse.dim_date d ON d.date_key=f.date_key
  GROUP BY d.year,d.month
), x AS (
  SELECT *, LAG(revenue) OVER(ORDER BY year,month) previous_revenue FROM m
)
SELECT year,month,revenue,previous_revenue,
       ROUND(100.0*(revenue-previous_revenue)/NULLIF(previous_revenue,0),2) growth_pct
FROM x ORDER BY year,month;

-- 7. Average order value
WITH orders AS (
  SELECT invoice_no,
         SUM(CASE WHEN transaction_type='SALE' THEN gross_amount ELSE 0 END) order_value
  FROM warehouse.fact_sales GROUP BY invoice_no
)
SELECT ROUND(AVG(order_value),2) AS average_order_value
FROM orders WHERE order_value>0;

-- 8. Sales by weekday
SELECT d.day_name,
       SUM(CASE WHEN f.transaction_type='SALE' THEN f.gross_amount ELSE 0 END) sales
FROM warehouse.fact_sales f
JOIN warehouse.dim_date d ON d.date_key=f.date_key
GROUP BY d.day_name
ORDER BY sales DESC;

-- 9. Repeat customer count
SELECT COUNT(*) AS repeat_customers
FROM (
  SELECT customer_key
  FROM warehouse.fact_sales
  WHERE customer_key IS NOT NULL AND transaction_type='SALE'
  GROUP BY customer_key
  HAVING COUNT(DISTINCT invoice_no)>1
) q;

-- 10. Transaction quality summary
SELECT transaction_type, COUNT(*) rows, SUM(gross_amount) amount
FROM warehouse.fact_sales
GROUP BY transaction_type ORDER BY transaction_type;

-- 11. Largest invoices
SELECT invoice_no, SUM(gross_amount) invoice_amount
FROM warehouse.fact_sales
WHERE transaction_type='SALE'
GROUP BY invoice_no ORDER BY invoice_amount DESC LIMIT 20;

-- 12. Product return ranking
SELECT p.stock_code,p.product_name,
       SUM(ABS(f.quantity)) returned_units
FROM warehouse.fact_sales f
JOIN warehouse.dim_product p ON p.product_key=f.product_key
WHERE f.transaction_type='RETURN'
GROUP BY p.stock_code,p.product_name
ORDER BY returned_units DESC LIMIT 20;

-- 13. Country order volume
SELECT c.country, COUNT(DISTINCT f.invoice_no) orders
FROM warehouse.fact_sales f
JOIN warehouse.dim_country c ON c.country_key=f.country_key
WHERE f.transaction_type='SALE'
GROUP BY c.country ORDER BY orders DESC;

-- 14. Customer revenue ranking
SELECT customer_id, orders, net_revenue,
       DENSE_RANK() OVER(ORDER BY net_revenue DESC) customer_rank
FROM mart.vw_customer_performance
ORDER BY customer_rank LIMIT 20;

-- 15. Rejected data quality records
SELECT reject_reason, COUNT(*) rejected_rows
FROM staging.rejected_records
GROUP BY reject_reason ORDER BY rejected_rows DESC;
