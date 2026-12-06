"""Validate and explore synthetic retail transactions."""
from pathlib import Path
import pandas as pd
import numpy as np


def main():
    root = Path(__file__).resolve().parent
    df = pd.read_csv(root / 'customer_transactions.csv')
    print(f'Raw rows: {len(df):,}')
    print('Missing values:', int(df.isna().sum().sum()))
    print('Exact duplicate rows:', int(df.duplicated().sum()))
    df = df.drop_duplicates().copy()
    df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
    numeric = ['transaction_id', 'customer_id', 'quantity', 'unit_price_usd', 'discount_rate', 'net_sales_usd']
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    expected = df.quantity * df.unit_price_usd * (1 - df.discount_rate)
    valid = (df.notna().all(axis=1) & (df.quantity > 0) & (df.quantity % 1 == 0)
             & (df.unit_price_usd > 0) & df.discount_rate.between(0, 1)
             & (df.transaction_id > 0) & (df.customer_id > 0)
             & np.isclose(df.net_sales_usd, expected, atol=0.005001, rtol=0))
    print('Invalid rows:', int((~valid).sum()))
    if not valid.all() or not df.transaction_id.is_unique:
        raise ValueError('Data quality checks failed; investigate before reporting.')
    print(f'Customers: {df.customer_id.nunique():,}')
    print(f'Net sales (USD): {df.net_sales_usd.sum():,.2f}')
    print(f'Average transaction (USD): {df.net_sales_usd.mean():,.2f}')
    out = root / 'outputs'
    out.mkdir(exist_ok=True)
    df.to_csv(out / 'cleaned_transactions.csv', index=False)
    for name, key in [('sales_by_category', 'product_category'), ('sales_by_channel', 'sales_channel'), ('monthly_sales', 'month')]:
        df['month'] = df.transaction_date.dt.to_period('M').astype(str)
        summary = df.groupby(key).agg(transactions=('transaction_id', 'size'), net_sales_usd=('net_sales_usd', 'sum')).round(2)
        summary.to_csv(out / f'{name}.csv')
        print(f'\n{name}:\n{summary.to_string()}')


if __name__ == '__main__':
    main()
