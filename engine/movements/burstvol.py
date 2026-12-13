"""Building blocks for FXI-6 (reports/PREREG_FXI_6_BURST_THEN_VOLATILITY.md).

ranges_at(): for decision minutes t, the mid range over (t, t+120 min] (forward) and [t-120 min, t) (backward), with the
count of valid minutes in each window. mid must be a minute-indexed series with NaN on invalid minutes.
fresh_bursts(): a burst at t is fresh if no burst occurred at any decision time in [t - 2 h, t).
causal_slot_median(): per NY 15-minute slot, the median of a quantity over the previous `days` usable FX days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"
H = 120


def ranges_at(mid: pd.Series, times: pd.DatetimeIndex, h: int = H) -> pd.DataFrame:
    full = mid.reindex(pd.date_range(mid.index.min().floor("min"), mid.index.max().ceil("min"), freq="1min"))
    mx = full.rolling(h, min_periods=1).max()
    mn = full.rolling(h, min_periods=1).min()
    cnt = full.notna().astype(float).rolling(h, min_periods=1).sum()
    # forward window (t, t+h] = rolling window ending at t+h; backward [t-h, t) = rolling window ending at t-1
    tf = times + pd.Timedelta(minutes=h)
    tb = times - pd.Timedelta(minutes=1)
    def get(s, tt):
        return s.reindex(tt).to_numpy()
    return pd.DataFrame({"fwd_range": get(mx, tf) - get(mn, tf), "fwd_n": get(cnt, tf),
                         "bwd_range": get(mx, tb) - get(mn, tb), "bwd_n": get(cnt, tb)}, index=times)


def fresh_bursts(burst: pd.Series, window: str = "2h") -> pd.Series:
    """burst: boolean series indexed by decision time (sorted). Fresh = burst and no burst at times in [t - window, t)."""
    b = burst.sort_index().astype(float)
    prior = b.rolling(window, closed="left").sum().fillna(0.0)
    return (b > 0) & (prior == 0)


def causal_slot_median(values: pd.Series, days: int = 60, min_days: int = 40) -> pd.Series:
    """values indexed by UTC decision time. For each time, the median of the same NY 15-min slot over the previous
    `days` FX days that have a value (the current day excluded)."""
    ny = values.index.tz_convert(NY)
    day = (ny + pd.Timedelta(hours=7)).normalize().tz_localize(None)
    slot = (ny.hour * 60 + ny.minute) // 15
    df = pd.DataFrame({"day": day, "slot": slot, "v": values.to_numpy()})
    out = np.full(len(df), np.nan)
    for s, g in df.groupby("slot"):
        v = g.groupby("day").v.first().dropna()
        med = v.rolling(days, min_periods=min_days).median().shift(1)
        out[g.index.to_numpy()] = med.reindex(g.day).to_numpy()
    return pd.Series(out, index=values.index)
