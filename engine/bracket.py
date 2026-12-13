"""Owner bracket (RESEARCH_RULES.md §15): stop/target/time-stop simulation on 1-minute BID bars with a spread column.
Long: enter at ask, exit at bid; short: enter at bid, exit at ask. If one bar touches both stop and target, the STOP is
assumed first (conservative). Returns pips (before commission)."""
from __future__ import annotations
import numpy as np, pandas as pd

def run_bracket(bars: pd.DataFrame, t_entry, t_exit, direction: int, stop_pips: float, target_pips: float, pip: float):
    W = bars[(bars.index >= t_entry) & (bars.index <= t_exit)]
    if len(W) < 2: return np.nan, 'nodata'
    e = W.iloc[0]
    entry = e.close + (e.spread if direction > 0 else 0.0)
    stop = entry - direction * stop_pips * pip; tgt = entry + direction * target_pips * pip
    for _, b in W.iloc[1:].iterrows():
        if direction > 0: hit_stop, hit_tgt = b.low <= stop, b.high >= tgt          # long exits at bid
        else: hit_stop, hit_tgt = b.high + b.spread >= stop, b.low + b.spread <= tgt  # short exits at ask
        if hit_stop: return -stop_pips, 'stop'
        if hit_tgt: return target_pips, 'target'
    x = W.iloc[-1]; ex = x.close + (x.spread if direction < 0 else 0.0)
    return direction * (ex - entry) / pip, 'time'
