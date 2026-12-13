"""FXI-13 per reports/PREREG_FXI_13_FED_SPEECHES_GOLD.md. Discovery 2015-2020 ONLY (asserted)."""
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
from engine.info.fedtone import score
from engine.movements import detector as D
from engine.movements.burstvol import causal_slot_median, ranges_at

NY = "America/New_York"
END = pd.Timestamp("2021-01-01", tz="UTC")
MIN = 60 * 10**9
FLIP = {"EURUSD", "GBPUSD", "AUDUSD", "NZDUSD"}

I = pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet"); I = I[I.ok].copy()
I["first_known"] = pd.to_datetime(I.first_known, utc=True)
sc = pd.DataFrame([score(open(ROOT / p, encoding="utf-8").read()) for p in I.path], index=I.index)
I = pd.concat([I, sc], axis=1).sort_values("first_known").reset_index(drop=True)
I["policy"] = I.P >= 10
pol = I[I.policy]
I["dS"] = np.nan
I.loc[pol.index, "dS"] = pol.S - pol.S.shift(1).rolling(10, min_periods=10).mean()
I["chair"] = I["rank"].isin(["Chair", "Chairman"])
spk = np.sort(pd.DatetimeIndex(I.first_known).asi8)

E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id", how="left"); assert A.importance.notna().all()
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
sch = np.sort(pd.DatetimeIndex(pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True),
                                          pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)])).asi8)


def near(arr, t_ns, b, a):
    p = np.searchsorted(arr, t_ns - b * MIN)
    return p < len(arr) and arr[p] <= t_ns + a * MIN


g = load_gold("2015-01-01", "2020-12-31")
assert g.index.max() < END
v = D.prepare(g)
mid = v.mid.where(v.valid)
full = mid.reindex(pd.date_range(mid.index.min(), mid.index.max(), freq="1min"))
mx, mn = full.rolling(60, min_periods=1).max(), full.rolling(60, min_periods=1).min()
cnt = full.notna().astype(float).rolling(60, min_periods=1).sum()
lfull = np.log(full).ffill(limit=4)
grid = pd.date_range("2015-01-01", "2020-12-31 23:45", freq="15min", tz="UTC")
Gr = ranges_at(mid.dropna(), grid, h=60)
ef = causal_slot_median(Gr.fwd_range.where((Gr.fwd_n >= 50) & (Gr.fwd_range > 0)))
eb = causal_slot_median(Gr.bwd_range.where((Gr.bwd_n >= 50) & (Gr.bwd_range > 0)))
# USD index return (FXI-7 construction) for the reported gold-vs-dollar comparison
usd = []
for pair in ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]:
    b_ = load_range(pair, "2015-01-01", "2020-12-31"); b_ = b_[~b_.index.duplicated()]
    vv = D.prepare(b_); s = np.log(vv.mid.where(vv.valid))
    usd.append((-1 if pair in FLIP else 1) * s.rename(pair))
U = pd.concat(usd, axis=1).reindex(full.index).ffill(limit=4)
print("prices ready", flush=True)


def measures(t):
    tf, tb, q = t + pd.Timedelta(minutes=60), t - pd.Timedelta(minutes=1), t.floor("15min")
    if cnt.get(tf, 0) < 50 or cnt.get(tb, 0) < 50:
        return None
    fr, br = mx.get(tf) - mn.get(tf), mx.get(tb) - mn.get(tb)
    e_f, e_b = ef.get(q, np.nan), eb.get(q, np.nan)
    if not (fr > 0 and br > 0 and e_f > 0 and e_b > 0):
        return None
    ret = lfull.get(tf, np.nan) - lfull.get(t, np.nan)
    ur = (U.loc[tf] - U.loc[t]).mean() if t in U.index and tf in U.index else np.nan
    return dict(Y=np.log(fr / e_f), V=np.log(br / e_b), g=ret, usd=ur)


