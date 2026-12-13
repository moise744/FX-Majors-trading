from engine.risk import pip_value_per_lot, lot_size

def test_pip_values_boundary_cases():
    assert pip_value_per_lot('EURUSD', 1.10) == 10.0
    assert abs(pip_value_per_lot('USDJPY', 150.0) - 6.6667) < 1e-3     # 100000 * 0.01 / 150

def test_four_dollar_risk_sizes():
    assert lot_size('EURUSD', 1.10, 40) == 0.01                          # 40 pips x $0.10 = $4.00
    assert lot_size('EURUSD', 1.10, 50) == 0.0                           # 0.01 lot would risk $5 > $4 -> skip
    assert lot_size('EURUSD', 1.10, 50, step=0.001) == 0.008             # nano lots: $4.00
    assert lot_size('USDJPY', 150.0, 30) == 0.02                         # 30 x $0.0667 x 2 = $4.00 (just fits)
