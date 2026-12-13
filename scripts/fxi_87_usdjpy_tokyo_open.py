"""FXI-87 per reports/PREREG_FXI_87_USDJPY_TOKYO_OPEN_MOVE.md (discovery 2015-2020)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from engine.corpus import load_range
from engine.movements import detector as D
from engine.gotobi import gotobi_days
rng = np.random.default_rng(2026118701)
TK = "Asia/Tokyo"; COMM = 0.70e-4
b = load_range("USDJPY", "2014-11-01", "2020-12-31"); b = b[~b.index.duplicated()]
assert b.index.max() < pd.Timestamp("2021-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid].copy()
v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
idx = v.index; o, h, l, c, s = (v[k].values for k in ("open", "high", "low", "close", "sp")); mc = c + s / 2
g = v.assign(mh=v.high + v.sp / 2, ml=v.low + v.sp / 2).groupby("fxday")
adr = g.mh.max() - g.ml.min(); adr.index = pd.to_datetime(adr.index); adr20 = adr.rolling(20, min_periods=20).mean().shift(1)
gdays, jp = gotobi_days("2014-11-01", "2020-12-31"); gset = set(d.date() for d in gdays)


def t_(d, hh, mm):
    return pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz=TK).tz_convert("UTC")


S = []
for d in pd.bdate_range("2014-11-03", "2020-12-31"):
    if d.date() in jp: continue
    a0, a4, x1 = t_(d, 9, 0), t_(d, 9, 4), t_(d, 14, 59)
    i0, i4, ix = idx.searchsorted(a0), idx.searchsorted(a4), idx.searchsorted(x1)
    if i0 >= len(idx) or idx[i0] != a0 or i4 >= len(idx) or idx[i4] != a4 or ix >= len(idx) or ix - i4 < 200: continue
    A = adr20.asof(d - pd.Timedelta(days=1)) if d - pd.Timedelta(days=1) >= adr20.index[0] else np.nan
    if not np.isfinite(A): continue
    M = mc[i4] / (o[i0] + s[i0] / 2) - 1
    S.append(dict(d=d, M=M, A=A, e=i4 + 1, x=ix))
S = pd.DataFrame(S)
am = S.M.abs()
S["q1"] = am.shift(1).rolling(250, min_periods=250).quantile(1 / 3); S["q2"] = am.shift(1).rolling(250, min_periods=250).quantile(2 / 3)
S = S.dropna(); S = S[S.d >= "2015-01-01"].copy()
S["tier"] = np.where(am[S.index] > S.q2, "TOP", np.where(am[S.index] > S.q1, "MID", "LOW"))


def trade(e, x, side, A, k=0.25):
    entry = o[e] + s[e] if side > 0 else o[e]; dist = k * A; stop = entry - side * dist; best = mc[e]; px = None
    for m in range(e, x + 1):
        if side > 0 and l[m] <= stop: px = min(stop, o[m]); break
        if side < 0 and h[m] + s[m] >= stop: px = max(stop, o[m] + s[m]); break
        if side > 0: best = max(best, mc[m]); stop = max(stop, best - dist)
        else: best = min(best, mc[m]); stop = min(stop, best + dist)
    if px is None: px = c[x] if side > 0 else c[x] + s[x]
    net = side * (px - entry) - COMM * entry
    midgross = side * ((px + (s[min(x, m)] / 2 if side > 0 else -s[min(x, m)] / 2)) - (entry - s[e] / 2 if side > 0 else entry + s[e] / 2))
    return net / dist, midgross / dist


for k_ in (0.15, 0.25, 0.5):
    S[f"R{k_}"], S[f"G{k_}"] = zip(*[trade(int(r.e), int(r.x), np.sign(r.M), r.A, k_) for r in S.itertuples()])
S["year"] = S.d.dt.year; S["gotobi"] = S.d.dt.date.isin(gset)
S.to_csv(ROOT / "reports/phase4/FXI_87_days.csv", index=False)
TOP = S[S.tier == "TOP"]
p1 = stats.ttest_1samp(TOP["R0.25"], 0, alternative="greater").pvalue
ctl = [np.mean([trade(int(r.e), int(r.x), rng.choice([-1, 1]), r.A)[0] for r in TOP.itertuples()]) for _ in range(300)]
rho, p2 = stats.spearmanr(S.tier.map({"LOW": 0, "MID": 1, "TOP": 2}), S["G0.25"], nan_policy="omit")
p2 = p2 / 2 if rho > 0 else 1 - p2 / 2
hh = multipletests([p1, p2], method="holm")[1]
yr = TOP.groupby("year")["R0.25"].mean(); gate = yr.get(2019, 0) + yr.get(2020, 0) > 0
ok = hh[0] < .05 and TOP["R0.25"].mean() > np.percentile(ctl, 95) and (yr > 0).sum() >= 4 and gate
print(f"sessions {len(S)}; TOP {len(TOP)}")
print(f"T1 TOP k0.25: {TOP['R0.25'].mean():+.3f} R net (gross {TOP['G0.25'].mean():+.3f}), win {(TOP['R0.25']>0).mean():.0%}, p {p1:.4f} Holm {hh[0]:.4f}, random 95th {np.percentile(ctl,95):+.3f}; years {yr.round(3).to_dict()} gate {gate} -> {'PASS' if ok else 'FAIL'}")
print(f"T2 dose (gross R by tier): {S.groupby('tier')['G0.25'].mean().round(3).to_dict()} rho {rho:+.3f} p {p2:.4f} Holm {hh[1]:.4f}")
for k_ in (0.15, 0.25, 0.5):
    print(f"  k {k_}: TOP net {TOP[f'R{k_}'].mean():+.3f} R, $/yr at $15 {TOP[f'R{k_}'].sum()*15/6:+.0f}; MID {S[S.tier=='MID'][f'R{k_}'].mean():+.3f}")
print(f"  gotobi TOP {TOP[TOP.gotobi]['R0.25'].mean():+.3f} (n {TOP.gotobi.sum()}) vs other {TOP[~TOP.gotobi]['R0.25'].mean():+.3f}")
