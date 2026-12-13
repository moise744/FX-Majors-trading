"""FXF-14 per reports/PREREG_FXF_14_FED_NET_LIQUIDITY_USD.md (incl. addendum): Fed net liquidity -> USD next week.
NL = WALCL - TGA - RRP(Others), H.4.1 Wednesday levels (first known Thursday 16:30 ET). Decision Friday 16:30 ET.
Outcome: 7-pair USD index, Sunday 17:30 ET -> Friday 16:00 ET of the following week. Two-era 2015-2023."""
import sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, '.')
from engine.usd_index import Mids

NY = 'America/New_York'
def ny(day, hhmm): return pd.Timestamp(f'{pd.Timestamp(day).date()} {hhmm}').tz_localize(NY).tz_convert('UTC')

L = pd.read_csv('data/fed_liquidity/h41_nl_2013_2023.csv', parse_dates=['date']).sort_values('date').reset_index(drop=True)
L['nl'] = (L.walcl - L.tga - L.rrp) / 1e3                      # USD billions (H.4.1 values are in millions)
assert (L.date.dt.dayofweek == 2).all(), 'H.4.1 Wednesday levels expected'
for k, lag in (('L1', 1), ('L2', 4)):
    ch = L.nl.diff(lag)
    sd = L.nl.diff(1).rolling(52, min_periods=40).std().shift(0)   # SD of 1-week changes over the prior 52 weeks (incl. this one: known at t)
    L[k] = ch / (sd * np.sqrt(lag))
L['fri'] = L.date + pd.Timedelta(days=2)                        # decision Friday (after Thursday 16:30 release)
L = L[(L.fri >= '2015-01-02') & (L.fri <= '2023-12-22')].reset_index(drop=True)

M = Mids('2015-01-01', '2024-01-05')
rows = []
for _, r in L.iterrows():
    sun = r.fri + pd.Timedelta(days=2); nfri = r.fri + pd.Timedelta(days=7)
    t0, t1 = ny(sun, '17:30'), ny(nfri, '16:00')
    c0, c1 = ny(r.fri - pd.Timedelta(days=5), '17:30'), ny(r.fri, '16:00')          # same (signal) week, contemporaneous check
    rows.append(dict(fri=r.fri, L1=r.L1, L2=r.L2, usd=M.usd_ret(t0, t1), usd_same=M.usd_ret(c0, c1),
                     b0=M.at('EURUSD', t0, 'bid'), s0=M.at('EURUSD', t0, 'sp'), b1=M.at('EURUSD', t1, 'bid'), s1=M.at('EURUSD', t1, 'sp')))
T = pd.DataFrame(rows).dropna(subset=['usd', 'L1', 'L2']).reset_index(drop=True)
T['sub'] = pd.cut(T.fri.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print(f'weeks {len(T)}  ({T.fri.min().date()} .. {T.fri.max().date()})')

# boundary self-check of the timing: decision Friday is 2 days after the H.4.1 Wednesday
assert ((T.fri.dt.dayofweek) == 4).all()

res = {}
for k in ('L1', 'L2'):
    rho, p2 = stats.spearmanr(T[k], T.usd)
    p1 = p2 / 2 if rho < 0 else 1 - p2 / 2
    subs = T.groupby('sub', observed=True).apply(lambda g: stats.spearmanr(g[k], g.usd)[0]).round(3).to_dict()
    res[k] = (rho, p1, subs)
pv = sorted((res[k][1], k) for k in res)
holm = {}
m = len(pv); prev = 0
for i, (p, k) in enumerate(pv):
    prev = max(prev, min(1, (m - i) * p)); holm[k] = prev
print('\nPRIMARY (pre-registered: rho < 0, same sign in all 4 sub-periods, Holm one-sided p < .05)')
for k in ('L1', 'L2'):
    rho, p1, subs = res[k]
    allneg = all(v < 0 for v in subs.values())
    verdict = 'PASS' if (rho < 0 and allneg and holm[k] < .05) else 'FAIL'
    print(f'{k}: rho {rho:+.3f}  one-sided p {p1:.3f}  Holm {holm[k]:.3f}  by sub-period {subs}  -> {verdict}')

print('\nCHECKS')
for k in ('L1', 'L2'):
    print(f'{k}: contemporaneous rho(signal, same-week USD) {stats.spearmanr(T[k], T.usd_same, nan_policy="omit")[0]:+.3f}; '
          f'lag-1 autocorrelation {T[k].autocorr():+.3f}')
rng = np.random.default_rng(14)
for k in ('L1', 'L2'):
    real = abs(res[k][0]); sims = [abs(stats.spearmanr(rng.permutation(T[k].values), T.usd)[0]) for _ in range(1000)]
    print(f'{k}: placebo |rho| real {real:.3f} vs shuffled 95th pct {np.percentile(sims, 95):.3f}')

pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
def eur_trade(r, dirn):                                         # dirn +1 = long EURUSD (USD weaker)
    entry = r.b0 + (r.s0 if dirn > 0 else 0); ex = r.b1 + (r.s1 if dirn < 0 else 0)
    gross = dirn * (ex - entry) / 1e-4; cost = max(0.0, 1.0 - (r.s0 + r.s1) / 1e-4)
    diff = pol.EUR.asof(r.fri) - pol.USD.asof(r.fri)
    swap = (dirn * diff - 1.0) / 100 / 365 * 7 * r.b0 / 1e-4  # 5 nights incl. the triple Wednesday roll = 7 days
    return gross - cost + swap, gross - cost
print('\nTRADE (descriptive): EURUSD long if z > 1, short if z < -1, Sunday 17:30 -> Friday 16:00')
for k in ('L1', 'L2'):
    X = T[(T[k].abs() > 1)].dropna(subset=['b0', 'b1']).copy()
    X['dirn'] = np.where(X[k] > 1, 1, -1)
    out = X.apply(lambda r: eur_trade(r, r.dirn), axis=1, result_type='expand'); X['net'], X['exsw'] = out[0], out[1]
    X['mirror'] = X.apply(lambda r: eur_trade(r, -r.dirn)[0], axis=1)
    print(f'{k}: n {len(X)}  net {X.net.mean():+.2f} pips (ex-swap {X.exsw.mean():+.2f}, median {X.net.median():+.2f}, win {(X.net > 0).mean():.0%}); '
          f'mirror {X.mirror.mean():+.2f}; by sub-period {X.groupby("sub", observed=True).net.mean().round(1).to_dict()}')
T.to_csv('reports/fxf_14_weeks.csv', index=False)
