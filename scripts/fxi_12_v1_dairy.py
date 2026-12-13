"""FXI-12-V1 per reports/PREREG_FXI_12_V1_DAIRY.md (generated from the FXI-12 code). 2021-2023 only; nothing reaches 2024 (asserted)."""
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
END = pd.Timestamp("2024-01-01", tz="UTC")
M = pd.Timedelta(minutes=1)

G = pd.read_csv(ROOT / "data/events/gdt_events.csv")
S = pd.read_csv(ROOT / "data/events/gdt_event_summaries.csv")
G = G[G.EventLabel == "Event"].merge(S[["EventGUID", "EventDuration"]], on="EventGUID", how="left")
G["day"] = pd.to_datetime(G.EventDate).dt.normalize()
G = G[(G.day >= "2021-01-01") & (G.day < "2024-01-01")].dropna(subset=["EventDuration"]).copy()
dur = pd.to_timedelta(G.EventDuration.str.strip() + ":00")
G["t_r"] = (G.day + pd.Timedelta(hours=12) + dur).dt.ceil("min").dt.tz_localize("UTC")
G["t0"] = G.t_r + 5 * M
G["c"] = G.PriceIndexPercentageChange.astype(float)
print(f"events {len(G)}; durations {dur.min()} .. {dur.max()}, median {dur.median()}")

cols = {}
spread = None
for c, (pair, _) in PAIR_OF.items():
    bars = load_range(pair, "2020-11-01", "2023-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars)
    cols[pair] = np.log(v.mid.where(v.valid))
    if pair == "NZDUSD":
        nzd = v[["mid", "spread"]].where(v.valid)
LM = pd.DataFrame(cols).dropna()
full = pd.date_range(LM.index.min(), LM.index.max(), freq="1min")
NZ = ccy_index(LM, "NZD").reindex(full).ffill(limit=4)
AU = ccy_index(LM, "AUD").reindex(full).ffill(limit=4)
NZr = ccy_index(LM, "NZD").reindex(full)
nzd = nzd.reindex(full).ffill(limit=4)
print("prices ready", flush=True)


def ret(s, a, b):
    x, y = s.get(a, np.nan), s.get(b, np.nan)
    return y - x


def rng_(a, b):
    w = NZr.loc[a + M:b]
    return (w.max() - w.min()) if w.notna().sum() >= 40 else np.nan


ev_days = set(G.day)
rngen = np.random.default_rng(20261131)
rows = []
for x in G.itertuples():
    t0 = x.t0
    if t0 + 60 * M >= END:
        continue
    rN, rA = ret(NZ, t0, t0 + 60 * M), ret(AU, t0, t0 + 60 * M)
    rFull = ret(NZ, x.day.tz_localize("UTC") + pd.Timedelta(hours=12), t0 + 60 * M)
    rGap = ret(NZ, x.t_r, t0)
    Yf, Yb = rng_(t0, t0 + 60 * M), rng_(t0 - 60 * M, t0)
    cands = [t0 + pd.Timedelta(weeks=k) for k in range(-8, 9) if k != 0]
    rngen.shuffle(cands)
    cf, cb = [], []
    for c_ in cands:
        if len(cf) == 6:
            break
        if c_.normalize().tz_localize(None) in ev_days or c_ + 60 * M >= END or c_ < pd.Timestamp("2021-01-01", tz="UTC"):
            continue
        a, b = rng_(c_, c_ + 60 * M), rng_(c_ - 60 * M, c_)
        if np.isfinite(a) and np.isfinite(b) and a > 0 and b > 0:
            cf.append(np.log(a)); cb.append(np.log(b))
    # simple NZDUSD trade at t0 in the sign of c (real spread: buy at ask, sell at bid)
    m0, s0 = nzd.mid.get(t0, np.nan), nzd.spread.get(t0, np.nan)
    m1, s1 = nzd.mid.get(t0 + 60 * M, np.nan), nzd.spread.get(t0 + 60 * M, np.nan)
    side = np.sign(x.c)
    pnl = side * (m1 - m0) - (s0 + s1) / 2 if side != 0 else np.nan
    rows.append(dict(event=x.EventNumber, day=x.day, year=x.day.year, c=x.c, rN=rN, rA=rA, rFull=rFull, rGap=rGap,
                     dY=(np.log(Yf) - np.mean(cf)) if cf and Yf > 0 else np.nan, dV=(np.log(Yb) - np.mean(cb)) if cb and Yb > 0 else np.nan,
                     pnl_pip=pnl / 1e-4 if np.isfinite(pnl) else np.nan))
X = pd.DataFrame(rows)
d1 = X.dropna(subset=["c", "rN"])
r1 = stats.spearmanr(d1.c, d1.rN); p1 = r1.pvalue / 2 if r1.statistic > 0 else 1 - r1.pvalue / 2
yr1 = {y: stats.spearmanr(g.c, g.rN).statistic for y, g in d1.groupby("year") if len(g) >= 8}  
rA = stats.spearmanr(d1.c, d1.rA).statistic
d2 = X.dropna(subset=["dY", "dV"]).copy(); d2["absc"] = d2.c.abs()
m2 = sm.OLS(d2.dY, sm.add_constant(d2[["dV"]])).fit(cov_type="HC1")
p2 = stats.norm.sf(m2.params["const"] / m2.bse["const"])
yr2 = {y: sm.OLS(g.dY, sm.add_constant(g[["dV"]])).fit().params["const"] for y, g in d2.groupby("year") if len(g) >= 8}  
h = multipletests([p1, p2], method="holm")[1]
pos1, pos2 = sum(v > 0 for v in yr1.values()), sum(v > 0 for v in yr2.values())
f1 = rA >= r1.statistic
print(f"\nevents with measures: {len(X)}")
print(f"T1 GDT change vs NZD index (t0 -> t0+60): rho {r1.statistic:+.3f} (n {len(d1)}) | p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/{len(yr1)} {({k: round(float(v), 3) for k, v in yr1.items()})}")
print(f"F1 AUD index rho {rA:+.3f} | not NZD-specific: {f1}")
print(f"T2 NZD activity after results: {np.expm1(m2.params['const'])*100:+.1f}% (p {p2:.4f} Holm {h[1]:.4f}) | years + {pos2}/{len(yr2)}")
print("T1-V1:", "PASS" if h[0] < .05 and pos1 >= 2 and not f1 else "FAIL", "| T2-V1:", "PASS" if h[1] < .05 and pos2 >= 2 else "FAIL")
dd = X.dropna(subset=["c", "rFull", "rGap"])
print(f"reported: rho incl. the auction and first minutes (12:00 -> t0+60) {stats.spearmanr(dd.c, dd.rFull).statistic:+.3f}; "
      f"rho in the 5-min gap (t_r -> t0) {stats.spearmanr(dd.c, dd.rGap).statistic:+.3f}")
T = X.dropna(subset=["pnl_pip"])
for lab, sub in (("all", T), ("|c| >= 1%", T[T.c.abs() >= 1])):
    print(f"reported trade NZDUSD in sign of c, t0 -> t0+60, {lab}: n {len(sub)}, net {sub.pnl_pip.mean():+.2f} pips/trade, win {(sub.pnl_pip > 0).mean():.0%}, by year {sub.groupby('year').pnl_pip.mean().round(2).to_dict()}")
X.to_csv(ROOT / ("reports/phase4/FXI_12_V1_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
