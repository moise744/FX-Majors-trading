"""MACRO-16: risk-sensitivity dimension (10/13): does a change in global risk (VIX) LEAD safe-haven vs risk-currency returns?

Basket H = mean strength of JPY, CHF (havens) minus mean strength of AUD, NZD, CAD (risk currencies), all vs EUR via ECB fixings.
State = 5-day change in VIX, prior-day close (VIX close is after the 14:15 CET fixing, so t-1 only). PRE-REGISTERED expected sign POSITIVE
(risk-off keeps favouring havens: underreaction); alternative reversal stated. h = 5, 20 trading days, weekly sampling.
Also: contemporaneous corr (same 5d window) as sanity, and the naive baseline = own past 20d basket move (momentum) incremental check.
Blocks dev 2015-20 / val 2021-25-06 / oos 2025-07+. VIX from the sibling project's owned FRED file (never revised)."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
v = pd.read_csv(r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vixcls.csv', index_col=0, parse_dates=True).iloc[:, 0]
v = pd.to_numeric(v, errors='coerce').dropna()
S = pd.DataFrame({c: -np.log(ecb[c]) for c in ['JPY', 'CHF', 'AUD', 'NZD', 'CAD']})
H = (S[['JPY', 'CHF']].mean(axis=1) - S[['AUD', 'NZD', 'CAD']].mean(axis=1))
vx = np.log(v.reindex(ecb.index, method='ffill'))
dv = vx - vx.shift(5)
print('contemporaneous corr (5d dVIX vs 5d haven-minus-risk basket): %+.3f' % pd.DataFrame({'a': dv, 'b': H - H.shift(5)}).dropna().iloc[::5].corr().iloc[0, 1])
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
for h in [5, 20]:
    fwd = H.shift(-h) - H
    st = dv.shift(1)
    mom = (H - H.shift(20)).shift(1)
    d = pd.DataFrame({'sig': np.sign(st) * fwd, 'mom': np.sign(mom) * fwd}).loc['2015-03-01':'2026-09-15'].dropna().iloc[::5]
    for nm in ['sig', 'mom']:
        cells = []
        for blk, lo, hi in BL:
            s = d.loc[lo:hi, nm]
            res = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=2000)
            cells.append('%s %+.4f(p%.2f,h%.2f)' % (blk, s.mean(), res.p_value, (s > 0).mean()))
        print('h=%d %-4s' % (h, 'VIXstate' if nm == 'sig' else 'mom-base'), ' | '.join(cells), flush=True)
    g = d['sig'].groupby(d.index.year).mean()
    print('   per-year VIX-state', ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
