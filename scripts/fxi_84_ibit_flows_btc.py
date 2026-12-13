"""FXI-84 per reports/PREREG_FXI_84_IBIT_FLOWS_BTC.md (discovery 2024-02 .. 2025-12)."""
import re
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import norm
ROOT = Path(__file__).resolve().parents[1]
s = open(ROOT / "data/flows/ibit_fund_download_2026-11-22.xls", encoding="utf-8", errors="ignore").read()
h = s[s.index('ss:Name="Historical"'):]; h = h[:h.index("</ss:Worksheet>")]
rows = [re.findall(r"<ss:Data[^>]*>(.*?)</ss:Data>", r, re.S) for r in re.findall(r"<ss:Row[^>]*>(.*?)</ss:Row>", h, re.S)]
I = pd.DataFrame(rows[1:], columns=rows[0]); I["d"] = pd.to_datetime(I["As Of"], format="%b %d, %Y")
I["so"] = pd.to_numeric(I["Shares Outstanding"], errors="coerce"); I = I.dropna(subset=["so"]).sort_values("d").set_index("d")
# validation
print(f"IBIT rows {len(I)} {I.index.min().date()}..{I.index.max().date()}, dups {int(I.index.duplicated().sum())}, so<=0 {int((I.so<=0).sum())}, max daily |change| {I.so.pct_change().abs().iloc[5:].max():.1%}")
I = I.loc[:"2025-12-31"]
f = I.so.pct_change(); z = f / f.rolling(60, min_periods=40).std().shift(1)
B = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/btc_binance/btcusdt_1h_2019_2025.csv")
B["t"] = pd.to_datetime(B.open_ms, unit="ms", utc=True) + pd.Timedelta(hours=1)   # close time of the hourly bar
b = np.log(B.set_index("t").close)
def at4(d):
    t = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=16, tz="America/New_York").tz_convert("UTC")
    return b.asof(t)
days = list(I.index)
X = []
for k in range(5, len(days) - 6):
    d = days[k]
    if d < pd.Timestamp("2024-02-01") or not np.isfinite(z.iloc[k]):
        continue
    p1, p6, pm4, p0 = at4(days[k + 1]), at4(days[k + 6]), at4(days[k - 4]), at4(days[k])
    X.append(dict(d=d, z=z.iloc[k], y=(p6 - p1) * 1e4, past5=(p1 - pm4) * 1e4, r1=(p1 - p0) * 1e4))
X = pd.DataFrame(X).dropna().set_index("d")
m = sm.OLS(X.y.values, sm.add_constant(X[["z", "past5", "r1"]].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
t = m.params[1] / m.bse[1]; p = float(norm.sf(t))
hy = X.groupby([X.index.year, (X.index.month > 6).astype(int)]).apply(lambda g: sm.OLS(g.y.values, sm.add_constant(g[["z", "past5", "r1"]].values)).fit().params[1])
ok = p < .05 and (hy > 0).sum() >= 3
print(f"days {len(X)}: z coefficient {m.params[1]:+.1f} bp per z (t {t:+.2f}) one-sided p {p:.4f} | half-years positive {(hy>0).sum()}/{len(hy)} {hy.round(1).to_dict()} -> {'PASS' if ok else 'FAIL'}")
print(f"flows chase price? corr(z, prior 5-day BTC return) {X[['z','past5']].corr().iloc[0,1]:+.3f}")
big = X[X.z > 1.5]; tr = big.y - 10
print(f"trade long BTC 5d when z>1.5 (overlapping, descriptive): n {len(big)}, net {tr.mean():+.1f} bp, win {(tr>0).mean():.0%}; all-days 5d mean {X.y.mean():+.1f} bp")
