"""FXF-4 per reports/PREREG_FXF_4_US_EARLY_STATE_USD.md (discovery 2020-2023)."""
import sys
import numpy as np, pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
NY = 'America/New_York'
def ny(d, hm): return pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}').tz_localize(NY)
items = []
# claims
C = pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).sort_values('vintage_date')
s = np.log(C.first_print / C.first_print.shift(1).rolling(4).mean()); z = s / s.shift(1).rolling(52, min_periods=40).std()
items += [dict(comp='claims', t=ny(d, '08:30'), z=-v) for d, v in zip(C.vintage_date, z)]
# payrolls
N = pd.read_csv('data/prerelease/bls_empsit/first_prints.csv', parse_dates=['release']).sort_values('release')
x = N.value_k - N.value_k.shift(1).rolling(3).mean(); z = x / x.shift(1).rolling(24, min_periods=12).std()
items += [dict(comp='payrolls', t=ny(d, '08:30'), z=v) for d, v in zip(N.release, z)]
# philly
P = pd.read_csv('data/prerelease/philly/philly_first_prints.csv', parse_dates=['release']).sort_values('release'); P = P[P.month_match]          # 1 schedule mismatch (2022-11) dropped, disclosed
x = P.first_print.diff(); z = x / x.shift(1).rolling(24, min_periods=12).std()
items += [dict(comp='philly', t=ny(d, '08:30'), z=v) for d, v in zip(P.release, z)]
# gdpnow revisions (same quarter)
G = pd.read_csv('data/prerelease/gdpnow/gdpnow_items.csv'); G = G[G.status == 'nowcast'].copy()
G['fk'] = pd.to_datetime(G.first_known, utc=True).dt.tz_convert(NY); G = G.sort_values('fk')
G['rev'] = G.groupby('period').value.diff(); G['z'] = G.rev / G.rev.shift(1).rolling(52, min_periods=30).std()
items += [dict(comp='gdpnow', t=t, z=v) for t, v in zip(G.fk, G.z)]
I = pd.DataFrame(items).dropna(); I['t'] = pd.to_datetime(I.t, utc=True)
print('items by component (all years):', I.comp.value_counts().to_dict())
days = pd.bdate_range('2019-01-02', '2023-12-29')
S = {}
for d in days:
    now = ny(d, '17:15').tz_convert('UTC'); lo = ny(d - pd.offsets.BDay(20), '17:15').tz_convert('UTC')
    w = I[(I.t > lo) & (I.t <= now)]
    S[d] = np.mean([w[w.comp == c].z.sum() for c in ('claims', 'payrolls', 'philly', 'gdpnow')])
S = pd.Series(S); Sz = (S - S.shift(1).rolling(250, min_periods=120).mean()) / S.shift(1).rolling(250, min_periods=120).std()
chk = I[(I.t > ny('2021-06-01', '00:00').tz_convert('UTC')) & (I.t <= ny('2021-06-04', '17:15').tz_convert('UTC'))]
print('boundary: items counted for 2021-06-04 state include', chk.comp.value_counts().to_dict(), '(payrolls released 2021-06-04 08:30 must be included)')
M = Mids('2019-12-20', '2024-01-12')
rows = []
for d in days[(days >= '2020-01-01')]:
    if np.isnan(Sz.get(d, np.nan)): continue
    t0 = ny(d, '17:15').tz_convert('UTC'); d1 = d + pd.offsets.BDay(1); d5 = d + pd.offsets.BDay(5)
    U1 = M.usd_ret(t0, ny(d1, '16:00').tz_convert('UTC')); U5 = M.usd_ret(t0, ny(d5, '16:00').tz_convert('UTC'))
    mom = M.usd_ret(ny(d - pd.offsets.BDay(20), '17:15').tz_convert('UTC'), t0)
    tr = np.nan
    if abs(Sz[d]) > 1 and d.weekday() != 4:
        dirn = -1 if Sz[d] > 1 else 1                                     # USD up -> sell EURUSD
        b0, s0 = M.at('EURUSD', t0, 'bid'), M.at('EURUSD', t0, 'sp'); te = ny(d1, '16:00').tz_convert('UTC'); b1, s1 = M.at('EURUSD', te, 'bid'), M.at('EURUSD', te, 'sp')
        entry = b0 + (s0 if dirn > 0 else 0); ex = b1 + (s1 if dirn < 0 else 0)
        tr = dirn * (ex - entry) / 1e-4 - max(0.0, 1.0 - (s0 + s1) / 1e-4)
    rows.append(dict(day=d, S=Sz[d], U1=U1, U5=U5, mom=mom, trade=tr))
T = pd.DataFrame(rows).dropna(subset=['U1', 'U5', 'mom']); T['half'] = np.where(T.day.dt.year <= 2021, 'H1', 'H2')
print('days', len(T), '| corr(S, prior-20d USD move)', round(T.S.corr(T.mom), 3))
Pv = {}
for k, lag in (('U1', 5), ('U5', 10)):
    a = sm.OLS(T[k], sm.add_constant(T[['S']])).fit(cov_type='HAC', cov_kwds={'maxlags': lag})
    b = sm.OLS(T[k], sm.add_constant(T[['S', 'mom']])).fit(cov_type='HAC', cov_kwds={'maxlags': lag})
    Pv[k] = b.pvalues.S / 2 if b.params.S > 0 else 1.0
    hh = {h: round(sm.OLS(g[k], sm.add_constant(g[['S', 'mom']])).fit().params.S, 2) for h, g in T.groupby('half')}
    yy = {y: round(stats.spearmanr(g.S, g[k])[0], 2) for y, g in T.groupby(T.day.dt.year)}
    print(f"{k}: S coef {a.params.S:+.2f} bp/SD (p {a.pvalues.S:.3f}); with momentum {b.params.S:+.2f} (p {b.pvalues.S:.3f}) | halves {hh} | yearly rho {yy}")
tr = T.dropna(subset=['trade']); tt = stats.ttest_1samp(tr.trade, 0); Pv['F4c'] = tt.pvalue / 2 if tt.statistic > 0 else 1.0
print(f"F4c EURUSD 1-day trade n {len(tr)} net {tr.trade.mean():+.2f} pips (median {tr.trade.median():+.2f}) p1 {Pv['F4c']:.3f} | halves {tr.groupby('half').trade.mean().round(2).to_dict()}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
