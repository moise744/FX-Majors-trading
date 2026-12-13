"""FXR-5 (one-shot, calendar only, no prices) per reports/PREREG_FXR_5_CPI_SIDE_2021_2024.md; signal code copied verbatim from FXR-4. Was: FXR-4 per reports/PREREG_FXR_4_CPI_DIRECTION_EARLY_ENTRY.md. Discovery 2015-2020 only (FX prices for 2021+ not loaded)."""
import sys, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.linear_model import LassoCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from engine.corpus import load_range
warnings.filterwarnings("ignore")

LO, HI = "2021-01-01", "2024-12-31"
ENTRIES = {"5m": 5}
EXITS = {"08:29": (8, 29), "09:00": (9, 0), "09:30": (9, 30)}
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M = M.sort_values("t")
SER = {s[4:]: g.reset_index(drop=True) for s, g in M.groupby("source")}
NOW = pd.read_parquet(ROOT / "data/items/us_cleveland_nowcast.parquet"); NOW["t"] = pd.to_datetime(NOW.first_known, utc=True)
NOW = NOW[NOW.source == "US CPI m/m nowcast"].sort_values("t")


def wk(path):
    d = pd.read_csv(path); d.columns = ["date", "v"]; d["date"] = pd.to_datetime(d.date); d["v"] = pd.to_numeric(d.v, errors="coerce"); d = d.dropna()
    d["known"] = (d.date + pd.Timedelta(days=1)).dt.tz_localize("America/New_York").dt.tz_convert("UTC"); return d


GAS, WTI = wk(ROOT / "data/fred_macro/GASREGW.csv"), wk(ROOT / "data/fred_fx/DCOILWTICO.csv")
latest = lambda name, cut, n=1: (lambda s: s.value.iloc[-n:].mean() if len(s) >= n else np.nan)(SER[name][SER[name].t <= cut])


def mchange(d, ref, cut):
    d = d[d.known <= cut]; m = d.date.dt.to_period("M"); a, b = d[m == ref].v, d[m == ref - 1].v
    return (a.mean() / b.mean() - 1) * 100 if len(a) and len(b) else np.nan


def nowcast(ref, cut):
    s = NOW[(NOW.period == str(ref)) & (NOW.t <= cut)]; return s.value.iloc[-1] if len(s) else np.nan


FEATS = ["prev", "mean3", "now", "PPI (MoM)", "Core PPI (MoM)", "Import Price Index (MoM)", "ISM Manufacturing Prices", "ISM Non-Manufacturing Prices",
         "Michigan 1-Year Inflation Expectations", "gas", "wti"]


def feats(rel_t, cut):
    ref = rel_t.tz_convert("America/New_York").to_period("M") - 1
    f = dict(prev=latest("CPI (MoM)", cut), mean3=latest("CPI (MoM)", cut, 3), now=nowcast(ref, cut), gas=mchange(GAS, ref, cut), wti=mchange(WTI, ref, cut))
    for k in FEATS[3:9]: f[k] = latest(k, cut)
    return f


E = SER["CPI (MoM)"].dropna(subset=["cons"]).copy()
day = E.t.dt.tz_convert("America/New_York").dt.normalize(); E["day"] = day; E["t"] = (day + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
E = E.reset_index(drop=True)
TR = pd.DataFrame([feats(r.t, r.t - pd.Timedelta(minutes=5)) for _, r in E.iterrows()]); TR["y"] = E.value; TR["t"] = E.t
ev = E[(E.t >= pd.Timestamp(LO, tz="UTC")) & (E.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))]
SIG = {en: [] for en in ENTRIES}
for k, r in ev.iterrows():
    prior = TR[TR.t < r.t - pd.Timedelta(days=20)]; model = None
    if len(prior) >= 24:
        med = prior[FEATS].median(); sc = StandardScaler().fit(prior[FEATS].fillna(med))
        model = (LassoCV(cv=TimeSeriesSplit(5), max_iter=50000).fit(sc.transform(prior[FEATS].fillna(med)), prior.y), sc, med)
    for en, m in ENTRIES.items():
        f = feats(r.t, r.t - pd.Timedelta(minutes=m)); g1 = f["now"] - r.cons
        g2 = (model[0].predict(model[1].transform(pd.DataFrame([f])[FEATS].fillna(model[2])))[0] - r.cons) if model else np.nan
        SIG[en].append(dict(t=r.t, day=r.day, cons=r.cons, act=r.value, G1=g1, G2=g2))

S5 = pd.DataFrame(SIG["5m"]); print(f"CPI releases {len(S5)}; actual = consensus on {(S5.act == S5.cons).mean():.0%}")
for g in ("G1", "G2"):
    d = S5[S5[g].abs() >= .05]; nf = len(d); d = d[d.act != d.cons]; hit = np.sign(d[g]) == np.sign(d.act - d.cons)
    p = stats.binomtest(int(hit.sum()), len(d), .5, alternative="greater").pvalue
    q = pd.qcut(d[g].abs(), 3, labels=["small", "mid", "large"])
    print(f"{g}{' (PRIMARY)' if g == 'G1' else ''}: firing {nf}, with a surprise {len(d)}, same side {hit.mean():.0%} ({int(hit.sum())}/{len(d)}), one-sided p {p:.4f} -> {'PASS' if p < .05 else 'FAIL'}; by |gap| tercile {hit.groupby(q).mean().round(2).to_dict()}")
    print("   by year:", hit.groupby(d.t.dt.year).agg(['mean','size']).round(2).to_dict('index'))
NC = pd.read_parquet(ROOT / "data/items/us_cleveland_nowcast.parquet"); NC["t"] = pd.to_datetime(NC.first_known, utc=True); NC = NC[NC.source == "US core CPI m/m nowcast"]
K = SER["Core CPI (MoM)"].dropna(subset=["cons"]).copy(); K["t"] = (K.t.dt.tz_convert("America/New_York").dt.normalize() + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
rows = []
for _, r in K[(K.t >= pd.Timestamp("2015-01-01", tz="UTC")) & (K.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))].iterrows():
    ref = r.t.tz_convert("America/New_York").to_period("M") - 1; s = NC[(NC.period == str(ref)) & (NC.t <= r.t - pd.Timedelta(minutes=5))]
    if len(s): rows.append(dict(t=r.t, g=s.sort_values("t").value.iloc[-1] - r.cons, s=np.sign(r.value - r.cons)))
X = pd.DataFrame(rows); X = X[(X.g.abs() >= .05) & (X.s != 0)]
for lab, d in (("2015-20", X[X.t.dt.year <= 2020]), ("2021-24", X[X.t.dt.year >= 2021])):
    h = np.sign(d.g) == d.s; print(f"core CPI (descriptive) {lab}: same side {h.mean():.0%} ({int(h.sum())}/{len(d)})")
