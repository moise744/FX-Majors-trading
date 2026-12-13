"""FXI-15-V1 per reports/PREREG_FXI_15_V1_FOMC.md (generated from the FXI-15 code). 2021-2023 only (asserted)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
import os
SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":   # second source for the USD legs only (FXCM has no gold)
    from engine.second_source import load_fxcm as load_range
from engine.gold_corpus import load_gold
from engine.movements import detector as D

END = pd.Timestamp("2024-01-01", tz="UTC")
NY = "America/New_York"
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
F = pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)
F = F[(F >= "2021-01-01") & (F < END)].sort_values()
assert len(F) == 24 and (F.dt.tz_convert(NY).dt.hour == 14).all()

legs = []
for pair, s in [("EURUSD", -1), ("GBPUSD", -1), ("AUDUSD", -1), ("NZDUSD", -1), ("USDJPY", 1), ("USDCHF", 1), ("USDCAD", 1)]:
    b = load_range(pair, "2020-12-01", "2023-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); legs.append(s * np.log(v.mid.where(v.valid)).rename(pair))
    if pair == "EURUSD":
        eur = v[["close", "spread", "mid"]].where(v.valid)
L = pd.concat(legs, axis=1).dropna()
full = pd.date_range(L.index.min(), L.index.max(), freq="1min")
USD = L.mean(axis=1).reindex(full).ffill(limit=4)
g = load_gold("2020-12-01", "2023-12-31"); assert g.index.max() < END
vg = D.prepare(g)
GOLD = np.log(vg.mid.where(vg.valid)).reindex(full).ffill(limit=4)
eur = eur.reindex(full).ffill(limit=4); gq = vg[["close", "spread"]].where(vg.valid).reindex(full).ffill(limit=4)
print("prices ready", flush=True)


def at(s, day, hm):
    return s.get(pd.Timestamp(f"{day:%Y-%m-%d} {hm}").tz_localize(NY).tz_convert("UTC"), np.nan)


def mw(s, day):
    return at(s, day, "14:05") - at(s, day, "13:59"), at(s, day, "15:00") - at(s, day, "14:05")


def trade(q, day, direction, usd_side):
    """direction +1 = buy the instrument at 14:05 (ask), sell at 15:00 (bid); -1 the reverse. Returns pips/USD per unit."""
    b0, s0 = at(q.close, day, "14:05"), at(q.spread, day, "14:05")
    b1, s1 = at(q.close, day, "15:00"), at(q.spread, day, "15:00")
    if direction > 0:
        return b1 - (b0 + s0)
    return b0 - (b1 + s1)


press = {d for d in F.dt.tz_convert(NY).dt.normalize().dt.tz_localize(None)
         if True}   # every meeting has a press conference since 2019    # 2015-2018: press conferences at the quarterly (SEP) meetings
rows = []
for t in F:
    day = t.tz_convert(NY).normalize().tz_localize(None)
    mu, wu = mw(USD, day); mg, wg = mw(GOLD, day)
    rows.append(dict(day=day, year=day.year, press=day in press, m_usd=mu, w_usd=wu, m_gold=mg, w_gold=wg))
X = pd.DataFrame(rows)
res, ps = [], []
for inst in ("usd", "gold"):
    d = X.dropna(subset=[f"m_{inst}", f"w_{inst}"])
    r = stats.spearmanr(d[f"m_{inst}"], d[f"w_{inst}"])
    yr = {y: stats.spearmanr(gg[f"m_{inst}"], gg[f"w_{inst}"]).statistic for y, gg in d.groupby("year") if len(gg) >= 4}
    p1 = r.pvalue / 2 if r.statistic > 0 else 1 - r.pvalue / 2   # one-sided, continuation
    res.append((inst, r.statistic, p1, yr, len(d), d)); ps.append(p1)
h = multipletests(ps, method="holm")[1]
for (inst, rho, p, yr, n, d), hh in zip(res, h):
    same = sum(v > 0 for v in yr.values())
    ok = hh < .05 and same >= 2
    pr = d[d.press]; np_ = d[~d.press]
    print(f"T-{inst}: first move (13:59-14:05) vs rest (14:05-15:00): rho {rho:+.3f} (n {n}) p {p:.4f} Holm {hh:.4f} | same sign {same}/{len(yr)} {({k: round(float(v), 2) for k, v in yr.items()})} -> {'PASS' if ok else 'FAIL'}")
    print(f"   press-conference meetings rho {stats.spearmanr(pr[f'm_{inst}'], pr[f'w_{inst}']).statistic:+.2f} (n {len(pr)}) | no press conference {stats.spearmanr(np_[f'm_{inst}'], np_[f'w_{inst}']).statistic:+.2f} (n {len(np_)})")
    direction = 1.0   # pre-registered: follow (continuation)
    q = eur if inst == "usd" else gq
    unit = 1e-4 if inst == "usd" else 1.0
    pnl = []
    for x in d.itertuples():
        mv = getattr(x, f"m_{inst}")
        if mv == 0:
            continue
        side = direction * np.sign(mv)                       # +1 = buy USD-strength... translated per instrument below
        if inst == "usd":
            side = -side                                     # USD up = EURUSD down
        pnl.append(dict(year=x.year, pnl=trade(q, x.day, side, None) / unit))
    P = pd.DataFrame(pnl)
    lab = "follow" if direction > 0 else "fade"
    print(f"   reported trade ({lab} the first move at 14:05, exit 15:00, real spread, {'EURUSD pips' if inst == 'usd' else 'gold USD/oz'}): mean {P.pnl.mean():+.2f}, win {(P.pnl > 0).mean():.0%}, by year {P.groupby('year').pnl.mean().round(2).to_dict()}")
# placebo: 14:00 on non-FOMC Wednesdays within +-8 weeks
fdays = set(X.day)
pl = []
for dday in X.day:
    for k in range(-8, 9):
        c = dday + pd.Timedelta(weeks=k)
        if k == 0 or c in fdays or c.year < 2021 or c >= pd.Timestamp("2024-01-01"):
            continue
        mu, wu = mw(USD, c); mg, wg = mw(GOLD, c)
        pl.append(dict(m_usd=mu, w_usd=wu, m_gold=mg, w_gold=wg))
PL = pd.DataFrame(pl).dropna()
print(f"placebo (14:00 on other Wednesdays, n {len(PL)}): USD rho {stats.spearmanr(PL.m_usd, PL.w_usd).statistic:+.3f}, gold rho {stats.spearmanr(PL.m_gold, PL.w_gold).statistic:+.3f}")
X.to_csv(ROOT / ("reports/phase4/FXI_15_V1_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
