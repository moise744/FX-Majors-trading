"""Measured risk windows for tagging trades (Playbook section 2; the evidence is in the Truth Sheet).
red: FOMC decision/press conference, Fed Chair speech/testimony, ECB President; window [t - 15 min, t + 60 min].
orange: other Fed Governor/VC speeches, other ECB Board, high-importance US releases; window [t - 15 min, t + 30 min].
Event sources: the latest raw-store captures (Fed calendar JSON with history; ECB press feed captures with times; FRED
release calendars; rule-based US releases)."""
from __future__ import annotations

import html
import json
import re

import pandas as pd

from engine.info.rawstore import read

WIN = {"red": (pd.Timedelta(minutes=15), pd.Timedelta(minutes=60)), "orange": (pd.Timedelta(minutes=15), pd.Timedelta(minutes=30))}
NY = "America/New_York"


def tag(trade_times_utc: pd.Series, events: pd.DataFrame) -> pd.Series:
    """events: columns t (UTC), level ('red'/'orange'), label. Returns the worst level per trade time and the event label."""
    out = []
    for t in trade_times_utc:
        lvl, lab = "clear", ""
        for level in ("red", "orange"):
            b, a = WIN[level]
            hit = events[(events.level == level) & (events.t - b <= t) & (t <= events.t + a)]
            if len(hit):
                lvl, lab = level, hit.label.iloc[0]
                break
        out.append((lvl, lab))
    return pd.Series(out, index=trade_times_utc.index)


def _text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))


def build_events(manifest: list[dict]) -> pd.DataFrame:
    rows = []
    def latest(name):
        e = [z for z in manifest if z["name"] == name and z.get("path")]
        return read(e[-1]["path"]).decode("utf-8", "replace") if e else ""
    # Fed calendar (contains past and upcoming events)
    try:
        J = json.loads(latest("fed_calendar.json").encode().decode("utf-8-sig") or "{}").get("events", [])
    except Exception:
        J = []
    for e in J:
        if not e.get("month") or not e.get("days") or e.get("type") not in ("Speeches", "Testimony", "FOMC"):
            continue
        tm = (e.get("time") or "").replace(".", "").strip()
        try:
            t = pd.Timestamp(f"{e['month']}-{int(str(e['days']).split(',')[0]):02d} {tm or '12:00 pm'}").tz_localize(NY).tz_convert("UTC")
        except Exception:
            continue
        title = html.unescape(e.get("title", ""))
        if e["type"] == "FOMC" and "Minutes" in title:
            continue
        red = e["type"] == "FOMC" or ("Chair" in title and "Vice" not in title)
        rows.append(dict(t=t, level="red" if red else "orange", label=title[:80]))
    # ECB press feed captures: speeches/interviews with publication times (pubDate)
    seen = set()
    for z in manifest:
        if z["name"] != "ecb_press.xml" or not z.get("path") or z["path"] in seen:
            continue
        seen.add(z["path"])
        for it in re.findall(r"<item>(.*?)</item>", read(z["path"]).decode("utf-8", "replace"), flags=re.S):
            ti = re.search(r"<title>(.*?)</title>", it, re.S); d = re.search(r"<pubDate>(.*?)</pubDate>", it)
            l = re.search(r"<link>(.*?)</link>", it)
            if not (ti and d and l) or "/key/" not in l.group(1):
                continue
            t = pd.Timestamp(d.group(1)).tz_convert("UTC")
            rows.append(dict(t=t, level="red" if "Lagarde" in ti.group(1) else "orange", label="ECB: " + _text(ti.group(1))[:70]))
    # FRED release calendars (upcoming and past dates of the year, US Central)
    for z in {z["name"] for z in manifest if z["name"].startswith("fred_release_calendar_")}:
        for m in re.finditer(r"(\w+ \d{1,2}, 20\d\d) (\d{1,2}:\d{2}) (am|pm)", _text(latest(z))):
            t = pd.Timestamp(f"{m.group(1)} {m.group(2)} {m.group(3)}").tz_localize("America/Chicago").tz_convert("UTC")
            rows.append(dict(t=t, level="orange", label="US release: " + z.replace("fred_release_calendar_", "").replace(".html", "")))
    E = pd.DataFrame(rows, columns=["t", "level", "label"]).drop_duplicates(["t", "label"])
    return E.sort_values("t").reset_index(drop=True)
