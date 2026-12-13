"""FXF-13 per reports/PREREG_FXF_13_OWNER_BRACKET_CHECK.md (descriptive)."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '.')
from engine.corpus import load_range
from engine.usd_index import Mids
from engine.bracket import run_bracket
NY = 'America/New_York'; PIP = 1e-4
def ny(d, hm): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(NY).tz_convert('UTC')
sig = []   # (name, date, entry_hm, usd_direction)
# S1 CPI anticipation (FXF-11 construction)
J = json.load(open('data/prerelease/cleveland_nowcast/nowcast_month_2026-10-02.json')); cp = []
for ch in J:
    ty, tm = map(int, ch['chart']['subcaption'].split('-')); cats = [c for c in ch['categories'][0]['category'] if not c.get('vline')]
    def dt(l, ty=ty, tm=tm):
        m, d = map(int, l.split('/')); return pd.Timestamp(ty + (1 if m < tm else 0), m, d)
    ser = {s['seriesname']: [(dt(c['label']), float(e['value'])) for c, e in zip(cats, s['data']) if e.get('value') not in (None, '')] for s in ch['dataset']}
    act = ser.get('Actual CPI Inflation', [])
    if not act: continue
    pre = [v for d, v in ser.get('CPI Inflation', []) if d < act[0][0]]
    if pre: cp.append((act[0][0], act[0][1], pre[-1]))
cp = pd.DataFrame(cp, columns=['rel', 'act', 'now']).sort_values('rel'); cp['A'] = cp.now - cp.act.shift(1)
sig += [('S1 CPI anticipation', r.rel, '08:00', 1 if r.A > 0 else -1) for r in cp.dropna().itertuples()]
# S2 NFP anticipation (FXF-12 construction)
C = pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).sort_values('vintage_date')
NFP = pd.to_datetime(pd.read_csv('data/econ_calendar/nfp_release_dates.csv').iloc[:, 0]).sort_values().reset_index(drop=True)
for i in range(1, len(NFP)):
    now = C[C.vintage_date < NFP[i]].first_print.iloc[-4:]; prev = C[C.vintage_date < NFP[i - 1]].first_print.iloc[-4:]
    if len(now) == 4 and len(prev) == 4: sig.append(('S2 NFP anticipation', NFP[i], '08:00', 1 if now.mean() < prev.mean() else -1))
S = pd.DataFrame(sig, columns=['name', 'day', 'hm', 'usd']); S = S[(S.day >= '2015-01-01') & (S.day <= '2023-12-31')]
rows = []
for y0, y1 in (('2015-01-01', '2019-12-31'), ('2020-01-01', '2023-12-31')):
    E = load_range('EURUSD', y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date())); E['spread'] = E.spread.fillna(E.spread.median())
    M = Mids(y0, str((pd.Timestamp(y1) + pd.Timedelta(days=3)).date()))
    # S3: strong first reaction on all 08:30 release days (FXF-5 construction, causal z over prior 100 events)
    days = sorted(set(pd.read_csv('data/prerelease/claims/claims_first_prints.csv', parse_dates=['vintage_date']).vintage_date.dt.normalize()) | set(NFP) |
                  set(pd.to_datetime(pd.read_csv('data/econ_calendar/cpi_release_dates.csv').iloc[:, 0])))
    R = pd.Series({d: M.usd_ret(ny(d, '08:29'), ny(d, '08:31')) for d in days if pd.Timestamp(y0) <= d <= pd.Timestamp(y1)}).dropna()
    zR = R / R.shift(1).rolling(100, min_periods=30).std()
    s3 = [('S3 strong-reaction follow', d, '08:32', 1 if z > 0 else -1) for d, z in zR.items() if abs(z) > 1]
    allsig = pd.concat([S[(S.day >= y0) & (S.day <= y1)], pd.DataFrame(s3, columns=S.columns)])
    for r in allsig.itertuples():
        for dirn_label, usd in (('signal', r.usd), ('flip', -r.usd)):              # both directions so random draws are exact
            p, why = run_bracket(E, ny(r.day, r.hm), ny(r.day, '16:00'), -usd, 40, 80, PIP)   # EURUSD direction = -USD direction
            rows.append(dict(name=r.name, day=r.day, side=dirn_label, net=p - 0.5 if p == p else np.nan, why=why))
    del E, M
T = pd.DataFrame(rows).dropna(subset=['net'])
rng = np.random.default_rng(13)
print('bracket: stop 40 / target 80 pips EURUSD ($4 risk / $8 target at 0.01 lot), time stop 16:00 NY, +0.5 pip commission')
for name, g in T.groupby('name'):
    s = g[g.side == 'signal']; f = g[g.side == 'flip'].set_index('day').net; sv = s.set_index('day').net
    common = sv.index.intersection(f.index); sv, f = sv[common], f[common]
    sims = [np.where(rng.random(len(common)) < 0.5, sv.values, f.values).mean() for _ in range(1000)]
    yrs = s.groupby(s.day.dt.year <= 2019).net.mean().round(2).to_dict()
    print(f"{name:26s} n {len(sv):3d} | win {(sv > 0).mean():.0%} (needs >33%) | stops {(s.why == 'stop').mean():.0%} targets {(s.why == 'target').mean():.0%} | mean net {sv.mean():+.2f} pips (${sv.mean() * 0.1:+.2f} per $4 risk) | 2015-19 {yrs.get(True)} / 2020-23 {yrs.get(False)} | random 95th pct {np.percentile(sims, 95):+.2f} -> {'BEATS random' if sv.mean() > np.percentile(sims, 95) else 'no better than random'}")
