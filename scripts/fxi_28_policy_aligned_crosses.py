"""FXI-28 per reports/PREREG_FXI_28_POLICY_ALIGNED_CROSSES.md. FX_MODE=discovery (2015-2023) or v2 (2024-2025, one shot)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
MODE = os.environ.get("FX_MODE", "discovery")
Y0, Y1 = ("2015", "2023") if MODE == "discovery" else ("2024", "2025")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
CROSS = {"AUDNZD": ("AUDUSD", "NZDUSD", "AUD", "NZD", 2.6), "EURGBP": ("EURUSD", "GBPUSD", "EUR", "GBP", 1.2)}
Rt = pd.read_csv(ROOT / "data/macro_fundamental/policy_rates_v6.csv", parse_dates=["date"]).set_index("date")
d6 = Rt - Rt.shift(182)
rng = np.random.default_rng(20261137)


def daily(pair):
    start = "2015-01-01" if MODE == "discovery" else "2023-01-01"
    b = load_range(pair, start, f"{Y1}-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]
    L = v.groupby("fxday").tail(1).set_index("fxday").mid; L.index = pd.to_datetime(L.index)
    return L


def hac_slope(d):
    m = sm.OLS(d.F20.values, sm.add_constant(d.z.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 20})
    return m.params[1], m.tvalues[1]


def trades(df, level, mask_col, cost):
    out, pos, idx = [], None, list(df.index)
    for i, d in enumerate(idx):
        zi = df.z.iloc[i]
        if pos is None and abs(zi) >= 1.5 and df[mask_col].iloc[i]:
            pos = (d, -np.sign(zi), level.loc[d], i)
        elif pos is not None:
            d0, side, p0, i0 = pos
            if np.sign(zi) == side or zi == 0 or i - i0 >= 40:
                out.append(dict(year=d0.year, pips=side * (level.loc[d] - p0) / 1e-4 - cost)); pos = None
    return pd.DataFrame(out)


rows = []
for name, (a, b, ca, cb, cost) in CROSS.items():
    level = daily(a) / daily(b); x = np.log(level)
    z = (x - x.rolling(120, min_periods=120).mean()) / x.rolling(120, min_periods=120).std()
    dv = (d6[ca] - d6[cb]).abs().reindex(x.index, method="ffill")
    df = pd.DataFrame({"z": z, "F20": x.shift(-20) - x, "dv": dv}).dropna().loc[f"{Y0}-01-01":f"{Y1}-12-31"]
    df["aligned"] = df.dv <= 0.25; df["divergent"] = ~df.aligned; df["year"] = df.index.year
    A, Dg = df[df.aligned], df[df.divergent]
    sa, ta = hac_slope(A)
    sd_, td = hac_slope(Dg) if len(Dg) > 60 else (np.nan, np.nan)
    pa = norm.cdf(ta)
    # block bootstrap (20-day blocks) of aligned slope minus divergent slope
    diffs = []
    blocks = [df.iloc[i:i + 20] for i in range(0, len(df), 20)]
    for _ in range(1000):
        s = pd.concat([blocks[j] for j in rng.integers(0, len(blocks), len(blocks))])
        sA, sD = s[s.aligned], s[s.divergent]
        if len(sA) > 60 and len(sD) > 60:
            diffs.append(np.polyfit(sA.z, sA.F20, 1)[0] - np.polyfit(sD.z, sD.F20, 1)[0])
    pc = float(np.mean(np.array(diffs) >= 0)) if diffs else np.nan
    yr = {y: np.polyfit(g.z, g.F20, 1)[0] * 1e4 for y, g in A.groupby("year") if len(g) > 40}
    Ta, Td = trades(df, level, "aligned", cost), trades(df, level, "divergent", cost)
    rows.append(dict(cross=name, aligned_days=len(A), divergent_days=len(Dg), slope_aligned=sa * 1e4, t_aligned=ta, p_aligned=pa, slope_div=sd_ * 1e4, t_div=td,
                     p_contrast=pc, yrs_neg=sum(v < 0 for v in yr.values()), yrs=len(yr), by_year={k: round(v, 1) for k, v in yr.items()},
                     trade_aligned=(len(Ta), Ta.pips.mean() if len(Ta) else np.nan, (Ta.pips > 0).mean() if len(Ta) else np.nan),
                     trade_div=(len(Td), Td.pips.mean() if len(Td) else np.nan)))
R = pd.DataFrame(rows)
h = multipletests(list(R.p_aligned) + list(R.p_contrast.fillna(1)), method="holm")[1]
R["holm_T"], R["holm_C"] = h[:2], h[2:]
print(f"mode {MODE} ({Y0}-{Y1}), source {SRC}")
for r in R.itertuples():
    if MODE == "discovery":
        ok = r.holm_T < .05 and r.holm_C < .05 and r.yrs_neg >= 6
    else:
        ok = r.p_aligned < .05 and r.trade_aligned[1] > 0
    print(f"{r.cross}: ALIGNED slope {r.slope_aligned:+.2f} bp/z (t {r.t_aligned:+.2f}, p {r.p_aligned:.4f}, Holm {r.holm_T:.4f}; {r.aligned_days} days) | DIVERGENT slope {r.slope_div:+.2f} (t {r.t_div:+.2f}; {r.divergent_days} days) | "
          f"contrast p {r.p_contrast:.4f} Holm {r.holm_C:.4f} | aligned negative years {r.yrs_neg}/{r.yrs} {r.by_year} -> {'PASS' if ok else 'FAIL'}")
    print(f"     trades: aligned n {r.trade_aligned[0]}, mean {r.trade_aligned[1]:+.1f} pips, win {r.trade_aligned[2]:.0%} | divergent n {r.trade_div[0]}, mean {r.trade_div[1]:+.1f} pips")
