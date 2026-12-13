"""Validate Dukascopy EURUSD 2006-2014 (FXI-80 gate): per year rows / sorted / duplicates / frozen share / spreads / minute jumps > 1%;
monthly mean of the mid vs FRED DEXUSEU (noon) median |dev| < 0.1%, max < 0.5%."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
R = []
M = []
for y in range(2006, 2015):
    d = pd.read_csv(ROOT / f"downloader/data/processed/eurusd_m1_{y}.csv")
    t = pd.to_datetime(d.timestamp, utc=True)
    ny = t.dt.tz_convert("America/New_York")
    wk = ~((ny.dt.dayofweek == 5) | ((ny.dt.dayofweek == 4) & (ny.dt.hour >= 17)) | ((ny.dt.dayofweek == 6) & (ny.dt.hour < 17)))
    x = d[wk.values].copy(); x["t"] = t[wk.values].values
    same = (x.close.diff() == 0) & (x.high == x.low); run = same.groupby((~same).cumsum()).transform("sum"); frozen = (run >= 30).mean()
    jmp = (np.log(x.close).diff().abs() > 0.01).sum()
    R.append(dict(year=y, rows=len(d), sorted=t.is_monotonic_increasing, dups=int(t.duplicated().sum()), frozen=round(frozen, 4),
                  spread_med=round(x.spread.median(), 4), spread_p99=round(x.spread.quantile(.99), 3), nan_spread=round(x.spread.isna().mean(), 4), jumps_gt_1p0=int(jmp)))
    mid = (x.close + x.spread / 2).values
    M.append(pd.Series(mid, index=pd.DatetimeIndex(x.t)).resample("MS").mean())
print(pd.DataFrame(R).to_string(index=False))
Mm = pd.concat(M); Mm.index = Mm.index.tz_localize(None)
f = pd.read_csv(ROOT / "data/fred_fx/DEXUSEU.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
fm = pd.to_numeric(f, errors="coerce").resample("MS").mean()
j = pd.concat([Mm, fm], axis=1, keys=["duk", "fred"]).loc["2006":"2014"].dropna()
dev = (j.duk / j.fred - 1).abs()
ok = dev.median() < 0.001 and dev.max() < 0.005
print(f"FRED DEXUSEU monthly check: {len(j)} months, median |dev| {dev.median():.3%}, max {dev.max():.3%} ({dev.idxmax():%Y-%m}) -> {'PASS' if ok else 'FAIL'}")
pd.DataFrame(R).to_csv(ROOT / "reports/ledgers/DATA_VALIDATION_EURUSD_2006_2014_2026-11-22.csv", index=False)
