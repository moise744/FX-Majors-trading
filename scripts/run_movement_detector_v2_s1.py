"""Detector v2 S1 (reports/PREREG_MOVEMENT_DETECTOR_v2_S1.md) on the 7 USD majors, 2015-2020 only.
Combines with v1 S2/S3 (which passed adequacy) into research/movements/movements_v2.parquet."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from engine.corpus import load_range
from engine.movements import detector as D
PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
OUT = Path("research/movements")
V1 = pd.read_parquet(OUT / "movements_v1.parquet")
rows, log = [], []
for p in PAIRS:
    bars = load_range(p, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
    pr = D.prepare(bars); v = pr[pr.valid]
    months = 72 - 3                          # first 60 FX days are warm-up (about 3 months), not scored
    J = D.detect_jumps_v2(v); thr = D.LM_THRESHOLD
    r = len(J) / months
    if not (2 <= r <= 40):
        J2 = D.detect_jumps_v2(v, threshold=D.LM_THRESHOLD_FALLBACK); r2 = len(J2) / months
        log.append(dict(pair=p, rate=round(r, 2), fallback=D.LM_THRESHOLD_FALLBACK, rate_after=round(r2, 2), within_after=2 <= r2 <= 40))
        J, thr = J2, D.LM_THRESHOLD_FALLBACK
    else:
        log.append(dict(pair=p, rate=round(r, 2), fallback=None, rate_after=None, within_after=True))
    J["pair"] = p; J["param"] = thr; J["pip"] = 0.01 if p.endswith("JPY") else 0.0001; J["year"] = J.start.dt.year
    rows.append(J); print(p, len(J), flush=True)
L = pd.DataFrame(log); L.to_csv(OUT / "adequacy_v2_s1.csv", index=False); print(L.to_string(index=False))
S1 = pd.concat(rows, ignore_index=True); S1["version"] = "v2"
keep = V1[V1.scale.isin(["S2", "S3"])].assign(version="v1")
if L.within_after.all():
    M = pd.concat([S1, keep], ignore_index=True)
else:
    print("S1 v2 failed adequacy for", list(L[~L.within_after].pair), "-> S1 dropped from the catalogue (prereg v2 rule)")
    M = keep
M.to_parquet(OUT / "movements_v2.parquet", index=False)
print(M.groupby(["scale", "year"]).size().unstack().to_string())
