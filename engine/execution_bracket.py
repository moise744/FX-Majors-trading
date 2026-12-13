"""Breakout-bracket simulator on 1-minute bid OHLC + spread (FXENG-1, reports/PREREG_FXENG_1_SPEECH_BRACKET.md).

At the decision (reference mid m0): buy-stop at m0 + d (fills when ask high >= level), sell-stop at m0 - d (fills when bid
low <= level). First fill is the trade, the other order is cancelled; both touched in the same minute before entry = no
trade. After entry: stop-loss d from the entry; a stop touched in the entry minute or any later minute is taken (worst
case); otherwise exit at the last minute's close (bid for a long, ask for a short). Slippage `slip` on each stop-order
fill. Returns (side, entry, exit, pnl, reason) with pnl in price units; side 0 = no trade.
"""
from __future__ import annotations

import numpy as np


def simulate(bh, bl, bc, sp, m0, d, slip):
    ah = bh + sp
    side, entry, stop = 0, np.nan, np.nan
    n = len(bc)
    for i in range(n):
        if not np.isfinite(bh[i]):
            continue
        if side == 0:
            L, S = ah[i] >= m0 + d, bl[i] <= m0 - d
            if L and S:
                return 0, np.nan, np.nan, 0.0, "both-same-minute"
            if L:
                side, entry = 1, m0 + d + slip
                stop = entry - d
            elif S:
                side, entry = -1, m0 - d - slip
                stop = entry + d
            else:
                continue
        if side == 1 and bl[i] <= stop:
            ex = stop - slip
            return 1, entry, ex, ex - entry, "stop"
        if side == -1 and ah[i] >= stop:
            ex = stop + slip
            return -1, entry, ex, entry - ex, "stop"
    if side == 0:
        return 0, np.nan, np.nan, 0.0, "no-trigger"
    last = np.flatnonzero(np.isfinite(bc))
    k = last[-1]
    ex = bc[k] if side == 1 else bc[k] + sp[k]
    return side, entry, ex, side * (ex - entry), "time"
