"""Daily risk calendar for the owner (Review 3 step 2): the next 7 days' high-risk windows, each with its MEASURED effect
from the Truth Sheet. Sources: the latest raw-store captures of the official schedules (fetched now and stored if the
collector has not captured them yet):
- Fed calendar (speeches, testimony, FOMC), times ET;
- ECB Board weekly schedule, times CET/CEST;
- FRED release calendars (upcoming US releases, US Central);
- GDT calendar (12:00 UTC);
- fixed-rule releases (ISM, claims, Conference Board, Chicago PMI) from engine/info/us_schedule.
Output: reports/daily/RISK_CALENDAR_<date>.md (times in New York and Kigali)."""
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
import requests

from engine.info import us_schedule as U
from engine.info.rawstore import last_entry, read, store
from engine.info.sources import SOURCES

UA = {"User-Agent": "fx-research-collector/1.0"}
NY, KGL = "America/New_York", "Africa/Kigali"
now = pd.Timestamp.now(tz="UTC")
horizon = now + pd.Timedelta(days=7)
SRC = {s["name"]: s for s in SOURCES}


def latest(name):
    s = SRC[name]
    e = last_entry(s["src_id"], name)
    fresh = e and e.get("path") and (now - pd.Timestamp(e["collected_utc"])) < pd.Timedelta(hours=24)
    if not fresh:
        url = s["url"](datetime.now(timezone.utc)) if callable(s["url"]) else s["url"]
        r = requests.get(url, headers=UA, timeout=60)
        e = store(s["src_id"], name, r.content if r.status_code == 200 else None, url, r.status_code)
    return read(e["path"]).decode("utf-8", "replace") if e and e.get("path") else ""


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))


EV = []
def add(t, what, who, effect, grade):
    if now - pd.Timedelta(hours=2) <= t <= horizon:
        EV.append(dict(t=t, what=what, who=who, effect=effect, grade=grade))


# Fed calendar
for e in json.loads(latest("fed_calendar.json").encode().decode("utf-8-sig") or "{}").get("events", []):
    if not e.get("month") or not e.get("days") or e.get("type") not in ("Speeches", "Testimony", "FOMC"):
        continue
    tm = (e.get("time") or "").replace(".", "").strip()
    try:
        t = pd.Timestamp(f"{e['month']}-{int(str(e['days']).split(',')[0]):02d} {tm if tm else '12:00 pm'}").tz_localize(NY).tz_convert("UTC")
    except Exception:
        continue
    title = html.unescape(e.get("title", ""))
    if e["type"] == "FOMC" and "Minutes" in title:
        add(t, "FOMC minutes (3 weeks after the meeting)", "FOMC", "Not tested for FX in v6 (MNQ: no tradable reaction); treat as a moderate risk time", "untested")
    elif e["type"] == "FOMC":
        add(t, "FOMC: " + title, "FOMC", "Biggest risk hour: USD 27x, gold 17x normal movement; only about 1/3 done after 5 min; NO reliable direction rule", "B")
    elif "Chair" in title and "Vice" not in title:
        add(t, ("Testimony: " if e["type"] == "Testimony" else "") + title, "Fed CHAIR", "If about policy: USD +76%, gold +63% movement in the hour after. No tight stops", "B")
    else:
        add(t, title, "Fed Governor/VC", "If about policy: USD +9-22%, gold +18% movement (choppy, no direction). Wider stop or smaller size", "A (USD)")

# ECB Board weekly schedule
for m in re.finditer(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), (\d{1,2} \w+ \d{4}) Board member: (.+?) Event: (.+?) Time: (\d{1,2}:\d{2}) (CET|CEST)",
                     text(latest("ecb_weekly_schedule.html"))):
    t = pd.Timestamp(f"{m.group(2)} {m.group(5)}").tz_localize("Europe/Berlin").tz_convert("UTC")
    pres = "Lagarde" in m.group(3)
    add(t, m.group(4)[:110], "ECB " + ("PRESIDENT " if pres else "") + m.group(3),
        "If about policy: euro " + ("+10%" if pres else "+6%") + " more active that day (direction hint: hawkish -> euro up, unproven)", "B")

