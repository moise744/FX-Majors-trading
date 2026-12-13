"""Hand-built boundary test: items -> information_state never shows an item before its first_known."""
import pandas as pd
import pytest

from engine.info.items import ITEM_COLUMNS, load, save, validate
from engine.pit import information_state


def _items():
    fk = pd.to_datetime(["2022-05-06 12:30", "2022-06-03 12:30", "2022-06-03 12:30"], utc=True)
    return pd.DataFrame(dict(item_id=["a", "b", "c"], src_id="SRC-1", source="US payrolls change",
                             kind=["first_print", "first_print", "revision"], region="US", currency="USD",
                             period=["2022-04", "2022-05", "2022-04"], value=[428.0, 390.0, 436.0], unit="k",
                             first_known=fk, publication_time_quality="exact", scheduled_time=fk,
                             collection_time=pd.NaT, vintage=[0, 0, 1], raw_ref="x", parser_version="1"))


def test_roundtrip_and_pit(tmp_path):
    save(_items(), "t", tmp_path); d = load(["t"], tmp_path)
    assert list(d.columns) == ITEM_COLUMNS
    s = information_state(d, pd.Timestamp("2022-06-03 12:29", tz="UTC"))
    assert list(s.item_id) == ["a"]                     # one minute before the June release: only April's first print
    s = information_state(d, pd.Timestamp("2022-06-03 12:30", tz="UTC"))
    latest = s[s.is_latest_known]
    assert set(latest.item_id) == {"b", "c"}            # the April revision supersedes the first print only from June


def test_validation_rejects_naive_and_bad_kind():
    d = _items(); d["first_known"] = d.first_known.dt.tz_localize(None)
    with pytest.raises(ValueError): validate(d)
    d = _items(); d.loc[0, "kind"] = "rumour"
    with pytest.raises(ValueError): validate(d)
