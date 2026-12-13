"""FXENG-6 (SILVER outcome; commission 1 bp per round trip, conservative): built from FXENG-5.
FXENG-5 (engineering, descriptive; the frozen FXI-50/66 rule, no selection): GLD premium z > 1.5 -> long gold, z < -1.5 -> short,
09:30 NY d+1 -> 09:30 NY d+6, non-overlapping. Costs: real Dukascopy spread at entry/exit + $0.07/oz commission + overnight financing
per calendar night: long pays (Fed funds + 2.5%)/365, short pays 2.5%/365 and receives nothing (conservative retail CFD swap). 2005-2025."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from engine.gold_corpus import load_metal
from engine.movements import detector as D

d = pd.read_excel(r"data/flows/gld/gld_archive.xlsx", "US GLD Historical Archive")
d["Date"] = pd.to_datetime(d.Date, format="%d-%b-%Y"); c = [k for k in d.columns if k.startswith("Premium")][0]
G = pd.to_numeric(d.set_index("Date")[c].astype(str).str.replace("%", ""), errors="coerce").dropna().loc["2004-11-01":"2025-12-31"]
z = (G - G.rolling(60, min_periods=40).mean().shift(1)) / G.rolling(60, min_periods=40).std().shift(1)
ff = pd.read_csv(ROOT / "data/fred_fx/DFF.csv", parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
ff = pd.to_numeric(ff, errors="coerce").ffill()
b = load_metal("xagusd", "2005-09-01", "2025-12-31"); b = b[~b.index.duplicated()]; assert b.index.max() < pd.Timestamp("2026-01-01", tz="UTC")
v = D.prepare(b); v = v[v.valid].copy(); v['spread'] = v.spread.fillna(v.spread.rolling(1440, min_periods=1).median()); idx = v.index


def at(dd):
    t = pd.Timestamp(year=dd.year, month=dd.month, day=dd.day, hour=9, minute=30, tz="America/New_York").tz_convert("UTC")
    j = idx.searchsorted(t, side="right") - 1
    return v.iloc[j] if j >= 0 and t - idx[j] <= pd.Timedelta(minutes=15) else None


days = list(G.index); rows = []; nxt = None
for k in range(len(days) - 6):
    dd = days[k]
    if dd < pd.Timestamp("2006-01-01") or not np.isfinite(z.iloc[k]) or abs(z.iloc[k]) <= 1.5 or (nxt is not None and dd < nxt):
        continue
    e, x = at(days[k + 1]), at(days[k + 6])
    if e is None or x is None:
        continue
    s = np.sign(z.iloc[k]); nights = (days[k + 6] - days[k + 1]).days
    if s > 0:
        ent, ex = e.close + e.spread, x.close; gross = (ex - ent) / ent
        fin = (ff.asof(days[k + 1]) / 100 + 0.025) / 365 * nights
    else:
        ent, ex = e.close, x.close + x.spread; gross = (ent - ex) / ent
        fin = 0.025 / 365 * nights
    net = gross - 1.0e-4 - fin
    rows.append(dict(d=dd, year=dd.year, side=s, net=net * 1e4, fin=fin * 1e4))
    nxt = days[k + 6]
X = pd.DataFrame(rows); X["usd"] = X.net / 1e4 * 10000
X.to_csv(ROOT / f"reports/phase4/{Path(__file__).stem}_trades.csv", index=False)  # trades_csv
per = pd.cut(X.year, [2005, 2014, 2020, 2023, 2025], labels=["2006-14", "2015-20", "2021-23", "2024-25"])
print(f"trades {len(X)} ({len(X)/20:.0f}/yr), long {int((X.side>0).sum())} short {int((X.side<0).sum())}; financing avg {X.fin.mean():.1f} bp/trade")
print("net bp per trade by period:", X.groupby(per, observed=True).net.agg(["count", "mean"]).round(1).to_dict("index"))
print("long vs short net:", X.groupby("side").net.mean().round(1).to_dict())
y = X.groupby("year").usd.sum()
print("$ per year on a $10,000 position:", y.round(0).to_dict())
eq = X.usd.cumsum()
print(f"total ${y.sum():+,.0f} over 20 years; positive years {(y>0).sum()}/20; max drawdown ${(eq-eq.cummax()).min():+,.0f}; win {(X.net>0).mean():.0%}")
# ---- drift baseline: the same long / short trade on EVERY eligible day (no signal), same costs
B = []
for k in range(len(days) - 6):
    dd = days[k]
    if dd < pd.Timestamp("2006-01-01"):
        continue
    e, x = at(days[k + 1]), at(days[k + 6])
    if e is None or x is None:
        continue
    nights = (days[k + 6] - days[k + 1]).days
    ent_l, ex_l = e.close + e.spread, x.close; ent_s, ex_s = e.close, x.close + x.spread
    B.append(dict(year=dd.year, L=((ex_l - ent_l) / ent_l - 1.0e-4 - (ff.asof(days[k + 1]) / 100 + 0.025) / 365 * nights) * 1e4,
                  S=((ent_s - ex_s) / ent_s - 1.0e-4 - 0.025 / 365 * nights) * 1e4))
B = pd.DataFrame(B)
print(f"baseline every-day 5-day trade (no signal): long {B.L.mean():+.1f} bp, short {B.S.mean():+.1f} bp")
print(f"signal minus baseline: long {X[X.side>0].net.mean() - B.L.mean():+.1f} bp, short {X[X.side<0].net.mean() - B.S.mean():+.1f} bp")
