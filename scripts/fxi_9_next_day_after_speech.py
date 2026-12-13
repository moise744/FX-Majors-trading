"""FXI-9 per reports/PREREG_FXI_9_NEXT_DAY_AFTER_SPEECH.md. Discovery 2015-2020 ONLY (asserted)."""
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
from engine.info.fedtone import score
from engine.movements import detector as D

PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
FLIP = {"EURUSD", "GBPUSD", "AUDUSD", "NZDUSD"}
NY = "America/New_York"
END = pd.Timestamp("2021-01-01", tz="UTC")
MIN = 60 * 10**9

I = pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet"); I = I[I.ok].copy()
I["t"] = pd.to_datetime(I.first_known, utc=True)
I["P"] = [score(open(ROOT / p, encoding="utf-8").read())["P"] for p in I.path]
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id")
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
hi = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)])
H = np.sort(pd.DatetimeIndex(hi).asi8)
hi_day = pd.Series(1, index=D.fx_day(pd.DatetimeIndex(hi)).values).groupby(level=0).sum()   # high items per FX day


def near(x):
    p = np.searchsorted(H, x - 120 * MIN)
    return p < len(H) and H[p] <= x + 60 * MIN


pol = I[I.P >= 10]
pol = pol[[not near(x.value) for x in pol.t]].sort_values("t")
pol["fxday"] = D.fx_day(pd.DatetimeIndex(pol.t)).values
ev = pol.groupby("fxday").t.first()                                   # first speech of the day sets the speech hour
speech_days = set(D.fx_day(pd.DatetimeIndex(I[I.P >= 10].t)).values)  # any policy speech (for control exclusion)

ranges, rets, hour = {}, {}, {}
for pair in PAIRS:
    bars = load_range(pair, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars); v = v[v.valid]
    lm = np.log(v.mid)
    rng_ = lm.groupby(v.fxday).agg(lambda s: s.max() - s.min())
    unit = D.daily_range_unit(v)
    ranges[pair] = np.log(rng_ / unit)
    first, last = lm.groupby(v.fxday).first(), lm.groupby(v.fxday).last()
    s = -1 if pair in FLIP else 1
    rets[pair] = s * (last - first)
    hour[pair] = (lm, s)
    print(pair, "ready", flush=True)
Rg = pd.DataFrame(ranges); Rt = pd.DataFrame(rets)
Ymean = Rg.mean(axis=1, skipna=True)[Rg.notna().sum(axis=1) >= 5]
W = Rt.mean(axis=1, skipna=True)[Rt.notna().sum(axis=1) >= 5]
days = Ymean.index
nxt = pd.Series(days[1:], index=days[:-1])                           # next valid FX day


def u_hour(t):
    vals = []
    for pair, (lm, s) in hour.items():
        a = lm.loc[:t].tail(5); b = lm.loc[:t + pd.Timedelta(minutes=60)].tail(5)
        if len(a) and len(b) and b.index[-1] > t:
            vals.append(s * (b.iloc[-1] - a.iloc[-1]))
    return np.mean(vals) if len(vals) >= 5 else np.nan


def dayvals(d):
    if d not in nxt.index:
        return None
    n = nxt[d]
    if (n - d).days > 4:
        return None
    return dict(Y_next=Ymean[n], Y_same=Ymean[d], N_next=float(hi_day.get(n, 0)), w=W.get(n, np.nan))


rng = np.random.default_rng(20261125)
rows = []
for d, t in ev.items():
    dv = dayvals(d)
    if dv is None:
        continue
    cands = [d + pd.Timedelta(weeks=k) for k in range(-8, 9) if k != 0]
    rng.shuffle(cands)
    ctl = []
    for c in cands:
        if len(ctl) == 6:
            break
        if c in speech_days or (c - pd.Timedelta(days=1)) in speech_days or c not in Ymean.index:
            continue
        cv = dayvals(c)
        if cv is not None:
            ctl.append(cv)
    if not ctl:
        continue
    C = pd.DataFrame(ctl).mean()
    rows.append(dict(fxday=d, year=d.year, u=u_hour(t), **dv, **{k + "_c": C[k] for k in ("Y_next", "Y_same", "N_next")}))
X = pd.DataFrame(rows)
X["dYn"] = X.Y_next - X.Y_next_c; X["dYs"] = X.Y_same - X.Y_same_c; X["dN"] = X.N_next - X.N_next_c
print(f"\nevent days with controls: {len(X)}")
m = sm.OLS(X.dYn, sm.add_constant(X[["dYs", "dN"]])).fit(cov_type="HC1")
b1, p1 = m.params["const"], m.pvalues["const"]
yr1 = {y: sm.OLS(g.dYn, sm.add_constant(g[["dYs", "dN"]])).fit().params["const"] for y, g in X.groupby("year") if len(g) >= 8}
dd = X.dropna(subset=["u", "w"])
r2 = stats.spearmanr(dd.u, dd.w)
yr2 = {y: stats.spearmanr(g.u, g.w).statistic for y, g in dd.groupby("year") if len(g) >= 8}
h = multipletests([p1, r2.pvalue], method="holm")[1]
s1 = np.sign(b1); s2 = np.sign(r2.statistic)
same1 = sum(np.sign(v) == s1 for v in yr1.values()); same2 = sum(np.sign(v) == s2 for v in yr2.values())
print(f"T1 next-day activity: constant {b1:+.3f} log (about {np.expm1(b1)*100:+.1f}%), slope same-day {m.params['dYs']:.2f}, slope next-day load {m.params['dN']:.3f} | p {p1:.4f} Holm {h[0]:.4f} | same sign {same1}/{len(yr1)} {({k: round(float(v), 3) for k, v in yr1.items()})}")
print(f"T2 speech-hour move vs next-day move: rho {r2.statistic:+.3f} (n {len(dd)}) | p {r2.pvalue:.4f} Holm {h[1]:.4f} | same sign {same2}/{len(yr2)} {({k: round(float(v), 3) for k, v in yr2.items()})}")
print("T1:", "PASS" if h[0] < .05 and same1 >= 4 else "FAIL", "| T2:", "PASS" if h[1] < .05 and same2 >= 4 else "FAIL")
X.to_csv(ROOT / "reports/phase4/FXI_9_cases.csv", index=False)
