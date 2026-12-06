-- SQL Server (T-SQL). Import customer_transactions.csv into dbo.customer_transactions
-- using matching column names, DATE for transaction_date and DECIMAL for monetary fields.
-- Synthetic data; each row represents one transaction.

-- 1. Business KPIs
SELECT COUNT(*) AS transactions, COUNT(DISTINCT customer_id) AS customers,
       SUM(net_sales_usd) AS revenue_usd, AVG(net_sales_usd) AS avg_transaction_usd
FROM dbo.customer_transactions;

-- 2. Monthly revenue and month-over-month growth
WITH monthly AS (
    SELECT DATEFROMPARTS(YEAR(transaction_date), MONTH(transaction_date), 1) AS sales_month,
           SUM(net_sales_usd) AS revenue_usd
    FROM dbo.customer_transactions
    GROUP BY DATEFROMPARTS(YEAR(transaction_date), MONTH(transaction_date), 1)
), trends AS (
    SELECT *, LAG(revenue_usd) OVER (ORDER BY sales_month) AS previous_revenue
    FROM monthly
)
SELECT *, ROUND(100.0 * (revenue_usd - previous_revenue) / NULLIF(previous_revenue, 0), 2) AS growth_pct
FROM trends ORDER BY sales_month;

-- 3. Product category ranking
WITH categories AS (
    SELECT product_category, SUM(net_sales_usd) AS revenue_usd, SUM(quantity) AS units_sold
    FROM dbo.customer_transactions GROUP BY product_category
)
SELECT *, DENSE_RANK() OVER (ORDER BY revenue_usd DESC) AS revenue_rank
FROM categories ORDER BY revenue_rank;

-- 4. Top 20 customers by revenue
SELECT TOP (20) customer_id, COUNT(*) AS transactions, SUM(net_sales_usd) AS revenue_usd
FROM dbo.customer_transactions GROUP BY customer_id
ORDER BY revenue_usd DESC, customer_id;

-- 5. Sales channel performance
SELECT sales_channel, COUNT(*) AS transactions, SUM(net_sales_usd) AS revenue_usd,
       AVG(net_sales_usd) AS avg_transaction_usd
FROM dbo.customer_transactions GROUP BY sales_channel ORDER BY revenue_usd DESC;

-- 6. Repeat customer rate
WITH customers AS (
    SELECT customer_id, COUNT(*) AS transactions
    FROM dbo.customer_transactions GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN transactions > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0 * SUM(CASE WHEN transactions > 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS repeat_customer_pct
FROM customers;
