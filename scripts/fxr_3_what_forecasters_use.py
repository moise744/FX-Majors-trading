"""FXR-3 per reports/PREREG_FXR_3_WHAT_FORECASTERS_USE.md: which inputs explain the consensus (A) vs the actual (B)."""
import sys, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from sklearn.linear_model import LassoCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
import lightgbm as lgb
warnings.filterwarnings("ignore")

A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M = M.sort_values("t")
SER = {s[4:]: g.reset_index(drop=True) for s, g in M.groupby("source")}
NOW = pd.read_parquet(ROOT / "data/items/us_cleveland_nowcast.parquet"); NOW["t"] = pd.to_datetime(NOW.first_known, utc=True)


def wk(path, col_lag_days=1):
    d = pd.read_csv(path); d.columns = ["date", "v"]; d["date"] = pd.to_datetime(d.date); d["v"] = pd.to_numeric(d.v, errors="coerce")
    d = d.dropna(); d["known"] = (d.date + pd.Timedelta(days=col_lag_days)).dt.tz_localize("America/New_York").dt.tz_convert("UTC"); return d


GAS, WTI = wk(ROOT / "data/fred_macro/GASREGW.csv"), wk(ROOT / "data/fred_fx/DCOILWTICO.csv")


def latest(name, cut, n=1):
    s = SER[name]; s = s[s.t <= cut]
    return s.value.iloc[-n:].mean() if len(s) >= n else np.nan


def mchange(d, ref, cut):                       # % change of the reference-month mean vs the prior month, only known weeks/days
    d = d[d.known <= cut]; m = d.date.dt.to_period("M")
    a, b = d[m == ref].v, d[m == ref - 1].v
    return (a.mean() / b.mean() - 1) * 100 if len(a) and len(b) else np.nan


def nowcast(src, ref, cut):
    s = NOW[(NOW.source == src) & (NOW.period == str(ref)) & (NOW.t <= cut)]
    return s.sort_values("t").value.iloc[-1] if len(s) else np.nan


def build(rel):
    E = SER[rel].dropna(subset=["cons"]).copy(); rows = []
    for _, r in E.iterrows():
        cut = r.t - pd.Timedelta(minutes=5); ref = r.t.tz_convert("America/New_York").to_period("M") - 1; f = {}
        f["prev"] = latest(rel, cut); f["mean3"] = latest(rel, cut, 3)
        if rel == "Nonfarm Payrolls":
            for k in ("ADP Nonfarm Employment Change", "Continuing Jobless Claims", "ISM Manufacturing Employment", "ISM Non-Manufacturing Employment",
                      "Philly Fed Employment", "CB Consumer Confidence", "JOLTS Job Openings", "Chicago PMI", "Michigan Consumer Sentiment", "Unemployment Rate"):
                f[k] = latest(k, cut)
            f["Initial claims 4wk"] = latest("Initial Jobless Claims", cut, 4)
        else:
            f["Cleveland nowcast"] = nowcast("US CPI m/m nowcast" if rel == "CPI (MoM)" else "US core CPI m/m nowcast", ref, cut)
            for k in ("PPI (MoM)", "Core PPI (MoM)", "Import Price Index (MoM)", "ISM Manufacturing Prices", "ISM Non-Manufacturing Prices",
                      "Michigan 1-Year Inflation Expectations"):
                f[k] = latest(k, cut)
            f["gasoline %"] = mchange(GAS, ref, cut); f["WTI %"] = mchange(WTI, ref, cut)
        rows.append(dict(t=r.t, A=r.cons, B=r.value, **f))
    X = pd.DataFrame(rows); X["prev"] = X.prev  # prev = the print before this one (this release is first-known at r.t > cut)
    return X


def r2(y, p): return 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()


