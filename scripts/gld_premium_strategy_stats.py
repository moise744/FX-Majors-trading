"""Owner request 2026-11-22: weekly / monthly / yearly statistics of the GLD-premium strategy (descriptive; frozen rule, all costs).
P&L attributed to the exit (about signal day + 7 calendar days; disclosed)."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
out = []
for name, f, oz, px in (("SILVER", "fxeng_6_gld_premium_silver_engineering_trades.csv", 50, 38.0), ("GOLD", "fxeng_5_gld_premium_engineering_trades.csv", 10, 4000.0)):
    X = pd.read_csv(ROOT / "reports/phase4" / f, parse_dates=["d"])
    X["exit"] = X.d + pd.Timedelta(days=7)
    small = oz * px
    X["usd_small"] = X.net / 1e4 * small
    yr = X.groupby(X.exit.dt.year).agg(trades=("net", "size"), usd_10k=("usd", "sum"), win=("net", lambda s: (s > 0).mean()), best=("usd", "max"), worst=("usd", "min"))
    eq = X.set_index("exit").usd.cumsum()
    dd = eq - eq.cummax(); mdd = dd.min(); trough = dd.idxmin(); peak = eq.loc[:trough].idxmax()
    rec = eq.loc[trough:][eq.loc[trough:] >= eq.loc[peak]]
    rec_t = (rec.index[0] - peak).days if len(rec) else None
    m = X.groupby(X.exit.dt.to_period("M")).usd.sum()
    w = X.groupby(X.exit.dt.to_period("W")).usd.sum()
    ms = (m < 0).astype(int); streak = max((len(g) for k, g in ms.groupby((ms != ms.shift()).cumsum()) if g.iloc[0] == 1), default=0)
    out.append(f"## {name} (trades {len(X)}, 2006-2025; $10k position, with the small-account size {oz} oz ≈ ${small:,.0f} in brackets)\n")
    out.append("| Year | Trades | Profit on $10k | Win rate | Best trade | Worst trade |\n|---|---|---|---|---|---|")
    for y, r in yr.iterrows():
        out.append(f"| {y} | {int(r.trades)} | ${r.usd_10k:+,.0f} | {r.win:.0%} | ${r.best:+,.0f} | ${r.worst:+,.0f} |")
    k = small / 10000
    out.append(f"\n- **Total:** ${X.usd.sum():+,.0f} on $10k (≈ ${X.usd.sum()*k:+,.0f} at {oz} oz); positive years {(yr.usd_10k>0).sum()}/{len(yr)}; average year ${yr.usd_10k.mean():+,.0f} (≈ ${yr.usd_10k.mean()*k:+,.0f}).")
    out.append(f"- **Months with a trade:** {len(m)}; positive {(m>0).mean():.0%}; best ${m.max():+,.0f}, worst ${m.min():+,.0f}, average ${m.mean():+,.0f}; longest run of losing months {streak}.")
    out.append(f"- **Weeks with a trade:** {len(w)}; positive {(w>0).mean():.0%}; best ${w.max():+,.0f}, worst ${w.min():+,.0f}.")
    out.append(f"- **Single trade (5-day hold, no stop):** win rate {(X.net>0).mean():.0%}; average ${X.usd.mean():+,.0f}; worst ${X.usd.min():+,.0f} ({X.net.min()/100:+.1f}%).")
    out.append(f"- **Worst drawdown:** ${mdd:+,.0f} on $10k (≈ ${mdd*k:+,.0f} at {oz} oz), from {peak:%b %Y} to {trough:%b %Y}; recovered after {rec_t} days\n" if rec_t else f"- **Worst drawdown:** ${mdd:+,.0f} (≈ ${mdd*k:+,.0f}), from {peak:%b %Y} to {trough:%b %Y}; not yet recovered\n")
txt = "# GLD-premium strategy: weekly / monthly / yearly statistics (descriptive, 2026-11-22)\n\nThe frozen rule (FXI-50/66/67): GLD 4:15 pm premium z > 1.5 → buy, z < −1.5 → sell, 09:30 NY next day, hold 5 trading days, no stop. Real Dukascopy spread + commission + overnight financing. P&L is dated at the exit (≈ signal + 7 days). Backtest, not live.\n\n" + "\n".join(out)
(ROOT / "reports/GLD_PREMIUM_STRATEGY_STATS_2026-11-22.md").write_text(txt, encoding="utf-8")
print(txt)
