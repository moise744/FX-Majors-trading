"""Dossier builder (RESEARCH_RULES.md v6 §13): BLIND files (information only; no dates, no price direction or size, no sign of
movement vs control) and separate REVEAL files.

Information window for a case starting at t0 and ending at t1 (same length for a movement and its controls):
  - [t0 - 30 days, t0 - 7 days): only decisions and first prints;
  - [t0 - 7 days, t1]: all items except nowcasts; for nowcasts only the latest value of each nowcast series before t0
    and before t1;
  - central-bank texts with first_known in [t0 - 7 days, t1] are listed by reference (bank, kind, offset), not quoted.
Items are included only if first_known <= t1 ("known at the time": §13.1). Items whose first_known is after t1 but
whose period falls inside [t0, t1] are "learned later" and go to the REVEAL file only (e.g. MoF interventions).
Times in BLIND files are offsets from t0 (e.g. "-2d 03:15") plus the New York weekday, never absolute dates.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"


def offset(t: pd.Timestamp, t0: pd.Timestamp) -> str:
    d = t - t0
    sign = "-" if d < pd.Timedelta(0) else "+"
    d = abs(d)
    days, rem = d.days, d.seconds
    return f"{sign}{days}d {rem // 3600:02d}:{(rem % 3600) // 60:02d}"


def window_items(items: pd.DataFrame, t0: pd.Timestamp, t1: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    fk = items.first_known
    far = items[(fk >= t0 - pd.Timedelta(days=30)) & (fk < t0 - pd.Timedelta(days=7)) & items.kind.isin(["decision", "first_print"])]
    near = items[(fk >= t0 - pd.Timedelta(days=7)) & (fk <= t1) & (items.kind != "nowcast")]
    nc = items[(items.kind == "nowcast") & (fk <= t1)]
    pre = nc[nc.first_known < t0].sort_values("first_known").groupby("source").tail(1)
    during = nc[(nc.first_known >= t0)].sort_values("first_known").groupby("source").tail(1)
    known = pd.concat([far, near, pre, during]).drop_duplicates("item_id").sort_values("first_known")
    per = pd.to_datetime(items.period, errors="coerce", utc=True, format="mixed")   # periods mix YYYY-MM and YYYY-MM-DD
    later = items[(fk > t1) & (per >= t0.normalize()) & (per <= t1)]
    return known, later


def blind_text(case_id: str, pair: str, scale: str, t0, t1, known: pd.DataFrame, texts: pd.DataFrame) -> str:
    dur = t1 - t0
    lines = [f"# {case_id} (BLIND)", "",
             f"Pair: {pair} | Scale: {scale} | Window length: {offset(t1, t0)[1:]} | Window starts on a {t0.tz_convert(NY).day_name()} at {t0.tz_convert(NY):%H:%M} New York",
             "Times are offsets from the window start. No dates, no price direction or size are shown.", "",
             "| Offset | NY weekday | Source | Kind | Value | Unit | Timing quality |", "|---|---|---|---|---|---|---|"]
    for r in known.itertuples():
        lines.append(f"| {offset(r.first_known, t0)} | {r.first_known.tz_convert(NY).day_name()[:3]} | {r.source} | {r.kind} | {r.value:g} | {r.unit} | {r.publication_time_quality} |")
    if len(texts):
        lines += ["", "Central-bank texts published in the window (read separately, blind):", ""]
        lines += [f"- {offset(r.first_known, t0)}: {r.bank} {r.kind} (`{r.path}`)" for r in texts.itertuples()]
    return "\n".join(lines) + "\n"
