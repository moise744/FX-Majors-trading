"""FXI-53 V1 per reports/PREREG_FXI_53_GOLD_AFTER_EQUITY_DROP_V1.md (only the gold test is pre-registered; other lines are context)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

END = pd.Timestamp("2024-01-01", tz="UTC")
Q = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/long_history/fred_NASDAQ100_1986_2026.csv")
Q.columns = ["date", "ndx"]; Q["date"] = pd.to_datetime(Q.date); Q["ndx"] = pd.to_numeric(Q.ndx, errors="coerce")
Q = Q.dropna().set_index("date").ndx; Q = Q[(Q.index >= "2020-09-01") & (Q.index <= "2023-12-31")]
r = np.log(Q).diff(); ez = r / r.rolling(60, min_periods=50).std().shift(1)


def closes(b):
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid]; t = v.groupby("fxday").tail(1).set_index("fxday"); t.index = pd.to_datetime(t.index); return t.mid


LM = pd.DataFrame({p: np.log(closes(load_range(p, "2020-12-01", "2023-12-31"))) for p in sorted({v[0] for v in PAIR_OF.values()})}).dropna()
S = pd.DataFrame({"JPY": ccy_index(LM, "JPY"), "CHF": ccy_index(LM, "CHF")})
S["GOLD"] = np.log(closes(load_gold("2020-12-01", "2023-12-31"))).reindex(S.index)
nxt = (S.shift(-1) - S) * 1e4   # FX day d close -> d+1 close
X = nxt.join(ez.rename("ez"), how="inner").dropna()
X = X[X.index >= "2021-01-01"]; X["drop"] = X.ez <= -2; X["year"] = X.index.year
print(f"days {len(X)}, drop days {int(X['drop'].sum())} by year {X[X['drop']].groupby('year').size().to_dict()}")
pv = {a: stats.ttest_ind(X[X['drop']][a], X[~X['drop']][a], equal_var=False, alternative="greater").pvalue for a in ("JPY", "CHF", "GOLD")}
h = dict(zip(pv, multipletests(list(pv.values()), method="holm")[1]))
for a in pv:
    print(f"  {a}: after drops {X[X['drop']][a].mean():+.2f} bp vs other {X[~X['drop']][a].mean():+.2f} | p {pv[a]:.4f} Holm {h[a]:.4f}")
X["basket"] = X[["JPY", "CHF", "GOLD"]].mean(axis=1)
yd = X[X['drop']].groupby("year").basket.mean() - X[~X['drop']].groupby("year").basket.mean()
gate = yd.reindex([2022, 2023]).sum() > 0
npass = sum(h[a] < .05 for a in h)
print(f"basket diff by year {yd.round(1).to_dict()} -> positive {(yd>0).sum()}/{len(yd)}, gate {gate}")
print(f"FAMILY: {npass}/3 Holm pass -> {'SUPPORTED' if npass >= 2 and (yd > 0).sum() >= 4 and gate else 'NOT SUPPORTED'}")
m = sm.OLS(X.basket.values, sm.add_constant(-X.ez.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
print(f"dose (all days): basket next-day per unit of equity fall z {m.params[1]:+.2f} bp (t {m.params[1]/m.bse[1]:+.2f})")
tr = X[X['drop']].basket - 2.0
print(f"trade long safe-haven basket next day after drops: net {tr.mean():+.2f} bp (win {(tr>0).mean():.0%}, n {len(tr)})")
# ---- the pre-registered FXI-53 test (one-sided: gold after drops < other days)
pg = stats.ttest_ind(X[X['drop']].GOLD, X[~X['drop']].GOLD, equal_var=False, alternative="less").pvalue
gy = X[X['drop']].groupby("year").GOLD.mean() - X[~X['drop']].groupby("year").GOLD.mean()
trg = -X[X['drop']].GOLD - 2.0
print(f"FXI-53 PRIMARY: gold after drops {X[X['drop']].GOLD.mean():+.2f} vs other {X[~X['drop']].GOLD.mean():+.2f} bp, one-sided p {pg:.4f}; diff by year {gy.round(1).to_dict()} -> {'PASS' if pg < .05 and (gy < 0).sum() >= 2 else 'FAIL'}")
print(f"short-gold trade after drops: net {trg.mean():+.2f} bp (win {(trg>0).mean():.0%}, n {len(trg)})")
