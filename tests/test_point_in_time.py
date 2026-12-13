"""Automated point-in-time tests (RESEARCH_RULES.md: first-known-timestamp rule)."""
import pandas as pd
import pytest

from engine.pit import release_first_known, information_state, asof, assert_no_future, cot_first_known, daily_close_first_known, edgar_first_known, to_utc


def test_asof_never_returns_a_future_value():
    t = pd.DataFrame({"first_known": pd.to_datetime(["2024-03-04 21:15", "2024-03-05 21:15"], utc=True), "value": [13.0, 99.0]})
    # 2024-03-05 10:00 ET = 15:00 UTC: only the 03-04 value is known
    assert asof(t, pd.Timestamp("2024-03-05 10:00", tz="America/New_York")) == 13.0
    assert asof(t, pd.Timestamp("2024-03-04 12:00", tz="America/New_York")) is None


def test_daily_close_is_not_usable_during_its_own_session():
    fk = daily_close_first_known(["2024-03-05"])
    assert fk.iloc[0] > to_utc(pd.Timestamp("2024-03-05 15:59", tz="America/New_York"))


def test_cot_is_known_on_friday_not_on_the_tuesday_it_describes():
    fk = cot_first_known(["2024-03-05"])  # a Tuesday
    assert fk.iloc[0] == pd.Timestamp("2024-03-08 15:30", tz="America/New_York").tz_convert("UTC")
    with pytest.raises(AssertionError):
        assert_no_future(fk, pd.Timestamp("2024-03-06 10:00", tz="America/New_York"))


def test_edgar_acceptance_time_is_used_as_is():
    fk = edgar_first_known(["2024-02-01T21:30:12.000Z"])
    assert fk.iloc[0] == pd.Timestamp("2024-02-01 16:30:12", tz="America/New_York").tz_convert("UTC")


def test_cross_source_timestamps_normalise_and_naive_is_refused():
    assert to_utc(pd.Timestamp("2024-07-01 09:30", tz="America/New_York")) == pd.Timestamp("2024-07-01 13:30", tz="UTC")
    assert to_utc(pd.Timestamp("2024-01-02 09:30", tz="America/New_York")) == pd.Timestamp("2024-01-02 14:30", tz="UTC")
    with pytest.raises(ValueError):
        to_utc(pd.Timestamp("2024-01-02 09:30"))


def test_information_state_accumulates_and_never_backfills_final_or_revision():
    ny = "America/New_York"
    items = pd.DataFrame({
        "source": ["ADP", "claims", "consensus_NFP", "NFP", "NFP"],
        "period": ["2024-06", "2024-06-29", "2024-06", "2024-06", "2024-06"],
        "status": ["final", "final", "snapshot", "first_print", "revision"],
        "value": [150, 238, 190, 206, 118],
        "first_known": pd.to_datetime(["2024-07-03 08:15", "2024-07-03 08:30", "2024-07-04 12:00", "2024-07-05 08:30", "2024-08-02 08:30"]).tz_localize(ny),
    })
    s1 = information_state(items, pd.Timestamp("2024-07-05 08:29", tz=ny))   # one minute before the payrolls release
    assert set(s1.source) == {"ADP", "claims", "consensus_NFP"}                 # the final number is not yet known
    s2 = information_state(items, pd.Timestamp("2024-07-05 08:31", tz=ny))
    assert 206 in set(s2.value) and 118 not in set(s2.value)                     # first print known, later revision not
    s3 = information_state(items, pd.Timestamp("2024-08-02 09:00", tz=ny))
    latest = s3[(s3.source == "NFP") & s3.is_latest_known]
    assert list(latest.value) == [118]                                           # revision supersedes only from its own time


def test_naive_first_known_is_refused_and_empty_state_has_consistent_schema():
    ny = "America/New_York"
    items = pd.DataFrame({"source": ["A"], "period": ["p"], "value": [1], "first_known": pd.to_datetime(["2024-07-05 08:30"]).tz_localize(ny)})
    empty = information_state(items, pd.Timestamp("2024-07-01", tz=ny))
    assert "is_latest_known" in empty.columns and len(empty) == 0
    with pytest.raises(ValueError):
        information_state(items.assign(first_known=pd.to_datetime(["2024-07-05 08:30"])), pd.Timestamp("2024-07-06", tz=ny))
    with pytest.raises(ValueError):
        asof(items.assign(first_known=pd.to_datetime(["2024-07-05 08:30"])), pd.Timestamp("2024-07-06", tz=ny))
    with pytest.raises(ValueError):
        assert_no_future(pd.to_datetime(["2024-07-05 08:30"]), pd.Timestamp("2024-07-06", tz=ny))


def test_release_first_known_uses_each_countrys_own_daylight_saving():
    # UK 07:00 London: 07:00 UTC in winter, 06:00 UTC in summer (BST)
    uk = release_first_known(["2024-01-15", "2024-07-15"], "07:00", "GBP")
    assert list(uk.dt.strftime("%H:%M")) == ["07:00", "06:00"]
    # Australia 11:30 Sydney: 00:30 UTC in January (AEDT, UTC+11), 01:30 UTC in July (AEST, UTC+10)
    au = release_first_known(["2024-01-15", "2024-07-15"], "11:30", "AUD")
    assert list(au.dt.strftime("%H:%M")) == ["00:30", "01:30"]
    # Japan 08:50 Tokyo has no DST: always 23:50 UTC on the PREVIOUS calendar day
    jp = release_first_known(["2024-07-15"], "08:50", "JPY")
    assert str(jp.iloc[0]) == "2024-07-14 23:50:00+00:00"
    # US 08:30 New York in the March gap week when US is on DST but Europe is not: 12:30 UTC
    us = release_first_known(["2024-03-15"], "08:30", "USD")
    assert str(us.iloc[0]) == "2024-03-15 12:30:00+00:00"
