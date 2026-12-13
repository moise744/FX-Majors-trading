"""FXF-3 per reports/PREREG_FXF_3_US_CLAIMS_USD.md (discovery releases 2020-2023)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
NY = 'America/New_York'
C = pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date', 'week_ending']).sort_values('vintage_date').reset_index(drop=True)
C['s'] = np.log(C.first_print / C.first_print.shift(1).rolling(4).mean())
C['z'] = C.s / C.s.shift(1).rolling(52, min_periods=40).std()
C = C[(C.vintage_date >= '2020-01-01') & (C.vintage_date <= '2023-12-31')].dropna(subset=['z'])
M = Mids('2019-12-20', '2024-01-10')
def t(d, hm, add_days=0): return (pd.Timestamp(f'{(d + pd.Timedelta(days=add_days)).date()} {hm}').tz_localize(NY)).tz_convert('UTC')
rows = []
for r in C.itertuples():
    d = r.vintage_date; nd = d + pd.offsets.BDay(1)
    K = M.usd_ret(t(d, '08:29'), t(d, '08:35')); H1 = M.usd_ret(t(d, '08:35'), t(d, '12:00'))
    H2 = M.usd_ret(t(d, '08:35'), (pd.Timestamp(f'{nd.date()} 08:30').tz_localize(NY)).tz_convert('UTC'))
    tr = np.nan
    if abs(r.z) > 1:
        dirn = 1 if r.z > 1 else -1                                               # claims up -> USD down -> buy EURUSD
        b0, s0 = M.at('EURUSD', t(d, '08:35'), 'bid'), M.at('EURUSD', t(d, '08:35'), 'sp'); b1, s1 = M.at('EURUSD', t(d, '12:00'), 'bid'), M.at('EURUSD', t(d, '12:00'), 'sp')
        entry = b0 + (s0 if dirn > 0 else 0); ex = b1 + (s1 if dirn < 0 else 0)
        tr = dirn * (ex - entry) / 1e-4 - max(0.0, 1.0 - (s0 + s1) / 1e-4) - 1.0
    rows.append(dict(date=d, z=r.z, s=r.s, K=K, H1=H1, H2=H2, trade=tr))
T = pd.DataFrame(rows).dropna(subset=['K', 'H1', 'H2']); T['half'] = np.where(T.date.dt.year <= 2021, 'H1', 'H2')
print('releases', len(T), '| boundary', T.date.iloc[0].date(), 'K', round(T.K.iloc[0], 2))
def rep(k, ex=None):
    X = T if ex is None else T[ex]
    rho, p = stats.spearmanr(X.z, X[k]); return rho, p, {h: round(stats.spearmanr(g.z, g[k])[0], 3) for h, g in X.groupby('half')}, {y: round(stats.spearmanr(g.z, g[k])[0], 2) for y, g in X.groupby(X.date.dt.year)}
for k in ('K', 'H1', 'H2'):
    rho, p, h, y = rep(k); print(f"{k}: rho {rho:+.3f} p {p:.3f} | halves {h} | years {y}")
Pv = {}
for k in ('H1', 'H2'):
    rho, p, _, _ = rep(k); Pv[k] = p / 2 if rho < 0 else 1.0
tr = T.dropna(subset=['trade']); tt = stats.ttest_1samp(tr.trade, 0); Pv['H3'] = tt.pvalue / 2 if tt.statistic > 0 else 1.0
print(f"H3 EURUSD trade n {len(tr)} net {tr.trade.mean():+.2f} pips (median {tr.trade.median():+.2f}) p1 {Pv['H3']:.3f} | halves {tr.groupby('half').trade.mean().round(2).to_dict()}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
print(f"does the first reaction continue? rho(K, H1) {stats.spearmanr(T.K, T.H1)[0]:+.3f} p {stats.spearmanr(T.K, T.H1)[1]:.3f}")
xc = T[~((T.date >= '2020-03-01') & (T.date <= '2020-07-31'))]; print(f"ex-COVID (Mar-Jul 2020 dropped): K rho {stats.spearmanr(xc.z, xc.K)[0]:+.3f}, H1 {stats.spearmanr(xc.z, xc.H1)[0]:+.3f}, H2 {stats.spearmanr(xc.z, xc.H2)[0]:+.3f}")
print(f"mean |K| bp {T.K.abs().mean():.2f} | mean |H1| bp {T.H1.abs().mean():.2f}")
