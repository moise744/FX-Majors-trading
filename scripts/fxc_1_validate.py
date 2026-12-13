"""FXC-1 one-shot validation per reports/FREEZE_FXC_1_US_STATE_WEEKLY.md. Usage: python scripts/fxc_1_validate.py V2  (2015-2019).
State construction imported verbatim from scripts/fxf_4_us_early_state_usd.py (everything before the price section)."""
import sys
import numpy as np, pandas as pd, holidays
from scipy import stats
sys.path.insert(0, '.')
SETS = {'V2': ('2015-01-01', '2019-12-31')}
name = sys.argv[1]; START, END = SETS[name]
src = open('scripts/fxf_4_us_early_state_usd.py', encoding='utf-8').read().split('M = Mids(')[0]
src = src.replace("days = pd.bdate_range('2019-01-02', '2023-12-29')", f"days = pd.bdate_range('2013-06-03', '{END}')")
exec(src)                                                    # builds I (items), S, Sz exactly as frozen
from engine.usd_index import Mids, USD_BASE
M = Mids(START, str((pd.Timestamp(END) + pd.Timedelta(days=10)).date()))
pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
us_h = holidays.US(years=range(2013, 2027))
rows = []
for mon in pd.date_range(START, END, freq='W-MON'):
    d = mon if mon not in us_h else mon + pd.Timedelta(days=1)
    if d not in Sz.index or np.isnan(Sz[d]): continue
    fri = mon + pd.Timedelta(days=4); t0 = ny(d, '17:15').tz_convert('UTC'); t1 = ny(fri, '16:00').tz_convert('UTC')
    usd = M.usd_ret(t0, t1); one = M.usd_ret(t0, ny(d + pd.offsets.BDay(1), '16:00').tz_convert('UTC'))
    b0, s0, b1, s1 = M.at('EURUSD', t0, 'bid'), M.at('EURUSD', t0, 'sp'), M.at('EURUSD', t1, 'bid'), M.at('EURUSD', t1, 'sp')
    if np.isnan([b0, b1]).any(): continue
    sig = 1 if Sz[d] > 1 else (-1 if Sz[d] < -1 else 0)          # +1 = USD long
    def eur_trade(usd_dir):
        dirn = -usd_dir                                          # EURUSD direction
        entry = b0 + (s0 if dirn > 0 else 0); ex = b1 + (s1 if dirn < 0 else 0)
        gross = dirn * (ex - entry) / 1e-4; cost = max(0.0, 1.0 - (s0 + s1) / 1e-4)
        diff = pol.EUR.asof(d) - pol.USD.asof(d)                 # long EURUSD earns EUR-USD differential
        swap = (dirn * diff - 1.0) / 100 / 365 * 6 * b0 / 1e-4
        return gross - cost + swap, gross - cost
    net, net_ex_swap = eur_trade(sig) if sig else (np.nan, np.nan)
    mirror = eur_trade(-sig)[0] if sig else np.nan
    rows.append(dict(week=d, Sz=Sz[d], sig=sig, usd=usd, one=one, net=net, net_ex_swap=net_ex_swap, mirror=mirror, b0=b0, b1=b1, s0=s0, s1=s1))
T = pd.DataFrame(rows); X = T[T.sig != 0].dropna(subset=['net'])
print(f'{name} {START}..{END}: weeks {len(T)}, trades {len(X)} (USD long {int((X.sig > 0).sum())}, short {int((X.sig < 0).sum())})')
t = stats.ttest_1samp(X.net, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
print(f"PRIMARY: EURUSD net {X.net.mean():+.2f} pips/trade (median {X.net.median():+.2f}, win {(X.net > 0).mean():.0%}), one-sided p {p1:.4f} -> {'PASS' if (p1 < .05 and X.net.mean() > 0) else 'FAIL'}")
print(f"   ex-swap {X.net_ex_swap.mean():+.2f} | by year {X.groupby(X.week.dt.year).net.mean().round(1).to_dict()}")
print(f"falsification 1 mirror rule: {X.mirror.mean():+.2f} pips (must lose)")
print(f"falsification 2 one-day USD move rho(Sz, next-day USD) {stats.spearmanr(T.Sz, T.one, nan_policy='omit')[0]:+.3f} (should be about 0)")
rng = np.random.default_rng(1); sigs = T.sig.values; vals = []
for _ in range(1000):
    sh = rng.permutation(sigs); m = []
    for s_, (_, r) in zip(sh, T.iterrows()):
        if s_ == 0: continue
        dirn = -s_; entry = r.b0 + (r.s0 if dirn > 0 else 0); ex = r.b1 + (r.s1 if dirn < 0 else 0)
        m.append(dirn * (ex - entry) / 1e-4 - max(0.0, 1.0 - (r.s0 + r.s1) / 1e-4))
    vals.append(np.mean(m))
print(f"falsification 3 placebo (1,000 shuffles, ex-swap): real ex-swap {X.net_ex_swap.mean():+.2f} vs placebo 95th pct {np.percentile(vals, 95):+.2f} -> {'beats' if X.net_ex_swap.mean() > np.percentile(vals, 95) else 'does NOT beat'}")
print(f"descriptive: rho(Sz, USD index Mon->Fri) {stats.spearmanr(T.Sz, T.usd, nan_policy='omit')[0]:+.3f}")
