"""Boundary tests for the movement detector (reports/PREREG_MOVEMENT_DETECTOR_v1.md §7): hand-built series."""
import numpy as np
import pandas as pd

from engine.movements import detector as D


def _bars(mid, start="2019-03-04 00:00", spread=0.0001):
    idx = pd.date_range(start, periods=len(mid), freq="1min", tz="UTC")
    close = np.asarray(mid) - spread / 2
    return pd.DataFrame(dict(open=close, high=close, low=close, close=close, volume=1.0, spread=spread), index=idx)


def test_single_jump_detected_at_right_minute_and_sign():
    rng = np.random.default_rng(1)
    steps = rng.uniform(-2e-5, 2e-5, 3000)          # bounded noise: |L| stays far below 4.61
    lm = np.cumsum(steps) + np.log(1.10)
    lm[2000:] += np.log(1.1040 / 1.1000)              # +40 pips at minute 2000
    v = D.prepare(_bars(np.exp(lm)))                 # 3,000 minutes on a Monday: no rollover/weekend minutes inside
    J = D.detect_jumps(v)
    assert len(J) == 1
    assert J.iloc[0].sign > 0
    assert J.iloc[0].end == v.index[2000] and J.iloc[0].start == v.index[1999]


def test_directional_change_core_rise_and_fall():
    theta = 0.001
    flat = np.full(200, 0.0)
    rise = np.linspace(0, 2 * theta, 180)            # 3 hours up by 2 theta
    fall = np.linspace(2 * theta, 0, 180)            # back down
    tail = np.linspace(0, 1.2 * theta, 60)           # confirms the bottom
    x = np.r_[flat, rise[1:], fall[1:], tail[1:]]
    st, en, cs, ce = D._dc(x, np.full(len(x), theta))
    assert len(st) == 2
    peak = int(np.argmax(x))
    assert en[0] == peak and st[1] == peak            # first trend ends at the peak, second starts there
    assert x[en[0]] - x[st[0]] >= 2 * theta - 1e-12
    assert cs[0] > st[0] and ce[0] > en[0]            # confirmation always comes after the extreme
    assert x[cs[0]] - x[st[0]] >= theta - 1e-12


def test_stepped_multiday_trend():
    theta = 0.01
    days = np.r_[np.zeros(5), np.linspace(0, 4 * theta, 10), np.linspace(4 * theta, 2 * theta, 4)]
    st, en, cs, ce = D._dc(days, np.full(len(days), theta))
    assert len(st) == 1 and en[0] == 14               # one up-trend ending at the top day


def test_frozen_quotes_are_excluded():
    rng = np.random.default_rng(2)
    mid = 1.1 + np.cumsum(rng.uniform(-2e-5, 2e-5, 300))
    mid[100:140] = mid[100]                           # 40 minutes of an unchanged quote
    b = D.prepare(_bars(mid))
    assert b.excl_frozen.iloc[100:140].all()
    assert not b.excl_frozen.iloc[50:99].any() and not b.excl_frozen.iloc[141:200].any()


def test_rollover_and_weekend_excluded_and_fx_day():
    idx = pd.DatetimeIndex(["2019-03-08 21:56", "2019-03-08 22:30", "2019-03-10 21:30", "2019-03-11 20:58", "2019-03-11 21:05"], tz="UTC")
    ny = idx.tz_convert(D.NY)
    b = pd.DataFrame(dict(open=1.1, high=1.1, low=1.1, close=np.r_[1.1, 1.2, 1.3, 1.4, 1.5], volume=1.0, spread=1e-4), index=idx)
    p = D.prepare(b)
    # Fri 16:56 NY (rollover), Fri 17:30 NY (weekend), Sun 17:30 NY (open), Mon 16:58 NY (rollover), Mon 17:05 NY (rollover)
    assert list(ny.strftime("%a %H:%M")) == ["Fri 16:56", "Fri 17:30", "Sun 17:30", "Mon 16:58", "Mon 17:05"]
    assert p.excl_rollover.tolist() == [True, False, False, True, True]
    assert p.excl_weekend.tolist() == [False, True, False, False, False]
    lab = D.fx_day(idx).dt.strftime("%Y-%m-%d").tolist()
    assert lab[0] == "2019-03-08" and lab[2] == "2019-03-11" and lab[3] == "2019-03-11" and lab[4] == "2019-03-12"


def test_v2_flat_factor_reproduces_v1():
    rng = np.random.default_rng(1)
    lm = np.cumsum(rng.uniform(-2e-5, 2e-5, 3000)) + np.log(1.10)
    lm[2000:] += np.log(1.104 / 1.1)
    v = D.prepare(_bars(np.exp(lm)))
    a = D.detect_jumps(v)
    b = D.detect_jumps_v2(v, factor=np.ones(len(v)))
    assert len(a) == len(b) == 1 and a.iloc[0].end == b.iloc[0].end


def test_v2_removes_periodic_false_jumps_and_keeps_a_real_one():
    rng = np.random.default_rng(3)
    days = 130                                                                   # > 60 trading days of warm-up
    n = days * 1440
    idx = pd.date_range("2018-01-01 22:00", periods=n, freq="1min", tz="UTC")   # weekend minutes are dropped below
    ny = idx.tz_convert(D.NY)
    loud = (ny.hour == 8)                                                        # one fixed hour, 4x volatility
    steps = rng.normal(0, 2e-5, n) * np.where(loud, 4.0, 1.0)
    jump_at = np.where((ny.hour == 2) & (ny.minute == 17))[0][110]               # a quiet hour, after the warm-up
    steps[jump_at] += np.log(1.104 / 1.1)
    b = _bars(np.exp(np.log(1.1) + np.cumsum(steps)), start=str(idx[0].tz_convert(None)))
    p = D.prepare(b)
    v = p[p.valid]
    v1 = D.detect_jumps(v)
    v2 = D.detect_jumps_v2(v)
    v1_loud = int(v1.end.dt.tz_convert(D.NY).dt.hour.eq(8).sum())
    v2_loud = int(v2.end.dt.tz_convert(D.NY).dt.hour.eq(8).sum()) if len(v2) else 0
    assert v1_loud > 20 and v2_loud <= 3
    assert (v2.end == b.index[jump_at]).any()
