"""Hand-built boundary cases for engine.trend_pyramid (FXI-34). Zero costs unless stated; N = 1, price around 100."""
import numpy as np

from engine.trend_pyramid import simulate


def run(c, o=None, h=None, l=None, d=None, add=True, hs=0.0, comm=0.0):
    c = np.array(c, float); n = len(c)
    o = c.copy() if o is None else np.array(o, float)
    h = np.maximum(o, c) if h is None else np.array(h, float)
    l = np.minimum(o, c) if l is None else np.array(l, float)
    d = np.ones(n) if d is None else np.array(d, float)
    z = np.zeros(n)
    return simulate(o, h, l, c, z + hs, np.ones(n), d, z, z, comm, 2.0, 3.0, 1.0, 4, add)


def test_initial_stop_loss_is_minus_one_R():
    # long at 100 (stop 98); next day low 97.5, open 99.5 -> exit at 98: gross log(98/100)/(2/100) ~ -1.01 R
    t = run([100, 99], o=[100, 99.5], h=[100, 99.6], l=[100, 97.5], d=[1, 0])
    assert len(t) == 1 and t[0, 2] == 1
    assert abs(t[0, 4] - np.log(98 / 100) / 0.02) < 1e-9


def test_gap_through_stop_fills_at_open():
    t = run([100, 96], o=[100, 96.5], h=[100, 96.8], l=[100, 95.0], d=[1, 0])
    assert abs(t[0, 4] - np.log(96.5 / 100) / 0.02) < 1e-9


def test_adds_and_trailing_exit():
    # closes 100, 101 (add 2 @101, stop->99), 102 (add 3 @102, stop->100), 103 (add 4 @103, stop->101),
    # 104 (trail max(101, 104-3)=101), then a day with low 100.5 -> exit at 101 (open 103.5)
    c = [100, 101, 102, 103, 104, 102]
    o = [100, 100.5, 101.5, 102.5, 103.5, 103.5]
    l = [100, 100.5, 101.5, 102.5, 103.5, 100.5]
    t = run(c, o=o, l=l, d=[1, 0, 0, 0, 0, 0])
    assert t[0, 2] == 4 and t[0, 1] == 5
    g = sum(np.log(101 / e) for e in (100, 101, 102, 103)) / 0.02
    assert abs(t[0, 4] - g) < 1e-9


def test_no_add_variant_and_short_side():
    c = [100, 99, 98, 97, 99.5]
    t = run(c, d=[-1, 0, 0, 0, 0], add=False, h=[100, 99, 98, 97, 100.5], o=[100, 99, 98, 97, 99.5])
    # short @100, best 97 -> stop min(102, 97+3=100); day 5 high 100.5 >= 100 -> exit at max(100, open 99.5) = 100
    assert t[0, 2] == 1 and abs(t[0, 4]) < 1e-9


def test_costs_reduce_net():
    t = run([100, 99], o=[100, 99.5], h=[100, 99.6], l=[100, 97.5], d=[1, 0], hs=0.0001, comm=0.00007)
    assert abs((t[0, 4] - t[0, 3]) - (0.0002 + 0.00007) / 0.02) < 1e-9


def test_open_trade_closed_at_end():
    t = run([100, 100.5, 100.8], d=[1, 0, 0])
    assert t[0, 1] == 2 and abs(t[0, 4] - np.log(100.8 / 100) / 0.02) < 1e-9
