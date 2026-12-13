"""FXF-18 per reports/PREREG_FXF_18_EQUITY_OPEN_RISK_FX.md."""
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
    """per-day Nasdaq 09:30->09:34 and 11:30->11:34 moves (bp), 2014-2023, with causal top-tercile flags."""
    X = []
    for f in sorted(glob.glob(MNQ + 'data/dukascopy_index/USATECHIDXUSD/*.pkl')):
        if '2014-01-01' <= f[-14:-4] <= '2019-12-31': X += pickle.load(open(f, 'rb'))
    A = pd.DataFrame(X, columns=['ts', 'open', 'high', 'low', 'close', 'v']).set_index('ts').sort_index()
    A.index = pd.to_datetime(A.index, utc=True).tz_convert(NY); A = A[~A.index.duplicated()]
    B = pickle.load(open(MNQ + 'reports/_intraday_cache/mnq_1m_24h.pkl', 'rb'))['old']; B = B[~B.index.duplicated()].sort_index()
    B = B[(B.index >= '2019-01-01') & (B.index < '2024-01-01')]
    rows = []
    for era, Z in (('A', A), ('B', B)):
        R = Z.between_time('09:30', '15:59'); R = R[R.index.dayofweek < 5]
        for d, g in R.groupby(R.index.date):
            if g.close.nunique() < 50: continue                                  # frozen-quote check (standing)
            t = g.index; b = pd.Timestamp(f'{d} 09:30', tz=NY)
            def mv(m0):
                i0 = t.searchsorted(b + pd.Timedelta(minutes=m0)); i1 = t.searchsorted(b + pd.Timedelta(minutes=m0 + 4), side='right') - 1
                if i0 >= len(t) or i1 < 0 or (t[i0] - b).seconds // 60 - m0 > 2 or m0 + 4 - (t[i1] - b).seconds // 60 > 2: return np.nan
                return (g.close.iloc[i1] / g.open.iloc[i0] - 1) * 1e4
            rows.append(dict(day=pd.Timestamp(d), era=era, M=mv(0), P=mv(120)))
    E = pd.DataFrame(rows).dropna().drop_duplicates('day', keep='last').sort_values('day').reset_index(drop=True)
    for k in ('M', 'P'):
        E[k + 'cut'] = E[k].abs().shift(1).rolling(250, min_periods=120).quantile(2 / 3)
    return E


def leg_returns(sym, days, start_hm):
    X = load_range(sym, '2015-01-01', '2023-12-31'); idx = X.index; pip = 0.01 if 'JPY' in sym else 0.0001
    o, c, sp = X.open.values, X.close.values, X.spread.values; out = {}
    for d in days:
        t0 = pd.Timestamp(f'{d.date()} {start_hm}', tz=NY).tz_convert('UTC'); t1 = pd.Timestamp(f'{d.date()} 15:59', tz=NY).tz_convert('UTC')
        t5 = pd.Timestamp(f'{d.date()} 09:30', tz=NY).tz_convert('UTC')
        i0 = idx.searchsorted(t0); i1 = idx.searchsorted(t1, side='right') - 1; j0 = idx.searchsorted(t5)
        if i0 >= len(idx) or idx[i0] != t0 or idx[i1] != t1 or j0 >= len(idx): continue
        mid = o[i0] + sp[i0] / 2; cb = 0.2 * pip / mid * 1e4
        out[d] = dict(gross=(c[i1] - o[i0]) / mid * 1e4, long=(c[i1] - o[i0] - sp[i0]) / mid * 1e4 - cb,
                      short=(o[i0] - c[i1] - sp[i1]) / mid * 1e4 - cb, pipbp=pip / mid * 1e4,
                      open5=(c[min(i0 - 1, len(c) - 1)] - o[j0]) / mid * 1e4)       # 09:30->09:34 FX move (positive control)
    return out


E = eq_moves(); E = E[(E.day >= '2015-01-01') & (E.day <= '2023-12-29')]
print('boundary: sessions', len(E), '| eras', E.groupby('era').size().to_dict(), '| median |M|', round(E.M.abs().median(), 1), 'bp')
for sig, start in (('M', '09:35'), ('P', '11:35')):
    T = E[E[sig].abs() > E[sig + 'cut']].copy(); T['dir'] = np.sign(T[sig])
    legs = {p: leg_returns(p, list(T.day), start) for p in LEGS}
    rows = []
    for r in T.itertuples():
        for p, s in LEGS.items():
            L = legs[p].get(r.day)
            if L is None: continue
            sg = s * r.dir
            rows.append(dict(day=r.day, pair=p, sg=sg * L['gross'], net=L['long'] if sg > 0 else L['short'],
                             stress=sg * L['gross'] - STRESS[p] * L['pipbp'], ctrl=s * np.sign(getattr(r, sig)) * L['open5']))
    G = pd.DataFrame(rows); D = G.groupby('day').net.mean()
    G['sub'] = pd.cut(G.day.dt.year, bins=[2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
    if sig == 'P':
        print(f"\nFALSIFICATION (11:30 equity move -> FX 11:35-15:59): basket gross {G.sg.mean():+.2f} bp, net {D.mean():+.2f} bp, by sub-period {G.groupby('sub', observed=True).sg.mean().round(2).to_dict()}")
        break
    t_ = stats.ttest_1samp(D, 0); p1 = t_.pvalue / 2 if t_.statistic > 0 else 1 - t_.pvalue / 2
    rng = np.random.default_rng(18); dd = G.day.values; sims = []
    days_u = np.unique(dd)
    for _ in range(1000):
        flip = pd.Series(rng.choice([-1, 1], len(days_u)), index=days_u)
        f = flip.reindex(dd).values; sims.append(np.where(f > 0, G.net, -G.sg - (G.sg - G.net)).mean())
    sub = G.groupby('sub', observed=True).net.mean()
    print(f"PRIMARY: trade days {len(D)}, legs {len(G)} | basket gross {G.sg.mean():+.2f} bp | net {D.mean():+.2f} bp, one-sided p {p1:.4f} | stress {G.stress.mean():+.2f} | placebo95 {np.percentile(sims, 95):+.2f}")
    print('  net by sub-period:', sub.round(2).to_dict(), '| gross by sub-period:', G.groupby('sub', observed=True).sg.mean().round(2).to_dict())
    print('  by leg (gross / net):', {p: (round(g.sg.mean(), 2), round(g.net.mean(), 2)) for p, g in G.groupby('pair')})
    print('  gross by year:', G.groupby(G.day.dt.year).sg.mean().round(2).to_dict())
    print(f"  positive control (same 09:30-09:34 FX move in the risk direction): {G.ctrl.mean():+.2f} bp")
    print(f"  PASS {bool(D.mean() > 0 and p1 < .05 and (sub > 0).all() and D.mean() > np.percentile(sims, 95))}")
    G.to_csv('reports/fxf_18_legs.csv', index=False)
