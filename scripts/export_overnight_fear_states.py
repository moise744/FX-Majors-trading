"""Export overnight (17:00 ET prev -> 09:29 ET) gold and JPY-index z for the MNQ v24.34 study (state variable only)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as Dt
from engine.movements.ccy_index import PAIR_OF, ccy_index


def mids(b):
    b = b[~b.index.duplicated()]; v = Dt.prepare(b); v = v[v.valid]; return v.mid


G = mids(load_gold('2019-12-01', '2025-12-31'))
LM = pd.DataFrame({p: np.log(mids(load_range(p, '2019-12-01', '2025-12-31'))) for p in sorted({v[0] for v in PAIR_OF.values()})}).sort_index().ffill(limit=15)
J = ccy_index(LM, 'JPY').dropna()


def lev(s, t):
    j = s.index.searchsorted(t, side='right') - 1
    return s.iloc[j] if j >= 0 and t - s.index[j] <= pd.Timedelta(minutes=15) else np.nan


on = []
for d in pd.date_range('2020-01-02', '2025-12-31', freq='B'):
    prev = d - pd.Timedelta(days=3 if d.dayofweek == 0 else 1)
    a = pd.Timestamp(year=prev.year, month=prev.month, day=prev.day, hour=17, tz='America/New_York').tz_convert('UTC')
    b = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=9, minute=29, tz='America/New_York').tz_convert('UTC')
    on.append(dict(day=d, g=np.log(lev(G, b) / lev(G, a)), j=lev(J, b) - lev(J, a)))
O = pd.DataFrame(on).set_index('day')
for c in ('g', 'j'):
    O[c + 'z'] = O[c] / O[c].rolling(60, min_periods=40).std().shift(1)
O.to_csv(ROOT / 'reports/phase4/overnight_fear_states_2020_2025.csv')
print(len(O), O[['gz', 'jz']].describe().round(2).to_dict())
