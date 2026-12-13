"""FXI-40 per reports/PREREG_FXI_40_PRE_DECISION_DRIFT.md. FX_YEARS=2015-2020; FX_PRICE_SOURCE=fxcm."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
H, M = pd.Timedelta(hours=24), pd.Timedelta(minutes=1)
COST_BP = 2.0   # basket round trip (pre-registered approximation)

lm = {}
for p in sorted({v[0] for v in PAIR_OF.values()}):
    b = load_range(p, f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    lm[p] = np.log(v.mid)
LM = pd.DataFrame(lm).sort_index().ffill(limit=15).dropna()
SER = {"USD": -sum(s * LM[p] for p, s in PAIR_OF.values()) / 8.0 * 1.0}   # USD index vs the 7 = -(1/8)*sum v_C ... see below
# exact USD index with ccy_index convention: v_USD = 0, index = 0 - mean of the other 7 v
SER["USD"] = -sum(s * LM[p] for p, s in PAIR_OF.values()) / 7.0
SER["EUR"] = ccy_index(LM, "EUR"); SER["JPY"] = ccy_index(LM, "JPY")
SER["RISK"] = (LM["AUDUSD"] + LM["NZDUSD"]) / 2 - (-LM["USDJPY"] - LM["USDCHF"]) / 2
idx = LM.index


def level(s, t):
    j = idx.searchsorted(t, side="right") - 1
    if j < 0 or t - idx[j] > pd.Timedelta(minutes=15):
        return np.nan
    return s.iloc[j]


cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
cb["fk"] = pd.to_datetime(cb.first_known, utc=True)
cb = cb[(cb.fk >= f"{Y0}-01-01") & (cb.fk < END)]
EV = {}
for bank, src in (("FOMC", "FOMC decision"), ("ECB", "ECB decision"), ("BoJ", "BoJ decision")):
    t = cb[cb.source == src].fk.sort_values()
    if bank == "BoJ":
        t = t.dt.normalize()            # 00:00 UTC of the decision day
        EV[bank] = [(x - H, x) for x in t]
    else:
        EV[bank] = [(x - H, x - M) for x in t]


LOCAL = {"FOMC": ("America/New_York", 13, 59), "ECB": ("Europe/Berlin", 13, 44), "BoJ": ("UTC", 0, 0)}


def placebo(bank):
    """same local clock end time on Tue-Fri (window starts Mon-Thu), excluding days within 2 days of a decision"""
    tz, hh, mm = LOCAL[bank]
    edays = {b.tz_convert(tz).date() for a, b in EV[bank]}
    out = []
    for d in pd.date_range(f"{Y0}-01-06", f"{Y1}-12-31", freq="D"):
        if d.dayofweek not in (1, 2, 3, 4) or any(abs((d.date() - e).days) <= 2 for e in edays):
            continue
        end = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz=tz).tz_convert("UTC")
        out.append((end - H, end))
    return out


def rets(name, wins):
    s = SER[name]
    return pd.Series({b: (level(s, b) - level(s, a)) * 1e4 for a, b in wins}).dropna()


rows, P = {}, {}
for bank, names in (("FOMC", ["USD", "RISK"]), ("ECB", ["EUR", "RISK"]), ("BoJ", ["JPY", "RISK"])):
    pl = placebo(bank)
    for nm in names:
        e, p = rets(nm, EV[bank]), rets(nm, pl)
        rows[(bank, nm)] = (e, p)
print(f"source {SRC}, years {Y0}-{Y1}")
tests = {("FOMC", "USD"): "less", ("FOMC", "RISK"): "greater"}
pv = {k: stats.ttest_ind(rows[k][0], rows[k][1], equal_var=False, alternative=a).pvalue for k, a in tests.items()}
hh = dict(zip(pv, multipletests(list(pv.values()), method="holm")[1]))
for k, (e, p) in rows.items():
    d = e.groupby(e.index.year).mean() - p.groupby(p.index.year).mean()
    line = f"{k[0]:4s} {k[1]:4s}: event {e.mean():+.2f} bp (n {len(e)}, sd {e.std():.1f}) vs placebo {p.mean():+.2f} (n {len(p)}) | diff by year {d.round(1).to_dict()}"
    if k in tests:
        sgn = -1 if tests[k] == "less" else 1
        ok = hh[k] < .05 and (sgn * d > 0).sum() >= 4 and sgn * d.iloc[-2:].sum() > 0
        line += f" | p {pv[k]:.4f} Holm {hh[k]:.4f} years right {(sgn*d>0).sum()}/6 -> {'PASS' if ok else 'FAIL'}"
        tr = sgn * e - COST_BP
        line += f"\n      trade ({'short USD basket' if k[1]=='USD' else 'long risk basket'}) over the 24h: net {tr.mean():+.2f} bp/event, win {(tr>0).mean():.0%}, by year {tr.groupby(tr.index.year).sum().round(0).to_dict()}"
    else:
        line += f" | two-sided p {stats.ttest_ind(e, p, equal_var=False).pvalue:.3f} (descriptive)"
    print(line)
