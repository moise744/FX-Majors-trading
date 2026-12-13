"""FXI-67 robustness (descriptive, no selection): GLD premium z -> silver, by period, window 40/60/120 x horizon 3/5/10 d; excluding
2020 and the 2025 squeeze months (Sep-Nov 2025); long-only vs short-only signal days; entry at 10:30 NY instead of 09:30 (delay check)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, statsmodels.api as sm
from engine.gold_corpus import load_metal
from engine.movements import detector as D

d = pd.read_excel(r"data/flows/gld/gld_archive.xlsx", "US GLD Historical Archive")
d["Date"] = pd.to_datetime(d.Date, format="%d-%b-%Y"); c = [k for k in d.columns if k.startswith("Premium")][0]
G = pd.to_numeric(d.set_index("Date")[c].astype(str).str.replace("%", ""), errors="coerce").dropna().loc["2005-06-01":"2025-12-31"]
b = load_metal("xagusd", "2005-06-01", "2025-12-31"); b = b[~b.index.duplicated()]; v = D.prepare(b); v = v[v.valid]; mid = v.mid; idx = mid.index


def px(hh, mm):
    out = {}
    for dd in G.index:
        t = pd.Timestamp(year=dd.year, month=dd.month, day=dd.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC")
        j = idx.searchsorted(t, side="right") - 1
        out[dd] = mid.iloc[j] if j >= 0 and t - idx[j] <= pd.Timedelta(minutes=15) else np.nan
    return pd.Series(out)


P9, P10 = px(9, 30), px(10, 30)


def reg(win, H, P=P9, mask=None, start="2006-01-01", end="2025-12-31"):
    z = (G - G.rolling(win, min_periods=int(win * .67)).mean().shift(1)) / G.rolling(win, min_periods=int(win * .67)).std().shift(1)
    y = np.log(P.shift(-(H + 1)) / P.shift(-1)); pr = np.log(P9.shift(-1) / P9)
    X = pd.DataFrame({"y": y, "z": z, "p": pr}).loc[start:end].dropna()
    if mask is not None:
        X = X[mask(X)]
    m = sm.OLS(X.y.values, sm.add_constant(X[["z", "p"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 2 * H})
    return m.params[1] * 1e4, m.params[1] / m.bse[1], len(X)


for per in (("2006-01-01", "2014-12-31"), ("2015-01-01", "2025-12-31")):
    print(f"period {per[0][:4]}-{per[1][:4]}:")
    for win in (40, 60, 120):
        print("   window", win, " | ".join(f"H{H}: {reg(win, H, start=per[0], end=per[1])[0]:+6.1f} (t {reg(win, H, start=per[0], end=per[1])[1]:+.2f})" for H in (3, 5, 10)))
print("all 2006-2025 registered (60, 5d): coef %+.1f t %+.2f n %d" % reg(60, 5))
print("excluding 2020 and Sep-Nov 2025: coef %+.1f t %+.2f n %d" % reg(60, 5, mask=lambda X: ~((X.index.year == 2020) | ((X.index.year == 2025) & X.index.month.isin([9, 10, 11])))))
print("only days with z > 0 (premium side): coef %+.1f t %+.2f" % reg(60, 5, mask=lambda X: X.z > 0)[:2])
print("only days with z < 0 (discount side): coef %+.1f t %+.2f" % reg(60, 5, mask=lambda X: X.z < 0)[:2])
print("entry delayed to 10:30 NY: coef %+.1f t %+.2f" % reg(60, 5, P=P10)[:2])