# FRED release calendars (US Central)
names = {"cpi": "CPI", "employment": "Employment report (payrolls)", "ppi": "PPI", "retail": "Retail sales", "gdp": "GDP",
         "pce": "PCE / personal income", "jolts": "JOLTS", "adp": "ADP employment", "newhome": "New home sales", "philly": "Philly Fed"}
for k, lab in names.items():
    for m in re.finditer(r"(\w+ \d{1,2}, 20\d\d) (\d{1,2}:\d{2}) (am|pm)", text(latest(f"fred_release_calendar_{k}.html"))):
        t = pd.Timestamp(f"{m.group(1)} {m.group(2)} {m.group(3)}").tz_localize("America/Chicago").tz_convert("UTC")
        add(t, "US release: " + lab, "US data", "About 2x normal movement for the hour, but 2/3 priced within 5 min: don't trade the headline", "X for trading / risk time")

# fixed-rule releases for this year and next
for y in {now.year, horizon.year}:
    for k, ts in U.rule_events(y).items():
        if k == "Crude Oil Inventories":
            continue
        for t in ts:
            add(t, "US release: " + k, "US data", "Risk time; priced within minutes", "X for trading / risk time")
    thursdays = pd.date_range(f"{y}-01-01", f"{y}-12-31", freq="W-THU")
    hol = set(U.USFederalHolidayCalendar().holidays(f"{y}-01-01", f"{y}-12-31"))
    thursdays = [d - pd.Timedelta(days=1) if d in hol else d for d in thursdays]   # holiday Thursday (Thanksgiving) -> Wednesday
    for t in U.at(thursdays, "08:30"):
        add(t, "US release: Initial jobless claims (weekly)", "US data", "Small, priced within minutes", "X")

# GDT calendar (12:00 UTC)
gt = text(latest("gdt_calendar.html"))
month = None
for tok in re.finditer(r"((January|February|March|April|May|June|July|August|September|October|November|December) (20\d\d))|(\d{1,2}) Tue Event Event (\d+) 12:00 UTC", gt):
    if tok.group(1):
        month = tok.group(1)
    elif month:
        t = pd.Timestamp(f"{tok.group(4)} {month} 12:00").tz_localize("UTC")
        add(t + pd.Timedelta(hours=2), f"GDT dairy auction {tok.group(5)} (auction 12:00 UTC; results about 2 h later)", "NZD", "NZD busier after results in 2015-2020; since 2021 priced within minutes; NO direction edge any more", "X now")

# Tokyo gotobi days (information, not a risk window): FXI-20 / forward test F1
from engine.gotobi import gotobi_days
for d in gotobi_days(now.tz_convert("Asia/Tokyo").normalize().tz_localize(None), horizon.tz_convert("Asia/Tokyo").normalize().tz_localize(None))[0]:
    add(pd.Timestamp(f"{d:%Y-%m-%d} 09:55").tz_localize("Asia/Tokyo").tz_convert("UTC"), "Tokyo gotobi fix 09:55 JST (USDJPY)", "Japanese importers",
        "USDJPY tended to firm 07:00-09:55 Tokyo (+3 bp 2015-20, +1.4 bp 2021-23; not significant). Watch only, being tested live", "C")
E = pd.DataFrame(EV).drop_duplicates(["t", "what"]).sort_values("t")
out = ROOT / "reports/daily"; out.mkdir(parents=True, exist_ok=True)
day = now.tz_convert(KGL).strftime("%Y-%m-%d")
lines = [f"# Risk calendar: {day} (next 7 days)", "",
         "Built automatically from official schedules. **Effect** = what our tests measured (Truth Sheet). These are **risk windows**: no tight stops, smaller size or wait. None of them is a direction signal.", "",
         "| New York | Kigali | Event | Who | Measured effect | Grade |", "|---|---|---|---|---|---|"]
for r in E.itertuples():
    lines.append(f"| {r.t.tz_convert(NY):%a %d %b %H:%M} | {r.t.tz_convert(KGL):%a %H:%M} | {r.what} | {r.who} | {r.effect} | {r.grade} |")
(out / f"RISK_CALENDAR_{day}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
print(f"\n{len(E)} events -> reports/daily/RISK_CALENDAR_{day}.md")
