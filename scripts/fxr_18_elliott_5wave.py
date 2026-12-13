"""FXR-18 per reports/PREREG_FXR_18_ELLIOTT_5WAVE_REVERSAL.md. Faithful rebuild of LuxAlgo Elliott Wave 5-wave detection (causal).
FXR18_CHECK="inst|tf|len|exit;..." runs the one-shot 2021-2023 check."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from numba import njit
from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D

CHECK = os.environ.get("FXR18_CHECK")
LO, HI = ("2021-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}


@njit(cache=True)
def detect(h, l, ln):
    """Returns arrays sig (+1 bearish pattern -> long, -1 bullish pattern -> short, 0 none) at the confirming bar i, and the wave points."""
    n = len(h); sig = np.zeros(n, np.int8); p1 = np.full(n, np.nan); p6 = np.full(n, np.nan)
    zx = np.zeros(12, np.int64); zy = np.zeros(12); zd = np.zeros(12, np.int64); cnt = 0
    cur = np.full(4, -1, np.int64)            # first four x of the current pattern (isSame)
    for i in range(ln + 1, n):
        j = i - 1
        ph = True
        for k in range(j - ln, j):
            if h[k] >= h[j]: ph = False; break
        if h[i] >= h[j]: ph = False
        pl = True
        for k in range(j - ln, j):
            if l[k] <= l[j]: pl = False; break
        if l[i] <= l[j]: pl = False
        for typ in (1, -1):
            if typ == 1 and not ph: continue
            if typ == -1 and not pl: continue
            y = h[j] if typ == 1 else l[j]
            if cnt == 0 or zd[0] != typ:
                for q in range(11, 0, -1): zx[q] = zx[q - 1]; zy[q] = zy[q - 1]; zd[q] = zd[q - 1]
                zx[0] = j; zy[0] = y; zd[0] = typ; cnt = min(cnt + 1, 12)
            elif (typ == 1 and y > zy[0]) or (typ == -1 and y < zy[0]):
                zx[0] = j; zy[0] = y
            if cnt < 6: continue
            _6, _5, _4, _3, _2, _1 = zy[0], zy[1], zy[2], zy[3], zy[4], zy[5]
            if typ == 1:
                w5, w3, w1 = _6 - _5, _4 - _3, _2 - _1; mn = min(w1, w3, w5)
                ok = (w3 != mn) and _6 > _4 and _3 > _1 and _5 > _2
            else:
                w5, w3, w1 = _5 - _6, _3 - _4, _1 - _2; mn = min(w1, w3, w5)
                ok = (w3 != mn) and _4 > _6 and _1 > _3 and _2 > _5
            same = zx[5] == cur[0] and zx[4] == cur[1] and zx[3] == cur[2] and zx[2] == cur[3]
            if ok and not same:
                cur[0], cur[1], cur[2], cur[3] = zx[5], zx[4], zx[3], zx[2]
                sig[i] = -typ; p1[i] = _1; p6[i] = _6
    return sig, p1, p6


def sim(o, h, l, c, atr, cost, e_idx, side, p1, p6, mode, tick):
    out = np.full(len(e_idx), np.nan); n = len(o)
    for m, (e, s) in enumerate(zip(e_idx, side)):
        if e >= n - 1: continue
        ent = o[e]
        if mode == "E1":
            stop = p6[m] + (-s) * tick; tgt = p6[m] + (p1[m] - p6[m]) * 0.5; D_ = abs(ent - stop)
            if (s > 0 and not (stop < ent < tgt)) or (s < 0 and not (tgt < ent < stop)): continue
        else:
            if not np.isfinite(atr[e - 1]): continue
            D_ = 1.5 * atr[e - 1]; stop = ent - s * D_; tgt = ent + s * 2 * D_
        if D_ <= 0: continue
        x = min(e + 50, n - 1); r = None
        for j in range(e, x + 1):
            if (s > 0 and l[j] <= stop) or (s < 0 and h[j] >= stop): r = -D_; break
            if (s > 0 and h[j] >= tgt) or (s < 0 and l[j] <= tgt): r = abs(tgt - ent); break
        if r is None: r = s * (c[x] - ent)
        out[m] = (r - cost[e]) / D_
    return out


TF = {"5m": "5min", "15m": "15min", "1h": "1h"}; rng = np.random.default_rng(2026113018); cells = []
items = [x.split("|") for x in CHECK.split(";")] if CHECK else None
for inst in ("XAUUSD", "EURUSD", "USDJPY"):
    if items and not any(it[0] == inst for it in items): continue
    b = load_gold(LO, HI) if inst == "XAUUSD" else load_range(inst, LO, HI)
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1)
    v = D.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
    tick = 0.01 if inst == "XAUUSD" else (0.001 if inst == "USDJPY" else 0.00001)
    for tf, rule in TF.items():
        q = m.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}).dropna()
        o, h, l, c = (q[k].values.astype(np.float64) for k in "ohlc")
        tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr).rolling(14).mean().values
        cost = (q.sp.values + 0.07) if inst == "XAUUSD" else (q.sp.values + COMM[inst] * o)
        for ln in (4, 8, 16):
            sig, p1, p6 = detect(h, l, ln); i = np.where(sig != 0)[0]; e = i + 1; s = sig[i].astype(float)
            for ex in ("E1", "E2"):
                if items and [inst, tf, str(ln), ex] not in items: continue
                R = sim(o, h, l, c, atr, cost, e, s, p1[i], p6[i], ex, tick); ok = ~np.isnan(R); Rv = R[ok]
                if len(Rv) < 20: continue
                rec = dict(inst=inst, tf=tf, len=ln, exit=ex, n=len(Rv), per_day=len(Rv) / (len(q) / {"5m": 288, "15m": 96, "1h": 24}[tf]),
                           R=Rv.mean(), win=(Rv > 0).mean(), p=stats.ttest_1samp(Rv, 0, alternative="greater").pvalue,
                           long=R[ok & (s > 0)].mean(), short=R[ok & (s < 0)].mean(), usd15=Rv.sum() * 15 / (int(HI[:4]) - int(LO[:4]) + 1))
                if not CHECK:
                    cont = sim(o, h, l, c, atr, cost, e, -s, p1[i], p6[i], "E2", tick) if ex == "E2" else np.array([np.nan])
                    ctl = [np.nanmean(sim(o, h, l, c, atr, cost, e, rng.choice([-1.0, 1.0], len(e)), p1[i], p6[i], "E2", tick)) for _ in range(100)] if ex == "E2" else []
                    rec |= dict(continuation=np.nanmean(cont), rand95=np.percentile(ctl, 95) if ctl else np.nan)
                cells.append(rec)
            print(inst, tf, ln, "patterns", len(i), flush=True)
G = pd.DataFrame(cells); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
if CHECK:
    G["holm"] = multipletests(G.p, method="holm")[1]; G["result"] = np.where((G.R > 0) & (G.holm < .05), "PASS", "FAIL"); print(G.round(3).to_string(index=False)); sys.exit()
G["bh"] = multipletests(G.p, method="fdr_bh")[1]
print(G.round(3).to_string(index=False))
surv = G[(G.R > 0) & (G.bh < .10) & (G.long > 0) & (G.short > 0) & ((G.exit == "E1") | (G.R > G.rand95))]
print(f"\ncells {len(G)}, positive {(G.R > 0).sum()}, p<.05 {(G.p < .05).sum()}, best q {G.bh.min():.3f}, survivors {len(surv)}")
print("mean R by exit:", G.groupby("exit").R.mean().round(3).to_dict(), "| by tf:", G.groupby("tf").R.mean().round(3).to_dict(), "| by len:", G.groupby("len").R.mean().round(3).to_dict())
print("continuation (E2 mirror) mean R:", round(G.continuation.mean(), 3))
if len(surv): print(surv.round(3).to_string(index=False))
G.to_csv(ROOT / "reports/phase4/FXR_18_cells.csv", index=False)
