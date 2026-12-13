"""UK first prints from ONS 'previous versions' (SRC-40; RESEARCH_RULES.md v6 phase 3).

The ONS previous-versions table lists versions v1..vN with a date. Checked 2026-11-14 on D7G7 (CPI annual rate):
v1 ends at 2015 SEP, v2 ends at 2015 NOV and is dated 15 December 2015... v131 ends at 2026 AUG. So the date shown
for version k is the day it was REPLACED, i.e. the publication date of version k+1. Hence:
    publication(v_k) = date listed for v_(k-1); the current page is published on the date listed for v_N.
First print of month P = its value in the earliest version that contains P. Months first seen in v1 are skipped
(v1's own publication date is not listed). Every CSV is kept in the raw store. Polite: 1 request per second."""
import io
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import requests

from engine.info.items import save
from engine.info.rawstore import store
from engine.pit import release_first_known

UA = {"User-Agent": "fx-research-collector/1.0"}
SERIES = {  # name: (ONS uri, unit, plausible publication lag after month end in days)
    "UK CPI y/y": ("/economy/inflationandpriceindices/timeseries/d7g7/mm23", "% y/y", (10, 30)),
    "UK core CPI y/y": ("/economy/inflationandpriceindices/timeseries/dko8/mm23", "% y/y", (10, 30)),
    "UK monthly GDP index": ("/economy/grossdomesticproductgdp/timeseries/ecy2/mgdp", "index", (35, 50)),
}


def get(url):
    for k in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return None


def monthly(csv_text):
    rows = [l.split('","') for l in csv_text.splitlines() if re.match(r'^"\d{4} [A-Z]{3}"', l)]
    return {pd.Period(pd.to_datetime(a.strip('"'), format="%Y %b"), "M"): float(b.strip('"')) for a, b in rows if b.strip('"') not in ("", "x")}


items = []
for name, (uri, unit, window) in SERIES.items():
    page = get("https://www.ons.gov.uk" + uri + "/previous")
    store("SRC-40", f"ons_{uri.split('/')[-2]}_previous_page.html", page.content, page.url, 200)
    listed = {}  # version -> date shown in the same table row
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', page.text, flags=re.S):
        v = re.search(r'previous/v(\d+)', row)
        d = re.search(r'(\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})', row)
        if v and d:
            listed[int(v.group(1))] = pd.Timestamp(d.group(1))
    vers = sorted(listed)
    seen = {}
    for k in vers:
        r = get(f"https://www.ons.gov.uk/generator?format=csv&uri={uri}/previous/v{k}")
        if r is None:
            print("  failed", name, k)
            continue
        store("SRC-40", f"ons_{uri.split('/')[-2]}_v{k}.csv", r.content, r.url, 200)
        pub = listed.get(k - 1)
        q = "scheduled"
        if pub is not None and k in listed and (listed[k] - pub).days < 25:
            pub, q = listed[k], "conservative"   # ambiguous version timing (e.g. ONS lists 7 Dec 2020): use the safe later date
        for p, v in monthly(r.text).items():
            if p not in seen:
                seen[p] = (v, pub, k, q)
        time.sleep(1)
    for p, (v, pub, k, q) in seen.items():
        if pub is None or p < pd.Period("2015-01", "M"):
            continue
        lag = (pub - p.to_timestamp(how="end").normalize()).days
        if not (window[0] <= lag <= window[1]):
            # implausible: ONS version dates are not reliable everywhere (e.g. Nov 2020 CPI would show 7 Dec, true 16 Dec).
            # Use the date version k was replaced, which is always after its publication (safe, possibly weeks late).
            pub, q = listed[k], "conservative"
        items.append(dict(name=name, unit=unit, period=str(p), value=v, pub=pub, version=k, uri=uri, q=q))
    print(name, "versions", len(vers), "first prints", sum(1 for i in items if i["name"] == name))

X = pd.DataFrame(items)
fk = release_first_known(X.pub, "07:00", tz="Europe/London")
out = pd.DataFrame(dict(item_id="UK.ONS." + X.uri.str.split("/").str[-2] + "." + X.period, src_id="SRC-40", source=X.name,
                        kind="first_print", region="UK", currency="GBP", period=X.period, value=X.value, unit=X.unit,
                        first_known=fk.values, publication_time_quality=X.q.values, scheduled_time=fk.values, collection_time=pd.NaT,
                        vintage=0, raw_ref="ONS previous version v" + X.version.astype(str), parser_version="1"))
for c in ("first_known", "scheduled_time", "collection_time"):
    out[c] = pd.to_datetime(out[c], utc=True)
save(out, "uk_ons_first_prints")
lag = (pd.to_datetime(X.pub) - pd.PeriodIndex(X.period, freq="M").to_timestamp(how="end")).dt.days
print(out.groupby("source").agg(n=("value", "size"), first=("period", "min"), last=("period", "max")).to_string())
print("publication lag after month end (days): median", lag.median(), "min", lag.min(), "max", lag.max())
print("publication weekdays:", pd.to_datetime(X.pub).dt.day_name().value_counts().to_dict())
print("conservative (ambiguous timing):", X[X.q == "conservative"][["name", "period", "pub"]].to_string(index=False))
