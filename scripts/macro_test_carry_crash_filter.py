"""MACRO-19: crash filter for the carry premium (builds on MACRO-18: income-inclusive carry, monthly, top2/bottom2 by policy rate).

PRE-REGISTERED before running:
  F(q)   : hold carry only if prior-month-end VIX <= its EXPANDING q-quantile (min 60 months of history); else flat (0 return, no income).
           Primary q=80; neighbours q=70 and q=90 all reported.
  HALF(q): half exposure instead of flat.
  Expectation: lower max drawdown and worst month with SR similar or better (VIX spikes coincide with carry unwinds).
  Baselines: unfiltered, vol-scaled (5% target, cap 3x). Post-2010 reported separately (premium erosion check).
Costs as MACRO-18: 3bp per leg on turnover + 0.5%/yr swap markup on gross exposure (filter turnover not separately charged: disclosed)."""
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
prev_w, rows = None, []
for d in lvl.index:
    r = rate.loc[d].dropna()
    if len(r) < 8 or spot.loc[d].isna().any():
        prev_w = None
        continue
    rk = r.rank(method='first')
    w = pd.Series(0.0, index=CUR)
    w[rk.nlargest(2).index] = 0.5
    w[rk.nsmallest(2).index] = -0.5
    turn = (w - prev_w).abs().sum() if prev_w is not None else w.abs().sum()
    cost = turn * 0.0003 / 2 + 0.005 / 12 * w.abs().sum()
    rows.append((d, (w * spot.loc[d]).sum() + (w * inc.loc[d]).sum() - cost))
    prev_w = w
net = pd.Series(dict(rows))
vx = pd.read_csv(r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vixcls.csv', index_col=0, parse_dates=True).iloc[:, 0]
vx = pd.to_numeric(vx, errors='coerce').dropna().resample('M').last().reindex(net.index).ffill().shift(1)


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% worst=%6.1f%% skew=%+.2f n=%d' % (
        x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12),
        (eq - eq.cummax()).min() * 100, x.min() * 100, x.skew(), len(x))


res = {'unfiltered': net}
for q in [70, 80, 90]:
    thr = vx.expanding(60).quantile(q / 100.0)
    ok = vx <= thr
    res['F(%d) flat' % q] = net.where(ok | thr.isna(), 0.0)
    res['HALF(%d)' % q] = net.where(ok | thr.isna(), net * 0.5)
vol = net.rolling(12).std().shift(1) * np.sqrt(12)
res['vol-scaled 5%'] = net * (0.05 / vol).clip(upper=3.0)
ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'),
        ('2021-2026', '2021-01-01', '2026-12-31'), ('2010-2026', '2010-01-01', '2026-12-31'), ('ALL', '2000-01-01', '2026-12-31')]
for nm, lo, hi in ERAS:
    print(nm)
    for k, x in res.items():
        print('   %-14s' % k, st(x.loc[lo:hi]))
thr = vx.expanding(60).quantile(0.8)
print('months skipped by F(80): %d of %d' % (((vx > thr) & thr.notna()).sum(), len(net)))
