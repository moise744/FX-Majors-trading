"""FXI-62 per reports/PREREG_FXI_62_HOME_HOURS_ON_HOLIDAYS.md. FX_PRICE_SOURCE=fxcm."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import holidays, numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
if os.environ.get("FX_PRICE_SOURCE") == "fxcm":
    from engine.second_source import load_fxcm as load_range
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

END = pd.Timestamp("2021-01-01", tz="UTC")
LM = {}
for p in sorted({v[0] for v in PAIR_OF.values()}):
    b = load_range(p, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); LM[p] = np.log(v.mid.where(v.valid))
LM = pd.DataFrame(LM).dropna()
HOME = {"EUR": ("Europe/Berlin", 9, 17, holidays.financial_holidays("ECB", years=range(2015, 2021))),
        "NZD": ("Pacific/Auckland", 10, 16, holidays.NZ(years=range(2015, 2021))),
        "JPY": ("Asia/Tokyo", 9, 15, holidays.Japan(years=range(2015, 2021))), "AUD": ("Australia/Sydney", 10, 16, holidays.AU(subdiv="NSW", years=range(2015, 2021))),
        "CHF": ("Europe/Zurich", 9, 17, holidays.CH(subdiv="ZH", years=range(2015, 2021))), "GBP": ("Europe/London", 8, 16, holidays.UK(years=range(2015, 2021))),
        "CAD": ("America/Toronto", 9, 16, holidays.CA(subdiv="ON", years=range(2015, 2021)))}


def lev(s, t):
    j = s.index.searchsorted(t, side="right") - 1
    return s.iloc[j] if j >= 0 and t - s.index[j] <= pd.Timedelta(minutes=5) else np.nan


res = {}
for c, (tz, h0, h1, hol) in HOME.items():
    s = ccy_index(LM, c); rows = []
    for d in pd.bdate_range("2015-01-05", "2020-12-31"):
        a = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=h0, tz=tz).tz_convert("UTC"); z = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=h1, tz=tz).tz_convert("UTC")
        x0, x1 = lev(s, a), lev(s, z)
        if np.isfinite([x0, x1]).all():
            rows.append(dict(d=d, year=d.year, hol=d.date() in hol, r=(x1 - x0) * 1e4))
    X = pd.DataFrame(rows); res[c] = X
p = {c: stats.ttest_ind(res[c][res[c].hol].r, res[c][~res[c].hol].r, equal_var=False, alternative="greater").pvalue for c in ("EUR", "NZD")}
h = dict(zip(p, multipletests(list(p.values()), method="holm")[1]))
print(f"source {os.environ.get('FX_PRICE_SOURCE','dukascopy')}")
for c, X in res.items():
    H, O = X[X.hol], X[~X.hol]
    tag = f"p {p[c]:.4f} Holm {h[c]:.4f}" if c in p else f"descriptive two-sided p {stats.ttest_ind(H.r, O.r, equal_var=False).pvalue:.3f}"
    print(f"{c}: holiday home-hours {H.r.mean():+.2f} bp (n {len(H)}) vs ordinary {O.r.mean():+.2f} (n {len(O)}) | {tag}")
