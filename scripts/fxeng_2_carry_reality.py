"""FXENG-2 per reports/PREREG_FXENG_2_CARRY_REALITY.md (engineering, descriptive). 2015-2025 (2026 not used)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.movements import detector as D

CCY = ["USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD"]
PAIR = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1)}
R = pd.read_csv(ROOT / "data/macro_fundamental/policy_rates_v6.csv", parse_dates=["date"]).set_index("date")

# month-end log USD value of each currency (Dukascopy) + month-end half-spread in log terms
V, SPR = {"USD": None}, {}
for c, (pair, s) in PAIR.items():
    b = load_range(pair, "2015-01-01", "2025-12-31"); b = b[~b.index.duplicated()]
    assert b.index.max() < pd.Timestamp("2026-01-01", tz="UTC")
    v = D.prepare(b); v = v[v.valid]
    last = v.groupby("fxday").tail(1).set_index("fxday")
    me = last.groupby(last.index.to_period("M")).tail(1)
    V[c] = s * np.log(me.mid)
    SPR[c] = (me.spread / me.mid) / 2
    V[c].index = me.index.to_period("M"); SPR[c].index = V[c].index
Vd = pd.DataFrame({c: V[c] for c in PAIR}); Vd["USD"] = 0.0
Sd = pd.DataFrame(SPR); Sd["USD"] = 0.0

# second source: ECB reference rates (units per EUR) -> log USD value of each currency at month-end
E = pd.read_csv(ROOT / "data/macro_fundamental/ecb_fx_daily.csv", parse_dates=["Unnamed: 0"]).set_index("Unnamed: 0").sort_index()
E = E.loc["2014-12-01":"2025-12-31"]
Em = E.groupby(E.index.to_period("M")).tail(1); Em.index = Em.index.to_period("M")
Ve = pd.DataFrame({"EUR": np.log(Em.USD)})
for c in ["GBP", "JPY", "CHF", "CAD", "AUD", "NZD"]:
    Ve[c] = np.log(Em.USD / Em[c])
Ve["USD"] = 0.0

months = Vd.index[(Vd.index >= pd.Period("2015-02", "M")) & (Vd.index <= pd.Period("2025-12", "M"))]


def run(Vsrc, markup_pct):
    rows, wprev = [], pd.Series(0.0, index=CCY)
    for m in months:
        prev = m - 1
        d = prev.to_timestamp(how="end").normalize()
        rates = R.loc[:d, CCY].iloc[-1]
        rk = rates.rank(method="first")
        w = pd.Series(0.0, index=CCY)
        w[rk.nlargest(3).index] = 0.5 / 3; w[rk.nsmallest(3).index] = -0.5 / 3
        if prev not in Vsrc.index or m not in Vsrc.index:
            continue
        spot = (Vsrc.loc[m, CCY] - Vsrc.loc[prev, CCY])
        carry = (rates - rates["USD"]) / 100 / 12
        gross = float((w * (spot + carry)).sum())
        turn = (w - wprev).abs()
        cost_spread = float((turn * Sd.loc[prev, CCY].fillna(0)).sum()) * 2
        cost_markup = markup_pct / 100 / 12 * float(w.abs().sum())
        rows.append(dict(m=m, gross=gross, net=gross - cost_spread - cost_markup, carry_part=float((w * carry).sum()), spot_part=float((w * spot).sum()),
                         longs=",".join(w[w > 0].index), shorts=",".join(w[w < 0].index)))
        wprev = w
    return pd.DataFrame(rows).set_index("m")


out = {}
for mk in (0, 0.5, 1.0, 2.0):
    X = run(Vd, mk)
    yr = X.net.groupby(X.index.year).sum()
    eq = (1 + X.net).cumprod()
    out[mk] = X
    print(f"markup {mk:3.1f}%/yr: annual mean {X.net.mean()*12*100:+.2f}% | Sharpe {X.net.mean()/X.net.std()*np.sqrt(12):+.2f} | positive months {(X.net>0).mean():.0%} | "
          f"worst month {X.net.min()*100:+.2f}% ({X.net.idxmin()}) | max drawdown {((eq/eq.cummax())-1).min()*100:+.1f}% | years + {int((yr>0).sum())}/{len(yr)}")
X = out[1.0]
print("\nAt 1.0%/yr markup, by year (net %):", (X.net.groupby(X.index.year).sum() * 100).round(2).to_dict())
print(f"income part {X.carry_part.mean()*12*100:+.2f}%/yr | spot part {X.spot_part.mean()*12*100:+.2f}%/yr (gross, before costs)")
print("crash months (net < -2%):", [(str(i), round(v * 100, 2)) for i, v in X.net[X.net < -0.02].items()])
print("typical portfolio (most common):", X.longs.mode().iloc[0], "long |", X.shorts.mode().iloc[0], "short")
Xe = run(Ve, 1.0)
j = X.join(Xe, rsuffix="_ecb", how="inner")
print(f"\nsecond source (ECB reference rates, 1% markup): annual mean {Xe.net.mean()*12*100:+.2f}%; monthly correlation with Dukascopy {j.net.corr(j.net_ecb):.3f} (n {len(j)})")
for lev in (1, 2, 5):
    eq = 500 * (1 + lev * X.net).cumprod()
    print(f"$500 at {lev}:1 -> end ${eq.iloc[-1]:,.0f}; lowest ${eq.min():,.0f}; worst drop {((eq/eq.cummax())-1).min()*100:.0f}%")
X.to_csv(ROOT / "reports/phase4/FXENG_2_carry_monthly.csv")
