"""FXF-6 per reports/PREREG_FXF_6_FOMC_DIGESTION.md (two-era discovery 2015-2023)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
NY = 'America/New_York'
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
F = pd.to_datetime(pd.read_csv('data/events/fomc_meeting_dates.csv').fomc_statement_date)
F = F[(F >= '2013-01-01') & (F <= '2023-12-31')].sort_values().reset_index(drop=True)
pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
rows = []
for y0, y1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    M = Mids(y0, str((pd.Timestamp(y1) + pd.Timedelta(days=10)).date()))
    for d in F[(F >= y0) & (F <= y1)]:
        n1 = d + pd.offsets.BDay(1); n3 = d + pd.offsets.BDay(3)
        D = M.usd_ret(ny(d, '13:59'), ny(d, '15:59')); K = M.usd_ret(ny(d, '13:59'), ny(d, '14:05')); R = M.usd_ret(ny(d, '14:05'), ny(d, '15:59'))
        Q1 = M.usd_ret(ny(d, '16:01'), ny(n1, '16:00')); Q2 = M.usd_ret(ny(d, '16:01'), ny(n3, '16:00'))
        b0, s0, b1, s1 = M.at('EURUSD', ny(d, '16:05'), 'bid'), M.at('EURUSD', ny(d, '16:05'), 'sp'), M.at('EURUSD', ny(n1, '16:00'), 'bid'), M.at('EURUSD', ny(n1, '16:00'), 'sp')
        diff = pol.EUR.asof(d) - pol.USD.asof(d)
        rows.append(dict(day=d, D=D, K=K, R=R, Q1=Q1, Q2=Q2, b0=b0, s0=s0, b1=b1, s1=s1, diff=diff))
    del M
T = pd.DataFrame(rows).dropna(subset=['D', 'Q1', 'Q2']).reset_index(drop=True)
T['zD'] = T.D / T.D.shift(1).rolling(16, min_periods=8).std(); T = T.dropna(subset=['zD'])
def trade(r):
    if abs(r.zD) <= 1: return np.nan
    dirn = -1 if r.zD > 1 else 1
    entry = r.b0 + (r.s0 if dirn > 0 else 0); ex = r.b1 + (r.s1 if dirn < 0 else 0)
    return dirn * (ex - entry) / 1e-4 - max(0.0, 1.0 - (r.s0 + r.s1) / 1e-4) + (dirn * r['diff'] - 1.0) / 100 / 365 * r.b0 / 1e-4
T['trade'] = T.apply(trade, axis=1)
T['sub'] = pd.cut(T.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print('events', len(T), '| first', T.day.iloc[0].date(), '| mean |D| bp', round(T.D.abs().mean(), 1), '| mean |K| bp', round(T.K.abs().mean(), 1))
Pv = {}
for k in ('Q1', 'Q2'):
    rho, p = stats.spearmanr(T.zD, T[k]); Pv[k] = p / 2 if rho > 0 else 1.0
    print(f"{k}: rho {rho:+.3f} (two-sided p {p:.3f}) | sub-periods {({s: round(stats.spearmanr(g.zD, g[k])[0], 3) for s, g in T.groupby('sub', observed=True)})}")
tr = T.dropna(subset=['trade']); tt = stats.ttest_1samp(tr.trade, 0); Pv['Q3'] = tt.pvalue / 2 if tt.statistic > 0 else 1.0
print(f"Q3 trade n {len(tr)} net {tr.trade.mean():+.2f} pips (median {tr.trade.median():+.2f}) | sub-periods {tr.groupby('sub', observed=True).trade.mean().round(1).to_dict()}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
print(f"descriptive knee-jerk vs rest: rho(K, R) {stats.spearmanr(T.K, T.R)[0]:+.3f} | by sub {({s: round(stats.spearmanr(g.K, g.R)[0], 2) for s, g in T.groupby('sub', observed=True)})}")
