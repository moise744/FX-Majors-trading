"""Meaningful movements and quiet controls, as frozen in reports/PREREG_MOVEMENT_DETECTOR_v2_S2S3.md.

meaningful(): keep DC segments with |move| >= k * theta.
draw_controls(): for each movement, 3 quiet windows of the same length (range < theta), same weekday, start minute-of-day
within +-30 (S2), start within +-8 weeks, volatility percentile within +-10 points, no overlap with any meaningful
movement of the same scale (plus a buffer of one window length on each side). Seed 20261115. Shortfalls are recorded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit

SEED = 20261115
K = {"S2": 3.0, "S3": 2.0}
K_FALLBACK = {"S2": 2.5, "S3": 1.5}


def meaningful(M: pd.DataFrame, k: dict | None = None) -> pd.DataFrame:
    k = k or K
    keep = M.move_log.abs() >= M.scale.map(k) * M.theta_log
    return M[keep].copy()


@njit(cache=True)
def _window_range(hi, lo, a, b):
    m1, m2 = -1e18, 1e18
    for i in range(a, b):
        if hi[i] > m1:
            m1 = hi[i]
        if lo[i] < m2:
            m2 = lo[i]
    return m1 - m2


def draw_controls(mov: pd.DataFrame, t: pd.DatetimeIndex, hi: np.ndarray, lo: np.ndarray, theta: np.ndarray,
                  volpct: np.ndarray, scale: str, n_ctrl: int = 3, seed: int = SEED, ny_tz: str = "America/New_York"):
    """mov: meaningful movements of ONE pair and scale (start, end). t: the time grid (valid minutes for S2, FX-day
    closes for S3) with per-point log-mid high/low, theta and volatility percentile. Returns (controls, shortfalls)."""
    rng = np.random.default_rng(seed)
    tn = t.tz_convert(ny_tz)
    wd = tn.dayofweek.to_numpy()
    mod = (tn.hour * 60 + tn.minute).to_numpy()
    ti = t.asi8
    starts = t.searchsorted(pd.DatetimeIndex(mov.start))
    ends = t.searchsorted(pd.DatetimeIndex(mov.end))
    # blocked intervals: each movement plus a buffer of one window length on both sides
    blocked = [(s - (e - s), e + (e - s)) for s, e in zip(starts, ends)]
    bl = np.zeros(len(t) + 1, np.int64)
    for a, b in blocked:
        bl[max(a, 0)] += 1
        bl[min(b + 1, len(t))] -= 1
    blocked_mask = np.cumsum(bl)[:-1] > 0
    bcum = np.r_[0, np.cumsum(blocked_mask)]
    out, short = [], []
    week = 7 * 24 * 3600 * 10**9
    for j, (s, e) in enumerate(zip(starts, ends)):
        L = e - s
        if L <= 0:
            continue
        lo_t, hi_t = ti[s] - 8 * week, ti[s] + 8 * week
        cand = np.arange(np.searchsorted(ti, lo_t), np.searchsorted(ti, hi_t))
        cand = cand[(cand + L < len(t))]
        cand = cand[wd[cand] == wd[s]]
        if scale == "S2":
            dm = np.abs(mod[cand] - mod[s])
            cand = cand[np.minimum(dm, 1440 - dm) <= 30]
        cand = cand[np.abs(volpct[cand] - volpct[s]) <= 10]
        # no blocked point inside the candidate window
        cand = cand[(bcum[cand + L + 1] - bcum[cand]) == 0]
        ok = [c for c in cand if np.isfinite(theta[c]) and _window_range(hi, lo, c, c + L + 1) < theta[c]]
        pick = rng.choice(np.array(ok), size=min(n_ctrl, len(ok)), replace=False) if ok else []
        if len(pick) < n_ctrl:
            short.append(dict(movement_index=mov.index[j], wanted=n_ctrl, got=len(pick)))
        for c in pick:
            out.append(dict(movement_index=mov.index[j], start=t[c], end=t[c + L], scale=scale))
    return pd.DataFrame(out), pd.DataFrame(short)
