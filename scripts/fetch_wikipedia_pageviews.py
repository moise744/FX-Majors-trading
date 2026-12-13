"""Fetch English-Wikipedia daily page views (Wikimedia REST API) for the FXI-38 articles, 2015-07-01 -> 2025-12-31, into
the raw store (SRC-72) and data/attention/wiki_pageviews.csv. Generic client name only; one request per article."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
import requests

from engine.info.rawstore import store

UA = {"User-Agent": "fx-research-collector/1.0"}
ART = ["Gold_as_an_investment", "Gold", "United_States_dollar", "Euro", "Japanese_yen", "Pound_sterling", "Swiss_franc",
       "Canadian_dollar", "Australian_dollar", "New_Zealand_dollar"]
rows = []
for a in ART:
    u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20150701/20251231"
    r = requests.get(u, headers=UA, timeout=60)
    store("SRC-72", f"wiki_pageviews_{a}.json", r.content if r.ok else None, u, r.status_code, error=None if r.ok else r.text[:200])
    print(a, r.status_code, len(r.content))
    if r.ok:
        for it in r.json()["items"]:
            rows.append(dict(article=a, day=it["timestamp"][:8], views=it["views"]))
    time.sleep(1.0)
out = ROOT / "data/attention"; out.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(out / "wiki_pageviews.csv", index=False)
print("rows", len(rows))
