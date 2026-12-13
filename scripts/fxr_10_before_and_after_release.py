"""FXR-10 per reports/PREREG_FXR_10_BEFORE_AND_AFTER_RELEASE.md. Discovery prices 2014-2020 (2014 = stop warm-up only).
FXR10_CHECK="part|rel|inst|entry|exit;..." runs the one-shot 2021-2023 check of frozen survivors."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.gold_corpus import load_gold

CHECK = os.environ.get("FXR10_CHECK")
LO, HI = ("2021-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True)
REL = {"Nonfarm Payrolls": "NFP", "CPI (MoM)": "CPI", "Retail Sales (MoM)": "RS"}
EV = []
for src, lab in REL.items():
    s = M[M.source == "CAL " + src].dropna(subset=["cons"]).sort_values("t").reset_index(drop=True)
    s["day"] = s.t.dt.tz_convert("America/New_York").dt.normalize(); s["t"] = (s.day + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
    s["prev"] = s.value.shift(1); s["sur"] = s.value - s.cons; s["z"] = s.sur / s.sur.shift(1).rolling(24, min_periods=12).std()
    s["S1"] = np.sign(s.cons - s.prev); s["rel"] = lab; EV.append(s)
EV = pd.concat(EV).reset_index(drop=True)
INST = {"XAUUSD": -1, "USDJPY": 1, "EURUSD": -1}                     # instrument direction of "stronger US"
BENT = ["B1", "B2", "B3", "B4", "B5"]; AENT = {"08:31": (8, 31), "08:35": (8, 35), "08:45": (8, 45), "09:00": (9, 0)}
BEX = {"08:45": (8, 45), "09:30": (9, 30)}; AEX = {"10:00": (10, 0), "12:00": (12, 0), "16:00": (16, 0)}
rng = np.random.default_rng(2026112910)
at = lambda day, hm: (day + pd.Timedelta(hours=hm[0], minutes=hm[1])).tz_convert("UTC")
cells = []
for inst, usd in INST.items():
    p0 = str(pd.Timestamp(LO) - pd.Timedelta(days=400))[:10]
    bb = load_gold(p0, HI) if inst == "XAUUSD" else load_range(inst, p0, HI)
    bb = bb[~bb.index.duplicated()].sort_index(); assert bb.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=2)
    ts = bb.index.asi8; o, h, l, c = (bb[x].values for x in ("open", "high", "low", "close")); sp = bb.spread.ffill().values
    comm = (lambda e: 0.07) if inst == "XAUUSD" else (lambda e: 0.70e-4 * o[e])
    ix = lambda t: (lambda i: i if i < len(ts) and abs(ts[i] - t.value) <= 120e9 else None)(np.searchsorted(ts, t.value))
    q15 = bb[["open", "high", "low", "close"]].resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    r8 = q15.high.rolling(8).max() - q15.low.rolling(8).min(); thr = r8.rolling("20D").median().shift(1)
    q4 = bb.close.resample("4h").last().dropna(); ema = q4.ewm(span=20, adjust=False).mean()

    def sim(e, x, sd, D):
        ent = o[e] + (sp[e] if sd > 0 else 0); stop = ent - sd * D
        for j in range(e, x + 1):
            if sd > 0 and l[j] <= stop: return l[j] - ent, ent
            if sd < 0 and h[j] + sp[j] >= stop: return ent - (h[j] + sp[j]), ent
        return ((c[x] - ent) if sd > 0 else (ent - (c[x] + sp[x]))), ent

    def entry_point(r, en, side):
        """returns (entry index, stop distance or None for the median rule)"""
        if en == "B1": return ix(at(r.day - pd.Timedelta(days=1), (16, 0))), None
        if en in ("B2", "B5"):
            e = ix(at(r.day, (8, 0)))
            if en == "B5":
                k = q4.index.searchsorted(at(r.day, (8, 0)) - pd.Timedelta(hours=4), side="right") - 1
                if k < 20 or e is None: return None, None
                if np.sign(q4.iloc[k] - ema.iloc[k]) != side: return None, None
            return e, None
        if en == "B3": return ix(at(r.day, (8, 25))), None
        w0, w1 = at(r.day - pd.Timedelta(days=1), (16, 0)), at(r.day, (8, 15))         # B4
        kk = np.where((q15.index >= w0) & (q15.index <= w1))[0]
        for k in kk:
            if k < 9 or not np.isfinite(thr.iloc[k - 1]) or r8.iloc[k - 1] > 0.6 * thr.iloc[k - 1]: continue
            hi_, lo_ = q15.high.iloc[k - 8:k].max(), q15.low.iloc[k - 8:k].min(); cl = q15.close.iloc[k]
            if (side > 0 and cl > hi_) or (side < 0 and cl < lo_):
                e = ix(q15.index[k] + pd.Timedelta(minutes=15))
                if e is None: return None, None
                ent = o[e] + (sp[e] if side > 0 else 0); D = (ent - lo_) if side > 0 else (hi_ + sp[e] - ent)
                return (e, D) if D > 0 else (None, None)
        return None, None

    def cellrun(part, rel, en, xn, rows_ev):
        tr = []
        for _, r in rows_ev.iterrows():
            dirc = r.S1 if part == "B" else np.sign(r.z)
            if not np.isfinite(dirc) or dirc == 0 or (part == "A" and abs(r.z) < .5): continue
            side = usd * dirc
            e, D = entry_point(r, en, side) if part == "B" else (ix(at(r.day, AENT[en])), None)
            x = ix(at(r.day, (BEX if part == "B" else AEX)[xn])); p = ix(r.t - pd.Timedelta(minutes=1))
            if e is None or x is None or x <= e: continue
            if D is None:                                                                  # median |move| over the same window, prior 12 releases
                pr = EV[(EV.rel == rel) & (EV.t < r.t - pd.Timedelta(days=20))].tail(12); mv = []
                for _, q in pr.iterrows():
                    eq = entry_point(q, en, side)[0] if part == "B" and en != "B4" else ix(at(q.day, AENT[en])) if part == "A" else None
                    xq = ix(at(q.day, (BEX if part == "B" else AEX)[xn]))
                    if eq is not None and xq is not None: mv.append(abs(c[xq] - c[eq]))
                if len(mv) < 8: continue
                D = float(np.median(mv))
            if not D > 0: continue
            g, ent = sim(e, x, side, D); cm = comm(e)
            tr.append(dict(t=r.t, absz=abs(r.z) if np.isfinite(r.z) else np.nan, R=(g - cm) / D, Rp=(sim(e, x, 1., D)[0] - cm) / D, Rm=(sim(e, x, -1., D)[0] - cm) / D,
                           pre=side * (c[p] - o[e]) / D if p is not None and p > e else np.nan, post=side * (c[x] - c[max(p, e)]) / D if p is not None else np.nan))
        return pd.DataFrame(tr)

    W = EV[(EV.t >= pd.Timestamp(LO, tz="UTC")) & (EV.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))]
    if CHECK:
        for item in CHECK.split(";"):
            part, rel, ins, en, xn = item.split("|")
            if ins != inst: continue
            T = cellrun(part, rel, en, xn, W[W.rel == rel])
            cells.append(dict(part=part, rel=rel, inst=inst, entry=en, exit=xn, n=len(T), R=T.R.mean(), win=(T.R > 0).mean(),
                              p=stats.ttest_1samp(T.R, 0, alternative="greater").pvalue, usd15=T.R.sum() * 15 / 3))
        continue
    for rel in REL.values():
        Wr = W[W.rel == rel]
        for part, ents, exs in (("B", BENT, BEX), ("A", list(AENT), AEX)):
            for en in ents:
                for xn in exs:
                    T = cellrun(part, rel, en, xn, Wr)
                    if len(T) < 8: continue
                    ctl = [np.where(rng.random(len(T)) < .5, T.Rp, T.Rm).mean() for _ in range(1000)]
                    big = T.absz >= T.absz.median()
                    cells.append(dict(part=part, rel=rel, inst=inst, entry=en, exit=xn, n=len(T), R=T.R.mean(), win=(T.R > 0).mean(),
                                      aw=T.R[T.R > 0].mean(), al=T.R[T.R < 0].mean(), p=stats.ttest_1samp(T.R, 0, alternative="greater").pvalue,
                                      rand95=np.percentile(ctl, 95), strongUS=(T.Rp if usd > 0 else T.Rm).mean(), pre=T.pre.mean(), post=T.post.mean(),
                                      R_bigz=T.R[big].mean() if part == "A" else np.nan, usd15=T.R.sum() * 15 / 6))
    print(f"{inst} done", flush=True)
G = pd.DataFrame(cells); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
if CHECK:
    G["holm"] = multipletests(G.p, method="holm")[1]; G["result"] = np.where((G.R > 0) & (G.holm < .05), "PASS", "FAIL")
    print(G.round(3).to_string(index=False)); sys.exit()
G["bh"] = G.groupby("part").p.transform(lambda p: multipletests(p, method="fdr_bh")[1])
print(G.round(3).to_string(index=False))
NB = {"B": {"B1": ["B2"], "B2": ["B1", "B3"], "B3": ["B2"], "B4": ["B2", "B3"], "B5": ["B2", "B3"]},
      "A": {"08:31": ["08:35"], "08:35": ["08:31", "08:45"], "08:45": ["08:35", "09:00"], "09:00": ["08:45"]}}
surv = []
for i, g in G.iterrows():
    sub = G[(G.part == g.part) & (G.rel == g.rel) & (G.inst == g.inst) & (G.exit == g.exit)]
    nb = all((sub[sub.entry == e_].R > 0).all() and (sub.entry == e_).any() for e_ in NB[g.part][g.entry])
    if g.R > 0 and g.bh < .10 and g.R > g.rand95 and g.R > g.strongUS and nb: surv.append(i)
for part in ("B", "A"):
    x = G[G.part == part]; print(f"PART {part}: cells {len(x)}, positive {(x.R > 0).sum()}, p<.05 {(x.p < .05).sum()}, best q {x.bh.min():.3f}; "
                                 f"mean R by instrument {x.groupby('inst').R.mean().round(3).to_dict()}; by release {x.groupby('rel').R.mean().round(3).to_dict()}")
print("mean R by part-B entry:", G[G.part == "B"].groupby("entry").R.mean().round(3).to_dict(), "| part-A entry:", G[G.part == "A"].groupby("entry").R.mean().round(3).to_dict())
print("SURVIVORS:", G.loc[surv, ["part", "rel", "inst", "entry", "exit", "n", "R", "p", "bh"]].round(3).to_string(index=False) if surv else 0)
G.to_csv(ROOT / "reports/phase4/FXR_10_cells.csv", index=False)
