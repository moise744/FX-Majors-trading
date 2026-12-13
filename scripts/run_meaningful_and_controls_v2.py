"""Meaningful movements (S2, S3) + quiet controls, per reports/PREREG_MOVEMENT_DETECTOR_v2_S2S3.md. 2015-2020 only.
Outputs research/movements/meaningful_v2.parquet, controls_v2.parquet, control_shortfalls_v2.csv, adequacy_v2_s2s3.csv."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.movements import controls as C
from engine.movements import detector as D

PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
OUT = Path("research/movements")
SEG = pd.read_parquet(OUT / "movements_v2.parquet")
BAND = {"S2": (0.02, 0.5), "S3": (1, 10)}
mean_all, ctrl_all, short_all, log = [], [], [], []
for p in PAIRS:
    bars = load_range(p, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
    pr = D.prepare(bars); v = pr[pr.valid].copy()
    lm = np.log(v.mid.to_numpy())
    Rd = D.daily_range_unit(v)
    n_days = v.fxday.nunique()
    seg = SEG[SEG.pair == p]
    for sc in ("S2", "S3"):
        s = seg[seg.scale == sc]
        M = C.meaningful(s)
        rate = len(M) / (n_days if sc == "S2" else 6)
        k_used = C.K[sc]
        lo_b, hi_b = BAND[sc]
        if not (lo_b <= rate <= hi_b):
            M = C.meaningful(s, C.K_FALLBACK); k_used = C.K_FALLBACK[sc]
            rate2 = len(M) / (n_days if sc == "S2" else 6)
            log.append(dict(pair=p, scale=sc, rate=round(rate, 3), fallback_k=k_used, rate_after=round(rate2, 3), within=lo_b <= rate2 <= hi_b))
            if not (lo_b <= rate2 <= hi_b):
                continue                                            # scale dropped for this pair (recorded)
        else:
            log.append(dict(pair=p, scale=sc, rate=round(rate, 3), fallback_k=None, rate_after=None, within=True))
        M = M.copy(); M["k"] = k_used
        if sc == "S2":
            t = v.index
            hi = lo = lm
            theta = (v.fxday.map(Rd) * D.S2_MULT).to_numpy()
            r = np.diff(lm, prepend=np.nan)
            r[np.r_[True, (t[1:] - t[:-1]) != pd.Timedelta(minutes=1)]] = np.nan
            sig = D.causal_sigma1(r)
            vol = pd.Series(sig).groupby(t.year).rank(pct=True).to_numpy() * 100
        else:
            g = pd.Series(lm, index=v.index).groupby(v.fxday.values)
            t = pd.DatetimeIndex(v.reset_index().groupby("fxday").timestamp.last().to_numpy()).tz_localize("UTC") if v.index.tz is None else pd.DatetimeIndex(v.reset_index().groupby("fxday").timestamp.last())
            hi, lo = g.max().to_numpy(), g.min().to_numpy()
            rd = Rd.reindex(g.max().index).to_numpy()
            theta = rd * D.S3_MULT
            vol = pd.Series(rd).groupby(pd.DatetimeIndex(g.max().index).year).rank(pct=True).to_numpy() * 100
        ctrl, short = C.draw_controls(M, t, hi, lo, theta, vol, sc)
        ctrl["pair"] = p; short["pair"] = p; short["scale"] = sc
        mean_all.append(M); ctrl_all.append(ctrl); short_all.append(short)
        print(p, sc, "meaningful", len(M), "controls", len(ctrl), "shortfalls", len(short), flush=True)
MM = pd.concat(mean_all); MM = MM.reset_index().rename(columns={"index": "segment_index"})
MM.insert(0, "mv_id", [f"MV-{r.pair}-{r.scale}-{i:05d}" for i, r in enumerate(MM.itertuples())])
CT = pd.concat(ctrl_all, ignore_index=True)
idmap = dict(zip(zip(MM.pair, MM.scale, MM.segment_index), MM.mv_id))
CT["mv_id"] = [idmap[(a, b, c)] for a, b, c in zip(CT.pair, CT.scale, CT.movement_index)]
CT.insert(0, "ctrl_id", [f"CT-{m}-{j}" for m, j in zip(CT.mv_id, CT.groupby("mv_id").cumcount())])
MM.to_parquet(OUT / "meaningful_v2.parquet", index=False); CT.to_parquet(OUT / "controls_v2.parquet", index=False)
pd.concat(short_all).to_csv(OUT / "control_shortfalls_v2.csv", index=False)
L = pd.DataFrame(log); L.to_csv(OUT / "adequacy_v2_s2s3.csv", index=False); print(L.to_string(index=False))
print(MM.groupby(["scale", MM.start.dt.year]).size().unstack().to_string())
print("controls per movement:", CT.groupby("mv_id").size().reindex(MM.mv_id, fill_value=0).value_counts().sort_index().to_dict())
