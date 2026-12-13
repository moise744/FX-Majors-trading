"""FXR-13 gate per reports/PREREG_FXR_13_CLAIMS_REACTION_GATE.md (prices 2015-2020)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range
from engine.gold_corpus import load_gold

A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True)
E = M[M.source == "CAL Initial Jobless Claims"].dropna(subset=["cons"]).sort_values("t").copy()
E["sur"] = E.cons - E.value; E["z"] = E.sur / E.sur.shift(1).rolling(24, min_periods=12).std()
others = set(M[(M.source != "CAL Initial Jobless Claims") & (M.source != "CAL Continuing Jobless Claims")].t)
E["alone"] = ~E.t.isin(others)
E = E[(E.t.dt.year >= 2015) & (E.t.dt.year <= 2020)].dropna(subset=["z"])
ny = E.t.dt.tz_convert("America/New_York"); print("NY times:", ny.dt.strftime("%H:%M").value_counts().head(3).to_dict())
E["t"] = (ny.dt.normalize() + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
print(f"claims releases 2015-20 with z: {len(E) + 0}, alone at 08:30: {E.alone.sum()}")
E = E[E.alone & (E.sur != 0)]
res = []
for inst, sgn in (("USDJPY", 1), ("EURUSD", -1), ("XAUUSD", -1)):
    b = load_gold("2015-01-01", "2020-12-31") if inst == "XAUUSD" else load_range(inst, "2015-01-01", "2020-12-31")
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp("2021-01-02", tz="UTC")
    ts, c, sp = b.index.asi8, b.close.values, b.spread.ffill().values
    ix = lambda t: (lambda i: i if i < len(ts) and abs(ts[i] - t.value) <= 120e9 else None)(np.searchsorted(ts, t.value))
    for h in (5, 15, 60):
        rows = []
        for _, r in E.iterrows():
            i0, i1 = ix(r.t - pd.Timedelta(minutes=1)), ix(r.t + pd.Timedelta(minutes=h))
            if i0 is None or i1 is None: continue
            rows.append((r.z, r.t.year, sgn * (c[i1] - c[i0]) / c[i0] * 1e4, sp[i0] / c[i0] * 1e4 + (0.07 / c[i0] * 1e4 if inst == "XAUUSD" else 0.70)))
        X = pd.DataFrame(rows, columns=["z", "y", "m", "cost"]); rho, p = stats.spearmanr(X.z, X.m); p1 = p / 2 if rho > 0 else 1 - p / 2
        a, bb = X[X.y <= 2017], X[X.y >= 2018]; big = X[X.z.abs() >= 1]; dm = (np.sign(X.z) * X.m).mean()
        print(f"{inst} +{h}m: n {len(X)}, Spearman {rho:+.3f} (one-sided p {p1:.4f}), halves {stats.spearmanr(a.z, a.m)[0]:+.3f}/{stats.spearmanr(bb.z, bb.m)[0]:+.3f}, "
              f"move in surprise direction {dm:+.2f} bp (|z|>=1: {(np.sign(big.z) * big.m).mean():+.2f}, n {len(big)}), cost {X.cost.mean():.2f} bp")
        if h == 15: res.append((inst, p1, np.sign(stats.spearmanr(a.z, a.m)[0]) == np.sign(stats.spearmanr(bb.z, bb.m)[0]) == np.sign(rho), dm >= 2 * X.cost.mean()))
ok = all(r[1] < .05 for r in res) and all(r[2] for r in res) and any(r[3] for r in res)
print("GATE:", "PASS" if ok else "FAIL", res)
