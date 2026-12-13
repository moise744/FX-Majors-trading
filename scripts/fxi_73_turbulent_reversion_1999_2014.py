"""FXI-73 per reports/PREREG_FXI_73_TURBULENT_REVERSION_1999_2014.md."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
ROOT = Path(__file__).resolve().parents[1]
S = {"EURUSD": ("DEXUSEU", .7), "USDJPY": ("DEXJPUS", 1.0), "GBPUSD": ("DEXUSUK", 1.0), "USDCHF": ("DEXSZUS", 1.2), "USDCAD": ("DEXCAUS", 1.2), "AUDUSD": ("DEXUSAL", 1.2), "NZDUSD": ("DEXUSNZ", 1.5)}
T, C = {}, {}
for p, (s, c) in S.items():
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    x = np.log(pd.to_numeric(f, errors="coerce")).dropna().loc["1997-06-01":"2014-12-31"]
    r = x.diff(); rv = r.rolling(60, min_periods=60).std()
    med = rv.rolling(252, min_periods=200).median().shift(1); known = med.notna()
    turb = rv >= med
    z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std()
    mr = (-np.sign(z)).where(z.abs() >= 1, 0.0).where(known)
    nxt = x.shift(-1) - x
    gap = x.index.to_series().diff().dt.days.shift(-1).fillna(1)
    def run(pos):
        return (pos * nxt - c / 1e4 * pos.diff().abs() - pos.abs() * 0.01 / 365 * gap).loc["1999-01-01":"2014-12-31"].dropna()
    T[p] = run(mr.where(turb, 0.0).where(known)); C[p] = run(mr.where(~turb, 0.0).where(known))
for nm, D in (("TURBULENT", T), ("CALM (control)", C)):
    P = pd.concat(D, axis=1).mean(axis=1).dropna()
    m = sm.OLS(P.values, np.ones(len(P))).fit(cov_type="HAC", cov_kwds={"maxlags": 20}); pv = float(norm.sf(m.params[0] / m.bse[0]))
    yr = P.groupby(P.index.year).sum() * 100; eq = P.cumsum()
    line = f"{nm}: {P.mean()*252*100:+.2f}%/yr, Sharpe {P.mean()/P.std()*np.sqrt(252):+.2f}, max DD {(eq-eq.cummax()).min()*100:+.1f}%, p {pv:.4f}, years + {(yr>0).sum()}/{len(yr)}"
    if nm == "TURBULENT":
        line += f" -> {'PASS' if pv < .05 and (yr > 0).sum() >= 10 else 'FAIL'}"
    print(line); print("   by year %:", yr.round(1).to_dict())
