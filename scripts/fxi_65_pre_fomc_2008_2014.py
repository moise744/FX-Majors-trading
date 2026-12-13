"""FXI-65 per reports/PREREG_FXI_65_PRE_FOMC_USD_2008_2014.md (FRED noon rates, 2008-2014)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats
SER = {"EUR": ("DEXUSEU", 1), "JPY": ("DEXJPUS", -1), "GBP": ("DEXUSUK", 1), "CHF": ("DEXSZUS", -1), "CAD": ("DEXCAUS", -1), "AUD": ("DEXUSAL", 1), "NZD": ("DEXUSNZ", 1)}
V = {}
for c, (s, sg) in SER.items():
    f = pd.read_csv(ROOT / f"data/fred_fx/{s}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    V[c] = sg * np.log(pd.to_numeric(f, errors="coerce"))
P = pd.DataFrame(V).loc["2007-12-01":"2014-12-31"].dropna()
USD = -P.mean(axis=1)
F = pd.read_csv(ROOT / "data/events/fomc_meeting_dates.csv", parse_dates=["fomc_statement_date"]).fomc_statement_date
F = F[(F >= "2008-01-01") & (F <= "2014-12-31")]
days = USD.index


def win(t):
    if t not in days:
        return np.nan, pd.Series(dtype=float)
    i = days.get_loc(t)
    return (USD.iloc[i] - USD.iloc[i - 1]) * 1e4, (P.iloc[i] - P.iloc[i - 1]) * 1e4


E = pd.Series({t: win(t)[0] for t in F}).dropna()
pc = pd.DataFrame({t: win(t)[1] for t in F if t in days}).T
fd = set(F.dt.date)
pl = pd.Series({t: (USD.iloc[i] - USD.iloc[i - 1]) * 1e4 for i, t in enumerate(days) if i > 0 and t.dayofweek in (1, 2, 3, 4)
                and t.year >= 2008 and not any(abs((t.date() - x).days) <= 2 for x in fd)})
p = stats.ttest_ind(E, pl, equal_var=False, alternative="less").pvalue
yd = E.groupby(E.index.year).mean() - pl.groupby(pl.index.year).mean()
ok = p < .05 and (yd < 0).sum() >= 4
print(f"2008-2014: FOMC noon->noon USD {E.mean():+.2f} bp (n {len(E)}, median {E.median():+.1f}, share<0 {(E<0).mean():.0%}) vs placebo {pl.mean():+.2f} (n {len(pl)}) | one-sided p {p:.4f}")
print(f"diff by year {yd.round(1).to_dict()} -> negative {(yd<0).sum()}/{len(yd)} -> {'PASS' if ok else 'FAIL'}")
print("per currency (value vs USD, bp; positive = USD weaker):", pc.mean().round(1).to_dict())
