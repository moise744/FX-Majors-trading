import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.movements.burstvol import causal_slot_median, fresh_bursts, ranges_at


def test_ranges_forward_backward_exact():
    idx = pd.date_range("2016-03-01 10:00", periods=600, freq="1min", tz="UTC")
    mid = pd.Series(1.0, index=idx)
    t = pd.Timestamp("2016-03-01 14:00", tz="UTC")
    mid[t] = 5.0                                  # at t itself: excluded from both windows
    mid[t + pd.Timedelta(minutes=1)] = 2.0        # first forward minute
    mid[t + pd.Timedelta(minutes=121)] = 9.0      # just outside forward window
    mid[t - pd.Timedelta(minutes=120)] = 0.5      # first backward minute (included)
    mid[t - pd.Timedelta(minutes=121)] = -9.0     # outside backward window
    mid[t + pd.Timedelta(minutes=30)] = np.nan    # an invalid minute
    r = ranges_at(mid, pd.DatetimeIndex([t])).iloc[0]
    assert r.fwd_range == 1.0 and r.fwd_n == 119
    assert r.bwd_range == 0.5 and r.bwd_n == 120


def test_fresh_bursts():
    t = pd.date_range("2016-03-01 00:15", periods=20, freq="15min", tz="UTC")
    b = pd.Series(False, index=t)
    b.iloc[[2, 3, 12, 20 - 1]] = True             # 3 is 15 min after 2 (not fresh); 12 is 2h15 after 3 (fresh)
    f = fresh_bursts(b)
    assert list(np.flatnonzero(f.values)) == [2, 12]   # 19 is 105 min after 12: not fresh
    b2 = pd.Series(False, index=t); b2.iloc[[2, 10]] = True   # exactly 2 h apart: window [t-2h, t) includes t-2h
    assert list(np.flatnonzero(fresh_bursts(b2).values)) == [2]


def test_causal_slot_median_excludes_today():
    t = pd.date_range("2016-01-04 10:00", periods=80, freq="1D", tz="America/New_York").tz_convert("UTC")   # fixed NY slot across DST
    v = pd.Series(np.arange(80, dtype=float), index=t)
    m = causal_slot_median(v, days=60, min_days=40)
    assert np.isnan(m.iloc[39]) and m.iloc[40] == np.median(np.arange(0, 40))
    assert m.iloc[79] == np.median(np.arange(19, 79))
