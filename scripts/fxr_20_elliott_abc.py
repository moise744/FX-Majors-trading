"""FXR-20 per reports/PREREG_FXR_20_ELLIOTT_ABC_RESUMPTION.md. ZigZag/5-wave rules as FXR-18 (LuxAlgo), plus the indicator's ABC and new-wave-1 rules.
FXR20_CHECK=1 with FXR20_CELLS="inst|tf|len|entry|exit|mtf;..." runs the one-shot 2015-2025 check."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from numba import njit

CHECK = os.environ.get("FXR20_CHECK") == "1"; WANT = os.environ.get("FXR20_CELLS", "")
LO, HI = ("2015-01-01", "2025-12-31") if CHECK else ("2006-01-01", "2014-12-31")
COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}


@njit
def detect_abc(h, l, c, ln):
    n = len(h); out = np.zeros((3, n), np.int8); stp = np.full((3, n), np.nan)
    zx = np.zeros(12, np.int64); zy = np.zeros(12); zd = np.zeros(12, np.int64); cnt = 0
    cur = np.full(4, -1, np.int64); d = 0; p1 = 0.0; p6 = 0.0; x6 = -1
    abc = False; Cx = -1; Cy = 0.0; By = 0.0; pend2 = False; v3 = False
    for i in range(ln + 1, n):
        j = i - 1
        ph = True
        for k in range(j - ln, j):
            if h[k] >= h[j]:
                ph = False
                break
        if h[i] >= h[j]: ph = False
        pl = True
        for k in range(j - ln, j):
            if l[k] <= l[j]:
                pl = False
                break
        if l[i] <= l[j]: pl = False
        for typ in (1, -1):
            if typ == 1 and not ph: continue
            if typ == -1 and not pl: continue
            y = h[j] if typ == 1 else l[j]
            if cnt == 0 or zd[0] != typ:
                for q in range(11, 0, -1):
                    zx[q] = zx[q - 1]; zy[q] = zy[q - 1]; zd[q] = zd[q - 1]
                zx[0] = j; zy[0] = y; zd[0] = typ; cnt = min(cnt + 1, 12)
            elif (typ == 1 and y > zy[0]) or (typ == -1 and y < zy[0]):
                zx[0] = j; zy[0] = y
            if cnt < 6: continue
            _6, _5, _4, _3, _2, _1 = zy[0], zy[1], zy[2], zy[3], zy[4], zy[5]
            if typ == 1:
                w5, w3, w1 = _6 - _5, _4 - _3, _2 - _1
                ok = (w3 != min(w1, w3, w5)) and _6 > _4 and _3 > _1 and _5 > _2
            else:
                w5, w3, w1 = _5 - _6, _3 - _4, _1 - _2
                ok = (w3 != min(w1, w3, w5)) and _4 > _6 and _1 > _3 and _2 > _5
            same = zx[5] == cur[0] and zx[4] == cur[1] and zx[3] == cur[2] and zx[2] == cur[3]
            if ok and not same:
                cur[0], cur[1], cur[2], cur[3] = zx[5], zx[4], zx[3], zx[2]
                d = typ; p1 = _1; p6 = _6; x6 = zx[0]; abc = False; pend2 = False; v3 = False
            elif ok and same and d == typ:
                p6 = _6; x6 = zx[0]
            # ABC on the opposite pivot (the indicator's rule)
            if d != 0 and typ == -d and zx[3] == x6:
                diff = abs(p6 - p1); C_, B_, A_ = zy[0], zy[1], zy[2]
                if d == 1:
                    valid = C_ > p6 - diff * 0.854 and A_ > p6 - diff * 0.854 and B_ < p6
                else:
                    valid = C_ < p6 + diff * 0.854 and A_ < p6 + diff * 0.854 and B_ > p6
                if valid:
                    if not abc:
                        abc = True; out[0, i] = d; stp[0, i] = C_; pend2 = True
                    Cx = zx[0]; Cy = C_; By = B_
                elif abc and zx[0] == Cx:
                    abc = False; pend2 = False
            # possible new start of a motive wave: a pivot beyond wave 5 right after C
            if abc and (not v3) and typ == d and zx[1] == Cx and ((d == 1 and zy[0] > p6) or (d == -1 and zy[0] < p6)):
                v3 = True; out[2, i] = d; stp[2, i] = Cy
        if pend2:
            if (d == 1 and l[i] < Cy) or (d == -1 and h[i] > Cy):
                pend2 = False
            elif (d == 1 and c[i] > By) or (d == -1 and c[i] < By):
                out[1, i] = d; stp[1, i] = Cy; pend2 = False
    return out, stp


def sim2(o, h, l, c, atr, cost, e_idx, side, stop_lvl, mode, tick):
    res = np.full(len(e_idx), np.nan); n = len(o)
    for m, (e, s) in enumerate(zip(e_idx, side)):
        if e >= n - 1: continue
        ent = o[e]
        if mode == "S1":
            stop = stop_lvl[m] - s * tick; Dd = s * (ent - stop)
        else:
            if not np.isfinite(atr[e - 1]): continue
            Dd = 1.5 * atr[e - 1]; stop = ent - s * Dd
        if not Dd > 0: continue
        tgt = ent + s * 2 * Dd; x = min(e + 50, n - 1); r = None
        for j in range(e, x + 1):
            if (s > 0 and l[j] <= stop) or (s < 0 and h[j] >= stop): r = -Dd; break
            if (s > 0 and h[j] >= tgt) or (s < 0 and l[j] <= tgt): r = 2 * Dd; break
        if r is None: r = s * (c[x] - ent)
        res[m] = (r - cost[e]) / Dd
    return res


def htf_trend(end_times, close, close_end):
    ema = close.ewm(span=20, adjust=False).mean(); tr = np.sign(close.values - ema.values)
    k = np.searchsorted(close_end.asi8, end_times.asi8, side="right") - 1
    return np.where(k >= 20, tr[np.clip(k, 0, None)], 0.0)


if __name__ == "__main__":
    from engine.corpus import load_range
    from engine.gold_corpus import load_gold
    from engine.movements import detector as D
    rng = np.random.default_rng(2026113020); cells = []; ENT = ("V1", "V2", "V3"); YRS = int(HI[:4]) - int(LO[:4]) + 1
    for inst in ("XAUUSD", "EURUSD", "USDJPY"):
        if CHECK and inst not in WANT: continue
        b = load_gold(LO, HI) if inst == "XAUUSD" else load_range(inst, LO, HI)
        b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1)
        v = D.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
        m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
        tick = 0.01 if inst == "XAUUSD" else (0.001 if inst == "USDJPY" else 0.00001)
        ny = m.index.tz_convert("America/New_York"); key = (ny - pd.Timedelta(hours=17)).normalize().tz_localize(None)
        dq = m.c.groupby(key).last(); dq = dq[~pd.DatetimeIndex(dq.index).dayofweek.isin([4, 5])]
        dend = (pd.DatetimeIndex(dq.index) + pd.Timedelta(hours=41)).tz_localize("America/New_York", ambiguous="NaT", nonexistent="shift_forward").tz_convert("UTC")
        keepd = ~pd.isna(dend); dq = dq[keepd]; dend = dend[keepd]
        Q = {tf: m.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}).dropna() for tf, rule in (("1h", "1h"), ("4h", "4h"))}
        HT = {"1h": (Q["4h"].c.values, Q["4h"].index + pd.Timedelta("4h")), "4h": (dq.values, dend)}
        for tf, q in Q.items():
            o, h, l, c = (q[k].values.astype(np.float64) for k in "ohlc")
            tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr).rolling(14).mean().values
            cost = (q.sp.values + 0.07) if inst == "XAUUSD" else (q.sp.values + COMM[inst] * o)
            hc, he = HT[tf]; trend = htf_trend(pd.DatetimeIndex(q.index + pd.Timedelta(tf)), pd.Series(np.asarray(hc, float)), pd.DatetimeIndex(he))
            for ln in (4, 8, 16):
                sg, st = detect_abc(h, l, c, ln)
                for k, en in enumerate(ENT):
                    i = np.where(sg[k] != 0)[0]; e = i + 1; s = sg[k, i].astype(float)
                    for ex in ("S1", "S2"):
                        R = sim2(o, h, l, c, atr, cost, e, s, st[k, i], ex, tick)
                        for mt in ("M0", "M1"):
                            tag = f"{inst}|{tf}|{ln}|{en}|{ex}|{mt}"
                            if CHECK and tag not in WANT: continue
                            keep = np.ones(len(e), bool) if mt == "M0" else (trend[i] == s)
                            ok = keep & ~np.isnan(R); Rv = R[ok]
                            if len(Rv) < (5 if CHECK else 30): continue
                            nl, ns_ = (ok & (s > 0)).sum(), (ok & (s < 0)).sum()
                            rec = dict(inst=inst, tf=tf, len=ln, entry=en, exit=ex, mtf=mt, n=len(Rv), per_yr=len(Rv) / YRS, R=Rv.mean(), win=(Rv > 0).mean(),
                                       p=stats.ttest_1samp(Rv, 0, alternative="greater").pvalue, long=R[ok & (s > 0)].mean() if nl else np.nan,
                                       short=R[ok & (s < 0)].mean() if ns_ else np.nan, nl=nl, ns=ns_, usd15_yr=Rv.sum() * 15 / YRS)
                            if ex == "S2" and not CHECK:
                                rec["rand95"] = np.percentile([np.nanmean(sim2(o, h, l, c, atr, cost, e[keep], rng.choice([-1.0, 1.0], keep.sum()), st[k, i][keep], "S2", tick)) for _ in range(100)], 95)
                            cells.append(rec)
                print(inst, tf, ln, "signals V1/V2/V3:", [int((sg[k] != 0).sum()) for k in range(3)], "| M1 share", round(float(np.mean(trend[np.where(sg[0] != 0)[0]] == sg[0][sg[0] != 0])), 2) if (sg[0] != 0).any() else None, flush=True)
    G = pd.DataFrame(cells); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
    if CHECK:
        G["holm"] = multipletests(G.p, method="holm")[1]; G["result"] = np.where((G.R > 0) & (G.holm < .05), "PASS", "FAIL"); print(G.round(3).to_string(index=False)); sys.exit()
    G["bh"] = multipletests(G.p, method="fdr_bh")[1]
    both = ((G.nl < 10) | (G.long > 0)) & ((G.ns < 10) | (G.short > 0))
    G["nb"] = [((G[(G.inst == r.inst) & (G.tf == r.tf) & (G.entry == r.entry) & (G.exit == r.exit) & (G.mtf == r.mtf) & (G.len != r.len)].R) > 0).any() for r in G.itertuples()]
    surv = G[(G.R > 0) & (G.bh < .10) & both & G.nb & ((G.exit == "S1") | (G.R > G.rand95))]
    print(G.sort_values("p").head(25).round(3).to_string(index=False))
    print(f"\ncells {len(G)}, positive {(G.R > 0).sum()}, p<.05 {(G.p < .05).sum()}, best q {G.bh.min():.3f}, survivors {len(surv)}")
    for k_ in ("entry", "exit", "mtf", "tf", "len", "inst"): print(f"   mean R by {k_}:", G.groupby(k_).R.mean().round(3).to_dict())
    if len(surv): print("SURVIVORS:\n" + surv.round(3).to_string(index=False))
    G.to_csv(ROOT / "reports/phase4/FXR_20_cells.csv", index=False)
