"""FXI-74 per reports/PREREG_FXI_74_RATE_DISPERSION_REGIME.md. FX_YEARS=1999-2014 (discovery) or 2015-2025 (held-out one-shot)."""
import os
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
ROOT = Path(__file__).resolve().parents[1]
Y0, Y1 = os.environ.get("FX_YEARS", "1999-2014").split("-")
def fred(s):
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    return pd.to_numeric(f, errors="coerce")
SER = {"EUR": ("DEXUSEU", 1), "JPY": ("DEXJPUS", -1), "GBP": ("DEXUSUK", 1), "CHF": ("DEXSZUS", -1), "CAD": ("DEXCAUS", -1), "AUD": ("DEXUSAL", 1), "NZD": ("DEXUSNZ", 1)}
P = pd.DataFrame({c: sg * np.log(fred(s)) for c, (s, sg) in SER.items()}).loc["1993-01-01":f"{Y1}-12-31"].dropna()
R = pd.DataFrame({c: fred(f"IRSTCI01{c}M156N") for c in ["US", "EZ", "JP", "GB", "CH", "CA", "AU", "NZ"]}).ffill()
D = R.std(axis=1).shift(2)                                       # month m uses month m-2 rates
D.index = D.index.to_period("M")
hi = D > D.rolling(60, min_periods=48).median().shift(1)
r = P.diff()
me = P.groupby(P.index.to_period("M")).tail(1); me.index = me.index.to_period("M")
vol = (r.rolling(60, min_periods=50).std() * np.sqrt(252)); vol = vol.groupby(vol.index.to_period("M")).tail(1); vol.index = vol.index.to_period("M")
dz = (P - P.rolling(120, min_periods=120).mean()) / P.rolling(120, min_periods=120).std()
zm = dz.groupby(dz.index.to_period("M")).tail(1); zm.index = zm.index.to_period("M")
mag = (0.10 / vol).clip(upper=3) / 7
fwd = me.shift(-1) - me
def book(w):
    g = (w * fwd).sum(axis=1); t = (w - w.shift(1)).abs().sum(axis=1)
    return g - t * 1.5e-4 - w.abs().sum(axis=1) * 0.01 / 12
wTS = np.sign(me - me.shift(12)) * mag
wMR = (-np.sign(zm)).where(zm.abs() >= 1, 0.0) * mag
TS, MR = book(wTS), book(wMR)
h_al = hi.reindex(TS.index).fillna(False).astype(bool)
wSW = wTS.where(h_al, axis=0).fillna(0) + wMR.where(~h_al, axis=0).fillna(0)
SW = book(wSW)
sel = (TS.index >= pd.Period(f"{Y0}-01", "M")) & (TS.index <= pd.Period(f"{Y1}-11", "M")) & D.reindex(TS.index).notna().values
TS, MR, SW, H = TS[sel], MR[sel], SW[sel], h_al[sel]
p1 = stats.ttest_ind(TS[H], TS[~H], equal_var=False, alternative="greater").pvalue
m = sm.OLS(SW.values, np.ones(len(SW))).fit(cov_type="HAC", cov_kwds={"maxlags": 12}); p2 = float(norm.sf(m.params[0] / m.bse[0]))
h = multipletests([p1, p2], method="holm")[1]
yr = SW.groupby(SW.index.year).sum()
disc = Y0 == "1999"
ok = (h[0] < .05 and h[1] < .05 and (yr > 0).sum() >= 9) if disc else (p2 < .10 and SW.mean() > max(TS.mean(), MR.mean()))
ann = lambda s: s.mean() * 1200
print(f"years {Y0}-{Y1}: months {len(SW)}, HIGH-dispersion share {H.mean():.0%}")
print(f"TS in HIGH {ann(TS[H]):+.2f}%/yr vs LOW {ann(TS[~H]):+.2f} (T1 p {p1:.4f} Holm {h[0]:.4f}) | MR in HIGH {ann(MR[H]):+.2f} vs LOW {ann(MR[~H]):+.2f}")
print(f"SWITCH {ann(SW):+.2f}%/yr (T2 p {p2:.4f} Holm {h[1]:.4f}) vs TS alone {ann(TS):+.2f}, MR alone {ann(MR):+.2f} | SWITCH years + {(yr>0).sum()}/{len(yr)} -> {'PASS' if ok else 'FAIL'}")
print("SWITCH by year %:", (yr * 100).round(1).to_dict())
