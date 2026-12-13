"""Policy-rate change events for RBA and RBNZ from owned BIS daily policy rates (RESEARCH_RULES.md v6 phase 3).
The RBA site refuses our client (HTTP 403, including robots.txt) and the RBNZ decision history is not exposed as a list,
so decision dates with no change ("holds") stay a recorded gap. The BIS series gives the EFFECTIVE date of each change,
which can be a day after the announcement; first_known is therefore set to 23:59 local time on the effective date
(conservative: never earlier than the real announcement). Kind 'event'."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from engine.info.items import save
from engine.pit import release_first_known
r = pd.read_csv("data/macro_fundamental/bis_policy_rates_daily.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD")
out = []
for ccy, bank, region, tz, src in (("AUD", "RBA", "AU", "Australia/Sydney", "SRC-55"), ("NZD", "RBNZ", "NZ", "Pacific/Auckland", "SRC-57")):
    ch = r[ccy].diff()
    ch = ch[(ch.abs() > 1e-9) & (ch.index >= "2015-01-01") & (ch.index <= "2025-12-31")]
    fk = release_first_known(ch.index, "23:59", tz=tz)
    out.append(pd.DataFrame(dict(item_id=f"CB.{bank}.change." + ch.index.strftime("%Y-%m-%d"), src_id=src, source=f"{bank} policy-rate change",
        kind="event", region=region, currency=ccy, period=ch.index.strftime("%Y-%m-%d"), value=ch.values.round(4),
        unit="percentage points (effective date)", first_known=fk.values, publication_time_quality="date-only",
        scheduled_time=pd.NaT, collection_time=pd.NaT, vintage=0, raw_ref="BIS policy rates daily (owned file)", parser_version="1")))
X = pd.concat(out, ignore_index=True)
for c in ("first_known", "scheduled_time", "collection_time"):
    X[c] = pd.to_datetime(X[c], utc=True)
save(X, "cb_rate_changes_bis")
print(X.groupby("source").agg(n=("value", "size"), first=("period", "min"), last=("period", "max"), cuts=("value", lambda v: int((v < 0).sum()))).to_string())
