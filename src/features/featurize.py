"""Feature engineering: TEV, EV/EBITDA, investment dummy, price/ebitda growth proxies.
Saves outputs/features_for_gmm.csv for use in GMM.
"""
from pathlib import Path
import pandas as pd, numpy as np
DATA_DIR = Path('data')
PRICES_DIR = DATA_DIR / 'prices'
FUND_DIR = DATA_DIR / 'fundamentals'
OUT_DIR = Path('outputs'); OUT_DIR.mkdir(parents=True, exist_ok=True)

def _read_price(sym):
    p = PRICES_DIR / f'{sym}.parquet'
    if not p.exists():
        return None
    return pd.read_parquet(p)

def _read_fund(sym):
    p = FUND_DIR / f'{sym}_yf.parquet'
    if not p.exists():
        return None
    try:
        return pd.read_parquet(p).iloc[0].to_dict()
    except:
        return None

def build_features_for_all(symbols=None, resample='M'):
    symbols = symbols or [p.stem for p in PRICES_DIR.glob('*.parquet')]
    rows = []
    for sym in symbols:
        df = _read_price(sym)
        if df is None or df.shape[0] < 60:
            continue
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        elif 'date' in df.columns:
            df['Date'] = pd.to_datetime(df['date'])
        else:
            continue
        df = df.sort_values('Date').reset_index(drop=True)
        df['close'] = df['Close'].astype(float)
        df['ret_1d'] = df['close'].pct_change()
        df['mom_6m'] = df['close'].pct_change(126)
        df['mom_12m'] = df['close'].pct_change(252)
        df['vol_63d'] = df['ret_1d'].rolling(63).std()
        df['ret_fwd_252'] = df['close'].shift(-252) / df['close'] - 1
        df = df.set_index('Date')
        monthly = df.resample(resample).last().dropna()
        if monthly.shape[0] < 24:
            continue
        fund = _read_fund(sym) or {}
        marketCap = fund.get('marketCap') or fund.get('market_cap') or None
        totalDebt = fund.get('totalDebt') or fund.get('total_debt') or None
        totalCash = fund.get('totalCash') or fund.get('total_cash') or None
        ebitda = fund.get('ebitda') or None
        totalRevenue = fund.get('totalRevenue') or None
        # TEV approx
        tev = None
        try:
            if marketCap is not None:
                tev = float(marketCap)
                if totalDebt: tev += float(totalDebt)
                if totalCash: tev -= float(totalCash)
        except: tev = None
        monthly['tev'] = tev
        monthly['ev_ebitda'] = np.nan
        if tev is not None and ebitda not in (None,0):
            try: monthly['ev_ebitda'] = tev/float(ebitda)
            except: monthly['ev_ebitda'] = np.nan
        monthly['ebitda_margin'] = np.nan
        if ebitda not in (None,0) and totalRevenue:
            try: monthly['ebitda_margin'] = float(ebitda)/float(totalRevenue)
            except: monthly['ebitda_margin'] = np.nan
        monthly['log_size'] = np.log(marketCap) if marketCap else np.nan
        monthly = monthly.reset_index()
        monthly['price_yoy'] = monthly['close']/monthly['close'].shift(12) - 1
        # ebitda_yoy placeholder if time-series of ebitda available in fundamentals - left as NaN otherwise
        monthly['ebitda_yoy'] = np.nan
        monthly['inv_dummy'] = ((monthly['price_yoy'] > monthly['ebitda_yoy']).astype(int)).fillna(0)
        rows.append(monthly[['Date','symbol','close','ret_fwd_252','mom_6m','mom_12m','vol_63d','tev','ev_ebitda','ebitda_margin','log_size','price_yoy','ebitda_yoy','inv_dummy']].assign(symbol=sym))
    if not rows:
        print('No symbols processed. Ensure price files exist in data/prices.')
        return None
    panel = pd.concat(rows, ignore_index=True)
    panel.to_csv(OUT_DIR / 'features_for_gmm.csv', index=False)
    print('Saved outputs/features_for_gmm.csv')
    return panel
