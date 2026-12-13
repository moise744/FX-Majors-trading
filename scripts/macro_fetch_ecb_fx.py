"""ECB euro reference rates (14:15 CET daily fixing) for USD,GBP,JPY,CHF,CAD,AUD,NZD via DBnomics ECB/EXR.
One consistent clock for all 8 currencies (EUR = 1). Used for daily state-vs-return tests (no spreads).
Saves data/macro_fundamental/ecb_fx_daily.csv (units of currency per 1 EUR)."""
import os, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental')
cols = {}
for c in ['USD', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']:
    u = f'https://api.db.nomics.world/v22/series/ECB/EXR/D.{c}.EUR.SP00.A?observations=1'
    try:
        d = requests.get(u, timeout=60).json()['series']['docs'][0]
        s = pd.Series(pd.to_numeric(pd.Series(d['value']), errors='coerce').values,
                      index=pd.to_datetime(d['period']), name=c).dropna()
        cols[c] = s
        print(c, len(s), s.index.min().date(), s.index.max().date(), flush=True)
    except Exception as e:
        print(c, 'FAIL', repr(e)[:100], flush=True)
df = pd.DataFrame(cols).sort_index()
df.to_csv(os.path.join(OUT, 'ecb_fx_daily.csv'))
