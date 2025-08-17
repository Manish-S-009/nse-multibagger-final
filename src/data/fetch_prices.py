from pathlib import Path
import yfinance as yf
from joblib import Parallel, delayed
PRICES_DIR = Path('data') / 'prices'; PRICES_DIR.mkdir(parents=True, exist_ok=True)
def _download_one(sym, years=10, force=False):
    out = PRICES_DIR / f'{sym}.parquet'
    if out.exists() and not force: return out
    try:
        tk = yf.Ticker(sym + '.NS')
        df = tk.history(period=f'{years}y', interval='1d', actions=False)
        if df is None or df.empty: return None
        df.reset_index(inplace=True); df.to_parquet(out, index=False); return out
    except Exception as e:
        print('error', sym, e); return None
def batch_download(symbols, years=10, n_jobs=4, force=False):
    res = Parallel(n_jobs=n_jobs)(delayed(_download_one)(s, years, force) for s in symbols)
    return [r for r in res if r is not None]
