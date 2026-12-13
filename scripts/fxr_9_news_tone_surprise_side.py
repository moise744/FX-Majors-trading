"""FXR-9 per reports/PREREG_FXR_9_NEWS_TONE_SURPRISE_SIDE_GOLD.md. Discovery 2015-2020 (prices 2015-2020 for the gold/FX scale part).
FXR9_CHECK=1: one-shot calendar check 2021-2023 (GDELT ends 2023-12-31), no prices."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

CHECK = os.environ.get("FXR9_CHECK") == "1"
Y0, Y1 = (2020, 2023) if CHECK else (2015, 2020)
G = pd.concat([pd.read_parquet(ROOT / f"data/gdelt/agg_{y}.parquet") for y in range(Y0, Y1 + 1)])
G = G[G.region == "US"].copy(); G["t"] = pd.to_datetime(G.first_known, utc=True); G = G.sort_values("t")
G["tw"] = G.tone_mean * G.n_events; G["gw"] = G.goldstein_mean * G.n_events
G["day"] = G.t.dt.tz_convert("America/New_York").dt.normalize()
DAY = G.groupby("day").agg(n=("n_events", "sum"), tw=("tw", "sum"), gw=("gw", "sum")); DAY["tone"] = DAY.tw / DAY.n; DAY["gold"] = DAY.gw / DAY.n
ct, cn, ctw, cgw = G.t.values, G.n_events.cumsum().values, G.tw.cumsum().values, G.gw.cumsum().values


def window(a, b):
    i, j = np.searchsorted(ct, a.to_datetime64()), np.searchsorted(ct, b.to_datetime64())
    if j - i < 50: return np.nan, np.nan
    n = cn[j - 1] - (cn[i - 1] if i else 0)
    return (ctw[j - 1] - (ctw[i - 1] if i else 0)) / n, (cgw[j - 1] - (cgw[i - 1] if i else 0)) / n


A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True)
REL = {"Nonfarm Payrolls": "NFP", "CPI (MoM)": "CPI", "Retail Sales (MoM)": "RS"}
rows = []
for src, lab in REL.items():
    s = M[M.source == "CAL " + src].dropna(subset=["cons"]).sort_values("t").reset_index(drop=True)
    s["t"] = (s.t.dt.tz_convert("America/New_York").dt.normalize() + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
    for k in range(1, len(s)):
        r, pv = s.iloc[k], s.iloc[k - 1]
        if not (Y0 + (1 if CHECK else 0) <= r.t.year <= Y1): continue
        cut = r.t.tz_convert("America/New_York").normalize().tz_convert("UTC")
        nt, ng = window(pv.t, cut)
        ref = DAY.loc[(DAY.index >= (pv.t - pd.Timedelta(days=90)).tz_convert("America/New_York").normalize()) & (DAY.index < pv.t.tz_convert("America/New_York").normalize())]
        if len(ref) < 60 or not np.isfinite(nt): continue
        rows.append(dict(rel=lab, t=r.t, out=np.sign(r.value - r.cons), sur=r.value - r.cons,
                         zt=(nt - ref.tone.mean()) / ref.tone.std(), zg=(ng - ref.gold.mean()) / ref.gold.std()))
X = pd.DataFrame(rows); lab = "CHECK 2021-23" if CHECK else "DISCOVERY 2015-20"
b = X.iloc[len(X) // 2]; print(f"boundary {b.rel} {b.t:%Y-%m-%d}: tone z {b.zt:+.2f}, Goldstein z {b.zg:+.2f}, outcome {b.out:+.0f}")
print(f"{lab}: releases scored {len(X)} ({X.rel.value_counts().to_dict()}), ties {(X.out == 0).mean():.0%}")
res = []
for z in ("zt", "zg"):
    d = X[X.out != 0]; h = np.sign(d[z]) == d.out; p = stats.binomtest(int(h.sum()), len(d), .5, alternative="greater").pvalue; res.append(p)
    per = h.groupby(d.rel).mean().round(3).to_dict(); q = pd.qcut(d[z].abs(), 3, labels=["small", "mid", "large"])
    print(f"{lab} {'tone' if z == 'zt' else 'Goldstein'}: calls {len(d)}, same side {h.mean():.1%}, p {p:.4f}; per release {per}; by |z| tercile {h.groupby(q).mean().round(2).to_dict()}")
    print("   by year:", h.groupby(d.t.dt.year).mean().round(2).to_dict())
hol = multipletests(res, method="holm")[1]
d = X[X.out != 0]; per_ok = ((np.sign(d.zt) == d.out).groupby(d.rel).mean() > .5).all()
print(f"T1 tone: Holm {hol[0]:.4f}, every release > 50% {per_ok} -> {'PASS' if hol[0] < .05 and per_ok else 'FAIL'}; Goldstein Holm {hol[1]:.4f}")
if CHECK: sys.exit()
# ---- gold / FX scale (descriptive), prices 2015-2020
from engine.corpus import load_range
from engine.gold_corpus import load_gold
for inst, sgn in (("USDJPY", 1), ("EURUSD", -1), ("XAUUSD", -1)):
    bb = load_gold("2015-01-01", "2020-12-31") if inst == "XAUUSD" else load_range(inst, "2015-01-01", "2020-12-31")
    bb = bb[~bb.index.duplicated()].sort_index(); assert bb.index.max() < pd.Timestamp("2021-01-02", tz="UTC")
    ts, c, sp = bb.index.asi8, bb.close.values, bb.spread.ffill().values
    ix = lambda t: (lambda i: i if i < len(ts) and abs(ts[i] - t.value) <= 120e9 else None)(np.searchsorted(ts, t.value))
    for rl in REL.values():
        out = []
        for _, r in X[(X.rel == rl) & (X.out != 0)].iterrows():
            i0, i1 = ix(r.t - pd.Timedelta(minutes=1)), ix(r.t + pd.Timedelta(minutes=15))
            if i0 is None or i1 is None: continue
            mv = sgn * (c[i1] - c[i0]) / c[i0] * 1e4; cost = sp[i0] / c[i0] * 1e4 + (0.07 / c[i0] * 1e4 if inst == "XAUUSD" else 0.70)
            out.append((r.sur, r.out, mv, cost))
        O = pd.DataFrame(out, columns=["sur", "out", "mv", "cost"]); rho, p = stats.spearmanr(O.sur, O.mv)
        print(f"scale {inst} {rl}: n {len(O)}, Spearman(surprise, stronger-US move 08:29->08:45) {rho:+.2f} (p {p:.4f}), "
              f"mean move in surprise direction {(O.out * O.mv).mean():+.1f} bp, mean |move| {O.mv.abs().mean():.1f} bp, cost {O.cost.mean():.1f} bp")
