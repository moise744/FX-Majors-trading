"""FXE-4 per reports/PREREG_FXE_4_CTA_BREAKOUT_CONFLUENCE.md. Discovery 2020-2023 only (no 2019 prices loaded)."""
import json, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

NY = 'America/New_York'; rng = np.random.default_rng(0)
PAIRS = {'EURUSD': (0.0001, 1.0), 'USDJPY': (0.01, 1.2)}
POL = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
bd = pd.bdate_range('2020-01-01', '2024-01-10')


def ny(d, hm): return pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}', tz=NY).tz_convert('UTC')


rows, allrows = [], []
for sym, (pip, mrt) in PAIRS.items():
    B = load_range(sym, '2020-01-01', '2023-12-31'); B = B[B.volume > 0].copy(); B['spread'] = B.spread.fillna(B.spread.median())

    def at(ts):
        i = B.index.searchsorted(ts, side='right') - 1
        if i < 0 or ts - B.index[i] > pd.Timedelta(minutes=15): return None
        return B.close.iloc[i], B.spread.iloc[i]

    cl = {}
    for d in bd[bd <= '2023-12-29']:
        a = at(ny(d, '16:55'))
        if a: cl[d] = a[0]
    C = pd.Series(cl)
    hi = {n: C.shift(1).rolling(n).max() for n in (20, 60, 120)}; lo = {n: C.shift(1).rolling(n).min() for n in (20, 60, 120)}
    up = (C > hi[20]) & (C > hi[60]) & (C > hi[120]); dn = (C < lo[20]) & (C < lo[60]) & (C < lo[120])
    trig = (up & ~up.shift(1, fill_value=False)).astype(int) - (dn & ~dn.shift(1, fill_value=False)).astype(int)
    single = ((C > hi[20]) & ~(C > hi[60])).astype(int) - ((C < lo[20]) & ~(C < lo[60])).astype(int)
    valid = hi[120].notna()

    def trade(d, s):
        k = bd.get_loc(d); z = at(ny(d, '17:15')); out = {}
        if z is None: return None
        for H, h in (('H1', 1), ('H3', 3)):
            ed = bd[k + h]; t1 = ny(ed, '16:50'); fri = d + pd.Timedelta(days=(4 - d.weekday()) % 7)
            if ed > fri: ed, t1 = fri, ny(fri, '16:30')
            if t1 <= ny(d, '17:15'):          # Friday trigger: no hold over the weekend
                return None
            e = at(t1)
            if e is None: return None
            (p0, s0), (p1, s1) = z, e
            g = (p1 - p0 - s0) / pip if s > 0 else (p0 - p1 - s1) / pip
            net = g - max(0.0, mrt - (s0 + s1) / pip)
            n = (ed - d).days; n += 2 * sum((d + pd.Timedelta(days=i)).weekday() == 2 for i in range(n))
            r = POL.asof(d); net += (s * (r[sym[:3]] - r[sym[3:]]) - 1.0) / 100 / 365 * n * p0 / pip
            out[H] = net; out[H + 'bp'] = net * pip / p0 * 1e4
        return out

    for d in C.index[valid]:
        if d.weekday() == 4: continue                     # Friday decisions would hold over the weekend
        for kind, s in (('conf', trig[d]), ('single', single[d])):
            if s == 0: continue
            t = trade(d, s)
            if t: rows.append(dict(pair=sym, d=d, kind=kind, s=s, close=C[d], **t))
        for s in (1, -1):
            t = trade(d, s)
            if t: allrows.append(dict(pair=sym, d=d, s=s, **t))
    if sym == 'EURUSD':                                   # boundary: recompute the first confluence trigger by hand
        X0 = [r for r in rows if r['kind'] == 'conf'][0]; d0 = X0['d']; past = C[C.index < d0].iloc[-120:]
        assert (X0['s'] > 0 and C[d0] > past.max()) or (X0['s'] < 0 and C[d0] < past.min())
        print(f"boundary OK EURUSD {d0.date()} dir {X0['s']:+d}: close {C[d0]:.5f} vs 120-day {'max' if X0['s'] > 0 else 'min'} {(past.max() if X0['s'] > 0 else past.min()):.5f}")

X = pd.DataFrame(rows); A = pd.DataFrame(allrows); X['half'] = np.where(X.d.dt.year <= 2021, 'A', 'B')
Cf = X[X.kind == 'conf']; Sg = X[X.kind == 'single']
print(f"confluence events {len(Cf)} ({Cf.pair.value_counts().to_dict()}); single-lookback events {len(Sg)}")
out = {}; ps = []
for H in ('H1', 'H3'):
    v = Cf[H + 'bp']; t = stats.ttest_1samp(v, 0); p = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
    sim = []
    for _ in range(1000):
        m = []
        for (pr, s), g in Cf.groupby(['pair', 's']):
            m.append(A[(A.pair == pr) & (A.s == s)][H + 'bp'].sample(len(g), random_state=int(rng.integers(1e9))).values)
        sim.append(np.concatenate(m).mean())
    out[H] = dict(n=len(v), mean_bp=v.mean(), median_bp=v.median(), win=(v > 0).mean(), p=p, pips_by_pair=Cf.groupby('pair')[H].mean().round(2).to_dict(),
                  bp_by_pair=Cf.groupby('pair')[H + 'bp'].mean().round(2).to_dict(), halves=Cf.groupby('half')[H + 'bp'].mean().round(2).to_dict(),
                  by_year=Cf.groupby(Cf.d.dt.year)[H + 'bp'].mean().round(2).to_dict(), placebo95=float(np.percentile(sim, 95)),
                  single_bp=Sg[H + 'bp'].mean(), by_dir=Cf.groupby('s')[H + 'bp'].mean().round(2).to_dict())
    ps.append(p)
o = np.argsort(ps); h = [0, 0]; h[o[0]] = min(1, 2 * ps[o[0]]); h[o[1]] = max(h[o[0]], ps[o[1]])
for j, H in enumerate(('H1', 'H3')):
    r = out[H]; r['holm'] = h[j]
    r['PASS'] = bool(r['holm'] < .05 and min(r['halves'].values()) > 0 and min(r['bp_by_pair'].values()) > 0 and r['mean_bp'] > r['placebo95'] and r['mean_bp'] > r['single_bp'])
    print(f"\n{H}: confluence follow {r['mean_bp']:+.2f} bp net (median {r['median_bp']:+.2f}, win {r['win']:.0%}, n {r['n']}), one-sided p {r['p']:.3f}, Holm {r['holm']:.3f}\n"
          f"  by pair pips {r['pips_by_pair']} / bp {r['bp_by_pair']}; halves {r['halves']}; by year {r['by_year']}; by direction {r['by_dir']}\n"
          f"  placebo 95th {r['placebo95']:+.2f} bp; single-lookback breaks {r['single_bp']:+.2f} bp -> PASS {r['PASS']}")
json.dump(out, open('reports/fxe_4_results.json', 'w'), indent=1, default=float)
