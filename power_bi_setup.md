# Power BI dashboard setup

Status: implementation guide; the PBIX report has not yet been built.

## Data preparation
Run `python clean_and_explore.py` and `python rfm_segmentation.py` from the repository. Import `outputs/cleaned_transactions.csv` as `Transactions` and `outputs/customer_rfm.csv` as `Customers` in Power BI Desktop. Both datasets are synthetic. Set customer_id and transaction_id to whole number, transaction_date to Date, net_sales_usd to fixed decimal, and segment to text. Create a one-to-many relationship from Customers[customer_id] to Transactions[customer_id], single direction.

Create a calculated date table:
```dax
Calendar = CALENDAR(MIN(Transactions[transaction_date]), MAX(Transactions[transaction_date]))
```
Add calculated column `YearMonth = FORMAT('Calendar'[Date], "yyyy-MM")`. Mark Calendar as date table and relate Calendar[Date] to Transactions[transaction_date] (one-to-many, single direction).

## Measures
Create each measure separately:
```dax
Total Revenue = SUM(Transactions[net_sales_usd])
Transaction Count = DISTINCTCOUNT(Transactions[transaction_id])
Active Customers = DISTINCTCOUNT(Transactions[customer_id])
Average Transaction Value = DIVIDE([Total Revenue], [Transaction Count])
Units Sold = SUM(Transactions[quantity])
Previous Month Revenue = CALCULATE([Total Revenue], DATEADD('Calendar'[Date], -1, MONTH))
MoM Growth = DIVIDE([Total Revenue] - [Previous Month Revenue], [Previous Month Revenue])
Segment Customers = COUNTROWS(Customers)
```
Format revenue and average transaction as USD, growth as percentage. Each transaction is a synthetic purchase record, not necessarily a real-world order.

## Report pages
1. Executive Overview: four KPI cards (revenue, transactions, active customers, average transaction), monthly revenue line chart (Calendar[YearMonth]), category bar chart, date and channel slicers.
2. Sales Performance: revenue by category and channel, monthly growth line chart, category/channel matrix with revenue and units sold.
3. Customer Segmentation: bar chart of Customers[segment] by Segment Customers, revenue by segment, table of customer_id, recency, frequency, monetary and segment. RFM segments describe the full dataset snapshot; do not imply that date slicers recompute RFM. Keep date slicers off this page.

## Validation
Without filters, compare revenue, transaction count and customer count against the Python outputs. Verify relationship cardinality and monthly totals. Save the finished report as `customer_analytics.pbix` and export screenshots for the README. Do not describe the report as completed until it has been built and checked in Power BI Desktop.
