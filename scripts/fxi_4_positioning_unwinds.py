"""FXI-4 per reports/PREREG_FXI_4_POSITIONING_UNWINDS.md. Discovery 2015-2020; EURUSD, GBPUSD, USDJPY."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.pit import cot_first_known

COT = Path("../MNQ-Futures-trading/data/cftc_cot")
FILES = {"EURUSD": ("eurusd_tff_weekly.csv", 1), "GBPUSD": ("gbpusd_tff_weekly.csv", 1), "USDJPY": ("usdjpy_tff_weekly.csv", -1)}
hol = USFederalHolidayCalendar().holidays("2009-01-01", "2027-12-31")
state = {}
for pair, (f, orient) in FILES.items():
    d = pd.read_csv(COT / f, parse_dates=["report_date"]).sort_values("report_date").reset_index(drop=True)
    d["c"] = orient * d.net_lev_position / d.open_interest
    d["pct"] = d.c.rolling(157, min_periods=105).apply(lambda w: (w[:-1] < w[-1]).mean() * 100, raw=True)   # vs previous 156
    fk = cot_first_known(d.report_date)
    week = d.report_date.dt.to_period("W-SAT")
    slip = week.map(lambda w: any(w.start_time <= h <= w.end_time for h in hol))      # holiday week: published Monday
    d["first_known"] = fk.reset_index(drop=True) + pd.to_timedelta(np.where(slip, 3, 0), unit="D")   # keep the time zone
    state[pair] = d.dropna(subset=["pct"])[["first_known", "pct", "report_date"]]
# boundary checks: Tuesday report -> Friday 15:30 ET; a holiday week slips 3 days; percentile uses only earlier reports
t = state["EURUSD"]
r = t[t.report_date == "2019-03-05"].iloc[0]
assert r.first_known == pd.Timestamp("2019-03-08 15:30", tz="America/New_York")
r = t[t.report_date == "2019-12-31"].iloc[0]                                            # New Year week
assert r.first_known == pd.Timestamp("2020-01-06 15:30", tz="America/New_York")
print("boundary OK: COT first-known (normal and holiday week)")


def pct_at(pair, t0):
    s = state[pair]
    k = s[s.first_known <= t0]
    return k.pct.iloc[-1] if len(k) else np.nan


M = pd.read_parquet("research/movements/catalogue.parquet")
M = M[(M.scale == "S2") & M.pair.isin(FILES)].copy()
C = pd.read_parquet("research/movements/controls_v2.parquet")
C = C[(C.scale == "S2") & C.pair.isin(FILES)].copy()
assert M.end.max() < pd.Timestamp("2021-01-01", tz="UTC")
M["pct"] = [pct_at(p, t) for p, t in zip(M.pair, M.start)]
C["pct"] = [pct_at(p, t) for p, t in zip(C.pair, C.start)]
ext = lambda x: ((x >= 90) | (x <= 10)).astype(float)
M["ext"], C["ext"] = ext(M.pct), ext(C.pct)
P = M.set_index("mv_id")[["ext", "pair"]].assign(year=M.set_index("mv_id").start.dt.year).join(C.groupby("mv_id").ext.mean().rename("ext_ctl"), how="inner")
d = P.ext - P.ext_ctl
p1 = stats.wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue if (d != 0).any() else 1.0
y1 = P.groupby("year").ext.mean() - P.groupby("year").ext_ctl.mean()
print(f"\nT1 extreme crowding at swing start: movements {P.ext.mean():.1%} vs controls {P.ext_ctl.mean():.1%} (n {len(P)}) | p {p1:.4f} | years + {int((y1 > 0).sum())}/6 {y1.round(3).to_dict()}")
E = M[M.ext == 1].copy()
crowd = np.where(E.pct >= 90, 1, -1)
against = (np.sign(E.sign.to_numpy()) == -crowd)
b = stats.binomtest(int(against.sum()), len(E), 0.5, alternative="greater")
y2 = pd.Series(against, index=E.start.dt.year).groupby(level=0).mean()
print(f"T2 swings AGAINST an extreme crowd: {against.mean():.1%} of {len(E)} | p {b.pvalue:.4f} | years >50% {int((y2 > 0.5).sum())}/6 {y2.round(2).to_dict()}")
N = M[(M.pct >= 30) & (M.pct <= 70)]
up_crowd = np.where(N.pct >= 50, 1, -1)
print(f"falsification, neutral positioning (30-70): against the (weak) crowd {(np.sign(N.sign) == -up_crowd).mean():.1%} of {len(N)}")
h = multipletests([p1, b.pvalue], method="holm")[1]
print("Holm:", np.round(h, 4), "| PASS:", [n for n, hh, yy in zip(["T1", "T2"], h, [(y1 > 0).sum(), (y2 > 0.5).sum()]) if hh < .05 and yy >= 4] or "none")
print("\nby pair, T2 against-crowd share:", {p: f"{(np.sign(g.sign) == -np.where(g.pct >= 90, 1, -1)).mean():.0%} of {len(g)}" for p, g in E.groupby("pair")})
