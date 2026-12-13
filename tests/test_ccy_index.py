import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from engine.movements.ccy_index import PAIR_OF, ccy_index


def test_uniform_usd_fall_and_fxi10_equivalence():
    base = pd.DataFrame({p: [0.0] for p, _ in PAIR_OF.values()})
    up = pd.DataFrame({p: [s * 0.01] for p, s in PAIR_OF.values()})
    for c in PAIR_OF:
        assert abs((ccy_index(up, c) - ccy_index(base, c)).iloc[0] - 0.01 / 7) < 1e-12
    r = pd.DataFrame({p: [np.random.default_rng(1).normal()] for p, _ in PAIR_OF.values()})
    fxi10 = r["EURUSD"] - (r.GBPUSD + r.AUDUSD + r.NZDUSD - r.USDJPY - r.USDCHF - r.USDCAD) / 7.0
    assert abs((ccy_index(r, "EUR") - fxi10).iloc[0]) < 1e-12


def test_own_move_only():
    base = pd.DataFrame({p: [0.0] for p, _ in PAIR_OF.values()})
    nz = base.copy(); nz["NZDUSD"] = 0.01           # NZD up 1% vs USD, others unchanged vs USD -> NZD up 1% vs all 7
    assert abs((ccy_index(nz, "NZD") - ccy_index(base, "NZD")).iloc[0] - 0.01) < 1e-12
    assert abs((ccy_index(nz, "AUD") - ccy_index(base, "AUD")).iloc[0] + 0.01 / 7) < 1e-12
