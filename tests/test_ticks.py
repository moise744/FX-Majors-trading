import pandas as pd
from engine.ticks import decode_ticks, encode_ticks_for_test

def test_decode_synthetic_ticks_round_trip():
    raw = encode_ticks_for_test([(0, 110012, 110010), (1500, 110020, 110017), (3_599_999, 109990, 109985)])
    t = decode_ticks(raw, pd.Timestamp('2023-01-05 13:00', tz='UTC'), 1e-5)
    assert len(t) == 3
    assert t.index[1] == pd.Timestamp('2023-01-05 13:00:01.500', tz='UTC')
    assert abs(t.ask.iloc[0] - 1.10012) < 1e-12 and abs(t.bid.iloc[2] - 1.09985) < 1e-12
    assert t.index[-1] < pd.Timestamp('2023-01-05 14:00', tz='UTC')

def test_decode_empty_file():
    assert decode_ticks(b'', pd.Timestamp('2023-01-05 13:00', tz='UTC'), 1e-5).empty
