import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from engine.info.event_windows import tag


def test_tag_windows():
    E = pd.DataFrame({"t": pd.to_datetime(["2026-12-09 19:00", "2026-12-10 13:30"], utc=True),
                      "level": ["red", "orange"], "label": ["FOMC", "CPI"]})
    T = pd.Series(pd.to_datetime(["2026-12-09 18:46", "2026-12-09 18:44", "2026-12-09 20:00", "2026-12-09 20:01",
                                  "2026-12-10 13:15", "2026-12-10 14:01", "2026-12-11 10:00"], utc=True))
    r = tag(T, E)
    assert [x[0] for x in r] == ["red", "clear", "red", "clear", "orange", "clear", "clear"]
    assert r.iloc[0][1] == "FOMC"
