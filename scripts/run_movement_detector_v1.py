"""Run movement detector v1 (reports/PREREG_MOVEMENT_DETECTOR_v1.md) on the 7 USD majors, 2015-2020 ONLY.
Writes research/movements/movements_v1.parquet and the §6 adequacy counts. If a scale's count falls outside its
pre-declared band, the single pre-declared fallback is applied to that scale (and recorded); nothing else is tuned."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.movements import detector as D

PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
OUT = Path("research/movements"); OUT.mkdir(parents=True, exist_ok=True)
BANDS = {"S1": (2, 40, "per pair per month"), "S2": (1, 6, "per pair per FX day"), "S3": (5, 25, "per pair per year")}


def rate(M, scale, n_months, n_days, n_years):
    n = (M.scale == scale).sum()
    return {"S1": n / n_months, "S2": n / n_days, "S3": n / n_years}[scale]


allm, log = [], []
for p in PAIRS:
    bars = load_range(p, "2015-01-01", "2020-12-31")
    bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
    prep = D.prepare(bars)
    n_days = prep[prep.valid].fxday.nunique(); n_months = 72; n_years = 6
    M = D.detect_all(bars, p)
    used = {"S1": D.LM_THRESHOLD, "S2": D.S2_MULT, "S3": D.S3_MULT}
    for sc in ("S1", "S2", "S3"):
        lo, hi, unit = BANDS[sc]
        r = rate(M, sc, n_months, n_days, n_years)
        fb = False
        if not (lo <= r <= hi):
            fb = True
            kw = dict(s1_threshold=D.LM_THRESHOLD_FALLBACK) if sc == "S1" else dict(s2_mult=D.S2_MULT_FALLBACK) if sc == "S2" else dict(s3_mult=D.S3_MULT_FALLBACK)
            M2 = D.detect_all(bars, p, **kw)
            M = pd.concat([M[M.scale != sc], M2[M2.scale == sc]], ignore_index=True)
            used[sc] = list(kw.values())[0]
            r2 = rate(M, sc, n_months, n_days, n_years)
            log.append(dict(pair=p, scale=sc, rate=round(r, 3), unit=unit, band=f"{lo}-{hi}", fallback=used[sc], rate_after=round(r2, 3), within_after=lo <= r2 <= hi))
        else:
            log.append(dict(pair=p, scale=sc, rate=round(r, 3), unit=unit, band=f"{lo}-{hi}", fallback=None, rate_after=None, within_after=True))
    M["param"] = M.scale.map(used)
    M["pip"] = 0.01 if p.endswith("JPY") else 0.0001
    allm.append(M)
    print(p, M.groupby("scale").size().to_dict(), flush=True)
A = pd.concat(allm, ignore_index=True)
A["year"] = A.start.dt.year
A.to_parquet(OUT / "movements_v1.parquet", index=False)
L = pd.DataFrame(log); L.to_csv(OUT / "adequacy_v1.csv", index=False)
print(L.to_string(index=False))
print(A.groupby(["scale", "year"]).size().unstack().to_string())
