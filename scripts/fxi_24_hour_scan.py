"""FXI-24 per reports/PREREG_FXI_24_HOUR_OF_DAY_SCAN.md. Mode 'discovery' (2015-2020) selects cells; mode 'v1' tests only the
cells written to reports/phase4/FXI_24_selected.csv on 2021-2023."""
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

MODE = os.environ.get("FX_MODE", "discovery")
Y0, Y1 = ("2015", "2020") if MODE == "discovery" else ("2021", "2023")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
INST = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD", "XAUUSD"]


def cells(inst):
    b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31") if inst == "XAUUSD" else load_range(inst, f"{Y0}-01-01", f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    full = pd.date_range(v.index.min().floor("h"), v.index.max(), freq="1min")
    w = v.reindex(full)
    ok = w.valid.fillna(False).astype(bool)
    mid = w.mid.where(ok).ffill(limit=4); bid = w.close.where(ok).ffill(limit=4); ask = (w.close + w.spread).where(ok).ffill(limit=4)
    h0 = full[full.minute == 0]
    h59 = h0 + pd.Timedelta(minutes=59)
    df = pd.DataFrame({"t": h0, "hour": h0.hour, "dow": h0.dayofweek, "year": h0.year,
                       "r": (np.log(mid.reindex(h59).values) - np.log(mid.reindex(h0).values)) * 1e4,
                       "long_net": (bid.reindex(h59).values - ask.reindex(h0).values) / ask.reindex(h0).values * 1e4,
                       "short_net": (bid.reindex(h0).values - ask.reindex(h59).values) / bid.reindex(h0).values * 1e4,
                       "rt_cost": ((ask - bid).reindex(h0).values + (ask - bid).reindex(h59).values) / 2 / mid.reindex(h0).values * 1e4})
    return df[(df.dow < 5)].dropna(subset=["r"])


rows = []
for inst in INST:
    X = cells(inst)
    for hr, g in X.groupby("hour"):
        if len(g) < 200:
            continue
        t = stats.ttest_1samp(g.r, 0)
        yr = g.groupby("year").r.mean()
        rows.append(dict(inst=inst, hour=hr, n=len(g), mean=g.r.mean(), p=t.pvalue, yrs_pos=int((yr > 0).sum()), yrs_neg=int((yr < 0).sum()),
                         last2=float(yr.iloc[-2:].sum()), cost=float(g.rt_cost.median()), long_net=g.long_net.mean(), short_net=g.short_net.mean(),
                         by_year=yr.round(2).to_dict()))
    print(inst, "done", flush=True)
R = pd.DataFrame(rows)

if MODE == "discovery":
    R["bh"] = multipletests(R.p, method="fdr_bh")[1]
    R["sel"] = (R.bh < .01) & (((R["mean"] > 0) & (R.yrs_pos >= 5) & (R.last2 > 0)) | ((R["mean"] < 0) & (R.yrs_neg >= 5) & (R.last2 < 0))) & (R["mean"].abs() > R.cost)
    R.drop(columns=["by_year"]).to_csv(ROOT / "reports/phase4/FXI_24_discovery_map.csv", index=False)
    S = R[R.sel]
    S[["inst", "hour", "mean"]].to_csv(ROOT / "reports/phase4/FXI_24_selected.csv", index=False)
    print(f"cells {len(R)}; BH q<.01: {int((R.bh < .01).sum())}; selected (BH + years + decay gate + beats cost): {len(S)}")
    top = R.reindex(R["mean"].abs().sort_values(ascending=False).index).head(15)
    print(top[["inst", "hour", "n", "mean", "p", "bh", "yrs_pos", "yrs_neg", "last2", "cost", "long_net", "short_net", "sel"]].round(3).to_string(index=False))
    if len(S):
        for r in S.itertuples():
            print(f"   SELECTED {r.inst} {r.hour:02d}:00 UTC mean {r.mean:+.2f} bp, cost {r.cost:.2f}, by year {r.by_year}")
else:
    S = pd.read_csv(ROOT / "reports/phase4/FXI_24_selected.csv")
    if S.empty:
        sys.exit("No cells were selected in discovery; V1 is not touched.")
    J = S.merge(R, on=["inst", "hour"], suffixes=("_disc", ""))
    J["p1"] = [stats.norm.sf(0) if False else np.nan for _ in range(len(J))]
    out = []
    for r in J.itertuples():
        sign = np.sign(r.mean_disc)
        X = cells(r.inst); g = X[X.hour == r.hour]
        t = stats.ttest_1samp(g.r * sign, 0, alternative="greater")
        net = (g.long_net if sign > 0 else g.short_net)
        yr = (g.groupby("year").r.mean() * sign)
        out.append(dict(inst=r.inst, hour=r.hour, disc=r.mean_disc, v1=g.r.mean(), p=t.pvalue, net=net.mean(), yrs=int((yr > 0).sum())))
    O = pd.DataFrame(out); O["holm"] = multipletests(O.p, method="holm")[1]
    O["pass"] = (O.holm < .05) & (O.net > 0) & (O.yrs >= 2)
    print(O.round(3).to_string(index=False))
