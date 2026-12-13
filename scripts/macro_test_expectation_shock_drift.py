"""MACRO-14: expectation-SHOCK days (largest daily moves in the relative 2y yield) and subsequent FX drift.

PRE-REGISTERED: shock = |1-day change in 2y differential (X-Y)| above its trailing-250-day 90th percentile (causal, prior data only);
direction = sign of that change. Expected sign POSITIVE (underreaction: FX keeps drifting toward the direction of the expectation shift)
at h = 1, 5, 20 trading days after the shock day's fixing. Alternative (reversal, negative) is symmetric and stated; no flip after results.
ECB 14:15 CET fixing vs UST/BoC/ECB/BoE/MoF closes: fixings precede some US closes, so the SHOCK-DAY FX move is excluded; the forward window
starts at the NEXT day's fixing (h counted from t+1 fixing) to avoid mixing information times. Pairs among USD,EUR,GBP,JPY,CAD; events
de-clustered (first shock in a 5-day window per pair). Blocks dev 2015-20 / val 2021-25-06 / oos 2025-07+."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
yl = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'yields_2y_daily.csv'), index_col=0, parse_dates=True)
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CAD']
Yc = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR})
yl = yl[CUR].reindex(ecb.index, method='ffill', limit=5)
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
ev = {h: [] for h in [1, 5, 20]}
same_day = []
for a, b in itertools.combinations(CUR, 2):
    rel = Yc[a] - Yc[b]
    dd = (yl[a] - yl[b]).diff()
    thr = dd.abs().rolling(250, min_periods=150).quantile(0.9).shift(1)
    shock = (dd.abs() > thr)
    dates = dd.index[shock.fillna(False)]
    last = None
    for d in dates:
        i = ecb.index.get_loc(d)
        if last is not None and i - last < 5:
            continue
        last = i
        sg = np.sign(dd.iloc[i])
        if i + 21 >= len(ecb):
            continue
        same_day.append((d, sg * (rel.iloc[i] - rel.iloc[i - 1])))
        for h in ev:
            ev[h].append((d, sg * (rel.iloc[i + 1 + h] - rel.iloc[i + 1])))
sd = pd.Series(dict(same_day)) if False else pd.DataFrame(same_day, columns=['d', 'v']).set_index('d')['v']
print('same-day (sanity, contemporaneous) mean signed move %+.4f  hit %.2f  n=%d' % (sd.mean(), (sd > 0).mean(), len(sd)))
for h, lst in ev.items():
    s_all = pd.DataFrame(lst, columns=['d', 'v']).set_index('d')['v'].sort_index()
    cells = []
    for blk, lo, hi in BL:
        s = s_all.loc[lo:hi]
        if len(s) < 15:
            continue
        res = block_bootstrap_mean(list(s.values), block_size=5, n_bootstrap=2000)
        cells.append('%s %+.4f(p%.2f,h%.2f,n%d)' % (blk, s.mean(), res.p_value, (s > 0).mean(), len(s)))
    print('h=%d' % h, ' | '.join(cells), flush=True)
    if h == 20:
        g = s_all.groupby(s_all.index.year).mean()
        print('   per-year', ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
