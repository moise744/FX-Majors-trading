"""Central-bank decision items for SNB, BoC and BoE (RESEARCH_RULES.md v6 phase 3), from official pages kept in the raw store.
Announcement clocks (scheduled; verify against each release when building dossiers):
  SNB 09:30 Zurich (the 2015-01-15 unscheduled floor removal 10:30); BoC 10:00 Toronto (FAD days); BoE 12:00 London
  (07:00 London on 2015-08-06 'Super Thursday' style days is NOT assumed; 12:00 kept, quality 'scheduled')."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from engine.info.items import save
from engine.pit import release_first_known

rows = []
s = pd.read_csv("data/events/snb_decisions.csv", parse_dates=["date"])
for r in s.itertuples():
    rows.append(dict(bank="SNB", ccy="CHF", region="CH", src="SRC-50", date=r.date, hm=r.local_time, tz="Europe/Zurich",
                     q="exact" if r.type.startswith("unscheduled") else "scheduled", ref=r.source + " | " + r.type))
p = Path("data/events/boc_boe_decisions_probe.csv")
if p.exists():
    b = pd.read_csv(p)
    for r in b[b.bank == "BoC"].itertuples():
        rows.append(dict(bank="BoC", ccy="CAD", region="CA", src="SRC-53", date=pd.Timestamp(r.date), hm="10:00", tz="America/Toronto",
                         q="scheduled", ref=r.url))
    import json, re
    from engine.info.rawstore import read
    man = [json.loads(l) for l in open("data/archive/manifest.jsonl", encoding="utf-8")]
    pages = {e["name"]: e["path"] for e in man if e["name"].startswith("boe_mps_") and e.get("path")}
    for r in b[b.bank == "BoE"].itertuples():
        t = read(pages[f"boe_mps_{r.date}.html"]).decode("utf-8", "replace")
        d = re.search(r"Published on\s+(\d{1,2} \w+ \d{4})", t)
        assert d, r.date
        day = pd.Timestamp(d.group(1))
        assert day.strftime("%Y-%m") == r.date, (r.date, day)
        rows.append(dict(bank="BoE", ccy="GBP", region="UK", src="SRC-41", date=day, hm="12:00", tz="Europe/London",
                         q="scheduled", ref=r.url))
u = pd.read_csv("data/events/cb_unscheduled_from_bis.csv", parse_dates=["date"])
CC = {"BoE": ("GBP", "UK", "SRC-41"), "BoC": ("CAD", "CA", "SRC-53")}
for r in u.itertuples():  # time not verified: conservative end of the local day, quality date-only
    rows.append(dict(bank=r.bank, ccy=CC[r.bank][0], region=CC[r.bank][1], src=CC[r.bank][2], date=r.date, hm="23:59",
                     tz=r.local_tz, q="date-only", ref="BIS policy-rate change | " + r.note))
X = pd.DataFrame(rows)
fk = pd.Series([release_first_known([d], hm, tz=tz).iloc[0] for d, hm, tz in zip(X.date, X.hm, X.tz)])
item = pd.DataFrame(dict(item_id="CB." + X.bank + "." + X.date.dt.strftime("%Y-%m-%d"), src_id=X.src, source=X.bank + " decision",
                         kind="decision", region=X.region, currency=X.ccy, period=X.date.dt.strftime("%Y-%m-%d"), value=1.0,
                         unit="event", first_known=fk, publication_time_quality=X.q, scheduled_time=fk, collection_time=pd.NaT,
                         vintage=0, raw_ref=X.ref, parser_version="1"))
item["collection_time"] = pd.to_datetime(item.collection_time, utc=True)
save(item, "cb_decisions_other")
print(item.groupby("source").period.agg(["count", "min", "max"]).to_string())
