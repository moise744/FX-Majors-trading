"""FXR-14 per reports/PREREG_FXR_14_SPECULATOR_EXTREMES.md. FXR14_CHECK=1 runs the one-shot check (FX 2006-2025, gold 2015-2025)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

CHECK = os.environ.get("FXR14_CHECK") == "1"
FXW = ("2006-01-01", "2025-12-31") if CHECK else ("1993-01-01", "2005-12-31")
GW = ("2015-01-01", "2025-12-31") if CHECK else ("2004-01-01", "2014-12-31")
F = ROOT / "data/fred_fx"
SER = {"CAD": ("DEXCAUS", True, "CA"), "JPY": ("DEXJPUS", True, "JP"), "CHF": ("DEXSZUS", True, "CH"), "AUD": ("DEXUSAL", False, "AU"),
       "NZD": ("DEXUSNZ", False, "NZ"), "GBP": ("DEXUSUK", False, "GB"), "EUR": ("DEXUSEU", False, "EZ")}
rd = lambda f: pd.to_numeric(pd.read_csv(F / f"{f}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce")
P = pd.DataFrame({c: (1 / rd(s)) if inv else rd(s) for c, (s, inv, _) in SER.items()}).loc["1990-01-01":FXW[1]].ffill(limit=3)
P.loc[P.index < "1999-01-04", "EUR"] = np.nan
R = pd.DataFrame({c: rd(f"IRSTCI01{cc}M156N") for c, (_, _, cc) in SER.items()}); R["US"] = rd("IRSTCI01USM156N"); R = R.ffill()


def gold_daily(lo, hi):
    cache = ROOT / f"reports/phase4/_gold_daily_{lo[:4]}_{hi[:4]}.parquet"
    if cache.exists(): return pd.read_parquet(cache).iloc[:, 0]
    from engine.gold_corpus import load_gold
    out = []
    for y in range(int(lo[:4]), int(hi[:4]) + 1):
        b = load_gold(f"{y}-01-01", f"{y}-12-31"); b = b[~b.index.duplicated()].sort_index()
        ny = b.index.tz_convert("America/New_York"); b = b[(ny.hour < 17)]; ny = b.index.tz_convert("America/New_York")
        out.append(b.close.groupby(ny.normalize().tz_localize(None)).last())
    s = pd.concat(out); s.name = "GOLD"; s.to_frame().to_parquet(cache); return s


G = gold_daily("2003-01-01", "2014-12-31") if not CHECK else pd.concat([gold_daily("2003-01-01", "2014-12-31"), gold_daily("2015-01-01", "2025-12-31")])
assert G.index.max() <= pd.Timestamp(GW[1])
C = pd.read_parquet(ROOT / "data/cftc_legacy/legacy_fx_gold.parquet")
C["net"] = (C.nc_long - C.nc_short) / C.oi
C = C[~((C.cur == "EUR") & (C.date < "1999-01-01"))]


def rate(d, c):
    key = (pd.Timestamp(d).to_period("M") - 1).to_timestamp(); s = R.loc[:key]
    if not len(s): return np.nan
    return (s[c].iloc[-1] - s["US"].iloc[-1]) if c != "GOLD" else -s["US"].iloc[-1]


def trades(cur, px, lo, hi, k, rng=None):
    g = C[C.cur == cur].sort_values("date").reset_index(drop=True)
    g["pct"] = [np.nan if i < 104 else (g.net.iloc[max(0, i - 156):i] < g.net.iloc[i]).mean() for i in range(len(g))]
    px = px.dropna(); idx = px.index; n20 = px.diff().abs().rolling(20, min_periods=20).mean()
    cost = 5e-4 if cur == "GOLD" else 3e-4; out = []; free = pd.Timestamp("1900-01-01")
    for _, r in g.iterrows():
        if not np.isfinite(r.pct) or not (r.pct >= .9 or r.pct <= .1): continue
        t0 = r.date + pd.Timedelta(days=7)
        if t0 < pd.Timestamp(lo) or t0 > pd.Timestamp(hi) or t0 < free: continue
        i = idx.searchsorted(t0)
        if i >= len(idx) - 2 or not np.isfinite(n20.iloc[i]): continue
        side = (-1 if r.pct >= .9 else 1) if rng is None else rng.choice([-1, 1])
        e = px.iloc[i]; dist = k * n20.iloc[i]; j_end = min(i + 20, len(idx) - 1); j = j_end
        for jj in range(i + 1, j_end + 1):
            if side * (px.iloc[jj] - e) <= -dist: j = jj; break
        days = (idx[j] - idx[i]).days; rr = rate(idx[i], cur)
        ret = side * np.log(px.iloc[j] / e) + (side * rr / 100 * days / 365 if np.isfinite(rr) else 0) - cost
        out.append(dict(cur=cur, t=idx[i], side=side, ext=abs(r.pct - .5) >= .45, R=ret / (dist / e))); free = idx[j] + pd.Timedelta(days=1)
    return out


rng = np.random.default_rng(2026112914); res = {}
for k in (2, 3, 4):
    fx = pd.DataFrame(sum([trades(c, P[c], FXW[0] if c != "EUR" else max(FXW[0], "2000-01-01"), FXW[1], k) for c in SER], []))
    gd = pd.DataFrame(trades("GOLD", G, *GW, k)); res[k] = (fx, gd)
fx, gd = res[3]; lab = "CHECK" if CHECK else "DISCOVERY"
b = fx.iloc[len(fx) // 2]; print(f"boundary trade: {b.cur} {b.t:%Y-%m-%d} side {b.side:+d}, R {b.R:+.2f}")
for name, T, w in (("FX", fx, FXW), ("GOLD", gd, GW)):
    p = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
    ctl = [] if CHECK else [pd.DataFrame(sum([trades(c, P[c], FXW[0] if c != "EUR" else max(FXW[0], "2000-01-01"), FXW[1], 3, rng) for c in SER], [])).R.mean()
                            if name == "FX" else pd.DataFrame(trades("GOLD", G, *GW, 3, rng)).R.mean() for _ in range(200)]
    print(f"\n{lab} {name} {w[0][:4]}-{w[1][:4]} k3: trades {len(T)}, mean R {T.R.mean():+.3f} (p {p:.4f}), win {(T.R > 0).mean():.0%}, avg win {T.R[T.R>0].mean():+.2f} / loss {T.R[T.R<0].mean():+.2f}, "
          f"$ /yr at $15 {T.R.sum() * 15 / (int(w[1][:4]) - int(w[0][:4]) + 1):+.0f}")
    print(f"   k2 {res[2][0 if name == 'FX' else 1].R.mean():+.3f}, k4 {res[4][0 if name == 'FX' else 1].R.mean():+.3f}; long-the-currency {T[T.side > 0].R.mean():+.3f} (n {(T.side > 0).sum()}), "
          f"short {T[T.side < 0].R.mean():+.3f} (n {(T.side < 0).sum()}); 5/95% tails {T[T.ext].R.mean():+.3f} (n {T.ext.sum()})"
          + (f"; random-direction 95th {np.percentile(ctl, 95):+.3f}" if ctl else ""))
    if name == "FX": print("   per currency:", T.groupby("cur").R.mean().round(3).to_dict())
    print("   by year:", T.groupby(T.t.dt.year).R.mean().round(2).to_dict())
    res[name] = (p, ctl)
