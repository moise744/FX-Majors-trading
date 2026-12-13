"""FXI-91 per reports/PREREG_FXI_91_ACADEMIC_FX_FACTORS.md (FRED H.10 + OECD IRSTCI01, monthly, stops on daily closes)."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]; F = ROOT / "data/fred_fx"
CHECK = os.environ.get("FXI91_CHECK")          # comma list of strategy IDs to run once on 2006-2025 (only after a discovery pass)
SER = {"CAD": ("DEXCAUS", True, "CA"), "JPY": ("DEXJPUS", True, "JP"), "CHF": ("DEXSZUS", True, "CH"), "AUD": ("DEXUSAL", False, "AU"),
       "NZD": ("DEXUSNZ", False, "NZ"), "GBP": ("DEXUSUK", False, "GB"), "EUR": ("DEXUSEU", False, "EZ")}
rd = lambda f: pd.to_numeric(pd.read_csv(F / f"{f}.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0], errors="coerce")
P = pd.DataFrame({c: (1 / rd(s)) if inv else rd(s) for c, (s, inv, _) in SER.items()}).loc["1990-01-01":"2025-12-31"]
P = P.ffill(limit=3); P.loc[P.index < "1999-01-04", "EUR"] = np.nan
R = pd.DataFrame({c: rd(f"IRSTCI01{cc}M156N") for c, (_, _, cc) in SER.items()}); R["US"] = rd("IRSTCI01USM156N")
R = R.ffill()                                   # NZ ends 2024-12: held at its last value (disclosed)
N20 = P.diff().abs().rolling(20, min_periods=20).mean()
me = P.groupby(P.index.to_period("M")).apply(lambda x: x.index[-1]).values; me = pd.DatetimeIndex(me)
CURS = list(SER)


def rate(m_end):                                # month m-1 average (1-month lag), known at the end of month m
    key = (m_end.to_period("M") - 1).to_timestamp()
    return R.loc[:key].iloc[-1] if (R.index <= key).any() else None


def leg(c, side, t0, t1, k, rr):
    seg = P[c].loc[t0:t1].dropna()
    if len(seg) < 2 or not np.isfinite(N20[c].get(t0, np.nan)) or rr is None or not np.isfinite(rr[c]): return np.nan, np.nan
    e = seg.iloc[0]; dist = k * N20[c][t0]; stop = e - side * dist; x = seg.iloc[-1]; xd = seg.index[-1]
    for d, v in seg.iloc[1:].items():
        if (side > 0 and v <= stop) or (side < 0 and v >= stop): x, xd = v, d; break
    days = (xd - t0).days
    ret = side * np.log(x / e) + side * (rr[c] - rr["US"]) / 100 * days / 365 - 3e-4 - 0.01 * days / 365
    return ret, ret / (dist / e)


def table(lo, hi, k):
    rows = []
    for i in range(len(me) - 1):
        t0, t1 = me[i], me[i + 1]
        if not (pd.Timestamp(lo) <= t1 <= pd.Timestamp(hi)): continue
        rr = rate(t0); av = [c for c in CURS if np.isfinite(P[c].get(t0, np.nan))]
        r1 = {c: np.log(P[c][t0] / P[c].loc[:me[i - 1]].iloc[-1]) if i >= 1 else np.nan for c in av}
        r3 = {c: np.log(P[c][t0] / P[c].loc[:me[i - 3]].iloc[-1]) if i >= 3 and np.isfinite(P[c].loc[:me[i - 3]].iloc[-1]) else np.nan for c in av}
        afd = np.mean([rr[c] for c in av]) - rr["US"] if rr is not None else np.nan
        L = {(c, s): leg(c, s, t0, t1, k, rr) for c in av for s in (1, -1)}
        rows.append(dict(t=t1, av=av, r1=r1, r3=r3, afd=afd, L=L))
    return rows


def strat(rows, sid, rng=None):
    out, legsR = [], []
    for r in rows:
        av = r["av"]
        if sid in ("M1", "M3"):
            sc = r["r1"] if sid == "M1" else r["r3"]; ok = [c for c in av if np.isfinite(sc.get(c, np.nan))]
            if len(ok) < 4: continue
            order = sorted(ok, key=lambda c: sc[c]) if rng is None else list(rng.permutation(ok))
            legs = [(c, 1) for c in order[-2:]] + [(c, -1) for c in order[:2]]
        else:
            if not np.isfinite(r["afd"]): continue
            s = 1 if (sid == "DC" and r["afd"] > 0) or sid == "LONGFX" else -1
            if sid == "LONGUSD": s = -1
            legs = [(c, s) for c in av]
        v = [r["L"][lg] for lg in legs if np.isfinite(r["L"][lg][0])]
        if not v: continue
        out.append((r["t"], np.mean([a for a, _ in v]))); legsR += [b for _, b in v]
    s = pd.Series(dict(out)); return s, np.array(legsR)


def nw_p(s):
    m = sm.OLS(s.values, np.ones(len(s))).fit(cov_type="HAC", cov_kwds={"maxlags": 3}); return stats.norm.sf(m.tvalues[0])


def describe(tag, s, lr):
    yr = s.groupby(s.index.year).sum()
    return (f"{tag}: {s.mean()*1200:+.2f}%/yr (vol {s.std()*np.sqrt(12)*100:.1f}%, Sharpe {s.mean()/s.std()*np.sqrt(12):+.2f}), months {len(s)}, "
            f"years + {(yr>0).sum()}/{len(yr)} | legs {len(lr)}: win {(lr>0).mean():.0%}, avg win {lr[lr>0].mean():+.2f} R, avg loss {lr[lr<0].mean():+.2f} R, "
            f"mean {lr.mean():+.3f} R, $/yr at $15 per leg {lr.sum()*15/len(yr):+.0f}")


rng = np.random.default_rng(2026112901)
if CHECK:
    T = table("2006-01-01", "2025-12-31", 3)
    for sid in CHECK.split(","):
        s, lr = strat(T, sid); print(describe(f"CHECK 2006-25 {sid} k3", s, lr), f"| NW p {nw_p(s):.4f} -> {'PASS' if s.mean()>0 and nw_p(s)<.10 else 'FAIL'}")
        print("   by year %:", (s.groupby(s.index.year).sum() * 100).round(1).to_dict())
    sys.exit()
TB = {k: table("1991-01-01", "2005-12-31", k) for k in (2, 3, 4)}
print(f"discovery months: {len(TB[3])}; currencies per month {np.mean([len(r['av']) for r in TB[3]]):.1f}")
res, pv = {}, []
for sid in ("M1", "M3", "DC"):
    s, lr = strat(TB[3], sid); p = nw_p(s); pv.append(p); res[sid] = (s, lr, p)
    print(describe(f"{sid} k3", s, lr), f"| NW p {p:.4f}")
    for k in (2, 4):
        s2, l2 = strat(TB[k], sid); print(f"   k{k}: {s2.mean()*1200:+.2f}%/yr, legs mean {l2.mean():+.3f} R")
    print("   by year %:", (s.groupby(s.index.year).sum() * 100).round(1).to_dict())
h = multipletests(pv, method="holm")[1]
for sid, hh in zip(("M1", "M3", "DC"), h):
    s, lr, p = res[sid]; yrs = (s.groupby(s.index.year).sum() > 0).sum()
    same = all(np.sign(strat(TB[k], sid)[0].mean()) == np.sign(s.mean()) for k in (2, 4))
    if sid in ("M1", "M3"):
        ctl = [strat(TB[3], sid, rng)[0].mean() for _ in range(500)]; extra = s.mean() > np.percentile(ctl, 95); ex = f"random 95th {np.percentile(ctl,95)*1200:+.2f}%/yr"
    else:
        a, b = strat(TB[3], "LONGFX")[0].mean(), strat(TB[3], "LONGUSD")[0].mean(); extra = s.mean() > max(a, b); ex = f"always-long-FX {a*1200:+.2f}, always-long-USD {b*1200:+.2f}%/yr"
    ok = hh < .05 and s.mean() > 0 and yrs >= 9 and same and extra
    print(f"{sid}: Holm {hh:.4f}, years+ {yrs}/15, k2/k4 same sign {same}, {ex} -> {'DISCOVERY PASS' if ok else 'FAIL'}")
