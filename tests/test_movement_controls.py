"""Boundary tests for meaningful movements and quiet controls (reports/PREREG_MOVEMENT_DETECTOR_v2_S2S3.md)."""
import numpy as np
import pandas as pd

from engine.movements import controls as C


def test_meaningful_keeps_only_big_segments():
    M = pd.DataFrame(dict(scale="S2", move_log=[0.001, -0.002, 0.004], theta_log=0.001))
    assert list(C.meaningful(M).move_log) == [0.004]


def _grid(weeks=6):
    days = pd.bdate_range("2019-01-07", periods=weeks * 5)                           # Mondays..Fridays
    t = pd.DatetimeIndex(np.concatenate([pd.date_range(d + pd.Timedelta(hours=13), periods=240, freq="1min") for d in days])).tz_localize("UTC")
    return t


def test_controls_respect_every_rule_and_are_reproducible():
    t = _grid()
    n = len(t)
    hi = np.full(n, 0.0); lo = np.full(n, 0.0)
    theta = np.full(n, 0.001); vol = np.full(n, 50.0)
    wed = np.where((t.dayofweek == 2) & (t.normalize() == pd.Timestamp("2019-01-23", tz="UTC")))[0]
    s, e = wed[30], wed[90]                                                           # a 60-minute big swing
    hi[s:e + 1] = np.linspace(0, 0.004, e - s + 1); lo[s:e + 1] = hi[s:e + 1]
    mov = pd.DataFrame(dict(start=[t[s]], end=[t[e]]))
    ctrl, short = C.draw_controls(mov, t, hi, lo, theta, vol, "S2")
    assert len(ctrl) == 3 and short.empty
    assert (ctrl.start.dt.dayofweek == 2).all()                                       # same weekday
    mod = ctrl.start.dt.hour * 60 + ctrl.start.dt.minute
    assert ((mod - (t[s].hour * 60 + t[s].minute)).abs() <= 30).all()                  # minute-of-day +-30
    assert ((ctrl.start - t[s]).abs() <= pd.Timedelta(weeks=8)).all()
    assert ((ctrl.end - ctrl.start) == (t[e] - t[s])).all()                            # same length
    assert not (ctrl.start.dt.normalize() == t[s].normalize()).any()                   # never inside the movement or its buffer
    again, _ = C.draw_controls(mov, t, hi, lo, theta, vol, "S2")
    assert ctrl.equals(again)                                                         # seed 20261115: reproducible


def test_controls_skip_noisy_windows_and_record_shortfall():
    t = _grid()
    n = len(t)
    hi = np.full(n, 0.0); lo = np.full(n, 0.0)
    theta = np.full(n, 0.001)
    vol = np.full(n, 50.0)
    wed_days = sorted(set(t[t.dayofweek == 2].normalize()))
    s = np.where(t.normalize() == wed_days[2])[0][30]; e = s + 60
    hi[s:e + 1] = np.linspace(0, 0.004, 61); lo[s:e + 1] = hi[s:e + 1]
    vol[:] = 99.0                                                                     # nothing matches the volatility state ...
    vol[s] = 50.0
    ok_days = [wed_days[0], wed_days[5]]
    for d in ok_days:                                                                 # ... except one start on each of two days
        vol[np.where(t.normalize() == d)[0][30]] = 50.0
    loud = np.where(t.normalize() == wed_days[5])[0]
    hi[loud] = 0.002                                                                  # and one of those windows is not quiet
    mov = pd.DataFrame(dict(start=[t[s]], end=[t[e]]))
    ctrl, short = C.draw_controls(mov, t, hi, lo, theta, vol, "S2")
    assert len(ctrl) == 1 and ctrl.start.iloc[0].normalize() == ok_days[0]
    assert short.iloc[0].got == 1 and short.iloc[0].wanted == 3
