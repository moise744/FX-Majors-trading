"""MACRO-6: terms-of-trade / commodity-exposure states (dimensions 8-9).

PRE-REGISTERED (before running):
  CAD vs USD: state = 63-day change in WTI (prior-day close; never revised).  Expected sign POSITIVE (oil up -> CAD stronger).
  AUD vs USD: state = 63-day change in copper (China-demand/base-metals proxy). Expected sign POSITIVE.
  JPY vs USD (energy importer): state = 63-day change in WTI.  Expected sign NEGATIVE (oil up -> JPY weaker).
  Forward relative return = ECB-fixing log change of the currency vs USD; horizons 20, 60 trading days; weekly sampling.
  Blocks: dev 2015-2020, val 2021-2025-06, oos 2025-07 -> 2026-09. Statistic = mean of sign(expected)*sign(state)*fwd; block bootstrap.
  Also reports the CONTEMPORANEOUS (same-window) correlation to separate lead from co-movement (lesson: lagged-vs-contemporaneous)."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

M = r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro'
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
# currency vs USD strength log level: ln(USD per cur) = ln(EURUSD... ) ; ecb columns = cur per EUR
def cur_vs_usd(c):
    return np.log(ecb['USD'] / ecb[c])


oil = pd.read_csv(os.path.join(M, 'fred_dcoilwtico.csv'), index_col=0, parse_dates=True).iloc[:, 0]
oil = pd.to_numeric(oil, errors='coerce').dropna()
oil = oil[oil > 5]  # drop the 2020 negative/near-zero print distortions in log-changes
cop = pd.read_csv(os.path.join(M, 'copper_daily_full_history.csv'), index_col=0, parse_dates=True)['close'].dropna()
idx = ecb.index[(ecb.index >= '2015-01-01')]


def chg(s, n=63):
    x = np.log(s.reindex(ecb.index, method='ffill'))
    return (x - x.shift(n)).shift(1)  # prior-day info


TESTS = [('CAD', 'oil', chg(oil), +1), ('AUD', 'copper', chg(cop), +1), ('JPY', 'oil', chg(oil), -1)]
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31')]
out = []
for cname, comm, st, sgn in TESTS:
    y = cur_vs_usd(cname)
    for h in [20, 60]:
        fwd = (y.shift(-h) - y)
        d = pd.DataFrame({'st': st, 'fwd': fwd}).loc[idx].dropna().iloc[::5]
        d['signed'] = sgn * np.sign(d['st']) * d['fwd']
        for blk, lo, hi in BL:
            s = d.loc[lo:hi]
            if len(s) < 15:
                continue
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(3, h // 5 + 1), n_bootstrap=3000)
            contemp = np.corrcoef(st.loc[s.index].values, (y - y.shift(63)).loc[s.index].values)[0, 1]
            print(cname, comm, h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % (s['signed'] > 0).mean(),
                  'p=%.3f' % res.p_value, 'contemp_corr=%+.2f' % contemp, flush=True)
            out.append((cname, comm, h, blk, len(s), s['signed'].mean(), (s['signed'] > 0).mean(), res.p_value, contemp))
pd.DataFrame(out, columns=['cur', 'comm', 'h', 'block', 'n', 'mean_signed', 'hit', 'p', 'contemp_corr']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro6_commodity_results.csv'), index=False)
