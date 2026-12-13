"""FXI-2 per reports/PREREG_FXI_2_RULE_CODING_FULL.md: the frozen FXI-1 rule on all S2 movements with controls (2015-2020)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.info.items import load
from engine.info.surprise import USD_BASE, surprises

it = load()
SZ = surprises(it[it.item_id.str.startswith("US.CAL.act.")], it[it.item_id.str.startswith("US.CAL.fcst.")])
DEC = it[(it.kind == "decision") & it.publication_time_quality.isin(["scheduled", "exact"])]
M = pd.read_parquet("research/movements/catalogue.parquet"); M = M[M.scale == "S2"]
C = pd.read_parquet("research/movements/controls_v2.parquet"); C = C[C.scale == "S2"]
used = set(pd.read_parquet("research/movements/sample_movements.parquet").mv_id)
assert M.end.max() < pd.Timestamp("2021-01-01", tz="UTC")


def code(pair, t0, t1):
    ccy = {pair[:3], pair[3:]}
    pre = SZ[(SZ.first_known >= t0 - pd.Timedelta(hours=24)) & (SZ.first_known < t0)]
    inn = SZ[(SZ.first_known >= t0) & (SZ.first_known <= t1)]
    dec = DEC[DEC.currency.isin(ccy) & (DEC.first_known >= t0) & (DEC.first_known <= t1)]
    return int((inn.z.abs() >= 1).any()), int((pre.z.abs() >= 1).any()), int(len(dec) > 0), inn.usd_z.sum()


mrows = [dict(mv_id=r.mv_id, pair=r.pair, year=r.start.year, sign=r.sign, **dict(zip("ABCS", code(r.pair, r.start, r.end)))) for r in M.itertuples()]
crows = [dict(mv_id=r.mv_id, **dict(zip("ABCS", code(r.pair, r.start, r.end)))) for r in C.itertuples()]
MV, CT = pd.DataFrame(mrows).set_index("mv_id"), pd.DataFrame(crows)
P_all = MV.join(CT.groupby("mv_id")[["A", "B", "C"]].mean(), rsuffix="_ctl", how="inner")
pd.concat([MV.assign(kind="movement"), CT.assign(kind="control")]).to_csv("reports/fxi_2_case_codes.csv")


def run(P, label):
    print(f"\n== {label}: {len(P)} movements with controls")
    ps, signs = [], []
    for k, name in (("A", "T1 surprise IN"), ("B", "T2 surprise 24h BEFORE"), ("C", "T3 decision IN")):
        d = P[k] - P[k + "_ctl"]
        p = stats.wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue if (d != 0).any() else 1.0
        yrs = (P.groupby("year")[k].mean() - P.groupby("year")[k + "_ctl"].mean())
        ps.append(p); signs.append(int((yrs > 0).sum()))
        print(f"{name}: movements {P[k].mean():.1%} vs controls {P[k + '_ctl'].mean():.1%} | p {p:.4f} | years positive {signs[-1]}/6 {yrs.round(3).to_dict()}")
    dm = P[P.S.abs() >= 1]
    exp = np.where(dm.pair.isin(USD_BASE), np.sign(dm.S), -np.sign(dm.S))
    hit = np.sign(dm.sign) == exp
    b = stats.binomtest(int(hit.sum()), len(hit), 0.5, alternative="greater")
    yrs = pd.Series(hit.values, index=dm.year).groupby(level=0).mean()
    ps.append(b.pvalue); signs.append(int((yrs > 0.5).sum()))
    print(f"T4 direction agrees with net US surprise: {hit.mean():.1%} of {len(hit)} | p {b.pvalue:.4f} | years >50%: {signs[-1]}/6 {yrs.round(2).to_dict()}")
    h = multipletests(ps, method="holm")[1]
    print("Holm:", np.round(h, 4), "| PASS:", [f"T{i + 1}" for i in range(4) if h[i] < .05 and signs[i] >= 4] or "none")
    nm = ((P.A == 0) & (P.B == 0) & (P.C == 0)).mean()
    print(f"nothing scheduled: movements {nm:.1%}")


run(P_all[~P_all.index.isin(used)], "PRIMARY (not in the FXI-1 sample)")
run(P_all, "SECONDARY (all)")
cc = CT[CT.mv_id.isin(P_all.index)]
print(f"\ncontrols: nothing scheduled {((cc.A == 0) & (cc.B == 0) & (cc.C == 0)).mean():.1%} | all S2 movements A {MV.A.mean():.1%} C {MV.C.mean():.1%}")
