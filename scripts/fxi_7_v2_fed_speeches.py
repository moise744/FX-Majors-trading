"""FXI-7b per reports/PREREG_FXI_7B_FED_SPEECHES_REPLICATION.md. Generated from fxi_7_fed_speeches.py: identical up to
the sample loop except the exclusion list (high-importance only) and the seed. V2 version per reports/PREREG_FXI_7_V2_FED_SPEECHES.md: 2024-2025 outcomes only; nothing reaches 2026 (asserted)."""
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
END = pd.Timestamp("2026-01-01", tz="UTC")
V1_START = pd.Timestamp("2024-01-01", tz="UTC")   # V2 start (name kept from the V1 code)

I = pd.concat([pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet"), pd.read_parquet(ROOT / "data/text/fed_speeches/index_2021_2023.parquet"), pd.read_parquet(ROOT / "data/text/fed_speeches/index_2024_2025.parquet")], ignore_index=True)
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
sch_cal = np.sort(pd.DatetimeIndex(hi_t).asi8)   # owned calendar (2024 sensitivity only)
import importlib.util
_spec = importlib.util.spec_from_file_location("vus", ROOT / "scripts/validate_us_schedule_2024.py"); _v = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_v)
sch = np.sort(np.concatenate([x.asi8 for y in (2024, 2025) for x in _v.build(y).values()]))   # V2 exclusion: reconstruction, both years
spk = np.sort(pd.DatetimeIndex(I.first_known).asi8)
MIN = 60 * 10**9


def near(arr, t_ns, before_min, after_min):
    pos = np.searchsorted(arr, t_ns - before_min * MIN)
    return pos < len(arr) and arr[pos] <= t_ns + after_min * MIN


# per-pair price arrays and the 15-minute grid expectations
grid = pd.date_range("2023-09-01", "2025-12-31 23:45", freq="15min", tz="UTC")
P = {}
for pair in PAIRS:
    bars = load_range(pair, "2023-09-01", "2025-12-31"); bars = bars[~bars.index.duplicated()]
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




def sample(schx, t_lo, t_hi, seed):
    rng = np.random.default_rng(seed)
    rows, ctl = [], []
    for x in I.itertuples():
        t = x.first_known
        if t < t_lo or t + pd.Timedelta(minutes=60) >= t_hi or near(schx, t.value, 120, 60):
            continue
        m = measures(t)
        if m is None:
            continue
        rows.append(dict(i=x.Index, **m))
        loc = t.tz_convert(NY)
        cands = [(loc + pd.Timedelta(weeks=k)).tz_convert("UTC") for k in range(-8, 9) if k != 0]
        rng.shuffle(cands)
        got = 0
        for c in cands:
            if got == 6:
                break
            if c < t_lo or c + pd.Timedelta(minutes=60) >= t_hi:
                continue
            if near(spk, c.value, 120, 120) or near(schx, c.value, 120, 60):
                continue
            mc = measures(c)
            if mc is None:
                continue
            ctl.append(dict(i=x.Index, **mc)); got += 1
    S = pd.DataFrame(rows).set_index("i")
    C = pd.DataFrame(ctl).groupby("i").mean()
    X = I.join(S, how="inner").join(C, rsuffix="_c", how="inner")
    assert X.first_known.min() >= t_lo and X.first_known.max() + pd.Timedelta(minutes=60) < t_hi
    X["year"] = X.first_known.dt.tz_convert(NY).dt.year
    X["dY"] = X.Y - X.Y_c
    X["dV"] = X.V - X.V_c
    return X.dropna(subset=["dY", "dV"])


def const(df):
    m = sm.OLS(df.dY, sm.add_constant(df.dV)).fit(cov_type="HC1")
    return m.params["const"], m.bse["const"], m


X = sample(sch, V1_START, END, 20261122)
print(f"V2 speeches with measures and controls: {len(X)}: policy {int(X.policy.sum())}, low-content {int((~X.policy).sum())}, Chair policy {int((X.policy & X.chair).sum())}")
pr = X[X.policy]
b, s, m1 = const(pr)
p1 = stats.norm.sf(b / s)
yr1 = {y: const(d)[0] for y, d in pr.groupby("year") if len(d) >= 8}
lo = X[~X.policy]
f1 = const(lo)[0] if len(lo) >= 10 else np.nan
pos = sum(v > 0 for v in yr1.values())
ok = p1 < .05 and len(yr1) == 2 and pos == 2 and not (f1 >= b)
print(f"T1-V2 volatility after policy speeches: {b:+.3f} log (about {np.expm1(b)*100:+.1f}%), slope dV {m1.params['dV']:.2f}, n {len(pr)} | one-sided p {p1:.4f} | years + {pos}/{len(yr1)} {({k: round(float(v), 3) for k, v in yr1.items()})}")
print(f"F1-V2 low-content (n {len(lo)}): constant {f1:+.3f} | not policy-specific: {bool(f1 >= b)}")
print("RESULT:", "PASS" if ok else "FAIL")
dd = pr.dropna(subset=["dS", "usd"])
r3 = stats.spearmanr(dd.dS, dd.usd)
res = pr.dY - m1.params["dV"] * pr.dV
print(f"secondary (not gates): tone change vs USD rho {r3.statistic:+.3f} (n {len(dd)}); Chair minus others residual {res[pr.chair].mean() - res[~pr.chair].mean():+.3f} (Chair n {int(pr.chair.sum())})")
X.drop(columns=["path"]).to_csv(ROOT / ("reports/phase4/FXI_7_V2_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
Xs = sample(sch_cal, V1_START, pd.Timestamp("2025-01-01", tz="UTC"), 20261122)
bs, ss, _ = const(Xs[Xs.policy])
print(f"sensitivity (not a gate): 2024 with the owned calendar exclusion: {np.expm1(bs)*100:+.1f}% (one-sided p {stats.norm.sf(bs/ss):.4f}, n {int(Xs.policy.sum())})")
