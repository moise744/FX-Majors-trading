"""FXI-58 per reports/PREREG_FXI_58_OIL_LEADS_CAD.md. FX_YEARS=1999-2014 (discovery) or 2015-2025 (held-out one-shot)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
Y0, Y1 = os.environ.get("FX_YEARS", "1999-2014").split("-")


def fred(s):
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    return pd.to_numeric(f, errors="coerce")


oil = fred("DCOILWTICO").loc["1998-06-01":f"{Y1}-12-31"]; cad = (1 / fred("DEXCAUS")).loc["1998-06-01":f"{Y1}-12-31"]
oil = oil.where(oil > 0)
D = pd.DataFrame({"oil": oil, "cad": cad}).dropna()
lo, lc = np.log(D.oil), np.log(D.cad)
d = pd.DataFrame({"x": lo.diff(), "y": lc.shift(-2) - lc.shift(-1), "c": lc.shift(-1) - lc.shift(1)}).loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna()
W = D.resample("W-FRI").last()
wx = np.log(W.oil).diff()
cs = D.cad
def after(t):
    j = cs.index.searchsorted(t, side="right")   # first CAD noon fix strictly after date t
    return cs.iloc[j] if j < len(cs) else np.nan
wk = pd.DataFrame({"x": wx})
wk["y"] = [np.log(after(t + pd.Timedelta(days=7)) / after(t)) for t in wk.index]   # next trading day after Friday -> one week later
wk = wk.loc[f"{Y0}-01-01":f"{Y1}-12-31"].dropna()
wk = wk[np.isfinite(wk.x)]


def nw(df, lags):
    m = sm.OLS(df.y.values, sm.add_constant(df.x.values)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return m.params[1], m.params[1] / m.bse[1], float(norm.sf(m.params[1] / m.bse[1]))


b1, t1, p1 = nw(d, 5); b2, t2, p2 = nw(wk, 4)
h = multipletests([p1, p2], method="holm")[1]
disc = Y0 == "1999"; need = 10 if disc else 6
print(f"years {Y0}-{Y1}; daily n {len(d)}, weekly n {len(wk)}")
pc = sm.OLS(d.c.values, sm.add_constant(d.x.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
print(f"positive control (contemporaneous): CAD % per 1% oil {pc.params[1]:+.3f} (t {pc.params[1]/pc.bse[1]:+.1f})")
for nm, df, b, t, p, hh in (("T1 daily lead", d, b1, t1, p1, h[0]), ("T2 weekly lead", wk, b2, t2, p2, h[1])):
    yr = df.groupby(df.index.year).apply(lambda g: np.polyfit(g.x, g.y, 1)[0] if len(g) > 10 else np.nan).dropna()
    ok = (hh < .05 if disc else p < .05) and (yr > 0).sum() >= need
    tr = np.sign(df.x) * df.y * 1e4 - 1.5
    print(f"{nm}: slope {b:+.4f} (t {t:+.2f}) p {p:.4f} Holm {hh:.4f} | years + {(yr>0).sum()}/{len(yr)} -> {'PASS' if ok else 'FAIL'} | trade net {tr.mean():+.2f} bp per trade (win {(tr>0).mean():.0%})")
