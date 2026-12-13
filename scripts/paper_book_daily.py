"""Daily checklist for the paper-only "independent evidence" book (FXR-24, owner 2026-12-11). Places no trades.

    python scripts/paper_book_daily.py        (or double-click RUN_PAPER_BOOK.bat)

It tells you which of the three frozen signals fires next, with Kigali times, and records every plan in
reports/paper_book_plans.csv (append-only). You record your paper result next to it afterwards.
  1. Japan-holiday morning (FXI-60): short USD/JPY 07:00 -> 09:55 Tokyo on Japanese weekday holidays.
  2. Silver after a GLD premium (FXI-67): runs scripts/gld_premium_signal.py (SPDR archive, generic client name).
  3. MNQ US-open move (ODM1-T): runs the MNQ project's forward_daily_all.py (needs your 1-minute exports in its inbox).
Same $ risk on each signal (default $15)."""
import argparse, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import pandas as pd
from engine.gotobi import gotobi_days

MNQ = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading")
PLANS = ROOT / "reports/paper_book_plans.csv"
ap = argparse.ArgumentParser(); ap.add_argument("--risk-usd", type=float, default=15.0); a = ap.parse_args()
now = pd.Timestamp.now(tz="Africa/Kigali"); plans = []


def kgl(ts):
    return ts.tz_convert("Africa/Kigali").strftime("%a %d %b %H:%M Kigali")


print(f"=== Paper book checklist, {now:%a %d %b %Y %H:%M} Kigali; risk ${a.risk_usd:.0f} per signal ===\n")

# 1 Japan holidays
print("1. USD/JPY on Japanese-holiday mornings (1 January skipped: the global FX market is closed)")
_, jp = gotobi_days(now.strftime("%Y-%m-%d"), (now + pd.Timedelta(days=60)).strftime("%Y-%m-%d"))
up = sorted(d for d in jp if pd.Timestamp(d).dayofweek < 5 and (d.month, d.day) != (1, 1) and pd.Timestamp(d) >= now.tz_localize(None).normalize())
nxt = [d for d in up if pd.Timestamp(d) <= now.tz_localize(None).normalize() + pd.Timedelta(days=60)]
if nxt:
    for d in nxt[:3]:
        e = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=7, tz="Asia/Tokyo"); x = e.replace(hour=9, minute=55)
        print(f"   {d}: SELL USD/JPY at {kgl(e)}, close at {kgl(x)}. No stop in the research rule; for paper, a")
        print(f"   stop at 0.4% from entry keeps the loss near ${a.risk_usd:.0f} (size = ${a.risk_usd:.0f} / 0.4% of price).")
        plans.append(dict(signal="JAPAN_HOLIDAY", date=str(d), action="SELL USDJPY", entry=kgl(e), exit=kgl(x)))
else:
    print("   no Japanese weekday holiday in the next 60 days")

# 2 Silver
print("\n2. Silver after a gold-ETF (GLD) premium")
r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/gld_premium_signal.py")], capture_output=True, text=True, cwd=ROOT)
print("   " + (r.stdout.strip() or r.stderr.strip()[-400:]).replace("\n", "\n   "))
for ln in r.stdout.splitlines():
    if "-> BUY" in ln or "-> SELL" in ln:
        plans.append(dict(signal="SILVER_GLD", date=ln.split("day ")[1][:10], action=ln.split("-> ")[1].strip() + " silver",
                          entry="09:30 New York next business day (16:30 Kigali)", exit="5 trading days later, 09:30 New York"))
print(f"   Risk: silver moves about 4.4% in 5 days (1 sd); for paper, size so a 4.4% move = ${a.risk_usd:.0f}.")

# 3 MNQ open
print("\n3. MNQ US-open move (09:35 New York = 16:35 Kigali)")
r = subprocess.run([sys.executable, "scripts/forward_daily_all.py", "--risk-usd", str(a.risk_usd)], capture_output=True, text=True, cwd=MNQ)
out = r.stdout.strip() or r.stderr.strip()[-600:]
seg = out.split("=== 2.")[1].split("=== 3.")[0] if "=== 2." in out else out
print("   === 2." + seg.rstrip().replace("\n", "\n   ") if "=== 2." in out else "   " + seg.replace("\n", "\n   "))
plans.append(dict(signal="MNQ_OPEN", date=str(pd.bdate_range(now.tz_localize(None).normalize(), periods=1)[0].date()),
                  action="check at 09:35 NY per the plan above", entry="09:35 New York", exit="trail / 15:59 New York"))

P = pd.DataFrame(plans); P.insert(0, "written_kigali", now.strftime("%Y-%m-%d %H:%M")); P["paper_result_usd"] = ""
P.to_csv(PLANS, mode="a", header=not PLANS.exists(), index=False)
print(f"\nPlans recorded in {PLANS.relative_to(ROOT)}. Fill in paper_result_usd after each trade.")
