"""Daily 2-year government yields from PRIMARY sources (market-priced, never revised) for USD, EUR, GBP, JPY, CAD, CHF.
US Treasury (par CMT), Bank of Canada Valet, ECB euro AAA spot curve, Bank of England (IUDSNPY nominal par 2y), Japan MoF JGB 2Y,
SNB Confederation bond 2J. AUD (RBA) and NZD are blocked/unavailable here -> not included (disclosed).
Saves data/macro_fundamental/yields_2y_daily_long.csv (percent)."""
import os, io, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental')
H = {'User-Agent': 'Mozilla/5.0'}
cols = {}

# USD
frames = []
for yr in range(1999, 2027):
    u = f'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{yr}/all?type=daily_treasury_yield_curve&field_tdr_date_value={yr}&page&_format=csv'
    try:
        d = pd.read_csv(io.StringIO(requests.get(u, timeout=60, headers=H).text))
        frames.append(d[['Date', '2 Yr']])
    except Exception as e:
        print('USD', yr, 'ERR', repr(e)[:60])
us = pd.concat(frames)
us['Date'] = pd.to_datetime(us['Date'])
cols['USD'] = us.set_index('Date')['2 Yr']

# CAD
j = requests.get('https://www.bankofcanada.ca/valet/observations/BD.CDN.2YR.DQ.YLD/json?start_date=1999-01-01', timeout=60).json()
cols['CAD'] = pd.Series({pd.Timestamp(o['d']): float(o['BD.CDN.2YR.DQ.YLD']['v']) for o in j['observations'] if 'v' in o['BD.CDN.2YR.DQ.YLD']})

# EUR
e = pd.read_csv(io.StringIO(requests.get('https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_2Y?format=csvdata&startPeriod=1999-01-01', timeout=120).text))
cols['EUR'] = e.set_index(pd.to_datetime(e['TIME_PERIOD']))['OBS_VALUE']

# GBP
t = requests.get('https://www.bankofengland.co.uk/boeapps/iadb/fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/1999&Dateto=now&SeriesCodes=IUDSNPY&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N', timeout=60, headers=H).text
g = pd.read_csv(io.StringIO(t))
g = g[g['DATE'].astype(str).str.contains(r'\d{4}$')]
cols['GBP'] = pd.Series(pd.to_numeric(g['IUDSNPY'], errors='coerce').values, index=pd.to_datetime(g['DATE'], format='%d %b %Y'))

# JPY
t = requests.get('https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv', timeout=90, headers=H).content.decode('utf-8', 'ignore')
lines = t.split('\n')[1:]
m = pd.read_csv(io.StringIO('\n'.join(lines)))
m['Date'] = pd.to_datetime(m['Date'], errors='coerce')
cols['JPY'] = pd.Series(pd.to_numeric(m['2Y'], errors='coerce').values, index=m['Date'])

# CHF
t = requests.get('https://data.snb.ch/api/cube/rendoblid/data/csv/en', timeout=90).content.decode('utf-8-sig')
s = pd.read_csv(io.StringIO('\n'.join(t.split('\n')[3:])), sep=';')
s = s[s['D0'] == '2J']
cols['CHF'] = pd.Series(pd.to_numeric(s['Value'], errors='coerce').values, index=pd.to_datetime(s['Date']))

# AUD (RBA F2 via DBnomics mirror)
try:
    j = requests.get('https://api.db.nomics.world/v22/series/RBA/F2/FCMYGBAG2D?observations=1', timeout=90).json()['series']['docs'][0]
    cols['AUD'] = pd.Series(pd.to_numeric(pd.Series(j['value']), errors='coerce').values, index=pd.to_datetime(j['period'])).dropna()
except Exception as e:
    print('AUD ERR', repr(e)[:60])
df = pd.DataFrame({k: v[~v.index.duplicated()] for k, v in cols.items()}).sort_index()
df = df[df.index >= '1999-01-01']
for c in df:
    x = df[c].dropna()
    print(c, len(x), x.index.min().date(), x.index.max().date(), 'last=%.2f' % x.iloc[-1])
df.to_csv(os.path.join(OUT, 'yields_2y_daily_long.csv'))
