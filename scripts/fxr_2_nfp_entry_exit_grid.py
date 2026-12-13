"""FXR-2 per reports/PREREG_FXR_2_NFP_ENTRY_EXIT_GRID.md. Discovery 2015-2020 only (FXR2_CHECK=1 for the one-shot V1 of frozen cells)."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range

CHECK = os.environ.get("FXR2_CHECK")            # e.g. "USDJPY|6h|16:00,EURUSD|3h|12:00"
LO, HI = ("2021-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")
ENTRIES = {"13h": 780, "10h": 600, "6h": 360, "3h": 180, "1h": 60, "30m": 30, "5m": 5}
EXITS = {"08:29": (8, 29), "09:00": (9, 0), "09:30": (9, 30)}
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M["sur"] = M.value - M.cons
ING = {"ADP Nonfarm Employment Change": 1, "Initial Jobless Claims": -1, "Continuing Jobless Claims": -1, "CB Consumer Confidence": 1,
       "JOLTS Job Openings": 1, "Chicago PMI": 1, "ISM Manufacturing Employment": 1}
S = {}
for k in list(ING) + ["Nonfarm Payrolls"]:
    s = M[M.source == "CAL " + k].dropna(subset=["sur"]).sort_values("t").copy()
    s["z"] = s.sur / s.sur.shift(1).rolling(24, min_periods=12).std(); S[k] = s
NF = S["Nonfarm Payrolls"].copy()
nyday = NF.t.dt.tz_convert("America/New_York").dt.normalize()
NF["t"] = (nyday + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC"); NF["day"] = nyday
NF = NF.sort_values("t").reset_index(drop=True)


def Zat(t_rel, cut):
    prev = NF[NF.t < t_rel - pd.Timedelta(days=20)].t.max(); v = []
    for k, sg in ING.items():
        w = S[k][(S[k].t > prev) & (S[k].t <= cut)].dropna(subset=["z"])
        if len(w):
            assert w.t.max() <= cut; v.append(sg * w.z.mean())
    return np.mean(v) if v else np.nan, len(v)


# Z per release and entry time (cut = entry time)
ev = NF[(NF.t >= pd.Timestamp(LO, tz="UTC")) & (NF.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))].reset_index(drop=True)
Zt = {en: [Zat(t, t - pd.Timedelta(minutes=m)) for t in ev.t] for en, m in ENTRIES.items()}
for en in ENTRIES: print(f"Z at entry {en:>3s}: scored {np.isfinite([z for z, _ in Zt[en]]).sum()}, |Z|>=0.5 {(np.abs([z for z, _ in Zt[en]]) >= .5).sum()}, ingredients/release {np.mean([n for _, n in Zt[en]]):.1f}")
rng = np.random.default_rng(2026112905); cells = []
for inst, usd in (("USDJPY", 1), ("EURUSD", -1)):
    b = load_range(inst, str(pd.Timestamp(LO) - pd.Timedelta(days=420))[:10], HI); b = b[~b.index.duplicated()].sort_index()
    assert b.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=2)
    ts = b.index.asi8; o, h, l, c = (b[x].values for x in ("open", "high", "low", "close")); sp = b.spread.ffill().values

    def ix(t):
        i = np.searchsorted(ts, pd.Timestamp(t).value); return i if i < len(ts) and abs(ts[i] - pd.Timestamp(t).value) <= 120e9 else None

    def sim(e, x, sd, D, worst=True):
        ent = o[e] + (sp[e] if sd > 0 else 0); stop = ent - sd * D
        for j in range(e, x + 1):
            if sd > 0 and l[j] <= stop: return (l[j] if worst else min(stop, o[j])) - ent, ent
            if sd < 0 and h[j] + sp[j] >= stop: return ent - (h[j] + sp[j] if worst else max(stop, o[j] + sp[j])), ent
        return (c[x] - ent) if sd > 0 else (ent - (c[x] + sp[x])), ent

    hist = NF[NF.t >= pd.Timestamp(LO, tz="UTC") - pd.Timedelta(days=420)]
    for en, m in ENTRIES.items():
        for xn, (hh, mm) in EXITS.items():
            mv = {}
            for _, r in hist.iterrows():
                i0, i1 = ix(r.t - pd.Timedelta(minutes=m)), ix((r.day + pd.Timedelta(hours=hh, minutes=mm)).tz_convert("UTC"))
                if i0 is not None and i1 is not None: mv[r.t] = abs(c[i1] - c[i0])
            mv = pd.Series(mv).sort_index(); tr = []
            for k, r in ev.iterrows():
                Z = Zt[en][k][0]
                if not np.isfinite(Z): continue
                D = mv[mv.index < r.t].tail(12).median()
                e, x, p = ix(r.t - pd.Timedelta(minutes=m)), ix((r.day + pd.Timedelta(hours=hh, minutes=mm)).tz_convert("UTC")), ix(r.t - pd.Timedelta(minutes=1))
                if e is None or x is None or p is None or not np.isfinite(D) or D <= 0: continue
                side = usd * np.sign(Z); comm = 0.70e-4 * o[e]
                g, ent = sim(e, x, side, D); g2, _ = sim(e, x, side, D, False)
                Rp, Rm = (sim(e, x, 1.0, D)[0] - comm) / D, (sim(e, x, -1.0, D)[0] - comm) / D
                tr.append(dict(t=r.t, trig=abs(Z) >= .5, R=(g - comm) / D, R2=(g2 - comm) / D, Rp=Rp, Rm=Rm,
                               pre=side * (c[p] - o[e]) / D, post=side * (c[x] - c[p]) / D, D_bp=D / ent * 1e4))
            T = pd.DataFrame(tr); Ta = T; T = T[T.trig]
            ctl = [np.where(rng.random(len(T)) < .5, T.Rp, T.Rm).mean() for _ in range(1000)]
            cells.append(dict(inst=inst, entry=en, exit=xn, n=len(T), R=T.R.mean(), R_stopfill=T.R2.mean(), win=(T.R > 0).mean(),
                              p=stats.ttest_1samp(T.R, 0, alternative="greater").pvalue, rand95=np.percentile(ctl, 95),
                              longUSD=(T.Rp if usd > 0 else T.Rm).mean(), pre=T.pre.mean(), post=T.post.mean(), stop_bp=T.D_bp.median(),
                              usd15=T.R.sum() * 15 / 6, allR=Ta.R.mean(), _T=T))
        print(f"{inst} entry {en} done", flush=True)
G = pd.DataFrame(cells); G["bh"] = multipletests(G.p, method="fdr_bh")[1]
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
print(G.drop(columns="_T").round(3).to_string(index=False))
EN = list(ENTRIES); surv = []
for i, g in G.iterrows():
    j = EN.index(g.entry); nb = [EN[x] for x in (j - 1, j + 1) if 0 <= x < len(EN)]
    nbok = all(G[(G.inst == g.inst) & (G.exit == g.exit) & (G.entry == e_)].R.iloc[0] > 0 for e_ in nb)
    if g.R > 0 and g.bh < .10 and g.R > g.rand95 and g.R > g.longUSD and nbok: surv.append(i)
print(f"\ncells {len(G)}, positive {(G.R > 0).sum()}, p<.05 {(G.p < .05).sum()}, best BH q {G.bh.min():.3f}, survivors {len(surv)}")
print("mean pre-release segment (R, unstopped, Z direction) by entry:", G.groupby("entry").pre.mean().reindex(EN).round(3).to_dict())
print("mean post-release segment by exit:", G.groupby("exit").post.mean().round(3).to_dict())
for i in surv:
    g = G.loc[i]; print(g.inst, g.entry, g.exit, "by year:", g._T.R.groupby(g._T.t.dt.year).mean().round(2).to_dict())
G.drop(columns="_T").to_csv(ROOT / "reports/phase4/FXR_2_cells.csv", index=False)
