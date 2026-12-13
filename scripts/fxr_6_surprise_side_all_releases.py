"""FXR-6 per reports/PREREG_FXR_6_SURPRISE_SIDE_ALL_RELEASES.md (calendar only, no prices).
Discovery 2015-2020; FXR6_CHECK="series|S1;series|S2" runs the one-shot 2021-2024 check for frozen survivors."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

CHECK = os.environ.get("FXR6_CHECK")
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); C = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0]; C["cid"] = C.raw_ref.str.extract(r"id (\d+)")[0]
M = A[["cid", "source", "value", "first_known"]].merge(C[["cid", "value"]].rename(columns={"value": "cons"}), on="cid", how="left")
M["t"] = pd.to_datetime(M.first_known, utc=True); M["s"] = M.source.str[4:]; M = M.sort_values(["s", "t"]).reset_index(drop=True)
EXCL = ("Crude", "API", "Cushing", "Rig Count", "Fed Interest Rate")
cnt = M.dropna(subset=["cons"]).groupby("s").size()
UNI = [s for s, n in cnt.items() if n >= 100 and not any(x in s for x in EXCL)]
INV = {"Initial Jobless Claims", "Continuing Jobless Claims", "Unemployment Rate"}
M["prev"] = M.groupby("s").value.shift(1)                          # the previous print of the same series (first print as published)
M["sur"] = M.value - M.cons
M["sd"] = M.groupby("s").sur.transform(lambda x: x.shift(1).rolling(24, min_periods=12).std())
M["z"] = (M.sur / M.sd) * np.where(M.s.isin(INV), -1, 1)           # oriented: stronger economy = +
Z = M.dropna(subset=["z"]).sort_values("t")
zt, zv, zs = Z.t.values, Z.z.values, Z.s.values
E = M[M.s.isin(UNI)].dropna(subset=["cons", "value"]).copy()
s2 = []
for t, s in zip(E.t.values, E.s.values):
    lo, hi = np.searchsorted(zt, t - np.timedelta64(30, "D")), np.searchsorted(zt, t - np.timedelta64(5, "m"), side="right")
    w = zv[lo:hi][zs[lo:hi] != s]; s2.append(w.mean() if len(w) >= 5 else np.nan)
E["S2"] = np.sign(np.array(s2)) * np.where(E.s.isin(INV), -1, 1)    # back to the target's own units (claims: + = more claims)
E["S1"] = np.sign(E.cons - E.prev); E.loc[E.S1 == 0, "S1"] = np.nan
E["out"] = np.sign(E.value - E.cons); E["gap"] = (E.cons - E.prev).abs() / E.sd
b = E[(E.s == "Retail Sales (MoM)") & (E.t.dt.year == 2018)].iloc[0]
print(f"boundary Retail Sales {b.t:%Y-%m-%d}: prev {b.prev}, consensus {b.cons}, actual {b.value} -> S1 {b.S1}, S2 {b.S2}, outcome {b.out}")
print(f"universe {len(UNI)} series; events {len(E)}; ties (actual = consensus) {(E.out == 0).mean():.0%}")


def cell(d, sig):
    d = d[d[sig].notna() & (d.out != 0)]; h = (d[sig] == d.out)
    return len(d), h.mean() if len(d) else np.nan, stats.binomtest(int(h.sum()), len(d), .5, alternative="greater").pvalue if len(d) else np.nan


if CHECK:
    K = E[E.t.dt.year >= 2021]; ps, rows = [], []
    for item in CHECK.split(";"):
        s, sig = item.split("|"); n, hr, p = cell(K[K.s == s], sig); ps.append(p); rows.append((s, sig, n, hr, p))
    for (s, sig, n, hr, p), hp in zip(rows, multipletests(ps, method="holm")[1]):
        print(f"CHECK 2021-24 {s} {sig}: calls {n}, same side {hr:.0%}, p {p:.4f}, Holm {hp:.4f} -> {'PASS' if hr > .5 and hp < .05 else 'FAIL'}")
    for sig in ("S1", "S2"):                                        # Amendment 1: descriptive only
        n, hr, p = cell(K, sig); above = sum(cell(K[K.s == s_], sig)[1] > .5 for s_ in UNI if cell(K[K.s == s_], sig)[0] > 0)
        print(f"POOLED (descriptive) 2021-24 {sig}: calls {n}, same side {hr:.1%}, p {p:.4f}; series above 50%: {above}")
    sys.exit()
D = E[E.t.dt.year <= 2020]
rows = [dict(series=s, sig=sig, **dict(zip(("n", "hit", "p"), cell(D[D.s == s], sig)))) for s in UNI for sig in ("S1", "S2")]
G = pd.DataFrame(rows).dropna(subset=["p"]); G["bh"] = multipletests(G.p, method="fdr_bh")[1]
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 300)
print(G.sort_values("p").round(3).to_string(index=False))
for sig in ("S1", "S2"):
    n, hr, p = cell(D, sig); print(f"POOLED {sig} 2015-20: calls {n}, same side {hr:.1%}, p {p:.4f} (release-clustered: descriptive)")
    print(f"   cells above 50%: {(G[G.sig == sig].hit > .5).sum()}/{(G.sig == sig).sum()}")
d1 = D[D.S1.notna() & (D.out != 0) & D.gap.notna()]; big = d1.gap >= d1.gap.median()
print(f"S1 by anchoring gap: large {(d1[big].S1 == d1[big].out).mean():.1%} (n {big.sum()}), small {(d1[~big].S1 == d1[~big].out).mean():.1%} (n {(~big).sum()})")
surv = G[(G.hit > .5) & (G.bh < .10) & (G.n >= 20)]
print("DISCOVERY SURVIVORS:", surv[["series", "sig", "n", "hit", "p", "bh"]].round(3).to_string(index=False) if len(surv) else 0)
G.to_csv(ROOT / "reports/phase4/FXR_6_cells.csv", index=False)
