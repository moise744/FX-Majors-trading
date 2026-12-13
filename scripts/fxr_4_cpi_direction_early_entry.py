"""FXR-4 per reports/PREREG_FXR_4_CPI_DIRECTION_EARLY_ENTRY.md. Discovery 2015-2020 only (FX prices for 2021+ not loaded)."""
import sys, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.linear_model import LassoCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from engine.corpus import load_range
warnings.filterwarnings("ignore")

LO, HI = "2015-01-01", "2020-12-31"
ENTRIES = {"13h": 780, "10h": 600, "6h": 360, "3h": 180, "1h": 60, "30m": 30, "5m": 5}
EXITS = {"08:29": (8, 29), "09:00": (9, 0), "09:30": (9, 30)}
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M = M.sort_values("t")
SER = {s[4:]: g.reset_index(drop=True) for s, g in M.groupby("source")}
NOW = pd.read_parquet(ROOT / "data/items/us_cleveland_nowcast.parquet"); NOW["t"] = pd.to_datetime(NOW.first_known, utc=True)
NOW = NOW[NOW.source == "US CPI m/m nowcast"].sort_values("t")


def wk(path):
    d = pd.read_csv(path); d.columns = ["date", "v"]; d["date"] = pd.to_datetime(d.date); d["v"] = pd.to_numeric(d.v, errors="coerce"); d = d.dropna()
    d["known"] = (d.date + pd.Timedelta(days=1)).dt.tz_localize("America/New_York").dt.tz_convert("UTC"); return d


GAS, WTI = wk(ROOT / "data/fred_macro/GASREGW.csv"), wk(ROOT / "data/fred_fx/DCOILWTICO.csv")
latest = lambda name, cut, n=1: (lambda s: s.value.iloc[-n:].mean() if len(s) >= n else np.nan)(SER[name][SER[name].t <= cut])


def mchange(d, ref, cut):
    d = d[d.known <= cut]; m = d.date.dt.to_period("M"); a, b = d[m == ref].v, d[m == ref - 1].v
    return (a.mean() / b.mean() - 1) * 100 if len(a) and len(b) else np.nan


def nowcast(ref, cut):
    s = NOW[(NOW.period == str(ref)) & (NOW.t <= cut)]; return s.value.iloc[-1] if len(s) else np.nan


FEATS = ["prev", "mean3", "now", "PPI (MoM)", "Core PPI (MoM)", "Import Price Index (MoM)", "ISM Manufacturing Prices", "ISM Non-Manufacturing Prices",
         "Michigan 1-Year Inflation Expectations", "gas", "wti"]


def feats(rel_t, cut):
    ref = rel_t.tz_convert("America/New_York").to_period("M") - 1
    f = dict(prev=latest("CPI (MoM)", cut), mean3=latest("CPI (MoM)", cut, 3), now=nowcast(ref, cut), gas=mchange(GAS, ref, cut), wti=mchange(WTI, ref, cut))
    for k in FEATS[3:9]: f[k] = latest(k, cut)
    return f


E = SER["CPI (MoM)"].dropna(subset=["cons"]).copy()
day = E.t.dt.tz_convert("America/New_York").dt.normalize(); E["day"] = day; E["t"] = (day + pd.Timedelta(hours=8, minutes=30)).dt.tz_convert("UTC")
E = E.reset_index(drop=True)
TR = pd.DataFrame([feats(r.t, r.t - pd.Timedelta(minutes=5)) for _, r in E.iterrows()]); TR["y"] = E.value; TR["t"] = E.t
ev = E[(E.t >= pd.Timestamp(LO, tz="UTC")) & (E.t <= pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1))]
SIG = {en: [] for en in ENTRIES}
for k, r in ev.iterrows():
    prior = TR[TR.t < r.t - pd.Timedelta(days=20)]; model = None
    if len(prior) >= 24:
        med = prior[FEATS].median(); sc = StandardScaler().fit(prior[FEATS].fillna(med))
        model = (LassoCV(cv=TimeSeriesSplit(5), max_iter=50000).fit(sc.transform(prior[FEATS].fillna(med)), prior.y), sc, med)
    for en, m in ENTRIES.items():
        f = feats(r.t, r.t - pd.Timedelta(minutes=m)); g1 = f["now"] - r.cons
        g2 = (model[0].predict(model[1].transform(pd.DataFrame([f])[FEATS].fillna(model[2])))[0] - r.cons) if model else np.nan
        SIG[en].append(dict(t=r.t, day=r.day, cons=r.cons, act=r.value, G1=g1, G2=g2))
