"""FXR-1 per reports/PREREG_FXR_1_NFP_INGREDIENT_SURPRISE.md. Discovery 2015-2020 only (FX prices for 2021+ are not loaded
unless FXR1_CHECK=1 after a discovery pass)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

CHECK = os.environ.get("FXR1_CHECK") == "1"
LO, HI = ("2021-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M["sur"] = M.value - M.cons
ING = {"ADP Nonfarm Employment Change": 1, "Initial Jobless Claims": -1, "Continuing Jobless Claims": -1, "CB Consumer Confidence": 1,
       "JOLTS Job Openings": 1, "Chicago PMI": 1, "ISM Manufacturing Employment": 1}
S = {}
for k in list(ING) + ["Nonfarm Payrolls"]:
    s = M[M.source == "CAL " + k].dropna(subset=["sur"]).sort_values("t").copy()
    s["z"] = s.sur / s.sur.shift(1).rolling(24, min_periods=12).std()          # causal scale: prior 24 surprises
    S[k] = s
N = S["Nonfarm Payrolls"].copy()
N["t"] = (N.t.dt.tz_convert("America/New_York").dt.normalize() + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")  # BLS 08:30 NY
N = N[(N.t >= pd.Timestamp(LO, tz="UTC")) & (N.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))].reset_index(drop=True)
allN = S["Nonfarm Payrolls"].sort_values("t").reset_index(drop=True)
rows = []
for _, r in N.iterrows():
    prev = allN[allN.t < r.t - pd.Timedelta(days=20)].t.max()              # previous NFP release
    cut = r.t - pd.Timedelta(minutes=5)
    vals, parts = [], {}
    for k, sg in ING.items():
        s = S[k]; w = s[(s.t > prev) & (s.t <= cut)].dropna(subset=["z"])
        if len(w): v = sg * w.z.mean(); vals.append(v); parts[k] = round(v, 2)
    rows.append(dict(t=r.t, S=r.z, sur=r.sur, Z=np.mean(vals) if vals else np.nan, n_ing=len(vals), parts=parts))
X = pd.DataFrame(rows)
b = X.iloc[len(X) // 2]
print(f"boundary sample: NFP {b.t:%Y-%m-%d %H:%M} UTC, surprise {b.sur:+.0f}, S {b.S:+.2f}, Z {b.Z:+.2f} from {b.n_ing} ingredients {b.parts}")
ok = X.dropna(subset=["Z", "S"]); rho, p = stats.spearmanr(ok.Z, ok.S); p1 = p / 2 if rho > 0 else 1 - p / 2
print(f"releases {len(X)}, scored {len(ok)}, ingredients per release {ok.n_ing.mean():.1f}")
print(f"T1 Spearman(Z, NFP surprise) {rho:+.3f}, one-sided p {p1:.4f} -> {'PASS' if p1 < .05 else 'FAIL'}")
for k in ING:
    pk = pd.Series([r.get(k, np.nan) for r in X.parts]); m = pk.notna() & X.S.notna()
    if m.sum() > 10: rr, pp = stats.spearmanr(pk[m], X.S[m]); print(f"   {k:32s} n {m.sum():3d} rho {rr:+.3f} p {pp:.3f}")
# ---- trade on USD/JPY and EUR/USD
rng = np.random.default_rng(2026112904)
for inst, usd_sign in (("USDJPY", 1), ("EURUSD", -1)):
    b_ = load_range(inst, str(pd.Timestamp(LO) - pd.Timedelta(days=400))[:10], HI); b_ = b_[~b_.index.duplicated()].sort_index()
    sp = b_.spread.ffill(); o, h, l, c = b_.open, b_.high, b_.low, b_.close
    def px(t):
        i = b_.index.searchsorted(t); return i if i < len(b_) and abs((b_.index[i] - t).total_seconds()) <= 120 else None
    allT = allN[allN.t >= pd.Timestamp(LO, tz="UTC") - pd.Timedelta(days=400)].copy()
    allT["t"] = (allT.t.dt.tz_convert("America/New_York").dt.normalize() + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
    mv = {}
    for t in allT.t:
        i0, i1 = px(t - pd.Timedelta(minutes=1)), px(t + pd.Timedelta(minutes=60))
        if i0 is not None and i1 is not None: mv[t] = abs(c.iloc[i1] - c.iloc[i0])
    mv = pd.Series(mv).sort_index()
    tr, slope = [], []
    for _, r in X.iterrows():
        i0, i1 = px(r.t - pd.Timedelta(minutes=1)), px(r.t + pd.Timedelta(minutes=60))
        if i0 is not None and i1 is not None and np.isfinite(r.S): slope.append((r.S, usd_sign * (c.iloc[i1] - c.iloc[i0]) / c.iloc[i0] * 1e4))
        if not np.isfinite(r.Z) or abs(r.Z) < 0.5: continue
        D = mv[mv.index < r.t].tail(12).median()
        e, x = px(r.t - pd.Timedelta(minutes=5)), px(r.t + pd.Timedelta(minutes=60))
        if e is None or x is None or not np.isfinite(D): continue
        side = usd_sign * np.sign(r.Z)
        def sim(sd, worst):
            ent = o.iloc[e] + (sp.iloc[e] if sd > 0 else 0); stop = ent - sd * D
            for j in range(e, x + 1):
                lo_, hi_ = l.iloc[j], h.iloc[j] + sp.iloc[j]
                if sd > 0 and lo_ <= stop: return (lo_ if worst else min(stop, o.iloc[j])) - ent, ent
                if sd < 0 and hi_ >= stop: return ent - (hi_ if worst else max(stop, o.iloc[j] + sp.iloc[j])), ent
            ex = c.iloc[x] if sd > 0 else c.iloc[x] + sp.iloc[x]; return sd * (ex - ent), ent
        g, ent = sim(side, True); g2, _ = sim(side, False); comm = 0.70e-4 * ent
        gp, gm = sim(1.0, True)[0], sim(-1.0, True)[0]
        tr.append(dict(t=r.t, R=(g - comm) / D, R_stopfill=(g2 - comm) / D, Rp=(gp - comm) / D, Rm=(gm - comm) / D, D_bp=D / ent * 1e4))
    T = pd.DataFrame(tr); sl = pd.DataFrame(slope, columns=["S", "move"])
    rs, ps = stats.spearmanr(sl.S, sl.move)
    print(f"\n{inst}: sanity, USD move 08:29->09:30 vs NFP surprise: Spearman {rs:+.3f} (p {ps:.4f}, n {len(sl)})")
    if len(T) < 5: print("  too few trades"); continue
    pT = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
    ctl = [np.where(rng.random(len(T)) < .5, T.Rp, T.Rm).mean() for _ in range(1000)]; r95 = np.percentile(ctl, 95)
    print(f"  T2 trades {len(T)} (median stop {T.D_bp.median():.1f} bp): mean R worst-fill {T.R.mean():+.3f} (p {pT:.4f}), stop-fill {T.R_stopfill.mean():+.3f}, "
          f"win {(T.R>0).mean():.0%}, avg win {T.R[T.R>0].mean():+.2f} / loss {T.R[T.R<0].mean():+.2f} R, $ total at $15 {T.R.sum()*15:+.0f}")
    print("   by year R:", T.R.groupby(T.t.dt.year).mean().round(2).to_dict())
    print(f"  random-direction 95th {r95:+.3f} -> T2 {'PASS' if T.R.mean()>0 and pT<.10 and T.R.mean()>r95 else 'FAIL'}")
