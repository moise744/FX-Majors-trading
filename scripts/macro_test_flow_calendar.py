"""MACRO-20: structural FLOW-calendar effects (dimension 11, capital/portfolio flows) -- named losers, not macro states.

TEST A month-end hedge rebalancing (Melvin & Prins 2015; the US-equity-outperformance -> foreign investors sell USD hedges channel):
  On the last trading day of each month, USD-strength return (trading day close to close, 17:00 New York roll) signed by
  -sign(S&P 500 month-to-date return through the PRIOR close). Expected sign POSITIVE (strong US equities -> USD weakens at month end).
  Proxy caveat (disclosed): S&P MTD alone, not S&P minus foreign equity MTD. Also last-3-trading-days version (2 prior days' cumulative).
TEST B London 4pm WM/Reuters fix: pre-fix move (15:30-15:55 London) then post-fix (16:05-16:35 London), USD-strength terms;
  expected REVERSAL (fix-order demand unwinds), i.e. negative continuation. Net of the real spread at 16:05 (round trip ~ that spread).
  Pairs EURUSD, GBPUSD, USDJPY, 1-min bid + real spread, 2015-2025; per-event mean over pairs. Blocks dev 2015-20 / val 2021-25."""
import os, sys
import numpy as np, pandas as pd
from zoneinfo import ZoneInfo

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

PAIRS = {'EURUSD': -1, 'GBPUSD': -1, 'USDJPY': +1}
data = {p: load_range(p, '2015-01-01', '2025-12-31')[['close', 'spread']] for p in PAIRS}
spx = pd.read_csv(r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\sp500_daily_full_history.csv', index_col=0, parse_dates=True)['close']
spx = spx[(spx.index >= '2014-12-01') & (spx.index <= '2025-12-31')]

# ---- TEST A: daily USD strength on trading-day closes (17:00 NY roll)
def daily_close(d):
    ny = d.index.tz_convert('America/New_York')
    td = (ny + pd.Timedelta(hours=7)).normalize().tz_localize(None)
    return d['close'].groupby(td).last()

dc = {p: daily_close(data[p]) for p in PAIRS}
usd = pd.DataFrame({p: PAIRS[p] * np.log(dc[p]).diff() for p in PAIRS})
usd = usd[usd.index.dayofweek < 5].dropna(how='all')
usd['m'] = usd.index.to_period('M')
spx_d = spx.copy()
spx_d.index = pd.to_datetime(spx_d.index)
rows = []
for m, g in usd.groupby('m'):
    days = g.index
    if len(days) < 15:
        continue
    last = days[-1]
    prev = days[-2]
    first = spx_d[spx_d.index.to_period('M') == m]
    prior_month_end = spx_d[spx_d.index.to_period('M') == (m - 1)]
    if len(first) < 15 or len(prior_month_end) == 0:
        continue
    base = prior_month_end.iloc[-1]
    px_prev = first[first.index < last]
    if len(px_prev) == 0:
        continue
    mtd = np.log(px_prev.iloc[-1] / base)
    u1 = g.drop(columns='m').loc[last].mean()
    u3 = g.drop(columns='m').loc[days[-3:]].mean(axis=1).sum()
    rows.append((last, mtd, u1, u3))
A = pd.DataFrame(rows, columns=['d', 'mtd', 'u1', 'u3']).set_index('d')
A['s1'] = -np.sign(A['mtd']) * A['u1']
A['s3'] = -np.sign(A['mtd']) * A['u3']
BL = [('dev 2015-20', '2015-01-01', '2020-12-31'), ('val 2021-25', '2021-01-01', '2025-12-31'), ('all', '2015-01-01', '2025-12-31')]
print('TEST A month-end: n months', len(A))
for col, nm in [('s1', 'last day'), ('s3', 'last 3 days')]:
    cells = []
    for b, lo, hi in BL:
        s = A.loc[lo:hi, col]
        r = block_bootstrap_mean(list(s.values), block_size=1, n_bootstrap=3000)
        cells.append('%s n=%d %+.5f(p%.2f,hit%.2f)' % (b, len(s), s.mean(), r.p_value, (s > 0).mean()))
    print('  ', nm, ' | '.join(cells))
print('   corr(mtd, u1)=%+.3f  (expected negative)' % A[['mtd', 'u1']].corr().iloc[0, 1])

# ---- TEST B: 4pm London fix
LON = ZoneInfo('Europe/London')
rows = []
days = pd.bdate_range('2015-01-05', '2025-12-15')
for day in days:
    def at(h, m):
        return pd.Timestamp(year=day.year, month=day.month, day=day.day, hour=h, minute=m, tz=LON).tz_convert('UTC')
    per = []
    for p, sg in PAIRS.items():
        d = data[p]
        try:
            a, b, c, e = d['close'].get(at(15, 30)), d['close'].get(at(15, 55)), d['close'].get(at(16, 5)), d['close'].get(at(16, 35))
            sp = d['spread'].get(at(16, 5)); sp2 = d['spread'].get(at(16, 35))
        except Exception:
            continue
        if any(x is None or not np.isfinite(x) for x in (a, b, c, e, sp, sp2)) or a == b:
            continue
        per.append((sg * np.log(b / a), sg * np.log(e / c), (sp + sp2) / 2 / c))
    if len(per) >= 2:
        pre = np.mean([x[0] for x in per]); post = np.mean([x[1] for x in per]); cost = np.mean([x[2] for x in per])
        rows.append((pd.Timestamp(day), pre, post, np.sign(pre) * post, cost))
B = pd.DataFrame(rows, columns=['d', 'pre', 'post', 'cont', 'cost']).set_index('d')
B['fade_net'] = -B['cont'] - B['cost']
B['me'] = B.index.to_period('M').map(lambda m: B.index[B.index.to_period('M') == m].max())
B['is_me'] = B.index == B['me']
print('\nTEST B 4pm London fix: n days', len(B), ' mean |pre| %.5f mean cost %.5f' % (B['pre'].abs().mean(), B['cost'].mean()))
for nm, d in [('all days', B), ('month-end days', B[B.is_me])]:
    cells = []
    for b, lo, hi in BL:
        s = d.loc[lo:hi]
        if len(s) < 20:
            continue
        rc = block_bootstrap_mean(list(s['cont'].values), block_size=1, n_bootstrap=2000)
        rn = block_bootstrap_mean(list(s['fade_net'].values), block_size=1, n_bootstrap=2000)
        cells.append('%s n=%d cont %+.6f(p%.2f) fade-net %+.6f(p%.2f)' % (b, len(s), s['cont'].mean(), rc.p_value, s['fade_net'].mean(), rn.p_value))
    print('  ', nm)
    for c in cells:
        print('      ', c)
