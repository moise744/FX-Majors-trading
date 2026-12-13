"""FXF-11 per reports/PREREG_FXF_11_CPI_ANTICIPATION.md (two-era discovery 2015-2023)."""
import json, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, '.')
from engine.corpus import load_range
from engine.usd_index import Mids
NY = 'America/New_York'; PIP = 1e-4
J = json.load(open('data/prerelease/cleveland_nowcast/nowcast_month_2026-10-02.json'))
rows = []
for ch in J:
    ty, tm = map(int, ch['chart']['subcaption'].split('-'))
    cats = [c for c in ch['categories'][0]['category'] if not c.get('vline')]
    def dt(lbl):
        m, d = map(int, lbl.split('/')); y = ty + (1 if m < tm else 0); return pd.Timestamp(y, m, d)
    ser = {s['seriesname']: [(dt(c['label']), float(e['value'])) for c, e in zip(cats, s['data']) if e.get('value') not in (None, '')] for s in ch['dataset']}
    act = ser.get('Actual CPI Inflation', [])
    if not act: continue
    rel = act[0][0]; pre = [(d, v) for d, v in ser.get('CPI Inflation', []) if d < rel]
    if not pre: continue
    rows.append(dict(target=f'{ty}-{tm:02d}', rel=rel, actual=act[0][1], now=pre[-1][1], now_date=pre[-1][0]))
N = pd.DataFrame(rows).sort_values('rel').reset_index(drop=True)
assert (N.now_date < N.rel).all() and (N.rel.dt.weekday < 5).all()
N['A'] = N.now - N.actual.shift(1); N['zA'] = N.A / N.A.shift(1).rolling(24, min_periods=12).std()
N = N[(N.rel >= '2015-01-01') & (N.rel <= '2023-12-31')].dropna(subset=['A'])
print('CPI releases', len(N), '| boundary', N.rel.iloc[0].date(), 'nowcast from', N.now_date.iloc[0].date(), 'A', round(N.A.iloc[0], 3))
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
rows = []
for y0, y1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    E = load_range('EURUSD', y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date())); E['spread'] = E.spread.fillna(E.spread.median())
    M = Mids(y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date()))
    for r in N[(N.rel >= y0) & (N.rel <= y1)].itertuples():
        d = r.rel; usd_dir = 1 if r.A > 0 else -1; dirn = -usd_dir            # EURUSD direction
        t_in, t_out = ny(d, '08:00'), ny(d, '09:00')
        W = E[(E.index >= t_in) & (E.index <= t_out)]
        if len(W) < 50: continue
        e = W.iloc[0]; entry = e.close + (e.spread if dirn > 0 else 0)
        stop = entry - dirn * 15 * PIP; fill = None; stopped = False
        for ts, b in W.iloc[1:].iterrows():
            lo_side = b.low if dirn > 0 else b.high + b.spread                # adverse extreme on the side we would exit
            if (dirn > 0 and lo_side <= stop) or (dirn < 0 and lo_side >= stop):
                rel_min = ts.tz_convert(NY).strftime('%H:%M') in ('08:30', '08:31')
                fill = lo_side if rel_min else stop - dirn * 0.5 * PIP; stopped = True; break
        x = W.iloc[-1]; ex_nostop = x.close + (x.spread if dirn < 0 else 0)
        ex = fill if stopped else ex_nostop
        cost_floor = max(0.0, 1.0 - (e.spread + x.spread) / PIP)
        net = dirn * (ex - entry) / PIP - cost_floor - 0.5; net_ns = dirn * (ex_nostop - entry) / PIP - cost_floor - 0.5
        hit = np.sign(M.usd_ret(ny(d, '08:29'), ny(d, '08:35'))) == usd_dir
        drift = M.usd_ret(ny(d - pd.offsets.BDay(1), '16:00'), ny(d, '08:29')) * usd_dir
        rows.append(dict(day=d, A=r.A, zA=r.zA, net=net, net_nostop=net_ns, stopped=stopped, hit=hit, drift=drift))
    del E, M
T = pd.DataFrame(rows); T['sub'] = pd.cut(T.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23']); T['era'] = np.where(T.day.dt.year <= 2019, '2015-19', '2020-23')
t = stats.ttest_1samp(T.net, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1.0
sub = T.groupby('sub', observed=True).net.mean().round(2).to_dict()
print(f"PRIMARY (with stop): n {len(T)} net {T.net.mean():+.2f} pips (median {T.net.median():+.2f}), one-sided p {p1:.3f} | sub-periods {sub} | stopped {T.stopped.mean():.0%}")
print(f"  without stop: {T.net_nostop.mean():+.2f} pips | by sub {T.groupby('sub', observed=True).net_nostop.mean().round(2).to_dict()}")
print(f"HIT RATE (anticipated direction = release-window move): {T.hit.mean():.1%} | by era {T.groupby('era').hit.mean().round(3).to_dict()} | binomial p {stats.binomtest(int(T.hit.sum()), len(T), 0.5, alternative='greater').pvalue:.3f}")
print(f"pre-release drift in the anticipated direction (prior 16:00 -> 08:29), mean bp {T.drift.mean():+.2f} | by era {T.groupby('era').drift.mean().round(2).to_dict()}")
B = T[T.zA.abs() > 1]; print(f"descriptive |zA|>1: n {len(B)} net {B.net.mean():+.2f} | hit {B.hit.mean():.1%}")
ok = p1 < .05 and len(sub) == 4 and all(v > 0 for v in sub.values()) and all(v > .5 for v in T.groupby('era').hit.mean())
print('PASS' if ok else 'FAIL (two-era bar)')
