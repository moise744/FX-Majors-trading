"""Print the CURRENT G10 carry-premium target portfolio from the latest BIS policy rates on disk (run macro_fetch_wide_bis.py first to refresh).
Not trading advice; an interest-income premium with negative skew. Disclosed: real swap markups and spreads are not modelled here."""
import os, sys
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.carry_portfolio import G10, target_weights, expected_monthly_income

pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'wide', 'bis_policy_wide_daily.csv'), index_col=0, parse_dates=True).ffill()
last = pol.iloc[-1]
asof = pol.index[-1].date()
rates = {c: float(last[c]) for c in G10 if c in last.index}
w = target_weights(rates)
print('As of', asof, '(latest BIS policy-rate observation on disk)')
print('%-4s %7s %8s' % ('ccy', 'rate%', 'weight'))
for c in sorted(G10, key=lambda x: -rates[x]):
    print('%-4s %7.2f %+8.3f' % (c, rates[c], w[c]))
inc = expected_monthly_income(w, rates)
print('Expected interest income (before markups/costs): %.3f%%/month = %.2f%%/year on gross-1 notional' % (inc * 100, inc * 1200))
print('Historical context (post-2010 net of assumed costs): +0.05 to +0.12 %/month per unit gross; worst months about -4%; negative skew.')
