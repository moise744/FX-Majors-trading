"""Daily stop / trail / pyramid simulator (FXI-34, reports/PREREG_FXI_34_TREND_STOP_PYRAMID.md).

Inputs per day i (aligned arrays): mid open/high/low/close o,h,l,c; hs = half spread at the close as a log fraction;
N = ATR in price known at close i; d = direction to use if an entry happens at close i (+1/-1/0); cl, cs = financing
(log fraction) charged at day i for each unit held from an earlier close, long / short; comm = round-trip commission
per unit (log fraction). Rules: entry at a close when flat (1 unit); stop k_stop*N from the first entry (N fixed per
trade); next days: stop checked on the day's range first (fill at the stop, or at the open if gapped beyond); at the close
the stop trails to max(stop, best close - k_trail*N) and a unit is added when the close is >= last entry + k_add*N (max
units), after which stop = max(stop, close - k_stop*N). All units exit together. After an exit the same close may
re-enter. An open trade is closed at the last close. Returns per trade: entry index, exit index, units, R (net P&L of all
units / (k_stop*N/entry price)), gross R, side."""
from __future__ import annotations

import numpy as np
from numba import njit


@njit(cache=True)
def simulate(o, h, l, c, hs, N, d, cl, cs, comm, k_stop=2.0, k_trail=3.0, k_add=1.0, max_units=4, add=True):
    n = len(c)
    out = np.full((n, 6), np.nan)
    k = 0
    side = 0
    units = 0
    ents = np.zeros(max_units)
    hss = np.zeros(max_units)
    fin = 0.0
    stop = 0.0
    best = 0.0
    nn = 0.0
    last = 0.0
    i0 = 0
    for i in range(n):
        if side != 0:
            fin += units * (cl[i] if side == 1 else cs[i])
            px = np.nan
            if side == 1 and l[i] <= stop:
                px = min(stop, o[i])
            elif side == -1 and h[i] >= stop:
                px = max(stop, o[i])
            if px == px:
                net = fin
                gross = 0.0
                for u in range(units):
                    g = side * (np.log(px) - np.log(ents[u]))
                    gross += g
                    net += g - hss[u] - hs[i] - comm
                R = (nn * k_stop) / ents[0]
                out[k, 0] = i0; out[k, 1] = i; out[k, 2] = units; out[k, 3] = net / R; out[k, 4] = gross / R; out[k, 5] = side
                k += 1
                side = 0
            else:
                if side == 1:
                    best = max(best, c[i])
                    stop = max(stop, best - k_trail * nn)
                    if add and units < max_units and c[i] >= last + k_add * nn:
                        ents[units] = c[i]; hss[units] = hs[i]; units += 1; last = c[i]
                        stop = max(stop, c[i] - k_stop * nn)
                else:
                    best = min(best, c[i])
                    stop = min(stop, best + k_trail * nn)
                    if add and units < max_units and c[i] <= last - k_add * nn:
                        ents[units] = c[i]; hss[units] = hs[i]; units += 1; last = c[i]
                        stop = min(stop, c[i] + k_stop * nn)
        if side == 0 and i < n - 1 and d[i] != 0 and N[i] == N[i] and N[i] > 0:
            side = int(d[i]); units = 1; ents[0] = c[i]; hss[0] = hs[i]; fin = 0.0
            nn = N[i]; last = c[i]; best = c[i]; i0 = i
            stop = c[i] - side * k_stop * nn
    if side != 0:
        i = n - 1
        net = fin
        gross = 0.0
        for u in range(units):
            g = side * (np.log(c[i]) - np.log(ents[u]))
            gross += g
            net += g - hss[u] - hs[i] - comm
        R = (nn * k_stop) / ents[0]
        out[k, 0] = i0; out[k, 1] = i; out[k, 2] = units; out[k, 3] = net / R; out[k, 4] = gross / R; out[k, 5] = side
        k += 1
    return out[:k]