pd.set_option("display.width", 220)
for rel in ("Nonfarm Payrolls", "CPI (MoM)", "Core CPI (MoM)"):
    X = build(rel); feats = [c for c in X.columns if c not in ("t", "A", "B")]
    yr = X.t.dt.year; covid = (X.t >= "2020-04-01") & (X.t < "2021-01-01")
    F = X[(yr <= 2020) & ~covid]; K = X[yr >= 2021]
    s = X.iloc[len(F) // 2]
    print(f"\n######## {rel}: fit {len(F)} releases (2015-20, COVID Apr-Dec 2020 excluded: {covid.sum()}), check {len(K)} (2021-24)")
    print(f"boundary sample {s.t:%Y-%m-%d}: consensus {s.A}, actual {s.B}, inputs", {k: (round(v, 3) if np.isfinite(v) else None) for k, v in s[feats].items()})
    print("input coverage (fit/check):", {k: f"{F[k].notna().mean():.0%}/{K[k].notna().mean():.0%}" for k in feats})
    med = F[feats].median(); sc = StandardScaler().fit(F[feats].fillna(med))
    Zf, Zk = sc.transform(F[feats].fillna(med)), sc.transform(K[feats].fillna(med))
    out = {}
    for tgt in ("A", "B"):
        yf, yk = F[tgt].values, K[tgt].values
        las = LassoCV(cv=TimeSeriesSplit(5), max_iter=50000).fit(Zf, yf)
        las_k = LassoCV(cv=TimeSeriesSplit(5), max_iter=50000).fit(Zk, yk)   # refit on the check window: stability of the selection
        gb = lgb.LGBMRegressor(n_estimators=200, max_depth=3, learning_rate=0.05, min_child_samples=10, verbose=-1).fit(Zf, yf)
        pi_k = permutation_importance(gb, Zk, yk, n_repeats=30, random_state=0).importances_mean
        pi_f = permutation_importance(gb, Zf, yf, n_repeats=30, random_state=0).importances_mean
        nrm = lambda v: np.clip(v, 0, None) / max(np.clip(v, 0, None).sum(), 1e-12)
        out[tgt] = dict(coef=las.coef_, coef_k=las_k.coef_, pik=nrm(pi_k), pif=nrm(pi_f), pik_raw=pi_k,
                        r2=dict(M0_prev=r2(yk, K.prev.values), M0_mean3=r2(yk, K.mean3.values), M1=r2(yk, las.predict(Zk)), M2=r2(yk, gb.predict(Zk))))
        print(f"  target {tgt} ({'consensus' if tgt == 'A' else 'actual'}): out-of-sample R2", {k: round(v, 3) for k, v in out[tgt]['r2'].items()})
    T = pd.DataFrame({"lasso_A": out["A"]["coef"], "lasso_A_check": out["A"]["coef_k"], "imp_A_fit": out["A"]["pif"], "imp_A_check": out["A"]["pik"],
                      "lasso_B": out["B"]["coef"], "lasso_B_check": out["B"]["coef_k"], "imp_B_fit": out["B"]["pif"], "imp_B_check": out["B"]["pik"]}, index=feats)
    print(T.round(3).to_string())
    beatA = max(out["A"]["r2"]["M1"], out["A"]["r2"]["M2"]) > max(out["A"]["r2"]["M0_prev"], out["A"]["r2"]["M0_mean3"])
    used = [f for i, f in enumerate(feats) if out["A"]["coef"][i] != 0 and out["A"]["pik_raw"][i] > 0 and beatA]
    under = [f for i, f in enumerate(feats)
             if ((out["B"]["coef"][i] != 0 and out["A"]["coef"][i] == 0 and out["B"]["coef_k"][i] != 0 and out["A"]["coef_k"][i] == 0)
                 or (T.imp_B_fit.iloc[i] > 1.5 * T.imp_A_fit.iloc[i] and T.imp_B_check.iloc[i] > 1.5 * T.imp_A_check.iloc[i] and T.imp_B_check.iloc[i] > 0))]
    print(f"  models beat persistence for the consensus: {beatA}")
    print(f"  USED BY FORECASTERS: {used}")
    print(f"  UNDER-USED (step-2 candidates): {under}")
    T.to_csv(ROOT / f"reports/phase4/FXR_3_{rel.split(' (')[0].replace(' ', '_')}_{'core' if 'Core' in rel else 'h'}.csv")
