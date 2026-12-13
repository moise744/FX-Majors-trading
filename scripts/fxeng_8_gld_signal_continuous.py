"""FXENG-8 per reports/PREREG_FXENG_8_GLD_SIGNAL_CONTINUOUS.md."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.gld_premium import premium_series, zscore
from engine.info.rawstore import last_entry, read
from engine.gold_corpus import load_metal, load_gold
from engine.movements import detector as D

z = zscore(premium_series(read(last_entry("SRC-73", "gld_historical_archive.xlsx")["path"]))).dropna()
ff = pd.read_csv(ROOT / "data/fred_fx/DFF.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
ff = pd.to_numeric(ff, errors="coerce").ffill()
rng = np.random.default_rng(8)
for name, b in (("SILVER", load_metal("xagusd", "2005-09-01", "2025-12-31")), ("GOLD", load_gold("2005-09-01", "2025-12-31"))):
    b = b[~b.index.duplicated()]; v = D.prepare(b); v = v[v.valid].copy()
    v["spread"] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median())
    t = v.groupby("fxday").tail(1).set_index("fxday"); t.index = pd.to_datetime(t.index)
    r = np.log(t.mid).diff().shift(-1)          # close t -> close t+1
    hs = t.spread / 2 / t.mid
    gap = t.index.to_series().diff().dt.days.shift(-1).fillna(1)
    fr = ff.reindex(t.index, method="ffill") / 100
    # signal available from the FX day after the archive day
    zz = pd.Series(np.nan, index=t.index)
    pos = t.index.searchsorted(z.index, side="right")
    ok = pos < len(t.index); zz.iloc[pos[ok]] = z.values[ok]
    def strat(zv):
        s = zv.clip(-2, 2).div(2).ffill(limit=3).rolling(5, min_periods=1).mean().fillna(0)
        fin = np.where(s > 0, (fr + 0.025), 0.025) * s.abs() / 365 * gap
        net = s * r - (s.diff().abs() * (hs + 0.5e-4)) - fin
        return s, net
    s, net = strat(zz)
    out = []
    for lab, a, bnd in (("2006-14", "2006-01-01", "2014-12-31"), ("2015-20", "2015-01-01", "2020-12-31"), ("2021-23", "2021-01-01", "2023-12-31"), ("2024-25", "2024-01-01", "2025-12-31")):
        n, ss = net.loc[a:bnd].dropna(), s.loc[a:bnd]
        gross_exp = ss.abs().mean()
        ann = n.mean() * 252 / gross_exp * 100
        eq = n.cumsum(); dd = (eq - eq.cummax()).min() / gross_exp * 100
        rnd = []
        for _ in range(100):
            zr = zz.copy(); m = zr.notna(); zr[m] = zr[m].values * rng.choice([-1, 1], m.sum())
            _, nr = strat(zr); rnd.append(nr.loc[a:bnd].mean() * 252 / gross_exp * 100)
        out.append(f"{lab}: {ann:+.1f}%/yr per unit exposure, Sharpe {n.mean()/n.std()*np.sqrt(252):+.2f}, maxDD {dd:.0f}%, turnover {ss.diff().abs().mean()*252:.0f}/yr | random-sign mean {np.mean(rnd):+.1f}%/yr (95th {np.percentile(rnd,95):+.1f})")
    print(name); [print("   " + o) for o in out]
