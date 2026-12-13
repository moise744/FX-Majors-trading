"""FXR-23 per reports/PREREG_FXR_23_STACKED_CONFLUENCE.md: the educator's stacked trend-pullback entry
(EMA50 + higher highs/lows + support + momentum slowing + engulfing), MNQ, gold, EUR/USD, USD/JPY.
FXR23_CHECK=1 with FXR23_CELLS="inst|tf|lvl|exit;..." runs the one-shot check periods."""
import os, sys, pickle
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from numba import njit

CHECK = os.environ.get("FXR23_CHECK") == "1"; WANT = os.environ.get("FXR23_CELLS", "")
FXP = ("2021-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
MNQY = (2023, 2025) if CHECK else (2020, 2022)
COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}
MNQ_PKL = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\reports\_intraday_cache\rth_days.pkl")
LEVELS = ("L0", "L1", "L2", "L3", "L4", "L5")


@njit
def swings(h, l):
    n = len(h); sh1 = np.full(n, np.nan); sh2 = np.full(n, np.nan); sl1 = np.full(n, np.nan); sl2 = np.full(n, np.nan)
    a1 = np.nan; a2 = np.nan; b1 = np.nan; b2 = np.nan
    for i in range(6, n):
        j = i - 3  # pivot candidate, confirmed at the close of bar i
        ph = True; pl = True
        for k in range(j - 3, j + 4):
            if k == j: continue
            if h[k] >= h[j]: ph = False
            if l[k] <= l[j]: pl = False
        if ph: a2 = a1; a1 = h[j]
        if pl: b2 = b1; b1 = l[j]
        sh1[i] = a1; sh2[i] = a2; sl1[i] = b1; sl2[i] = b2
    return sh1, sh2, sl1, sl2


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); up = pd.Series(np.clip(d, 0, None)).ewm(alpha=1 / n, adjust=False).mean()
    dn = pd.Series(np.clip(-d, 0, None)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).values


def signals(o, h, l, c, htf_up):
    """Return dict level -> side array (+1/-1/0) at bar i (signal known at bar i close)."""
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).rolling(14).mean().values; ema = pd.Series(c).ewm(span=50, adjust=False).mean().values
    r = rsi(c); sh1, sh2, sl1, sl2 = swings(h, l)
    po, pcl = np.r_[np.nan, o[:-1]], np.r_[np.nan, c[:-1]]
    rmin = pd.Series(r).rolling(5).min().values; rmax = pd.Series(r).rolling(5).max().values
    S = {}
    for s in (1, -1):
        f1 = (c > ema) if s > 0 else (c < ema)
        f2 = ((sh1 > sh2) & (sl1 > sl2)) if s > 0 else ((sh1 < sh2) & (sl1 < sl2))
        if s > 0:
            f3 = (np.abs(l - sh2) <= 0.5 * atr) | (np.abs(l - sl1) <= 0.5 * atr)
            f4 = rmin < 50
            f5 = (c > o) & (pcl < po) & (o <= pcl) & (c >= po)
            f6 = htf_up > 0
        else:
            f3 = (np.abs(h - sl2) <= 0.5 * atr) | (np.abs(h - sh1) <= 0.5 * atr)
            f4 = rmax > 50
            f5 = (c < o) & (pcl > po) & (o >= pcl) & (c <= po)
            f6 = htf_up < 0
        lv = {"L0": f5, "L1": f5 & f1, "L2": f5 & f1 & f2, "L3": f5 & f1 & f2 & f3, "L4": f5 & f1 & f2 & f3 & f4}
        lv["L5"] = lv["L4"] & f6
        for k, v in lv.items():
            v = np.nan_to_num(v.astype(float), nan=0).astype(bool) & np.isfinite(atr)
            S.setdefault(k, np.zeros(len(c), np.int8))[v] = s
    lo5 = pd.Series(l).rolling(5).min().values; hi5 = pd.Series(h).rolling(5).max().values
    return S, atr, lo5, hi5


