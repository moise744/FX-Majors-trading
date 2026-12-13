"""FXE-2 per reports/PREREG_FXE_2_TREASURY_AUCTION_FX.md. Discovery 2020-2023 only."""
import json, re, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

NY = 'America/New_York'; rng = np.random.default_rng(0)
PAIRS = {'USDJPY': (0.01, 1.2), 'EURUSD': (0.0001, 1.0)}
BARS = {}
for sym in PAIRS:
    b = load_range(sym, '2020-01-01', '2023-12-31'); b = b[b.volume > 0].copy()
    b['spread'] = b.spread.fillna(b.spread.median()); BARS[sym] = b    # standing missing-ask rule


def px(sym, d, hm):
    """close and spread of the bar that STARTS at d hm NY (fallback: last bar before, within 15 min)."""
    b = BARS[sym]; ts = pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}', tz=NY).tz_convert('UTC')
    i = b.index.searchsorted(ts, side='right') - 1
    if i < 0 or ts - b.index[i] > pd.Timedelta(minutes=15): return None
    return b.close.iloc[i], b.spread.iloc[i]


def leg(sym, d0, h0, d1, h1, dirn, nights=0):
    pip, mrt = PAIRS[sym]; a, z = px(sym, d0, h0), px(sym, d1, h1)
    if a is None or z is None: return np.nan
    (p0, s0), (p1, s1) = a, z
    g = (p1 - p0 - s0) / pip if dirn > 0 else (p0 - p1 - s1) / pip
    net = g - max(0.0, mrt - (s0 + s1) / pip)
    if nights:
        r = POL.asof(pd.Timestamp(d0)); base, quote = sym[:3], sym[3:]
        diff = r[base] - r[quote]                                  # long base earns base - quote
        net += (dirn * diff - 1.0) / 100 / 365 * nights * p0 / pip
    return net


POL = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
A = pd.read_csv('../MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv', parse_dates=['auctionDate'])
def tenor(s):
    y = int(re.search(r'(\d+)-Year', s).group(1)); m = re.search(r'(\d+)-Month', s)
    return round(y + (int(m.group(1)) / 12 if m else 0))
A['tenor'] = A.securityTerm.map(tenor)
A = A[A.tenor.isin([5, 7, 10, 20, 30]) & (A.closingTimeCompetitive == '01:00 PM')].dropna(subset=['bidToCoverRatio']).sort_values('auctionDate')
A['ind'] = A.indirectBidderAccepted / A.competitiveAccepted
cz = lambda x: (x - x.shift(1).rolling(8, min_periods=6).mean()) / x.shift(1).rolling(8, min_periods=6).std()
A['s'] = A.groupby('tenor').bidToCoverRatio.transform(cz); A['s2'] = A.groupby('tenor').ind.transform(cz)
A['S'] = (A.s + A.s2) / 2
S = A.dropna(subset=['S']).groupby(A.auctionDate.dt.normalize()).S.mean()
bd = pd.bdate_range('2020-01-01', '2024-01-05')
nxt = {d: bd[i + 1] for i, d in enumerate(bd[:-1])}


def day_row(d, sgn):
    dj = -sgn; de = +sgn; n1 = nxt.get(d)
    fri = d.weekday() == 4
    t2 = leg('USDJPY', d, '13:01', d, '16:49', dj) if fri else leg('USDJPY', d, '13:01', n1, '12:59', dj, nights=(n1 - d).days * (3 if d.weekday() == 2 else 1))
    a, z = px('USDJPY', d, '12:59'), px('USDJPY', d, '13:01')
    return dict(T1=leg('USDJPY', d, '13:01', d, '16:49', dj), T2=t2, T3=leg('EURUSD', d, '13:01', d, '16:49', de),
                T1_d5=leg('USDJPY', d, '13:04', d, '16:49', dj), T1_d15=leg('USDJPY', d, '13:14', d, '16:49', dj),
                react=(z[0] - a[0]) / 0.01 if a and z else np.nan)


