"""R1-R3 of reports/PREREG_FXI_7_SECOND_SOURCE_FXCM.md from the Dukascopy and FXCM case files of FXI-7, FXI-7b, FXI-7-V1."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

P = Path(__file__).resolve().parents[1] / "reports/phase4"
RUNS = {"FXI-7": ("FXI_7_cases", lambda d: d[d.policy]),
        "FXI-7b": ("FXI_7B_cases", lambda d: d[d.new & d.policy]),
        "FXI-7-V1": ("FXI_7_V1_cases", lambda d: d[d.policy])}


def const(d):
    m = sm.OLS(d.dY, sm.add_constant(d.dV)).fit(cov_type="HC1")
    return m.params["const"], stats.norm.sf(m.params["const"] / m.bse["const"])


ok_all = True
for name, (f, sel) in RUNS.items():
    D, F = sel(pd.read_csv(P / f"{f}.csv")), sel(pd.read_csv(P / f"{f}_FXCM.csv"))
    bd, pd_ = const(D); bf, pf = const(F)
    J = D[["url", "dY"]].merge(F[["url", "dY"]], on="url", suffixes=("_d", "_f"))
    r = J.dY_d.corr(J.dY_f)
    r1, r2, r3 = (bf > 0 and pf < .05), r >= 0.7, abs(bf - bd) <= 0.5 * abs(bd)
    ok_all &= r1 and r2
    print(f"{name}: Dukascopy {np.expm1(bd)*100:+.1f}% (p {pd_:.4f}, n {len(D)}) | FXCM {np.expm1(bf)*100:+.1f}% (p {pf:.4f}, n {len(F)}) | "
          f"per-speech dY corr {r:.3f} (n {len(J)}) | R1 {r1} R2 {r2} R3 {r3}")
print("REPRODUCED" if ok_all else "NOT REPRODUCED")
