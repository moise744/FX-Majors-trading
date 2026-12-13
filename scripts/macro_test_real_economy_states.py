"""MACRO-4: real-economy states (inflation, labour, valuation) vs relative FX returns. OECD MEI via DBnomics.

PIT: CPI yoy (rarely revised) and unemployment (SA, small revisions -- disclosed) are published ~1-2 months after the
reference month. Every state at month-end t uses data for months <= t-2 ONLY (conservative lag, quarterly NZ ffilled).
PRE-REGISTERED expected signs (sign(state)*fwd relative return, mean over 28 pairs; +/- means expected sign):
  INF   cpi_yoy(X)-cpi_yoy(Y)                        + (hawkish path, Taylor-rule)          h=1,3,6
  UNE   -(unemp(X)-unemp(Y))                         + (tighter labour -> hawkish)          h=1,3,6
  UNEd  -(6m change in unemp diff)                   + (improving labour)                   h=1,3,6
  PPP   -(36m real appreciation of X vs Y)           + (overvalued mean-reverts)            h=6,12 (slow; PPP puzzle: expect weak)
        real appreciation = 36m change of nominal log(X/Y) - sum of last 3 annual relative CPI yoy (approx)
Dev 2015-2020, val 2021-2023-12 (MEI ends ~2024-01). No thresholds or subsets searched."""
import os, sys, itertools
import numpy as np, pandas as pd, requests

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

CC = {'USD': 'USA', 'EUR': 'DEU', 'GBP': 'GBR', 'JPY': 'JPN', 'CHF': 'CHE', 'CAD': 'CAN', 'AUD': 'AUS', 'NZD': 'NZL'}
CACHE = os.path.join(ROOT, 'data', 'macro_fundamental', 'oecd_mei_real_monthly.csv')


def fetch(cc, code, freq):
    u = f'https://api.db.nomics.world/v22/series/OECD/MEI/{cc}.{code}.{freq}?observations=1'
    d = requests.get(u, timeout=60).json()['series']['docs'][0]
    per = d['period']
    v = pd.to_numeric(pd.Series(d['value']), errors='coerce').values
    if freq.endswith('Q'):
        ix = pd.PeriodIndex(per, freq='Q').to_timestamp('M')
    else:
        ix = pd.PeriodIndex(per, freq='M').to_timestamp('M')
    return pd.Series(v, index=ix).dropna()


if not os.path.exists(CACHE):
    cols = {}
    for cur, cc in CC.items():
        for code, nm, fr in [('CPALTT01', 'cpi', 'GY'), ('LRHUTTTT', 'une', 'STSA')]:
            s = None
            for f in [f'{fr}.M', f'{fr}.Q']:
                try:
                    s = fetch(cc, code, f)
                    print(cur, nm, f, s.index.max().date(), flush=True)
                    break
                except Exception:
                    continue
            if s is None:
                print(cur, nm, 'FAIL', flush=True)
                continue
            cols[f'{cur}_{nm}'] = s.resample('M').last().ffill(limit=3)
    pd.DataFrame(cols).to_csv(CACHE)
d = pd.read_csv(CACHE, index_col=0, parse_dates=True)
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
lvl = {c: -np.log(ecb[c]).resample('M').last() for c in ecb.columns}
lvl['EUR'] = pd.Series(0.0, index=lvl['USD'].index)
lvl = pd.DataFrame(lvl)
cur = [c for c in CC if f'{c}_cpi' in d.columns and f'{c}_une' in d.columns]
print('currencies:', cur)
d = d.reindex(lvl.index).shift(2)  # 2-month publication lag (ffill upstream)
pairs = list(itertools.combinations(cur, 2))
idx = lvl.index[(lvl.index >= '2015-01-31') & (lvl.index <= '2023-12-31')]
pos = {x: lvl.index.get_loc(x) for x in idx}
REL = {(a, b): (lvl[a] - lvl[b]).values for a, b in pairs}
cpi = {c: d[f'{c}_cpi'] for c in cur}
une = {c: d[f'{c}_une'] for c in cur}


def state(name, a, b, i):
    if name == 'INF':
        return cpi[a].iloc[i] - cpi[b].iloc[i]
    if name == 'UNE':
        return -(une[a].iloc[i] - une[b].iloc[i])
    if name == 'UNEd':
        return -((une[a].iloc[i] - une[b].iloc[i]) - (une[a].iloc[i - 6] - une[b].iloc[i - 6]))
    if name == 'PPP':
        rel = REL[(a, b)]
        nom = rel[i] - rel[i - 36]
        infl = sum(cpi[a].iloc[i - 12 * k] - cpi[b].iloc[i - 12 * k] for k in range(3)) / 100.0
        return -(nom - infl)
    raise ValueError


def run(name, h):
    rows = []
    for dt in idx:
        i = pos[dt]
        if i + h >= len(lvl) or i < 40:
            continue
        vals = []
        for a, b in pairs:
            st = state(name, a, b, i)
            if not np.isfinite(st) or abs(st) < 1e-9:
                continue
            r = REL[(a, b)]
            vals.append(np.sign(st) * (r[i + h] - r[i]))
        if vals:
            rows.append((dt, np.mean(vals), np.mean(np.array(vals) > 0)))
    return pd.DataFrame(rows, columns=['d', 'signed', 'hit']).set_index('d')


out = []
for name, hs in [('INF', [1, 3, 6]), ('UNE', [1, 3, 6]), ('UNEd', [1, 3, 6]), ('PPP', [6, 12])]:
    for h in hs:
        r = run(name, h)
        for blk, lo, hi in [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2023-12-31')]:
            s = r.loc[lo:hi]
            if len(s) < 10:
                print(name, h, blk, 'n=%d too few' % len(s))
                continue
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(2, h), n_bootstrap=3000)
            print(name, h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % s['hit'].mean(), 'p=%.3f' % res.p_value, flush=True)
            out.append((name, h, blk, len(s), s['signed'].mean(), s['hit'].mean(), res.p_value))
pd.DataFrame(out, columns=['state', 'h', 'block', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro4_real_economy_results.csv'), index=False)
