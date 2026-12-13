"""FXI-14 per reports/PREREG_FXI_14_US_SURPRISES_GOLD.md. Discovery 2015-2020 ONLY (asserted)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.gold_corpus import load_gold
from engine.info.surprise import surprises
from engine.movements import detector as D

END = pd.Timestamp("2021-01-01", tz="UTC")
M = pd.Timedelta(minutes=1)
a = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet")
f = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
x = surprises(a, f)
x["t"] = pd.to_datetime(x.first_known, utc=True)
x = x[(x.t >= "2015-01-01") & (x.t < END - pd.Timedelta(hours=2))]
grp = {"jobs": ["Nonfarm Payrolls", "Private Nonfarm Payrolls", "ADP Nonfarm Employment Change", "Unemployment Rate", "Average Hourly Earnings (MoM)", "Initial Jobless Claims", "Continuing Jobless Claims"],
       "inflation": ["CPI (MoM)", "Core CPI (MoM)", "Core CPI (YoY)", "PPI (MoM)", "Core PPI (MoM)", "Core PCE Price Index (MoM)"]}
x["group"] = x.series.map({s: g for g, ss in grp.items() for s in ss}).fillna("activity")
ev = x.groupby("t").agg(S=("usd_z", "mean"), group=("group", lambda s: s.mode().iloc[0]), n=("series", "size"))

g = load_gold("2015-01-01", "2020-12-31"); assert g.index.max() < END
v = D.prepare(g)
full = pd.date_range(v.index.min(), v.index.max(), freq="1min")
mid = v.mid.where(v.valid).reindex(full).ffill(limit=4)
bid = v.close.where(v.valid).reindex(full).ffill(limit=4)
ask = (v.close + v.spread).where(v.valid).reindex(full).ffill(limit=4)
lm = np.log(mid)
rows = []
for t, r in ev.iterrows():
    t0 = t.floor("min")
    p0, p5, p65 = lm.get(t0 - M, np.nan), lm.get(t0 + 5 * M, np.nan), lm.get(t0 + 65 * M, np.nan)
    side = -np.sign(r.S) if abs(r.S) >= 0.5 else 0      # sell gold on a USD-positive surprise
    pnl = np.nan
    if side == 1:
        pnl = bid.get(t0 + 65 * M, np.nan) - ask.get(t0 + 5 * M, np.nan)
    elif side == -1:
        pnl = bid.get(t0 + 5 * M, np.nan) - ask.get(t0 + 65 * M, np.nan)
    rows.append(dict(t=t, year=t.year, S=r.S, group=r.group, n=r.n, g0=p5 - p0, g1=p65 - p5, side=side, pnl=pnl, px=mid.get(t0 + 5 * M, np.nan)))
X = pd.DataFrame(rows).dropna(subset=["g0", "g1"])
c0 = stats.spearmanr(X.S, X.g0)
print(f"events {len(X)}; C0 positive control (immediate 5-min reaction): rho {c0.statistic:+.3f}, p {c0.pvalue:.2e} -> {'HOLDS' if c0.statistic < 0 and c0.pvalue < .001 else 'FAILS: STUDY INVALID'}")
r1 = stats.spearmanr(X.S, X.g1); p1 = r1.pvalue / 2 if r1.statistic < 0 else 1 - r1.pvalue / 2
yr1 = {y: stats.spearmanr(d.S, d.g1).statistic for y, d in X.groupby("year") if len(d) >= 8}
T = X[(X.side != 0)].dropna(subset=["pnl"])
t2 = stats.ttest_1samp(T.pnl, 0, alternative="greater")
yr2 = T.groupby("year").pnl.mean()
h = multipletests([p1, t2.pvalue], method="holm")[1]
neg1, pos2 = sum(v_ < 0 for v_ in yr1.values()), int((yr2 > 0).sum())
print(f"T1 surprise vs gold t+5 -> t+65: rho {r1.statistic:+.3f} (n {len(X)}) | p {p1:.4f} Holm {h[0]:.4f} | years negative {neg1}/{len(yr1)} {({k: round(float(v_), 3) for k, v_ in yr1.items()})}")
print(f"T2 trade (|S| >= 0.5, against the surprise, t+5 -> t+65, real spread): n {len(T)}, mean ${T.pnl.mean():+.3f}/oz (= ${T.pnl.mean()*100:+.1f} per 100 oz; {(T.pnl / T.px).mean()*1e4:+.2f} bp), win {(T.pnl > 0).mean():.0%} | p {t2.pvalue:.4f} Holm {h[1]:.4f} | years + {pos2}/{len(yr2)} {yr2.round(2).to_dict()}")
ok1 = h[0] < .05 and neg1 >= 4 and c0.statistic < 0; ok2 = h[1] < .05 and pos2 >= 4 and c0.statistic < 0
print("T1:", "PASS" if ok1 else "FAIL", "| T2:", "PASS" if ok2 else "FAIL")
print(f"reported: first move vs the rest rho(g0, g1) {stats.spearmanr(X.g0, X.g1).statistic:+.3f} (negative = reversal)")
for gname, d in X.groupby("group"):
    print(f"   {gname:9s} n {len(d):4d}: immediate rho {stats.spearmanr(d.S, d.g0).statistic:+.3f}, tradable rho {stats.spearmanr(d.S, d.g1).statistic:+.3f}")
X.to_csv(ROOT / "reports/phase4/FXI_14_cases.csv", index=False)