S5 = pd.DataFrame(SIG["5m"]); b = S5.iloc[len(S5) // 2]
print(f"boundary {b.t:%Y-%m-%d}: consensus {b.cons}, actual {b.act}, nowcast gap {b.G1:+.3f}, model gap {b.G2:+.3f}")
print(f"CPI releases {len(S5)}; actual = consensus on {(S5.act == S5.cons).mean():.0%}")
# ---- T1 same line (signal as known 5 minutes before)
pv = []
for g in ("G1", "G2"):
    d = S5[S5[g].abs() >= .05]; d = d[d.act != d.cons]; hit = np.sign(d[g]) == np.sign(d.act - d.cons)
    p = stats.binomtest(int(hit.sum()), len(d), .5, alternative="greater").pvalue; pv.append(p)
    q = pd.qcut(d[g].abs(), 3, labels=["small", "mid", "large"]) if len(d) >= 9 else None
    print(f"T1 {g}: firing with a surprise {len(d)}, same side {hit.mean():.0%} ({int(hit.sum())}/{len(d)}), one-sided p {p:.4f}"
          + (f", by |gap| tercile {hit.groupby(q).mean().round(2).to_dict()}" if q is not None else ""))
print("T1 Holm:", dict(zip(("G1", "G2"), multipletests(pv, method="holm")[1].round(4))))
# ---- T2 early entry
rng = np.random.default_rng(2026112906); cells = []
for inst, usd in (("USDJPY", 1), ("EURUSD", -1)):
    bb = load_range(inst, "2014-01-01", HI); bb = bb[~bb.index.duplicated()].sort_index()
    assert bb.index.max() < pd.Timestamp("2021-01-02", tz="UTC")
    ts = bb.index.asi8; o, h, l, c = (bb[x].values for x in ("open", "high", "low", "close")); sp = bb.spread.ffill().values
    ix = lambda t: (lambda i: i if i < len(ts) and abs(ts[i] - pd.Timestamp(t).value) <= 120e9 else None)(np.searchsorted(ts, pd.Timestamp(t).value))

    def sim(e, x, sd, D):
        ent = o[e] + (sp[e] if sd > 0 else 0); stop = ent - sd * D
        for j in range(e, x + 1):
            if sd > 0 and l[j] <= stop: return l[j] - ent, ent
            if sd < 0 and h[j] + sp[j] >= stop: return ent - (h[j] + sp[j]), ent
        return ((c[x] - ent) if sd > 0 else (ent - (c[x] + sp[x]))), ent
    if inst == "USDJPY":
        sl = [(np.sign(r.act - r.cons), usd * (c[ix(r.t + pd.Timedelta(minutes=30))] - c[ix(r.t - pd.Timedelta(minutes=1))])) for _, r in S5.iterrows()
              if ix(r.t - pd.Timedelta(minutes=1)) is not None and ix(r.t + pd.Timedelta(minutes=30)) is not None and r.act != r.cons]
        sl = pd.DataFrame(sl, columns=["s", "m"]); print(f"sanity USDJPY 08:29->09:00 move in the surprise direction: mean {(sl.s*sl.m).mean()*100:+.2f} pips-ish, same sign {(np.sign(sl.m)==sl.s).mean():.0%} (n {len(sl)})")
    for g in ("G1", "G2"):
        for en, m in ENTRIES.items():
            Sg = pd.DataFrame(SIG[en])
            for xn, (hh, mm) in EXITS.items():
                mv = {}
                for _, r in E[E.t >= pd.Timestamp("2014-01-01", tz="UTC")].iterrows():
                    i0, i1 = ix(r.t - pd.Timedelta(minutes=m)), ix((r.day + pd.Timedelta(hours=hh, minutes=mm)).tz_convert("UTC"))
                    if i0 is not None and i1 is not None: mv[r.t] = abs(c[i1] - c[i0])
                mv = pd.Series(mv).sort_index(); tr = []
                for _, r in Sg.iterrows():
                    G = r[g]
                    if not np.isfinite(G) or abs(G) < .05: continue
                    D = mv[mv.index < r.t].tail(12).median()
                    e, x, p = ix(r.t - pd.Timedelta(minutes=m)), ix((r.day + pd.Timedelta(hours=hh, minutes=mm)).tz_convert("UTC")), ix(r.t - pd.Timedelta(minutes=1))
                    if e is None or x is None or p is None or not np.isfinite(D) or D <= 0: continue
                    side = usd * np.sign(G); comm = 0.70e-4 * o[e]; gg, ent = sim(e, x, side, D)
                    tr.append(dict(t=r.t, R=(gg - comm) / D, Rp=(sim(e, x, 1., D)[0] - comm) / D, Rm=(sim(e, x, -1., D)[0] - comm) / D,
                                   pre=side * (c[p] - o[e]) / D, post=side * (c[x] - c[p]) / D, tie=r.act == r.cons))
                T = pd.DataFrame(tr)
                if len(T) < 5: continue
                ctl = [np.where(rng.random(len(T)) < .5, T.Rp, T.Rm).mean() for _ in range(1000)]
                cells.append(dict(sig=g, inst=inst, entry=en, exit=xn, n=len(T), R=T.R.mean(), win=(T.R > 0).mean(),
                                  p=stats.ttest_1samp(T.R, 0, alternative="greater").pvalue, rand95=np.percentile(ctl, 95),
                                  longUSD=(T.Rp if usd > 0 else T.Rm).mean(), pre=T.pre.mean(), post=T.post.mean(), usd15=T.R.sum() * 15 / 6))
        print(f"{inst} {g} done", flush=True)
G_ = pd.DataFrame(cells); G_["bh"] = G_.groupby("sig").p.transform(lambda p: multipletests(p, method="fdr_bh")[1])
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(G_.round(3).to_string(index=False))
EN = list(ENTRIES); surv = []
for i, g in G_.iterrows():
    j = EN.index(g.entry); nb = [EN[x] for x in (j - 1, j + 1) if 0 <= x < len(EN)]
    sub = G_[(G_.sig == g.sig) & (G_.inst == g.inst) & (G_.exit == g.exit)]
    if g.R > 0 and g.bh < .10 and g.R > g.rand95 and g.R > g.longUSD and all((sub[sub.entry == e_].R > 0).all() for e_ in nb): surv.append(i)
for s_ in ("G1", "G2"):
    x = G_[G_.sig == s_]; print(f"{s_}: cells {len(x)}, positive {(x.R > 0).sum()}, p<.05 {(x.p < .05).sum()}, best q {x.bh.min():.3f}; mean pre by entry",
                                 x.groupby("entry").pre.mean().reindex(EN).round(3).to_dict(), "mean post by exit", x.groupby("exit").post.mean().round(3).to_dict())
print("survivors:", G_.loc[surv, ["sig", "inst", "entry", "exit", "n", "R", "p", "bh"]].to_string(index=False) if surv else 0)
G_.to_csv(ROOT / "reports/phase4/FXR_4_cells.csv", index=False)
