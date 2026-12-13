"""FXR-15 per reports/PREREG_FXR_15_CB_SURPRISE_DRIFT.md. FXR15_CHECK=1 runs the one-shot 2017-2025 check."""
import os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats

CHECK = os.environ.get("FXR15_CHECK") == "1"
LO, HI = ("2017-01-01", "2025-12-31") if CHECK else ("2007-01-01", "2016-12-31")
F = ROOT / "data/fred_fx"
SER = {"CAD": ("DEXCAUS", True, "CA"), "JPY": ("DEXJPUS", True, "JP"), "CHF": ("DEXSZUS", True, "CH"), "AUD": ("DEXUSAL", False, "AU"),
       "NZD": ("DEXUSNZ", False, "NZ"), "GBP": ("DEXUSUK", False, "GB"), "EUR": ("DEXUSEU", False, "EZ")}
rd = lambda f: pd.to_numeric(pd.read_csv(F / f"{f}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce")
P = pd.DataFrame({c: (1 / rd(s)) if inv else rd(s) for c, (s, inv, _) in SER.items()}).loc["2005-01-01":HI].ffill(limit=3)
R = pd.DataFrame({c: rd(f"IRSTCI01{cc}M156N") for c, (_, _, cc) in SER.items()}); R["US"] = rd("IRSTCI01USM156N"); R = R.ffill()
d = pd.read_csv(ROOT / "data/forexfactory_hf/forex_factory_cache.csv"); d["day"] = pd.to_datetime(d.DateTime.str[:10])
num = lambda x: (lambda m: float(m.group(1)) if m else np.nan)(re.match(r"^\s*(-?[\d.]+)", x) if isinstance(x, str) else None)
d["a"], d["f"] = d.Actual.map(num), d.Forecast.map(num)
EV = {("AUD", "Cash Rate"), ("CAD", "Overnight Rate"), ("CHF", "SNB Policy Rate"), ("CHF", "Libor Rate"), ("EUR", "Main Refinancing Rate"), ("GBP", "Official Bank Rate"),
      ("JPY", "BOJ Policy Rate"), ("JPY", "Overnight Call Rate"), ("NZD", "Official Cash Rate"), ("USD", "Federal Funds Rate")}
S = d[[(c, e) in EV for c, e in zip(d.Currency, d.Event)]].dropna(subset=["a", "f"]); S = S[(S.a != S.f) & (S.day >= LO) & (S.day <= HI)].copy()
S["dir"] = np.sign(S.a - S.f); S["size"] = (S.a - S.f).abs(); S["inst"] = np.where(S.Currency == "USD", "EUR", S.Currency); S["side"] = np.where(S.Currency == "USD", -S.dir, S.dir)
print(f"surprises {LO[:4]}-{HI[:4]}: {len(S)}", S.Currency.value_counts().to_dict())


def run(H, k=3, rnd=None):
    out = []
    for n, r in enumerate(S.itertuples()):
        px = P[r.inst].dropna(); idx = px.index; i = idx.searchsorted(r.day + pd.Timedelta(days=1))
        if i >= len(idx) - 1: continue
        n20 = px.diff().abs().rolling(20, min_periods=20).mean().iloc[i]; e = px.iloc[i]; dist = k * n20
        side = r.side if rnd is None else rnd[n]; jend = min(i + H, len(idx) - 1); j = jend
        for jj in range(i + 1, jend + 1):
            if side * (px.iloc[jj] - e) <= -dist: j = jj; break
        key = (idx[i].to_period("M") - 1).to_timestamp(); rr = R.loc[:key].iloc[-1]; days = (idx[j] - idx[i]).days
        ret = side * np.log(px.iloc[j] / e) + side * (rr[r.inst] - rr["US"]) / 100 * days / 365 - 3e-4
        d0 = px.iloc[i - 1] if i >= 2 else np.nan; dm1 = px.iloc[max(i - 2, 0)]
        out.append(dict(t=r.day, cur=r.Currency, dir=r.dir, size=r.size, R=ret / (dist / e), react=side * np.log(d0 / dm1) * 1e4))
    return pd.DataFrame(out)


T = {H: run(H) for H in (5, 10, 20)}; X = T[10]; lab = "CHECK 2017-25" if CHECK else "DISCOVERY 2007-16"
print(f"decision-day move in the surprise direction (noon before -> noon of the decision day, bp; for late-day decisions this misses the reaction): "
      f"mean {X.react.mean():+.1f}, same sign {(X.react > 0).mean():.0%}")
p = stats.ttest_1samp(X.R, 0, alternative="greater").pvalue
rng = np.random.default_rng(2026112915); ctl = [run(10, rnd=rng.choice([-1, 1], len(S))).R.mean() for _ in range(300)]
print(f"{lab} H10: trades {len(X)}, mean R {X.R.mean():+.3f} (p {p:.4f}), win {(X.R > 0).mean():.0%}, avg win {X.R[X.R>0].mean():+.2f} / loss {X.R[X.R<0].mean():+.2f}, $ total at $15 {X.R.sum()*15:+.0f}")
print(f"   H5 {T[5].R.mean():+.3f}, H20 {T[20].R.mean():+.3f}; hawkish {X[X.dir > 0].R.mean():+.3f} (n {(X.dir > 0).sum()}), dovish {X[X.dir < 0].R.mean():+.3f} (n {(X.dir < 0).sum()}); "
      f"size >= 0.5 {X[X['size'] >= .5].R.mean():+.3f} (n {(X['size'] >= .5).sum()}) vs 0.25 {X[X['size'] < .5].R.mean():+.3f}; random-direction 95th {np.percentile(ctl, 95):+.3f}")
print("   per bank:", X.groupby("cur").R.agg(["mean", "size"]).round(2).to_dict("index")); print("   by year:", X.groupby(X.t.dt.year).R.mean().round(2).to_dict())
ok = X.R.mean() > 0 and p < .05 and T[5].R.mean() > 0 and T[20].R.mean() > 0 and X.R.mean() > np.percentile(ctl, 95) and X[X.dir > 0].R.mean() > 0 and X[X.dir < 0].R.mean() > 0
print("RESULT:", "PASS" if ok else "FAIL")
