"""FXR-17 per reports/PREREG_FXR_17_GOLD_REAL_YIELD_GAP.md. FXR17_CHECK=1 runs the one-shot 2015-2025 check."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats

CHECK = os.environ.get("FXR17_CHECK") == "1"
LO, HI = ("2015-01-01", "2025-12-31") if CHECK else ("2004-01-01", "2014-12-31")
G = pd.read_parquet(ROOT / "reports/phase4/_gold_daily_2003_2014.parquet").iloc[:, 0]
if CHECK:
    from fxr_14_speculator_extremes import gold_daily  # noqa (not used in discovery)
assert G.index.max() <= pd.Timestamp("2014-12-31") or CHECK
f = pd.read_csv(ROOT / "data/fred_macro/DFII10.csv"); f.columns = ["date", "v"]; f["date"] = pd.to_datetime(f.date); f["v"] = pd.to_numeric(f.v, errors="coerce")
RY = f.dropna().set_index("date").v
us = pd.to_numeric(pd.read_csv(ROOT / "data/fred_fx/IRSTCI01USM156N.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce").ffill()
D = pd.concat([np.log(G).rename("lg"), RY.rename("ry")], axis=1).dropna(); D = D[D.index <= HI]
lg, ry = D.lg.values, D.ry.values; n = len(D); z = np.full(n, np.nan); slope = np.full(n, np.nan)
for t in range(251, n):                              # uses data up to t-1
    y, x = lg[t - 251:t - 1 + 1], ry[t - 251:t - 1 + 1]
    y, x = lg[t - 250:t], ry[t - 250:t]
    b, a = np.polyfit(x, y, 1); res = y - (a + b * x); z[t] = res[-1] / res.std(); slope[t] = b
D["z"], D["slope"] = z, slope                        # z at row t = gap measured at t-1
gpx = G.reindex(D.index); n20 = gpx.diff().abs().rolling(20, min_periods=20).mean()
b0 = D.dropna().iloc[len(D.dropna()) // 2]; print(f"boundary {D.dropna().index[len(D.dropna()) // 2]:%Y-%m-%d}: gold {np.exp(b0.lg):.1f}, real yield {b0.ry:.2f}, slope {b0.slope:+.3f}, gap z {b0.z:+.2f}")


def run(thr=1.5, Hd=20, k=3, rnd=None):
    out, i, idx = [], 0, D.index; w = np.where((idx >= LO) & (idx <= HI))[0]
    i = w[0]; end = w[-1]; m = 0
    while i < end:
        zz = D.z.iloc[i]
        if not np.isfinite(zz) or abs(zz) < thr or not np.isfinite(n20.iloc[i]): i += 1; continue
        side = (-1 if zz > 0 else 1) if rnd is None else rnd[m % len(rnd)]; m += 1
        e = gpx.iloc[i]; dist = k * n20.iloc[i]; jend = min(i + Hd, end); j = jend
        seg = side * (gpx.values[i + 1:jend + 1] - e); hit = np.where(seg <= -dist)[0]
        if len(hit): j = i + 1 + hit[0]
        days = (idx[j] - idx[i]).days; r_us = us.asof(idx[i]) / 100
        ret = side * np.log(gpx.iloc[j] / e) - side * r_us * days / 365 - 5e-4
        out.append(dict(t=idx[i], side=side, z=zz, R=ret / (dist / e))); i = j + 1
    return pd.DataFrame(out)


X = run(); p = stats.ttest_1samp(X.R, 0, alternative="greater").pvalue; lab = "CHECK 2015-25" if CHECK else "DISCOVERY 2004-14"
rng = np.random.default_rng(2026112917); ctl = [run(rnd=rng.choice([-1, 1], 500)).R.mean() for _ in range(300)]
nb = {f"thr{t}": run(thr=t).R.mean() for t in (1.0, 2.0)} | {f"H{h}": run(Hd=h).R.mean() for h in (10, 40)}
print(f"{lab}: trades {len(X)}, mean R {X.R.mean():+.3f} (p {p:.4f}), win {(X.R > 0).mean():.0%}, avg win {X.R[X.R>0].mean():+.2f} / loss {X.R[X.R<0].mean():+.2f}, $/yr at $15 {X.R.sum()*15/11:+.0f}")
print(f"   short when rich {X[X.side < 0].R.mean():+.3f} (n {(X.side < 0).sum()}), long when cheap {X[X.side > 0].R.mean():+.3f} (n {(X.side > 0).sum()}); neighbours {dict((k, round(v, 3)) for k, v in nb.items())}; random-direction 95th {np.percentile(ctl, 95):+.3f}")
print("   by year:", X.groupby(X.t.dt.year).R.mean().round(2).to_dict())
print("   rolling slope (log gold per 1 pt real yield) by year:", D.slope.groupby(D.index.year).mean().round(3).dropna().to_dict())
ok = X.R.mean() > 0 and p < .05 and X[X.side < 0].R.mean() > 0 and X[X.side > 0].R.mean() > 0 and all(v > 0 for v in nb.values()) and X.R.mean() > np.percentile(ctl, 95)
print("RESULT:", "PASS" if ok else "FAIL")
