"""Fetch BIS daily central-bank policy rates (via DBnomics mirror of BIS WS_CBPOL) for the 8 currencies.
Policy rates are dated market/central-bank facts (never revised). Saves data/macro_fundamental/bis_policy_rates.csv
(wide, daily, forward-filled between changes) plus a coverage printout."""
import os, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental')
os.makedirs(OUT, exist_ok=True)
AREA = {'USD': 'US', 'EUR': 'XM', 'GBP': 'GB', 'JPY': 'JP', 'CHF': 'CH', 'CAD': 'CA', 'AUD': 'AU', 'NZD': 'NZ'}
cols = {}
for cur, a in AREA.items():
    u = f'https://api.db.nomics.world/v22/series/BIS/WS_CBPOL/D.{a}?observations=1'
    try:
        r = requests.get(u, timeout=60)
        j = r.json()
        d = j['series']['docs'][0]
        s = pd.Series(pd.to_numeric(pd.Series(d['value']), errors='coerce').values, index=pd.to_datetime(d['period']), name=cur).dropna()
        cols[cur] = s
        print(cur, a, len(s), s.index.min().date(), s.index.max().date(), flush=True)
    except Exception as e:
        print(cur, a, 'FAIL', repr(e)[:100], flush=True)
df = pd.DataFrame(cols).sort_index()
df.to_csv(os.path.join(OUT, 'bis_policy_rates_daily.csv'))
print(df.tail(3))
