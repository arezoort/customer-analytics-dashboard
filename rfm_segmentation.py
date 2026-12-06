"""Segment synthetic retail customers using relative RFM scores."""
from pathlib import Path
from math import ceil
import pandas as pd


def main():
    root = Path(__file__).resolve().parent
    source = root / 'outputs' / 'cleaned_transactions.csv'
    if not source.exists():
        raise FileNotFoundError('Run clean_and_explore.py first.')
    df = pd.read_csv(source, parse_dates=['transaction_date'])
    reference_date = df.transaction_date.max().normalize() + pd.Timedelta(days=1)
    rfm = df.groupby('customer_id').agg(
        recency=('transaction_date', lambda x: (reference_date - x.max()).days),
        frequency=('transaction_id', 'nunique'),
        monetary=('net_sales_usd', 'sum'),
    )
    # Percentile scores preserve ties; higher scores always indicate better value.
    for metric, ascending in [('recency', False), ('frequency', True), ('monetary', True)]:
        rfm[metric[0].upper() + '_score'] = (rfm[metric].rank(pct=True, ascending=ascending) * 5).apply(ceil).astype(int)
    def segment(row):
        r, f, m = row.R_score, row.F_score, row.M_score
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'
        if r <= 2 and (f >= 4 or m >= 4):
            return 'At Risk'
        if r <= 2 and f <= 2:
            return 'Inactive'
        if f >= 4 and r >= 3:
            return 'Loyal'
        if r >= 4 and f <= 2:
            return 'Promising'
        return 'Regular'
    rfm['segment'] = rfm.apply(segment, axis=1)
    rfm['monetary'] = rfm.monetary.round(2)
    summary = rfm.groupby('segment').agg(customers=('monetary', 'size'), revenue_usd=('monetary', 'sum')).round(2)
    summary['customer_share_pct'] = (100 * summary.customers / len(rfm)).round(2)
    assert summary.customers.sum() == df.customer_id.nunique()
    assert abs(summary.revenue_usd.sum() - df.net_sales_usd.sum()) < 0.01
    rfm.to_csv(root / 'outputs' / 'customer_rfm.csv')
    summary.to_csv(root / 'outputs' / 'rfm_summary.csv')
    print(f'Reference date: {reference_date.date()}')
    print(summary.to_string())


if __name__ == '__main__':
    main()
