"""BIS policy rates (daily) and real effective exchange rates (monthly, broad) for the widened universe (direct stats.bis.org SDMX)."""
import os, io, time, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental', 'wide')
AREA = {'US': 'USD', 'XM': 'EUR', 'GB': 'GBP', 'JP': 'JPY', 'CH': 'CHF', 'CA': 'CAD', 'AU': 'AUD', 'NZ': 'NZD', 'NO': 'NOK', 'SE': 'SEK',
        'PL': 'PLN', 'CZ': 'CZK', 'HU': 'HUF', 'RO': 'RON', 'TR': 'TRY', 'ZA': 'ZAR', 'MX': 'MXN', 'BR': 'BRL', 'IN': 'INR', 'ID': 'IDR',
        'KR': 'KRW', 'MY': 'MYR', 'PH': 'PHP', 'SG': 'SGD', 'TH': 'THB', 'IL': 'ILS'}


def get(u, tries=5):
    for k in range(tries):
        try:
            r = requests.get(u, timeout=120)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(4)
    return None


r = get('https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.' + '+'.join(AREA) + '?format=csv&startPeriod=1998-06-01')
df = pd.read_csv(io.StringIO(r.text), low_memory=False)
df = df[df['REF_AREA'].isin(AREA)]
df['cur'] = df['REF_AREA'].map(AREA)
df['TIME_PERIOD'] = pd.to_datetime(df['TIME_PERIOD'])
w = df.pivot_table(index='TIME_PERIOD', columns='cur', values='OBS_VALUE', aggfunc='last').sort_index()
w.to_csv(os.path.join(OUT, 'bis_policy_wide_daily.csv'))
print('POLICY coverage:')
for c in w:
    x = w[c].dropna()
    print('  %s n=%d %s..%s last=%.2f' % (c, len(x), x.index.min().date(), x.index.max().date(), x.iloc[-1]))
print('missing policy rate:', [c for c in AREA.values() if c not in w.columns])

for basket in ['B', 'N']:
    r = get('https://stats.bis.org/api/v2/data/dataflow/BIS/WS_EER/1.0/M.R.' + basket + '.' + '+'.join(AREA) + '?format=csv&startPeriod=1999-01')
    if r is None:
        print('REER', basket, 'FAILED'); continue
    d = pd.read_csv(io.StringIO(r.text), low_memory=False)
    d['cur'] = d['REF_AREA'].map(AREA)
    d['d'] = pd.PeriodIndex(d['TIME_PERIOD'], freq='M').to_timestamp('M')
    ww = d.pivot_table(index='d', columns='cur', values='OBS_VALUE', aggfunc='last').sort_index()
    ww.to_csv(os.path.join(OUT, 'bis_reer_%s_monthly.csv' % ('broad' if basket == 'B' else 'narrow')))
    print('REER', basket, 'currencies:', sorted(ww.columns), 'first', ww.index.min().date(), 'last', ww.index.max().date())
