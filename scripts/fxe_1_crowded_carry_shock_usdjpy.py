"""FXE-1 per reports/PREREG_FXE_1_CROWDED_CARRY_SHOCK_USDJPY.md. Discovery 2020-2023 only (no V1/V2/V3 prices loaded)."""
import json, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range
from engine.pit import cot_first_known

NY = 'America/New_York'; PIP = 0.01; MIN_RT = 1.2
MNQ = '../MNQ-Futures-trading/data'
rng = np.random.default_rng(0)

# --- prices (discovery only) ---
B = load_range('USDJPY', '2020-01-01', '2023-12-31')
B = B[B.volume > 0].copy()
MED_SP = B.spread.median(); N_FILL = int(B.spread.isna().sum()); B['spread'] = B.spread.fillna(MED_SP)   # standing rule (FXF-1): missing-ask days -> median spread
idx = B.index.values


def at(ts):
    ts = pd.Timestamp(ts).tz_convert('UTC')
    i = np.searchsorted(idx, ts.to_datetime64(), side='right') - 1
    if i < 0 or (ts - B.index[i]) > pd.Timedelta(minutes=15): return None
    r = B.iloc[i]; return r.close, r.spread


# --- VIX (first-known 16:15 ET on its date) ---
V = pd.read_csv(f'{MNQ}/cboe/VIX_History.csv'); V['d'] = pd.to_datetime(V.DATE, format='%m/%d/%Y')
V = V.set_index('d').CLOSE.astype(float); lv = np.log(V).diff()
q80 = lv.shift(1).rolling(250).quantile(0.8); q20 = lv.shift(1).rolling(250).quantile(0.2)

# --- COT crowding (published Friday 15:30 ET) ---
C = pd.read_csv(f'{MNQ}/cftc_cot/usdjpy_tff_weekly.csv', parse_dates=['report_date'])
C['crowd'] = -C.net_lev_position / C.open_interest
C['q67'] = C.crowd.shift(1).rolling(156).quantile(2 / 3)
C['known'] = cot_first_known(C.report_date).values
C['known'] = pd.to_datetime(C['known'], utc=True)

pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD').ffill()
bdays = pd.bdate_range('2020-01-01', '2024-01-10')


def ny(d, hm): return pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}', tz=NY)


def trade(d, h):
    """short USDJPY from d 17:15 NY to the h-th next business day 16:50 NY, capped at Friday 16:30."""
    k = bdays.get_loc(d) if d in bdays else None
    if k is None or k + h >= len(bdays): return None
    t0 = ny(d, '17:15'); ex_day = bdays[k + h]; t1 = ny(ex_day, '16:50')
    fri = d + pd.Timedelta(days=(4 - d.weekday()) % 7)
    if ex_day > fri: ex_day, t1 = fri, ny(fri, '16:30')
    if t1 <= t0: return None
    a, b = at(t0), at(t1)
    if a is None or b is None: return None
    (p0, s0), (p1, s1) = a, b
    entry = p0; ex = p1 + s1                                   # sell at bid, buy back at ask
    gross = (entry - ex) / PIP
    extra = max(0.0, MIN_RT - (s0 + s1) / PIP)
    nights = (ex_day - d).days; nights += 2 * sum(1 for i in range(nights) if (d + pd.Timedelta(days=i)).weekday() == 2)
    diff = pol.JPY.asof(d) - pol.USD.asof(d)                   # short USDJPY earns JPY - USD
    swap = (diff - 1.0) / 100 / 365 * nights * p0 / PIP
    return gross - extra + swap, gross - extra, nights


rows = []
for d in bdays[(bdays >= '2020-01-01') & (bdays <= '2023-12-29')]:
    if d not in lv.index or np.isnan(q80.get(d, np.nan)): continue
    known = C[C.known <= ny(d, '16:15').tz_convert('UTC')]
    if known.empty or np.isnan(known.q67.iloc[-1]): continue
    c = known.iloc[-1]
    r1, r3 = trade(d, 1), trade(d, 3)
    if r1 is None or r3 is None: continue
    rows.append(dict(d=d, lv=lv[d], shock=lv[d] > q80[d], fall=lv[d] < q20[d], crowd=c.crowd, crowded=c.crowd >= c.q67,
                     cot_date=c.report_date, H1=r1[0], H1x=r1[1], H3=r3[0], H3x=r3[1], n3=r3[2]))
X = pd.DataFrame(rows); X['half'] = np.where(X.d.dt.year <= 2021, 'A 2020-21', 'B 2022-23')

