"""FXI-10 per reports/PREREG_FXI_10_ECB_SPEECHES.md. Discovery 2015-2020 ONLY (asserted)."""
import io
import json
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
import os
SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":   # second-source reproduction (RESEARCH_RULES.md §18.2)
    from engine.second_source import load_fxcm as load_range
from engine.info.fedtone import score
from engine.info.rawstore import read
from engine.movements import detector as D

END = pd.Timestamp("2021-01-01", tz="UTC")
SIGN = {"GBPUSD": 1, "AUDUSD": 1, "NZDUSD": 1, "USDJPY": -1, "USDCHF": -1, "USDCAD": -1}   # log value of X in USD


def euro_index(lm: pd.DataFrame) -> pd.Series:
    """lm: columns EURUSD + the 6 other pairs (log mids). e = log EURUSD - (1/7) * sum of log USD-value of the other 7 currencies (USD = 0)."""
    others = sum(SIGN[p] * lm[p] for p in SIGN)
    return lm["EURUSD"] - others / 7.0


# boundary check: USD falls by x against everyone -> EUR rises x vs USD and 0 vs the rest -> index rises x/7
x = 0.01
base = pd.DataFrame({p: [0.0] for p in ["EURUSD", *SIGN]})
moved = pd.DataFrame({"EURUSD": [x], **{p: [SIGN[p] * x] for p in SIGN}})
assert abs((euro_index(moved) - euro_index(base)).iloc[0] - x / 7) < 1e-12
moved2 = base.copy(); moved2["EURUSD"] = x                     # only EUR/USD moves: EUR up x vs USD only
assert abs((euro_index(moved2) - euro_index(base)).iloc[0] - x) < 1e-12

# speeches
m = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
e = [z for z in m if z["name"] == "ecb_all_speeches.csv" and z.get("path")][-1]
S = pd.read_csv(io.BytesIO(read(e["path"])), sep="|")
S["date"] = pd.to_datetime(S.date, errors="coerce")
S = S[S.date.between("2014-06-01", "2020-12-31") & S.contents.notna()].copy()
sc = pd.DataFrame([score(t) for t in S.contents], index=S.index)
S = pd.concat([S, sc], axis=1).sort_values("date")
S["policy"] = S.P >= 10
pol = S[S.policy].copy()
pol["dS"] = pol.S - pol.S.shift(1).rolling(10, min_periods=10).mean()
S = S[S.date >= "2015-01-01"]; pol = pol[pol.date >= "2015-01-01"]
S["president"] = S.speakers.str.contains("Draghi|Lagarde", na=False)

cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
ecb_days = set(pd.to_datetime(cb[cb.source == "ECB decision"].period).dt.normalize())
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id")
hi = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)])
nus = pd.Series(1, index=D.fx_day(pd.DatetimeIndex(hi)).values).groupby(level=0).sum()

# euro index per minute (all 7 pairs valid), daily measures
cols = {}
for pair in ["EURUSD", *SIGN]:
    bars = load_range(pair, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars)
    cols[pair] = np.log(v.mid.where(v.valid))
    print(pair, "ready", flush=True)
LM = pd.DataFrame(cols).dropna()
eix = euro_index(LM)
fxd = D.fx_day(eix.index)
g = eix.groupby(fxd.values)
day = pd.DataFrame({"rng": g.max() - g.min(), "ret": g.last() - g.first(), "n": g.size()})
day = day[day.n >= 1000]
day["unit"] = day.rng.rolling(20, min_periods=20).median().shift(1)
day["Y"] = np.log(day.rng / day.unit)
day = day.dropna(subset=["Y"])
day["Yp"] = day.Y.shift(1)
day["N_US"] = [float(nus.get(d, 0)) for d in day.index]
print(f"euro index: {len(LM):,} minutes, {len(day)} valid FX days")

