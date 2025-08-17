import pandas as pd
def fetch_universe_from_csv(path='data/universe.csv'):
    df = pd.read_csv(path)
    col = None
    for c in df.columns:
        if c.strip().upper() == 'SYMBOL':
            col = c; break
    if col is None:
        raise ValueError('CSV must have SYMBOL column')
    syms = df[col].astype(str).str.strip().str.upper().tolist()
    return list(dict.fromkeys(syms))
