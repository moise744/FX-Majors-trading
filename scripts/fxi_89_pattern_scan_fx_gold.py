"""FXI-89 per reports/PREREG_FXI_89_PATTERN_SCAN_FX_GOLD.md. Imports patterns()/sim()/run_scan() from MNQ v24.43 (no engine import there)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D
sys.path.insert(0, str(ROOT.parent / "MNQ-Futures-trading" / "scripts"))
from pattern_scan_v24_43 import run_scan  # noqa: E402

COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}
END = pd.Timestamp("2021-01-01", tz="UTC")
out = []
for inst in ("EURUSD", "USDJPY", "XAUUSD"):
    b = load_gold("2015-01-01", "2020-12-31") if inst == "XAUUSD" else load_range(inst, "2015-01-01", "2020-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid].copy()
    v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    v["mo"], v["mh"], v["ml"], v["mc"] = v.open + v.sp / 2, v.high + v.sp / 2, v.low + v.sp / 2, v.close + v.sp / 2
    ny = v.index.tz_convert("America/New_York")
    start = (ny - pd.Timedelta(hours=17)).normalize() + pd.Timedelta(hours=17)       # FX-day start (17:00 NY)
    v["pos"] = ((ny - start).total_seconds() // 60).astype(int); v["fd"] = (ny - pd.Timedelta(hours=17)).date
    rows = {k: [] for k in ("o", "h", "l", "c", "s")}; days = []
    for fd, g in v.groupby("fd"):
        if len(g) < 1200: continue
        g = g[~g.pos.duplicated()].set_index("pos").reindex(range(1440))
        g["mc"] = g.mc.ffill().bfill(); g["sp"] = g.sp.ffill().bfill()
        for k in ("mo", "mh", "ml"): g[k] = g[k].fillna(g.mc)
        rows["o"].append(g.mo.values); rows["h"].append(g.mh.values); rows["l"].append(g.ml.values); rows["c"].append(g.mc.values); rows["s"].append(g.sp.values)
        days.append(pd.Timestamp(fd))
    O, H, L, C, SP = (np.vstack(rows[k]).astype(np.float64) for k in ("o", "h", "l", "c", "s"))
    yr = np.array([d.year for d in days]); N = len(days)
    dc = C[:, -1]; ma = pd.Series(dc).rolling(20).mean().values; trend = np.r_[np.nan, np.sign(dc[:-1] - ma[:-1])]
    comm = (lambda d, e: np.full(len(d), 0.07)) if inst == "XAUUSD" else None
    cost = (lambda d, e: SP[d, e] + 0.07) if inst == "XAUUSD" else (lambda d, e, c_=COMM[inst]: SP[d, e] + c_ * O[d, e])
    print(f"\n=== {inst}: FX days {N} ({days[0]:%Y-%m-%d} -> {days[-1]:%Y-%m-%d}) ===", flush=True)
    G = run_scan(O, H, L, C, yr, trend, np.zeros(N, bool), cost, (540, 1080),
                 lambda y: y <= 2020, lambda y: np.zeros(len(y), bool), (5, 15, 60), 2026118901, inst)
    G["inst"] = inst; out.append(G)
A = pd.concat(out, ignore_index=True)
A.to_csv(ROOT / "reports/phase4/FXI_89_cells.csv", index=False)
print(f"\nALL: {len(A)} cells, positive {(A.A > 0).sum()}, p<.05 {(A.pA < .05).sum()}, BH<.10/3 {(A.bh < .10 / 3).sum()}")
print(A.sort_values("A", ascending=False).head(12)[["inst", "pat", "tf", "mtf", "m", "nA", "A", "pA", "bh"]].round(3).to_string(index=False))
print("mean R by pattern:", A.groupby("pat").A.mean().round(3).to_dict())
print("mean R by instrument:", A.groupby("inst").A.mean().round(3).to_dict())
