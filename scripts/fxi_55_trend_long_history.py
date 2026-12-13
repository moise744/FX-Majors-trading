"""FXI-55 per reports/PREREG_FXI_55_TREND_LONG_HISTORY.md. FX_YEARS=1999-2014 (discovery) | 2015-2020 (descriptive) | 2021-2025 (held-out one-shot)."""
import os, sys, itertools
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from engine.trend_pyramid import simulate

Y0, Y1 = os.environ.get("FX_YEARS", "1999-2014").split("-")
rng = np.random.default_rng(20261155)
SER = {"EUR": ("DEXUSEU", 1), "JPY": ("DEXJPUS", -1), "GBP": ("DEXUSUK", 1), "CHF": ("DEXSZUS", -1), "CAD": ("DEXCAUS", -1), "AUD": ("DEXUSAL", 1), "NZD": ("DEXUSNZ", 1)}
V = {}
for c, (s, sg) in SER.items():
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    V[c] = sg * np.log(pd.to_numeric(f, errors="coerce"))
P = pd.DataFrame(V).loc["1997-06-01":f"{Y1}-12-31"].dropna()
assert P.index.max() <= pd.Timestamp(f"{Y1}-12-31")
r = P.diff()
# ---- S1 TSMOM monthly
me = P.groupby(P.index.to_period("M")).tail(1)
vol = (r.rolling(60, min_periods=50).std() * np.sqrt(252)).reindex(me.index)
sig = np.sign(me - me.shift(12))
w = (sig * (0.10 / vol)).clip(-3, 3) / 7
fwd = me.shift(-1) - me
gross = (w * fwd).sum(axis=1)
turn = (w - w.shift(1)).abs().sum(axis=1)
net = gross - turn * 1.5e-4 - w.abs().sum(axis=1) * 0.01 / 12
M = pd.DataFrame({"gross": gross, "net": net}).loc[f"{Y0}-01-01":f"{Y1}-12-31"].iloc[:-1]
M = M[w.loc[M.index].abs().sum(axis=1) > 0]
mm = sm.OLS(M.net.values, np.ones(len(M))).fit(cov_type="HAC", cov_kwds={"maxlags": 12}); pa = float(norm.sf(mm.params[0] / mm.bse[0]))
mag = (0.10 / vol).clip(-3, 3) / 7
rand = []
for _ in range(1000):
    rs = pd.DataFrame(rng.choice([-1.0, 1.0], sig.shape), index=sig.index, columns=sig.columns) * sig.notna()
    wr = rs * mag; g = (wr * fwd).sum(axis=1); tr = (wr - wr.shift(1)).abs().sum(axis=1)
    rand.append((g - tr * 1.5e-4 - wr.abs().sum(axis=1) * 0.01 / 12).loc[M.index].mean())
pb = float((np.sum(np.array(rand) >= M.net.mean()) + 1) / 1001)
p1 = max(pa, pb)
yr1 = M.net.groupby(M.index.year).sum()
# ---- S2 owner's daily system on closes
TT, coin = [], [[] for _ in range(1000)]
for c in SER:
    x = P[c].dropna(); px = np.exp(x)
    N = px.diff().abs().rolling(20, min_periods=20).mean()
    d = np.sign(px - px.shift(20)).fillna(0)
    win = np.asarray(px.index >= f"{Y0}-01-01")
    o = h = l = cc = px.values[win].astype(float); n = len(cc); z = np.zeros(n)
    hs = np.full(n, 0.75e-4)          # half of the 1.5 bp round trip, charged at entry and exit
    fin = np.full(n, -0.01 / 365 * 1.4)  # financing proxy per calendar-ish day held
    args = (o, h, l, cc, hs, N.values[win].astype(float))
    t = simulate(*args, d.values[win].astype(float), fin, fin, 0.0, 2.0, 3.0, 1.0, 4, True)
    T = pd.DataFrame(t, columns=["i0", "i1", "units", "R", "gross", "side"]); T["c"] = c; T["year"] = px.index[win][T.i1.astype(int)].year
    TT.append(T)
    dv = d.values[win]
    for k in range(1000):
        rd = np.where(dv != 0, rng.choice([-1.0, 1.0], n), 0.0)
        coin[k].append(simulate(*args, rd, fin, fin, 0.0, 2.0, 3.0, 1.0, 4, True)[:, 3])
T = pd.concat(TT, ignore_index=True)
cm = np.array([np.concatenate(z).mean() for z in coin])
p2a = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue; p2b = float((np.sum(cm >= T.R.mean()) + 1) / 1001); p2 = max(p2a, p2b)
yr2 = T.groupby("year").R.sum()
h = multipletests([p1, p2], method="holm")[1]
ny = int(Y1) - int(Y0) + 1
disc = Y0 == "1999"; need = 10 if disc else 3
print(f"years {Y0}-{Y1}")
print(f"S1 TSMOM: net {M.net.mean()*12*100:+.2f}%/yr (gross {M.gross.mean()*12*100:+.2f}), Sharpe {M.net.mean()/M.net.std()*np.sqrt(12):+.2f}, max DD {((M.net.cumsum()-M.net.cumsum().cummax()).min())*100:+.1f}% | "
      f"NW p {pa:.4f}, random-sign p {pb:.4f} (random mean {np.mean(rand)*1200:+.2f}%/yr) -> p {p1:.4f} Holm {h[0]:.4f} | years + {(yr1>0).sum()}/{len(yr1)}")
print(f"   S1 by year (%): {(yr1*100).round(1).to_dict()}")
print(f"S2 owner system (closes): n {len(T)}, net {T.R.mean():+.3f} R, coin {cm.mean():+.3f} (95th {np.percentile(cm,95):+.3f}), p {p2a:.4f}/{p2b:.4f} -> Holm {h[1]:.4f} | win {(T.R>0).mean():.0%} | years + {(yr2>0).sum()}/{len(yr2)}")
print(f"   S2 by year (R): {yr2.round(1).to_dict()} | per currency {T.groupby('c').R.mean().round(3).to_dict()}")
for nm, hh, yy in (("S1", h[0], yr1), ("S2", h[1], yr2)):
    ok = (hh < .05 and (yy > 0).sum() >= need) if disc else None
    print(f"{nm}: {'PASS' if ok else ('FAIL' if disc else 'see held-out rule')}")
