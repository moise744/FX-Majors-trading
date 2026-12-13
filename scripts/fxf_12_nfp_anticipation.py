"""FXF-12 per reports/PREREG_FXF_12_NFP_ANTICIPATION.md (two-era discovery 2015-2023). Trade mechanics identical to FXF-11."""
import sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, '.')
from engine.corpus import load_range
from engine.usd_index import Mids
NY = 'America/New_York'; PIP = 1e-4
C = pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).sort_values('vintage_date')
NFP = pd.to_datetime(pd.read_csv('data/econ_calendar/nfp_release_dates.csv').iloc[:, 0]).sort_values().reset_index(drop=True)
rows = []
for i in range(1, len(NFP)):
    d, dp = NFP[i], NFP[i - 1]
    now = C[C.vintage_date < d].first_print.iloc[-4:]; prev = C[C.vintage_date < dp].first_print.iloc[-4:]
    if len(now) == 4 and len(prev) == 4: rows.append(dict(rel=d, A=-np.log(now.mean() / prev.mean())))
N = pd.DataFrame(rows); N['zA'] = N.A / N.A.shift(1).rolling(24, min_periods=12).std()
N = N[(N.rel >= '2015-01-01') & (N.rel <= '2023-12-31')]
print('payroll releases', len(N), '| boundary', N.rel.iloc[0].date(), 'A', round(N.A.iloc[0], 4))
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
rows = []
for y0, y1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    E = load_range('EURUSD', y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date())); E['spread'] = E.spread.fillna(E.spread.median())
    M = Mids(y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date()))
    for r in N[(N.rel >= y0) & (N.rel <= y1)].itertuples():
        d = r.rel; usd_dir = 1 if r.A > 0 else -1; dirn = -usd_dir
        W = E[(E.index >= ny(d, '08:00')) & (E.index <= ny(d, '09:00'))]
        if len(W) < 50: continue
        e = W.iloc[0]; entry = e.close + (e.spread if dirn > 0 else 0); stop = entry - dirn * 15 * PIP; stopped = False; fill = None
        for ts, b in W.iloc[1:].iterrows():
            adv = b.low if dirn > 0 else b.high + b.spread
            if (dirn > 0 and adv <= stop) or (dirn < 0 and adv >= stop):
                fill = adv if ts.tz_convert(NY).strftime('%H:%M') in ('08:30', '08:31') else stop - dirn * 0.5 * PIP; stopped = True; break
        x = W.iloc[-1]; ex_ns = x.close + (x.spread if dirn < 0 else 0); ex = fill if stopped else ex_ns
        cf = max(0.0, 1.0 - (e.spread + x.spread) / PIP)
        rows.append(dict(day=d, A=r.A, zA=r.zA, net=dirn * (ex - entry) / PIP - cf - 0.5, net_ns=dirn * (ex_ns - entry) / PIP - cf - 0.5, stopped=stopped,
                         hit=np.sign(M.usd_ret(ny(d, '08:29'), ny(d, '08:35'))) == usd_dir, drift=M.usd_ret(ny(d - pd.offsets.BDay(1), '16:00'), ny(d, '08:29')) * usd_dir))
    del E, M
T = pd.DataFrame(rows); T['sub'] = pd.cut(T.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23']); T['era'] = np.where(T.day.dt.year <= 2019, '2015-19', '2020-23')
t = stats.ttest_1samp(T.net, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1.0; sub = T.groupby('sub', observed=True).net.mean().round(2).to_dict()
print(f"PRIMARY (with stop): n {len(T)} net {T.net.mean():+.2f} pips (median {T.net.median():+.2f}), one-sided p {p1:.3f} | sub-periods {sub} | stopped {T.stopped.mean():.0%}")
print(f"  without stop {T.net_ns.mean():+.2f} | by sub {T.groupby('sub', observed=True).net_ns.mean().round(2).to_dict()}")
print(f"HIT RATE {T.hit.mean():.1%} | by era {T.groupby('era').hit.mean().round(3).to_dict()} | binomial p {stats.binomtest(int(T.hit.sum()), len(T), 0.5, alternative='greater').pvalue:.3f}")
print(f"pre-release drift in anticipated direction mean bp {T.drift.mean():+.2f} | by era {T.groupby('era').drift.mean().round(2).to_dict()}")
B = T[T.zA.abs() > 1]; print(f"descriptive |zA|>1: n {len(B)} net {B.net.mean():+.2f} hit {B.hit.mean():.1%}")
X = T[~((T.day >= '2020-04-01') & (T.day <= '2020-07-31'))]; print(f"descriptive ex-COVID: net {X.net.mean():+.2f} hit {X.hit.mean():.1%}")
ok = p1 < .05 and len(sub) == 4 and all(v > 0 for v in sub.values()) and all(v > .5 for v in T.groupby('era').hit.mean())
print('PASS' if ok else 'FAIL (two-era bar)')
