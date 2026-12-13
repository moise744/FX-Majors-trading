"""FXI-32 (V1 one-shot, follow NEWS shocks) per reports/PREREG_FXI_32_FOLLOW_NEWS_SHOCKS_V1.md; generated from FXI-31 code. FXI-31 per reports/PREREG_FXI_31_NEWS_VS_NO_NEWS_SHOCKS.md. FX_YEARS=2015-2020 by default; FX_PRICE_SOURCE=fxcm (FX only);
FX_COUNT_ONLY=1 prints shock counts without outcomes."""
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
from engine.gold_corpus import load_gold
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
COUNT_ONLY = os.environ.get("FX_COUNT_ONLY") == "1"
Y0, Y1 = os.environ.get("FX_YEARS", "2021-2023").split("-")
LOAD0 = f"{int(Y0) - 1}-10-01"   # warm-up for the 60-day slot sd (baseline only)
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
NY = "America/New_York"
INST = {"EURUSD": 7 / 10 / 1.15, "USDJPY": 0.7, "GBPUSD": 7 / 10 / 1.35, "AUDUSD": 7 / 10 / 0.75, "XAUUSD": None}   # commission in bp (approx.)
MIN = pd.Timedelta(minutes=1)

# scheduled news times
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id")
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
idx = [pd.read_parquet(ROOT / f"data/text/fed_speeches/{f}.parquet") for f in ("index", "index_2021_2023", "index_2024_2025") if (ROOT / f"data/text/fed_speeches/{f}.parquet").exists()]
SP = pd.concat(idx); SP = SP[SP.ok]
FOMC = np.sort(pd.DatetimeIndex(pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)).asi8)
NEWS = np.sort(pd.DatetimeIndex(pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True),
                                            pd.to_datetime(SP.first_known, utc=True)])).asi8)


def has_news(t):
    p = np.searchsorted(NEWS, (t - 45 * MIN).value)
    return p < len(NEWS) and NEWS[p] <= t.value


res, allX = [], []
for inst, comm in INST.items():
    if SRC == "fxcm" and inst == "XAUUSD":
        continue
    b = load_gold(LOAD0, f"{Y1}-12-31") if inst == "XAUUSD" else load_range(inst, LOAD0, f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    full = pd.date_range(v.index.min(), v.index.max(), freq="1min")
    ok = v.valid.reindex(full).fillna(False).astype(bool)
    mid = v.mid.reindex(full).where(ok).ffill(limit=4)
    bid = v.close.reindex(full).where(ok).ffill(limit=4); ask = (v.close + v.spread).reindex(full).where(ok).ffill(limit=4)
    lm = np.log(mid)
    grid = full[(full.minute % 15 == 0)]
    r30 = pd.Series(lm.reindex(grid).values - lm.reindex(grid - 30 * MIN).values, index=grid)
    ny = grid.tz_convert(NY)
    slot = pd.Series((ny.hour * 4 + ny.minute // 15).values, index=grid)
    day = pd.Series(D.fx_day(grid).values, index=grid)
    df = pd.DataFrame({"r30": r30, "slot": slot, "day": day}).dropna()
    sd = df.groupby("slot").r30.transform(lambda s: s.abs().pow(2).rolling(60, min_periods=40).mean().shift(1).pow(0.5))
    df["z"] = df.r30 / sd
    cand = df[(df.z.abs() >= 3) & (df.index >= pd.Timestamp(f"{Y0}-01-01", tz="UTC"))]
    shocks, last = [], None
    for t, r in cand.iterrows():
        if last is not None and t - last < pd.Timedelta(hours=2):
            continue
        last = t
        shocks.append((t, np.sign(r.r30), abs(r.z)))
    rows = []
    for t, sgn, az in shocks:
        news = has_news(t)
        p_ = np.searchsorted(FOMC, (t - 45 * MIN).value); fomc = bool(p_ < len(FOMC) and FOMC[p_] <= t.value)
        row = dict(inst=inst, t=t, year=t.year, news=news, fomc=fomc, az=az)
        if not COUNT_ONLY:
            a, b_ = t + MIN, t + 61 * MIN
            R = sgn * (lm.get(b_, np.nan) - lm.get(a, np.nan))
            if sgn > 0:   # FOLLOW an up-shock: buy at ask, sell at bid
                net = (bid.get(b_, np.nan) - ask.get(a, np.nan)) / ask.get(a, np.nan) * 1e4
            else:
                net = (bid.get(a, np.nan) - ask.get(b_, np.nan)) / bid.get(a, np.nan) * 1e4
            c = comm if comm is not None else 0.07 / mid.get(a, np.nan) * 1e4
            row.update(R=R * 1e4, net=net - c)
        rows.append(row)
    X = pd.DataFrame(rows)
    allX.append(X)
    if COUNT_ONLY:
        print(f"{inst}: shocks {len(X)} (news {int(X.news.sum())}, no-news {int((~X.news).sum())}); by year {X.groupby('year').size().to_dict()}")
        continue
    X = X.dropna(subset=["R"])
    nw = X[X.news]; nn = X[~X.news]; nx = nw[~nw.fomc]
    p1 = stats.ttest_1samp(nw.R, 0, alternative="greater").pvalue
    res.append(dict(inst=inst, n=len(nw), R=nw.R.mean(), p=p1, net=nw.net.mean(), win=(nw.net > 0).mean(), R_exFOMC=nx.R.mean(), n_exFOMC=len(nx),
                    net_exFOMC=nx.net.mean(), R_nonews=nn.R.mean(), by_year=nw.groupby("year").R.mean().round(2).to_dict()))
if COUNT_ONLY:
    sys.exit(0)
R = pd.DataFrame(res)
R["holm"] = multipletests(R.p, method="holm")[1]
allx = pd.concat(allX).dropna(subset=["R"]); news_all = allx[allx.news]
yr_pool = news_all.groupby("year").R.mean()
npass = int((R.holm < .05).sum()); pooled_net = news_all.net.mean()
fam = npass >= 3 and pooled_net > 0 and (yr_pool > 0).sum() >= 2
print(f"source {SRC}, years {Y0}-{Y1}")
for r in R.itertuples():
    print(f"{r.inst}: news shocks n {r.n}, R {r.R:+.2f} bp (p {r.p:.4f}, Holm {r.holm:.4f}) by year {r.by_year} | follow trade net {r.net:+.2f} bp (win {r.win:.0%}) | ex-FOMC R {r.R_exFOMC:+.2f} (n {r.n_exFOMC}) net {r.net_exFOMC:+.2f} | no-news R {r.R_nonews:+.2f}")
print(f"pooled: news R by year {yr_pool.round(2).to_dict()}, pooled follow net {pooled_net:+.2f} bp | instruments passing Holm {npass}/{len(R)} -> FAMILY {'PASS' if fam else 'FAIL'}")
allx.to_csv(ROOT / f"reports/phase4/FXI_32_V1_shocks_{SRC}.csv", index=False)
