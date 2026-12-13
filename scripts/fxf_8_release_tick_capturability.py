"""FXF-8 per reports/PREREG_FXF_8_RELEASE_TICK_CAPTURABILITY.md. `--coverage` prints data coverage only (no outcomes)."""
import os, sys, glob
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, '.')
from engine.ticks import decode_ticks
NY = 'America/New_York'; PIP = {'EURUSD': 1e-4, 'USDJPY': 1e-2}; POINT = {'EURUSD': 1e-5, 'USDJPY': 1e-3}
days = set(pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).vintage_date.dt.normalize())
for f in ('data/econ_calendar/nfp_release_dates.csv', 'data/econ_calendar/cpi_release_dates.csv'): days |= set(pd.to_datetime(pd.read_csv(f).iloc[:, 0]).dt.normalize())
days = sorted(d for d in days if pd.Timestamp('2015-01-01') <= d <= pd.Timestamp('2023-12-31'))
def load(sym, d):
    t0 = pd.Timestamp(f'{d.date()} 08:30').tz_localize(NY).tz_convert('UTC'); parts = []
    for hh in (t0.hour,):                                   # only the 08:30 hour (prereg addendum)
        f = f'data/ticks/{sym}/{d.date()}_{hh:02d}.bi5'
        if not os.path.exists(f): return None, t0
        parts.append(decode_ticks(open(f, 'rb').read(), pd.Timestamp(f'{d.date()} {hh:02d}:00', tz='UTC'), POINT[sym]))
    x = pd.concat(parts); return (x if len(x) else None), t0
if '--coverage' in sys.argv:
    def has(sym, d): return os.path.exists(f"data/ticks/{sym}/{d.date()}_{pd.Timestamp(f'{d.date()} 08:30').tz_localize(NY).tz_convert('UTC').hour:02d}.bi5")
    for sym in PIP:
        cov = pd.DataFrame({'sub': pd.cut([d.year for d in days], [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23']), 'ok': [has(sym, d) for d in days]})
        print(sym, 'coverage by sub-period:', cov.groupby('sub', observed=True).ok.mean().round(2).to_dict(), '| total', int(cov.ok.sum()), 'of', len(days))
    sys.exit()
def first_at(x, ts):
    i = x.index.searchsorted(ts); return x.iloc[i] if i < len(x) else None
def last_before(x, ts):
    i = x.index.searchsorted(ts) - 1; return x.iloc[i] if i >= 0 else None
rows, spreads = [], []
for d in days:
    for sym in PIP:
        x, t0 = load(sym, d)
        if x is None: continue
        ref = last_before(x, t0)
        if ref is None: continue
        refmid = (ref.ask + ref.bid) / 2; pip = PIP[sym]
        sp = {k: (lambda r: (r.ask - r.bid) / pip if r is not None else np.nan)(first_at(x, t0 + pd.Timedelta(seconds=s))) for k, s in (('m10', -10), ('p1', 1), ('p5', 5), ('p30', 30), ('p60', 60))}
        spreads.append(dict(day=d, sym=sym, **sp))
        for D in (1, 2, 5, 10, 30):
            sig = last_before(x, t0 + pd.Timedelta(seconds=D))
            if sig is None: continue
            mv = ((sig.ask + sig.bid) / 2 - refmid) / pip
            if abs(mv) < 3: continue
            dirn = 1 if mv > 0 else -1; ent = first_at(x, t0 + pd.Timedelta(seconds=D + 0.5))
            for X in (60, 300):
                ex = first_at(x, t0 + pd.Timedelta(seconds=X))
                if ent is None or ex is None or ex.name <= ent.name: continue
                pe = ent.ask if dirn > 0 else ent.bid; px = ex.bid if dirn > 0 else ex.ask
                net = dirn * (px - pe) / pip - 0.5
                rows.append(dict(day=d, sym=sym, D=D, X=X, move=mv, net=net, net_stress=net - 1.0))
R = pd.DataFrame(rows); S = pd.DataFrame(spreads)
R['sub'] = pd.cut(R.day.dt.year, [2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print('events with ticks', S.day.nunique(), '| spread medians (pips) by pair:'); print(S.groupby('sym')[['m10', 'p1', 'p5', 'p30', 'p60']].median().round(2))
P = R[(R.D == 5) & (R.X == 60)]
t = stats.ttest_1samp(P.net_stress, 0); p1 = t.pvalue / 2 if t.statistic > 0 else 1.0
sub = P.groupby('sub', observed=True).net_stress.agg(['mean', 'count']).round(2).to_dict('index')
print(f"PRIMARY (D=5s, exit 60s, pooled): trades {len(P)} net {P.net.mean():+.2f} pips | with 1-pip stress {P.net_stress.mean():+.2f} (one-sided p {p1:.4f}) | by sub {sub}")
print('  by pair', P.groupby('sym').net_stress.mean().round(2).to_dict(), '| PASS' if (p1 < .05 and all(v['mean'] > 0 for v in sub.values()) and len(sub) == 4) else '| FAIL')
print('capturability curve (mean net pips, no stress):'); print(R.pivot_table(index='D', columns=['X', 'sym'], values='net', aggfunc='mean').round(2))
print('trades per cell:'); print(R.pivot_table(index='D', columns=['X', 'sym'], values='net', aggfunc='count'))
