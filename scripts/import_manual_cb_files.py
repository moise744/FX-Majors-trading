"""Import the owner-supplied central-bank files (collected 2026-11-18 in the owner's browser with a browser assistant from the
official RBA, RBNZ, ECB and BoE sites), after verification (RESEARCH_RULES.md v6 phase 3).

Verification done before import (2026-11-18):
- RBA: all 26 rate changes 2015-2025 match the owned BIS policy-rate series (to 0.01, within 3 days);
- RBNZ: all 31 changes 2015-2025 match BIS;
- BoE 2015-16: the file gave MPC meeting dates; each page was fetched and its "Published on" date used. From Aug 2015
  that is the decision day; for Jan-Jul 2015 the pages are minutes published two weeks later, so only Thursday file
  dates are kept as date-only and the other 3 are dropped;
- ECB: all 187 links return HTTP 200; decision dates equal the owned list, plus 2020-03-18 (emergency PEPP, evening).
Copies of the files are kept in data/manual_import/2026-11-18/ with a SHA-256 manifest. 2026 rows are not imported."""
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from engine.info.items import save
from engine.info.rawstore import read
from engine.pit import release_first_known

SRC = Path("C:/Users/USER/Downloads")
DST = Path("data/manual_import/2026-11-18")
DST.mkdir(parents=True, exist_ok=True)
FILES = ["rba_cash_rate_decisions.csv", "rba_decision_dates.csv", "rbnz_ocr_decisions.csv", "ecb_mopo_links.csv", "boe_mpc_2015_2016.csv"]
man = []
for f in FILES:
    shutil.copy2(SRC / f, DST / f)
    man.append(dict(file=f, sha256=hashlib.sha256((DST / f).read_bytes()).hexdigest(), source="owner browser session (browser assistant), official site", collected="2026-11-18"))
(DST / "MANIFEST.json").write_text(json.dumps(man, indent=1))

rows = []
def add(bank, ccy, region, src, day, hm, tz, q, ref):
    rows.append(dict(bank=bank, ccy=ccy, region=region, src=src, date=pd.Timestamp(day), hm=hm, tz=tz, q=q, ref=ref))

r = pd.read_csv(DST / "rba_decision_dates.csv")
for x in r[(r.release_date >= "2015-01-01") & (r.release_date <= "2025-12-31")].itertuples():
    add("RBA", "AUD", "AU", "SRC-55", x.release_date, "14:30", "Australia/Sydney", "scheduled", x.page_url)
n = pd.read_csv(DST / "rbnz_ocr_decisions.csv")
for x in n[(n.announcement_date >= "2015-01-01") & (n.announcement_date <= "2025-12-31")].itertuples():
    add("RBNZ", "NZD", "NZ", "SRC-57", x.announcement_date, "23:59", "Pacific/Auckland", "date-only", x.page_url)   # time not verified
b = pd.read_csv(DST / "boe_mpc_2015_2016.csv")
mani = [json.loads(l) for l in open("data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
pages = {e["name"]: e["path"] for e in mani if e["name"].startswith("boe_mpc_") and e.get("path")}
for x in b.itertuples():
    d = pd.Timestamp(x.decision_date)
    if d >= pd.Timestamp("2015-08-01"):
        t = read(pages[f"boe_mpc_{x.decision_date}.html"]).decode("utf-8", "replace")
        pub = pd.Timestamp(re.search(r"Published on\s+(\d{1,2} \w+ \d{4})", t).group(1))
        add("BoE", "GBP", "UK", "SRC-41", pub, "12:00", "Europe/London", "scheduled", x.page_url)
    elif d.weekday() == 3:
        add("BoE", "GBP", "UK", "SRC-41", d, "23:59", "Europe/London", "date-only", x.page_url + " | Thursday file date, minutes page")
add("ECB", "EUR", "EA", "SRC-26", "2020-03-18", "23:59", "Europe/Berlin", "date-only", "ecb_mopo_links.csv | emergency PEPP announcement (evening)")
X = pd.DataFrame(rows)
fk = pd.Series([release_first_known([d], hm, tz=tz).iloc[0] for d, hm, tz in zip(X.date, X.hm, X.tz)])
it = pd.DataFrame(dict(item_id="CB." + X.bank + "." + X.date.dt.strftime("%Y-%m-%d") + ".mi", src_id=X.src, source=X.bank + " decision",
                       kind="decision", region=X.region, currency=X.ccy, period=X.date.dt.strftime("%Y-%m-%d"), value=1.0, unit="event",
                       first_known=fk, publication_time_quality=X.q, scheduled_time=fk, collection_time=pd.NaT, vintage=0,
                       raw_ref=X.ref, parser_version="1"))
it["collection_time"] = pd.to_datetime(it.collection_time, utc=True)
it = it.drop_duplicates("item_id")
save(it, "cb_decisions_manual_import")
print(it.groupby("source").agg(n=("period", "size"), first=("period", "min"), last=("period", "max")).to_string())

# ECB texts 2017-2020 missing from the text store
E = pd.read_csv(DST / "ecb_mopo_links.csv")
I = pd.read_parquet("data/text/index.parquet")
have = set(zip(I[I.bank == "ECB"].date, I[I.bank == "ECB"].kind))
ecbd = pd.read_parquet("data/items/cb_decisions.parquet"); ecbd = ecbd[ecbd.source == "ECB decision"].set_index("period").first_known
ecb_pages = {e["name"]: e["path"] for e in mani if e["name"].startswith("ecb_") and e.get("path")}
new = []
for x in E[E.date <= "2020-12-31"].itertuples():
    kind = "press_release" if x.type == "decision" else "intro_statement"
    if (x.date, kind) in have or f"ecb_{x.type}_{x.date}.html" not in ecb_pages:
        continue
    raw = read(ecb_pages[f"ecb_{x.type}_{x.date}.html"]).decode("utf-8", "replace")
    m = re.search(r"<main", raw)
    body = raw[m.start():] if m else raw
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()
    p = Path(f"data/text/ECB/{x.date}_{kind}.txt"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding="utf-8")
    new.append(dict(bank="ECB", date=x.date, kind=kind, url=x.page_url, path=str(p).replace("\\", "/"),
                    first_known=ecbd.get(x.date, pd.NaT), n_chars=len(txt)))
I = pd.concat([I, pd.DataFrame(new)], ignore_index=True)
I.to_parquet("data/text/index.parquet", index=False)
print("ECB texts added:", len(new), "| ECB texts now:", I[I.bank == "ECB"].groupby("kind").size().to_dict())
