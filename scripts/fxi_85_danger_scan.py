"""FXI-85 per reports/PREREG_FXI_85_DANGER_SCAN_SESSION_PLAN.md. FX_YEARS=2015-2020 (discovery)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import holidays
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.info.fedtone import score
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
LON = "Europe/London"
rng = np.random.default_rng(20261185)

# ---- events (UTC), level, scope ('USD' for all; 'EUR' EURUSD only; 'JPY' USDJPY only)
ev = []
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet"); cb["t"] = pd.to_datetime(cb.first_known, utc=True)
for src, scope in (("FOMC decision", "USD"), ("ECB decision", "EUR"), ("BoJ decision", "JPY")):
    for t in cb[cb.source == src].t:
        ev.append((t, "red", scope))
sp = pd.concat([pd.read_parquet(ROOT / f"data/text/fed_speeches/{f}.parquet") for f in ("index", "index_2021_2023", "index_2024_2025") if (ROOT / f"data/text/fed_speeches/{f}.parquet").exists()])
sp = sp[sp.ok].copy(); sp["t"] = pd.to_datetime(sp.first_known, utc=True)
for x in sp.itertuples():
    if x.rank in ("Chair", "Chairman"):
        ev.append((x.t, "red", "USD"))
    else:
        try:
            P = score(open(ROOT / x.path, encoding="utf-8").read())["P"]
        except Exception:
            P = 0
        if P >= 10:
            ev.append((x.t, "orange", "USD"))
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id"); A = A[A.importance == "high"]
for t in pd.to_datetime(A.first_known, utc=True).unique():
    ev.append((pd.Timestamp(t), "orange", "USD"))
EV = pd.DataFrame(ev, columns=["t", "level", "scope"]).drop_duplicates().sort_values("t")
EV = EV[(EV.t >= f"{Y0}-01-01") & (EV.t < END)]
YRS = range(int(Y0), int(Y1) + 1)
UKH, JPH = holidays.UK(years=YRS), holidays.Japan(years=YRS)
COMM = {"EURUSD": 0.61e-4, "USDJPY": 0.70e-4}
SCOPE = {"XAUUSD": {"USD"}, "EURUSD": {"USD", "EUR"}, "USDJPY": {"USD", "JPY"}}


def lt(d, hh, mm):
    return pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz=LON).tz_convert("UTC")


rows = []
for inst in ("XAUUSD", "EURUSD", "USDJPY"):
    b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31") if inst == "XAUUSD" else load_range(inst, f"{Y0}-01-01", f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid].copy()
    v["sp"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    idx = v.index; o, h, l, c, s = (v[k].values for k in ("open", "high", "low", "close", "sp"))
    mid_c = c + s / 2
    g = v.assign(mh=v.high + v.sp / 2, ml=v.low + v.sp / 2).groupby("fxday")
    adr = (g.mh.max() - g.ml.min()); adr.index = pd.to_datetime(adr.index)
    adr20 = adr.rolling(20, min_periods=20).mean().shift(1)
    evi = EV[EV.scope.isin(SCOPE[inst])]
    evt = evi.t.values.astype("datetime64[ns]").astype(np.int64) if len(evi) else np.array([], dtype=np.int64)
    for d in pd.bdate_range(f"{Y0}-01-05", f"{Y1}-12-31"):
        a0, a1, s0, s1, x1 = lt(d, 0, 0), lt(d, 7, 0), lt(d, 8, 0), lt(d, 11, 0), lt(d, 16, 30)
        i0, i1 = idx.searchsorted(a0), idx.searchsorted(a1)
        if i1 - i0 < 200:
            continue
        hi, lo = (h[i0:i1] + s[i0:i1] / 2).max(), (l[i0:i1] + s[i0:i1] / 2).min()
        A20 = adr20.asof(d) if d >= adr20.index[0] else np.nan
        if not np.isfinite(A20) or A20 <= 0:
            continue
        j0, j1, jx = idx.searchsorted(s0), idx.searchsorted(s1), idx.searchsorted(x1)
        if jx >= len(idx) or j1 - j0 < 60:
            continue
        side = 0; k = None
        for k in range(j0, j1):
            if mid_c[k] > hi:
                side = 1; break
            if mid_c[k] < lo:
                side = -1; break
        if side == 0 or k + 1 >= jx:
            continue
        e = k + 1
        entry = o[e] + s[e] if side > 0 else o[e]
        dist = 0.5 * A20
        stop = entry - side * dist; best = mid_c[e]
        # danger flags
        in_win = evt[(evt >= s0.value) & (evt <= x1.value)] if len(evt) else evt
        lvl_red = evi[(evi.t >= s0) & (evi.t <= x1)]
        danger = len(lvl_red) > 0 or d.date() in UKH or (inst == "USDJPY" and d.date() in JPH)
        # simulate path; version A (no event exit) and C (exit 30 min before the next event after entry)
        next_ev = [t for t in evt if t > idx[e].value] if len(evt) else []
        cut = (next_ev[0] - 30 * 60 * 10**9) if next_ev and next_ev[0] - 30 * 60 * 10**9 <= x1.value else None
        resA = resC = None
        stp = stop; bst = best
        for m in range(e, jx + 1):
            if cut is not None and resC is None and idx[m].value >= cut:
                resC = (c[m] if side > 0 else c[m] + s[m])
            if side > 0 and l[m] <= stp:
                px = min(stp, o[m]); resA = px
            elif side < 0 and h[m] + s[m] >= stp:
                px = max(stp, o[m] + s[m]); resA = px
            if resA is not None:
                break
            if side > 0:
                bst = max(bst, mid_c[m]); stp = max(stp, bst - dist)
            else:
                bst = min(bst, mid_c[m]); stp = min(stp, bst + dist)
        if resA is None:
            resA = c[jx] if side > 0 else c[jx] + s[jx]
        if resC is None:
            resC = resA
        else:
            # the event exit happens before the stop/time exit only if it came first; if the stop fired earlier, keep the stop price
            pass
        comm = 0.07 if inst == "XAUUSD" else COMM[inst] * entry
        rA = (side * (resA - entry) - comm) / dist
        rC = (side * (resC - entry) - comm) / dist
        rows.append(dict(inst=inst, d=d, year=d.year, side=side, danger=danger, rA=rA, rC=rC))
    print(inst, "done", flush=True)
X = pd.DataFrame(rows)
X.to_csv(ROOT / f"reports/phase4/FXI_85_trades_{Y0}_{Y1}.csv", index=False)
cl, dg = X[~X.danger], X[X.danger]
p1 = stats.ttest_ind(cl.rA, dg.rA, equal_var=False, alternative="greater").pvalue
p2 = stats.ttest_1samp(X.rC - X.rA, 0, alternative="greater").pvalue
Dv = X[~X.danger].rC
p3 = stats.ttest_1samp(Dv, 0, alternative="greater").pvalue
h = multipletests([p1, p2, p3], method="holm")[1]
yrD = X[~X.danger].groupby("year").rC.mean()
gate = yrD.reindex([int(Y1) - 1, int(Y1)]).sum() > 0
skip = X.danger.mean()
ctl = np.array([X.rA[rng.random(len(X)) >= skip].mean() for _ in range(1000)])
print(f"\nyears {Y0}-{Y1}: trades {len(X)} (danger days {X.danger.mean():.0%})")
print(f"A every day: {X.rA.mean():+.3f} R | clear {cl.rA.mean():+.3f} (n {len(cl)}) vs danger {dg.rA.mean():+.3f} (n {len(dg)}): T1 p {p1:.4f} Holm {h[0]:.4f}")
print(f"C exit-before-events: {X.rC.mean():+.3f} R vs A {X.rA.mean():+.3f}: T2 p {p2:.4f} Holm {h[1]:.4f}")
print(f"B skip danger: {cl.rA.mean():+.3f} R vs random-skip control mean {ctl.mean():+.3f} (95th {np.percentile(ctl,95):+.3f})")
print(f"D skip + exit (the full owner plan): {Dv.mean():+.3f} R (n {len(Dv)}): T3 p {p3:.4f} Holm {h[2]:.4f} | by year {yrD.round(3).to_dict()} positive {(yrD>0).sum()}/{len(yrD)} gate {gate} -> {'PASS' if h[2] < .05 and (yrD>0).sum() >= 4 and gate else 'FAIL'}")
for inst, g_ in X[~X.danger].groupby("inst"):
    print(f"  {inst}: D {g_.rC.mean():+.3f} R, win {(g_.rC>0).mean():.0%}, avg win {g_.rC[g_.rC>0].mean():+.2f} R, avg loss {g_.rC[g_.rC<0].mean():+.2f} R, best {g_.rC.max():+.1f} R, $/yr at $15 risk {g_.rC.sum()*15/6:+.0f}")
