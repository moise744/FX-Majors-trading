"""Fetch non-US policy/short/long rate + CPI series from FRED (fredgraph csv) for the 8-currency
fundamental state. Market-priced rates are never revised; CPI is rarely revised. Saves raw CSVs
under data/macro_fundamental/fred/ and prints a coverage table. Retries with timeouts."""
import os, sys, time, io
import requests
import pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental', 'fred')
os.makedirs(OUT, exist_ok=True)
CC = {'EUR': 'EZ', 'GBP': 'GB', 'JPY': 'JP', 'CHF': 'CH', 'CAD': 'CA', 'AUD': 'AU', 'NZD': 'NZ'}
SERIES = {}
for cur, c in CC.items():
    SERIES[f'{cur}_short_rate'] = f'IRSTCI01{c}M156N'   # immediate rate (call money / policy proxy)
    SERIES[f'{cur}_3m_rate'] = f'IR3TIB01{c}M156N'
    SERIES[f'{cur}_10y'] = f'IRLTLT01{c}M156N'
    SERIES[f'{cur}_cpi'] = f'CPALTT01{c}M659N'          # CPI yoy growth
SERIES.update({'EUR_ecb_depo': 'ECBDFR', 'GBP_sonia': 'IUDSOIA', 'USD_fedfunds': 'DFF',
               'USD_2y': 'DGS2', 'USD_10y': 'DGS10'})


def fetch(sid, tries=3):
    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}'
    for k in range(tries):
        try:
            r = requests.get(url, timeout=25, headers={'User-Agent': 'Mozilla/5.0'})
            if r.status_code == 200 and r.text.startswith('observation_date') or r.text.startswith('DATE'):
                return pd.read_csv(io.StringIO(r.text))
        except Exception as e:  # noqa
            err = repr(e)[:80]
        time.sleep(2)
    return None


rows = []
for name, sid in SERIES.items():
    df = fetch(sid)
    if df is None or len(df) < 5:
        rows.append((name, sid, 'FAIL', '', '', 0))
        continue
    df.to_csv(os.path.join(OUT, f'{sid}.csv'), index=False)
    d = df.iloc[:, 0]
    rows.append((name, sid, 'ok', d.iloc[0], d.iloc[-1], len(df)))
    print(rows[-1], flush=True)
print('\n'.join(str(r) for r in rows if r[2] != 'ok'))
pd.DataFrame(rows, columns=['name', 'sid', 'status', 'first', 'last', 'n']).to_csv(
    os.path.join(OUT, '_coverage.csv'), index=False)