@njit
def sim(o, h, l, c, atr, lo5, hi5, cost, sig_i, side, endidx, sameok, tgtR):
    n = len(o); res = np.full(len(sig_i), np.nan); busy_until = -1
    for m in range(len(sig_i)):
        i = sig_i[m]; e = i + 1; s = side[m]
        if e >= n or e <= busy_until or not sameok[m]: continue
        ent = o[e]; a = atr[i]
        stop = (lo5[i] - 0.1 * a) if s > 0 else (hi5[i] + 0.1 * a)
        D = s * (ent - stop)
        if D < 0.5 * a: D = 0.5 * a; stop = ent - s * D
        tgt = ent + s * tgtR * D; x = endidx[m]; r = np.nan
        for j in range(e, x + 1):
            if (s > 0 and l[j] <= stop) or (s < 0 and h[j] >= stop):
                fill = min(o[j], stop) if s > 0 else max(o[j], stop)
                if j == e: fill = stop if ((s > 0 and o[j] > stop) or (s < 0 and o[j] < stop)) else o[j]
                r = s * (fill - ent); busy_until = j; break
            if (s > 0 and h[j] >= tgt) or (s < 0 and l[j] <= tgt):
                fill = max(o[j], tgt) if s > 0 else min(o[j], tgt)
                if j == e: fill = tgt
                r = s * (fill - ent); busy_until = j; break
        if np.isnan(r): r = s * (c[x] - ent); busy_until = x
        res[m] = (r - cost[e]) / D
    return res


def htf_state(idx_end, close_htf, htf_end):
    ema = close_htf.ewm(span=50, adjust=False).mean().values; up = np.sign(close_htf.values - ema)
    k = np.searchsorted(htf_end.asi8, idx_end.asi8, side="right") - 1
    return np.where(k >= 50, up[np.clip(k, 0, None)], 0.0)


