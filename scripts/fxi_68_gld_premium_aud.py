"""FXI-68 per reports/PREREG_FXI_68_GLD_PREMIUM_TO_AUD.md. FX_YEARS=2005-2014 (discovery) or 2015-2025 (held-out)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
from engine.gld_premium import premium_series, zscore
from engine.info.rawstore import last_entry, read
Y0, Y1 = os.environ.get("FX_YEARS", "2005-2014").split("-")
prem = premium_series(read(last_entry("SRC-73", "gld_historical_archive.xlsx")["path"])).loc[:f"{Y1}-12-31"]
z = zscore(prem)
a = pd.read_csv(ROOT / "data/fred_fx/DEXUSAL.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
a = np.log(pd.to_numeric(a, errors="coerce")).dropna().loc[:f"{int(Y1)+1}-01-31"]
def after(t, k):
    j = a.index.searchsorted(t, side="right") + k - 1
    return a.iloc[j] if j < len(a) else np.nan
rows = []
for d in z.loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna().index:
    x1, x6 = after(d, 1), after(d, 6); x0 = a.asof(d)
    rows.append(dict(d=d, z=z[d], y=(x6 - x1) * 1e4, p=(x1 - x0) * 1e4))
X = pd.DataFrame(rows).dropna().set_index("d")
m = sm.OLS(X.y.values, sm.add_constant(X[["z", "p"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
t = m.params[1] / m.bse[1]; p = float(norm.sf(t))
yr = {y: sm.OLS(g.y.values, sm.add_constant(g[["z", "p"]].values)).fit().params[1] for y, g in X.groupby(X.index.year)}
disc = Y0 == "2005"
ok = (p < (.05 if disc else .10)) and sum(v > 0 for v in yr.values()) >= 6
print(f"years {Y0}-{Y1}, days {len(X)}: coef {m.params[1]:+.2f} bp/z (t {t:+.2f}) p {p:.4f} | by year {{{', '.join(f'{k}: {v:+.1f}' for k, v in yr.items())}}} -> {'PASS' if ok else 'FAIL'}")
big = X[X.z.abs() > 1.5]
tr = np.sign(big.z) * big.y - 1.5 - 1.0 / 100 / 365 * 7 * 1e4
print(f"trade |z|>1.5 (overlapping, descriptive): n {len(big)}, net {tr.mean():+.2f} bp")
