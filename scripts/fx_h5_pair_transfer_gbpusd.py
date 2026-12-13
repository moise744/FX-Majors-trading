"""FX_H5 pair-transfer check on GBP/USD, per RESEARCH_RULES.md Sec 93 ("when a
mechanism theoretically relates to several currency pairs, test whether
it transfers... do not assume transferability"). FX_H5's own finding
(decisive short-horizon volatility PERSISTENCE, not reversion, on
EUR/USD) is a general market-microstructure claim (volatility
clustering), not an EUR/USD-specific one -- if genuine, it should
plausibly transfer to another major pair. Reuses the identical frozen
construction verbatim.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.corpus import load_range
from fx_h5_compression_expansion import build_signal, run_block


def main(symbol: str, start: str, end: str, dev_end: str):
    print(f"Loading {symbol} {start}..{end}...")
    m1 = load_range(symbol, start, end)
    bars = build_signal(m1)

    run_block(bars, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end}) -- {symbol}")
    val_start = str(__import__("pandas").Timestamp(dev_end) + __import__("pandas").Timedelta(days=1))[:10]
    run_block(bars, val_start, end, f"VALIDATION block ({val_start}..{end}) -- {symbol}")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="GBPUSD")
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.symbol, args.start, args.end, args.dev_end)
