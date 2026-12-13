import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np

from engine.execution_bracket import simulate

SP = 0.0001


def arr(*rows):
    a = np.array(rows, dtype=float)
    return a[:, 0], a[:, 1], a[:, 2], np.full(len(a), SP)


def test_long_breakout_time_exit():
    # m0 = 1.1000, d = 0.0010: buy-stop 1.1010 (ask high = bid high + 0.0001)
    bh, bl, bc, sp = arr((1.1005, 1.0998, 1.1004), (1.1012, 1.1003, 1.1011), (1.1030, 1.1010, 1.1028))
    side, e, x, pnl, why = simulate(bh, bl, bc, sp, 1.1000, 0.0010, 0.00002)
    assert side == 1 and why == "time" and abs(e - 1.10102) < 1e-9 and abs(x - 1.1028) < 1e-9
    assert abs(pnl - (1.1028 - 1.10102)) < 1e-9


def test_short_breakout_stopped():
    # sell-stop 1.0990 filled at 1.09898; stop = entry + d = 1.09998. In the entry minute the ask high is 1.1002 >= stop,
    # so the worst-case rule takes the stop at once: exit 1.09998 + slip = 1.1000
    bh, bl, bc, sp = arr((1.1001, 1.0989, 1.0991), (1.1009, 1.0992, 1.1005))
    side, e, x, pnl, why = simulate(bh, bl, bc, sp, 1.1000, 0.0010, 0.00002)
    assert side == -1 and why == "stop" and abs(x - 1.1000) < 1e-9
    assert abs(pnl - (1.09898 - 1.1000)) < 1e-9          # loss = d + 2 * slip


def test_both_sides_same_minute_no_trade():
    bh, bl, bc, sp = arr((1.1015, 1.0985, 1.1000),)
    assert simulate(bh, bl, bc, sp, 1.1000, 0.0010, 0.0)[4] == "both-same-minute"


def test_stop_in_entry_minute_is_taken():
    # long triggers (ask high 1.1011) and the same minute's low 1.0995 is below the stop 1.1000
    bh, bl, bc, sp = arr((1.1010, 1.0995, 1.1005), (1.1030, 1.1020, 1.1025))
    side, e, x, pnl, why = simulate(bh, bl, bc, sp, 1.1000, 0.0010, 0.0)
    assert side == 1 and why == "stop" and abs(pnl + 0.0010) < 1e-9


def test_no_trigger_and_nan_minutes():
    bh, bl, bc, sp = arr((np.nan, np.nan, np.nan), (1.1005, 1.0995, 1.1001))
    assert simulate(bh, bl, bc, sp, 1.1000, 0.0010, 0.0)[4] == "no-trigger"
