"""MACRO-32: time-series momentum (trend following, Moskowitz-Ooi-Pedersen style) in the widened universe.

PRE-REGISTERED: for each currency vs EUR each month: signal = sign of its trailing 12-month spot return (excluding the latest month, i.e. 12-1),
position = signal * (10% / trailing-12m annualised vol) capped at 3x per currency, equal-risk across currencies, gross scaled so that the average
target per currency is 1/N of a 10% risk budget; hold 1 month. Spot only (a trend rule has no carry leg here; income reported separately).
Universes: ALL 24 non-EUR, G10 only, EM only. Costs: turnover 3bp (G10) / 15bp (EM) per unit; markup ignored (trend legs are not systematically long carry).
Eras 2001-2007, 2008-2014, 2015-2020, 2021-2026, post-2010. Expectation (literature): positive Sharpe pre-2008, decaying after; naive baseline = long-only equal weight of the sign rule."""
import os
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
W = os.path.join(ROOT, 'data', 'macro_fundamental', 'wide')
fx = pd.read_csv(os.path.join(W, 'ecb_fx_wide_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(W, 'bis_policy_wide_daily.csv'), index_col=0, parse_dates=True)
G10 = ['USD', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD', 'NOK', 'SEK']
EM = ['PLN', 'CZK', 'HUF', 'RON', 'TRY', 'ZAR', 'MXN', 'BRL', 'INR', 'IDR', 'KRW', 'MYR', 'PHP', 'THB', 'ILS']
UNI = [c for c in G10 + EM if c in fx.columns]
lvl = pd.DataFrame({c: -np.log(fx[c]) for c in UNI}).resample('M').last()
spot = lvl.shift(-1) - lvl
mret = lvl.diff()
sig = np.sign(lvl.shift(1) - lvl.shift(12))
vol = mret.rolling(12).std().shift(1) * np.sqrt(12)
COST = {c: (0.0003 if c in G10 else 0.0015) for c in UNI}
inc = None


def run(members):
    mem = [c for c in members if c in UNI]
    out, pw = {}, None
    for d in lvl.index:
        s = sig.loc[d, mem]; v = vol.loc[d, mem]; f = spot.loc[d, mem]
        ok = [c for c in mem if pd.notna(s[c]) and pd.notna(v[c]) and v[c] > 0 and pd.notna(f[c])]
        if len(ok) < 5:
            pw = None; continue
        w = pd.Series(0.0, index=UNI)
        for c in ok:
            w[c] = float(np.clip(0.10 / v[c], 0, 3.0)) * s[c] / len(ok)
        prev = pw if pw is not None else pd.Series(0.0, index=UNI)
        cost = sum(abs(w[c] - prev[c]) * COST[c] for c in ok)
        out[d] = (w[ok] * f[ok]).sum() - cost
        pw = w
    return pd.Series(out)


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% n=%d' % (x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12), (eq - eq.cummax()).min() * 100, len(x))


res = {'ALL': run(UNI), 'G10': run(G10), 'EM': run(EM)}
ERAS = [('2001-2007', '2001-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31'), ('POST-2010', '2010-01-01', '2026-12-31'), ('ALL', '2001-01-01', '2026-12-31')]
for nm, lo, hi in ERAS:
    print(nm)
    for k, x in res.items():
        print('   %-4s' % k, st(x.loc[lo:hi]))
