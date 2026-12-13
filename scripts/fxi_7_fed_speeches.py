"""FXI-7 per reports/PREREG_FXI_7_FED_SPEECHES.md. Discovery 2015-2020 ONLY (asserted)."""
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
if SRC == "fxcm":   # second-source reproduction (reports/PREREG_FXI_7_SECOND_SOURCE_FXCM.md)
    from engine.second_source import load_fxcm as load_range
from engine.info.fedtone import score
from engine.movements import detector as D
from engine.movements.burstvol import causal_slot_median, ranges_at

PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
FLIP = {"EURUSD", "GBPUSD", "AUDUSD", "NZDUSD"}
NY = "America/New_York"
END = pd.Timestamp("2021-01-01", tz="UTC")

I = pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet")
I = I[I.ok].copy()
I["first_known"] = pd.to_datetime(I.first_known, utc=True)
sc = pd.DataFrame([score(open(ROOT / p, encoding="utf-8").read()) for p in I.path], index=I.index)
I = pd.concat([I, sc], axis=1).sort_values("first_known").reset_index(drop=True)
I["policy"] = I.P >= 10
pol = I[I.policy]
prevmean = pol.S.shift(1).rolling(10, min_periods=10).mean()
I["dS"] = np.nan
I.loc[pol.index, "dS"] = pol.S - prevmean
low = I[~I.policy]   # F1 mirror: tone change vs the previous 10 low-content speeches (causal, same construction)
I.loc[low.index, "dS"] = low.S - low.S.shift(1).rolling(10, min_periods=10).mean()
I["chair"] = I["rank"].isin(["Chair", "Chairman"])

items = pd.concat([pd.read_parquet(p, columns=["kind", "region", "first_known"]) for p in sorted((ROOT / "data/items").glob("*.parquet"))])
items = items[items.kind.isin(["first_print", "decision"]) & (items.region == "US")]
sch = np.sort(pd.DatetimeIndex(pd.to_datetime(items.first_known, utc=True)).asi8)
spk = np.sort(pd.DatetimeIndex(I.first_known).asi8)
MIN = 60 * 10**9


def near(arr, t_ns, before_min, after_min):
    pos = np.searchsorted(arr, t_ns - before_min * MIN)
    return pos < len(arr) and arr[pos] <= t_ns + after_min * MIN


# per-pair price arrays and the 15-minute grid expectations
grid = pd.date_range("2015-01-01", "2020-12-31 23:45", freq="15min", tz="UTC")
P = {}
for pair in PAIRS:
    bars = load_range(pair, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars)
    mid = v.mid.where(v.valid)
    full = mid.reindex(pd.date_range(mid.index.min(), mid.index.max(), freq="1min"))
    G = ranges_at(mid, grid, h=60)
    ef = causal_slot_median(G.fwd_range.where((G.fwd_n >= 50) & (G.fwd_range > 0)))
    eb = causal_slot_median(G.bwd_range.where((G.bwd_n >= 50) & (G.bwd_range > 0)))
    mx, mn = full.rolling(60, min_periods=1).max(), full.rolling(60, min_periods=1).min()
    cnt = full.notna().astype(float).rolling(60, min_periods=1).sum()
    P[pair] = dict(mid=mid, full=full.ffill(limit=4), ef=ef, eb=eb, mx=mx, mn=mn, cnt=cnt)   # ffill(4) = "last valid of 5 minutes"
    print(pair, "prices ready", flush=True)


def measures(t):
    """Y, V, USD return at time t (UTC), or None if the market is closed by the frozen rule."""
    tt = pd.DatetimeIndex([t])
    g = t.floor("15min")
    ys, vs, rs = [], [], []
    tf, tb = t + pd.Timedelta(minutes=60), t - pd.Timedelta(minutes=1)
    for pair, d in P.items():
        fwd_n, bwd_n = d["cnt"].get(tf, 0.0), d["cnt"].get(tb, 0.0)
        if not (fwd_n >= 50):
            continue
        fr = d["mx"].get(tf) - d["mn"].get(tf); br = d["mx"].get(tb) - d["mn"].get(tb)
        ef, eb = d["ef"].get(g, np.nan), d["eb"].get(g, np.nan)
        if fr > 0 and ef > 0:
            ys.append(np.log(fr / ef))
        if bwd_n >= 50 and br > 0 and eb > 0:
            vs.append(np.log(br / eb))
        a, b = d["full"].get(t, np.nan), d["full"].get(tf, np.nan)
        if np.isfinite(a) and np.isfinite(b):
            r = np.log(b / a)
            rs.append(-r if pair in FLIP else r)
    if len(ys) < 5:
        return None
    return dict(Y=np.mean(ys), V=np.mean(vs) if vs else np.nan, usd=np.mean(rs))


