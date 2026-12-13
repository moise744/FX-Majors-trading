"""FXR-11 per reports/PREREG_FXR_11_NON_US_SURPRISE_SIDE.md (Forex Factory archive, validated; dates only, no prices).
FXR11_CHECK="CUR|Event|S0;..." runs the one-shot 2021-2024 check of frozen survivors."""
import os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

CHECK = os.environ.get("FXR11_CHECK")
d = pd.read_csv(ROOT / "data/forexfactory_hf/forex_factory_cache.csv"); d["day"] = pd.to_datetime(d.DateTime.str[:10])
num = lambda x: (lambda m: float(m.group(1)) * {"K": 1e3, "M": 1e6, "B": 1e9}.get(m.group(2), 1) if m else np.nan)(
    re.match(r"^\s*(-?[\d.]+)\s*([KMB%]?)", x.replace(",", "")) if isinstance(x, str) else None)
d["a"], d["f"], d["p"] = d.Actual.map(num), d.Forecast.map(num), d.Previous.map(num)
UNI = [("AUD", "Employment Change"), ("AUD", "Unemployment Rate"), ("AUD", "Retail Sales m/m"), ("CAD", "Employment Change"), ("CAD", "Unemployment Rate"),
       ("CAD", "GDP m/m"), ("CAD", "CPI m/m"), ("CAD", "Core Retail Sales m/m"), ("EUR", "German Flash Manufacturing PMI"), ("EUR", "German Flash Services PMI"),
       ("GBP", "CPI y/y"), ("GBP", "Retail Sales m/m")]
rows = []
for cur, ev in UNI:
    x = d[(d.Currency == cur) & (d.Event == ev)].dropna(subset=["a", "f"]).sort_values("day").drop_duplicates("day").copy()
    x["out"] = np.sign(x.a - x.f)
    beat = (x.out > 0).astype(float).where(x.out != 0)                              # ties do not count as a beat or a miss
    share = beat.shift(1).rolling(24, min_periods=24).mean()
    x["S0"] = np.sign(share - .5).where(share.notna()); x.loc[x.S0 == 0, "S0"] = np.nan
    x["S1"] = np.sign(x.f - x.p); x.loc[x.S1 == 0, "S1"] = np.nan
    x["cur"], x["ev"] = cur, ev; rows.append(x)
X = pd.concat(rows)
b = X[(X.cur == "CAD") & (X.ev == "Employment Change") & (X.day.dt.year == 2018)].iloc[0]
print(f"boundary CAD employment {b.day:%Y-%m-%d}: actual {b.a:.0f}, forecast {b.f:.0f}, previous {b.p:.0f}, S0 {b.S0}, S1 {b.S1}")


def cell(z, s):
    z = z[z[s].notna() & (z.out != 0)]; h = z[s] == z.out
    return len(z), (h.mean() if len(z) else np.nan), (stats.binomtest(int(h.sum()), len(z), .5, alternative="greater").pvalue if len(z) else np.nan)


if CHECK:
    K = X[X.day.dt.year.between(2021, 2024)]; res = []
    for it in CHECK.split(";"):
        cur, ev, s = it.split("|"); res.append((cur, ev, s) + cell(K[(K.cur == cur) & (K.ev == ev)], s))
    hol = multipletests([r[5] for r in res], method="holm")[1]
    for r, hp in zip(res, hol): print(f"CHECK 2021-24 {r[0]} {r[1]} {r[2]}: calls {r[3]}, same side {r[4]:.1%}, p {r[5]:.4f}, Holm {hp:.4f} -> {'PASS' if r[4] > .5 and hp < .05 else 'FAIL'}")
    sys.exit()
D = X[X.day.dt.year.between(2015, 2020)]
G = pd.DataFrame([dict(cur=c, event=e, sig=s, **dict(zip(("n", "hit", "p"), cell(D[(D.cur == c) & (D.ev == e)], s)))) for c, e in UNI for s in ("S0", "S1")]).dropna(subset=["p"])
G["bh"] = multipletests(G.p, method="fdr_bh")[1]; pd.set_option("display.width", 200)
print(G.sort_values("p").round(3).to_string(index=False))
for s in ("S0", "S1"): n, hr, p = cell(D, s); print(f"POOLED {s} 2015-20: calls {n}, same side {hr:.1%}, p {p:.4f}")
surv = G[(G.hit > .5) & (G.bh < .10) & (G.n >= 20)]
print("DISCOVERY SURVIVORS:", surv.round(3).to_string(index=False) if len(surv) else 0)
