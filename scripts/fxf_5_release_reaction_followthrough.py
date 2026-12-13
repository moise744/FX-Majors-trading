"""FXF-5 per reports/PREREG_FXF_5_RELEASE_REACTION_FOLLOWTHROUGH.md (two-era discovery 2015-2023; 2024-25 untouched)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
NY = 'America/New_York'
ev = {}
for d in pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).vintage_date: ev[d.normalize()] = 'claims'
for f, k in (('data/econ_calendar/nfp_release_dates.csv', 'nfp'), ('data/econ_calendar/cpi_release_dates.csv', 'cpi')):
    for d in pd.to_datetime(pd.read_csv(f).iloc[:, 0]): ev[d.normalize()] = k        # NFP/CPI override claims on the same day
E = pd.Series(ev).sort_index(); E = E[(E.index >= '2014-09-01') & (E.index <= '2023-12-31')]
print('events by type', E.value_counts().to_dict())
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
rows = []
for yr0, yr1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    M = Mids(yr0, str((pd.Timestamp(yr1) + pd.Timedelta(days=7)).date()))
    for d, typ in E[(E.index >= yr0) & (E.index <= yr1)].items():
        nd = d + pd.offsets.BDay(1)
        R = M.usd_ret(ny(d, '08:29'), ny(d, '08:31')); F1 = M.usd_ret(ny(d, '08:32'), ny(d, '12:00')); F2 = M.usd_ret(ny(d, '08:32'), ny(nd, '08:29'))
        Rp = M.usd_ret(ny(d, '07:29'), ny(d, '07:31')); F1p = M.usd_ret(ny(d, '07:32'), ny(d, '12:00'))
        b0, s0, b1, s1 = M.at('EURUSD', ny(d, '08:32'), 'bid'), M.at('EURUSD', ny(d, '08:32'), 'sp'), M.at('EURUSD', ny(d, '12:00'), 'bid'), M.at('EURUSD', ny(d, '12:00'), 'sp')
        rows.append(dict(day=d, typ=typ, R=R, F1=F1, F2=F2, Rp=Rp, F1p=F1p, b0=b0, s0=s0, b1=b1, s1=s1))
    del M
T = pd.DataFrame(rows).dropna(subset=['R', 'F1', 'F2']).reset_index(drop=True)
# causal normalisation over the prior 100 events (2014-09.. warm-up uses whatever exists; first 30 dropped)
T['zR'] = T.R / T.R.shift(1).rolling(100, min_periods=30).std(); T['zRp'] = T.Rp / T.Rp.shift(1).rolling(100, min_periods=30).std()
T = T.dropna(subset=['zR'])
def trade(r):
    if abs(r.zR) <= 1 or np.isnan(r.b0) or np.isnan(r.b1): return np.nan
    dirn = -1 if r.zR > 1 else 1                              # USD up -> sell EURUSD
    entry = r.b0 + (r.s0 if dirn > 0 else 0); ex = r.b1 + (r.s1 if dirn < 0 else 0)
    return dirn * (ex - entry) / 1e-4 - max(0.0, 1.0 - (r.s0 + r.s1) / 1e-4) - 1.0
T['trade'] = T.apply(trade, axis=1)
T['sub'] = pd.cut(T.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print('events', len(T), '| mean |R| bp', round(T.R.abs().mean(), 2), '| boundary', T.day.iloc[0].date(), T.typ.iloc[0])
Pv = {}
for k in ('F1', 'F2'):
    rho, p = stats.spearmanr(T.zR, T[k]); Pv[k] = p / 2 if rho > 0 else 1.0
    sub = {s: round(stats.spearmanr(g.zR, g[k])[0], 3) for s, g in T.groupby('sub', observed=True)}
    print(f"P {k}: rho {rho:+.3f} (two-sided p {p:.3f}) | sub-periods {sub} | by type {({t: round(stats.spearmanr(g.zR, g[k])[0], 3) for t, g in T.groupby('typ')})}")
tr = T.dropna(subset=['trade']); tt = stats.ttest_1samp(tr.trade, 0); Pv['P3'] = tt.pvalue / 2 if tt.statistic > 0 else 1.0
print(f"P3 trade n {len(tr)} net {tr.trade.mean():+.2f} pips (median {tr.trade.median():+.2f}) | sub-periods {tr.groupby('sub', observed=True).trade.mean().round(2).to_dict()}")
print('Holm (pooled)', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
Tp = T.dropna(subset=['zRp', 'F1p']); print(f"placebo 07:29 reaction -> 07:32-12:00: rho {stats.spearmanr(Tp.zRp, Tp.F1p)[0]:+.3f}")
big = T[T.zR.abs() > 1]; print(f"large reactions only (|zR|>1, n {len(big)}): rho(zR,F1) {stats.spearmanr(big.zR, big.F1)[0]:+.3f}, sign-continuation share {(np.sign(big.zR) == np.sign(big.F1)).mean():.2f}")
