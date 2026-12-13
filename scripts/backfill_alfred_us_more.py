"""More US first prints from ALFRED vintages (SRC-3, SRC-9; RESEARCH_RULES.md v6 phase 3), cross-checked against the
investing.com calendar 'actual' (SRC-60) as the standing two-source check (ART-FX-1).

Release dates come from the calendar (exact release minute, fixed UTC+1 clock, verified). For each release, the ALFRED
vintage of that New York date is fetched; the first print is the newest observation in that vintage, transformed to
match the calendar's headline (m/m % change, or level). Raw ALFRED responses are kept in the raw store."""
import io
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import requests

from engine.info.items import load, save
from engine.info.rawstore import store

UA = {"User-Agent": "fx-research-collector/1.0"}
SPECS = [  # (ALFRED id, calendar event name, transform, item source name, unit)
    ("CPIAUCSL", "CAL CPI (MoM)", "pct", "US CPI m/m", "% m/m"),
    ("CPILFESL", "CAL Core CPI (MoM)", "pct", "US core CPI m/m", "% m/m"),
    ("UNRATE", "CAL Unemployment Rate", "level", "US unemployment rate", "%"),
    ("RSAFS", "CAL Retail Sales (MoM)", "pct", "US retail sales m/m", "% m/m"),
    ("CES0500000003", "CAL Average Hourly Earnings (MoM)", "pct", "US average hourly earnings m/m", "% m/m"),
]
cal = load(["us_calendar_actual"])
rows, checks = [], []
for sid, ev, tf, name, unit in SPECS:
    c = cal[cal.source == ev].copy()
    c = c[(c.first_known >= "2015-01-01") & (c.first_known < "2025-01-01")]
    for r in c.itertuples():
        d = r.first_known.tz_convert("America/New_York").date()
        url = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={d}"
        resp = None
        for k in range(4):
            try:
                resp = requests.get(url, headers=UA, timeout=60)
                if resp.status_code == 200 and resp.text[:4] in ("obse", "DATE"):
                    break
            except Exception:
                pass
            time.sleep(5 * (k + 1))
        if resp is None or resp.status_code != 200:
            checks.append(dict(series=name, release=d, alfred=np.nan, calendar=r.value, note="fetch failed"))
            continue
        store("SRC-3" if sid.startswith("CPI") else "SRC-9", f"alfred_{sid}_vintage_{d}.csv", resp.content, url, 200)
        x = pd.read_csv(io.StringIO(resp.text))
        x.columns = ["date", "v"]
        x["v"] = pd.to_numeric(x.v, errors="coerce")
        x = x.dropna()
        val = round(100 * (x.v.iloc[-1] / x.v.iloc[-2] - 1), 1) if tf == "pct" else round(x.v.iloc[-1], 1)
        period = x.date.iloc[-1][:7]
        rows.append(dict(item_id=f"US.{sid}.{period}", src_id="SRC-3" if sid.startswith("CPI") else "SRC-9", source=name,
                         kind="first_print", region="US", currency="USD", period=period, value=val, unit=unit,
                         first_known=r.first_known, publication_time_quality="exact", scheduled_time=r.first_known,
                         collection_time=pd.NaT, vintage=0, raw_ref=url, parser_version="1"))
        checks.append(dict(series=name, release=d, period=period, alfred=val, calendar=r.value))
        time.sleep(0.6)
X = pd.DataFrame(rows).drop_duplicates("item_id")
X["collection_time"] = pd.to_datetime(X.collection_time, utc=True)
save(X, "us_alfred_more")
C = pd.DataFrame(checks)
C["agree"] = (C.alfred - C.calendar).abs() <= 0.1001
C.to_csv("reports/phase3_alfred_vs_calendar_check.csv", index=False)
print(C.groupby("series").agg(n=("agree", "size"), agree=("agree", "mean")).round(3).to_string())
print(C[~C.agree].head(20).to_string(index=False))
