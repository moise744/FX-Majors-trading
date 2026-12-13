"""FXI-72 per reports/PREREG_FXI_72_NEIGHBOUR_CROSS_REVERSION_1999_2014.md."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
ROOT = Path(__file__).resolve().parents[1]
def fred(s):
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    return np.log(pd.to_numeric(f, errors="coerce"))
P = pd.DataFrame({"EURGBP": fred("DEXUSEU") - fred("DEXUSUK"), "AUDNZD": fred("DEXUSAL") - fred("DEXUSNZ")}).dropna().loc["1998-06-01":"2014-12-31"]
res = {}
for c in P:
    x = P[c]; z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std(); f = x.shift(-20) - x
    d = pd.DataFrame({"z": z, "f": f}).loc["1999-01-01":"2014-12-31"].dropna()
    m = sm.OLS(d.f.values, sm.add_constant(d.z.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    yr = {y: np.polyfit(g.z, g.f, 1)[0] for y, g in d.groupby(d.index.year) if len(g) > 60}
    # trade: fade |z|>=1.5, exit at z crossing 0 or 40 days
    zz = z.loc["1999-01-01":"2014-12-31"]; days = zz.index; T = []; i = 0
    while i < len(days) - 1:
        z0 = zz.iloc[i]
        if np.isnan(z0) or abs(z0) < 1.5:
            i += 1; continue
        j = i + 1
        while j < len(days) - 1 and j - i < 40 and np.sign(zz.iloc[j]) == np.sign(z0):
            j += 1
        g = -np.sign(z0) * (x.loc[days[j]] - x.loc[days[i]]) * 1e4
        T.append((days[i].year, g - 3.0 - 1.0 / 100 / 365 * (days[j] - days[i]).days * 1e4)); i = j + 1
    T = pd.DataFrame(T, columns=["y", "net"])
    res[c] = dict(b=m.params[1], t=m.params[1] / m.bse[1], p=float(norm.cdf(m.params[1] / m.bse[1])), neg=sum(v < 0 for v in yr.values()), ny=len(yr), T=T)
h = dict(zip(res, multipletests([r["p"] for r in res.values()], method="holm")[1]))
for c, r in res.items():
    ok = h[c] < .05 and r["neg"] >= 10
    print(f"{c} 1999-2014: slope {r['b']*1e4:+.1f} bp per z (t {r['t']:+.2f}) p {r['p']:.4f} Holm {h[c]:.4f} | negative {r['neg']}/{r['ny']} years -> {'PASS' if ok else 'FAIL'} | fade trade n {len(r['T'])}, net {r['T'].net.mean():+.1f} bp, win {(r['T'].net>0).mean():.0%}, by year {r['T'].groupby('y').net.sum().round(0).to_dict()}")
