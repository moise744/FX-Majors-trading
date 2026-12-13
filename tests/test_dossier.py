"""Boundary tests for the dossier builder: known-at-the-time vs learned-later, and blindness."""
import re

import pandas as pd

from engine.movements import dossier as DS


def _items():
    t = lambda s: pd.Timestamp(s, tz="UTC")
    rows = [("a", "US payrolls change", "first_print", "2019-03", 20.0, t("2019-04-05 12:30")),   # before window
            ("b", "CAL Nonfarm Payrolls", "consensus", "2019-04-05", 175000.0, t("2019-04-05 12:29")),
            ("c", "US CPI m/m", "first_print", "2019-03", 0.4, t("2019-04-10 12:30")),          # inside window
            ("d", "US CPI m/m", "first_print", "2019-04", 0.3, t("2019-05-10 12:30")),          # after window: excluded
            ("e", "MoF FX intervention", "event", "2019-04-10", 1.0, t("2019-07-15 08:00")),    # learned later
            ("f", "US GDPNow", "nowcast", "2019-06-30", 1.5, t("2019-04-01 20:15")),
            ("g", "US GDPNow", "nowcast", "2019-06-30", 1.8, t("2019-04-04 20:15"))]          # latest nowcast before t0
    d = pd.DataFrame(rows, columns=["item_id", "source", "kind", "period", "value", "first_known"])
    d["unit"] = "u"; d["publication_time_quality"] = "exact"
    return d


def test_known_and_learned_later_split():
    t0, t1 = pd.Timestamp("2019-04-08 13:00", tz="UTC"), pd.Timestamp("2019-04-11 13:00", tz="UTC")
    known, later = DS.window_items(_items(), t0, t1)
    assert set(known.item_id) == {"a", "b", "c", "g"}          # f is superseded by g; d is after t1
    assert list(later.item_id) == ["e"]


def test_blind_file_has_no_dates_or_direction():
    t0, t1 = pd.Timestamp("2019-04-08 13:00", tz="UTC"), pd.Timestamp("2019-04-11 13:00", tz="UTC")
    known, _ = DS.window_items(_items(), t0, t1)
    txt = DS.blind_text("CASE-0001", "EURUSD", "S2", t0, t1, known, pd.DataFrame(columns=["first_known", "bank", "kind", "path"]))
    assert not re.search(r"20\d\d-\d\d-\d\d", txt.replace("Window length", ""))   # no ISO dates in the table
    assert "| +1d 23:30 | Wed | US CPI m/m |" in txt                                  # CPI 2019-04-10 12:30 vs t0 04-08 13:00
    for word in ("up", "down", "pips", "rose", "fell", "movement", "control"):
        assert not re.search(rf"\b{word}\b", txt.lower())
