"""FXI-39 per reports/PREREG_FXI_39_ROUND_NUMBERS.md. FX_YEARS=2015-2020; FX_PRICE_SOURCE=fxcm (FX only)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
INST = {"EURUSD": (0.01, 0.61), "GBPUSD": (0.01, 0.52), "AUDUSD": (0.01, 0.93), "USDCAD": (0.01, 0.70), "USDJPY": (1.0, 0.70), "XAUUSD": (10.0, None)}
OFFS = {"round": [0.0], "placebo": [0.31, 0.69]}


def events(hp, lp, cl, H60, L60, LC60, HC60, g, o):
    """touch events for level set offset o (fraction of g); returns arrays (t index, level, side)."""
    out = []
    for side in (1, -1):
        if side == 1:
            kmin = np.floor((H60 - o * g) / g) + 1; kmax = np.floor((hp - o * g) / g)
            Lv = o * g + kmin * g
            ok = (kmax >= kmin) & (LC60 <= Lv - 0.1 * g)
        else:
            kmax = np.ceil((L60 - o * g) / g) - 1; kmin = np.ceil((lp - o * g) / g)
            Lv = o * g + kmax * g
            ok = (kmax >= kmin) & (HC60 >= Lv + 0.1 * g)
        ok &= np.isfinite(H60) & np.isfinite(L60)
        idx = np.nonzero(ok)[0]
        out.append(pd.DataFrame({"i": idx, "L": np.round(Lv[idx], 6), "s": side}))
    return pd.concat(out).sort_values("i")


rows = []
for inst, (g, cbp) in INST.items():
    if SRC == "fxcm" and inst == "XAUUSD":
        continue
    b = load_gold(f"{Y0}-01-01", f"{Y1}-12-31") if inst == "XAUUSD" else load_range(inst, f"{Y0}-01-01", f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b)
    full = pd.date_range(v.index.min(), v.index.max(), freq="1min")
    ok = v.valid.reindex(full).fillna(False).astype(bool)
    hp = (v.high + v.spread / 2).reindex(full).where(ok); lp = (v.low + v.spread / 2).reindex(full).where(ok)
    cl = v.mid.reindex(full).where(ok); sp = v.spread.reindex(full).where(ok)
    clf = cl.ffill(limit=4)
    H60 = hp.shift(1).rolling(60, min_periods=50).max().values; L60 = lp.shift(1).rolling(60, min_periods=50).min().values
    LC60 = cl.shift(1).rolling(60, min_periods=50).min().values; HC60 = cl.shift(1).rolling(60, min_periods=50).max().values
    hpv, lpv, clv, cfv, spv = hp.values, lp.values, cl.values, clf.values, sp.values
    n = len(full)
    comm = (cbp / 1e4) if cbp is not None else None
    for kind, offs in OFFS.items():
        for o in offs:
            E = events(hpv, lpv, clv, H60, L60, LC60, HC60, g, o)
            E = E[np.isfinite(hpv[E.i]) & np.isfinite(lpv[E.i])]
            last = {}
            for i, L, s in E.itertuples(index=False):
                t = full[i]
                if L in last and t - last[L] < pd.Timedelta(hours=24):
                    continue
                last[L] = t
                if i + 41 >= n:
                    continue
                r30 = s * (cfv[i + 30] - L) / L * 1e4
                c0 = clv[i]
                cm = comm if comm is not None else 0.07 / c0
                fade = (-s * (cfv[i + 30] - c0) / c0 - (spv[i] if np.isfinite(spv[i]) else np.nan) / c0 - cm) * 1e4
                c30, follow = np.nan, np.nan
                for j in range(i, i + 11):
                    if np.isfinite(clv[j]) and s * (clv[j] - L) >= 0.05 * g:
                        c30 = s * (cfv[j + 30] - clv[j]) / clv[j] * 1e4
                        follow = c30 - (spv[j] / clv[j] + cm) * 1e4
                        break
                rows.append(dict(inst=inst, kind=kind, t=t, year=t.year, L=L, s=s, r30=r30, c30=c30, fade=fade, follow=follow))
X = pd.DataFrame(rows)
X.to_csv(ROOT / f"reports/phase4/FXI_39_events_{SRC}_{Y0}_{Y1}.csv", index=False)
res = []
for inst in X.inst.unique():
    a = X[X.inst == inst]
    R, P = a[a.kind == "round"], a[a.kind == "placebo"]
    p1 = stats.ttest_ind(R.r30.dropna(), P.r30.dropna(), equal_var=False, alternative="less").pvalue
    Rc, Pc = R.c30.dropna(), P.c30.dropna()
    p2 = stats.ttest_ind(Rc, Pc, equal_var=False, alternative="greater").pvalue
    d1 = R.groupby("year").r30.mean() - P.groupby("year").r30.mean()
    d2 = R.groupby("year").c30.mean() - P.groupby("year").c30.mean()
    res.append(dict(inst=inst, nR=len(R), nP=len(P), r30R=R.r30.mean(), r30P=P.r30.mean(), p1=p1, y1=int((d1 < 0).sum()), g1=float(d1.iloc[-2:].sum()) < 0,
                    nbR=len(Rc), nbP=len(Pc), c30R=Rc.mean(), c30P=Pc.mean(), p2=p2, y2=int((d2 > 0).sum()), g2=float(d2.iloc[-2:].sum()) > 0,
                    fade=R.fade.mean(), fwin=(R.fade > 0).mean(), follow=R.follow.mean(), d1=d1.round(1).to_dict(), d2=d2.round(1).to_dict()))
F = pd.DataFrame(res)
h = multipletests(list(F.p1) + list(F.p2), method="holm")[1]
F["h1"], F["h2"] = h[:len(F)], h[len(F):]
print(f"source {SRC}, years {Y0}-{Y1}")
n1 = n2 = 0
for r in F.itertuples():
    ok1 = r.h1 < .05 and r.y1 >= 4 and r.g1; ok2 = r.h2 < .05 and r.y2 >= 4 and r.g2
    n1 += ok1; n2 += ok2
    print(f"{r.inst}: touches round {r.nR} / placebo {r.nP} | H1 R30 {r.r30R:+.2f} vs {r.r30P:+.2f} bp, Holm {r.h1:.4f}, years {r.y1}/6, gate {r.g1} -> {'PASS' if ok1 else 'fail'}"
          f" | H2 breaks {r.nbR}/{r.nbP}: C30 {r.c30R:+.2f} vs {r.c30P:+.2f}, Holm {r.h2:.4f}, years {r.y2}/6, gate {r.g2} -> {'PASS' if ok2 else 'fail'}")
    print(f"      fade-at-round trade net {r.fade:+.2f} bp (win {r.fwin:.0%}); follow-round-break net {r.follow:+.2f} bp | H1 diff by year {r.d1} | H2 diff by year {r.d2}")
print(f"FAMILY: H1 bounce {n1}/{len(F)} -> {'SUPPORTED' if n1 >= 3 else 'NOT SUPPORTED'}; H2 acceleration {n2}/{len(F)} -> {'SUPPORTED' if n2 >= 3 else 'NOT SUPPORTED'}")
