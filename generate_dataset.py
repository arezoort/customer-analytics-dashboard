import numpy as np
import pandas as pd
from pathlib import Path

# Reproducible synthetic retail transactions; no real customer data.
rng = np.random.default_rng(42)
n = 50_000
customers = rng.integers(1, 5001, n)
categories = np.array(['Electronics','Clothing','Home','Beauty','Sports'])
cat = rng.choice(len(categories), n, p=[.20,.30,.22,.15,.13])
price = np.round(rng.lognormal(np.log(np.array([120,35,55,22,45])[cat]), .45),2)
qty = rng.choice([1,2,3,4,5], n, p=[.60,.23,.10,.05,.02])
discount = rng.choice([0,.05,.10,.15,.20], n, p=[.55,.10,.20,.10,.05])
dates = pd.Timestamp('2024-01-01') + pd.to_timedelta(rng.integers(0,731,n),unit='D')
df = pd.DataFrame({'transaction_id':np.arange(1,n+1),'customer_id':customers,'transaction_date':dates,'product_category':categories[cat],'quantity':qty,'unit_price_usd':price,'discount_rate':discount,'sales_channel':rng.choice(['Online','Store'],n,p=[.65,.35]),'net_sales_usd':np.round(price*qty*(1-discount),2)})
df.to_csv(Path(__file__).with_name('customer_transactions.csv'),index=False)
assert len(df)==n and df.transaction_id.is_unique and not df.isna().any().any()
print(df.shape, df.customer_id.nunique(), df.transaction_date.min(), df.transaction_date.max())
