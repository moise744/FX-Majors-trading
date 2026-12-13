"""FXR-16 per reports/PREREG_FXR_16_BIG_SURPRISE_DRIFT.md. FXR16_CHECK=1 runs the one-shot 2017-2025 check.
Implementation detail (disclosed): when one currency has several qualifying events on the same date, the largest |z| sets the direction."""
import os, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats

CHECK = os.environ.get("FXR16_CHECK") == "1"
LO, HI = ("2017-01-01", "2025-12-31") if CHECK else ("2007-01-01", "2016-12-31")
F = ROOT / "data/fred_fx"
SER = {"CAD": ("DEXCAUS", True, "CA"), "JPY": ("DEXJPUS", True, "JP"), "CHF": ("DEXSZUS", True, "CH"), "AUD": ("DEXUSAL", False, "AU"),
       "NZD": ("DEXUSNZ", False, "NZ"), "GBP": ("DEXUSUK", False, "GB"), "EUR": ("DEXUSEU", False, "EZ")}
rd = lambda f: pd.to_numeric(pd.read_csv(F / f"{f}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce")
P = pd.DataFrame({c: (1 / rd(s)) if inv else rd(s) for c, (s, inv, _) in SER.items()}).loc["2005-01-01":HI].ffill(limit=3)
RT = pd.DataFrame({c: rd(f"IRSTCI01{cc}M156N") for c, (_, _, cc) in SER.items()}); RT["US"] = rd("IRSTCI01USM156N"); RT = RT.ffill()
d = pd.read_csv(ROOT / "data/forexfactory_hf/forex_factory_cache.csv"); d["day"] = pd.to_datetime(d.DateTime.str[:10])
num = lambda x: (lambda m: float(m.group(1)) * {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}.get(m.group(2), 1) if m else np.nan)(
    re.match(r"^\s*(-?[\d.]+)\s*([KMBT%]?)", x.replace(",", "")) if isinstance(x, str) else None)
d["a"], d["f"] = d.Actual.map(num), d.Forecast.map(num)
EXCL = r"Rate|Vote|Statement|Speaks|Minutes|Auction|Press|Conference|Testimony|Projection|Monetary|Policy|Decision|Holiday|Election|Summit"
H = d[(d.Impact == "High Impact Expected") & d.Currency.isin(list(SER) + ["USD"]) & ~d.Event.str.contains(EXCL, case=False)].dropna(subset=["a", "f"])
H = H[~((H.Event.str.contains("Unemployment Rate|Claimant", case=False)) & False)]       # unemployment rates kept (Rate filter above removes them; see next line)
U = d[(d.Impact == "High Impact Expected") & d.Currency.isin(list(SER) + ["USD"]) & d.Event.str.contains("Unemployment Rate", case=False)].dropna(subset=["a", "f"])
H = pd.concat([H, U]).drop_duplicates(["Currency", "Event", "day"]).sort_values("day")
cnt = H.groupby(["Currency", "Event"]).size(); keep = cnt[cnt >= 60].index
H = H.set_index(["Currency", "Event"]).loc[keep].reset_index()
H["sur"] = H.a - H.f
H["sd"] = H.groupby(["Currency", "Event"]).sur.transform(lambda s: s.shift(1).rolling(24, min_periods=12).std())
inv = H.Event.str.contains("Unemployment|Claimant|Jobless|Claims", case=False)
H["z"] = H.sur / H.sd * np.where(inv, -1, 1)
E = H[(H.z.abs() >= 1.5) & (H.day >= LO) & (H.day <= HI)].copy()
E = E.loc[E.groupby(["Currency", "day"]).z.apply(lambda s: s.abs().idxmax())]
E["inst"] = np.where(E.Currency == "USD", "EUR", E.Currency); E["side"] = np.sign(E.z) * np.where(E.Currency == "USD", -1, 1)
E = E.sort_values("day").reset_index(drop=True)
print(f"series kept {len(keep)}; events |z|>=1.5 {LO[:4]}-{HI[:4]}: {len(E)}", E.Currency.value_counts().to_dict())
b = E.iloc[len(E) // 2]; print(f"boundary: {b.day:%Y-%m-%d} {b.Currency} {b.Event}: actual {b.Actual}, forecast {b.Forecast}, z {b.z:+.2f}, trade {b.inst} side {b.side:+.0f}")
PX = {c: P[c].dropna() for c in SER}; N20 = {c: PX[c].diff().abs().rolling(20, min_periods=20).mean() for c in SER}


def run(Hd, sides=None, k=3):
    out, free = [], {c: pd.Timestamp("1900-01-01") for c in SER}
    for n, r in enumerate(E.itertuples()):
        px = PX[r.inst]; idx = px.index; i = idx.searchsorted(r.day + pd.Timedelta(days=1))
        if i >= len(idx) - 1 or idx[i] < free[r.inst]: continue
        n20 = N20[r.inst].iloc[i]
        if not np.isfinite(n20): continue
        side = r.side if sides is None else sides[n]; e = px.iloc[i]; dist = k * n20; jend = min(i + Hd, len(idx) - 1); j = jend
        seg = side * (px.values[i + 1:jend + 1] - e); hit = np.where(seg <= -dist)[0]
        if len(hit): j = i + 1 + hit[0]
        key = (idx[i].to_period("M") - 1).to_timestamp(); rr = RT.loc[:key].iloc[-1]; days = (idx[j] - idx[i]).days
        ret = side * np.log(px.iloc[j] / e) + side * (rr[r.inst] - rr["US"]) / 100 * days / 365 - 3e-4
        out.append(dict(t=r.day, cur=r.Currency, z=r.z, side=side, R=ret / (dist / e))); free[r.inst] = idx[j] + pd.Timedelta(days=1)
    return pd.DataFrame(out)


T = {h: run(h) for h in (5, 10, 20)}; X = T[10]; lab = "CHECK 2017-25" if CHECK else "DISCOVERY 2007-16"
p = stats.ttest_1samp(X.R, 0, alternative="greater").pvalue
rng = np.random.default_rng(2026112916); ctl = [run(10, sides=rng.choice([-1.0, 1.0], len(E))).R.mean() for _ in range(300)]
big = X.z.abs() >= 2.5; up = X.z > 0
print(f"{lab} H10: trades {len(X)}, mean R {X.R.mean():+.3f} (p {p:.4f}), win {(X.R > 0).mean():.0%}, avg win {X.R[X.R>0].mean():+.2f} / loss {X.R[X.R<0].mean():+.2f}, $/yr at $15 {X.R.sum()*15/10:+.0f}")
print(f"   H5 {T[5].R.mean():+.3f} (n {len(T[5])}), H20 {T[20].R.mean():+.3f} (n {len(T[20])}); stronger surprises {X[up].R.mean():+.3f} (n {up.sum()}), weaker {X[~up].R.mean():+.3f}; "
      f"|z|>=2.5 {X[big].R.mean():+.3f} (n {big.sum()}) vs 1.5-2.5 {X[~big].R.mean():+.3f}; random-direction 95th {np.percentile(ctl, 95):+.3f}")
print("   per currency:", X.groupby("cur").R.agg(["mean", "size"]).round(2).to_dict("index")); print("   by year:", X.groupby(X.t.dt.year).R.mean().round(2).to_dict())
ok = X.R.mean() > 0 and p < .05 and T[5].R.mean() > 0 and T[20].R.mean() > 0 and X.R.mean() > np.percentile(ctl, 95) and X[up].R.mean() > 0 and X[~up].R.mean() > 0 and X[big].R.mean() >= X[~big].R.mean()
print("RESULT:", "PASS" if ok else "FAIL")
