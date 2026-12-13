"""FXE-10 per reports/PREREG_FXE_10_EQUITY_SHOCK_FX.md. Discovery 2020-2023 only. MNQ from Databento (MNQ project cache)."""
import pickle, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

PIP = {'EURUSD': 1e-4, 'USDJPY': 1e-2}; MRT = {'EURUSD': 1.0, 'USDJPY': 1.2}; rng = np.random.default_rng(0)
M = pickle.load(open('../MNQ-Futures-trading/reports/_intraday_cache/mnq_1m_24h.pkl', 'rb'))['old']
M = M[(M.index.year >= 2020) & (M.index.year <= 2023)].close
M.index = M.index.tz_convert('UTC'); M = M[~M.index.duplicated()]
gap = M.index.to_series().diff() == pd.Timedelta(minutes=1)
rm = np.log(M).diff().where(gap); rm = rm[rm.abs() <= 0.02]
nyd = pd.Series(rm.index.tz_convert('America/New_York').normalize(), index=rm.index)
thr = rm.abs().groupby(nyd).quantile(0.995).shift(1).rolling(20).median(); thr_m = nyd.map(thr)
shock = rm[(rm.abs() > thr_m) & thr_m.notna()]
print(f'MNQ shocks 2020-23: {len(shock)} minutes (median threshold {thr.median() * 1e4:.1f} bp)')


def setup(T):
    b = load_range(T, '2020-01-01', '2023-12-31'); b = b[~b.index.duplicated()]; b['spread'] = b.spread.fillna(b.spread.median())
    c = b.close.values; sp = b.spread.values; bi = b.index; n = len(c)
    rf = pd.Series(np.log(c), index=bi).diff().where(bi.to_series().diff() == pd.Timedelta(minutes=1))
    fd = pd.Series(bi.tz_convert('America/New_York').normalize(), index=bi)
    med = rf.abs().groupby(fd).median().shift(1).rolling(20).median(); med_m = fd.map(med)
    out = {}
    for H in (15, 30):
        j = np.minimum(np.arange(n) + H, n - 1); ok = (bi[j] - bi) <= pd.Timedelta(minutes=H + 5)
        extra = np.maximum(0.0, MRT[T] - (sp + sp[j]) / PIP[T])
        out[H] = dict(long=(c[j] - c - sp) / PIP[T] - extra, short=(c - c[j] - sp[j]) / PIP[T] - extra, ok=ok)
    return b, bi, rf, med_m, out


# boundary: hand-built check of the long-trade formula on two bars
c = np.array([150.00, 150.10]); sp = np.array([0.01, 0.012])
assert abs(((c[1] - c[0] - sp[0]) / 0.01 - max(0, 1.2 - (sp[0] + sp[1]) / 0.01)) - (10.0 - 1.0 - 0.0)) < 1e-9
print('boundary OK: USDJPY long 150.00 -> 150.10 with a 1.0-pip entry spread = +9.0 pips net')

res = []; ps = []
for T in ('USDJPY', 'EURUSD'):
    b, bi, rf, med_m, out = setup(T); pos = pd.Series(np.arange(len(bi)), index=bi)
    ny = bi.tz_convert('America/New_York'); validf = pd.Series((~((ny.hour >= 16) & (ny.hour < 18))) & (ny.dayofweek < 5), index=bi)
    S = shock[shock.index.isin(bi)]
    same = rf.reindex(S.index); ctrl = (np.sign(S) * same).mean() / PIP[T] * b.close.mean()
    keep = S[(same.abs() <= med_m.reindex(S.index)) & validf.reindex(S.index).fillna(False).values]
    print(f"\n{T}: shocks matched {len(S)}; positive control (same-minute FX move in the risk direction) {ctrl:+.3f} pips; unmoved events {len(keep)}")
    for H in (15, 30):
        o = out[H]; busy = None; rows = []
        for t, r in keep.items():
            if busy is not None and t < busy: continue
            i = pos[t]
            if not o['ok'][i]: continue
            rows.append(dict(t=t, net=o['long'][i] if r > 0 else o['short'][i])); busy = t + pd.Timedelta(minutes=H)
        X = pd.DataFrame(rows); X['day'] = X.t.dt.tz_convert('America/New_York').dt.normalize(); X['half'] = np.where(X.t.dt.year <= 2021, '2020-21', '2022-23')
        ds = X.groupby('day').net.sum(); tt = stats.ttest_1samp(ds, 0); p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2; ps.append(p)
        pool = pos[validf & med_m.notna()].values; pool = pool[o['ok'][pool]]
        sims = [np.where(d > 0, o['long'][k], o['short'][k]).mean() for k, d in ((rng.choice(pool, len(X), replace=False), rng.choice([-1, 1], len(X))) for _ in range(1000))]
        p95 = float(np.percentile(sims, 95))
        res.append(dict(T=T, H=H, n=len(X), mean=X.net.mean(), win=(X.net > 0).mean(), p=p, halves=X.groupby('half').net.mean().round(2).to_dict(),
                        years=X.groupby(X.t.dt.year).net.mean().round(2).to_dict(), p95=p95))
o_ = np.argsort(ps); holm = np.zeros(len(ps)); run = 0
for r_, i in enumerate(o_): run = max(run, min(1, (len(ps) - r_) * ps[i])); holm[i] = run
for k, r in enumerate(res):
    ok = holm[k] < .05 and min(r['halves'].values()) > 0 and r['mean'] > r['p95']
    print(f"  {r['T']} {r['H']} min: {r['n']} trades | net {r['mean']:+.2f} pips | win {r['win']:.0%} | one-sided p {r['p']:.3f}, Holm {holm[k]:.3f} | halves {r['halves']} | years {r['years']} | placebo 95th {r['p95']:+.2f} -> {'PASS' if ok else 'FAIL'}")
