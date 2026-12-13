"""FXI-42 per reports/PREREG_FXI_42_PRE_DATA_RELEASE_DRIFT.md. FX_YEARS=2015-2020 (discovery) or 2021-2023 (V1 one-shot);
FX_PRICE_SOURCE=fxcm."""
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
from engine.movements.ccy_index import PAIR_OF

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
LOAD0 = f"{Y0}-01-01" if Y0 == "2015" else f"{int(Y0) - 1}-12-20"
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
H, M = pd.Timedelta(hours=24), pd.Timedelta(minutes=1)
COST_BP = 2.0

lm = {}
for p in sorted({v[0] for v in PAIR_OF.values()}):
    b = load_range(p, LOAD0, f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    lm[p] = np.log(v.mid)
LM = pd.DataFrame(lm).sort_index().ffill(limit=15).dropna()
USD = -sum(s * LM[p] for p, s in PAIR_OF.values()) / 7.0
idx = LM.index


def level(s, t):
    j = idx.searchsorted(t, side="right") - 1
    if j < 0 or t - idx[j] > pd.Timedelta(minutes=15):
        return np.nan
    return s.iloc[j]


E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "event", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id"); A["fk"] = pd.to_datetime(A.first_known, utc=True)
A = A[(A.fk >= f"{Y0}-01-01") & (A.fk < END) & (A.importance == "high")]
EVT = {"NFP": sorted(set(A[A.event.str.startswith("Nonfarm Payrolls")].fk)), "CPI": sorted(set(A[A.event.str.match(r"^CPI\b")].fk))}
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet"); cb["fk"] = pd.to_datetime(cb.first_known, utc=True)
fomc = sorted(cb[(cb.source == "FOMC decision") & (cb.fk >= f"{Y0}-01-01") & (cb.fk < END)].fk)
ny_ev_days = {t.tz_convert("America/New_York").date() for k in EVT for t in EVT[k]} | {t.tz_convert("America/New_York").date() for t in fomc}

pl = []
for d in pd.date_range(f"{Y0}-01-06", f"{Y1}-12-31", freq="D"):
    if d.dayofweek not in (1, 2, 3, 4) or any(abs((d.date() - e).days) <= 1 for e in ny_ev_days):
        continue
    end = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=8, minute=29, tz="America/New_York").tz_convert("UTC")
    pl.append((end - H, end))
P = pd.Series({b: (level(USD, b) - level(USD, a)) * 1e4 for a, b in pl}).dropna()
print(f"source {SRC}, years {Y0}-{Y1}; placebo n {len(P)}, mean {P.mean():+.2f} bp")
res, pv = {}, {}
for k, ts in EVT.items():
    e = pd.Series({t - M: (level(USD, t - M) - level(USD, t - H)) * 1e4 for t in ts}).dropna()
    fl = pd.Series({t - M: any(t - H <= f <= t for f in fomc) for t in ts})
    pv[k] = stats.ttest_ind(e, P, equal_var=False, alternative="less").pvalue
    res[k] = (e, fl)
hh = dict(zip(pv, multipletests(list(pv.values()), method="holm")[1]))
V1 = Y0 != "2015"
for k, (e, fl) in res.items():
    d = e.groupby(e.index.year).mean() - P.groupby(P.index.year).mean()
    need = 2 if V1 else 4
    ok = (pv[k] if V1 else hh[k]) < .05 and (d < 0).sum() >= need and (V1 or d.iloc[-2:].sum() < 0)
    tr = -e - COST_BP
    print(f"{k}: event {e.mean():+.2f} bp (n {len(e)}, sd {e.std():.1f}, median {e.median():+.1f}, share<0 {(e<0).mean():.0%}) vs placebo {P.mean():+.2f} | p {pv[k]:.4f} Holm {hh[k]:.4f} | "
          f"diff by year {d.round(1).to_dict()} -> {'PASS' if ok else 'FAIL'}")
    print(f"      trade short USD 24h: net {tr.mean():+.2f} bp/event, win {(tr>0).mean():.0%}; FOMC inside window: {int(fl.sum())} (excluding them: event {e[~fl.reindex(e.index).fillna(False).values].mean():+.2f})")
