"""HV-FAMILY-v2 per reports/PREREG_HV_FAMILY_V2.md: R1 core PCE (Cleveland nowcast), R2 GDP advance (GDPNow), R3 payrolls
(ADP surprise). Discovery releases 2015-2020 only."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.info.items import load
from engine.pit import release_first_known
from engine.usd_index import Mids

it = load(["us_calendar_consensus", "us_calendar_actual", "us_gdpnow"])
cal = lambda name, kind: it[(it.source == name) & (it.kind == kind)].set_index("period")


def pairs(name):
    a, c = cal(name, "first_print"), cal(name, "consensus")
    j = a[["value", "first_known"]].join(c[["value"]], rsuffix="_cons", how="inner")
    return j.rename(columns={"value": "actual", "value_cons": "cons"})


# R1: Cleveland Fed core PCE nowcast, parsed from the same raw snapshot as the CPI nowcasts (date-only, 16:15 ET)
J = json.load(open("../MNQ-Futures-trading/data/prerelease/cleveland_nowcast/nowcast_month_2026-10-02.json"))
rows = []
for ch in J:
    ty, tm = map(int, ch["chart"]["subcaption"].split("-"))
    cats = [x for x in ch["categories"][0]["category"] if not x.get("vline")]
    for s in ch["dataset"]:
        if s["seriesname"] != "Core PCE Inflation":
            continue
        for x, e in zip(cats, s["data"]):
            if e.get("value") in (None, ""):
                continue
            m, d = map(int, x["label"].split("/"))
            rows.append(dict(day=pd.Timestamp(ty + (1 if m < tm else 0), m, d), target=f"{ty}-{tm:02d}", value=float(e["value"])))
PCE = pd.DataFrame(rows)
PCE["fk"] = release_first_known(PCE.day, "16:15", tz="America/New_York").reset_index(drop=True)
out = []
for day, r in pairs("CAL Core PCE Price Index (MoM)").iterrows():
    ref = str(pd.Period(day, "M") - 1)
    v = PCE[(PCE.target == ref) & (PCE.fk < r.first_known)].sort_values("fk")
    if len(v):
        out.append(dict(series="R1 core PCE", release=r.first_known, view=v.value.iloc[-1], cons=r.cons, actual=r.actual, thr=0.05))
assert all(pd.Period(str(pd.Period(d, "M") - 1), "M") < pd.Period(d, "M") for d in pairs("CAL Core PCE Price Index (MoM)").index[:3])

# R2: GDP advance estimate vs GDPNow (latest nowcast for the quarter before the release)
gn = it[it.source == "US GDPNow"]
for q in (1, 2, 3, 4):
    p = pairs(f"CAL GDP (QoQ)  (Q{q})")
    for day, r in p.iterrows():
        d = pd.Timestamp(day)
        qend = pd.Period(d, "Q") - 1                                     # the quarter just ended
        if qend.quarter != q:
            continue                                                     # second and third estimates come a quarter later
        first = min(pd.Timestamp(x) for x in p.index if pd.Period(pd.Timestamp(x), "Q") - 1 == qend)
        if d != first:
            continue                                                     # only the advance (first) estimate
        v = gn[(gn.period == str(qend.end_time.date())) & (gn.first_known < r.first_known)].sort_values("first_known")
        if len(v):
            out.append(dict(series="R2 GDP advance", release=r.first_known, view=v.value.iloc[-1], cons=r.cons, actual=r.actual, thr=0.3))

# R3: payrolls surprise vs the ADP surprise released in the 7 days before
adp = pairs("CAL ADP Nonfarm Employment Change")
for day, r in pairs("CAL Nonfarm Payrolls").iterrows():
    a = adp[(adp.first_known < r.first_known) & (adp.first_known > r.first_known - pd.Timedelta(days=7))]
    if len(a):
        a = a.sort_values("first_known").iloc[-1]
        out.append(dict(series="R3 payrolls", release=r.first_known, view=r.cons + (a.actual - a.cons), cons=r.cons, actual=r.actual, thr=25000))

X = pd.DataFrame(out)
X = X[(X.release >= "2015-01-01") & (X.release < "2021-01-01")].sort_values("release").reset_index(drop=True)
assert X.release.max() < pd.Timestamp("2021-01-01", tz="UTC")
mids = Mids("2015-01-01", "2020-12-31")
X["usd"] = [mids.usd_ret(t - pd.Timedelta(minutes=1), t + pd.Timedelta(minutes=5)) for t in X.release]
X.to_csv("reports/hv_family_v2_releases.csv", index=False)
ps, labels, yok = [], [], []
for name, g in X.groupby("series"):
    d, s = g.view - g.cons, g.actual - g.cons
    print(f"\n== {name}: {len(g)} releases ({g.release.min():%Y-%m} -> {g.release.max():%Y-%m}) | MAE view {(g.actual - g.view).abs().mean():.3g} vs consensus {s.abs().mean():.3g}")
    m = (d.abs() >= g.thr) & (s != 0)
    hit = np.sign(d[m]) == np.sign(s[m])
    b = stats.binomtest(int(hit.sum()), int(m.sum()), 0.5, alternative="greater") if m.sum() else None
    yr = pd.Series(hit.values, index=g[m].release.dt.year).groupby(level=0).mean()
    ps.append(b.pvalue if b else 1.0); labels.append(f"H1 {name}"); yok.append(int((yr > 0.5).sum()))
    print(f"   H1 surprise on the view's side: {hit.mean():.1%} of {int(m.sum())} | p {ps[-1]:.4f} | by year {yr.round(2).to_dict()}")
    rho = stats.spearmanr(d, s); p2 = rho.pvalue / 2 if rho.correlation > 0 else 1 - rho.pvalue / 2
    yr2 = g.assign(d=d, s=s).groupby(g.release.dt.year).apply(lambda q: stats.spearmanr(q.d, q.s).correlation if len(q) > 2 else np.nan)
    ps.append(p2); labels.append(f"H2 {name}"); yok.append(int((yr2 > 0).sum()))
    print(f"   H2 Spearman {rho.correlation:+.3f} | p {p2:.4f} | by year {yr2.round(2).to_dict()}")
    u = g.usd[m]; ok = u.notna() & (u != 0)
    h3 = np.sign(d[m][ok]) == np.sign(u[ok])
    b3 = stats.binomtest(int(h3.sum()), int(ok.sum()), 0.5, alternative="greater") if ok.sum() else None
    yr3 = pd.Series(h3.values, index=g[m][ok].release.dt.year).groupby(level=0).mean()
    ps.append(b3.pvalue if b3 else 1.0); labels.append(f"H3 {name}"); yok.append(int((yr3 > 0.5).sum()))
    print(f"   H3 USD 08:29->08:35 the view's way: {h3.mean():.1%} of {int(ok.sum())} | p {ps[-1]:.4f}")
    big = (d.abs() >= 2 * g.thr) & (s != 0)
    if big.sum():
        print(f"   dose: disagreement >= 2x threshold: hit {(np.sign(d[big]) == np.sign(s[big])).mean():.1%} of {int(big.sum())}")
h = multipletests(ps, method="holm")[1]
print("\nHolm:", dict(zip(labels, np.round(h, 4))))
print("PASS:", [l for l, hh, y in zip(labels, h, yok) if hh < .05 and y >= 4] or "none")
