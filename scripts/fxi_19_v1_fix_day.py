"""FXI-19 (V1 one-shot) per reports/PREREG_FXI_19_FIX_DAY_DOLLAR.md, generated from the FXI-18 code. 2021-2023 only (asserted)."""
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
END = pd.Timestamp("2024-01-01", tz="UTC")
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
    b = load_range(pair, "2021-01-01", "2023-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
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


wk = pd.bdate_range("2021-01-01", "2023-12-31")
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
    rows.append(dict(day=day, year=day.year, S=S, SJ=SJ, u_in=USD.get(b_, np.nan) - USD.get(a, np.nan), u_post=USD.get(c, np.nan) - USD.get(b_, np.nan), j_in=J.get(b_, np.nan) - J.get(a, np.nan),
                     u_placebo=USD.get(ts(mid15, "16:00"), np.nan) - USD.get(ts(mid15, "15:00"), np.nan), eur_pips=pe / 1e-4, jpy_pips=pj / 1e-2))
X = pd.DataFrame(rows).dropna(subset=["S", "u_in"])
from scipy.stats import ttest_1samp
t1 = ttest_1samp(X.u_in, 0, alternative="less")
r2 = stats.spearmanr(X.S, X.u_post, nan_policy="omit"); p2 = r2.pvalue / 2 if r2.statistic > 0 else 1 - r2.pvalue / 2
h = multipletests([t1.pvalue, p2], method="holm")[1]
y1 = (X.groupby("year").u_in.mean() * 1e4).round(2).to_dict()
y2 = {y: round(float(stats.spearmanr(g.S, g.u_post, nan_policy="omit").statistic), 2) for y, g in X.groupby("year")}
ok1 = h[0] < .05 and sum(v < 0 for v in y1.values()) >= 2
ok2 = h[1] < .05 and sum(v > 0 for v in y2.values()) >= 2
print(f"source {SRC}; V1 fix days {len(X)}")
print(f"H1 USD index 15:00-16:00 London on fix days: {X.u_in.mean()*1e4:+.2f} bp (sd {X.u_in.std()*1e4:.1f}) p {t1.pvalue:.4f} Holm {h[0]:.4f} | by year {y1} -> {'PASS' if ok1 else 'FAIL'}")
print(f"H2 reversal rho(S, 16:00-17:00) {r2.statistic:+.3f} p {p2:.4f} Holm {h[1]:.4f} | by year {y2} -> {'PASS' if ok2 else 'FAIL'}")
buy = []
for x in X.itertuples():
    a, b_ = ts(x.day, "15:00"), ts(x.day, "16:00")
    buy.append(eur.close.get(b_, np.nan) - (eur.close.get(a, np.nan) + eur.spread.get(a, np.nan)))
X["buy_eur_pips"] = np.array(buy) / 1e-4
print(f"reported trade: buy EURUSD 15:00 -> 16:00 on fix days: mean {X.buy_eur_pips.mean():+.2f} pips, win {(X.buy_eur_pips > 0).mean():.0%}, by year {X.groupby('year').buy_eur_pips.mean().round(2).to_dict()}")
print(f"reported placebo (mid-month 15:00-16:00): USD {X.u_placebo.mean()*1e4:+.2f} bp")
X.to_csv(ROOT / ("reports/phase4/FXI_19_V1_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
