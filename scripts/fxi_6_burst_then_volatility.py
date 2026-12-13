"""FXI-6 per reports/PREREG_FXI_6_BURST_THEN_VOLATILITY.md. Discovery 2015-2020 ONLY (asserted)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.movements import detector as D
from engine.movements import news as N
from engine.movements.burstvol import causal_slot_median, fresh_bursts, ranges_at

assert (ROOT / "data/gdelt/COMPLETE.json").exists()
PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
G = ROOT / "data/gdelt"
agg = pd.concat([pd.read_parquet(p) for p in sorted(G.glob("agg_*.parquet"))], ignore_index=True)
done = pd.to_datetime(pd.Series([l.strip() for l in (G / "processed.txt").read_text().splitlines() if len(l.strip()) == 14]),
                      format="%Y%m%d%H%M%S", utc=True).drop_duplicates()
T = N.intensity_table(agg, pd.DatetimeIndex(done))
T = T[(T.first_known >= "2015-03-20") & (T.first_known < "2021-01-01")]

# scheduled items (first prints and decisions) for T2
items = pd.concat([pd.read_parquet(p, columns=["kind", "region", "first_known"]) for p in sorted((ROOT / "data/items").glob("*.parquet"))])
items = items[items.kind.isin(["first_print", "decision"])]
items["first_known"] = pd.to_datetime(items.first_known, utc=True)

rows, res = [], []
for pair in PAIRS:
    regs = N.REGIONS[pair[:3]] + N.REGIONS[pair[3:]]
    x = T[T.region.isin(regs)]
    burst = (x.assign(b=x.I >= N.BURST).groupby("first_known").b.any()).sort_index()
    E = fresh_bursts(burst)
    bars = load_range(pair, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
    v = D.prepare(bars)
    mid = v.mid.where(v.valid)
    t = pd.DatetimeIndex(E.index)
    R = ranges_at(mid, t)
    ok = (R.fwd_n >= 100) & (R.bwd_n >= 100) & (t + pd.Timedelta(minutes=120) < pd.Timestamp("2021-01-01", tz="UTC"))
    R = R[ok]
    R["exp_f"] = causal_slot_median(R.fwd_range.where(R.fwd_range > 0))
    R["exp_b"] = causal_slot_median(R.bwd_range.where(R.bwd_range > 0))
    R = R[(R.fwd_range > 0) & (R.bwd_range > 0) & (R.exp_f > 0) & (R.exp_b > 0)]
    d = pd.DataFrame({"Y": np.log(R.fwd_range / R.exp_f), "V": np.log(R.bwd_range / R.exp_b),
                      "E": E.reindex(R.index).astype(int).to_numpy()}, index=R.index)
    d["E_pl"] = E.reindex(R.index - pd.Timedelta(hours=24)).to_numpy()
    ny = d.index.tz_convert("America/New_York")
    d["tow"] = ny.dayofweek.astype(str) + "_" + ny.hour.astype(str)
    d["fxday"] = D.fx_day(d.index).values
    d["year"] = ny.year
    sch = np.sort(pd.DatetimeIndex(items[items.region.isin(regs)].first_known).asi8)
    ti = d.index.asi8
    pos = np.searchsorted(sch, ti)
    near = np.zeros(len(d), bool)
    for k in (pos - 1, pos):
        kk = np.clip(k, 0, len(sch) - 1)
        near |= np.abs(sch[kk] - ti) <= 120 * 60 * 10**9
    d["sched"] = near
    def fit(df, e="E"):
        m = smf.ols(f"Y ~ {e} + V + C(tow)", data=df).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df.fxday)[0]})
        return m.params[e], m.bse[e], m.params["V"]
    b1, s1, g = fit(d)
    b2, s2, _ = fit(d[~d.sched])
    dp = d.dropna(subset=["E_pl"]).copy(); dp["E_pl"] = dp.E_pl.astype(int)
    b3, s3, _ = fit(dp, "E_pl")
    yb = {y: fit(dd)[0] for y, dd in d.groupby("year") if dd.E.sum() >= 30}
    yb2 = {y: fit(dd)[0] for y, dd in d[~d.sched].groupby("year") if dd.E.sum() >= 30}
    from scipy.stats import norm
    res.append(dict(pair=pair, n=len(d), events=int(d.E.sum()), events_unsched=int(d[~d.sched].E.sum()), gamma_V=round(g, 3),
                    b1=b1, p1=norm.sf(b1 / s1), yrs1=sum(b > 0 for b in yb.values()), b2=b2, p2=norm.sf(b2 / s2),
                    yrs2=sum(b > 0 for b in yb2.values()), b_placebo=b3, p_placebo=norm.sf(b3 / s3),
                    by_year={k: round(float(np.expm1(b)) * 100, 1) for k, b in yb.items()}))
    print(pair, "done", flush=True)

Rz = pd.DataFrame(res)
Rz["h1"] = multipletests(Rz.p1, method="holm")[1]
Rz["h2"] = multipletests(Rz.p2, method="holm")[1]
Rz["pass1"] = (Rz.h1 < .05) & (Rz.yrs1 >= 4)
Rz["pass2"] = (Rz.h2 < .05) & (Rz.yrs2 >= 4)
Rz["falsified"] = Rz.b_placebo >= 0.5 * Rz.b1
for c in ("b1", "b2", "b_placebo"):
    Rz[c + "_%"] = (np.expm1(Rz[c]) * 100).round(2)
pd.set_option("display.width", 250)
print(Rz[["pair", "n", "events", "events_unsched", "gamma_V", "b1_%", "h1", "yrs1", "pass1", "b2_%", "h2", "yrs2", "pass2",
          "b_placebo_%", "falsified"]].round(4).to_string(index=False))
print("\nby year, extra range % after a fresh burst (T1):")
for r in Rz.itertuples():
    print(" ", r.pair, r.by_year)
n1, n2 = int(Rz.pass1.sum()), int(Rz.pass2.sum())
nf = int((Rz.pass1 & Rz.falsified).sum())
fam = n1 >= 4 and n2 >= 4 and nf <= 2
print(f"\nT1 passes {n1}/7, T2 passes {n2}/7, T1-passers falsified by placebo {nf} -> FAMILY {'PASS' if fam else 'FAIL'}")
Rz.drop(columns=["by_year"]).to_csv(ROOT / "reports/phase4/FXI_6_results.csv", index=False)
