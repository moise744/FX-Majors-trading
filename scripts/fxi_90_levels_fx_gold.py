"""FXI-90 per reports/PREREG_FXI_90_LEVELS_FX_GOLD.md (mirror of MNQ v24.42). Uses sim() from MNQ v24.43."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D
sys.path.insert(0, str(ROOT.parent / "MNQ-Futures-trading" / "scripts"))
from pattern_scan_v24_43 import sim  # noqa: E402

COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}; END = pd.Timestamp("2021-01-01", tz="UTC")
W0, W1, KS = 540, 1080, (0.10, 0.15, 0.25)
rng = np.random.default_rng(2026119001); allrows = []
for inst in ("EURUSD", "USDJPY", "XAUUSD"):
    b = load_gold("2015-01-01", "2020-12-31") if inst == "XAUUSD" else load_range(inst, "2015-01-01", "2020-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid].copy()
    v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    v["mo"], v["mh"], v["ml"], v["mc"] = v.open + v.sp / 2, v.high + v.sp / 2, v.low + v.sp / 2, v.close + v.sp / 2
    ny = v.index.tz_convert("America/New_York"); ld = v.index.tz_convert("Europe/London")
    start = (ny - pd.Timedelta(hours=17)).normalize() + pd.Timedelta(hours=17)
    v["pos"] = ((ny - start).total_seconds() // 60).astype(int); v["fd"] = (ny - pd.Timedelta(hours=17)).date
    v["asia"] = ld.hour < 7          # inside one FX day (17:00 NY -> 17:00 NY) these are 00:00-06:59 London of the trading day
    rows = {k: [] for k in ("o", "h", "l", "c", "s")}; days = []; AH, AL = [], []
    for fd, g in v.groupby("fd"):
        if len(g) < 1200: continue
        a = g[g.asia]; AH.append(a.mh.max() if len(a) > 200 else np.nan); AL.append(a.ml.min() if len(a) > 200 else np.nan)
        g = g[~g.pos.duplicated()].set_index("pos").reindex(range(1440))
        g["mc"] = g.mc.ffill().bfill(); g["sp"] = g.sp.ffill().bfill()
        for k in ("mo", "mh", "ml"): g[k] = g[k].fillna(g.mc)
        for k, s in (("o", "mo"), ("h", "mh"), ("l", "ml"), ("c", "mc"), ("s", "sp")): rows[k].append(g[s].values)
        days.append(pd.Timestamp(fd))
    O, H, L, C, SP = (np.vstack(rows[k]).astype(np.float64) for k in ("o", "h", "l", "c", "s"))
    N = len(days); yr = np.array([d.year for d in days]); dts = pd.DatetimeIndex(days)
    ADR = pd.Series(H.max(1) - L.min(1)).shift(1).rolling(20, min_periods=20).mean().values
    LV = {k: np.full(N, np.nan) for k in ("PDH", "PDL", "PDC", "AH", "AL", "PP", "R1", "S1", "PWH", "PWL")}
    LV["AH"], LV["AL"] = np.array(AH), np.array(AL)
    wk = dts.to_period("W-FRI")
    for d in range(1, N):
        if (dts[d] - dts[d - 1]).days > 4: continue
        ph, pl, pc = H[d - 1].max(), L[d - 1].min(), C[d - 1, -1]
        LV["PDH"][d], LV["PDL"][d], LV["PDC"][d] = ph, pl, pc
        pp = (ph + pl + pc) / 3; LV["PP"][d], LV["R1"][d], LV["S1"][d] = pp, 2 * pp - pl, 2 * pp - ph
        prev = np.where(wk == wk[d] - 1)[0]
        if len(prev) >= 3: LV["PWH"][d], LV["PWL"][d] = H[prev].max(), L[prev].min()
    cost = (lambda d, e: SP[d, e] + 0.07) if inst == "XAUUSD" else (lambda d, e, c_=COMM[inst]: SP[d, e] + c_ * O[d, e])
    print(f"\n=== {inst}: FX days {N}; Asian range available {np.isfinite(LV['AH']).mean():.0%} ===", flush=True)
    for name, lv in LV.items():
        for react in ("bounce", "break"):
            dd, ee, ss = [], [], []
            for d in range(N):
                x = lv[d]
                if not np.isfinite(x) or not ADR[d] > 0: continue
                above = x > C[d, W0 - 1]
                for i in range(W0, W1):
                    if react == "bounce":
                        if (above and H[d, i] >= x) or (not above and L[d, i] <= x): dd.append(d); ee.append(i + 1); ss.append(-1.0 if above else 1.0); break
                    else:
                        if (above and C[d, i] > x) or (not above and C[d, i] < x): dd.append(d); ee.append(i + 1); ss.append(1.0 if above else -1.0); break
            dd, ee, ss = np.array(dd), np.array(ee), np.array(ss)
            for k in KS:
                r = sim(O, H, L, C, dd, ee, ss, k * ADR[dd], cost(dd, ee)); y = yr[dd]; ok = ~np.isnan(r)
                yA = r[ok]; g19 = r[ok & ((y == 2019) | (y == 2020))].sum()
                allrows.append(dict(inst=inst, level=name, react=react, k=k, n=len(yA), R=yA.mean(), win=(yA > 0).mean(),
                                    p=stats.ttest_1samp(yA, 0, alternative="greater").pvalue, gate=g19 > 0, _d=dd, _e=ee, _s=ss, _O=(O, H, L, C, ADR, cost)))
G = pd.DataFrame(allrows)
G["bh"] = G.groupby("inst").p.transform(lambda p: multipletests(p, method="fdr_bh")[1])
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(G[["inst", "level", "react", "k", "n", "R", "win", "p", "bh", "gate"]].round(3).to_string(index=False))
surv = []
for i, g in G.iterrows():
    if not (g.R > 0 and g.bh < .10 / 3 and g.gate): continue
    nb = G[(G.inst == g.inst) & (G.level == g.level) & (G.react == g.react)]
    j = KS.index(g.k)
    if not all(nb[nb.k == KS[x]].R.iloc[0] > 0 for x in (j - 1, j + 1) if 0 <= x < 3): continue
    O, H, L, C, ADR, cost = g._O
    ctl = [np.nanmean(sim(O, H, L, C, g._d, g._e, rng.choice([-1.0, 1.0], len(g._d)), g.k * ADR[g._d], cost(g._d, g._e))) for _ in range(200)]
    if g.R > np.percentile(ctl, 95): surv.append(i)
print(f"\nALL: {len(G)} cells, positive {(G.R > 0).sum()}, p<.05 {(G.p < .05).sum()}, survivors {len(surv)}")
print("mean R by level:", G.groupby("level").R.mean().round(3).to_dict()); print("by react:", G.groupby("react").R.mean().round(3).to_dict())
G.drop(columns=["_d", "_e", "_s", "_O"]).to_csv(ROOT / "reports/phase4/FXI_90_cells.csv", index=False)
if surv: print(G.loc[surv, ["inst", "level", "react", "k", "n", "R", "p", "bh"]].to_string(index=False))
