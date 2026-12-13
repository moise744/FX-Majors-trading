"""FXI-18 per reports/PREREG_FXI_18_MONTH_END_FIX.md. Discovery 2015-2020 ONLY (asserted). FX_PRICE_SOURCE=fxcm for the reproduction."""
import io
import json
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
from engine.info.rawstore import read
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
END = pd.Timestamp("2021-01-01", tz="UTC")
LDN = "Europe/London"
m = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]


def fred(sid):
    e = [z for z in m if z["name"] == f"fred_{sid}.csv" and z.get("path")][-1]
    d = pd.read_csv(io.BytesIO(read(e["path"]))); d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d.date); d["v"] = pd.to_numeric(d.v, errors="coerce")
    return d.dropna().set_index("date").v


NDX, NKY = fred("NASDAQ100"), fred("NIKKEI225")
legs, valid_days = [], None
for pair, s in [("EURUSD", -1), ("GBPUSD", -1), ("AUDUSD", -1), ("NZDUSD", -1), ("USDJPY", 1), ("USDCHF", 1), ("USDCAD", 1)]:
    b = load_range(pair, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    lm = np.log(v.mid.where(v.valid))
    legs.append((s * lm).rename(pair))
    if pair == "EURUSD":
        eur = v[["close", "spread"]].where(v.valid)
        cnt = v.valid.groupby(v.fxday).sum(); valid_days = set(cnt[cnt >= 1000].index)
    if pair == "USDJPY":
        jpy = v[["close", "spread"]].where(v.valid); jlm = lm
L = pd.concat(legs, axis=1).dropna()
full = pd.date_range(L.index.min(), L.index.max(), freq="1min")
USD = L.mean(axis=1).reindex(full).ffill(limit=4)
J = jlm.reindex(full).ffill(limit=4)
eur = eur.reindex(full).ffill(limit=4); jpy = jpy.reindex(full).ffill(limit=4)


def ts(day, hm):
    return pd.Timestamp(f"{day:%Y-%m-%d} {hm}").tz_localize(LDN).tz_convert("UTC")


def mtd(series, day):
    prev_me = series[series.index < day.replace(day=1)]
    cur = series[series.index < day]
    return np.log(cur.iloc[-1] / prev_me.iloc[-1]) if len(prev_me) and len(cur) else np.nan


wk = pd.bdate_range("2015-01-01", "2020-12-31")
fixdays = [g[g.isin(valid_days)].max() for _, g in pd.Series(wk, index=wk).groupby(wk.to_period("M"))]
rows = []
for day in fixdays:
    if pd.isna(day):
        continue
    S = mtd(NDX, day); SJ = S - mtd(NKY, day)
    a, b_, c = ts(day, "15:00"), ts(day, "16:00"), ts(day, "17:00")
    side = -np.sign(S)       # +1 = buy USD; S > 0 -> sell USD
    # EURUSD trade: selling USD = buying EURUSD at the ask
    if side < 0:
        pe = eur.close.get(b_, np.nan) - (eur.close.get(a, np.nan) + eur.spread.get(a, np.nan))
    else:
        pe = eur.close.get(a, np.nan) - (eur.close.get(b_, np.nan) + eur.spread.get(b_, np.nan))
    sj = -np.sign(SJ)        # +1 = buy USDJPY
    if sj > 0:
        pj = jpy.close.get(b_, np.nan) - (jpy.close.get(a, np.nan) + jpy.spread.get(a, np.nan))
    else:
        pj = jpy.close.get(a, np.nan) - (jpy.close.get(b_, np.nan) + jpy.spread.get(b_, np.nan))
    mid15 = pd.Timestamp(day.year, day.month, 15)
    mid15 = mid15 if mid15.dayofweek < 5 else mid15 + pd.offsets.BDay(1)
    rows.append(dict(day=day, year=day.year, S=S, SJ=SJ, u_in=USD.get(b_) - USD.get(a), u_post=USD.get(c) - USD.get(b_), j_in=J.get(b_) - J.get(a),
                     u_placebo=USD.get(ts(mid15, "16:00")) - USD.get(ts(mid15, "15:00")), eur_pips=pe / 1e-4, jpy_pips=pj / 1e-2))
X = pd.DataFrame(rows).dropna(subset=["S", "u_in"])
r1 = stats.spearmanr(X.S, X.u_in); p1 = r1.pvalue / 2 if r1.statistic < 0 else 1 - r1.pvalue / 2
d2 = X.dropna(subset=["SJ", "j_in"])
r2 = stats.spearmanr(d2.SJ, d2.j_in); p2 = r2.pvalue / 2 if r2.statistic < 0 else 1 - r2.pvalue / 2
h = multipletests([p1, p2], method="holm")[1]
y1 = {y: stats.spearmanr(g.S, g.u_in).statistic for y, g in X.groupby("year")}
y2 = {y: stats.spearmanr(g.SJ, g.j_in).statistic for y, g in d2.groupby("year")}
for name, r, p, hh, yy in (("T1 US equity MTD vs USD index into the fix", r1, p1, h[0], y1), ("T2 US-minus-Nikkei MTD vs USDJPY into the fix", r2, p2, h[1], y2)):
    neg = sum(v < 0 for v in yy.values()); gate = yy.get(2019, 0) + yy.get(2020, 0)
    verdict = "PASS" if (hh < .05 and neg >= 4 and gate <= 0) else ("DECAY-FLAGGED" if hh < .05 and neg >= 4 else "FAIL")
    print(f"{name}: rho {r.statistic:+.3f} (n {len(X)}) p {p:.4f} Holm {hh:.4f} | predicted sign {neg}/6 years {({k: round(float(v), 2) for k, v in yy.items()})} | 2019+20 {gate:+.2f} -> {verdict}")
print(f"source {SRC}; reported: after-fix 16:00-17:00 rho(S, u_post) {stats.spearmanr(X.S, X.u_post, nan_policy='omit').statistic:+.3f}; "
      f"mid-month placebo rho(S, 15:00-16:00 on the 15th) {stats.spearmanr(X.S, X.u_placebo, nan_policy='omit').statistic:+.3f}")
print(f"trade EURUSD (sell USD after strong US equity months), 15:00-16:00 London: mean {X.eur_pips.mean():+.2f} pips, win {(X.eur_pips > 0).mean():.0%}, by year {X.groupby('year').eur_pips.mean().round(2).to_dict()}")
print(f"trade USDJPY (signal US-minus-Nikkei): mean {d2.jpy_pips.mean():+.2f} pips, win {(d2.jpy_pips > 0).mean():.0%}")
X.to_csv(ROOT / ("reports/phase4/FXI_18_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
