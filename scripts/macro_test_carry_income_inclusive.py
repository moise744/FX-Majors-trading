"""MACRO-18: the carry PREMIUM with income included (MACRO-15 was spot-only). Is there a structural return source even if spot is unpredictable?

Monthly rebalanced, 8 currencies vs EUR, long top-2 / short bottom-2 by prior-month-end policy rate (BIS), equal weight.
Return per month = spot change + interest income (rate_i - rate_EUR)/12 for each leg, minus costs:
  costs = 3bp per leg round trip when a currency enters/leaves the basket (turnover) + 0.5%/yr swap markup on gross exposure.
PRE-REGISTERED (textbook): positive total return in every era; negative skew; drawdown reported. No parameters searched.
Also a vol-scaled variant (scale to 5% annual vol using trailing 12m realised vol, capped 3x) as an engineering-only check.
Eras: 2000-07, 2008-14, 2015-20, 2021-26."""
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
spot = lvl.shift(-1) - lvl                           # next-month change vs EUR
inc = ((pol.shift(1) - pol.shift(1)['EUR'].values.reshape(-1, 1)) / 100.0 / 12.0)  # income of holding currency vs EUR funding, known at t
inc = pol.shift(1).sub(pol.shift(1)['EUR'], axis=0) / 100.0 / 12.0
rate = pol.shift(1)
prev_w = None
rows = []
for d in lvl.index:
    r = rate.loc[d].dropna()
    if len(r) < 8 or spot.loc[d].isna().any():
        prev_w = None
        continue
    rk = r.rank(method='first')
    w = pd.Series(0.0, index=CUR)
    w[rk.nlargest(2).index] = 0.5
    w[rk.nsmallest(2).index] = -0.5
    sp = (w * spot.loc[d]).sum()
    ic = (w * inc.loc[d]).sum()
    turn = (w - prev_w).abs().sum() if prev_w is not None else w.abs().sum()
    cost = turn * 0.0003 / 2 + 0.005 / 12 * w.abs().sum()
    rows.append((d, sp, ic, sp + ic - cost, turn))
    prev_w = w
R = pd.DataFrame(rows, columns=['d', 'spot', 'income', 'net', 'turn']).set_index('d')
ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31'), ('ALL', '2000-01-01', '2026-12-31')]


def stats_(x):
    t = x.mean() / (x.std() / np.sqrt(len(x)))
    eq = x.cumsum()
    dd = (eq - eq.cummax()).min()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f hit=%.2f maxDD=%.1f%% skew=%+.2f' % (x.mean() * 100, t, x.mean() / x.std() * np.sqrt(12), (x > 0).mean(), dd * 100, x.skew())


for nm, lo, hi in ERAS:
    s = R.loc[lo:hi]
    print(nm, 'n=%d' % len(s))
    print('   spot   ', stats_(s['spot']))
    print('   income mean %+.2f%%/m' % (s['income'].mean() * 100))
    print('   net    ', stats_(s['net']))
# vol-scaled net
vol = R['net'].rolling(12).std().shift(1) * np.sqrt(12)
sc = (0.05 / vol).clip(upper=3.0)
V = (R['net'] * sc).dropna()
print('vol-scaled (5% target, cap 3x), ERAS:')
for nm, lo, hi in ERAS:
    s = V.loc[lo:hi]
    if len(s) > 12:
        print('  ', nm, stats_(s))
print('worst 5 months (net):', R['net'].nsmallest(5).round(4).to_dict())