# --- boundary check: recompute one crowded-shock H1 trade by hand from raw bars ---
e = X[X.shock & X.crowded].iloc[0]; t0 = ny(e.d, '17:15').tz_convert('UTC')
raw = load_range('USDJPY', str(e.d.date()), str((e.d + pd.Timedelta(days=4)).date())); raw = raw[raw.volume > 0].copy(); raw['spread'] = raw.spread.fillna(MED_SP)
r0 = raw[raw.index <= t0].iloc[-1]; t1 = ny(bdays[bdays.get_loc(e.d) + 1], '16:50').tz_convert('UTC'); r1 = raw[raw.index <= t1].iloc[-1]
g = (r0.close - (r1.close + r1.spread)) / PIP
assert abs(g - max(0, MIN_RT - (r0.spread + r1.spread) / PIP) - e.H1x) < 1e-9, (g, e.H1x)
print(f'boundary OK: {e.d.date()} COT {e.cot_date.date()} entry {r0.close:.3f} exit ask {r1.close + r1.spread:.3f} -> H1 ex-swap {e.H1x:+.2f} pips')
print(f'missing-spread minutes filled with the median ({MED_SP / PIP:.2f} pips): {N_FILL}')
print(f'decision days {len(X)}; shocks {int(X.shock.sum())}; crowded shocks {int((X.shock & X.crowded).sum())}; uncrowded shocks {int((X.shock & ~X.crowded).sum())}')

out = {}
for H in ['H1', 'H3']:
    cs = X[X.shock & X.crowded][H]; us = X[X.shock & ~X.crowded][H]
    t = stats.ttest_ind(cs, us, equal_var=False); p = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
    halves = X[X.shock & X.crowded].groupby('half')[H].mean().round(2).to_dict()
    pool = X[~X.shock & X.crowded][H].values
    plac = np.percentile([rng.choice(pool, len(cs), replace=False).mean() for _ in range(1000)], 95)
    fall = X[X.fall & X.crowded][H].mean()
    out[H] = dict(n_cs=len(cs), n_us=len(us), cs=cs.mean(), us=us.mean(), D=cs.mean() - us.mean(), p=p, halves=halves,
                  cs_exswap=X[X.shock & X.crowded][H + 'x'].mean(), placebo95=plac, F1=us.mean() <= 0,
                  fall_crowded=fall, F2=fall <= cs.mean(), by_year=X[X.shock & X.crowded].groupby(X.d.dt.year)[H].mean().round(1).to_dict())
ps = [out['H1']['p'], out['H3']['p']]; o = np.argsort(ps); holm = [0, 0]
holm[o[0]] = min(1, 2 * ps[o[0]]); holm[o[1]] = max(holm[o[0]], min(1, ps[o[1]]))
for k, H in enumerate(['H1', 'H3']):
    r = out[H]; r['holm'] = holm[k]
    r['PASS'] = bool(r['holm'] < .05 and all(v > 0 for v in r['halves'].values()) and len(r['halves']) == 2 and r['cs'] > r['placebo95'] and r['F1'] and r['F2'])
    print(f"\n{H}: crowded shock {r['cs']:+.2f} pips (n {r['n_cs']}; ex-swap {r['cs_exswap']:+.2f}) vs uncrowded shock {r['us']:+.2f} (n {r['n_us']}); "
          f"D {r['D']:+.2f}, one-sided p {r['p']:.3f}, Holm {r['holm']:.3f}\n  halves {r['halves']}; by year {r['by_year']}\n"
          f"  placebo 95th (crowded non-shock days) {r['placebo95']:+.2f}; F1 uncrowded<=0 {r['F1']}; crowded VIX-fall {r['fall_crowded']:+.2f} -> F2 {r['F2']}\n  PASS {r['PASS']}")
X['ct'] = pd.qcut(X.crowd, 3, labels=['low', 'mid', 'high'])
print('\ndose (descriptive, shock days, H1 / H3 by full-sample crowding tercile):\n', X[X.shock].groupby('ct', observed=True)[['H1', 'H3']].agg(['mean', 'size']).round(2).to_string())
print('all days short USDJPY H1 mean (baseline):', round(X.H1.mean(), 2), '| shock days all:', round(X[X.shock].H1.mean(), 2))
json.dump(out, open('reports/fxe_1_results.json', 'w'), indent=1, default=lambda v: v if not isinstance(v, (np.bool_, np.floating)) else v.item())
