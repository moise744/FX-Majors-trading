import os, sys
import numpy as np
import pandas as pd
import pytest

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.carry_portfolio import G10, target_weights, vol_scale, expected_monthly_income


def test_weights_dollar_neutral_gross_one_and_extremes():
    rates = {"USD": 3.9, "EUR": 2.5, "GBP": 3.75, "JPY": 1.0, "CHF": 0.0, "CAD": 2.25, "AUD": 4.35, "NZD": 2.75, "NOK": 4.25, "SEK": 1.75}
    w = target_weights(rates)
    assert abs(sum(w.values())) < 1e-12
    assert abs(sum(abs(x) for x in w.values()) - 1.0) < 1e-12
    longs = sorted([c for c, x in w.items() if x > 0])
    shorts = sorted([c for c, x in w.items() if x < 0])
    assert longs == sorted(["AUD", "NOK", "USD"]) and shorts == sorted(["CHF", "JPY", "SEK"])
    assert all(abs(abs(w[c]) - 0.5 / 3) < 1e-12 for c in longs + shorts)


def test_weights_match_research_rule_on_history():
    """Reproduce the research rule (rank 'first', tercile k=3) independently for every month end on real data."""
    f = os.path.join(ROOT, 'data', 'macro_fundamental', 'wide', 'bis_policy_wide_daily.csv')
    if not os.path.exists(f):
        pytest.skip('wide BIS policy data not on disk')
    pol = pd.read_csv(f, index_col=0, parse_dates=True).ffill().resample('M').last()
    n = 0
    for d, row in pol.loc['2005':].iterrows():
        r = {c: float(row[c]) for c in G10 if c in row.index and pd.notna(row[c])}
        if len(r) < 10:
            continue
        w = target_weights(r)
        order = sorted(r, key=lambda c: (-r[c], G10.index(c)))  # independent ordering; ties are rare (ties resolved by list order in rank 'first')
        top, bot = set(order[:3]), set(order[-3:])
        # allow tie-driven differences only when the boundary rates are exactly equal
        if len({r[c] for c in order[:4]}) == 4 and len({r[c] for c in order[-4:]}) == 4:
            assert {c for c, x in w.items() if x > 0} == top
            assert {c for c, x in w.items() if x < 0} == bot
            n += 1
    assert n > 100


def test_vol_scale_and_income():
    r = pd.Series(np.random.default_rng(0).normal(0.002, 0.01, 24))
    s = vol_scale(r)
    assert 0 < s <= 3.0
    assert vol_scale(r.iloc[:5]) == 1.0
    w = {"AUD": 0.5, "JPY": -0.5, "EUR": 0.0}
    inc = expected_monthly_income(w, {"AUD": 4.0, "JPY": 0.0, "EUR": 2.0})
    assert abs(inc - (0.5 * 2.0 + (-0.5) * (-2.0)) / 1200.0) < 1e-12
