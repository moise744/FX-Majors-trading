"""FXI-1 per reports/PREREG_FXI_1_RULE_CODING.md. Discovery 2015-2020 only. No AI reading; a fixed rule codes each case."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.info.items import load

CORE = {"Nonfarm Payrolls": 1, "Private Nonfarm Payrolls": 1, "ADP Nonfarm Employment Change": 1, "Unemployment Rate": -1,
        "Average Hourly Earnings (MoM)": 1, "Initial Jobless Claims": -1, "Continuing Jobless Claims": -1, "CPI (MoM)": 1,
        "Core CPI (MoM)": 1, "Core CPI (YoY)": 1, "PPI (MoM)": 1, "Core PPI (MoM)": 1, "Core PCE Price Index (MoM)": 1,
        "Retail Sales (MoM)": 1, "Core Retail Sales (MoM)": 1, "ISM Manufacturing PMI": 1, "ISM Non-Manufacturing PMI": 1,
        "Philadelphia Fed Manufacturing Index": 1, "NY Empire State Manufacturing Index": 1, "Durable Goods Orders (MoM)": 1,
        "Core Durable Goods Orders (MoM)": 1, "Michigan Consumer Sentiment": 1, "CB Consumer Confidence": 1}
USD_BASE = {"USDJPY", "USDCHF", "USDCAD"}          # USD-positive -> pair up; otherwise pair down


def surprises(act: pd.DataFrame, fc: pd.DataFrame) -> pd.DataFrame:
    a = act.assign(key=act.item_id.str.replace("US.CAL.act.", "", regex=False))
    f = fc.assign(key=fc.item_id.str.replace("US.CAL.fcst.", "", regex=False))[["key", "value"]].rename(columns={"value": "cons"})
    x = a.merge(f, on="key")
    x["series"] = x.source.str.replace("CAL ", "", regex=False)
    x = x[x.series.isin(CORE)].sort_values("first_known")
    x["err"] = x.value - x.cons
    x["sd"] = x.groupby("series").err.transform(lambda s: s.rolling(24, min_periods=12).std().shift(1))
    x["z"] = x.err / x.sd
    x["usd_z"] = x.z * x.series.map(CORE)
    return x.dropna(subset=["z"])


# ---- boundary check of the surprise rule on a hand-built series
t = pd.date_range("2016-01-01", periods=30, freq="7D", tz="UTC")
act = pd.DataFrame(dict(item_id=[f"US.CAL.act.{i}" for i in range(30)], source="CAL Initial Jobless Claims", value=[100.0 + (i % 2) for i in range(29)] + [110.0], first_known=t))
fc = pd.DataFrame(dict(item_id=[f"US.CAL.fcst.{i}" for i in range(30)], value=100.0))
z = surprises(act, fc)
assert len(z) == 30 - 12 and z.iloc[-1].z > 10 and z.iloc[-1].usd_z < 0      # a claims beat (+10k) is USD-negative
print("boundary OK: surprise z causal (12-release warm-up), sign map applied (claims up = USD-negative)")

it = load()
SZ = surprises(it[it.item_id.str.startswith("US.CAL.act.")], it[it.item_id.str.startswith("US.CAL.fcst.")])
DEC = it[(it.kind == "decision") & it.publication_time_quality.isin(["scheduled", "exact"])]
R = pd.read_csv("research/movements/dossiers/reveal/reveal_index.csv", parse_dates=["t0", "t1"])
assert (R.t1 < pd.Timestamp("2021-01-01", tz="UTC")).all()
rows = []
for r in R.itertuples():
    ccy = {r.pair[:3], r.pair[3:]}
    pre = SZ[(SZ.first_known >= r.t0 - pd.Timedelta(hours=24)) & (SZ.first_known < r.t0)]
    inn = SZ[(SZ.first_known >= r.t0) & (SZ.first_known <= r.t1)]
    dec = DEC[DEC.currency.isin(ccy) & (DEC.first_known >= r.t0) & (DEC.first_known <= r.t1)]
    rows.append(dict(case=r.case, kind=r.kind, mv_id=r.mv_id, pair=r.pair, scale=r.scale, year=r.t0.year, sign=r.sign,
                     A=int((inn.z.abs() >= 1).any()), B=int((pre.z.abs() >= 1).any()), C=int(len(dec) > 0), S=inn.usd_z.sum(),
                     n_scored_in=len(inn)))
X = pd.DataFrame(rows)
X.to_csv("reports/fxi_1_case_codes.csv", index=False)
S2 = X[X.scale == "S2"]
mov, ctl = S2[S2.kind == "movement"], S2[S2.kind == "control"]
cm = ctl.groupby("mv_id")[["A", "B", "C"]].mean()
P = mov.set_index("mv_id")[["A", "B", "C", "year", "pair"]].join(cm, rsuffix="_ctl", how="inner")
print(f"\nS2 movements in sample: {len(mov)}; with >= 1 control: {len(P)}")
ps, res = [], {}
for k, name in (("A", "T1 notable surprise IN window"), ("B", "T2 notable surprise in the 24 h BEFORE"), ("C", "T3 central-bank decision IN window")):
    d = P[k] - P[k + "_ctl"]
    w = stats.wilcoxon(d, alternative="greater", zero_method="zsplit") if (d != 0).any() else None
    p = w.pvalue if w else 1.0; ps.append(p)
    res[k] = (P[k].mean(), P[k + "_ctl"].mean(), p)
    print(f"{name}: movements {P[k].mean():.1%} vs matched controls {P[k + '_ctl'].mean():.1%} | one-sided p {p:.4f}")
    print("   by year (movement - control):", (P.groupby("year")[k].mean() - P.groupby("year")[k + "_ctl"].mean()).round(2).to_dict())
dmov = mov[mov.S.abs() >= 1].copy()
usd_up = np.sign(dmov.S)
pair_up_expected = np.where(dmov.pair.isin(USD_BASE), usd_up, -usd_up)
hit = (np.sign(dmov.sign) == pair_up_expected)
b = stats.binomtest(int(hit.sum()), len(hit), 0.5, alternative="greater") if len(hit) else None
ps.append(b.pvalue if b else 1.0)
print(f"T4 direction agrees with the net US surprise: {hit.mean():.1%} of {len(hit)} movements with |S|>=1 | one-sided p {ps[-1]:.4f}")
print("Holm (T1-T4):", np.round(multipletests(ps, method="holm")[1], 4))
nothing_m = ((P.A == 0) & (P.B == 0) & (P.C == 0)).mean()
nothing_c = ctl[ctl.mv_id.isin(P.index)].pipe(lambda c: ((c.A == 0) & (c.B == 0) & (c.C == 0)).mean())
print(f"\n'Nothing scheduled found' (no notable US surprise before/in, no decision): movements {nothing_m:.1%} vs controls {nothing_c:.1%}")
print("all S2 movements (incl. those without controls): A", f"{mov.A.mean():.1%}", "B", f"{mov.B.mean():.1%}", "C", f"{mov.C.mean():.1%}")
s3 = X[(X.scale == "S3") & (X.kind == "movement")]
print(f"S3 trends (descriptive, {len(s3)}): any notable surprise in window {s3.A.mean():.1%}, decision in window {s3.C.mean():.1%}")
print("\nby pair, movements with controls: A movement-control", (P.groupby("pair").A.mean() - P.groupby("pair").A_ctl.mean()).round(2).to_dict())
