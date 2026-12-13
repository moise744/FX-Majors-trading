"""Owner-approved charter widening (2026-09-26, AskUserQuestion): FX universe G10 + EM.
Fetch ECB euro reference rates for all available currencies, and BIS policy rates + real effective exchange rates for their economies.
Outputs: data/macro_fundamental/wide/ecb_fx_wide_daily.csv, bis_policy_wide_daily.csv, bis_reer_wide_monthly.csv, coverage.txt"""
import os, io, time, requests, pandas as pd

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'macro_fundamental', 'wide')
os.makedirs(OUT, exist_ok=True)


def get(u, tries=5, **kw):
    for k in range(tries):
        try:
            r = requests.get(u, timeout=90, **kw)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(4)
    return None


# ECB: all currencies vs EUR
r = get('https://data-api.ecb.europa.eu/service/data/EXR/D..EUR.SP00.A?format=csvdata&startPeriod=1999-01-01')
df = pd.read_csv(io.StringIO(r.text))
w = df.pivot_table(index='TIME_PERIOD', columns='CURRENCY', values='OBS_VALUE', aggfunc='last')
w.index = pd.to_datetime(w.index)
w = w.sort_index()
w.to_csv(os.path.join(OUT, 'ecb_fx_wide_daily.csv'))
cov = w.notna().sum().to_frame('n').assign(first=[w[c].dropna().index.min().date() for c in w], last=[w[c].dropna().index.max().date() for c in w])
print(cov.to_string())
cov.to_csv(os.path.join(OUT, 'ecb_coverage.csv'))
