"""FXR-19 per reports/PREREG_FXR_19_ELLIOTT_BIG_STRUCTURES_MTF.md. detect()/sim() are exec'd verbatim from scripts/fxr_18_elliott_5wave.py.
FXR19_CHECK=1 runs the one-shot check of the frozen survivors listed in FXR19_CELLS ("inst|tf|len|exit|mtf;...") plus Part R on 2021-2025."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
_src = (ROOT / "scripts/fxr_18_elliott_5wave.py").read_text(encoding="utf-8").split("TF = {")[0].replace("@njit(cache=True)", "@njit")
_src = _src.replace("ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))", "")
_ns = {"__name__": "fxr18_src", "ROOT": ROOT}; exec(compile(_src, "fxr18_src", "exec"), _ns)
detect, sim, COMM, D, load_range, load_gold = _ns["detect"], _ns["sim"], _ns["COMM"], _ns["D"], _ns["load_range"], _ns["load_gold"]
CHECK = os.environ.get("FXR19_CHECK") == "1"
LO, HI = ("2015-01-01", "2025-12-31") if CHECK else ("2006-01-01", "2014-12-31")
rng = np.random.default_rng(2026113019); cells, partR = [], []


def bars(m, tf):
    if tf == "1d":
        ny = m.index.tz_convert("America/New_York"); key = (ny - pd.Timedelta(hours=17)).normalize().tz_localize(None)
        q = m.groupby(key).agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"})
        q = q[~pd.DatetimeIndex(q.index).dayofweek.isin([4, 5])]; end = (pd.DatetimeIndex(q.index) + pd.Timedelta(hours=41)).tz_localize("America/New_York").tz_convert("UTC")  # day key d covers 17:00 NY of d-... ends 17:00 NY of d+1
        return q, end
    rule = {"1h": "1h", "4h": "4h"}[tf]; q = m.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}).dropna()
    return q, q.index + pd.Timedelta(rule)


def htf_trend(q_end_times, htf_close, htf_end):
    ema = htf_close.ewm(span=20, adjust=False).mean(); tr = np.sign(htf_close - ema).values
    k = np.searchsorted(htf_end.asi8, q_end_times.asi8, side="right") - 1
    out = np.where(k >= 20, tr[np.clip(k, 0, None)], 0.0); return out


for inst in ("XAUUSD", "EURUSD", "USDJPY"):
    b = load_gold(LO, HI) if inst == "XAUUSD" else load_range(inst, LO, HI)
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1)
    v = D.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
    tick = 0.01 if inst == "XAUUSD" else (0.001 if inst == "USDJPY" else 0.00001)
    dq, dend = bars(m, "1d"); wk = dq.c.groupby(pd.DatetimeIndex(dq.index).to_period("W-FRI")).last()
    wend = (wk.index.to_timestamp(how="end").normalize() + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC")
    print(f"{inst}: minute bars {len(m)}, FX days {len(dq)}", flush=True)
    for tf in ("1h", "4h", "1d"):
        q, qend = (dq, dend) if tf == "1d" else bars(m, tf)
        o, h, l, c = (q[k].values.astype(np.float64) for k in "ohlc")
        tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr).rolling(14).mean().values
        cost = (q.sp.values + 0.07) if inst == "XAUUSD" else (q.sp.values + COMM[inst] * o)
        trend = htf_trend(pd.DatetimeIndex(qend), dq.c.reset_index(drop=True).set_axis(dend), dend) if tf == "4h" else (htf_trend(pd.DatetimeIndex(qend), wk.set_axis(wend), wend) if tf == "1d" else None)
        for ln in ((16,) if tf == "1h" else (4, 8, 16)):
            sig, p1, p6 = detect(h, l, ln); i = np.where(sig != 0)[0]; e = i + 1; s = sig[i].astype(float)
            if tf == "1h":
                R = sim(o, h, l, c, atr, cost, e, s, p1[i], p6[i], "E1", tick); partR.append(pd.DataFrame(dict(inst=inst, R=R, t=q.index[np.clip(e, 0, len(q) - 1)])).dropna()); continue
            for ex in ("E1", "E2"):
                R = sim(o, h, l, c, atr, cost, e, s, p1[i], p6[i], ex, tick)
                for mt in ("M0", "M1", "M2"):
                    keep = np.ones(len(e), bool) if mt == "M0" else ((trend[i] == s) if mt == "M1" else (trend[i] == -s))
                    ok = keep & ~np.isnan(R); Rv = R[ok]
                    if CHECK and f"{inst}|{tf}|{ln}|{ex}|{mt}" not in os.environ.get("FXR19_CELLS", ""): continue
                    if len(Rv) < 20: continue
                    nl, ns_ = (ok & (s > 0)).sum(), (ok & (s < 0)).sum()
                    rec = dict(inst=inst, tf=tf, len=ln, exit=ex, mtf=mt, n=len(Rv), R=Rv.mean(), win=(Rv > 0).mean(), p=stats.ttest_1samp(Rv, 0, alternative="greater").pvalue,
                               long=R[ok & (s > 0)].mean() if nl else np.nan, short=R[ok & (s < 0)].mean() if ns_ else np.nan, nl=nl, ns=ns_, usd15=Rv.sum() * 15 / 9)
                    if ex == "E2" and not CHECK:
                        ctl = [np.nanmean(sim(o, h, l, c, atr, cost, e[keep], rng.choice([-1.0, 1.0], keep.sum()), p1[i][keep], p6[i][keep], "E2", tick)) for _ in range(100)]
                        rec["rand95"] = np.percentile(ctl, 95)
                    cells.append(rec)
        print(inst, tf, "done", flush=True)
PR = pd.concat(partR); PRw = PR[PR.t >= "2021-01-01"] if CHECK else PR
pp = stats.ttest_1samp(PRw.R, 0, alternative="greater").pvalue; per = PRw.groupby("inst").R.mean()
print(f"\nPART R (1h, length 16, E1) {'CHECK 2021-25' if CHECK else '2006-14'}: trades {len(PRw)}, mean R {PRw.R.mean():+.3f} (p {pp:.4f}), per instrument {per.round(3).to_dict()} (n {PRw.groupby('inst').size().to_dict()}) -> "
      f"{'PASS' if PRw.R.mean() > 0 and pp < .05 and (per > 0).sum() >= 2 else 'FAIL'}")
G = pd.DataFrame(cells); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 200)
if CHECK:
    if len(G): G["holm"] = multipletests(G.p, method="holm")[1]; print(G.round(3).to_string(index=False))
    sys.exit()
G["bh"] = multipletests(G.p, method="fdr_bh")[1]
print(G.round(3).to_string(index=False))
both = ((G.nl < 10) | (G.long > 0)) & ((G.ns < 10) | (G.short > 0))
surv = G[(G.R > 0) & (G.bh < .10) & both & ((G.exit == "E1") | (G.R > G.rand95))]
print(f"\nPART B: cells {len(G)}, positive {(G.R > 0).sum()}, p<.05 {(G.p < .05).sum()}, best q {G.bh.min():.3f}, survivors {len(surv)}")
for k in ("tf", "len", "exit", "mtf", "inst"): print(f"   mean R by {k}:", G.groupby(k).R.mean().round(3).to_dict())
if len(surv): print(surv.round(3).to_string(index=False))
G.to_csv(ROOT / "reports/phase4/FXR_19_cells.csv", index=False)
