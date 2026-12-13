"""News-activity measures from GDELT 15-minute aggregates, frozen in reports/PREREG_FXI_3_NEWS_AROUND_MOVES.md.

intensity_table(): per region and 15-minute file, I = log2((n_events + 1) / (baseline + 1)), where baseline = median of
n_events at the same New York 15-minute slot over the previous 28 days (causal). Also a causal 28-day mean tone per region.
case_measures(): N1 (burst in window), N2 (burst in the 2 h before), N3 (max intensity in window), R (change in relative tone).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"
REGIONS = {"USD": ["US"], "EUR": ["EA"], "JPY": ["JP"], "GBP": ["UK"], "CHF": ["CH"], "CAD": ["CA"],
           "AUD": ["AU", "CN"], "NZD": ["NZ", "CN"]}
BASE_DAYS = 28
BURST = 1.0


def intensity_table(agg: pd.DataFrame, file_times: pd.DatetimeIndex) -> pd.DataFrame:
    """agg: rows (region, file_ts, n_events, tone_mean, first_known). file_times: every PROCESSED file time (a region absent
    from a processed file had 0 events; a file never processed is missing, not zero)."""
    out = []
    ft = pd.DatetimeIndex(file_times).sort_values()
    ny = ft.tz_convert(NY)
    day = ny.normalize().tz_localize(None)
    slot = (ny.hour * 60 + ny.minute) // 15
    for reg, g in agg.groupby("region"):
        n = g.set_index("file_ts").n_events.reindex(ft).fillna(0.0)
        tone = g.set_index("file_ts").tone_mean.reindex(ft)
        tab = pd.DataFrame({"day": day, "slot": slot, "n": n.values}).pivot_table(index="day", columns="slot", values="n", aggfunc="first")
        base = tab.rolling(BASE_DAYS, min_periods=20).median().shift(1)
        b = base.stack(future_stack=True).reindex(pd.MultiIndex.from_arrays([day, slot])).to_numpy()
        dtone = pd.Series(tone.values, index=day).groupby(level=0).mean()
        tbase = dtone.rolling(BASE_DAYS, min_periods=20).mean().shift(1).reindex(day).to_numpy()
        out.append(pd.DataFrame({"region": reg, "file_ts": ft, "first_known": ft + pd.Timedelta(minutes=15), "n": n.values,
                                 "baseline": b, "I": np.log2((n.values + 1) / (b + 1)), "tone": tone.values, "tone_base": tbase}))
    return pd.concat(out, ignore_index=True)


def case_measures(T: pd.DataFrame, pair: str, t0: pd.Timestamp, t1: pd.Timestamp) -> dict:
    base_r, quote_r = REGIONS[pair[:3]], REGIONS[pair[3:]]
    regs = base_r + quote_r
    x = T[T.region.isin(regs)]
    inn = x[(x.first_known >= t0) & (x.first_known <= t1)]
    pre = x[(x.first_known >= t0 - pd.Timedelta(hours=2)) & (x.first_known < t0)]
    def rel(df):
        b = df[df.region.isin(base_r)]; q = df[df.region.isin(quote_r)]
        return (b.tone.mean() - b.tone_base.mean()) - (q.tone.mean() - q.tone_base.mean())
    return dict(N1=int((inn.I >= BURST).any()), N2=int((pre.I >= BURST).any()), N3=float(inn.I.max()) if len(inn) else np.nan,
                R=float(rel(inn)) if len(inn) else np.nan,
                burst_regions=",".join(sorted(set(inn[inn.I >= BURST].region))))
