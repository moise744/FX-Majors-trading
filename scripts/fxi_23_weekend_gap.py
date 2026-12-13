"""FXI-23 per reports/PREREG_FXI_23_WEEKEND_GAP.md. 2015-2020 by default. FX_PRICE_SOURCE=fxcm for the reproduction."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
NY = "America/New_York"
PAIRS = {"EURUSD": 1e-4, "USDJPY": 1e-2, "GBPUSD": 1e-4, "USDCHF": 1e-4, "USDCAD": 1e-4, "AUDUSD": 1e-4, "NZDUSD": 1e-4}
rng = np.random.default_rng(20261135)
res = []
for pair, pip in PAIRS.items():
    b = load_range(pair, f"{Y0}-01-01", f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    ok = v[v.valid]
    mid, bid, ask = ok.mid, ok.close, ok.close + ok.spread
    lm = np.log(mid)
    U = (lm.groupby(ok.fxday).max() - lm.groupby(ok.fxday).min()).rolling(20, min_periods=15).median().shift(1)

    def last_le(t):
        s = mid.loc[:t]; return (s.index[-1], s.iloc[-1]) if len(s) and (t - s.index[-1]) < pd.Timedelta(minutes=30) else (None, np.nan)

    def first_ge(t):
        s = mid.loc[t:]; return (s.index[0], s.iloc[0]) if len(s) and (s.index[0] - t) < pd.Timedelta(minutes=60) else (None, np.nan)

    W, Pl = [], []
    for fri in pd.date_range(f"{Y0}-01-01", f"{Y1}-12-31", freq="W-FRI"):
        tf = pd.Timestamp(f"{fri:%Y-%m-%d} 16:50").tz_localize(NY).tz_convert("UTC")
        ts_ = pd.Timestamp(f"{fri + pd.Timedelta(days=2):%Y-%m-%d} 17:10").tz_localize(NY).tz_convert("UTC")
        tm = pd.Timestamp(f"{fri + pd.Timedelta(days=3):%Y-%m-%d} 12:00").tz_localize(NY).tz_convert("UTC")
        if tm >= END:
            continue
        _, pf = last_le(tf); t0, po = first_ge(ts_); _, pm = last_le(tm)
        if not (np.isfinite(pf) and np.isfinite(po) and np.isfinite(pm)):
            continue
        gap, r = np.log(po / pf), np.log(pm / po)
        u = U.get(pd.Timestamp(fri.date()), np.nan)
        notable = np.isfinite(u) and abs(gap) >= 0.15 * u
        fill, pips = np.nan, np.nan
        if notable:
            path = mid.loc[t0:tm]
            fill = float(((path <= pf).any()) if gap > 0 else ((path >= pf).any()))
            if gap > 0:   # fade: sell at bid, target Friday close (buy back at ask when ask <= pf), else exit at Monday 12:00 ask
                e = bid.get(t0); hit = ask.loc[t0:tm][ask.loc[t0:tm] <= pf]
                x = pf if len(hit) else ask.loc[:tm].iloc[-1]; pips = (e - x) / pip
            else:
                e = ask.get(t0); hit = bid.loc[t0:tm][bid.loc[t0:tm] >= pf]
                x = pf if len(hit) else bid.loc[:tm].iloc[-1]; pips = (x - e) / pip
        W.append(dict(week=fri, year=fri.year, gap=gap, r=r, notable=notable, fill=fill, pips=pips))
        for k in (4, 5, 6):   # placebo: the Tue/Wed/Thu 17:00 rollover of the following week
            d = fri + pd.Timedelta(days=k)
            a = pd.Timestamp(f"{d:%Y-%m-%d} 16:50").tz_localize(NY).tz_convert("UTC"); c = pd.Timestamp(f"{d:%Y-%m-%d} 17:10").tz_localize(NY).tz_convert("UTC")
            e_ = pd.Timestamp(f"{d + pd.Timedelta(days=1):%Y-%m-%d} 12:00").tz_localize(NY).tz_convert("UTC")
            if e_ >= END:
                continue
            _, q1 = last_le(a); _, q2 = first_ge(c); _, q3 = last_le(e_)
            if np.isfinite(q1) and np.isfinite(q2) and np.isfinite(q3):
                g_ = np.log(q2 / q1); uu = U.get(pd.Timestamp(d.date()), np.nan)
                path = mid.loc[c:e_]
                fl = float(((path <= q1).any()) if g_ > 0 else ((path >= q1).any())) if np.isfinite(uu) and abs(g_) >= 0.15 * uu else np.nan
                Pl.append(dict(week=fri, gap=g_, r=np.log(q3 / q2), fill=fl))
    Wd, Pd = pd.DataFrame(W), pd.DataFrame(Pl)
    rw = stats.spearmanr(Wd.gap, Wd.r).statistic; rp = stats.spearmanr(Pd.gap, Pd.r).statistic
    pw = stats.spearmanr(Wd.gap, Wd.r).pvalue; pw = pw / 2 if rw < 0 else 1 - pw / 2
    weeks = Wd.week.unique(); boot = []
    for _ in range(2000):
        sel = rng.choice(weeks, len(weeks))
        a_ = pd.concat([Wd[Wd.week == w] for w in sel[:0]]) if False else None
        ii = rng.integers(0, len(Wd), len(Wd)); jj = rng.integers(0, len(Pd), len(Pd))
        boot.append(stats.spearmanr(Wd.gap.values[ii], Wd.r.values[ii]).statistic - stats.spearmanr(Pd.gap.values[jj], Pd.r.values[jj]).statistic)
    pdiff = float(np.mean(np.array(boot) >= 0))
    yr = {y: stats.spearmanr(g.gap, g.r).statistic for y, g in Wd.groupby("year")}
    N = Wd[Wd.notable]
    res.append(dict(pair=pair, n=len(Wd), rho=rw, rho_placebo=rp, p=max(pw, pdiff), neg_years=sum(x < 0 for x in yr.values()),
                    gate=sum(yr.get(y, 0) for y in sorted(yr)[-2:]), notable=len(N), fill=N.fill.mean(), fill_placebo=Pd.fill.mean(),
                    pips=N.pips.mean(), win=(N.pips > 0).mean(), by_year={k: round(float(x), 2) for k, x in yr.items()}))
    print(pair, "done", flush=True)
R = pd.DataFrame(res); R["holm"] = multipletests(R.p, method="holm")[1]
R["pass"] = (R.holm < .05) & (R.neg_years >= 4) & (R.gate < 0)
pd.set_option("display.width", 230)
print(f"source {SRC}, years {Y0}-{Y1}")
print(R[["pair", "n", "rho", "rho_placebo", "p", "holm", "neg_years", "gate", "pass", "notable", "fill", "fill_placebo", "pips", "win"]].round(3).to_string(index=False))
for r in R.itertuples():
    print(f"   {r.pair} weekend rho by year: {r.by_year}")
print(f"FAMILY: {int(R['pass'].sum())}/7 pairs pass -> {'SUPPORTED' if R['pass'].sum() >= 4 else 'NOT SUPPORTED'}")
R.drop(columns=["by_year"]).to_csv(ROOT / f"reports/phase4/FXI_23_{SRC}_{Y0}_{Y1}.csv", index=False)
