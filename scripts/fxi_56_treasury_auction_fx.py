"""FXI-56 per reports/PREREG_FXI_56_TREASURY_AUCTION_FX.md."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
import os
from engine.corpus import load_range
if os.environ.get("FX_PRICE_SOURCE") == "fxcm":
    from engine.second_source import load_fxcm as load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
A = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv", parse_dates=["auctionDate"])
A = A[(A.tips == "No") & (A.floatingRate == "No")].copy()
A["tenor"] = A.securityTerm.str.extract(r"^(\d+)-Year")[0].astype(float)
A["tenor"] = A.tenor.where(~A.securityTerm.str.contains("Month") | A.tenor.isna(), A.tenor + 1)   # 9-Year 11-Month reopenings -> 10
A = A[A.tenor.isin([5, 7, 10, 20, 30])].sort_values("auctionDate")
A["z"] = A.groupby("tenor").bidToCoverRatio.transform(lambda s: (s - s.rolling(8, min_periods=6).mean().shift(1)) / s.rolling(8, min_periods=6).std().shift(1))
A = A[(A.auctionDate >= f"{Y0}-01-01") & (A.auctionDate <= f"{Y1}-12-31")].dropna(subset=["z"])
A = A[A.closingTimeCompetitive.str.startswith("01:00")]


def prep(b):
    b = b[~b.index.duplicated()]; assert b.index.max() < END; v = D.prepare(b); return v[v.valid]


J = prep(load_range("USDJPY", f"{Y0}-01-01", f"{Y1}-12-31")); G = prep(load_gold(f"{Y0}-01-01", f"{Y1}-12-31"))  # gold stays Dukascopy (FXCM has no gold)


def lev(v, d, hh, mm, col="mid"):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC")
    j = v.index.searchsorted(t, side="right") - 1
    return v[col].iloc[j] if j >= 0 and t - v.index[j] <= pd.Timedelta(minutes=5) else np.nan


rows = []
for _, a in A.iterrows():
    d = a.auctionDate; r = dict(d=d, year=d.year, z=a.z, tenor=a.tenor)
    for nm, v in (("J", J), ("G", G)):
        p0, p1, p2 = lev(v, d, 12, 59), lev(v, d, 13, 2), lev(v, d, 14, 0)
        r[nm + "first"] = np.log(p1 / p0) * 1e4; r[nm + "after"] = np.log(p2 / p1) * 1e4
        r[nm + "sp1"] = lev(v, d, 13, 2, "spread") / p1 * 1e4; r[nm + "sp2"] = lev(v, d, 14, 0, "spread") / p2 * 1e4; r[nm + "p"] = p1
    rows.append(r)
X = pd.DataFrame(rows).dropna(subset=["Jafter", "Gafter"])
print(f"auctions {len(X)} (by tenor {X.tenor.value_counts().to_dict()})")
p = {}
rJ = stats.spearmanr(X.z, X.Jafter); p["J"] = rJ.pvalue / 2 if rJ.statistic < 0 else 1 - rJ.pvalue / 2
rG = stats.spearmanr(X.z, X.Gafter); p["G"] = rG.pvalue / 2 if rG.statistic > 0 else 1 - rG.pvalue / 2
h = dict(zip(p, multipletests(list(p.values()), method="holm")[1]))
for nm, rr, sgn in (("USDJPY", rJ, -1), ("GOLD", rG, 1)):
    k = nm[0] if nm != "USDJPY" else "J"
    yr = X.groupby("year").apply(lambda g: stats.spearmanr(g.z, g[k + "after"]).statistic)
    ok = (h[k] < .05 and (sgn * yr > 0).sum() >= 4 and sgn * yr.iloc[-2:].sum() > 0) if Y0 == '2015' else (p[k] < .05 and (sgn * yr > 0).sum() >= 2)
    fc = stats.spearmanr(X.z, X[k + "first"]).statistic
    big = X[X.z.abs() >= 1]; dirn = sgn * np.sign(big.z)
    cost = (big[k + "sp1"] / 2 + big[k + "sp2"] / 2 + (0.7 if k == "J" else 0.07 / big[k + "p"] * 1e4))
    tr = dirn * big[k + "after"] - cost
    print(f"{nm}: positive control first 3 min rho {fc:+.3f} | AFTER 13:02-14:00 rho {rr.statistic:+.3f} p {p[k]:.4f} Holm {h[k]:.4f} | by year {yr.round(3).to_dict()} -> {'PASS' if ok else 'FAIL'}")
    print(f"      trade |z|>=1 (n {len(big)}): net {tr.mean():+.2f} bp, win {(tr>0).mean():.0%}")
