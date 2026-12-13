"""FXF-19 per reports/PREREG_FXF_19_EQUITY_CLOSE_OVERNIGHT_FX.md."""
import glob, pickle, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, '.')
from engine.corpus import load_range
NY = 'America/New_York'
LEGS = {'AUDUSD': 1, 'NZDUSD': 1, 'USDCAD': -1, 'USDJPY': 1, 'USDCHF': 1}          # risk-on sign per pair
STRESS = {'AUDUSD': 1.3, 'NZDUSD': 1.8, 'USDCAD': 1.6, 'USDJPY': 1.2, 'USDCHF': 1.6}
MNQ = '../MNQ-Futures-trading/'


def eq_moves():
    X = []
    for f in sorted(glob.glob(MNQ + 'data/dukascopy_index/USATECHIDXUSD/*.pkl')):
        if '2014-01-01' <= f[-14:-4] <= '2019-12-31': X += pickle.load(open(f, 'rb'))
    A = pd.DataFrame(X, columns=['ts', 'open', 'high', 'low', 'close', 'v']).set_index('ts').sort_index()
    A.index = pd.to_datetime(A.index, utc=True).tz_convert(NY); A = A[~A.index.duplicated()]
    B = pickle.load(open(MNQ + 'reports/_intraday_cache/mnq_1m_24h.pkl', 'rb'))['old']; B = B[~B.index.duplicated()].sort_index()
    B = B[(B.index >= '2019-01-01') & (B.index < '2024-01-01')]
    rows = []
    for era, Z in (('A', A), ('B', B)):
        R = Z.between_time('09:30', '15:59'); R = R[R.index.dayofweek < 4]                 # Mon-Thu sessions only
        for d, g in R.groupby(R.index.date):
            if g.close.nunique() < 50: continue
            t = g.index; b = pd.Timestamp(f'{d} 09:30', tz=NY)
            def cl(m):
                i = t.searchsorted(b + pd.Timedelta(minutes=m), side='right') - 1
                return g.close.iloc[i] if i >= 0 and (b + pd.Timedelta(minutes=m) - t[i]) <= pd.Timedelta(minutes=2) else np.nan
            rows.append(dict(day=pd.Timestamp(d), E=(cl(389) / cl(359) - 1) * 1e4, P=(cl(269) / cl(239) - 1) * 1e4))
    E = pd.DataFrame(rows).dropna().drop_duplicates('day', keep='last').sort_values('day').reset_index(drop=True)
    for k in ('E', 'P'):
        E[k + 'cut'] = E[k].abs().shift(1).rolling(250, min_periods=120).quantile(2 / 3)
    return E


def leg_returns(sym, days):
    X = load_range(sym, '2015-01-01', '2023-12-31'); idx = X.index; pip = 0.01 if 'JPY' in sym else 0.0001
    o, c, sp = X.open.values, X.close.values, X.spread.values; out = {}
    for d in days:
        t0 = pd.Timestamp(f'{d.date()} 17:15', tz=NY).tz_convert('UTC')
        t1 = pd.Timestamp(f'{(d + pd.Timedelta(days=1)).date()} 02:59', tz=NY).tz_convert('UTC')
        i0 = idx.searchsorted(t0); i1 = idx.searchsorted(t1, side='right') - 1
        if i0 >= len(idx) or idx[i0] != t0 or i1 < 0 or idx[i1] != t1: continue
        mid = o[i0] + sp[i0] / 2; cb = 0.2 * pip / mid * 1e4
        out[d] = dict(gross=(c[i1] - o[i0]) / mid * 1e4, long=(c[i1] - o[i0] - sp[i0]) / mid * 1e4 - cb,
                      short=(o[i0] - c[i1] - sp[i1]) / mid * 1e4 - cb, pipbp=pip / mid * 1e4)
    return out


E = eq_moves(); E = E[(E.day >= '2015-01-01') & (E.day <= '2023-12-28')]
print('boundary: sessions', len(E), '| median |E|', round(E.E.abs().median(), 1), 'bp | median |P|', round(E.P.abs().median(), 1), 'bp')
for sig in ('E', 'P'):
    T = E[E[sig].abs() > E[sig + 'cut']].copy(); T['dir'] = -np.sign(T[sig])                # fade: risk direction opposite the push
    legs = {p: leg_returns(p, list(T.day)) for p in LEGS}
    rows = []
    for r in T.itertuples():
        for p, s in LEGS.items():
            L = legs[p].get(r.day)
            if L is None: continue
            sg = s * r.dir
            rows.append(dict(day=r.day, pair=p, sg=sg * L['gross'], net=L['long'] if sg > 0 else L['short'], stress=sg * L['gross'] - STRESS[p] * L['pipbp']))
    G = pd.DataFrame(rows); D = G.groupby('day').net.mean()
    G['sub'] = pd.cut(G.day.dt.year, bins=[2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
    if sig == 'P':
        print(f"\nFALSIFICATION (13:29-13:59 move, fade, same overnight window): basket gross {G.sg.mean():+.2f} bp, net {D.mean():+.2f}, by sub-period {G.groupby('sub', observed=True).sg.mean().round(2).to_dict()}")
        break
    t_ = stats.ttest_1samp(D, 0); p1 = t_.pvalue / 2 if t_.statistic > 0 else 1 - t_.pvalue / 2
    rng = np.random.default_rng(19); du = np.unique(G.day.values); sims = []
    for _ in range(1000):
        f = pd.Series(rng.choice([-1, 1], len(du)), index=du).reindex(G.day.values).values
        sims.append(np.where(f > 0, G.net, -G.sg - (G.sg - G.net)).mean())
    sub = G.groupby('sub', observed=True).net.mean()
    print(f"PRIMARY: nights {len(D)}, legs {len(G)} | basket gross {G.sg.mean():+.2f} bp | net {D.mean():+.2f} bp, one-sided p {p1:.4f} | stress {G.stress.mean():+.2f} | placebo95 {np.percentile(sims, 95):+.2f}")
    print('  net by sub-period:', sub.round(2).to_dict(), '| gross by sub-period:', G.groupby('sub', observed=True).sg.mean().round(2).to_dict())
    print('  by leg (gross / net):', {p: (round(g.sg.mean(), 2), round(g.net.mean(), 2)) for p, g in G.groupby('pair')})
    print('  gross by year:', G.groupby(G.day.dt.year).sg.mean().round(2).to_dict())
    print(f"  PASS {bool(D.mean() > 0 and p1 < .05 and (sub > 0).all() and D.mean() > np.percentile(sims, 95))}")
    G.to_csv('reports/fxf_19_legs.csv', index=False)
