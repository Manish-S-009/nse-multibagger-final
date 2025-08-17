from pathlib import Path
import yfinance as yf
FUND_DIR = Path('data') / 'fundamentals'; FUND_DIR.mkdir(parents=True, exist_ok=True)
def fetch_fundamentals_yf(symbols, pause=0.1):
    import time, pandas as pd
    for s in symbols:
        out = FUND_DIR / f'{s}_yf.parquet'
        if out.exists(): continue
        try:
            tk = yf.Ticker(s + '.NS'); info = tk.info or {}
            keys = ['marketCap','enterpriseValue','trailingPE','priceToBook','ebitda','totalRevenue','totalAssets','totalCash','totalDebt']
            base = {k: info.get(k) for k in keys}
            pd.DataFrame([base]).to_parquet(out, index=False)
        except Exception as e:
            print('fund error', s, e)
        time.sleep(pause)
