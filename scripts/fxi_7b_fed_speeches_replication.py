"""FXI-7b per reports/PREREG_FXI_7B_FED_SPEECHES_REPLICATION.md. Generated from fxi_7_fed_speeches.py: identical up to
the sample loop except the exclusion list (high-importance only) and the seed. Discovery 2015-2020 ONLY (asserted)."""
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
sch_all = np.sort(pd.DatetimeIndex(pd.to_datetime(items.first_known, utc=True)).asi8)
E_cal = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E_cal, left_on="cid", right_on="id", how="left")
assert A.importance.notna().all()
cbd = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
hi_t = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True),
                  pd.to_datetime(cbd[cbd.source == "FOMC decision"].first_known, utc=True)])
sch = np.sort(pd.DatetimeIndex(hi_t).asi8)   # FXI-7b exclusion: high-importance items + FOMC only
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


rng = np.random.default_rng(20261120)
rows, ctl = [], []
for x in I.itertuples():
    t = x.first_known
    if t + pd.Timedelta(minutes=60) >= END or near(sch, t.value, 120, 60):
        continue
    m = measures(t)
    if m is None:
        continue
    rows.append(dict(i=x.Index, new=near(sch_all, t.value, 120, 60), **m))
    loc = t.tz_convert(NY)
    cands = [(loc + pd.Timedelta(weeks=k)).tz_convert("UTC") for k in range(-8, 9) if k != 0]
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
N = X[X.new]
print(f"\nspeeches with measures and controls: {len(X)}; NEW (primary sample) {len(N)}: policy {int(N.policy.sum())}, low-content {int((~N.policy).sum())}")


def const(df):
    m = sm.OLS(df.dY, sm.add_constant(df.dV)).fit(cov_type="HC1")
    return m.params["const"], m.bse["const"], m


pr = N[N.policy]
b, s, m1 = const(pr)
p1 = stats.norm.sf(b / s)
yr1 = {y: const(d)[0] for y, d in pr.groupby("year") if len(d) >= 4}
dd = pr.dropna(subset=["dS", "usd"])
r3 = stats.spearmanr(dd.dS, dd.usd)
p3 = r3.pvalue / 2 if r3.statistic > 0 else 1 - r3.pvalue / 2
yr3 = {y: stats.spearmanr(d.dS, d.usd).statistic for y, d in dd.groupby("year") if len(d) >= 4}
h = multipletests([p1, p3], method="holm")[1]
lo = N[~N.policy]
f1 = const(lo)[0] if len(lo) >= 10 else np.nan


def yrule(yr):
    pos = sum(v > 0 for v in yr.values())
    return (pos >= 4) if len(yr) >= 4 else (pos == len(yr) and len(yr) > 0), pos, len(yr)


ok1, pos1, ev1 = yrule(yr1)
ok3, pos3, ev3 = yrule(yr3)
print(f"T1b volatility, new policy speeches: {b:+.3f} log (about {np.expm1(b)*100:+.1f}%), slope dV {m1.params['dV']:.2f}, n {len(pr)} | p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/{ev1} {({k: round(float(v), 3) for k, v in yr1.items()})}")
print(f"T3b tone change vs USD, new policy speeches: rho {r3.statistic:+.3f}, n {len(dd)} | p {p3:.4f} Holm {h[1]:.4f} | years + {pos3}/{ev3} {({k: round(float(v), 3) for k, v in yr3.items()})}")
print(f"F1b low-content new speeches (n {len(lo)}): constant {f1:+.3f} | not policy-specific: {bool(f1 >= b)}")
pass1 = h[0] < .05 and p1 < .025 and ok1 and not (f1 >= b)
pass3 = h[1] < .05 and ok3
lab = lambda ok, ev: ("PASS" if ev >= 4 else "PASS (UNDERPOWERED: < 4 evaluable years)") if ok else "FAIL"
print("T1b:", lab(pass1, ev1), "| T3b:", lab(pass3, ev3))
o = X[~X.new & X.policy]
bo = const(o)[0] if len(o) >= 10 else np.nan
ba = const(X[X.policy])[0]
print(f"reported, not tested: FXI-7-type speeches under this run {bo:+.3f} (n {len(o)}); all {int(X.policy.sum())} policy speeches {ba:+.3f}")
X.drop(columns=["path"]).to_csv(ROOT / ("reports/phase4/FXI_7B_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
