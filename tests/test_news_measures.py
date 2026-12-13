"""Boundary tests for the FXI-3 news measures (hand-built GDELT-like aggregates)."""
import numpy as np
import pandas as pd

from engine.movements import news as N


def _agg(days=40):
    ft = pd.date_range("2016-01-01", periods=days * 96, freq="15min", tz="UTC")
    rows = []
    for t in ft:
        rows.append(dict(region="US", file_ts=t, n_events=100.0, tone_mean=-1.0))
        rows.append(dict(region="UK", file_ts=t, n_events=50.0, tone_mean=-1.0))
    return pd.DataFrame(rows), ft


def test_burst_detected_only_where_activity_doubles():
    agg, ft = _agg()
    spike = ft[35 * 96 + 40]                                   # day 35, after the 28-day warm-up
    agg.loc[(agg.region == "UK") & (agg.file_ts == spike), "n_events"] = 150.0   # 3x the usual 50
    T = N.intensity_table(agg, ft)
    uk = T[T.region == "UK"].set_index("file_ts")
    assert abs(uk.loc[spike, "I"] - np.log2(151 / 51)) < 1e-9
    assert (uk.drop(spike).I.dropna().abs() < 1e-9).all()        # everywhere else exactly at baseline
    m = N.case_measures(T, "GBPUSD", spike, spike + pd.Timedelta(minutes=30))
    assert m["N1"] == 1 and m["burst_regions"] == "UK"
    m_pre = N.case_measures(T, "GBPUSD", spike + pd.Timedelta(minutes=60), spike + pd.Timedelta(minutes=90))
    assert m_pre["N2"] == 1 and m_pre["N1"] == 0                # the burst sits in the 2 h before
    m_other = N.case_measures(T, "USDJPY", spike, spike + pd.Timedelta(minutes=30))
    assert m_other["N1"] == 0                                    # UK news does not count for USDJPY


def test_warmup_has_no_baseline_and_missing_files_are_not_zero():
    agg, ft = _agg(days=30)
    T = N.intensity_table(agg, ft)
    assert T[T.file_ts < ft[20 * 96]].I.isna().all()             # fewer than 20 prior days: no baseline
    agg2 = agg[agg.file_ts != ft[25 * 96]]
    T2 = N.intensity_table(agg2, ft.delete(25 * 96))
    assert ft[25 * 96] not in set(T2.file_ts)                   # a file never processed is absent, not a zero


def test_relative_tone_sign():
    agg, ft = _agg()
    w0 = ft[36 * 96]; w1 = w0 + pd.Timedelta(hours=2)
    agg.loc[(agg.region == "UK") & (agg.file_ts >= w0) & (agg.file_ts <= w1), "tone_mean"] = 1.0   # UK news turns positive
    T = N.intensity_table(agg, ft)
    m = N.case_measures(T, "GBPUSD", w0, w1)
    assert m["R"] > 1.5                                          # base (GBP) tone improves vs quote (USD)
