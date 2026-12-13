"""MACRO-3: is the carry-level state (policy-rate differential) regime-conditional on global risk (VIX)?

PRE-REGISTERED before running (motivated by the MACRO-1 2026 observation -- disclosed -- and by carry-crash-risk theory:
Brunnermeier-Nagel-Pedersen 2008, Lustig-Roussanov-Verdelhan 2011):
  Condition: VIX at t-1 (prior close, never revised) below (CALM) / above (STRESS) its EXPANDING median since 2010 (causal).
  Expected: signed carry return POSITIVE in CALM, ZERO-or-NEGATIVE in STRESS. Horizons 20 and 60 trading days (as MACRO-1).
  Same statistic as MACRO-1 (mean over 28 pairs of sign(level)*fwd relative return; block bootstrap).
  Blocks dev 2015-2020, val 2021-2025-06, oos 2025-07..2026-09. No thresholds searched (median split fixed)."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True).ffill()
vix = pd.read_csv(r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vixcls.csv')
vix.columns = ['date', 'v']
vix['date'] = pd.to_datetime(vix['date'])
vix = pd.to_numeric(vix.set_index('date')['v'], errors='coerce').dropna()
vix = vix[vix.index >= '2010-01-01']
vmed = vix.expanding(250).median()
lvl = {c: -np.log(ecb[c]) for c in ecb.columns}
lvl['EUR'] = pd.Series(0.0, index=ecb.index)
lvl = pd.DataFrame(lvl)
cur = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
idx = lvl.dropna().index
idx = idx[(idx >= '2015-01-01') & (idx <= '2026-09-18')]
polb = pol.reindex(idx, method='ffill')[cur]
pairs = list(itertools.combinations(cur, 2))
REL = {(x, y): (lvl[x] - lvl[y]).reindex(idx).values for x, y in pairs}
dates = idx[63::5]
# state of risk at t-1
v1 = vix.reindex(idx, method='ffill').shift(1)
m1 = vmed.reindex(idx, method='ffill').shift(1)
stress = (v1 > m1)


def run(h):
    rows = []
    for d in dates:
        i = idx.get_loc(d)
        if i + h >= len(idx) or not np.isfinite(v1.loc[d]):
            continue
        vals = []
        for x, y in pairs:
            st = polb.loc[d, x] - polb.loc[d, y]
            if abs(st) < 1e-9:
                continue
            vals.append(np.sign(st) * (REL[(x, y)][i + h] - REL[(x, y)][i]))
        if vals:
            rows.append((d, np.mean(vals), np.mean(np.array(vals) > 0), bool(stress.loc[d])))
    return pd.DataFrame(rows, columns=['d', 'signed', 'hit', 'stress']).set_index('d')


out = []
for h in [20, 60]:
    r = run(h)
    for blk, lo, hi in [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-09-30')]:
        for reg, flag in [('CALM', False), ('STRESS', True)]:
            s = r.loc[lo:hi]
            s = s[s['stress'] == flag]
            if len(s) < 8:
                print(h, blk, reg, 'n=%d too few' % len(s))
                continue
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(3, h // 5 + 1), n_bootstrap=3000)
            print(h, blk, reg, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % s['hit'].mean(), 'p=%.3f' % res.p_value, flush=True)
            out.append((h, blk, reg, len(s), s['signed'].mean(), s['hit'].mean(), res.p_value))
    # per-year, CALM only
    c = r[~r['stress']]
    g = c.groupby(c.index.year)['signed'].agg(['mean', 'count'])
    print('CALM per-year h=%d:' % h, ' | '.join('%d:%+.4f(n%d)' % (y, row['mean'], row['count']) for y, row in g.iterrows()))
    c = r[r['stress']]
    g = c.groupby(c.index.year)['signed'].agg(['mean', 'count'])
    print('STRESS per-year h=%d:' % h, ' | '.join('%d:%+.4f(n%d)' % (y, row['mean'], row['count']) for y, row in g.iterrows()))
pd.DataFrame(out, columns=['h', 'block', 'regime', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro3_carry_risk_regime_results.csv'), index=False)
