"""MACRO-17: consensus-free surprise proxy = the market's own first-5-minute reaction to scheduled US releases (NFP, CPI, FOMC).

Since consensus data is unavailable, the price reaction itself measures the surprise. Question: is the following 60 minutes a
continuation (informed repricing) or a reversal (overreaction into thin post-release liquidity)?
Frozen from FX_H7's construction (5-min reaction, next 60 min). PRE-REGISTERED prior: REVERSAL (FX_H7's both-block lean, -0.03%/-0.08%),
tested on the extended sample: 2015-2018 is FRESH relative to FX_H7 (which used 2019-2024, EUR/USD only); GBP/USD and USD/JPY and CPI
FOMC events are new. Event time: NFP/CPI 08:30 ET, FOMC statement 14:00 ET (DST-aware). P0 = close of the last pre-release minute,
P5 = close 5 min after, P65 = 65 min after. Reaction R and secondary S in USD-strength terms; signed = S * sign(R) (>0 continuation).
One observation per event = mean over the 3 pairs. Real spread charged: fading trade pays ~ (spread at entry + spread at exit)/2 in USD terms.
Blocks: dev 2015-2018 (fresh), val 2019-2025."""
import os, sys
import numpy as np, pandas as pd
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

NY = ZoneInfo('America/New_York')
nfp = pd.read_csv(os.path.join(ROOT, 'data', 'econ_calendar', 'nfp_release_dates.csv'))['release_date']
cpi = pd.read_csv(os.path.join(ROOT, 'data', 'econ_calendar', 'cpi_release_dates.csv'))['release_date']
fomc = pd.read_csv(r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fomc_meeting_dates.csv')['fomc_statement_date']
EV = [('NFP', d, (8, 30)) for d in nfp] + [('CPI', d, (8, 30)) for d in cpi] + [('FOMC', d, (14, 0)) for d in fomc]
EV = [(k, pd.Timestamp(d), t) for k, d, t in EV if '2015-01-01' <= d <= '2025-12-15']
PAIRS = {'EURUSD': -1, 'GBPUSD': -1, 'USDJPY': +1}  # sign converting pair return to USD strength
data = {}
for p in PAIRS:
    d = load_range(p, '2015-01-01', '2025-12-31')
    data[p] = d[['close', 'spread']]
rows = []
for kind, day, (hh, mm) in EV:
    t0 = pd.Timestamp(year=day.year, month=day.month, day=day.day, hour=hh, minute=mm, tz=NY).tz_convert('UTC')
    per = {}
    for p, sgn in PAIRS.items():
        d = data[p]
        try:
            p0 = d['close'].get(t0 - pd.Timedelta(minutes=1))
            p5 = d['close'].get(t0 + pd.Timedelta(minutes=4))
            p65 = d['close'].get(t0 + pd.Timedelta(minutes=64))
            s5 = d['spread'].get(t0 + pd.Timedelta(minutes=4))
            s65 = d['spread'].get(t0 + pd.Timedelta(minutes=64))
        except Exception:
            continue
        if any(x is None or not np.isfinite(x) for x in (p0, p5, p65, s5, s65)) or p0 == p5:
            continue
        R = sgn * np.log(p5 / p0)
        S = sgn * np.log(p65 / p5)
        cost = (s5 + s65) / 2 / p5
        per[p] = (R, S, cost)
    if len(per) >= 2:
        R = np.mean([v[0] for v in per.values()])
        S = np.mean([v[1] for v in per.values()])
        c = np.mean([v[2] for v in per.values()])
        sig = S * np.sign(R)  # >0 continuation
        rows.append((t0, kind, R, S, sig, c))
D = pd.DataFrame(rows, columns=['t', 'kind', 'R', 'S', 'cont', 'cost']).set_index('t').sort_index()
D['fade_net'] = -D['cont'] - D['cost']
print('events used:', len(D), D.groupby('kind').size().to_dict())
print('mean |R| (5min reaction) %.5f ; mean cost %.5f' % (D['R'].abs().mean(), D['cost'].mean()))
BL = [('dev 2015-18', '2015-01-01', '2018-12-31'), ('val 2019-25', '2019-01-01', '2025-12-31'), ('all', '2015-01-01', '2025-12-31')]
for kind in ['ALL', 'NFP', 'CPI', 'FOMC']:
    d = D if kind == 'ALL' else D[D.kind == kind]
    cells = []
    for nm, lo, hi in BL:
        s = d.loc[lo:hi]
        if len(s) < 10:
            continue
        rc = block_bootstrap_mean(list(s['cont'].values), block_size=1, n_bootstrap=3000)
        rn = block_bootstrap_mean(list(s['fade_net'].values), block_size=1, n_bootstrap=3000)
        cells.append('%s n=%d cont %+.5f(p%.2f,hit%.2f) | fade-net %+.5f(p%.2f)' % (nm, len(s), s['cont'].mean(), rc.p_value, (s['cont'] > 0).mean(), s['fade_net'].mean(), rn.p_value))
    print(kind)
    for c in cells:
        print('   ', c)
# size dependence: big reactions only (top tercile |R|), pre-declared
q = D['R'].abs().quantile(2 / 3)
big = D[D['R'].abs() >= q]
for nm, lo, hi in BL:
    s = big.loc[lo:hi]
    if len(s) >= 10:
        print('BIG-reaction tercile', nm, 'n=%d cont %+.5f hit %.2f fade-net %+.5f' % (len(s), s['cont'].mean(), (s['cont'] > 0).mean(), s['fade_net'].mean()))
D.to_csv(os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro17_release_reaction_events.csv'))
