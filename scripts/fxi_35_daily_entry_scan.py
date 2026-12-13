"""FXI-35 per reports/PREREG_FXI_35_DAILY_ENTRY_SCAN.md. FX_YEARS=2015-2020 (discovery); FX_PRICE_SOURCE=fxcm (FX only);
FX_ENTRIES=E1,E5 to run a subset (V1 one-shot runs only the passing entry). Boundary check E0 = the FXI-34 rule."""
import itertools
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.daily_bars import INST, costs, daily
from engine.trend_pyramid import simulate

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
V1 = Y0 != "2015"
LOAD0 = "2015-01-01" if not V1 else f"{int(Y0) - 1}-01-01"
SEEDS = 1000
rng = np.random.default_rng(20261135)
ALL = ["E0", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "E10", "E11", "E12"]
WANT = os.environ.get("FX_ENTRIES", ",".join(ALL)).split(",")


def rsi(c, n):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def signals(x):
    c, h, l, N = x.c, x.h, x.l, x.N
    S = {}
    S["E0"] = np.sign(c - c.shift(20)).fillna(0)
    for k, n in (("E1", 20), ("E2", 55)):
        hi, lo = h.shift(1).rolling(n, min_periods=n).max(), l.shift(1).rolling(n, min_periods=n).min()
        S[k] = pd.Series(np.where(c > hi, 1, np.where(c < lo, -1, 0)), index=c.index)
    m50, m200 = c.rolling(50, min_periods=50).mean(), c.rolling(200, min_periods=200).mean()
    sd = np.sign(m50 - m200)
    S["E3"] = (sd.where((sd != sd.shift(1)) & sd.shift(1).notna() & (sd != 0), 0)).fillna(0)
    r2 = rsi(c, 2)
    S["E4"] = pd.Series(np.where((c > m200) & (r2 < 10), 1, np.where((c < m200) & (r2 > 90), -1, 0)), index=c.index)
    mb, sb = c.rolling(20, min_periods=20).mean(), c.rolling(20, min_periods=20).std()
    S["E5"] = pd.Series(np.where(c < mb - 2 * sb, 1, np.where(c > mb + 2 * sb, -1, 0)), index=c.index)
    rg = h - l
    nr7 = rg.shift(1) <= rg.shift(1).rolling(7, min_periods=7).min()
    ins = (h.shift(1) < h.shift(2)) & (l.shift(1) > l.shift(2))
    bo = np.where(c > h.shift(1), 1, np.where(c < l.shift(1), -1, 0))
    S["E6"] = pd.Series(np.where(nr7, bo, 0), index=c.index)
    S["E7"] = pd.Series(np.where(ins, bo, 0), index=c.index)
    wk = c.index.to_period("W-SUN")
    wh, wl = h.groupby(wk).max(), l.groupby(wk).min()
    pwh = pd.Series(wh.shift(1).reindex(wk).values, index=c.index); pwl = pd.Series(wl.shift(1).reindex(wk).values, index=c.index)
    S["E8"] = pd.Series(np.where(c > pwh, 1, np.where(c < pwl, -1, 0)), index=c.index)
    dd = np.sign(c.diff())
    up3 = (dd == 1) & (dd.shift(1) == 1) & (dd.shift(2) == 1); dn3 = (dd == -1) & (dd.shift(1) == -1) & (dd.shift(2) == -1)
    S["E9"] = pd.Series(np.where(up3, -1, np.where(dn3, 1, 0)), index=c.index)
    big = (c - c.shift(1)).abs() > 2 * N.shift(1)
    S["E10"] = pd.Series(np.where(big, np.sign(c - c.shift(1)), 0), index=c.index)
    S["E11"] = -S["E10"]
    sq = (N / x.tr.rolling(100, min_periods=100).mean()) < 0.7
    S["E12"] = S["E1"].where(sq, 0)
    return {k: v.fillna(0).astype(float) for k, v in S.items()}


