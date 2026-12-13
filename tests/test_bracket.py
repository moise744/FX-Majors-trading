import pandas as pd
from engine.bracket import run_bracket

def _bars(rows):
    idx = pd.date_range('2023-01-05 13:00', periods=len(rows), freq='min', tz='UTC')
    return pd.DataFrame(rows, columns=['close', 'high', 'low', 'spread'], index=idx)

def test_long_hits_target_then_stop_order_and_both_in_one_bar_is_stop():
    b = _bars([(1.1000, 1.1000, 1.1000, 0.0001), (1.1050, 1.1100, 1.1000, 0.0001), (1.1100, 1.1200, 1.1000, 0.0001)])
    # entry at ask 1.1001; target 80 pips = 1.1081 -> bar 2 high 1.1100 reaches it; stop 40 = 1.0961 not touched
    assert run_bracket(b, b.index[0], b.index[-1], 1, 40, 80, 1e-4) == (80, 'target')
    b2 = _bars([(1.1000, 1.1000, 1.1000, 0.0001), (1.1000, 1.1090, 1.0950, 0.0001)])
    assert run_bracket(b2, b2.index[0], b2.index[-1], 1, 40, 80, 1e-4) == (-40, 'stop')   # both touched -> stop first

def test_short_time_exit_uses_ask():
    b = _bars([(1.1000, 1.1000, 1.1000, 0.0002), (1.0990, 1.0995, 1.0985, 0.0002)])
    p, why = run_bracket(b, b.index[0], b.index[-1], -1, 40, 80, 1e-4)
    assert why == 'time' and abs(p - 8.0) < 1e-6                                       # sell 1.1000, buy back ask 1.0992
