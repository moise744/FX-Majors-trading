"""MACRO-22: construction of the carry premium: does a better-conceived ex-ante construction improve it (economically motivated, 3 variants only)?

PRE-REGISTERED variants (no tuning; all reported; base from MACRO-18/19):
  V0 base      : long top-2 / short bottom-2 by policy rate, equal weight.
  V1 carry/vol : rank by (policy rate - EUR rate) / trailing 12m realised vol of the currency vs EUR (ex-ante carry Sharpe), long top-2 / short bottom-2.
  V2 rank-weight: weights proportional to demeaned rank of policy rate (all 8 currencies, sum|w|=1, dollar-neutral) -- diversification.
  V3 V2 + vol targeting: V2 scaled to 5% annual vol with trailing 12m portfolio vol (cap 3x).
Income = (rate_i - rate_EUR)/12 on weight; costs = 3bp per leg turnover + 0.5%/yr swap markup on gross exposure (as MACRO-18).
Expectation: V1 and V2 improve Sharpe vs V0 (diversification/ex-ante Sharpe), V3 improves drawdown. Eras 2000-07, 2008-14, 2015-20, 2021-26, post-2010."""
import os
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
_a = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
_b = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily_dbnomics.csv'), index_col=0, parse_dates=True)
pol = _a.combine_first(_b)
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
lvl = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR}).resample('M').last()
pol = pol.ffill().resample('M').last().reindex(lvl.index).ffill()[CUR]
spot = lvl.shift(-1) - lvl
rate = pol.shift(1)
inc = rate.sub(rate['EUR'], axis=0) / 100.0 / 12.0
mret = lvl.diff()
rvol = mret.rolling(12).std().shift(1).replace(0, np.nan) * np.sqrt(12)   # ex-ante annualised vol of each currency vs EUR (EUR itself 0 -> nan)
rvol['EUR'] = rvol.drop(columns='EUR').median(axis=1)


def weights(kind, d):
    r = rate.loc[d]
    if kind == 'V0':
        rk = r.rank(method='first'); w = pd.Series(0.0, index=CUR); w[rk.nlargest(2).index] = 0.5; w[rk.nsmallest(2).index] = -0.5; return w
    if kind == 'V1':
        sc = ((r - r['EUR']) / 100.0) / rvol.loc[d]
        if sc.isna().any(): return None
        rk = sc.rank(method='first'); w = pd.Series(0.0, index=CUR); w[rk.nlargest(2).index] = 0.5; w[rk.nsmallest(2).index] = -0.5; return w
    if kind in ('V2', 'V3'):
        rk = r.rank(); w = rk - rk.mean(); return w / w.abs().sum()


res = {}
for kind in ['V0', 'V1', 'V2']:
    out, pw = {}, None
    for d in lvl.index:
        if spot.loc[d].isna().any() or rate.loc[d].isna().any():
            pw = None; continue
        w = weights(kind, d)
        if w is None:
            pw = None; continue
        turn = (w - pw).abs().sum() if pw is not None else w.abs().sum()
        out[d] = (w * spot.loc[d]).sum() + (w * inc.loc[d]).sum() - turn * 0.00015 - 0.005 / 12 * w.abs().sum()
        pw = w
    res[kind] = pd.Series(out)
vol = res['V2'].rolling(12).std().shift(1) * np.sqrt(12)
res['V3'] = res['V2'] * (0.05 / vol).clip(upper=3.0)
res['V0 vol-scaled'] = res['V0'] * (0.05 / (res['V0'].rolling(12).std().shift(1) * np.sqrt(12))).clip(upper=3.0)


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% worst=%6.1f%% n=%d' % (x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12), (eq - eq.cummax()).min() * 100, x.min() * 100, len(x))


ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'),
        ('2021-2026', '2021-01-01', '2026-12-31'), ('POST-2010', '2010-01-01', '2026-12-31'), ('ALL', '2000-01-01', '2026-12-31')]
for nm, lo, hi in ERAS:
    print(nm)
    for k, x in res.items():
        print('   %-14s' % k, st(x.loc[lo:hi]))
