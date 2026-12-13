"""FXI-21 per reports/PREREG_FXI_21_HOME_HOURS.md. Discovery 2015-2020 by default (FX_YEARS=2021-2023 for V1, written separately).
FX_PRICE_SOURCE=fxcm for the reproduction."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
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
HOME = {"JPY": ("Asia/Tokyo", "09:00", "15:00"), "AUD": ("Australia/Sydney", "10:00", "16:00"), "NZD": ("Pacific/Auckland", "10:00", "16:00"),
        "EUR": ("Europe/Berlin", "09:00", "17:00"), "CHF": ("Europe/Zurich", "09:00", "17:00"), "GBP": ("Europe/London", "08:00", "16:00"),
        "CAD": ("America/Toronto", "09:00", "16:00"), "USD": ("America/New_York", "09:00", "16:00")}

cols, quotes = {}, {}
for c, (pair, s) in PAIR_OF.items():
    b = load_range(pair, f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    cols[pair] = np.log(v.mid.where(v.valid))
    quotes[c] = v[["close", "spread"]].where(v.valid)
LM = pd.DataFrame(cols).dropna()
full = pd.date_range(LM.index.min(), LM.index.max(), freq="1min")
IDX = {c: ccy_index(LM, c).reindex(full).ffill(limit=4) for c in PAIR_OF}
IDX["USD"] = pd.concat([(-1 if p in ("EURUSD", "GBPUSD", "AUDUSD", "NZDUSD") else 1) * LM[p] for p in LM.columns], axis=1).mean(axis=1).reindex(full).ffill(limit=4)
Q = {c: q.reindex(full).ffill(limit=4) for c, q in quotes.items()}
print("prices ready", flush=True)


def at(s, ts):
    return s.get(ts, np.nan)


res = []
for c, (tz, o_, c_) in HOME.items():
    days = pd.bdate_range(f"{Y0}-01-01", f"{Y1}-12-31")
    rows = []
    for i, d in enumerate(days):
        to = pd.Timestamp(f"{d:%Y-%m-%d} {o_}").tz_localize(tz).tz_convert("UTC")
        tc = pd.Timestamp(f"{d:%Y-%m-%d} {c_}").tz_localize(tz).tz_convert("UTC")
        if tc >= END:
            continue
        h = at(IDX[c], tc) - at(IDX[c], to)
        nxt = days[i + 1] if i + 1 < len(days) else None
        o = np.nan
        if nxt is not None:
            tn = pd.Timestamp(f"{nxt:%Y-%m-%d} {o_}").tz_localize(tz).tz_convert("UTC")
            o = at(IDX[c], tn) - at(IDX[c], tc)
        bp = np.nan
        if c != "USD":
            pair, sgn = PAIR_OF[c]
            q = Q[c]; b0, s0, b1, s1 = at(q.close, to), at(q.spread, to), at(q.close, tc), at(q.spread, tc)
            # sell currency C vs USD at home open, buy back at close: for XXXUSD sell pair (bid) then buy (ask); for USDXXX buy pair (ask) then sell (bid)
            if sgn > 0:
                bp = (b0 - (b1 + s1)) / b0 * 1e4
            else:
                bp = (b1 - (b0 + s0)) / (b0 + s0) * 1e4
        rows.append(dict(d=d, year=d.year, h=h * 1e4, o=o * 1e4, trade_bp=bp))
    X = pd.DataFrame(rows).dropna(subset=["h"])
    t = stats.ttest_1samp(X.h, 0, alternative="less")
    m = sm.OLS(X.h.values, np.ones(len(X))).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    yr = X.groupby("year").h.mean()
    res.append(dict(ccy=c, n=len(X), h=X.h.mean(), sd=X.h.std(), p=t.pvalue, p_hac=stats.norm.cdf(m.params[0] / m.bse[0]), yrs_neg=int((yr < 0).sum()),
                    gate=float(yr.iloc[-2:].sum()), by_year=yr.round(2).to_dict(), o=X.o.mean(), trade=X.trade_bp.mean(), trade_win=(X.trade_bp > 0).mean()))
R = pd.DataFrame(res)
R["holm"] = multipletests(R.p, method="holm")[1]
R["pass"] = (R.holm < .05) & (R.yrs_neg >= 4) & (R.gate <= 0)
pd.set_option("display.width", 220)
print(f"source {SRC}, years {Y0}-{Y1}")
print(R[["ccy", "n", "h", "sd", "p", "p_hac", "holm", "yrs_neg", "gate", "pass", "o", "trade", "trade_win"]].round(3).to_string(index=False))
for r in R.itertuples():
    print(f"   {r.ccy} home-hours by year (bp): {r.by_year}")
print(f"FAMILY: {int(R['pass'].sum())}/8 currencies pass -> {'SUPPORTED' if R['pass'].sum() >= 5 else 'NOT SUPPORTED'}")
R.drop(columns=["by_year"]).to_csv(ROOT / f"reports/phase4/FXI_21_{SRC}_{Y0}_{Y1}.csv", index=False)
