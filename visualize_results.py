"""Create reproducible charts from synthetic retail analytics reports."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'

def load(name):
    path = OUT / name
    return pd.read_csv(path if path.exists() else ROOT / name)

def main():
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
    money = FuncFormatter(lambda x, _: f'${x/1000:,.0f}k')
    monthly = load('monthly_sales.csv').sort_values('month')
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.month, monthly.net_sales_usd, marker='o', linewidth=2)
    ax.set_xticks(range(0, len(monthly), 3), monthly.month.iloc[::3], rotation=30)
    ax.yaxis.set_major_formatter(money)
    ax.set(title='Monthly net sales', ylabel='Net sales (USD)', xlabel='Month')
    ax.grid(axis='y', alpha=.2)
    fig.tight_layout(); fig.savefig(OUT / 'monthly_sales.png', dpi=160); plt.close(fig)
    for source, field, metric, title, filename in [
        ('sales_by_category.csv','product_category','net_sales_usd','Net sales by product category','sales_by_category.png'),
        ('sales_by_channel.csv','sales_channel','net_sales_usd','Net sales by channel','sales_by_channel.png'),
        ('rfm_summary.csv','segment','customers','Customer segmentation (RFM)','customer_segments.png')]:
        df = load(source).sort_values(metric)
        fig, ax = plt.subplots(figsize=(9, 4.8))
        bars = ax.barh(df[field], df[metric])
        is_money = metric == 'net_sales_usd'
        if is_money: ax.xaxis.set_major_formatter(money)
        ax.bar_label(bars, labels=[f'${v:,.0f}' if is_money else f'{v:,}' for v in df[metric]], padding=5)
        ax.set_xlim(0, df[metric].max()*1.25)
        ax.set(title=title, xlabel='Net sales (USD)' if is_money else 'Customers')
        fig.tight_layout(); fig.savefig(OUT / filename, dpi=160); plt.close(fig)

if __name__ == '__main__':
    main()