rows = [dict(d=d, S=v, **day_row(d, np.sign(v))) for d, v in S.items() if pd.Timestamp('2020-01-01') <= d <= pd.Timestamp('2023-12-29') and v != 0]
X = pd.DataFrame(rows).dropna(subset=['T1']); X['half'] = np.where(X.d.dt.year <= 2021, 'A', 'B')
# boundary: one T1 trade by hand
e = X.iloc[0]; b = BARS['USDJPY']
t0 = pd.Timestamp(f'{e.d.date()} 13:01', tz=NY).tz_convert('UTC'); t1 = pd.Timestamp(f'{e.d.date()} 16:49', tz=NY).tz_convert('UTC')
r0, r1 = b.loc[b.index <= t0].iloc[-1], b.loc[b.index <= t1].iloc[-1]; dj = -np.sign(e.S)
g = (r1.close - r0.close - r0.spread) / .01 if dj > 0 else (r0.close - r1.close - r1.spread) / .01
assert abs(g - max(0, 1.2 - (r0.spread + r1.spread) / .01) - e.T1) < 1e-9
print(f'boundary OK {e.d.date()} S {e.S:+.2f} T1 {e.T1:+.2f} pips; auction days {len(X)}')
print(f'T0 positive control: Spearman(S, USDJPY 12:59->13:01) {stats.spearmanr(X.S, X.react, nan_policy="omit").correlation:+.3f} '
      f'(p {stats.spearmanr(X.S, X.react, nan_policy="omit").pvalue:.4f}); mean |react| {X.react.abs().mean():.2f} pips')

# placebo pools: non-auction business days, same clock, both directions precomputed
non = [d for d in bd if pd.Timestamp('2020-01-01') <= d <= pd.Timestamp('2023-12-29') and d not in S.index]
P = {k: [] for k in ('T1', 'T2', 'T3')}
for d in non:
    for sg in (1, -1):
        r = day_row(d, sg); [P[k].append((d, sg, r[k])) for k in P]
out = {}; ps = []
for k in ('T1', 'T2', 'T3'):
    v = X[k].dropna(); t = stats.ttest_1samp(v, 0); p = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
    pool = pd.DataFrame(P[k], columns=['d', 'sg', 'v']).dropna(); byday = pool.groupby('d')
    days = list(byday.groups)
    sim = []
    for _ in range(1000):
        pick = rng.choice(len(days), len(v), replace=False); sg = rng.choice([1, -1], len(v))
        sim.append(np.mean([pool.v[byday.groups[days[i]]][pool.sg[byday.groups[days[i]]] == s].iloc[0] for i, s in zip(pick, sg)]))
    terc = pd.qcut(X.loc[v.index, 'S'].abs(), 3, labels=['low', 'mid', 'high'])
    out[k] = dict(n=len(v), mean=v.mean(), median=v.median(), p=p, halves=X.loc[v.index].groupby('half')[k].mean().round(2).to_dict(),
                  by_year=X.loc[v.index].groupby(X.d.dt.year)[k].mean().round(2).to_dict(), placebo95=float(np.percentile(sim, 95)),
                  dose=v.groupby(terc, observed=True).mean().round(2).to_dict())
    ps.append(p)
o = np.argsort(ps); h = np.zeros(3); run = 0
for r, i in enumerate(o): run = max(run, min(1, (3 - r) * ps[i])); h[i] = run
for j, k in enumerate(('T1', 'T2', 'T3')):
    r = out[k]; r['holm'] = h[j]
    r['PASS'] = bool(r['holm'] < .05 and min(r['halves'].values()) > 0 and r['mean'] > r['placebo95'] and r['dose']['high'] >= r['dose']['low'])
    print(f"\n{k}: mean {r['mean']:+.2f} pips (median {r['median']:+.2f}, n {r['n']}), one-sided p {r['p']:.3f}, Holm {r['holm']:.3f}; halves {r['halves']}; "
          f"by year {r['by_year']}\n  placebo 95th {r['placebo95']:+.2f}; dose |S| terciles {r['dose']} -> PASS {r['PASS']}")
print('\ndelay curve USDJPY (descriptive): 13:01', round(X.T1.mean(), 2), '| 13:04', round(X.T1_d5.mean(), 2), '| 13:14', round(X.T1_d15.mean(), 2))
json.dump(out, open('reports/fxe_2_results.json', 'w'), indent=1, default=float)
