"""FXF-2 per reports/PREREG_FXF_2_SNB_SIGHT_DEPOSITS_CHF.md (discovery 2020-2023)."""
import sys
import numpy as np, pandas as pd, holidays
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.corpus import load_range
from engine.pit import release_first_known
PIP = 0.0001; NY = 'America/New_York'
d = pd.read_csv('data/flows/snb_sight_deposits.csv', sep=';', skiprows=3)
G = d[d.D0 == 'GI'].dropna(subset=['Value']).assign(Date=lambda x: pd.to_datetime(x.Date)).set_index('Date').Value.astype(float)
W = pd.DataFrame({'gi': G}); W['chg'] = W.gi.diff(); W['z'] = W.chg / W.chg.shift(1).rolling(52, min_periods=40).std()
ch = holidays.Switzerland(years=range(2008, 2027))
def pub_day(fri):
    m = fri + pd.Timedelta(days=3)
    while m.weekday() >= 5 or m in ch: m += pd.Timedelta(days=1)
    return m
W['pub'] = pd.DatetimeIndex(release_first_known([pub_day(f) for f in W.index], '17:00', tz='Europe/Zurich'))
print('boundary: Friday', W.index[600].date(), '-> usable', W.pub.iloc[600], '| change', W.chg.iloc[600])
def prices(sym):
    P = load_range(sym, '2019-12-20', '2024-01-10'); P['spread'] = P.spread.fillna(P.spread.median()); P['mid'] = P.close + P.spread / 2; return P
CHF = prices('USDCHF'); EUR = prices('EURUSD')
def at(P, ts, col='mid'):
    i = P.index.searchsorted(ts, side='right') - 1
    return P[col].iloc[i], P.index[i]
pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD')[['USD', 'CHF']].ffill()
rows = []
for f, r in W[(W.index >= '2020-01-01') & (W.index <= '2023-12-31')].iterrows():
    if np.isnan(r.z): continue
    t0 = r.pub; t0ny = t0.tz_convert(NY)
    t_fri = (t0ny.normalize() + pd.Timedelta(days=(4 - t0ny.weekday()) % 7, hours=16)).tz_convert('UTC')
    if t_fri <= t0: continue
    m0, k0 = at(CHF, t0)
    if abs((k0 - t0).total_seconds()) > 600: continue
    m1, _ = at(CHF, t0 + pd.Timedelta(hours=24)); m2, _ = at(CHF, t_fri)
    c0, _ = at(CHF, (f - pd.Timedelta(days=7)).tz_localize('Europe/Zurich') + pd.Timedelta(hours=17)); c1, _ = at(CHF, f.tz_localize('Europe/Zurich') + pd.Timedelta(hours=17))
    e0 = at(EUR, t0)[0] * m0; e2 = at(EUR, t_fri)[0] * m2
    dirn = 1 if r.z > 1 else (-1 if r.z < -1 else 0); tr = np.nan
    if dirn:
        b0, s0 = at(CHF, t0, 'close')[0], at(CHF, t0, 'spread')[0]; b2, s2 = at(CHF, t_fri, 'close')[0], at(CHF, t_fri, 'spread')[0]
        entry = b0 + (s0 if dirn > 0 else 0); ex = b2 + (s2 if dirn < 0 else 0)
        gross = dirn * (ex - entry) / PIP; extra = max(0.0, 1.6 - (s0 + s2) / PIP)
        diff = pol.USD.asof(f) - pol.CHF.asof(f); nights = 5
        tr = gross - extra + (dirn * diff - 1.0) / 100 / 365 * nights * m0 / PIP
    rows.append(dict(week=f, z=r.z, R1=(m1 / m0 - 1) * 1e4, R2=(m2 / m0 - 1) * 1e4, C=(c1 / c0 - 1) * 1e4, E2=(e2 / e0 - 1) * 1e4, trade=tr))
T = pd.DataFrame(rows); T['half'] = np.where(T.week.dt.year <= 2021, 'H1', 'H2')
print('weeks', len(T))
Pv = {}
for k in ('R1', 'R2'):
    rho, p = stats.spearmanr(T.z, T[k]); Pv[k] = p / 2 if rho > 0 else 1.0
    print(f"G {k}: rho {rho:+.3f} p1 {Pv[k]:.3f} | halves {T.groupby('half').apply(lambda g: round(stats.spearmanr(g.z, g[k])[0], 3)).to_dict()} | years {T.groupby(T.week.dt.year).apply(lambda g: round(stats.spearmanr(g.z, g[k])[0], 2)).to_dict()}")
tr = T.dropna(subset=['trade']); t = stats.ttest_1samp(tr.trade, 0); Pv['G3'] = t.pvalue / 2 if t.statistic > 0 else 1.0
print(f"G3 trade n {len(tr)} net {tr.trade.mean():+.2f} pips (median {tr.trade.median():+.2f}) p1 {Pv['G3']:.3f} | halves {tr.groupby('half').trade.mean().round(2).to_dict()}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
print(f"lean-against control rho(z, same-week USDCHF) {stats.spearmanr(T.z, T.C)[0]:+.3f} (p {stats.spearmanr(T.z, T.C)[1]:.3f}) | halves {T.groupby('half').apply(lambda g: round(stats.spearmanr(g.z, g.C)[0], 3)).to_dict()}")
print(f"secondary EURCHF G2 rho {stats.spearmanr(T.z, T.E2)[0]:+.3f}")
