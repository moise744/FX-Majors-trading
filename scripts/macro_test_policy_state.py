"""MACRO-1: monetary-policy state (dimension 4/5) vs subsequent relative FX returns, all 28 pairs of 8 currencies.

PRE-REGISTERED (before results):
  Level state   L(X,Y) = policy_rate(X) - policy_rate(Y)          expected sign: POSITIVE (carry: higher-rate currency
                                                                 outperforms; UIP-puzzle direction; Lustig et al.)
  Direction     D(X,Y) = chg63d(policy_rate X) - chg63d(policy_rate Y)  expected sign: POSITIVE (tightening vs peers ->
                                                                 appreciation; Taylor-rule/overshoot literature)
  Both signs stated ex ante; also reported reversed hypothesis symmetrically via the sign of the mean.
  Horizons: 5, 20, 60 trading days (grid, NOT chosen). Sampling: every 5th business day. Forward return of X vs Y
  (log, USD-pair-derived cross, mid=bid close; costs deferred).
  Statistic per date: mean over pairs with |state|>0 of sign(state)*fwd_ret  -> one time series; block bootstrap on it.
  Also hit rate. Dev 2015-01..2020-12, validation 2021-01..2025-06 (policy-rate data ends 2025-07 in mirror).
No weights fitted, no thresholds searched. Result is reported whatever it is."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
pol = pol.ffill()
# currency strength level vs EUR (ECB 14:15 CET fixing; higher = stronger currency); EUR = 0
lvl = {c: -np.log(ecb[c]) for c in ecb.columns}
lvl = pd.DataFrame(lvl)
lvl['EUR'] = 0.0
cur = [c for c in ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD'] if c in lvl.columns]
print('currencies with FX data:', cur)
idx = lvl.dropna().index
idx = idx[(idx >= '2015-01-01') & (idx <= '2026-09-18')]
polb = pol.reindex(idx, method='ffill')[cur]
chg = polb - polb.shift(63)
dates = idx[63::5]
pairs = list(itertools.combinations(cur, 2))
REL = {(x, y): (lvl[x] - lvl[y]).reindex(idx).values for x, y in pairs}


def run(h, name):
    rows = []
    for d in dates:
        i = idx.get_loc(d)
        if i + h >= len(idx):
            continue
        vals = []
        for x, y in pairs:
            st = (polb.loc[d, x] - polb.loc[d, y]) if name == 'L' else (chg.loc[d, x] - chg.loc[d, y])
            if not np.isfinite(st) or abs(st) < 1e-9:
                continue
            rr = REL[(x, y)]
            f = rr[i + h] - rr[i]
            vals.append(np.sign(st) * f)
        if vals:
            rows.append((d, np.mean(vals), np.mean(np.array(vals) > 0), len(vals)))
    return pd.DataFrame(rows, columns=['d', 'signed', 'hit', 'n']).set_index('d')


out = []
for name in ['L', 'D']:
    for h in [5, 20, 60]:
        r = run(h, name)
        for blk, lo, hi in [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-09-30')]:
            s = r.loc[lo:hi]
            bs = max(3, int(np.ceil(h / 5)) + 1)
            res = block_bootstrap_mean(list(s['signed'].values), block_size=bs, n_bootstrap=3000)
            print(name, h, blk, 'n=%d' % len(s), 'mean=%+.5f' % s['signed'].mean(), 'hit=%.3f' % s['hit'].mean(), res.p_value, flush=True)
            out.append((name, h, blk, len(s), s['signed'].mean(), s['hit'].mean(), res.p_value))
pd.DataFrame(out, columns=['state', 'h', 'block', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro1_policy_state_results_v2.csv'), index=False)

print('\nPER-YEAR signed mean (h=20 and h=60) -- replication check')
for name in ['L', 'D']:
    for h in [20, 60]:
        r = run(h, name)
        g = r.groupby(r.index.year)['signed'].agg(['mean', lambda x: (x > 0).mean(), 'count'])
        print(name, h, ' | '.join('%d:%+.4f(%.2f)' % (y, row['mean'], row.iloc[1]) for y, row in g.iterrows()))
