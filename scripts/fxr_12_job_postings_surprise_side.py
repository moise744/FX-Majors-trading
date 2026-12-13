"""FXR-12 per reports/PREREG_FXR_12_JOB_POSTINGS_SURPRISE_SIDE.md (point-in-time Indeed vintages; Forex Factory dates; no prices).
FXR12_CHECK=1 runs the one-shot 2023-01 -> 2025-04 check (only after a discovery pass)."""
import os, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

CHECK = os.environ.get("FXR12_CHECK") == "1"
V = pd.read_parquet(ROOT / "data/indeed/vintages.parquet"); V["kn"] = V.known.dt.tz_convert("UTC").dt.tz_localize(None)
d = pd.read_csv(ROOT / "data/forexfactory_hf/forex_factory_cache.csv"); d["day"] = pd.to_datetime(d.DateTime.str[:10])
num = lambda x: (lambda m: float(m.group(1)) * {"K": 1e3, "M": 1e6}.get(m.group(2), 1) if m else np.nan)(re.match(r"^\s*(-?[\d.]+)\s*([KM%]?)", x.replace(",", "")) if isinstance(x, str) else None)
d["a"], d["f"] = d.Actual.map(num), d.Forecast.map(num)
REL = [("USD", "Non-Farm Employment Change", "US", "America/New_York", 1), ("CAD", "Employment Change", "CA", "America/Toronto", 1),
       ("AUD", "Employment Change", "AU", "Australia/Sydney", 1), ("GBP", "Claimant Count Change", "GB", "Europe/London", -1)]
rows = []
for cur, ev, cc, tz, sgn in REL:
    x = d[(d.Currency == cur) & (d.Event == ev)].dropna(subset=["a", "f"]).drop_duplicates("day")
    vc = V[V.cc == cc]; kn = np.sort(vc.kn.unique())
    for _, r in x.iterrows():
        cut = pd.Timestamp(r.day.date(), tz=tz).tz_convert("UTC").tz_localize(None)
        k = np.searchsorted(kn, np.datetime64(cut), side="right") - 1
        if k < 0: continue
        g = vc[vc.kn == kn[k]].sort_values("date").set_index("date").v
        if len(g) < 120: continue
        m30 = g.rolling(30).mean(); c30 = np.log(m30) - np.log(m30.shift(30))
        ref = c30.iloc[-365:-1].mean() if c30.notna().sum() > 60 else np.nan
        rows.append(dict(cur=cur, day=r.day, out=sgn * np.sign(r.a - r.f), P1=np.sign(c30.iloc[-1] - ref), P2=np.sign(c30.iloc[-1]),
                         mag=abs(c30.iloc[-1] - ref), vint=pd.Timestamp(kn[k]), last_obs=g.index.max()))
X = pd.DataFrame(rows)
assert (X.vint < X.day + pd.Timedelta(days=1)).all() and (X.last_obs < X.day).all()
b = X[(X.cur == "USD") & (X.day.dt.strftime("%Y-%m") == "2022-03")].iloc[0]
print(f"boundary USD NFP {b.day:%Y-%m-%d}: vintage {b.vint:%Y-%m-%d %H:%M} UTC, data to {b.last_obs:%Y-%m-%d}, P1 {b.P1:+.0f}, P2 {b.P2:+.0f}, outcome {b.out:+.0f}")
note = ""
W = X[(X.day >= "2023-01-01") & (X.day <= "2025-04-30")] if CHECK else X[(X.day >= "2021-03-01") & (X.day <= "2022-12-31")]
lab = "CHECK 2023-01..2025-04" if CHECK else "DISCOVERY 2021-03..2022-12"
print(lab, "releases:", W.cur.value_counts().to_dict(), "ties", f"{(W.out == 0).mean():.0%}", note)
ps = []
for s in ("P1", "P2"):
    z = W[(W.out != 0) & W[s].notna() & (W[s] != 0)]; h = z[s] == z.out
    p = stats.binomtest(int(h.sum()), len(z), .5, alternative="greater").pvalue; ps.append(p)
    big = z.mag >= z.mag.median()
    print(f"{lab} {s}: calls {len(z)}, same side {h.mean():.1%}, p {p:.4f}; per country {h.groupby(z.cur).mean().round(2).to_dict()}; "
          f"large/small signal {h[big].mean():.0%}/{h[~big].mean():.0%}; by year {h.groupby(z.day.dt.year).mean().round(2).to_dict()}")
hol = multipletests(ps, method="holm")[1]
z = W[(W.out != 0) & W.P1.notna() & (W.P1 != 0)]; n3 = ((z.P1 == z.out).groupby(z.cur).mean() > .5).sum()
print(f"T1 P1: Holm {hol[0]:.4f}, countries above 50%: {n3}/4 -> {'PASS' if hol[0] < .05 and n3 >= 3 else 'FAIL'}; P2 Holm {hol[1]:.4f}")
