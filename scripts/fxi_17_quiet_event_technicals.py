"""FXI-17 per reports/PREREG_FXI_17_QUIET_VS_EVENT_DAY_TECHNICALS.md. Discovery 2015-2020 ONLY (asserted)."""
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

NY = "America/New_York"
END = pd.Timestamp("2021-01-01", tz="UTC")
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id")
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
I = pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet"); I = I[I.ok]
ts = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True), pd.to_datetime(I.first_known, utc=True)])
ny = ts.dt.tz_convert(NY); ny = ny[(ny.dt.hour >= 8) & (ny.dt.hour < 16)]
EVENT = set(pd.to_datetime(ny.dt.date))


def sim(name, bars):
    assert bars.index.max() < END
    v = D.prepare(bars)
    v = v[v.valid].copy()
    t = v.index.tz_convert(NY)
    v["d"] = pd.to_datetime(t.date); v["hm"] = t.hour * 60 + t.minute
    s = v[(v.hm >= 8 * 60) & (v.hm < 16 * 60)].copy()
    s["lm"] = np.log(s.mid); s["ask"] = s.close + s.spread
    rng = s.groupby("d").lm.agg(lambda x: x.max() - x.min())
    unit = rng.rolling(20, min_periods=15).median().shift(1)
    rows = []
    for d, g in s.groupby("d"):
        U = unit.get(d, np.nan)
        if not np.isfinite(U) or d.dayofweek >= 5:
            continue
        g = g.set_index("hm")
        quiet = d not in EVENT
        # B1 reversion
        for h in (10, 11, 12, 13, 14):
            k = h * 60
            if k not in g.index or k + 61 not in g.index or k + 1 not in g.index:
                continue
            dev = g.lm.loc[k] - g.lm.loc[:k].mean()
            if abs(dev) >= 0.25 * U:
                e, x = g.loc[k + 1], g.loc[k + 61]
                pnl = (e.close - x.ask) / e.close if dev > 0 else (x.close - e.ask) / e.ask
                rows.append(dict(inst=name, d=d, year=d.year, quiet=quiet, beh="B1", pnl=pnl * 1e4)); break
        # B2 breakout
        orw = g.loc[8 * 60:9 * 60 + 59]
        if len(orw) < 90:
            continue
        hi, lo = orw.mid.max(), orw.mid.min()
        w = g.loc[10 * 60:14 * 60 + 59]
        hit = w[(w.mid > hi) | (w.mid < lo)]
        if len(hit) and 15 * 60 + 59 in g.index:
            k = hit.index[0]
            if k + 1 in g.index:
                e, x = g.loc[k + 1], g.loc[15 * 60 + 59]
                up = hit.mid.iloc[0] > hi
                pnl = (x.close - e.ask) / e.ask if up else (e.close - x.ask) / e.close
                rows.append(dict(inst=name, d=d, year=d.year, quiet=quiet, beh="B2", pnl=pnl * 1e4))
    print(name, "done", flush=True)
    return rows


rows = []
for pair in ("EURUSD", "USDJPY"):
    b = load_range(pair, "2015-01-01", "2020-12-31"); rows += sim(pair, b[~b.index.duplicated()])
rows += sim("XAUUSD", load_gold("2015-01-01", "2020-12-31"))
X = pd.DataFrame(rows)
print("dropped trades with a missing spread value:", int(X.pnl.isna().sum()))
X = X.dropna(subset=["pnl"])
X.to_csv(ROOT / "reports/phase4/FXI_17_trades.csv", index=False)
res = []
for (inst, beh), g in X.groupby(["inst", "beh"]):
    pred = g[g.quiet] if beh == "B1" else g[~g.quiet]
    other = g[~g.quiet] if beh == "B1" else g[g.quiet]
    pa = stats.ttest_1samp(pred.pnl, 0, alternative="greater").pvalue
    pb = stats.ttest_ind(pred.pnl, other.pnl, equal_var=False, alternative="greater").pvalue
    yr = pred.groupby("year").pnl.mean()
    res.append(dict(inst=inst, beh=beh, n_pred=len(pred), mean_pred=pred.pnl.mean(), n_other=len(other), mean_other=other.pnl.mean(),
                    pa=pa, pb=pb, yrs=int((yr > 0).sum()), gate=float(yr.get(2019, 0) + yr.get(2020, 0)), by_year=yr.round(2).to_dict(),
                    win=(pred.pnl > 0).mean()))
R = pd.DataFrame(res)
h = multipletests(list(R.pa) + list(R.pb), method="holm")[1]
R["ha"], R["hb"] = h[:len(R)], h[len(R):]
for r in R.itertuples():
    state = "quiet" if r.beh == "B1" else "event"
    other = "event" if r.beh == "B1" else "quiet"
    ok = r.ha < .05 and r.hb < .05 and r.yrs >= 4 and r.gate >= 0
    print(f"{r.inst} {r.beh} ({'reversion' if r.beh == 'B1' else 'breakout'}): {state} days {r.mean_pred:+.2f} bp (n {r.n_pred}, win {r.win:.0%}, Holm {r.ha:.3f}, years + {r.yrs}/6, 2019+20 {r.gate:+.2f}) "
          f"| {other} days {r.mean_other:+.2f} bp (n {r.n_other}) | contrast Holm {r.hb:.3f} -> {'PASS' if ok else 'FAIL'}")
    print(f"      by year ({state}): {r.by_year}")