rng = np.random.default_rng(20261119)
rows, ctl = [], []
for x in I.itertuples():
    t = x.first_known
    if t + pd.Timedelta(minutes=60) >= END or near(sch, t.value, 120, 60):
        continue
    m = measures(t)
    if m is None:
        continue
    rows.append(dict(i=x.Index, **m))
    loc = t.tz_convert(NY)
    cands = [loc + pd.Timedelta(weeks=k) for k in range(-8, 9) if k != 0]
    cands = [c.tz_convert("UTC") for c in cands]
    rng.shuffle(cands)
    got = 0
    for c in cands:
        if got == 6:
            break
        if c < pd.Timestamp("2015-01-01", tz="UTC") or c + pd.Timedelta(minutes=60) >= END:
            continue
        if near(spk, c.value, 120, 120) or near(sch, c.value, 120, 60):
            continue
        mc = measures(c)
        if mc is None:
            continue
        ctl.append(dict(i=x.Index, **mc)); got += 1

S = pd.DataFrame(rows).set_index("i")
C = pd.DataFrame(ctl).groupby("i").mean()
X = I.join(S, how="inner").join(C, rsuffix="_c", how="inner")
X["year"] = X.first_known.dt.tz_convert(NY).dt.year
X["dY"] = X.Y - X.Y_c
X["dV"] = X.V - X.V_c
X = X.dropna(subset=["dY", "dV"])
print(f"\nspeeches with measures and controls: {len(X)} (policy-relevant {int(X.policy.sum())}, Chair {int(X.chair.sum())})")


def const(df):
    m = sm.OLS(df.dY, sm.add_constant(df.dV)).fit(cov_type="HC1")
    return m.params["const"], m.bse["const"], m


out = []
pr = X[X.policy]
b, s, m1 = const(pr)
p1 = stats.norm.sf(b / s)
yr1 = {y: const(d)[0] for y, d in pr.groupby("year") if len(d) >= 8}
out.append(("T1 volatility after policy-relevant speeches", p1, sum(v > 0 for v in yr1.values()),
            f"extra log range {b:+.3f} (about {np.expm1(b)*100:+.1f}%), slope on dV {m1.params['dV']:.2f}, n {len(pr)}", yr1))
pr = pr.assign(res=pr.dY - m1.params["dV"] * pr.dV)
ch, ot = pr[pr.chair].res, pr[~pr.chair].res
t2 = stats.ttest_ind(ch, ot, equal_var=False, alternative="greater")
yr2 = {y: d[d.chair].res.mean() - d[~d.chair].res.mean() for y, d in pr.groupby("year") if d.chair.sum() >= 2 and (~d.chair).sum() >= 2}
out.append(("T2 Chair minus others", t2.pvalue, sum(v > 0 for v in yr2.values()),
            f"Chair {ch.mean():+.3f} (n {len(ch)}) vs others {ot.mean():+.3f} (n {len(ot)})", yr2))
dd = pr.dropna(subset=["dS", "usd"])   # implementation fix: no USD return when the market closes inside the hour
r3 = stats.spearmanr(dd.dS, dd.usd)
p3 = r3.pvalue / 2 if r3.statistic > 0 else 1 - r3.pvalue / 2
yr3 = {y: stats.spearmanr(d.dS, d.usd).statistic for y, d in dd.groupby("year") if len(d) >= 8}
out.append(("T3 tone change vs USD direction (Spearman)", p3, sum(v > 0 for v in yr3.values()), f"rho {r3.statistic:+.3f}, n {len(dd)}", yr3))
cl = dd[dd.dS.abs() > dd.dS.abs().median()]
hit = np.sign(cl.dS) == np.sign(cl.usd)
b4 = stats.binomtest(int(hit.sum()), len(hit), 0.5, alternative="greater")
yr4 = pd.Series(hit.values, index=cl.year).groupby(level=0).mean().to_dict()
out.append(("T4 clear tone changes: sign agreement", b4.pvalue, sum(v > 0.5 for v in yr4.values()), f"{hit.mean():.1%} of {len(hit)}", yr4))

h = multipletests([o[1] for o in out], method="holm")[1]
lo = X[~X.policy]
f1_const = const(lo)[0] if len(lo) >= 10 else np.nan
loS = lo.dropna(subset=["dS", "usd"])
f1_rho = stats.spearmanr(loS.dS, loS.usd).statistic if len(loS) >= 10 else np.nan
f1_trig_vol = bool(f1_const >= b)
f1_trig_dir = bool(f1_rho >= r3.statistic)
for (name, p, yp, txt, yr), hh in zip(out, h):
    print(f"{name}: {txt} | p {p:.4f} Holm {hh:.4f} | years + {yp}/{len(yr)} {({k: round(float(v), 3) for k, v in yr.items()})}")
print(f"F1 low-content speeches (n {len(lo)}): volatility constant {f1_const:+.3f} (triggered {f1_trig_vol}); tone-vs-USD rho {f1_rho:+.3f} (triggered {f1_trig_dir})")
passes = []
for (name, p, yp, txt, yr), hh in zip(out, h):
    ok = hh < .05 and yp >= 4
    if name.startswith(("T3", "T4")):
        ok = ok and not f1_trig_dir
    if name.startswith("T1"):
        ok = ok and True
    if ok:
        passes.append(name.split()[0])
print("PASS:", passes or "none", "| T1 policy-specific:", not f1_trig_vol)
X.drop(columns=["path"]).to_csv(ROOT / ("reports/phase4/FXI_7_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
