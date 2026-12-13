"""FXI-78 (from FXI-7) per reports/PREREG_FXI_7_FED_SPEECHES.md. Discovery 2015-2020 ONLY (asserted)."""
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
from engine.gold_corpus import load_gold
import os
SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":   # second-source reproduction (reports/PREREG_FXI_7_SECOND_SOURCE_FXCM.md)
    from engine.second_source import load_fxcm as load_range
from engine.info.fedtone import score
from engine.movements import detector as D
from engine.movements.burstvol import causal_slot_median, ranges_at

PAIRS = ["XAUUSD"]   # FXI-81: gold
FLIP = {"EURUSD", "GBPUSD", "AUDUSD", "NZDUSD"}
NY = "America/New_York"
END = pd.Timestamp("2015-01-01", tz="UTC")

I = pd.read_parquet(ROOT / "data/text/fed_speeches/index_2006_2014.parquet")
I = I[I.ok].copy()
I["first_known"] = pd.to_datetime(I.first_known, utc=True)
I = I[I.first_known.dt.tz_convert("America/New_York").dt.hour != 0].copy()   # FXI-78 amendment: no time of day -> excluded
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

FOMC = set(pd.read_csv(ROOT / "data/events/fomc_meeting_dates.csv", parse_dates=["fomc_statement_date"]).fomc_statement_date.dt.date)
sch = np.array([], dtype=np.int64)


def excluded(t):
    """FXI-78 clock exclusion: weekday 08:00-11:00 ET (08:30 / 10:00 US release clusters) or an FOMC statement day."""
    n = t.tz_convert("America/New_York")
    return (n.dayofweek < 5 and 8 <= n.hour < 11) or n.date() in FOMC
spk = np.sort(pd.DatetimeIndex(I.first_known).asi8)
MIN = 60 * 10**9


def near(arr, t_ns, before_min, after_min):
    pos = np.searchsorted(arr, t_ns - before_min * MIN)
    return pos < len(arr) and arr[pos] <= t_ns + after_min * MIN


# per-pair price arrays and the 15-minute grid expectations
grid = pd.date_range("2006-01-01", "2014-12-31 23:45", freq="15min", tz="UTC")
P = {}
for pair in PAIRS:
    bars = load_gold("2006-01-01", "2014-12-31"); bars = bars[~bars.index.duplicated()]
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
    if len(ys) < 1:
        return None
    return dict(Y=np.mean(ys), V=np.mean(vs) if vs else np.nan, usd=np.mean(rs))


rng = np.random.default_rng(20261119)
rows, ctl = [], []
for x in I.itertuples():
    t = x.first_known
    if t + pd.Timedelta(minutes=60) >= END or excluded(t):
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
        if c < pd.Timestamp("2006-01-01", tz="UTC") or c + pd.Timedelta(minutes=60) >= END:
            continue
        if near(spk, c.value, 120, 120) or excluded(c):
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
X.to_csv(ROOT / "reports/phase4/FXI_81_speech_table.csv")
print(f"\nspeeches with measures and controls: {len(X)} (policy-relevant {int(X.policy.sum())}, Chair {int(X.chair.sum())})")


def const(df):
    m = sm.OLS(df.dY, sm.add_constant(df.dV)).fit(cov_type="HC1")
    return m.params["const"], m.bse["const"], m



pr, lo = X[X.policy], X[~X.policy]
b, s, _ = const(pr); bl, sl, _ = const(lo)
from scipy.stats import norm
p = float(norm.sf(b / s))
yr = {y: const(g)[0] for y, g in pr.groupby("year") if len(g) >= 5}
pos = sum(v > 0 for v in yr.values())
print(f"FXI-81 T1 policy speeches (GOLD): constant {b:+.4f} (se {s:.4f}) -> about {np.expm1(b)*100:+.0f}% more movement, one-sided p {p:.4f} | positive years {pos}/{len(yr)} {dict((k, round(v,3)) for k, v in yr.items())}")
print(f"F1 low-content speeches: constant {bl:+.4f} (se {sl:.4f}) -> {'policy-specific' if b > bl else 'NOT policy-specific'}")
print(f"RESULT: {'PASS' if p < .05 and pos >= 4 and b > bl else 'FAIL'}")
ch = X[X.policy & X.chair]
if len(ch) >= 5:
    bc, sc_, _ = const(ch); print(f"descriptive: Chair policy speeches n {len(ch)} constant {bc:+.4f} (about {np.expm1(bc)*100:+.0f}%)")