def series_fx(inst):
    from engine.corpus import load_range
    from engine.gold_corpus import load_gold
    from engine.movements import detector as Dt
    b = load_gold(*FXP) if inst == "XAUUSD" else load_range(inst, *FXP)
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(FXP[1], tz="UTC") + pd.Timedelta(days=1)
    v = Dt.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
    agg = {"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}
    out = {}
    for tf, rule, hrule in (("15m", "15min", "1h"), ("1h", "1h", "4h")):
        q = m.resample(rule).agg(agg).dropna(); hq = m.resample(hrule).agg(agg).dropna()
        hs = htf_state(pd.DatetimeIndex(q.index + pd.Timedelta(rule)), hq.c, pd.DatetimeIndex(hq.index + pd.Timedelta(hrule)))
        o = q.o.values; cost = (q.sp.values + 0.07) if inst == "XAUUSD" else (q.sp.values + COMM[inst] * o)
        n = len(q); endidx = np.minimum(np.arange(n) + 1 + 48, n - 1); day = np.zeros(n, np.int64)
        out[tf] = (q, hs, cost, endidx, day, np.ones(n, bool))
    return out


def series_mnq():
    D = pickle.load(open(MNQ_PKL, "rb"))
    g = pd.concat([D[k] for k in sorted(D) if MNQY[0] <= pd.Timestamp(k).year <= MNQY[1]]).sort_index()
    g = g[~g.index.duplicated()]
    day = g.index.normalize().tz_localize(None); mins = (g.index.hour * 60 + g.index.minute) - 570
    out = {}
    for tf, w, hw in (("15m", 15, 60), ("1h", 60, 240)):
        def bars(width):
            key = pd.MultiIndex.from_arrays([day, mins // width])
            q = g.groupby(key).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), t=("close", lambda x: x.index.max()))
            q.index = pd.DatetimeIndex(q.t.values); return q
        q = bars(w); hq = bars(hw)
        hs = htf_state(pd.DatetimeIndex(q.index + pd.Timedelta("1min")), hq.c, pd.DatetimeIndex(hq.index + pd.Timedelta("1min")))
        n = len(q); d = q.index.normalize().tz_localize(None).values
        last = pd.Series(np.arange(n)).groupby(d).transform("max").values
        yr = q.index.year.values; ny = pd.Series(np.arange(n)).groupby(yr).cumcount().values
        endidx = last.copy(); cost = np.full(n, 1.5)
        out[tf] = (q, hs, cost, endidx, d, ny >= 60)
    return out


def run(inst, tf, pack, rng, yrs):
    q, hs, cost, endidx, day, okyr = pack
    o, h, l, c = (q[k].values.astype(np.float64) for k in "ohlc")
    S, atr, lo5, hi5 = signals(o, h, l, c, hs)
    rows = []
    for lvl in LEVELS:
        i = np.where((S[lvl] != 0) & okyr)[0]; i = i[i + 1 < len(o)]; s = S[lvl][i].astype(np.int64)
        same = (day[i + 1] == day[i]) if inst == "MNQ" else np.ones(len(i), bool)
        ei = endidx[i + 1] if inst == "MNQ" else endidx[i]
        for ex, tR in (("X2", 2.0), ("X3", 3.0)):
            tag = f"{inst}|{tf}|{lvl}|{ex}"
            if CHECK and tag not in WANT: continue
            R = sim(o, h, l, c, atr, lo5, hi5, cost, i, s, ei, same, tR); ok = ~np.isnan(R); Rv = R[ok]
            if len(Rv) < 5: continue
            rec = dict(inst=inst, tf=tf, lvl=lvl, exit=ex, n=len(Rv), per_yr=len(Rv) / yrs, R=Rv.mean(), win=(Rv > 0).mean(),
                       p=stats.ttest_1samp(Rv, 0, alternative="greater").pvalue,
                       long=np.nanmean(R[ok & (s > 0)]) if (ok & (s > 0)).sum() else np.nan, short=np.nanmean(R[ok & (s < 0)]) if (ok & (s < 0)).sum() else np.nan,
                       nl=int((ok & (s > 0)).sum()), ns=int((ok & (s < 0)).sum()))
            if lvl == "L4" and ex == "X2" and not CHECK:
                rec["rand95"] = np.percentile([np.nanmean(sim(o, h, l, c, atr, lo5, hi5, cost, i, rng.choice(np.array([-1, 1]), len(i)), ei, same, 2.0)) for _ in range(100)], 95)
            rows.append(rec); rows[-1]["_R"] = Rv
    return rows


def boundary():
    # hand-built uptrend with a pullback to the prior swing high and a bullish engulfing
    seg = [np.linspace(100, 110, 11), np.linspace(109, 106, 4), np.linspace(107, 116, 10), np.linspace(115, 112, 4),
           np.linspace(113, 122, 10), np.linspace(121, 116.4, 6)]
    path = list(np.linspace(90, 100, 60)) + [x for a in seg for x in a]
    c = np.array(path, float); o = np.r_[c[0], c[:-1]]; h = c + 0.3; l = c - 0.3  # no ties at swing points
    o = np.r_[o, 116.0]; c = np.r_[c, 118.5]; h = np.r_[h, 118.7]; l = np.r_[l, 115.8]  # engulfing bar near prior swing high 116
    o = np.r_[o, 118.5, 119, 120, 122, 124]; c = np.r_[c, 119, 120, 122, 124, 126]; h = np.r_[h, 119.2, 120.2, 122.3, 124.5, 126.5]; l = np.r_[l, 118.3, 118.8, 119.8, 121.8, 123.8]
    S, atr, lo5, hi5 = signals(o, h, l, c, np.ones(len(c)))
    i = len(path)
    print("boundary: engulfing bar", i, "levels firing:", [k for k in LEVELS if S[k][i] == 1])
    R = sim(o, h, l, c, atr, lo5, hi5, np.zeros(len(c)), np.array([i]), np.array([1]), np.array([len(c) - 1]), np.array([True]), 2.0)
    print("boundary: entry", o[i + 1], "stop", round(min(l[i - 4:i + 1].min() - 0.1 * atr[i], o[i + 1] - 0.5 * atr[i]), 3), "R", np.round(R, 3))


if __name__ == "__main__":
    if "--boundary" in sys.argv: boundary(); sys.exit()
    rng = np.random.default_rng(20261211); rows = []
    for inst in ("MNQ", "XAUUSD", "EURUSD", "USDJPY"):
        if CHECK and inst not in WANT: continue
        packs = series_mnq() if inst == "MNQ" else series_fx(inst)
        yrs = (MNQY[1] - MNQY[0] + 1) if inst == "MNQ" else (int(FXP[1][:4]) - int(FXP[0][:4]) + 1)
        for tf, pack in packs.items():
            rows += run(inst, tf, pack, rng, yrs); print(inst, tf, "bars", len(pack[0]), flush=True)
    G = pd.DataFrame([{k: v for k, v in r.items() if k != "_R"} for r in rows]); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
    if CHECK:
        G["holm"] = multipletests(G.p, method="holm")[1]; G["result"] = np.where((G.R > 0) & (G.holm < .05), "PASS", "FAIL")
        print(G.round(3).to_string(index=False)); G.to_csv(ROOT / "reports/phase4/FXR_23_check_cells.csv", index=False); sys.exit()
    print(G.drop(columns=[]).round(3).to_string(index=False))
    # H1 ladder (X2, pooled)
    lad = {lv: np.concatenate([r["_R"] for r in rows if r["lvl"] == lv and r["exit"] == "X2"]) for lv in LEVELS}
    print("\nH1 ladder pooled X2:", {lv: (round(float(v.mean()), 3), len(v)) for lv, v in lad.items()})
    t = stats.ttest_ind(lad["L4"], lad["L0"], equal_var=False, alternative="greater")
    rho = stats.spearmanr(range(5), [lad[lv].mean() for lv in LEVELS[:5]]).statistic
    print(f"H1: L4-L0 {lad['L4'].mean()-lad['L0'].mean():+.3f} R, p {t.pvalue:.4f}, ladder rho {rho:+.2f} -> {'PASS' if t.pvalue < .05 and rho > 0 else 'FAIL'}")
    # H2
    P = G[G.lvl == "L4"].copy(); P["bh"] = multipletests(P.p, method="fdr_bh")[1]
    other = {(r.inst, r.tf, r.exit): r.R for r in P.itertuples()}
    P["other_pos"] = [other.get((r.inst, r.tf, "X3" if r.exit == "X2" else "X2"), -1) > 0 for r in P.itertuples()]
    rmap = {(r.inst, r.tf): r.rand95 for r in P[P.exit == "X2"].itertuples()}
    P["rand_ok"] = [r.R > rmap.get((r.inst, r.tf), np.inf) for r in P.itertuples()]
    both = ((P.nl < 10) | (P.long > 0)) & ((P.ns < 10) | (P.short > 0))
    surv = P[(P.R > 0) & (P.bh < .10) & both & P.other_pos & P.rand_ok]
    L4 = lad["L4"]; pp = stats.ttest_1samp(L4, 0, alternative="greater").pvalue
    inst_pos = P[P.exit == "X2"].groupby("inst").apply(lambda d: np.average(d.R, weights=d.n)).gt(0).sum()
    print(f"H2 pooled L4 X2: {L4.mean():+.3f} R on {len(L4)} trades, p {pp:.4f}, instruments positive {inst_pos}/4 -> {'PASS' if L4.mean() > 0 and pp < .05 and inst_pos >= 3 else 'FAIL'}")
    print(f"H2 cells: {len(P)}, positive {(P.R > 0).sum()}, best q {P.bh.min():.3f}, survivors {len(surv)}")
    if len(surv): print(surv.round(3).to_string(index=False))
    print("L5 (with higher timeframe) X2:", G[(G.lvl == "L5") & (G.exit == "X2")][["inst", "tf", "n", "R"]].round(3).to_string(index=False))
    G.to_csv(ROOT / "reports/phase4/FXR_23_cells.csv", index=False)
