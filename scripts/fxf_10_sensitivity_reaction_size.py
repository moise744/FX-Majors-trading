"""FXF-10 per reports/PREREG_FXF_10_SENSITIVITY_PREDICTS_REACTION_SIZE.md (two-era 2015-2023)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
NY = 'America/New_York'
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
C = pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).sort_values('vintage_date').reset_index(drop=True)
s = np.log(C.first_print / C.first_print.shift(1).rolling(4).mean()); C['z'] = s / s.shift(1).rolling(52, min_periods=40).std()
C = C[(C.vintage_date >= '2015-01-01') & (C.vintage_date <= '2023-12-31')].dropna(subset=['z'])
rows = []
for y0, y1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    M = Mids(y0, str((pd.Timestamp(y1) + pd.Timedelta(days=5)).date()))
    for r in C[(C.vintage_date >= y0) & (C.vintage_date <= y1)].itertuples():
        d = r.vintage_date
        rows.append(dict(day=d, z=r.z, K=M.usd_ret(ny(d, '08:29'), ny(d, '08:31')), Q=M.usd_ret(ny(d, '07:29'), ny(d, '07:31'))))
    del M
T = pd.DataFrame(rows).dropna().reset_index(drop=True)
T['S'] = [(-stats.spearmanr(T.z.iloc[i - 20:i], T.K.iloc[i - 20:i])[0]) if i >= 20 else np.nan for i in range(len(T))]
T['B'] = T.Q.abs().shift(1).rolling(20, min_periods=10).mean(); T = T.dropna(subset=['S', 'B'])
T['size'] = T.K.abs() / T.B
T['sub'] = pd.cut(T.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print('releases', len(T), '| median |K|/B', round(T['size'].median(), 2))
Pv = {}
rho, p = stats.spearmanr(T.S, T['size']); Pv['W1'] = p / 2 if rho > 0 else 1.0
print(f"W1 rho(S, |K|/B) {rho:+.3f} (p {p:.4f}) | sub {({k: round(stats.spearmanr(g.S, g['size'])[0], 3) for k, g in T.groupby('sub', observed=True)})}")
X = T[T.z.abs() > 1]; rho2, p2 = stats.spearmanr(X.S, X.K.abs()); Pv['W2'] = p2 / 2 if rho2 > 0 else 1.0
print(f"W2 (|z|>1, n {len(X)}) rho(S, |K|) {rho2:+.3f} (p {p2:.4f}) | sub {({k: round(stats.spearmanr(g.S, g.K.abs())[0], 3) for k, g in X.groupby('sub', observed=True)})}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(4))))
q = T.groupby(pd.qcut(T.S, 3, labels=['low S', 'mid S', 'high S']), observed=True)['size'].median().round(2).to_dict(); print('median |K|/B by sensitivity tercile (descriptive):', q)
