"""HV-CPI-v1 per reports/PREREG_HV_CPI_V1.md. Discovery releases 2015-2020 only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.info.items import load
from engine.usd_index import Mids

it = load(["us_cleveland_nowcast", "us_calendar_consensus", "us_calendar_actual"])
SER = {"headline": ("CAL CPI (MoM)", "US CPI m/m nowcast"), "core": ("CAL Core CPI (MoM)", "US core CPI m/m nowcast")}
rows = []
for name, (cal, nc) in SER.items():
    act = it[(it.source == cal) & (it.kind == "first_print")].set_index("period")
    con = it[(it.source == cal) & (it.kind == "consensus")].set_index("period")
    now = it[it.source == nc]
    for day, a in act.iterrows():
        if day not in con.index:
            continue
        rel = a.first_known
        ref = str(pd.Period(day, "M") - 1)                                         # CPI released in month m reports month m-1
        n = now[(now.period == ref) & (now.first_known < rel)]
        if n.empty:
            continue
        rows.append(dict(series=name, release=rel, ref=ref, actual=a.value, cons=con.loc[day].value, hv_raw=n.sort_values("first_known").value.iloc[-1]))
X = pd.DataFrame(rows).sort_values(["series", "release"]).reset_index(drop=True)
X["err_raw"] = X.actual - X.hv_raw
X["bias"] = X.groupby("series").err_raw.transform(lambda s: s.rolling(24, min_periods=12).mean().shift(1))
X["hv_adj"] = X.hv_raw + X.bias
X["last"] = X.groupby("series").actual.shift(1)
X = X[(X.release >= "2015-01-01") & (X.release < "2021-01-01")].dropna(subset=["hv_adj"])
assert X.release.max() < pd.Timestamp("2021-01-01", tz="UTC")

# boundary checks: reference month and timing
# strict check (an earlier version used the release month itself as the reference month; caught before any interpretation)
assert all(pd.Period(r, "M") == pd.Period(t.tz_convert("America/New_York").date(), "M") - 1 for r, t in zip(X.ref, X.release)), "ref must be the month before the release"
assert str(pd.Period("2016-01-20", "M") - 1) == "2015-12"
print(f"releases scored: headline {int((X.series == 'headline').sum())}, core {int((X.series == 'core').sum())}  ({X.release.min():%Y-%m} -> {X.release.max():%Y-%m})")

mids = Mids("2015-01-01", "2020-12-31")
X["usd"] = [mids.usd_ret(t - pd.Timedelta(minutes=1), t + pd.Timedelta(minutes=5)) for t in X.release]
ps, labels, yrs_ok = [], [], []
for name, g in X.groupby("series"):
    print(f"\n== {name} CPI m/m")
    for col in ("hv_raw", "hv_adj", "cons", "last"):
        print(f"   MAE {col:7s} {(g.actual - g[col]).abs().mean():.3f}")
    d = g.hv_adj - g.cons; s = g.actual - g.cons
    m = (d.abs() >= 0.05) & (s != 0)
    hit = np.sign(d[m]) == np.sign(s[m])
    b = stats.binomtest(int(hit.sum()), int(m.sum()), 0.5, alternative="greater")
    yr = pd.Series(hit.values, index=g[m].release.dt.year).groupby(level=0).mean()
    ps.append(b.pvalue); labels.append(f"H1 {name}"); yrs_ok.append(int((yr > 0.5).sum()))
    print(f"   H1 view-vs-consensus sign = surprise sign: {hit.mean():.1%} of {int(m.sum())} | p {b.pvalue:.4f} | by year {yr.round(2).to_dict()}")
    rho = stats.spearmanr(d, s)
    p2 = rho.pvalue / 2 if rho.correlation > 0 else 1 - rho.pvalue / 2
    yr2 = g.assign(d=d, s=s).groupby(g.release.dt.year).apply(lambda q: stats.spearmanr(q.d, q.s).correlation)
    ps.append(p2); labels.append(f"H2 {name}"); yrs_ok.append(int((yr2 > 0).sum()))
    print(f"   H2 Spearman(view - cons, actual - cons) {rho.correlation:+.3f} | p {p2:.4f} | by year {yr2.round(2).to_dict()}")
    u = g.usd[m]; ok = u.notna() & (u != 0)
    hit3 = np.sign(d[m][ok]) == np.sign(u[ok])
    b3 = stats.binomtest(int(hit3.sum()), int(ok.sum()), 0.5, alternative="greater")
    yr3 = pd.Series(hit3.values, index=g[m][ok].release.dt.year).groupby(level=0).mean()
    ps.append(b3.pvalue); labels.append(f"H3 {name}"); yrs_ok.append(int((yr3 > 0.5).sum()))
    print(f"   H3 USD 08:29->08:35 moved the view's way: {hit3.mean():.1%} of {int(ok.sum())} | p {b3.pvalue:.4f} | by year {yr3.round(2).to_dict()}")
    big = d.abs() >= 0.10
    mb = big & (s != 0)
    if mb.sum():
        print(f"   dose: |view - cons| >= 0.10: hit {(np.sign(d[mb]) == np.sign(s[mb])).mean():.1%} of {int(mb.sum())}")
h = multipletests(ps, method="holm")[1]
print("\nHolm:", dict(zip(labels, np.round(h, 4))))
print("PASS:", [l for l, hh, y in zip(labels, h, yrs_ok) if hh < .05 and y >= 4] or "none")
X.to_csv("reports/hv_cpi_v1_releases.csv", index=False)
