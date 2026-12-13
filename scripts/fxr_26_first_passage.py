"""FXR-26 per reports/PREREG_FXR_26_FIRST_PASSAGE_PROBABILITY.md: first-passage probability engine.

P(+1 ATR before -1 ATR | 12 causal features), logistic + LightGBM, per instrument; trade when p-hat clears the
cost-adjusted break-even. Discovery: FX/metals train 2015-18 -> test 2019-20; MNQ train 2020-21 -> test 2022.
Run with CHECK=1 only for cells that passed (check years: FX 2021-23, MNQ 2023-25), nothing changed.

Construction details fixed before results (not in the prereg text, disclosed): FX horizons stop at any gap > 2 h
(weekends); GBPUSD/AUDUSD commission 0.70 bp round trip; silver $0.035/oz round trip; MNQ features computed within
each calendar year (per-year roll adjustment); the MNQ 'both test years' rule uses 2022 H1/H2; the 1:2 bracket is
reported by re-simulating the same trades with a 2 ATR target; p-values are day-clustered.
"""
import os, sys, pickle
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
CHECK = os.environ.get("CHECK") == "1"
ONLY = [s for s in os.environ.get("ONLY", "").split(",") if s]
MNQ_PKL = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\reports\_intraday_cache\rth_days.pkl")
FX = ["XAUUSD", "XAGUSD", "EURUSD", "USDJPY", "GBPUSD", "AUDUSD"]
COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4, "GBPUSD": 0.70e-4, "AUDUSD": 0.70e-4}
FEATS = ["r1", "r4", "r16", "r64", "srng", "dema", "volr", "rsi", "streak", "dpdh", "dpdl", "hs", "hc"]
# Discovery: train < test start, test = test years. CHECK: the SAME train years (model unchanged), test = check years.
FXSPAN = ("2015-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
MNQY = (2020, 2025) if CHECK else (2020, 2022)
FXTRAIN_END, MNQTRAIN_END = "2019-01-01", "2022-01-01"
FXTEST0, MNQTEST0 = ("2021-01-01", "2023-01-01") if CHECK else ("2019-01-01", "2022-01-01")


# ---------------------------------------------------------------- labeler (boundary-tested)
@njit(cache=True)
def label(o, h, l, c, A, ent, endi, k_up):
    """For each entry bar index i (signal at close of i, entry at open of i+1): first passage of +k_up*A / -A
    (long view) and of -k_up*A / +A (short view). Returns long R gross, short R gross, y (1 up-first, 0 down-first,
    -1 ambiguous/timeout) for the symmetric 1:1 case when k_up == 1."""
    n = len(ent); RL = np.zeros(n); RS = np.zeros(n); Y = np.full(n, -1.0)
    for t in range(n):
        i = ent[t]; e = o[i + 1]; a = A[i]
        # long side
        up, dn = e + k_up * a, e - a; done = False
        for j in range(i + 1, endi[t] + 1):
            hu = h[j] >= up; hd = l[j] <= dn
            if j > i + 1 and o[j] >= up: RL[t] = (o[j] - e) / a; done = True; break
            if j > i + 1 and o[j] <= dn: RL[t] = (o[j] - e) / a; done = True; break
            if hu and hd: RL[t] = -1.0; done = True; break
            if hd: RL[t] = -1.0; done = True; break
            if hu: RL[t] = k_up; done = True; break
        if not done: RL[t] = (c[endi[t]] - e) / a
        # short side
        dn2, up2 = e - k_up * a, e + a; done = False
        for j in range(i + 1, endi[t] + 1):
            hu = h[j] >= up2; hd = l[j] <= dn2
            if j > i + 1 and o[j] <= dn2: RS[t] = (e - o[j]) / a; done = True; break
            if j > i + 1 and o[j] >= up2: RS[t] = (e - o[j]) / a; done = True; break
            if hu and hd: RS[t] = -1.0; done = True; break
            if hu: RS[t] = -1.0; done = True; break
            if hd: RS[t] = k_up; done = True; break
        if not done: RS[t] = (e - c[endi[t]]) / a
        # symmetric probability label
        if k_up == 1.0:
            for j in range(i + 1, endi[t] + 1):
                hu = h[j] >= e + a or (j > i + 1 and o[j] >= e + a); hd = l[j] <= e - a or (j > i + 1 and o[j] <= e - a)
                if hu and hd:
                    if j > i + 1 and o[j] >= e + a: Y[t] = 1.0
                    elif j > i + 1 and o[j] <= e - a: Y[t] = 0.0
                    break
                if hu: Y[t] = 1.0; break
                if hd: Y[t] = 0.0; break
    return RL, RS, Y


def boundary():
    # bars: 0..3 flat at 100, entry at open of bar 1 = 100, A=1
    o = np.array([100, 100, 100.2, 100.5, 100.9, 99.0, 100.0]); h = o + 0.3; l = o - 0.3; c = o.copy()
    h[4] = 101.2  # bar 4 touches +1 (101) first
    A = np.ones(7); ent = np.array([0]); endi = np.array([6])
    RL, RS, Y = label(o, h, l, c, A, ent, endi, 1.0)
    assert Y[0] == 1 and abs(RL[0] - 1) < 1e-9 and abs(RS[0] + 1) < 1e-9, (RL, RS, Y)
    l2 = l.copy(); l2[4] = 98.9   # bar 4 touches both -> ambiguous, both sides stopped
    RL, RS, Y = label(o, h, l2, c, A, ent, endi, 1.0)
    assert Y[0] == -1 and RL[0] == -1 and RS[0] == -1, (RL, RS, Y)
    o3 = o.copy(); o3[3] = 98.5; h3 = o3 + 0.3; l3 = o3 - 0.3   # gap through the stop at bar 3 open
    RL, RS, Y = label(o3, h3, l3, o3, A, ent, endi, 1.0)
    assert Y[0] == 0 and abs(RL[0] + 1.5) < 1e-9 and abs(RS[0] - 1.5) < 1e-9, (RL, RS, Y)
    o4 = np.full(7, 100.0); RL, RS, Y = label(o4, o4 + .1, o4 - .1, o4, A, ent, endi, 1.0)   # timeout
    assert Y[0] == -1 and RL[0] == 0 and RS[0] == 0
    RL, RS, Y = label(o, h, l, c, A, ent, endi, 2.0)  # 1:2: long target 102 never hit; low of bar 5 = 98.7 <= 99 -> stop
    assert RL[0] == -1, RL
    print("boundary: labeler PASS (up-first, ambiguous, gap-through, timeout, 1:2)")


# ---------------------------------------------------------------- features
def features(q, day):
    """q: 15-minute bars (o,h,l,c) with a tz-aware NY index of bar END; day: session key per bar."""
    c = q.c; pc = c.shift(1)
    tr = pd.concat([q.h - q.l, (q.h - pc).abs(), (q.l - pc).abs()], axis=1).max(axis=1)
    A = tr.ewm(alpha=1 / 14, adjust=False).mean(); A200 = tr.rolling(200).mean()
    f = pd.DataFrame(index=q.index)
    for k in (1, 4, 16, 64): f[f"r{k}"] = (c - c.shift(k)) / A
    g = q.groupby(day.values)
    shi = g.h.cummax().values; slo = g.l.cummin().values; rng = shi - slo
    f["srng"] = np.where(rng > 0, (c.values - slo) / np.where(rng > 0, rng, 1), 0.5)
    f["dema"] = (c - c.ewm(span=50, adjust=False).mean()) / A
    f["volr"] = A / A200
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    f["rsi"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    s = np.sign(d.fillna(0).values); st = np.zeros(len(s))
    for i in range(1, len(s)):
        st[i] = (st[i - 1] + s[i] if s[i] != 0 and np.sign(st[i - 1]) == s[i] else s[i])
    f["streak"] = st
    dh = q.groupby(day.values).h.max(); dl = q.groupby(day.values).l.min()
    keys = pd.Index(sorted(dh.index)); pos = keys.get_indexer(day.values)
    pdh = np.where(pos > 0, dh.reindex(keys).values[np.clip(pos - 1, 0, None)], np.nan)
    pdl = np.where(pos > 0, dl.reindex(keys).values[np.clip(pos - 1, 0, None)], np.nan)
    f["dpdh"] = (c.values - pdh) / A.values; f["dpdl"] = (c.values - pdl) / A.values
    hr = q.index.hour + q.index.minute / 60
    f["hs"] = np.sin(2 * np.pi * hr / 24); f["hc"] = np.cos(2 * np.pi * hr / 24)
    return f, A


def build_fx(inst, span):
    from engine.corpus import load_range
    from engine.gold_corpus import load_gold, load_metal
    from engine.movements import detector as Dt
    b = load_gold(*span) if inst == "XAUUSD" else (load_metal("xagusd", *span) if inst == "XAGUSD" else load_range(inst, *span))
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(span[1], tz="UTC") + pd.Timedelta(days=1)
    v = Dt.prepare(b); v = v[v.valid].copy(); v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    m = pd.DataFrame({"o": v.open + v.sp / 2, "h": v.high + v.sp / 2, "l": v.low + v.sp / 2, "c": v.close + v.sp / 2, "sp": v.sp})
    q = m.resample("15min").agg({"o": "first", "h": "max", "l": "min", "c": "last", "sp": "first"}).dropna()
    q.index = (q.index + pd.Timedelta("15min")).tz_convert("America/New_York")
    day = pd.Series((q.index - pd.Timedelta(hours=17)).normalize().tz_localize(None), index=q.index)
    f, A = features(q, day)
    n = len(q); gap = np.r_[0, np.diff(q.index.asi8) / 6e10] > 120
    seg = np.cumsum(gap); seglast = pd.Series(np.arange(n)).groupby(seg).transform("max").values
    rt = 0.07 if inst == "XAUUSD" else (0.035 if inst == "XAGUSD" else None)
    cost = q.sp.values + (rt if rt is not None else COMM[inst] * q.o.values)
    idx = np.arange(n); ok = (idx >= 200) & (idx % 4 == 0) & (idx < seglast) & f[FEATS].notna().all(axis=1).values
    ent = idx[ok]; endi = np.minimum(ent + 32, seglast[ent])
    return q, f, A.values, cost, ent, endi, day


def build_mnq(years):
    D = pickle.load(open(MNQ_PKL, "rb"))
    out = []
    for y in range(years[0], years[1] + 1):
        g = pd.concat([D[k] for k in sorted(D) if pd.Timestamp(k).year == y]).sort_index(); g = g[~g.index.duplicated()]
        dkey = g.index.normalize().tz_localize(None); mins = (g.index.hour * 60 + g.index.minute) - 570
        key = pd.MultiIndex.from_arrays([dkey, mins // 15])
        q = g.groupby(key).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), t=("close", lambda x: x.index.max()))
        ix = pd.DatetimeIndex(q.t.values) + pd.Timedelta("1min")
        q.index = ix.tz_localize("America/New_York") if ix.tz is None else ix.tz_convert("America/New_York"); q = q.drop(columns="t")
        day = pd.Series(q.index.normalize().tz_localize(None), index=q.index)
        f, A = features(q, day)
        out.append((q, f, A, day))
    q = pd.concat([x[0] for x in out]); f = pd.concat([x[1] for x in out]); A = pd.concat([x[2] for x in out]); day = pd.concat([x[3] for x in out])
    ny = np.concatenate([np.arange(len(x[0])) for x in out])
    n = len(q); dv = day.values
    last = pd.Series(np.arange(n)).groupby(dv).transform("max").values
    idx = np.arange(n); ok = (ny >= 200) & (idx % 4 == 0) & (idx < last) & f[FEATS].notna().all(axis=1).values
    ent = idx[ok]; endi = last[ent]
    return q, f, A.values, np.full(n, 1.5), ent, endi, day


# ---------------------------------------------------------------- models and evaluation
def fit_predict(Xtr, ytr, Xte, kind):
    if kind == "logit":
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        sc = StandardScaler().fit(Xtr); m = LogisticRegression(max_iter=2000).fit(sc.transform(Xtr), ytr)
        return m.predict_proba(sc.transform(Xte))[:, 1]
    import lightgbm as lgb
    m = lgb.LGBMClassifier(n_estimators=200, max_depth=3, learning_rate=0.05, min_child_samples=200, verbose=-1, random_state=0)
    m.fit(Xtr, ytr); return m.predict_proba(Xte)[:, 1]


def cluster_p(r, days):
    if len(r) < 10: return np.nan, np.nan
    N = len(r); mu = r.mean(); S = pd.Series(r - mu).groupby(days).sum().values
    se = np.sqrt((S ** 2).sum()) / N; t = mu / se if se > 0 else 0.0
    return t, 1 - stats.norm.cdf(t)


def run_inst(inst, rng):
    if inst == "MNQ":
        q, f, A, cost, ent, endi, day = build_mnq(MNQY); test0, tr_end = MNQTEST0, MNQTRAIN_END
    else:
        q, f, A, cost, ent, endi, day = build_fx(inst, FXSPAN); test0, tr_end = FXTEST0, FXTRAIN_END
    o, h, l, c = (q[k].values.astype(float) for k in "ohlc")
    RL, RS, Y = label(o, h, l, c, A, ent, endi, 1.0)
    RL2, RS2, _ = label(o, h, l, c, A, ent, endi, 2.0)
    cR = cost[ent + 1] / A[ent]                      # cost in R (spread at the entry bar)
    t_ent = q.index[ent]; X = f[FEATS].values[ent]
    t0 = pd.Timestamp(test0, tz="America/New_York")
    tr = (t_ent < pd.Timestamp(tr_end, tz="America/New_York") - pd.Timedelta(days=1)) & (Y >= 0); te = t_ent >= t0
    base = Y[tr].mean()
    res = []
    for kind in ("logit", "lgbm"):
        p = fit_predict(X[tr], Y[tr].astype(int), X[te], kind)
        yt = Y[te]; lab = yt >= 0
        from sklearn.metrics import roc_auc_score
        auc = roc_auc_score(yt[lab], p[lab]) if lab.sum() > 50 else np.nan
        m = cR[te] / 2 + 0.02
        lo = p >= 0.5 + m; sh = p <= 0.5 - m
        R = np.where(lo, RL[te] - cR[te], np.where(sh, RS[te] - cR[te], np.nan)); tk = ~np.isnan(R)
        R2 = np.where(lo, RL2[te] - cR[te], np.where(sh, RS2[te] - cR[te], np.nan))
        dd = day.values[ent][te]; yrs = t_ent[te].year.values
        tstat, pv = cluster_p(R[tk], dd[tk])
        if inst == "MNQ" and not CHECK:
            per = np.where(t_ent[te].month <= 6, "H1", "H2")
        else:
            per = yrs.astype(str)
        byp = pd.Series(R[tk]).groupby(per[tk]).mean().to_dict() if tk.sum() else {}
        # random-direction control on the same traded entries
        if tk.sum() >= 10:
            Lr = RL[te][tk] - cR[te][tk]; Sr = RS[te][tk] - cR[te][tk]
            sims = [np.where(rng.random(tk.sum()) < 0.5, Lr, Sr).mean() for _ in range(1000)]
            r95 = float(np.percentile(sims, 95))
        else:
            r95 = np.nan
        # calibration deciles
        if lab.sum() > 200:
            qd = pd.qcut(p[lab], 10, labels=False, duplicates="drop")
            cal = pd.DataFrame({"p": p[lab], "y": yt[lab], "d": qd}).groupby("d").agg(p=("p", "mean"), y=("y", "mean"))
            calstr = " ".join(f"{a:.2f}/{b:.2f}" for a, b in zip(cal.p, cal.y))
        else:
            calstr = ""
        res.append(dict(inst=inst, model=kind, n_train=int(tr.sum()), base_up=round(base, 4), test_up=round(float(yt[lab].mean()), 4),
                        auc=round(auc, 4), n_trades=int(tk.sum()), long=int(lo.sum()), short=int(sh.sum()),
                        R=round(float(np.nanmean(R)), 4) if tk.sum() else np.nan, t=round(tstat, 2) if tk.sum() >= 10 else np.nan,
                        p=pv, rand95=round(r95, 4) if r95 == r95 else np.nan,
                        R12=round(float(np.nanmean(R2)), 4) if tk.sum() else np.nan,
                        win=round(float((R[tk] > 0).mean()), 3) if tk.sum() else np.nan,
                        cost_R_med=round(float(np.median(cR[te])), 3),
                        by_period=" ".join(f"{k}:{v:+.3f}" for k, v in sorted(byp.items())), calib=calstr))
        print(res[-1], flush=True)
    return res


def main():
    boundary()
    rng = np.random.default_rng(26)
    insts = ONLY or (["MNQ"] + FX)
    rows = []
    for s in insts:
        rows += run_inst(s, rng)
    D = pd.DataFrame(rows)
    pv = D.p.fillna(1).values
    D["bh"] = multipletests(pv, method="fdr_bh")[1]
    def passes(r):
        pers = [float(x.split(":")[1]) for x in r.by_period.split()] if r.by_period else []
        return bool(r.auc > 0.52 and r.R > 0 and r.bh < 0.10 and len(pers) >= 2 and all(x > 0 for x in pers) and r.R > r.rand95)
    D["PASS"] = [passes(r) for r in D.itertuples()]
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print("\n=== FXR-26", "CHECK" if CHECK else "DISCOVERY (test years)", "===")
    print(D.drop(columns=["calib"]).to_string(index=False))
    print("\ncalibration (decile mean p-hat / realised up-first):")
    for r in D.itertuples(): print(f"  {r.inst:7s} {r.model:5s} {r.calib}")
    print("\nPASS cells:", D[D.PASS][["inst", "model"]].values.tolist())
    D.to_csv(ROOT / "reports" / "phase4" / ("FXR_26_check_cells.csv" if CHECK else "FXR_26_cells.csv"), index=False)


if __name__ == "__main__":
    main()
