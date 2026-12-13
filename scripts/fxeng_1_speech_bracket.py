"""FXENG-1 per reports/PREREG_FXENG_1_SPEECH_BRACKET.md. Engineering on spent periods 2015-2025 (no 2026)."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.execution_bracket import simulate
from engine.info.fedtone import score
from engine.movements import detector as D
from engine.movements.burstvol import causal_slot_median, ranges_at

NY = "America/New_York"
PIP = {"EURUSD": 1e-4, "USDJPY": 1e-2}
SLIP = 0.2
KS = (0.5, 1.0)
PERIODS = [("2015-2020", "2015-01-01", "2021-01-01"), ("2021-2023", "2021-01-01", "2024-01-01"), ("2024-2025", "2024-01-01", "2026-01-01")]
END = pd.Timestamp("2026-01-01", tz="UTC")
MIN = 60 * 10**9

# speeches
I = pd.concat([pd.read_parquet(ROOT / f"data/text/fed_speeches/{f}.parquet") for f in ("index", "index_2021_2023", "index_2024_2025")], ignore_index=True)
I = I[I.ok].copy()
I["first_known"] = pd.to_datetime(I.first_known, utc=True)
I["P"] = [score(open(ROOT / p, encoding="utf-8").read())["P"] for p in I.path]
I = I.sort_values("first_known").reset_index(drop=True)
spk = np.sort(pd.DatetimeIndex(I.first_known).asi8)

# exclusion: owned calendar (high + FOMC) through 2024, reconstruction for 2025
E_cal = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet")
A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E_cal, left_on="cid", right_on="id", how="left")
cbd = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
cal = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cbd[cbd.source == "FOMC decision"].first_known, utc=True)])
cal = cal[cal < pd.Timestamp("2025-01-01", tz="UTC")]
spec = importlib.util.spec_from_file_location("vus", ROOT / "scripts/validate_us_schedule_2024.py"); vus = importlib.util.module_from_spec(spec); spec.loader.exec_module(vus)
rec25 = np.concatenate([x.asi8 for x in vus.build(2025).values()])
sch = np.sort(np.concatenate([pd.DatetimeIndex(cal).asi8, rec25]))


def near(arr, t_ns, before_min, after_min):
    pos = np.searchsorted(arr, t_ns - before_min * MIN)
    return pos < len(arr) and arr[pos] <= t_ns + after_min * MIN


px = {}
for pair in PIP:
    bars = load_range(pair, "2015-01-01", "2025-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars)
    full_idx = pd.date_range(v.index.min(), v.index.max(), freq="1min")
    w = v.reindex(full_idx)
    ok = w.valid.fillna(False).astype(bool).to_numpy()
    bh = np.where(ok, w.high.to_numpy(), np.nan); bl = np.where(ok, w.low.to_numpy(), np.nan)
    bc = np.where(ok, w.close.to_numpy(), np.nan); sp = np.where(ok, w.spread.to_numpy(), np.nan)
    mid = pd.Series(np.where(ok, w.mid.to_numpy(), np.nan), index=full_idx)
    grid = pd.date_range("2015-01-01", "2025-12-31 23:45", freq="15min", tz="UTC")
    G = ranges_at(mid.dropna(), grid, h=60)
    ef = causal_slot_median(G.fwd_range.where((G.fwd_n >= 50) & (G.fwd_range > 0)))
    px[pair] = dict(t0=full_idx[0], bh=bh, bl=bl, bc=bc, sp=sp, mid=mid.to_numpy(), ef=ef)
    print(pair, "ready", flush=True)


def one(pair, t, k):
    """Bracket at decision minute t1 = t + 1 min; orders live over the next 60 minutes. None if unusable."""
    d_ = px[pair]
    i1 = int((t.floor("min") + pd.Timedelta(minutes=1) - d_["t0"]) / pd.Timedelta(minutes=1))
    if i1 < 0 or i1 + 61 > len(d_["bc"]):
        return None
    m0 = d_["mid"][i1]
    E = d_["ef"].get(t.floor("15min"), np.nan)
    sl = slice(i1 + 1, i1 + 61)
    if not (np.isfinite(m0) and E > 0) or np.isfinite(d_["bc"][sl]).sum() < 50:
        return None
    side, en, ex, pnl, why = simulate(d_["bh"][sl], d_["bl"][sl], d_["bc"][sl], d_["sp"][sl], m0, k * E, SLIP * PIP[pair])
    mm = d_["mid"][sl]
    hit = np.nanmax(np.abs(mm - m0)) >= k * E          # stop-hit risk for a position open at t + 1 with a stop k*E away
    return dict(side=side, pnl_pip=pnl / PIP[pair], why=why, E_pip=E / PIP[pair], risk_hit=bool(hit))


rows = []
for pname, a, b in PERIODS:
    lo, hi = pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC")
    rng = np.random.default_rng(20261123)
    S = I[(I.P >= 10) & (I.first_known >= lo) & (I.first_known + pd.Timedelta(minutes=61) < hi)]
    for x in S.itertuples():
        t = x.first_known
        if near(sch, t.value, 120, 60):
            continue
        loc = t.tz_convert(NY)
        cands = [(loc + pd.Timedelta(weeks=kk)).tz_convert("UTC") for kk in range(-8, 9) if kk != 0]
        rng.shuffle(cands)
        cands = [c for c in cands if lo <= c and c + pd.Timedelta(minutes=61) < hi and not near(spk, c.value, 120, 120) and not near(sch, c.value, 120, 60)]
        for pair in PIP:
            for k in KS:
                r = one(pair, t, k)
                if r is None:
                    continue
                rows.append(dict(period=pname, year=loc.year, kind="speech", sid=x.Index, pair=pair, k=k, **r))
                got = 0
                for c in cands:
                    if got == 6:
                        break
                    rc = one(pair, c, k)
                    if rc is None:
                        continue
                    rows.append(dict(period=pname, year=loc.year, kind="control", sid=x.Index, pair=pair, k=k, **rc)); got += 1
    print(pname, "done", flush=True)

R = pd.DataFrame(rows)
R.to_csv(ROOT / "reports/phase4/FXENG_1_trades.csv", index=False)
out, ps = [], []
for (pair, k), g in R.groupby(["pair", "k"]):
    g = g.dropna(subset=["pnl_pip"])   # 6 control time-exits lack a closing spread (data gap); dropped
    sT = g[(g.kind == "speech") & (g.side != 0)]; cT = g[(g.kind == "control") & (g.side != 0)]
    e1 = stats.ttest_1samp(sT.pnl_pip, 0, alternative="greater")
    e2 = stats.ttest_ind(sT.pnl_pip, cT.pnl_pip, equal_var=False, alternative="greater")
    per = sT.groupby("period").pnl_pip.mean()
    ps += [e1.pvalue, e2.pvalue]
    sp_ = g[g.kind == "speech"]; cp_ = g[g.kind == "control"]
    out.append(dict(pair=pair, k=k, speeches=len(sp_), trades=len(sT), trigger=round(len(sT) / len(sp_), 2),
                    net_pip=round(sT.pnl_pip.mean(), 2), net_ctrl=round(cT.pnl_pip.mean(), 2), p_E1=e1.pvalue, p_E2=e2.pvalue,
                    win=round((sT.pnl_pip > 0).mean(), 2), avg_win=round(sT[sT.pnl_pip > 0].pnl_pip.mean(), 1),
                    avg_loss=round(sT[sT.pnl_pip <= 0].pnl_pip.mean(), 1), worst=round(sT.pnl_pip.min(), 1),
                    stopped=round((sT.why == "stop").mean(), 2), net_after_comm=round(sT.pnl_pip.mean() - 0.6, 2),
                    periods_pos=int((per > 0).sum()), by_period=per.round(2).to_dict(),
                    risk_hit_speech=round(sp_.risk_hit.mean(), 3), risk_hit_ctrl=round(cp_.risk_hit.mean(), 3)))
h = multipletests(ps, method="holm")[1]
O = pd.DataFrame(out)
O["holm_E1"], O["holm_E2"] = h[0::2], h[1::2]
O["useful"] = (O.holm_E1 < .05) & (O.holm_E2 < .05) & (O.periods_pos >= 2)
pd.set_option("display.width", 250)
print(O.drop(columns=["by_period"]).round(4).to_string(index=False))
for r in O.itertuples():
    print(f"  {r.pair} k={r.k}: net by period {r.by_period}")
print("USEFUL:", O[O.useful][["pair", "k"]].values.tolist() or "none")
