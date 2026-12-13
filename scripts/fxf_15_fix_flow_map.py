"""FXF-15 per reports/PREREG_FXF_15_FIX_FLOW_MAP.md. Two-era 2015-2023 (2024-25 untouched). Mid prices; all-in pip costs."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.corpus import load_range

PIP = {'USDJPY': 0.01, 'EURUSD': 1e-4, 'GBPUSD': 1e-4}
COST = {'USDJPY': 1.2, 'EURUSD': 1.0, 'GBPUSD': 1.5}
DATA = {}
for s in PIP:
    P = load_range(s, '2015-01-01', '2023-12-31')
    sp = P.spread.fillna(P.spread.median())
    DATA[s] = (P.index, (P.close + sp / 2).values, (P.open + sp / 2).values)
    print(s, len(P))


def px(sym, ts, kind):
    idx, mc, mo = DATA[sym]
    if kind == 'close':
        i = idx.searchsorted(ts, side='right') - 1
        return mc[i] if i >= 0 and ts - idx[i] <= pd.Timedelta(minutes=10) else np.nan
    i = idx.searchsorted(ts, side='left')
    return mo[i] if i < len(idx) and idx[i] - ts <= pd.Timedelta(minutes=10) else np.nan


def T(day, hhmm, tz):
    return pd.Timestamp(f'{day.date()} {hhmm}', tz=tz).tz_convert('UTC')


days = pd.bdate_range('2015-01-02', '2023-12-29')
# gotobi (Japanese calendar dates): 5/10/15/20/25 and last business day; weekend -> previous Friday
gotobi = set()
for m in pd.period_range('2015-01', '2023-12', freq='M'):
    for dd in (5, 10, 15, 20, 25):
        d = pd.Timestamp(m.year, m.month, dd)
        while d.dayofweek >= 5: d -= pd.Timedelta(days=1)
        gotobi.add(d.normalize())
    gotobi.add(pd.bdate_range(m.start_time, m.end_time)[-1].normalize())

TESTS = {'F1': ('USDJPY', 'Asia/Tokyo', None, ('09:00', '09:55'), 'fixed_long'),
         'F2': ('USDJPY', 'Asia/Tokyo', None, ('09:56', '11:00'), 'fixed_short'),
         'F3': ('USDJPY', 'Asia/Tokyo', ('09:45', '09:55'), ('09:56', '11:00'), 'fade'),
         'F4': ('EURUSD', 'Europe/Berlin', ('14:05', '14:15'), ('14:16', '15:15'), 'fade'),
         'F5': ('EURUSD', 'America/New_York', ('09:50', '10:00'), ('10:01', '11:00'), 'fade'),
         'F6': ('USDJPY', 'America/New_York', ('09:50', '10:00'), ('10:01', '11:00'), 'fade'),
         'F7': ('EURUSD', 'Europe/London', ('08:00', '08:04'), ('08:05', '12:00'), 'follow'),
         'F8': ('GBPUSD', 'Europe/London', ('08:00', '08:04'), ('08:05', '12:00'), 'follow')}
rng = np.random.default_rng(15)
res = {}
for k, (sym, tz, win, hold, mode) in TESTS.items():
    rows = []
    for d in days:
        if mode == 'follow':
            w0 = px(sym, T(d, win[0], tz), 'open'); w1 = px(sym, T(d, win[1], tz), 'close')
        elif win:
            w0 = px(sym, T(d, win[0], tz), 'close'); w1 = px(sym, T(d, win[1], tz), 'close')
        else:
            w0 = w1 = 0.0
        e = px(sym, T(d, hold[0], tz), 'open'); x = px(sym, T(d, hold[1], tz), 'close')
        if np.isnan([w0, w1, e, x]).any(): continue
        rows.append(dict(day=d, M=(w1 - w0) / PIP[sym] if win else 0.0, fwd=(x - e) / PIP[sym], gob=d.normalize() in gotobi))
    D = pd.DataFrame(rows)
    D = D[D.day >= '2015-01-01'].reset_index(drop=True) if mode.startswith('fixed') else D
    D['sub'] = pd.cut(D.day.dt.year, [2013, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
    if mode.startswith('fixed'):
        s = 1 if mode == 'fixed_long' else -1
        D['net'] = s * D.fwd - COST[sym]
        g, ng = D[D.gob], D[~D.gob]
        t = stats.ttest_1samp(g.net, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
        diff = stats.ttest_ind(g.net, ng.net, equal_var=False)
        subs = g.groupby('sub', observed=True).net.mean(); dsub = subs - ng.groupby('sub', observed=True).net.mean()
        ok_sub = bool((subs > 0).all() and (dsub > 0).all())
        res[k] = dict(p1=p1, ok=ok_sub)
        print(f"{k} {sym} {mode} gotobi: n {len(g)} net {g.net.mean():+.2f} pips (non-gotobi {ng.net.mean():+.2f}; diff p {diff.pvalue:.3f}) | "
              f"by sub {subs.round(2).to_dict()} | diff by sub {dsub.round(2).to_dict()}")
    else:
        D = D.sort_values('day').reset_index(drop=True)
        cut = D.M.abs().shift(1).rolling(250, min_periods=120).quantile(2 / 3)
        X = D[(D.M.abs() > cut) & (D.day >= '2015-01-01')].copy()
        sgn = np.sign(X.M) * (1 if mode == 'follow' else -1)
        X['net'] = sgn * X.fwd - COST[sym]
        t = stats.ttest_1samp(X.net, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2
        sims = [(rng.choice([-1, 1], len(X)) * X.fwd - COST[sym]).mean() for _ in range(1000)]
        subs = X.groupby('sub', observed=True).net.mean()
        res[k] = dict(p1=p1, ok=bool((subs > 0).all() and X.net.mean() > np.percentile(sims, 95)))
        rho = stats.spearmanr(D.M, D.fwd)[0]
        print(f"{k} {sym} {mode}: trades {len(X)} net {X.net.mean():+.2f} pips (gross {X.net.mean() + COST[sym]:+.2f}) | placebo95 {np.percentile(sims, 95):+.2f} | "
              f"rho(all days) {rho:+.3f} | by sub {subs.round(2).to_dict()}")
h = dict(zip(res, multipletests([v['p1'] for v in res.values()], method='holm')[1]))
print('\n' + ' | '.join(f"{k}: Holm {h[k]:.3f} PASS {res[k]['ok'] and h[k] < .05}" for k in res))
