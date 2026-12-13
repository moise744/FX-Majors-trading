"""Analyse the owner's trade journal (data/journal/trades.csv) against the evidence (Playbook section 5).
Tags each trade by risk window (red/orange/clear, engine/info/event_windows.py) and news day vs quiet day, then reports
results in money and R (pnl / risk) by tag, setup, hour and weekday. Rows whose notes contain 'EXAMPLE' are ignored.
Writes reports/daily/JOURNAL_REPORT_<date>.md."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd

from engine.info.event_windows import build_events, tag

KGL, NY = "Africa/Kigali", "America/New_York"
J = pd.read_csv(ROOT / "data/journal/trades.csv")
J = J[~J.notes.astype(str).str.contains("EXAMPLE", na=False)].copy()
if J.empty:
    sys.exit("No trades logged yet (the example row is ignored). Add your trades to data/journal/trades.csv and run again.")
J["open_utc"] = pd.to_datetime(J.open_time_kigali).dt.tz_localize(KGL).dt.tz_convert("UTC")
J["R"] = J.pnl_usd / J.risk_usd
manifest = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
E = build_events(manifest)
tags = tag(J.open_utc, E)
J["window"] = [x[0] for x in tags]; J["event"] = [x[1] for x in tags]
nyday = J.open_utc.dt.tz_convert(NY).dt.date
evday = set(E[(E.t.dt.tz_convert(NY).dt.hour >= 8) & (E.t.dt.tz_convert(NY).dt.hour < 16)].t.dt.tz_convert(NY).dt.date)
J["day_type"] = ["news" if d in evday else "quiet" for d in nyday]
J["hour_kigali"] = pd.to_datetime(J.open_time_kigali).dt.hour
J["weekday"] = pd.to_datetime(J.open_time_kigali).dt.day_name()


def summary(g):
    return pd.Series({"trades": len(g), "total_usd": g.pnl_usd.sum(), "avg_R": g.R.mean(), "win_rate": (g.pnl_usd > 0).mean(), "worst_R": g.R.min()})


lines = [f"# Journal report ({pd.Timestamp.now(tz=KGL):%Y-%m-%d})", "",
         f"Trades analysed: {len(J)}; total {J.pnl_usd.sum():+.2f} USD; average {J.R.mean():+.2f} R; win rate {(J.pnl_usd > 0).mean():.0%}.",
         "Small samples mislead: wait for 30-50 trades before drawing conclusions.", ""]
for by, title in (("window", "By risk window when opened (red/orange = the Playbook says avoid tight stops)"), ("day_type", "News day vs quiet day"),
                  ("setup", "By setup"), ("hour_kigali", "By opening hour (Kigali)"), ("weekday", "By weekday")):
    T = J.groupby(by).apply(summary, include_groups=False)
    lines += [f"## {title}", "", T.round(2).to_markdown(), ""]
viol = J[J.window == "red"]
lines += ["## Trades opened in RED windows (Playbook rule 1)", ""]
lines += [f"- {r.open_time_kigali} {r.instrument} {r.direction}: {r.pnl_usd:+.2f} USD ({r.R:+.2f} R), near: {r.event}" for r in viol.itertuples()] or ["- none"]
out = ROOT / "reports/daily"; out.mkdir(parents=True, exist_ok=True)
p = out / f"JOURNAL_REPORT_{pd.Timestamp.now(tz=KGL):%Y-%m-%d}.md"
p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines)); print(f"\n-> {p.relative_to(ROOT)}")
