"""FXI-26 per reports/PREREG_FXI_26_DAY_OF_WEEK_SCAN.md. FX_MODE=discovery (2015-2020) or v1 (2021-2023, selected cells only)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D
MODE = os.environ.get("FX_MODE", "discovery"); Y0, Y1 = ("2015", "2020") if MODE == "discovery" else ("2021", "2023")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
INST = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD", "XAUUSD"]
def daily(inst):
    b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31") if inst == "XAUUSD" else load_range(inst, f"{Y0}-01-01", f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    L = v.groupby("fxday").tail(1).set_index("fxday")
    df = pd.DataFrame({"r": np.log(L.mid).diff() * 1e4, "long": (L.close - (L.close + L.spread).shift(1)) / (L.close + L.spread).shift(1) * 1e4,
                       "short": (L.close.shift(1) - (L.close + L.spread)) / L.close.shift(1) * 1e4, "cost": (L.spread / L.mid * 1e4)})
    df.index = pd.to_datetime(df.index); df["dow"] = df.index.dayofweek; df["year"] = df.index.year
    gaps = df.index.to_series().diff().dt.days
    return df[(df.dow < 5) & (gaps <= 3)].dropna()
rows = []
for inst in INST:
    X = daily(inst)
    for d, g in X.groupby("dow"):
        yr = g.groupby("year").r.mean()
        rows.append(dict(inst=inst, dow=["Mon", "Tue", "Wed", "Thu", "Fri"][d], n=len(g), mean=g.r.mean(), p=stats.ttest_1samp(g.r, 0).pvalue,
                         yp=int((yr > 0).sum()), yn=int((yr < 0).sum()), last2=float(yr.iloc[-2:].sum()), cost=float(g.cost.median()),
                         long_net=g.long.mean(), short_net=g.short.mean(), by_year=yr.round(1).to_dict()))
R = pd.DataFrame(rows)
if MODE == "discovery":
    R["bh"] = multipletests(R.p, method="fdr_bh")[1]
    R["sel"] = (R.bh < .05) & (((R["mean"] > 0) & (R.yp >= 5) & (R.last2 > 0)) | ((R["mean"] < 0) & (R.yn >= 5) & (R.last2 < 0))) & (R["mean"].abs() > R.cost)
    R.drop(columns=["by_year"]).to_csv(ROOT / "reports/phase4/FXI_26_discovery_map.csv", index=False)
    R[R.sel][["inst", "dow", "mean"]].to_csv(ROOT / "reports/phase4/FXI_26_selected.csv", index=False)
    print(f"cells {len(R)}; BH q<.05: {int((R.bh < .05).sum())}; selected: {int(R.sel.sum())}")
    print(R.reindex(R.p.sort_values().index).head(10)[["inst", "dow", "n", "mean", "p", "bh", "yp", "yn", "last2", "cost", "long_net", "short_net", "sel"]].round(3).to_string(index=False))
    for r in R[R.sel].itertuples(): print("   SELECTED", r.inst, r.dow, round(r.mean, 2), r.by_year)
else:
    S = pd.read_csv(ROOT / "reports/phase4/FXI_26_selected.csv")
    if S.empty: sys.exit("No cells selected in discovery; V1 not touched.")
    J = S.merge(R, on=["inst", "dow"], suffixes=("_disc", ""))
    J["p1"] = [stats.norm.sf(0)] * len(J)
    print(J[["inst", "dow", "mean_disc", "mean", "long_net", "short_net", "yp", "yn"]].round(3).to_string(index=False))
