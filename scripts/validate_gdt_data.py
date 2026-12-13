"""Validation of the GDT event data before any use (owner rule 2026-11-20; RESEARCH_RULES.md 6.50). Prices are not used.
Checks: (1) % change vs index-level arithmetic; (2) consistency across every stored copy of an event; (3) known public
facts; (4) schedule (Tuesday, ~14-day spacing, plausible duration); (5) summary change = history change."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

from engine.info.rawstore import read

R = []
def rec(check, ok, detail):
    R.append(dict(check=check, status="PASS" if ok else "FAIL", detail=detail)); print(f"[{'PASS' if ok else 'FAIL'}] {check}: {detail}")

m = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
copies = []
for e in m:
    if e["name"].startswith("gdt_price_indices_") and e.get("path"):
        for x in json.loads(read(e["path"]))["PriceIndicesTwelveMonths"]["Events"]["EventDetails"]:
            copies.append(dict(file=e["name"], **x))
C = pd.DataFrame(copies)
C["n"] = C.EventNumber.astype(float)
var = C.groupby("EventGUID").agg(k=("file", "nunique"), pi=("PriceIndex", "nunique"), ch=("PriceIndexPercentageChange", "nunique"), d=("EventDate", "nunique"))
bad = var[(var.pi > 1) | (var.ch > 1) | (var.d > 1)]
rec("(2) every stored copy of an event agrees (index, change, date)", len(bad) == 0, f"{len(var)} events in {C.file.nunique()} files, median {int(var.k.median())} copies each; {len(bad)} disagree")

G = pd.read_csv(ROOT / "data/events/gdt_events.csv").sort_values("n")
G["PI"] = G.PriceIndex.astype(float); G["ch"] = G.PriceIndexPercentageChange.astype(float)
impl = (G.PI / G.PI.shift(1) - 1) * 100
diff = (impl - G.ch).abs()[1:]
cont = (G.n.diff()[1:] == 1)
ok = (diff[cont] <= 0.15)
rec("(1) % change matches index-level arithmetic (consecutive events, tolerance 0.15 pt for rounding)", ok.all(),
    f"{int(ok.sum())}/{len(ok)} within tolerance; max gap {diff[cont].max():.2f}; worst {G.loc[diff[cont].idxmax(), ['EventNumber','EventDate','PriceIndex','PriceIndexPercentageChange']].to_dict() if (~ok).any() else 'none'}")

G["day"] = pd.to_datetime(G.EventDate)
known = {"2015-08-18": 14.8, "2015-09-01": 10.9, "2021-03-02": 15.0}
for d, v in known.items():
    row = G[G.day.dt.strftime("%Y-%m-%d") == d]
    rec(f"(3) known fact {d} = +{v}%", len(row) == 1 and abs(row.ch.iloc[0] - v) < 0.05, f"stored {row.ch.tolist()}")

ev = G[G.EventLabel == "Event"]
rec("(4a) every Trading Event on a Tuesday", (ev.day.dt.dayofweek == 1).all(), f"{int((ev.day.dt.dayofweek != 1).sum())} not on Tuesday: {ev[ev.day.dt.dayofweek != 1].EventDate.tolist()[:5]}")
gap = ev.day.diff().dt.days.dropna()
rec("(4b) spacing between Trading Events 14 or 21 days (28/35 around holidays)", gap.isin([14, 21, 28, 35]).all(), f"spacings {gap.value_counts().to_dict()}")
S = pd.read_csv(ROOT / "data/events/gdt_event_summaries.csv")
dur = pd.to_timedelta(S.EventDuration.astype(str).str.strip() + ":00", errors="coerce")
rec("(4c) durations plausible (1h-4h) and present", dur.between(pd.Timedelta(hours=1), pd.Timedelta(hours=4)).all() and len(S) == len(G),
    f"{len(S)} summaries for {len(G)} events; range {dur.min()} .. {dur.max()}; median {dur.median()}")
J = G.merge(S[["EventGUID", "ChangeInPriceIndex"]], on="EventGUID")
dd = (J.ch - J.ChangeInPriceIndex.astype(float)).abs()
rec("(5) summary ChangeInPriceIndex = history PriceIndexPercentageChange", (dd < 0.05).all(), f"{int((dd >= 0.05).sum())} of {len(J)} differ")
pd.DataFrame(R).to_csv(ROOT / "reports/ledgers/DATA_VALIDATION_GDT_2026-11-20.csv", index=False)
print("\nSummary:", pd.DataFrame(R).status.value_counts().to_dict())
