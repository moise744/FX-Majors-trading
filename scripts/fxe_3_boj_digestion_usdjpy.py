"""FXE-3 per reports/PREREG_FXE_3_BOJ_DIGESTION_USDJPY.md. Discovery 2020-2023 only."""
import json, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

JST, NY = 'Asia/Tokyo', 'America/New_York'; PIP = 0.01; MRT = 1.2; rng = np.random.default_rng(0)
B = load_range('USDJPY', '2020-01-01', '2023-12-31'); B = B[B.volume > 0].copy(); B['spread'] = B.spread.fillna(B.spread.median())
POL = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
EV = pd.read_csv('data/events/boj_policy_decisions.csv', parse_dates=['decision_date'])
EV = EV[EV.decision_date.between('2020-01-01', '2023-12-29')]
bd = pd.bdate_range('2020-01-01', '2024-01-10')


def at(ts):
    i = B.index.searchsorted(ts, side='right') - 1
    if i < 0 or ts - B.index[i] > pd.Timedelta(minutes=15): return None
    return B.close.iloc[i], B.spread.iloc[i]


def jst(d, hm): return pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}', tz=JST).tz_convert('UTC')


def event(d, sign=None):
    a, z = at(jst(d, '08:00')), at(jst(d, '16:30'))
    if a is None or z is None: return None
    K = (z[0] - a[0]) / PIP; s = sign if sign is not None else np.sign(K)
    if s == 0: return None
    k = bd.get_loc(d); out = dict(d=d, K=K, s=s)
    for H, h in (('H1', 1), ('H3', 3)):
        ed = bd[k + h]; t1 = jst(ed, '16:30')
        fri = d + pd.Timedelta(days=(4 - d.weekday()) % 7)
        if ed > fri: ed, t1 = fri, pd.Timestamp(f'{fri.date()} 16:30', tz=NY).tz_convert('UTC')
        e = at(t1)
        if e is None: return None
        (p0, s0), (p1, s1) = z, e
        g = (p1 - p0 - s0) / PIP if s > 0 else (p0 - p1 - s1) / PIP
        net = g - max(0.0, MRT - (s0 + s1) / PIP)
        nights = (ed - d).days; nights += 2 * sum((d + pd.Timedelta(days=i)).weekday() == 2 for i in range(nights))
        r = POL.asof(d); net += (s * (r.USD - r.JPY) - 1.0) / 100 / 365 * nights * p0 / PIP
        out[H] = net
    return out


X = pd.DataFrame([r for r in (event(d) for d in EV.decision_date) if r]); X['half'] = np.where(X.d.dt.year <= 2021, 'A', 'B')
# boundary by hand on the first event
e = X.iloc[0]; r0 = B[B.index <= jst(e.d, '08:00')].iloc[-1]; r1 = B[B.index <= jst(e.d, '16:30')].iloc[-1]
assert abs((r1.close - r0.close) / PIP - e.K) < 1e-9
print(f'boundary OK {e.d.date()}: 08:00 JST {r0.close:.3f} -> 16:30 JST {r1.close:.3f}, K {e.K:+.1f} pips; events {len(X)} of {len(EV)}')
print('events:', X.assign(t=X.d.dt.strftime('%y%m%d')).set_index('t')[['K', 'H1', 'H3']].round(1).to_dict('index'))

non = [d for d in bd if pd.Timestamp('2020-01-03') <= d <= pd.Timestamp('2023-12-26') and d not in set(EV.decision_date)]
P = pd.DataFrame([r for r in (event(d) for d in non) if r])
out = {}; ps = []
for H in ('H1', 'H3'):
    v = X[H]; t = stats.ttest_1samp(v, 0); p = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
    sim = [P[H].sample(len(v), random_state=int(rng.integers(1e9))).mean() for _ in range(1000)]
    rho = stats.spearmanr(X.K.abs(), v).correlation
    out[H] = dict(n=len(v), mean=v.mean(), median=v.median(), win=(v > 0).mean(), p=p, halves=X.groupby('half')[H].mean().round(1).to_dict(),
                  by_year=X.groupby(X.d.dt.year)[H].mean().round(1).to_dict(), placebo95=float(np.percentile(sim, 95)), placebo_mean=float(P[H].mean()),
                  dose_rho=rho, ex_20220922=X[X.d != '2022-09-22'][H].mean(), rho_K_follow=stats.spearmanr(X.K, X.s * v).correlation)
    ps.append(p)
o = np.argsort(ps); h = [0, 0]; h[o[0]] = min(1, 2 * ps[o[0]]); h[o[1]] = max(h[o[0]], ps[o[1]])
for j, H in enumerate(('H1', 'H3')):
    r = out[H]; r['holm'] = h[j]
    r['PASS'] = bool(r['holm'] < .05 and min(r['halves'].values()) > 0 and r['mean'] > r['placebo95'] and r['dose_rho'] >= 0)
    print(f"\n{H}: follow net {r['mean']:+.1f} pips (median {r['median']:+.1f}, win {r['win']:.0%}, n {r['n']}), one-sided p {r['p']:.3f}, Holm {r['holm']:.3f}\n"
          f"  halves {r['halves']}; by year {r['by_year']}; ex 2022-09-22 {r['ex_20220922']:+.1f}\n"
          f"  placebo (non-BoJ days) mean {r['placebo_mean']:+.1f}, 95th {r['placebo95']:+.1f}; dose rho(|K|, net) {r['dose_rho']:+.2f} -> PASS {r['PASS']}")
print(f"\nknee-jerk size: BoJ days median |K| {X.K.abs().median():.1f} pips vs non-BoJ days {P.K.abs().median():.1f}")
json.dump(out, open('reports/fxe_3_results.json', 'w'), indent=1, default=float)
