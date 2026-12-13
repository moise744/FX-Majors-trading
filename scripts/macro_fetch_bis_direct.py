"""Direct BIS SDMX (stats.bis.org) daily policy rates 2015-> today for the 8 currencies (fresher than DBnomics mirror).
Overwrites data/macro_fundamental/bis_policy_rates_daily.csv (old mirror copy kept as _dbnomics.csv)."""
import os, io, shutil, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental')
AREA = {'US': 'USD', 'XM': 'EUR', 'GB': 'GBP', 'JP': 'JPY', 'CH': 'CHF', 'CA': 'CAD', 'AU': 'AUD', 'NZ': 'NZD'}
u = 'https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.' + '+'.join(AREA) + '?format=csv&startPeriod=2014-06-01'
r = requests.get(u, timeout=120)
df = pd.read_csv(io.StringIO(r.text))
df = df[df['REF_AREA'].isin(AREA)]
df['cur'] = df['REF_AREA'].map(AREA)
df['TIME_PERIOD'] = pd.to_datetime(df['TIME_PERIOD'])
w = df.pivot_table(index='TIME_PERIOD', columns='cur', values='OBS_VALUE', aggfunc='last').sort_index()
old = os.path.join(OUT, 'bis_policy_rates_daily.csv')
if os.path.exists(old):
    shutil.copy(old, os.path.join(OUT, 'bis_policy_rates_daily_dbnomics.csv'))
w.to_csv(old)
print(w.notna().sum(), w.index.min(), w.index.max())
print(w.ffill().tail(2))
