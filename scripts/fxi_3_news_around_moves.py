"""FXI-3 per reports/PREREG_FXI_3_NEWS_AROUND_MOVES.md. Discovery 2015-2020. Refuses to run before the GDELT backfill
has written data/gdelt/COMPLETE.json (no partial look)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if not (ROOT / "data/gdelt/COMPLETE.json").exists():
    sys.exit("GDELT backfill not complete: FXI-3 is not run on partial data (pre-registration rule).")
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.info.surprise import USD_BASE
from engine.movements import news as N

G = ROOT / "data/gdelt"
agg = pd.concat([pd.read_parquet(p) for p in sorted(G.glob("agg_*.parquet"))], ignore_index=True)
done = pd.to_datetime(pd.Series([l.strip() for l in (G / "processed.txt").read_text().splitlines() if len(l.strip()) == 14]), format="%Y%m%d%H%M%S", utc=True)
T = N.intensity_table(agg, pd.DatetimeIndex(done.drop_duplicates()))
M = pd.read_parquet(ROOT / "research/movements/catalogue.parquet"); M = M[M.scale == "S2"]
C = pd.read_parquet(ROOT / "research/movements/controls_v2.parquet"); C = C[C.scale == "S2"]
sched = pd.read_csv(ROOT / "reports/fxi_2_case_codes.csv")
# implementation fix 2026-11-19 (rule unchanged): FXI-2 wrote movement ids in the index column, mv_id is empty for movements
sched["mv_id"] = sched.mv_id.fillna(sched["Unnamed: 0"])
assert sched[sched.kind == "movement"].mv_id.notna().all()
nothing = set(sched[(sched.kind == "movement") & (sched.A == 0) & (sched.B == 0) & (sched.C == 0)].mv_id)
mv = pd.DataFrame([dict(mv_id=r.mv_id, pair=r.pair, year=r.start.year, sign=r.sign, **N.case_measures(T, r.pair, r.start, r.end)) for r in M.itertuples()]).set_index("mv_id")
ct = pd.DataFrame([dict(mv_id=r.mv_id, **N.case_measures(T, r.pair, r.start, r.end)) for r in C.itertuples()])
pd.concat([mv.assign(kind="movement"), ct.set_index("mv_id").assign(kind="control")]).to_csv(ROOT / "reports/fxi_3_case_codes.csv")
P = mv.join(ct.groupby("mv_id")[["N1", "N2", "N3"]].mean(), rsuffix="_ctl", how="inner")
print(f"S2 movements with controls: {len(P)}")
ps, yrs_pos, names = [], [], []
for k, name, sub in (("N1", "T1 burst IN window", P), ("N2", "T2 burst in 2 h BEFORE", P), ("N3", "T3 max intensity IN window", P),
                     ("N1", "T4 burst IN window, no-scheduled-trigger swings", P[P.index.isin(nothing)])):
    d = (sub[k] - sub[k + "_ctl"]).dropna()
    p = stats.wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue if (d != 0).any() else 1.0
    yr = (sub.groupby("year")[k].mean() - sub.groupby("year")[k + "_ctl"].mean())
    ps.append(p); yrs_pos.append(int((yr > 0).sum())); names.append(name)
    print(f"{name}: movements {sub[k].mean():.3f} vs controls {sub[k + '_ctl'].mean():.3f} (n {len(d)}) | p {p:.4f} | years + {yrs_pos[-1]}/6 {yr.round(3).to_dict()}")
dm = mv.dropna(subset=["R"]); dm = dm[dm.R.abs() >= dm.R.abs().median()]
hit = np.sign(dm.R) == np.sign(dm.sign)
b = stats.binomtest(int(hit.sum()), len(hit), 0.5, alternative="greater")
yr = pd.Series(hit.values, index=dm.year).groupby(level=0).mean()
ps.append(b.pvalue); yrs_pos.append(int((yr > 0.5).sum())); names.append("T5 relative tone points the way the pair moved")
print(f"T5: {hit.mean():.1%} of {len(hit)} | p {b.pvalue:.4f} | years >50% {yrs_pos[-1]}/6 {yr.round(2).to_dict()}")
h = multipletests(ps, method="holm")[1]
print("Holm:", dict(zip([n.split()[0] for n in names], np.round(h, 4))))
print("PASS:", [n.split()[0] for n, hh, yp in zip(names, h, yrs_pos) if hh < .05 and yp >= 4] or "none")
print("\nburst regions in movement windows:", mv[mv.N1 == 1].burst_regions.str.split(",").explode().value_counts().to_dict())
