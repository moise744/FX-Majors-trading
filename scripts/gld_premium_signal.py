"""Daily GLD-premium signal for the forward records F9 (gold) and F11 (silver). Downloads the SPDR archive (local use only,
redistribution prohibited), stores it in the raw store (SRC-73), computes the latest z with engine.gld_premium, prints the
instruction, and appends one row per new archive date to reports/forward_gld_premium_signals.csv (append-only). Places no trades.
--parity: checks the shared z function against the research construction on 2021-2025."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, requests
from engine.gld_premium import URL, premium_series, zscore
from engine.info.rawstore import store

UA = {"User-Agent": "fx-research-collector/1.0"}
LEDGER = ROOT / "reports/forward_gld_premium_signals.csv"

if "--parity" in sys.argv:
    from engine.info.rawstore import last_entry, read
    prem = premium_series(read(last_entry("SRC-73", "gld_historical_archive.xlsx")["path"]))
    z_live = zscore(prem)
    G = pd.read_csv(ROOT / "data/flows/gld_premium_2014_09_2025.csv", parse_dates=["Date"]).set_index("Date").prem   # the research extract
    z_res = (G - G.rolling(60, min_periods=40).mean().shift(1)) / G.rolling(60, min_periods=40).std().shift(1)
    j = pd.concat([z_live, z_res], axis=1, keys=["live", "res"]).loc["2016-01-01":"2025-12-31"].dropna()
    print(f"parity 2016-2025: {len(j)} days, max |diff| {(j.live - j.res).abs().max():.2e}, signal agreement {(np.sign(j.live.where(j.live.abs() > 1.5, 0)) == np.sign(j.res.where(j.res.abs() > 1.5, 0))).mean():.4f}")
    sys.exit(0)

r = requests.get(URL, headers=UA, timeout=120)
store("SRC-73", "gld_historical_archive.xlsx", r.content if r.ok else None, URL, r.status_code, error=None if r.ok else r.text[:200])
r.raise_for_status()
prem = premium_series(r.content); z = zscore(prem)
d, p, zz = prem.index[-1], prem.iloc[-1], z.iloc[-1]
sig = "BUY" if zz > 1.5 else ("SELL" if zz < -1.5 else "NO TRADE")
print(f"Latest GLD archive day {d.date()}: premium {p:+.4f}%, z {zz:+.2f} -> {sig}")
if sig != "NO TRADE":
    print(f"  Instruction (forward record only, no real money): {sig} silver (F11) and gold (F9) at 09:30 New York on the next business day after {d.date()}, hold 5 trading days, exit at 09:30 New York.")
row = pd.DataFrame([dict(archive_date=d.date(), premium=p, z=round(zz, 4), signal=sig, recorded_utc=pd.Timestamp.utcnow().isoformat())])
if LEDGER.exists():
    old = pd.read_csv(LEDGER)
    if str(d.date()) in set(old.archive_date.astype(str)):
        print("  (already recorded)"); sys.exit(0)
    row.to_csv(LEDGER, mode="a", header=False, index=False)
else:
    row.to_csv(LEDGER, index=False)
print(f"  recorded in {LEDGER.relative_to(ROOT)}")
