"""FXI-34 per reports/PREREG_FXI_34_TREND_STOP_PYRAMID.md. FX_YEARS=2015-2020 (discovery) or 2021-2023 (V1, only if
discovery passes); FX_PRICE_SOURCE=fxcm for the FX pairs."""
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
from engine.trend_pyramid import simulate

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
V1 = Y0 != "2015"
LOAD0 = "2015-01-01" if not V1 else f"{int(Y0) - 1}-07-01"   # warm-up only
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
# (base, quote, commission bp per round trip)
INST = {"EURUSD": ("EUR", "USD", 0.61), "USDJPY": ("USD", "JPY", 0.70), "GBPUSD": ("GBP", "USD", 0.52), "AUDUSD": ("AUD", "USD", 0.93),
        "USDCAD": ("USD", "CAD", 0.70), "USDCHF": ("USD", "CHF", 0.70), "NZDUSD": ("NZD", "USD", 1.08), "XAUUSD": ("XAU", "USD", None)}
MARKUP = 0.01
RATES = pd.read_csv(ROOT / "data/macro_fundamental/policy_rates_v6.csv", parse_dates=["date"]).set_index("date").ffill()
RATES["XAU"] = 0.0
SEEDS = 1000
rng = np.random.default_rng(20261134)


def daily(inst):
    if inst == "XAUUSD":
        if SRC == "fxcm":
            return None
        b = load_gold(LOAD0, f"{Y1}-12-31")
    else:
        b = load_range(inst, LOAD0, f"{Y1}-12-31")
    b = b[~b.index.duplicated()]; assert b.index.max() < END
    v = D.prepare(b); v = v[v.valid].copy()
    v["mh"] = v.high + v.spread / 2; v["ml"] = v.low + v.spread / 2
    g = v.groupby("fxday")
    x = pd.DataFrame({"o": g.mid.first(), "h": g.mh.max(), "l": g.ml.min(), "c": g.mid.last(), "sp": g.spread.last()})
    x.index = pd.to_datetime(x.index)
    x["h"] = x[["h", "o", "c"]].max(axis=1); x["l"] = x[["l", "o", "c"]].min(axis=1)
    pc = x.c.shift(1)
    tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x["N"] = tr.rolling(20, min_periods=20).mean()
    x["s"] = np.sign(x.c - x.c.shift(20)).fillna(0)
    x["hs"] = (x.sp.ffill() / 2 / x.c)   # 6 FX days 2015-2020 have no ask at all: previous day spread (disclosed, 6.88)
    return x


res, coin_means, trades_all = {}, {}, []
for inst, (bse, quo, cbp) in INST.items():
    x = daily(inst)
    if x is None:
        continue
    r = RATES.reindex(x.index, method="ffill")
    gap = x.index.to_series().diff().dt.days.fillna(1).values
    diff = (r[bse] - r[quo]).values / 100 / 365 * gap
    cl, cs = diff - MARKUP / 365 * gap, -diff - MARKUP / 365 * gap
    comm = (cbp / 1e4) if cbp is not None else float(0.07 / x.c.median())
    win = np.asarray(x.index >= f"{Y0}-01-01")
    xs = x[win]; cl, cs = cl[win], cs[win]
    a = [xs[k].values.astype(float) for k in ("o", "h", "l", "c", "hs", "N")]
    s = xs.s.values.astype(float)
    def go(dv, add=True):
        return simulate(*a, dv, cl, cs, comm, 2.0, 3.0, 1.0, 4, add)
    TA, TB, TD = go(s), go(s, add=False), go(-s)
    cm = []
    for _ in range(SEEDS):
        rd = rng.choice([-1.0, 1.0], len(s)) * (s != 0)
        cm.append(go(rd))
    coin_means[inst] = cm
    yrs = xs.index.year.values
    T = pd.DataFrame(TA, columns=["i0", "i1", "units", "R", "gross", "side"]); T["inst"] = inst; T["year"] = yrs[T.i1.astype(int)]
    T["entry"] = xs.index[T.i0.astype(int)]; T["exit"] = xs.index[T.i1.astype(int)]
    trades_all.append(T)
    res[inst] = dict(n=len(TA), A=TA[:, 3].mean(), Agross=TA[:, 4].mean(), B=TB[:, 3].mean(), D=TD[:, 3].mean(),
                     coin95=np.percentile([t[:, 3].mean() for t in cm], 95))

T = pd.concat(trades_all, ignore_index=True)
# pooled coin-flip distribution: per seed, the pooled mean over all instruments' trades
names = list(coin_means)
pooled_coin = np.array([np.concatenate([coin_means[n][k][:, 3] for n in names]).mean() for k in range(SEEDS)])
mA = T.R.mean()
p1 = stats.ttest_1samp(T.R, 0, alternative="greater").pvalue
p2 = float((np.sum(pooled_coin >= mA) + 1) / (SEEDS + 1))
h = multipletests([p1, p2], method="holm")[1]
yr = T.groupby("year").R.sum()
gate = yr.loc[[int(Y1) - 1, int(Y1)]].sum() >= 0 if not V1 else True
need = 2 if V1 else 4
ok = h[0] < .05 and h[1] < .05 and (yr > 0).sum() >= need and gate
print(f"source {SRC}, years {Y0}-{Y1}; {len(T)} trades ({len(T)/(int(Y1)-int(Y0)+1):.0f}/yr across {len(names)} instruments)")
print(f"A trend+adds: mean net {mA:+.3f} R (gross {T.gross.mean():+.3f}), p {p1:.4f} Holm {h[0]:.4f} | coin-flip pooled mean {pooled_coin.mean():+.3f}, 95th {np.percentile(pooled_coin,95):+.3f}, p {p2:.4f} Holm {h[1]:.4f}")
print(f"net R by exit year {yr.round(1).to_dict()} -> positive {(yr>0).sum()}/{len(yr)}; decay gate {gate} -> {'PASS' if ok else 'FAIL'}")
srt = np.sort(T.R.values)[::-1]; top = srt[:max(1, len(srt)//10)].sum()
streak = max((len(list(g)) for v, g in __import__("itertools").groupby(T.sort_values("exit").R < 0) if v), default=0)
print(f"how it feels: win {(T.R>0).mean():.0%}, avg win {T.R[T.R>0].mean():+.2f} R, avg loss {T.R[T.R<0].mean():+.2f} R, best {T.R.max():+.1f} R, "
      f"worst {T.R.min():+.1f} R, top 10% of trades = {top / T.R.sum() if T.R.sum() > 0 else float('nan'):.0%} of total, longest losing run {streak}, units used {T.units.value_counts().sort_index().to_dict()}")
for n, v in res.items():
    print(f"  {n}: n {v['n']}, A {v['A']:+.3f} R (gross {v['Agross']:+.3f}) | B no-adds {v['B']:+.3f} | D opposite {v['D']:+.3f} | coin 95th {v['coin95']:+.3f}")
print(f"pooled B (no adds) {np.mean([res[n]['B'] for n in res]):+.3f}, D (opposite) {np.mean([res[n]['D'] for n in res]):+.3f} (instrument averages)")
T.to_csv(ROOT / f"reports/phase4/FXI_34_trades_{SRC}_{Y0}_{Y1}.csv", index=False)
