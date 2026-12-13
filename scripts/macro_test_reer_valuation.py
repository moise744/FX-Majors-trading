"""MACRO-5: valuation state from BIS narrow REAL effective exchange rates (primary source, current to 2026-08).

Replicates the MACRO-4 PPP finding (MARGINAL) on a primary-source real-exchange-rate series and a genuinely fresh window.
PRE-REGISTERED (before running; extends MACRO-4's frozen definition):
  (a) REERchg36: state = -( 36m log change of REER_X - 36m log change of REER_Y ); expected sign POSITIVE (real appreciation reverts)
  (b) REERdev60: state = -( ln REER_X - trailing-60m mean ln REER_X ) + ( same for Y ); expected POSITIVE
  Horizons 6 and 12 months. State lagged 2 months (BIS publishes ~1 month after month-end; conservative).
  Blocks: dev 2015-2020, val 2021-2025, oos = state dates >= 2024-07 (new relative to MACRO-4 which stopped 2023-12).
  Statistic: mean over 28 pairs of sign(state)*fwd relative nominal return (ECB fixings, month-end); block bootstrap.
  Extras (replication, not selection): per-year means, leave-one-currency-out. No thresholds searched."""
import os, sys, io, itertools
import numpy as np, pandas as pd, requests

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

AREA = {'US': 'USD', 'XM': 'EUR', 'GB': 'GBP', 'JP': 'JPY', 'CH': 'CHF', 'CA': 'CAD', 'AU': 'AUD', 'NZ': 'NZD'}
CACHE = os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_reer_narrow_monthly.csv')
if not os.path.exists(CACHE):
    u = 'https://stats.bis.org/api/v2/data/dataflow/BIS/WS_EER/1.0/M.R.N.' + '+'.join(AREA) + '?format=csv&startPeriod=1999-01'
    df = pd.read_csv(io.StringIO(requests.get(u, timeout=120).text))
    df['cur'] = df['REF_AREA'].map(AREA)
    df['d'] = pd.PeriodIndex(df['TIME_PERIOD'], freq='M').to_timestamp('M')
    df.pivot_table(index='d', columns='cur', values='OBS_VALUE', aggfunc='last').sort_index().to_csv(CACHE)
reer = np.log(pd.read_csv(CACHE, index_col=0, parse_dates=True))
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
lvl = {c: -np.log(ecb[c]).resample('M').last() for c in ecb.columns}
lvl['EUR'] = pd.Series(0.0, index=lvl['USD'].index)
lvl = pd.DataFrame(lvl)
cur = list(AREA.values())
reer = reer.reindex(lvl.index)
chg36 = (reer - reer.shift(36)).shift(2)
dev60 = (reer - reer.rolling(60).mean()).shift(2)
idx = lvl.index[(lvl.index >= '2015-01-31')]
pos = {x: lvl.index.get_loc(x) for x in idx}
REL = {(a, b): (lvl[a] - lvl[b]).values for a, b in itertools.combinations(cur, 2)}


def run(name, h, drop=None):
    cc = [c for c in cur if c != drop]
    rows = []
    for dt in idx:
        i = pos[dt]
        if i + h >= len(lvl):
            continue
        vals = []
        for a, b in itertools.combinations(cc, 2):
            if name == 'chg':
                st = -(chg36[a].iloc[i] - chg36[b].iloc[i])
            else:
                st = -(dev60[a].iloc[i] - dev60[b].iloc[i])
            if not np.isfinite(st) or abs(st) < 1e-12:
                continue
            r = REL[(a, b)]
            vals.append(np.sign(st) * (r[i + h] - r[i]))
        if vals:
            rows.append((dt, np.mean(vals), np.mean(np.array(vals) > 0)))
    return pd.DataFrame(rows, columns=['d', 'signed', 'hit']).set_index('d')


BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-12-31'), ('oos', '2024-07-01', '2026-12-31')]
out = []
for name in ['chg', 'dev']:
    for h in [6, 12]:
        r = run(name, h)
        for blk, lo, hi in BL:
            s = r.loc[lo:hi]
            if len(s) < 8:
                print(name, h, blk, 'n=%d too few' % len(s)); continue
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(2, h), n_bootstrap=3000)
            print(name, h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % s['hit'].mean(), 'p=%.3f' % res.p_value, flush=True)
            out.append((name, h, blk, len(s), s['signed'].mean(), s['hit'].mean(), res.p_value))
        g = r.groupby(r.index.year)['signed'].mean()
        print('  per-year', name, h, ' '.join('%d:%+.3f' % (y, v) for y, v in g.items()))
print('\nleave-one-currency-out (chg, h=12, all 2015+ obs):')
for drop in [None] + cur:
    r = run('chg', 12, drop)
    print(' drop', drop, 'mean=%+.4f hit=%.3f n=%d' % (r['signed'].mean(), r['hit'].mean(), len(r)))
pd.DataFrame(out, columns=['state', 'h', 'block', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro5_reer_valuation_results.csv'), index=False)
