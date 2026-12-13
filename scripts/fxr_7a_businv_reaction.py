"""FXR-7 part A (gate) per reports/PREREG_FXR_7_BUSINV_REACTION_AND_ENTRIES.md. Prices 2015-2020 only."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True)


def surprises(src, hh, mm):
    s = M[M.source == "CAL " + src].dropna(subset=["cons"]).sort_values("t").copy(); s["sur"] = s.value - s.cons
    s["z"] = s.sur / s.sur.shift(1).rolling(24, min_periods=12).std()
    s["t"] = (s.t.dt.tz_convert("America/New_York").dt.normalize() + pd.Timedelta(hours=hh, minutes=mm)).dt.tz_convert("UTC")
    return s[(s.t.dt.year >= 2015) & (s.t.dt.year <= 2020)].dropna(subset=["z"])


BI = surprises("Business Inventories (MoM)", 10, 0)
mich = set(M[M.source == "CAL Michigan Consumer Sentiment"].t)
BI = BI[~BI.t.isin(mich)]
RS = surprises("Retail Sales (MoM)", 8, 30)
print(f"BI releases 2015-20 usable (Michigan days excluded): {len(BI)}; non-zero surprises {(BI.sur != 0).sum()}")
for inst, usd in (("USDJPY", 1), ("EURUSD", -1)):
    b = load_range(inst, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp("2021-01-02", tz="UTC")
    ts = b.index.asi8; c = b.close.values; sp = b.spread.ffill().values
    ix = lambda t: (lambda i: i if i < len(ts) and abs(ts[i] - t.value) <= 120e9 else None)(np.searchsorted(ts, t.value))
    for name, E, base in (("BI 10:00", BI, -1), ("RetailSales 08:30 (scale)", RS, -1)):
        for h in (5, 15, 30):
            rows = []
            for _, r in E.iterrows():
                i0, i1 = ix(r.t + pd.Timedelta(minutes=base)), ix(r.t + pd.Timedelta(minutes=h))
                if i0 is None or i1 is None: continue
                rows.append((r.z, r.t.year, usd * (c[i1] - c[i0]) / c[i0] * 1e4, sp[i0] / c[i0] * 1e4 + 0.70))
            X = pd.DataFrame(rows, columns=["z", "y", "m", "cost"]); X = X[X.z != 0]
            rho, p = stats.spearmanr(X.z, X.m); h1 = X[X.y <= 2017]; h2 = X[X.y >= 2018]
            dirm = (np.sign(X.z) * X.m)
            print(f"{inst} {name} -> +{h}m: n {len(X)}, Spearman {rho:+.3f} (p {p:.4f}), halves {stats.spearmanr(h1.z, h1.m)[0]:+.3f} / {stats.spearmanr(h2.z, h2.m)[0]:+.3f}, "
                  f"mean |move| {X.m.abs().mean():.2f} bp, mean move in surprise direction {dirm.mean():+.2f} bp, cost {X.cost.mean():.2f} bp")
