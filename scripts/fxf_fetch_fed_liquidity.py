"""FXF-14 data: WALCL (FRED), TGA (Treasury DTS) and RRP (NY Fed), 2014-01..2023-12 -> data/fed_liquidity/*.csv.
Uses curl (python urllib hung on FRED before; see FX v4 DQ notes). Prints boundary checks from the pre-registration."""
import io, json, os, subprocess
import pandas as pd

OUT = 'data/fed_liquidity'
os.makedirs(OUT, exist_ok=True)


def get(u):
    r = subprocess.run(['curl', '-s', '-L', '--max-time', '180', '-A', 'Mozilla/5.0 research', u], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f'download failed: {u}')
    return r.stdout.decode()


# WALCL (weekly, Wednesday level, millions of USD)
w = pd.read_csv(io.StringIO(get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=WALCL&cosd=2014-01-01&coed=2023-12-31')))
w.columns = ['date', 'walcl']
w.to_csv(f'{OUT}/walcl.csv', index=False)
print('WALCL', len(w), w.date.min(), w.date.max())

# RRP (daily operations, dollars), yearly chunks
rows = []
for y in range(2014, 2024):
    js = json.loads(get(f'https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate={y}-01-01&endDate={y}-12-31'))
    for o in js['repo']['operations']:
        rows.append(dict(date=o['operationDate'], rrp=o.get('totalAmtAccepted', 0)))
r = pd.DataFrame(rows).groupby('date').rrp.sum().reset_index()
r.to_csv(f'{OUT}/rrp.csv', index=False)
print('RRP', len(r), r.date.min(), r.date.max())

# TGA (daily; account naming changed in 2021)
frames = []
for y in range(2014, 2024):
    u = ('https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
         f'?filter=record_date:gte:{y}-01-01,record_date:lte:{y}-12-31&page[size]=10000'
         '&fields=record_date,account_type,close_today_bal,open_today_bal')
    frames.append(pd.DataFrame(json.loads(get(u))['data']))
T = pd.concat(frames)
T.to_csv(f'{OUT}/tga_raw.csv', index=False)
print('TGA raw', len(T))
print(T.account_type.value_counts().to_string())