R = {e: dict(T=[], noadd=[], coin=[[] for _ in range(SEEDS)], inst={}) for e in WANT}
for inst in INST:
    x = daily(inst, LOAD0, f"{Y1}-12-31", SRC)
    if x is None:
        continue
    cl, cs, comm = costs(inst, x)
    S = signals(x)
    win = np.asarray(x.index >= f"{Y0}-01-01")
    xs = x[win]
    a = [xs[k].values.astype(float) for k in ("o", "h", "l", "c", "hs", "N")]
    clw, csw = cl[win], cs[win]
    yrs = xs.index.year.values
    for e in WANT:
        d = S[e].values[win]
        t = simulate(*a, d, clw, csw, comm, 2.0, 3.0, 1.0, 4, True)
        tb = simulate(*a, d, clw, csw, comm, 2.0, 3.0, 1.0, 4, False)
        T = pd.DataFrame(t, columns=["i0", "i1", "units", "R", "gross", "side"]); T["inst"] = inst
        T["year"] = yrs[T.i1.astype(int)]; T["exit"] = xs.index[T.i1.astype(int)]
        R[e]["T"].append(T); R[e]["noadd"].append(tb[:, 3]); R[e]["inst"][inst] = T.R.mean()
        mask = d != 0
        for k in range(SEEDS):
            rd = np.where(mask, rng.choice([-1.0, 1.0], len(d)), 0.0)
            R[e]["coin"][k].append(simulate(*a, rd, clw, csw, comm, 2.0, 3.0, 1.0, 4, True)[:, 3])

rows, pv = [], []
for e in WANT:
    T = pd.concat(R[e]["T"], ignore_index=True)
    coin = np.array([np.concatenate(c).mean() if sum(len(z) for z in c) else np.nan for c in R[e]["coin"]])
    m = T.R.mean()
    p1 = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue if len(T) > 2 else 1.0
    p2 = float((np.sum(coin >= m) + 1) / (SEEDS + 1))
    yr = T.groupby("year").R.sum()
    gate = (yr.get(int(Y1) - 1, 0) + yr.get(int(Y1), 0)) >= 0 if not V1 else True
    streak = max((len(list(g)) for v, g in itertools.groupby(T.sort_values("exit").R < 0) if v), default=0)
    rows.append(dict(entry=e, n=len(T), net=m, gross=T.gross.mean(), coin=np.nanmean(coin), coin95=np.nanpercentile(coin, 95), p1=p1, p2=p2,
                     noadd=np.concatenate(R[e]["noadd"]).mean(), win=(T.R > 0).mean(), streak=streak, ypos=int((yr > 0).sum()), ny=len(yr),
                     gate=gate, instpos=sum(v > 0 for v in R[e]["inst"].values()), by_year=yr.round(1).to_dict()))
    T.to_csv(ROOT / f"reports/phase4/FXI_35_{e}_trades_{SRC}_{Y0}_{Y1}.csv", index=False)
F = pd.DataFrame(rows)
fam = F[F.entry != "E0"]
q = multipletests(list(fam.p1) + list(fam.p2), method="fdr_bh")[1]
F.loc[fam.index, "q1"], F.loc[fam.index, "q2"] = q[:len(fam)], q[len(fam):]
need = 2 if V1 else 4
print(f"source {SRC}, years {Y0}-{Y1}")
for r in F.itertuples():
    ok = r.entry != "E0" and r.q1 < .10 and r.q2 < .10 and r.ypos >= need and r.gate
    print(f"{r.entry:4s} n {r.n:4d} | net {r.net:+.3f} R (gross {r.gross:+.3f}) | coin {r.coin:+.3f} (95th {r.coin95:+.3f}) | p {r.p1:.3f}/{r.p2:.3f}"
          f"{'' if r.entry == 'E0' else f' q {r.q1:.3f}/{r.q2:.3f}'} | no-adds {r.noadd:+.3f} | win {r.win:.0%} run {r.streak} | years+ {r.ypos}/{r.ny} gate {r.gate} | inst+ {r.instpos}/{len(INST) if SRC != 'fxcm' else 7}"
          f" -> {'BOUNDARY' if r.entry == 'E0' else ('PASS' if ok else 'fail')}")
F.to_csv(ROOT / f"reports/phase4/FXI_35_summary_{SRC}_{Y0}_{Y1}.csv", index=False)
