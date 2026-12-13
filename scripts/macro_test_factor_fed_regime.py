"""MACRO-21: do the classic FX factors (carry, 12-1 momentum, REER value) flip sign with the US policy REGIME? (explaining the era flips)

Motivation (disclosed): almost every dev-era relationship in this program flipped sign across 2020/2021, when the US moved from ZIRP to a
hiking cycle. Exogenous regime variable (no fitting): TIGHTENING = US policy rate up >= 0.5pp over the prior 12 months (known at t);
otherwise EASING/FLAT. 2000-2026 contains several separate episodes of each, so replication is by EPISODE, not by one split.
PRE-REGISTERED interpretation rule: a regime effect is credible only if the factor's sign in a regime is consistent in >= 3 of the
distinct episodes of that regime AND the regime difference is significant; otherwise it is another era coincidence (NULL).
Factors as MACRO-15 (long top-2 / short bottom-2 of 8, monthly, spot only), plus income-inclusive carry (MACRO-18 costs)."""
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
mom = lvl.shift(1) - lvl.shift(12)
val = -(reer - reer.shift(36)).shift(2)
car = pol.shift(1)
inc = pol.shift(1).sub(pol.shift(1)['EUR'], axis=0) / 100.0 / 12.0
tight = ((pol['USD'].shift(1) - pol['USD'].shift(13)) >= 0.5)


def ls(sig, add_income=False):
    out, pw = {}, None
    for d in sig.index:
        s = sig.loc[d].dropna()
        f = fwd.loc[d]
        if len(s) < 8 or f.isna().any():
            pw = None
            continue
        rk = s.rank(method='first')
        w = pd.Series(0.0, index=CUR)
        w[rk.nlargest(2).index] = 0.5
        w[rk.nsmallest(2).index] = -0.5
        v = (w * f).sum()
        if add_income:
            turn = (w - pw).abs().sum() if pw is not None else w.abs().sum()
            v += (w * inc.loc[d]).sum() - turn * 0.00015 - 0.005 / 12 * w.abs().sum()
        out[d] = v
        pw = w
    return pd.Series(out)


def episodes(mask):
    """contiguous runs of True/False regime as episodes"""
    ep = (mask != mask.shift()).cumsum()
    return ep


print('regime months: tightening %d, easing/flat %d of %d' % (tight.sum(), (~tight).sum(), len(tight)))
for name, sig, inc_flag in [('CARRY spot', car, False), ('CARRY +income net', car, True), ('MOM 12-1', mom, False), ('VALUE REER36', val, False)]:
    r = ls(sig, inc_flag)
    t = tight.reindex(r.index)
    ep = episodes(t)
    print('\n' + name)
    for lab, m in [('TIGHTENING', t), ('EASING/FLAT', ~t)]:
        x = r[m]
        tstat = x.mean() / (x.std() / np.sqrt(len(x)))
        print('   %-12s n=%3d mean %+.2f%%/m t=%+.1f hit %.2f' % (lab, len(x), x.mean() * 100, tstat, (x > 0).mean()))
        eps = []
        for e, g in r[m].groupby(ep[m]):
            if len(g) >= 12:
                eps.append('%s..%s %+.2f%%/m(n%d)' % (g.index[0].strftime('%y-%m'), g.index[-1].strftime('%y-%m'), g.mean() * 100, len(g)))
        pos = sum(1 for s in eps if '+' in s.split(' ')[1][0])
        print('        episodes(>=12m):', ' | '.join(eps))
    d = r[t].mean() - r[~t].mean()
    se = np.sqrt(r[t].var() / t.sum() + r[~t].var() / (~t).sum())
    print('   difference (tight - easing) %+.2f%%/m  t=%+.1f' % (d * 100, d / se))
