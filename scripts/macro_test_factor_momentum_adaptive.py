"""MACRO-26: adaptive (walk-forward) factor allocation -- the direct answer to 'signs flip across eras'.

Factors (monthly, 8 currencies vs EUR, long top-2/short bottom-2, MACRO-15/18 definitions): CARRY (spot + income, costs), MOM 12-1, VALUE (REER 36m).
PRE-REGISTERED adaptive rules (all reported, no tuning; lookback fixed at 24 months = 2 years, the era length observed; 12 and 36 shown as neighbours):
  ON/OFF : hold a factor next month only if its trailing-L-month mean return (net) > 0 (else flat).
  SIGN   : hold +factor if trailing mean > 0, -factor if < 0 (allows fading a flipped factor).
Portfolio = equal-weight average of the factors' adaptive returns (3 sleeves), no leverage. Baselines: static equal-weight of the 3 factors and static carry alone.
Strictly walk-forward: the decision at month t uses returns through t-1 only. Eras 2000-07, 2008-14, 2015-20, 2021-26, post-2010, ALL.
Expected (prior): modest improvement over static if eras persist for years; no improvement if flips are fast/noisy."""
import os
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
_a = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
_b = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily_dbnomics.csv'), index_col=0, parse_dates=True)
pol = _a.combine_first(_b)
reer = np.log(pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_reer_narrow_monthly.csv'), index_col=0, parse_dates=True))
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
lvl = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR}).resample('M').last()
pol = pol.ffill().resample('M').last().reindex(lvl.index).ffill()[CUR]
reer = reer.reindex(lvl.index)[CUR]
fwd = lvl.shift(-1) - lvl
rate = pol.shift(1)
inc = rate.sub(rate['EUR'], axis=0) / 100.0 / 12.0
SIG = {'CARRY': rate, 'MOM': lvl.shift(1) - lvl.shift(12), 'VALUE': -(reer - reer.shift(36)).shift(2)}


def factor_returns(sig, income):
    out, pw = {}, None
    for d in sig.index:
        s = sig.loc[d].dropna(); f = fwd.loc[d]
        if len(s) < 8 or f.isna().any():
            pw = None; continue
        rk = s.rank(method='first'); w = pd.Series(0.0, index=CUR)
        w[rk.nlargest(2).index] = 0.5; w[rk.nsmallest(2).index] = -0.5
        turn = (w - pw).abs().sum() if pw is not None else w.abs().sum()
        v = (w * f).sum() - turn * 0.00015
        if income:
            v += (w * inc.loc[d]).sum() - 0.005 / 12 * w.abs().sum()
        out[d] = v; pw = w
    return pd.Series(out)


F = pd.DataFrame({k: factor_returns(s, k == 'CARRY') for k, s in SIG.items()}).dropna()
static3 = F.mean(axis=1)


def adaptive(L, mode):
    cols = {}
    for k in F:
        tr = F[k].rolling(L).mean().shift(1)
        if mode == 'onoff':
            cols[k] = F[k].where(tr > 0, 0.0)
        else:
            cols[k] = F[k] * np.sign(tr)
    return pd.DataFrame(cols).where(F.rolling(L).mean().shift(1).notna()).mean(axis=1)


res = {'static carry': F['CARRY'], 'static 3-factor': static3}
for L in [24, 12, 36]:
    res['ON/OFF L=%d' % L] = adaptive(L, 'onoff')
    res['SIGN   L=%d' % L] = adaptive(L, 'sign')


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% n=%d' % (x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12), (eq - eq.cummax()).min() * 100, len(x))


ERAS = [('2003-2007', '2003-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'),
        ('2021-2026', '2021-01-01', '2026-12-31'), ('POST-2010', '2010-01-01', '2026-12-31'), ('ALL(2003+)', '2003-01-01', '2026-12-31')]
for nm, lo, hi in ERAS:
    print(nm)
    for k, x in res.items():
        print('   %-16s' % k, st(x.loc[lo:hi]))

F.assign(STATIC3=static3).to_csv(os.path.join(ROOT, 'reports', 'macro_fundamental', 'fx_static_factor_monthly_returns.csv'))
