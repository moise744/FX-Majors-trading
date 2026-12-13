"""FXR-8 per reports/PREREG_FXR_8_RETAIL_SALES_SIDE.md (calendar + validated inputs; no prices).
Discovery 2015-2020; FXR8_CHECK=1 runs the one-shot 2021-2024 check (only after a discovery pass)."""
import os, sys, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.linear_model import LassoCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
CHECK = os.environ.get("FXR8_CHECK") == "1"

A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M = M.sort_values("t")
SER = {s[4:]: g.reset_index(drop=True) for s, g in M.groupby("source")}
g = pd.read_csv(ROOT / "data/fred_macro/GASREGW.csv"); g.columns = ["date", "v"]; g["date"] = pd.to_datetime(g.date); g["v"] = pd.to_numeric(g.v, errors="coerce")
GAS = g.dropna().assign(known=lambda d: (d.date + pd.Timedelta(days=1)).dt.tz_localize("America/New_York").dt.tz_convert("UTC"))
VDIR = ROOT / "data/fred_macro/altsales_vintages"


def last(name, cut, k=0):
    s = SER[name][SER[name].t <= cut]; return s.value.iloc[-1 - k] if len(s) > k else np.nan


def car(cut_day, ref):
    f = VDIR / f"{cut_day}.csv"
    if not f.exists(): return np.nan, False
    x = pd.read_csv(f); x.columns = ["date", "v"]; x["v"] = pd.to_numeric(x.v, errors="coerce"); x = x.dropna(); x["p"] = pd.PeriodIndex(x.date.str[:7], freq="M")
    x = x.set_index("p").v
    if ref not in x.index or ref - 1 not in x.index: return np.nan, False
    ch = (x.pct_change() * 100)
    prior = ch.loc[:ref - 1].iloc[-24:]
    return ch[ref], ch[ref] - prior.mean()


rows = []
E = SER["Retail Sales (MoM)"].dropna(subset=["cons"])
for _, r in E.iterrows():
    ny = r.t.tz_convert("America/New_York"); ref = ny.to_period("M") - 1
    cut = (ny.normalize()).tz_convert("UTC")                       # 00:00 NY on the release day = known by the day before
    cday = (ny - pd.Timedelta(days=1)).date()
    gk = GAS[GAS.known <= cut]; gm = gk.date.dt.to_period("M"); a, b = gk[gm == ref].v, gk[gm == ref - 1].v
    cs, cs_dev = car(cday, ref)
    ic = SER["Initial Jobless Claims"][SER["Initial Jobless Claims"].t <= cut].value
    rows.append(dict(t=r.t, act=r.value, cons=r.cons, prev=last("Retail Sales (MoM)", r.t - pd.Timedelta(minutes=5)),
                     car=cs, car_dev=cs_dev, gas=(a.mean() / b.mean() - 1) * 100 if len(a) and len(b) else np.nan,
                     cb=last("CB Consumer Confidence", cut) - last("CB Consumer Confidence", cut, 1),
                     mich=last("Michigan Consumer Sentiment", cut) - last("Michigan Consumer Sentiment", cut, 1),
                     claims=ic.iloc[-4:].mean() - ic.iloc[-8:-4].mean() if len(ic) >= 8 else np.nan))
X = pd.DataFrame(rows); X["anch"] = X.cons - X.prev; X["sur"] = X.act - X.cons; X["out"] = np.sign(X.sur)
F = ["car", "gas", "anch", "cb", "mich", "claims"]
b = X[X.t.dt.strftime("%Y-%m") == "2020-05"].iloc[0]
print(f"boundary 2020-05 release (April 2020 data): car % {b.car:+.1f}, gas % {b.gas:+.1f}, consensus {b.cons}, actual {b.act}")
print("input coverage:", X[F].notna().mean().round(2).to_dict())
pred = []
for i, r in X.iterrows():
    P = X[(X.t < r.t - pd.Timedelta(days=20))].dropna(subset=["sur"])
    if len(P) < 24: pred.append(np.nan); continue
    med = P[F].median(); sc = StandardScaler().fit(P[F].fillna(med))
    m = LassoCV(cv=TimeSeriesSplit(5), max_iter=50000).fit(sc.transform(P[F].fillna(med)), P.sur)
    pred.append(m.predict(sc.transform(pd.DataFrame([r[F]]).fillna(med)))[0])
X["R1"] = np.sign(pred); X["R1mag"] = np.abs(pred); X["R2"] = np.sign(X.anch); X["R3"] = np.sign(X.car_dev)
X.loc[X.R2 == 0, "R2"] = np.nan; X.loc[X.R1 == 0, "R1"] = np.nan
W = X[X.t.dt.year >= 2021] if CHECK else X[X.t.dt.year <= 2020]
lab = "CHECK 2021-24" if CHECK else "DISCOVERY 2015-20"
res = {}
for s in ("R1", "R3", "R2"):
    d = W[W[s].notna() & (W.out != 0)]; h = d[s] == d.out
    res[s] = (len(d), h.mean(), stats.binomtest(int(h.sum()), len(d), .5, alternative="greater").pvalue)
hol = multipletests([res["R1"][2], res["R3"][2]], method="holm")[1]
for s, hp in zip(("R1", "R3"), hol):
    n, hr, p = res[s]; print(f"{lab} {s}: calls {n}, same side {hr:.1%}, p {p:.4f}, Holm {hp:.4f} -> {'PASS' if hr > .5 and hp < .05 else 'FAIL'}; economic bar 65%: {'met' if hr >= .65 else 'not met'}")
n, hr, p = res["R2"]; print(f"{lab} R2 anchoring (reference): calls {n}, same side {hr:.1%}, p {p:.4f}")
d = W[W.R1.notna() & (W.out != 0)]
if len(d) >= 9:
    q = pd.qcut(d.R1mag, 3, labels=["small", "mid", "large"]); print("R1 hit by |prediction| tercile:", (d.R1 == d.out).groupby(q).mean().round(2).to_dict())
print("R1 by year:", (d.R1 == d.out).groupby(d.t.dt.year).agg(["mean", "size"]).round(2).to_dict("index"))