speech_day = set(pd.to_datetime(pol.date).dt.normalize())
low_only = set(pd.to_datetime(S[~S.policy].date).dt.normalize()) - speech_day
dS_day = pol.groupby(pol.date.dt.normalize()).dS.mean()
pres_day = set(pd.to_datetime(S[S.policy & S.president].date).dt.normalize())


def build(event_days, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for d in sorted(event_days):
        if d not in day.index or d in ecb_days or pd.isna(day.at[d, "Yp"]):
            continue
        cands = [d + pd.Timedelta(weeks=k) for k in range(-8, 9) if k != 0]
        rng.shuffle(cands)
        ctl = [c for c in cands if c in day.index and c not in speech_day and c not in ecb_days and pd.notna(day.at[c, "Yp"])][:6]
        if not ctl:
            continue
        C = day.loc[ctl, ["Y", "Yp", "N_US"]].mean()
        rows.append(dict(day=d, year=d.year, Y=day.at[d, "Y"], Yp=day.at[d, "Yp"], N_US=day.at[d, "N_US"], ret=day.at[d, "ret"],
                         Y_c=C.Y, Yp_c=C.Yp, N_US_c=C.N_US, dS=dS_day.get(d, np.nan), pres=d in pres_day))
    X = pd.DataFrame(rows)
    X["dY"] = X.Y - X.Y_c; X["dYp"] = X.Yp - X.Yp_c; X["dN"] = X.N_US - X.N_US_c
    return X


def const(X):
    m = sm.OLS(X.dY, sm.add_constant(X[["dYp", "dN"]])).fit(cov_type="HC1")
    return m.params["const"], stats.norm.sf(m.params["const"] / m.bse["const"]), m


X = build(speech_day, 20261126)
b, p1, m1 = const(X)
yr1 = {y: const(gg)[0] for y, gg in X.groupby("year") if len(gg) >= 8}
dd = X.dropna(subset=["dS"])
r2 = stats.spearmanr(dd.dS, dd.ret)
p2 = r2.pvalue / 2 if r2.statistic > 0 else 1 - r2.pvalue / 2
yr2 = {y: stats.spearmanr(gg.dS, gg.ret).statistic for y, gg in dd.groupby("year") if len(gg) >= 8}
h = multipletests([p1, p2], method="holm")[1]
L = build(low_only, 20261127)
f1 = const(L)[0] if len(L) >= 10 else np.nan
pos1, pos2 = sum(v > 0 for v in yr1.values()), sum(v > 0 for v in yr2.values())
print(f"\nevent days {len(X)} (President days {int(X.pres.sum())}); low-content-only days {len(L)}")
print(f"T1 euro activity on ECB policy-speech days: {b:+.3f} log (about {np.expm1(b)*100:+.1f}%), slope prev-day {m1.params['dYp']:.2f}, slope US load {m1.params['dN']:.3f} | p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/{len(yr1)} {({k: round(float(v), 3) for k, v in yr1.items()})}")
print(f"T2 tone change vs euro day return (same-day association): rho {r2.statistic:+.3f} (n {len(dd)}) | p {p2:.4f} Holm {h[1]:.4f} | years + {pos2}/{len(yr2)} {({k: round(float(v), 3) for k, v in yr2.items()})}")
print(f"F1 low-content-only days: {f1:+.3f} | triggered {bool(f1 >= b)}")
pr = X[X.pres]; ot = X[~X.pres]
print(f"reported: President days {np.expm1(const(pr)[0])*100:+.1f}% (n {len(pr)}) vs other Board members {np.expm1(const(ot)[0])*100:+.1f}% (n {len(ot)})")
print("T1:", "PASS" if h[0] < .05 and pos1 >= 4 and not f1 >= b else "FAIL", "| T2:", "PASS" if h[1] < .05 and pos2 >= 4 and not f1 >= b else "FAIL")
X.to_csv(ROOT / ("reports/phase4/FXI_10_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