rng = np.random.default_rng(20261132)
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
    cands = [(loc + pd.Timedelta(weeks=k)).tz_convert("UTC") for k in range(-8, 9) if k != 0]
    rng.shuffle(cands)
    got = 0
    for c in cands:
        if got == 6:
            break
        if c < pd.Timestamp("2015-01-01", tz="UTC") or c + pd.Timedelta(minutes=60) >= END or near(spk, c.value, 120, 120) or near(sch, c.value, 120, 60):
            continue
        mc = measures(c)
        if mc is not None:
            ctl.append(dict(i=x.Index, Y=mc["Y"], V=mc["V"])); got += 1
S = pd.DataFrame(rows).set_index("i")
C = pd.DataFrame(ctl).groupby("i").mean()
X = I.join(S, how="inner").join(C, rsuffix="_c", how="inner")
X["year"] = X.first_known.dt.tz_convert(NY).dt.year
X["dY"], X["dV"] = X.Y - X.Y_c, X.V - X.V_c
X = X.dropna(subset=["dY", "dV"])


def const(df):
    m = sm.OLS(df.dY, sm.add_constant(df.dV)).fit(cov_type="HC1")
    return m.params["const"], stats.norm.sf(m.params["const"] / m.bse["const"]), m


pr = X[X.policy]
b, p1, m1 = const(pr)
yr1 = {y: const(d)[0] for y, d in pr.groupby("year") if len(d) >= 8}
dd = pr.dropna(subset=["dS", "g"])
r2 = stats.spearmanr(dd.dS, dd.g)
p2 = r2.pvalue / 2 if r2.statistic < 0 else 1 - r2.pvalue / 2
yr2 = {y: stats.spearmanr(d.dS, d.g).statistic for y, d in dd.groupby("year") if len(d) >= 8}
h = multipletests([p1, p2], method="holm")[1]
lo = X[~X.policy]
f1 = const(lo)[0] if len(lo) >= 10 else np.nan
pos1 = sum(v_ > 0 for v_ in yr1.values()); neg2 = sum(v_ < 0 for v_ in yr2.values())
print(f"speeches with measures and controls: {len(X)} (policy {len(pr)}, low-content {len(lo)}, Chair policy {int(pr.chair.sum())})")
print(f"T1 gold activity after policy speeches: {np.expm1(b)*100:+.1f}% (log {b:+.3f}; slope dV {m1.params['dV']:.2f}) n {len(pr)} | p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/{len(yr1)} {({k: round(float(v_), 3) for k, v_ in yr1.items()})}")
print(f"T2 tone change vs gold return (predicted negative): rho {r2.statistic:+.3f} n {len(dd)} | p {p2:.4f} Holm {h[1]:.4f} | years negative {neg2}/{len(yr2)} {({k: round(float(v_), 3) for k, v_ in yr2.items()})}")
print(f"F1 low-content: {np.expm1(f1)*100:+.1f}% | not policy-specific: {bool(f1 >= b)}")
res = pr.dY - m1.params["dV"] * pr.dV
print(f"reported: Chair {np.expm1(res[pr.chair].mean())*100:+.1f}% (n {int(pr.chair.sum())}) vs others {np.expm1(res[~pr.chair].mean())*100:+.1f}%; "
      f"gold return vs USD-index return at speeches rho {stats.spearmanr(pr.g, pr.usd, nan_policy='omit').statistic:+.3f}")
ok1 = h[0] < .05 and (pos1 >= 4 if len(yr1) >= 4 else pos1 == len(yr1)) and not f1 >= b
ok2 = h[1] < .05 and (neg2 >= 4 if len(yr2) >= 4 else neg2 == len(yr2)) and not f1 >= b
print("T1:", "PASS" if ok1 else "FAIL", "| T2:", "PASS" if ok2 else "FAIL")
X.drop(columns=["path"]).to_csv(ROOT / "reports/phase4/FXI_13_cases.csv", index=False)
