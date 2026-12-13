"""FXI-80 per reports/PREREG_FXI_80_EUR_HOME_HOURS_2006_2014.md (EURUSD 2006-2014, validated 6.155)."""
from pathlib import Path
import holidays, numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]
B = "Europe/Berlin"; COMM = 0.61e-4
d = pd.concat([pd.read_csv(ROOT / f"downloader/data/processed/eurusd_m1_{y}.csv") for y in range(2006, 2015)])
d.index = pd.to_datetime(d.timestamp, utc=True); d = d[~d.index.duplicated()].sort_index()
same = (d.close.diff() == 0) & (d.high == d.low); run = same.groupby((~same).cumsum()).transform("sum")
d = d[run < 30]                       # drop frozen runs (closed market)
mid = d.close + d.spread / 2
TH = holidays.financial_holidays("ECB", years=range(2006, 2015))
rows = []
for day in pd.bdate_range("2006-01-02", "2014-12-31"):
    t0 = pd.Timestamp(year=day.year, month=day.month, day=day.day, hour=9, tz=B).tz_convert("UTC")
    t1 = pd.Timestamp(year=day.year, month=day.month, day=day.day, hour=17, tz=B).tz_convert("UTC")
    i0, i1 = d.index.searchsorted(t0, "right") - 1, d.index.searchsorted(t1, "right") - 1
    if i0 < 0 or i1 <= i0 or t0 - d.index[i0] > pd.Timedelta("15min") or t1 - d.index[i1] > pd.Timedelta("15min"):
        continue
    r = np.log(mid.iloc[i1] / mid.iloc[i0])
    bid0 = d.close.iloc[i0]; ask1 = d.close.iloc[i1] + d.spread.iloc[i1]
    tr = (bid0 - ask1) / bid0 - COMM
    rows.append(dict(d=day, year=day.year, hol=day.date() in TH, r=r * 1e4, trade=tr * 1e4))
X = pd.DataFrame(rows); X.to_csv(ROOT / "reports/phase4/FXI_80_days.csv", index=False)
o, h = X[~X.hol], X[X.hol]
m = sm.OLS(o.r.values, np.ones(len(o))).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
p1 = stats.norm.cdf(m.tvalues[0]); yr = o.groupby("year").r.mean()
p2 = stats.ttest_ind(h.r, o.r, equal_var=False, alternative="greater").pvalue
print(f"days {len(X)} (ordinary {len(o)}, TARGET holidays {len(h)})")
print(f"T1 ordinary 09:00->17:00 Berlin: {o.r.mean():+.2f} bp/day, NW t {m.tvalues[0]:+.2f}, one-sided p {p1:.4f}; negative years {(yr<0).sum()}/9 -> {'PASS' if p1<.05 and (yr<0).sum()>=6 else 'FAIL'}")
print("  by year:", yr.round(2).to_dict())
print(f"T2 TARGET holidays {h.r.mean():+.2f} bp vs ordinary {o.r.mean():+.2f}: Welch p {p2:.4f} -> {'PASS' if p2<.10 else 'FAIL'}")
print("  holidays by name/date:", h[["d","r"]].assign(d=h.d.dt.date).round(1).values.tolist())
print(f"trade (sell 09:00 bid, buy 17:00 ask, commission) ordinary days: {o.trade.mean():+.2f} bp/day, win {(o.trade>0).mean():.0%}; by year {o.groupby('year').trade.mean().round(2).to_dict()}")
