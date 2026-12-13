"""FXI-5 per reports/PREREG_FXI_5_HOME_RELEASES.md. Discovery 2015-2020."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.info.items import load
it = load(["uk_ons_first_prints", "ca_statcan_first_prints"])
REL = {"GBPUSD": it[(it.source == "UK CPI y/y") & (it.publication_time_quality == "scheduled")].first_known,
       "USDCAD": it[it.currency == "CAD"].first_known.drop_duplicates()}
for p, r in REL.items():
    print(p, "releases", len(r), r.min().date(), r.max().date())
# boundary: UK Oct-2022 CPI first_known 2022-11-16 07:00 London
assert (REL["GBPUSD"] == pd.Timestamp("2022-11-16 07:00", tz="Europe/London")).any()
def has(pair, t0, t1):
    r = REL[pair]; return int(((r >= t0 - pd.Timedelta(hours=1)) & (r <= t1)).any())
M = pd.read_parquet("research/movements/catalogue.parquet"); M = M[(M.scale == "S2") & M.pair.isin(REL)]
C = pd.read_parquet("research/movements/controls_v2.parquet"); C = C[(C.scale == "S2") & C.pair.isin(REL)]
assert M.end.max() < pd.Timestamp("2021-01-01", tz="UTC")
M = M.assign(h=[has(p, a, b) for p, a, b in zip(M.pair, M.start, M.end)], year=M.start.dt.year)
C = C.assign(h=[has(p, a, b) for p, a, b in zip(C.pair, C.start, C.end)])
ps, yy = [], []
for pair in REL:
    m = M[M.pair == pair].set_index("mv_id")
    P = m[["h", "year"]].join(C[C.pair == pair].groupby("mv_id").h.mean().rename("h_ctl"), how="inner")
    d = P.h - P.h_ctl
    p = stats.wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue if (d != 0).any() else 1.0
    y = P.groupby("year").h.mean() - P.groupby("year").h_ctl.mean()
    ps.append(p); yy.append(int((y > 0).sum()))
    print(f"{pair}: home release in window: movements {P.h.mean():.1%} vs controls {P.h_ctl.mean():.1%} (n {len(P)}) | p {p:.4f} | years + {yy[-1]}/6 | all {len(m)} swings: {m.h.mean():.1%} contain one")
h = multipletests(ps, method="holm")[1]
print("Holm:", dict(zip(REL, np.round(h, 4))), "| PASS:", [p for p, hh, y in zip(REL, h, yy) if hh < .05 and y >= 4] or "none")
