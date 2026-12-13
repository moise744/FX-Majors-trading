"""FXE-5 per reports/PREREG_FXE_5_JAPAN_BOOK_CLOSE_USDJPY.md. Discovery 2020-2023 only."""
import json, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from engine.corpus import load_range

NY = 'America/New_York'; PIP = 0.01; MRT = 1.2; rng = np.random.default_rng(0)
B = load_range('USDJPY', '2020-01-01', '2023-12-31'); B = B[B.volume > 0].copy(); B['spread'] = B.spread.fillna(B.spread.median())
bd = pd.bdate_range('2020-01-01', '2023-12-31')


def ny(d, hm): return pd.Timestamp(f'{pd.Timestamp(d).date()} {hm}', tz=NY).tz_convert('UTC')


def at(ts):
    i = B.index.searchsorted(ts, side='right') - 1
    if i < 0 or ts - B.index[i] > pd.Timedelta(minutes=30): return None
    return B.close.iloc[i], B.spread.iloc[i]


def seg(d):
    t0 = ny(d - pd.Timedelta(days=1), '18:00') if d.weekday() == 0 else ny(bd[bd.get_loc(d) - 1], '17:15')
    a, z = at(t0), at(ny(d, '16:50'))
    if a is None or z is None: return np.nan
    (p0, s0), (p1, s1) = a, z
    return (p0 - p1 - s1) / PIP - max(0.0, MRT - (s0 + s1) / PIP)


rows = []
for m in pd.period_range('2020-01', '2023-12', freq='M'):
    days = bd[(bd.year == m.year) & (bd.month == m.month)][-5:]
    if bd.get_loc(days[0]) == 0: continue                 # no prior business day inside the discovery data
    segs = [seg(d) for d in days]
    a, z = at(ny(bd[bd.get_loc(days[0]) - 1], '17:15')), at(ny(days[-1], '16:50'))
    rows.append(dict(month=str(m), mo=m.month, net=np.sum(segs), nseg=int(np.sum(~np.isnan(segs))),
                     cont=(a[0] - z[0]) / PIP if a and z else np.nan, first=days[0].date(), last=days[-1].date()))
X = pd.DataFrame(rows)
# boundary: one segment by hand
d = pd.Timestamp('2020-03-31'); r0 = B[B.index <= ny('2020-03-30', '17:15')].iloc[-1]; r1 = B[B.index <= ny(d, '16:50')].iloc[-1]
h = (r0.close - r1.close - r1.spread) / PIP - max(0, MRT - (r0.spread + r1.spread) / PIP)
assert abs(h - seg(d)) < 1e-9
print(f'boundary OK 2020-03-31 segment {h:+.2f} pips; months {len(X)}, all with 5 segments: {bool((X.nseg == 5).all())}')
E = X[X.mo.isin([3, 9])]; P = X[~X.mo.isin([3, 9])]
sim = [P.net.sample(len(E), random_state=int(rng.integers(1e9))).mean() for _ in range(1000)]
res = dict(events=E[['month', 'net', 'cont']].round(1).to_dict('records'), mean=E.net.mean(), n_pos=int((E.net > 0).sum()),
           march=E[E.mo == 3].net.mean(), sept=E[E.mo == 9].net.mean(), placebo_mean=P.net.mean(), placebo95=float(np.percentile(sim, 95)),
           cont_mean=E.cont.mean(), cont_placebo=P.cont.mean())
res['PASS'] = bool(res['mean'] > 0 and res['n_pos'] >= 6 and res['mean'] > res['placebo95'] and res['march'] > 0 and res['sept'] > 0)
print('events (short USDJPY, pips; cont = continuous hold incl. weekend, gross):'); [print('  ', e) for e in res['events']]
print(f"mean {res['mean']:+.1f} pips, {res['n_pos']}/8 positive; March {res['march']:+.1f}, Sept {res['sept']:+.1f}; "
      f"other month-ends mean {res['placebo_mean']:+.1f}, placebo 95th {res['placebo95']:+.1f}; continuous {res['cont_mean']:+.1f} vs {res['cont_placebo']:+.1f} -> PASS {res['PASS']}")
json.dump(res, open('reports/fxe_5_results.json', 'w'), indent=1, default=float)
