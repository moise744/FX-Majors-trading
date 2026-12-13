"""Fetch raw Dukascopy tick files (.bi5) for the UTC hours containing 08:30 New York and the hour after, on every US 08:30
release day (claims, NFP, CPI) 2015-2023, for EURUSD and USDJPY. Polite: 1 request at a time, long backoff on refusal,
resumable (skips existing files). Discovery data only (2024+ not fetched). Stored raw under data/ticks/<SYM>/YYYY-MM-DD_HH.bi5"""
import os, sys, time, subprocess
import pandas as pd
sys.path.insert(0, 'downloader')
from dukascopy import build_tick_url
days = set()
days |= set(pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).vintage_date.dt.normalize())
for f in ('data/econ_calendar/nfp_release_dates.csv', 'data/econ_calendar/cpi_release_dates.csv'):
    days |= set(pd.to_datetime(pd.read_csv(f).iloc[:, 0]).dt.normalize())
days = sorted(d for d in days if pd.Timestamp('2015-01-01') <= d <= pd.Timestamp('2023-12-31'))
jobs = []
for d in days:
    h = pd.Timestamp(f'{d.date()} 08:30').tz_localize('America/New_York').tz_convert('UTC').hour
    for sym in ('EURUSD', 'USDJPY'):
        jobs.append((sym, d.date(), h))                       # only the hour containing 08:30 NY (rule exits by 08:35)
import random; random.Random(7).shuffle(jobs)           # balanced partial samples across years/pairs (prereg addendum)
print('files needed', len(jobs), flush=True)
done = fail = 0
for sym, d, hh in jobs:
    out = f'data/ticks/{sym}/{d}_{hh:02d}.bi5'
    if os.path.exists(out): done += 1; continue
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for k in range(10):
        r = subprocess.run(['curl', '-sL', '-m', '60', '-A', 'Mozilla/5.0', '-o', out + '.part', '-w', '%{http_code}', build_tick_url(sym, d, hh)], capture_output=True, text=True)
        if r.stdout == '200': os.replace(out + '.part', out); done += 1; break
        if r.stdout == '404': open(out, 'wb').close(); done += 1; break
        time.sleep(min(600, 30 * 2 ** k))
    else: fail += 1
    if (done + fail) % 50 == 0: print(time.strftime('%H:%M'), 'done', done, 'fail', fail, flush=True)
    time.sleep(1.0)
print('finished: done', done, 'fail', fail, flush=True)
