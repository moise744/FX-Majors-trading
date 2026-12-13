"""FXI-69 per reports/PREREG_FXI_69_GLD_PREMIUM_MECHANISM.md."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import io, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
from engine.gld_premium import premium_series, zscore
from engine.info.rawstore import last_entry, read
raw = read(last_entry("SRC-73", "gld_historical_archive.xlsx")["path"])
prem = premium_series(raw); z = zscore(prem)
d = pd.read_excel(io.BytesIO(raw), "US GLD Historical Archive"); d["Date"] = pd.to_datetime(d.Date, format="%d-%b-%Y", errors="coerce")
T = pd.to_numeric(d.set_index("Date")["Tonnes of Gold"], errors="coerce").dropna().sort_index()
X = pd.DataFrame({"z": z, "T": T}).dropna().loc["2004-11-01":"2025-12-31"]
X["y"] = (X["T"].shift(-6) / X["T"].shift(-1) - 1) * 100
X["c"] = (X["T"].shift(-1) / X["T"] - 1) * 100
X = X.loc["2005-01-01":"2025-12-31"].dropna()
m = sm.OLS(X.y.values, sm.add_constant(X[["z", "c"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
t = m.params[1] / m.bse[1]; p = float(norm.sf(t))
yr = {y: sm.OLS(g.y.values, sm.add_constant(g[["z", "c"]].values)).fit().params[1] for y, g in X.groupby(X.index.year)}
pos = sum(v > 0 for v in yr.values())
print(f"2005-2025 days {len(X)}: tonnes change d+1->d+6 per z {m.params[1]*100:+.2f} bp of holdings (t {t:+.2f}) p {p:.5f} | positive {pos}/{len(yr)} years -> {'MECHANISM SUPPORTED' if p < .01 and pos >= 14 else 'NOT SUPPORTED'}")
hi, lo = X[X.z > 1.5], X[X.z < -1.5]
print(f"descriptive: after z>1.5 holdings change {hi.y.mean():+.3f}% (n {len(hi)}), after z<-1.5 {lo.y.mean():+.3f}% (n {len(lo)}), other days {X[X.z.abs()<=1.5].y.mean():+.3f}%")
