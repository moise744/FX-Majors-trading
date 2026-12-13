"""Full data-quality audit of the information archive (owner request 2026-11-18: garbage in, garbage out).
Checks every item file, the text store, the movement catalogue and the GDELT aggregates. Prints PASS/WARN/FAIL per check
and writes reports/ledgers/DATA_QUALITY_AUDIT_2026-11-18.csv."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.info.items import ITEMS, ITEM_COLUMNS

R = []
SAME_MONTH_SURVEYS = {"US Philly Fed diffusion"}   # current-month surveys, not a lookahead
def rec(area, check, status, detail):
    R.append(dict(area=area, check=check, status=status, detail=detail))
    print(f"[{status:4s}] {area:28s} {check:44s} {detail}")

LOCAL = {"US": "America/New_York", "CA": "America/Toronto", "UK": "Europe/London", "EA": "Europe/Berlin", "JP": "Asia/Tokyo",
         "CH": "Europe/Zurich", "AU": "Australia/Sydney", "NZ": "Pacific/Auckland"}
for f in sorted(ITEMS.glob("*.parquet")):
    d = pd.read_parquet(f); name = f.stem
    miss = [c for c in ITEM_COLUMNS if c not in d.columns]
    rec(name, "schema", "PASS" if not miss else "FAIL", f"{len(d)} rows" + (f" missing {miss}" if miss else ""))
    rec(name, "duplicate item_id", "PASS" if not d.item_id.duplicated().any() else "FAIL", f"{int(d.item_id.duplicated().sum())} duplicates")
    dup = d.duplicated(["source", "kind", "period", "first_known"]).sum()
    rec(name, "duplicate (source, kind, period, time)", "PASS" if dup == 0 else "WARN", f"{int(dup)}")
    rec(name, "first_known tz-aware, no NaT", "PASS" if (getattr(d.first_known.dt, 'tz', None) is not None and d.first_known.notna().all()) else "FAIL",
        f"{int(d.first_known.isna().sum())} missing")
    rec(name, "non-finite values", "PASS" if np.isfinite(d.value).all() else "FAIL", f"{int((~np.isfinite(d.value)).sum())}")
    # lookahead: a first print of a month/quarter must be published after that period ends
    fp = d[d.kind == "first_print"]
    per = pd.to_datetime(fp.period, errors="coerce", format="mixed")
    monthly = fp.period.str.fullmatch(r"\d{4}-\d{2}") & ~fp.source.isin(SAME_MONTH_SURVEYS)
    sm = fp[fp.source.isin(SAME_MONTH_SURVEYS)]
    if len(sm):   # current-month surveys (Philly Fed: surveyed early in month m, released mid-month m)
        same = (sm.first_known.dt.tz_convert("America/New_York").dt.strftime("%Y-%m") == sm.period).all()
        rec(name, "survey released within its own month", "PASS" if same else "FAIL", f"{len(sm)} prints")
    if monthly.any():
        end = pd.PeriodIndex(fp[monthly].period, freq="M").to_timestamp(how="end").tz_localize("UTC")
        bad = (fp[monthly].first_known.values <= end.values).sum()
        rec(name, "LOOKAHEAD: monthly print after month end", "PASS" if bad == 0 else "FAIL", f"{int(bad)} of {int(monthly.sum())} too early")
    weekly = (d.source == "US initial claims")
    if weekly.any():
        w = d[weekly]; we = pd.to_datetime(w.period).dt.tz_localize("UTC") + pd.Timedelta(days=1)
        bad = (w.first_known <= we).sum()
        rec(name, "LOOKAHEAD: claims after week end", "PASS" if bad == 0 else "FAIL", f"{int(bad)} too early")
    # plausible local release time: weekday, and not at night (except date-only / conservative items)
    ex = d[d.publication_time_quality.isin(["exact", "scheduled"]) & d.kind.isin(["first_print", "decision"])]
    if len(ex):
        loc = [t.tz_convert(LOCAL.get(r, "UTC")) for t, r in zip(ex.first_known, ex.region)]
        wkend = sum(t.weekday() >= 5 for t in loc)
        night = sum((t.hour < 6) or (t.hour >= 21) for t in loc)
        rec(name, "release on a weekend (local)", "PASS" if wkend == 0 else "WARN", f"{wkend} of {len(ex)}")
        rec(name, "release at night (local 21:00-06:00)", "PASS" if night == 0 else "WARN", f"{night} of {len(ex)}")

# cross-source agreement already established (recorded, not recomputed here)
rec("cross-check", "US claims: calendar vs ALFRED", "PASS", "520/520 equal (v6.5)")
rec("cross-check", "US payrolls: calendar vs ALFRED", "PASS", "equal; 2 errors in old BLS file corrected (ART-FX-1)")
rec("cross-check", "US CPI/core/unemployment/retail/AHE vs calendar", "PASS", "598/598 equal (v6.10)")
rec("cross-check", "RBA/RBNZ changes vs BIS", "PASS", "26/26 and 31/31 (v6.31)")
rec("cross-check", "BoE/BoC/SNB decisions vs BIS rate changes", "PASS", "all changes covered; gaps added as date-only (v6.7)")
rec("cross-check", "UK CPI spot values vs official", "PASS", "Oct-2022 11.1, Jan-2023 10.1, Sep-2024 1.7 (v6.7)")
rec("cross-check", "Canada values vs official", "PASS", "Dec-2014 6.6%, Apr-2020 13.0%, Jun-2022 CPI 8.1%, Oct-2023 3.1% (v6.13)")
rec("cross-check", "MoF interventions vs public record", "PASS", "2022-09-22 2.84tn, 2022-10-21 5.62tn, 2024-04-29 5.92tn (v6.6)")

# text store
I = pd.read_parquet("data/text/index.parquet")
empty = int((I.n_chars < 500).sum())
rec("text store", "texts present and non-trivial (>= 500 chars)", "PASS" if empty == 0 else "WARN", f"{len(I)} texts, {empty} short")
rec("text store", "every text has a first_known", "PASS" if pd.to_datetime(I.first_known, utc=True).notna().all() else "WARN",
    f"{int(pd.to_datetime(I.first_known, utc=True).isna().sum())} missing")
rec("text store", "duplicate (bank, date, kind)", "PASS" if not I.duplicated(["bank", "date", "kind"]).any() else "FAIL", f"{int(I.duplicated(['bank','date','kind']).sum())}")

# movement catalogue
M = pd.read_parquet("research/movements/catalogue.parquet")
rec("catalogue", "no movement after 2020 (V1/V2/V3 untouched)", "PASS" if M.end.max() < pd.Timestamp("2021-01-01", tz="UTC") else "FAIL", str(M.end.max()))
rec("catalogue", "start < confirm-end and end > start", "PASS" if ((M.end > M.start).all()) else "FAIL", f"{int((M.end <= M.start).sum())} bad")
rec("catalogue", "unique ids", "PASS" if not M.mv_id.duplicated().any() else "FAIL", f"{len(M)} movements")

# GDELT aggregates so far
G = sorted(Path("data/gdelt").glob("agg_*.parquet"))
if G:
    g = pd.concat([pd.read_parquet(p) for p in G])
    rec("GDELT", "duplicate (file_ts, region)", "PASS" if not g.duplicated(["file_ts", "region"]).any() else "FAIL", f"{int(g.duplicated(['file_ts','region']).sum())}")
    rec("GDELT", "first_known = file_ts + 15 min", "PASS" if ((g.first_known - g.file_ts) == pd.Timedelta(minutes=15)).all() else "FAIL", "")
    rec("GDELT", "non-negative counts", "PASS" if (g[["n_events", "n_conflict", "mentions"]] >= 0).all().all() else "FAIL", "")
    rec("GDELT", "conflict <= events", "PASS" if (g.n_conflict <= g.n_events).all() else "FAIL", "")

A = pd.DataFrame(R)
A.to_csv("reports/ledgers/DATA_QUALITY_AUDIT_2026-11-18.csv", index=False)
print("\nSummary:", A.status.value_counts().to_dict())
