"""MACRO-2: market-priced rate-expectation states from OECD MEI monthly yields (via DBnomics), 8 currencies.

PRE-REGISTERED (before results):
  Direction  Dy(X,Y) = 3-month change in 10y yield of X minus Y.   Expected sign POSITIVE (relative yield rise -> appreciation).
  Slope      S(X,Y)  = (10y - 3m interbank) of X minus Y.           Expected sign POSITIVE (steeper curve = higher expected path).
  Horizons 1, 3, 6 months (grid). Monthly sampling (state = monthly average through month t, forward return from month-end t).
  Statistic = mean over 28 pairs of sign(state)*fwd relative return; block bootstrap. Dev 2015-01..2020-12, val 2021-01..2023-12
  (OECD MEI mirror ends ~2024-01). Currency proxies: EUR=Germany, USD/GBP/JPY/CHF/CAD/AUD/NZD national.
No weights, thresholds or subsets searched."""
import os, sys, itertools
import numpy as np, pandas as pd, requests

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

CC = {'USD': 'USA', 'EUR': 'DEU', 'GBP': 'GBR', 'JPY': 'JPN', 'CHF': 'CHE', 'CAD': 'CAN', 'AUD': 'AUS', 'NZD': 'NZL'}
CACHE = os.path.join(ROOT, 'data', 'macro_fundamental', 'oecd_mei_rates_monthly.csv')


def fetch(cc, code):
    u = f'https://api.db.nomics.world/v22/series/OECD/MEI/{cc}.{code}.ST.M?observations=1'
    d = requests.get(u, timeout=60).json()['series']['docs'][0]
    return pd.Series(pd.to_numeric(pd.Series(d['value']), errors='coerce').values,
                     index=pd.PeriodIndex(d['period'], freq='M').to_timestamp('M'))


if not os.path.exists(CACHE):
    cols = {}
    for cur, cc in CC.items():
        for code, nm in [('IRLTLT01', '10y'), ('IR3TIB01', '3m')]:
            try:
                cols[f'{cur}_{nm}'] = fetch(cc, code)
                print(cur, nm, cols[f'{cur}_{nm}'].index.max().date(), flush=True)
            except Exception as e:
                print(cur, nm, 'FAIL', repr(e)[:80], flush=True)
    pd.DataFrame(cols).to_csv(CACHE)
y = pd.read_csv(CACHE, index_col=0, parse_dates=True)
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
lvl = {c: -np.log(ecb[c]).resample('M').last() for c in ecb.columns}
lvl['EUR'] = pd.Series(0.0, index=lvl['USD'].index)
lvl = pd.DataFrame(lvl)
cur = [c for c in CC if f'{c}_10y' in y.columns and f'{c}_3m' in y.columns]
print('currencies:', cur)
idx = lvl.index[(lvl.index >= '2015-01-31') & (lvl.index <= '2023-12-31')]
y = y.reindex(lvl.index)
pairs = list(itertools.combinations(cur, 2))
REL = {(a, b): (lvl[a] - lvl[b]).values for a, b in pairs}
pos = {d: lvl.index.get_loc(d) for d in idx}
d10 = {c: y[f'{c}_10y'] - y[f'{c}_10y'].shift(3) for c in cur}
sl = {c: y[f'{c}_10y'] - y[f'{c}_3m'] for c in cur}


def run(h, name):
    rows = []
    for d in idx:
        i = pos[d]
        if i + h >= len(lvl):
            continue
        vals = []
        for a, b in pairs:
            st = (d10[a].iloc[i] - d10[b].iloc[i]) if name == 'D' else (sl[a].iloc[i] - sl[b].iloc[i])
            if not np.isfinite(st) or abs(st) < 1e-9:
                continue
            rr = REL[(a, b)]
            vals.append(np.sign(st) * (rr[i + h] - rr[i]))
        if vals:
            rows.append((d, np.mean(vals), np.mean(np.array(vals) > 0)))
    return pd.DataFrame(rows, columns=['d', 'signed', 'hit']).set_index('d')


out = []
for name in ['D', 'S']:
    for h in [1, 3, 6]:
        r = run(h, name)
        for blk, lo, hi in [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2023-12-31')]:
            s = r.loc[lo:hi]
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(2, h), n_bootstrap=3000)
            print(name, h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % s['hit'].mean(), 'p=%.3f' % res.p_value, flush=True)
            out.append((name, h, blk, len(s), s['signed'].mean(), s['hit'].mean(), res.p_value))
pd.DataFrame(out, columns=['state', 'h', 'block', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro2_yield_state_results.csv'), index=False)
