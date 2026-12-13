"""Movement detector v1, exactly as frozen in reports/PREREG_MOVEMENT_DETECTOR_v1.md (RESEARCH_RULES.md v6 §12).

Scales: S1 jumps (Lee-Mykland, causal bipower sigma over 120 minutes, |L| > 4.61), S2 intraday swings
(directional change at 0.5 x causal median 20-day range, <= 24 h), S3 multi-day trends (directional change on FX-day
closes at 2.5 x that range, 3-30 days). Exclusions: rollover 16:55-17:10 NY, weekend, frozen quotes (>= 30 minutes of
unchanged bid and ask), FX days with < 1,000 valid minutes. The FX day runs 17:00 -> 17:00 New York and is labelled
by its New York date at the close. Volatility units are causal (only data before the scored minute or day).

Nothing here explains or predicts anything: it only segments prices into movements.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from numba import njit

NY = "America/New_York"
LM_THRESHOLD = 4.61          # 1% Gumbel max over n = 1,440 (prereg §3)
LM_THRESHOLD_FALLBACK = 5.21  # alpha 0.1% (prereg §6 fallback)
SIGMA_WINDOW = 120
FROZEN_MIN = 30
MIN_VALID_PER_DAY = 1000
S2_MULT, S2_MULT_FALLBACK = 0.5, 0.75
S3_MULT, S3_MULT_FALLBACK = 2.5, 3.5


def fx_day(idx_utc: pd.DatetimeIndex) -> pd.Series:
    """FX day label: New York date of the 17:00 close that ends the day (17:00 NY starts the next day)."""
    ny = idx_utc.tz_convert(NY)
    return pd.Series((ny + pd.Timedelta(hours=7)).normalize().tz_localize(None), index=idx_utc)


def prepare(bars: pd.DataFrame) -> pd.DataFrame:
    """bars: UTC-indexed 1-minute bid OHLC with 'spread'. Returns mid, validity flags and the FX day."""
    b = bars.copy()
    spread = b["spread"].fillna(b["spread"].groupby(b.index.date).transform("median")).fillna(b["spread"].median())
    b["mid"] = b["close"] + spread / 2.0
    b["ask"] = b["close"] + spread
    ny = b.index.tz_convert(NY)
    hm = ny.hour * 60 + ny.minute
    rollover = (hm >= 16 * 60 + 55) & (hm < 17 * 60 + 10)
    wd = ny.dayofweek
    weekend = (wd == 5) | ((wd == 4) & (hm >= 17 * 60)) | ((wd == 6) & (hm < 17 * 60))
    same = (b["close"].diff() == 0) & (b["ask"].diff() == 0)
    run_id = (~same).cumsum()
    run_len = same.groupby(run_id).transform("sum")
    frozen = same & (run_len >= FROZEN_MIN - 1)
    # mark the first minute of a frozen run too
    frozen = frozen | frozen.shift(-1, fill_value=False) & same.shift(-1, fill_value=False)
    b["fxday"] = fx_day(b.index).values
    valid = ~(rollover | weekend | frozen.values)
    b["valid"] = valid
    n_valid = b.groupby("fxday")["valid"].transform("sum")
    b["valid"] &= n_valid >= MIN_VALID_PER_DAY
    b["excl_frozen"] = frozen.values
    b["excl_rollover"] = rollover
    b["excl_weekend"] = weekend
    return b


def causal_sigma1(r: np.ndarray) -> np.ndarray:
    """Bipower sigma of 1-minute returns r over the previous SIGMA_WINDOW returns (the current return is excluded).
    sigma^2 = (pi/2) * mean(|r_i| |r_(i-1)|); NaN returns (non-contiguous minutes) are skipped (at least 100 pairs)."""
    a = np.abs(r)
    prod = a * np.r_[np.nan, a[:-1]]
    s = pd.Series(prod).rolling(SIGMA_WINDOW, min_periods=100).mean().shift(1).to_numpy()
    return np.sqrt(np.pi / 2.0 * s)


def detect_jumps(v: pd.DataFrame, threshold: float = LM_THRESHOLD) -> pd.DataFrame:
    """v: valid minutes only, consecutive in time order. Returns merged S1 jumps."""
    lm = np.log(v["mid"].to_numpy())
    t = v.index
    contiguous = np.r_[False, (t[1:] - t[:-1]) == pd.Timedelta(minutes=1)]
    r = np.diff(lm, prepend=np.nan)
    r[~contiguous] = np.nan
    sig = causal_sigma1(r)
    L = r / sig
    flag = np.abs(L) > threshold
    idx = np.where(flag & np.isfinite(L))[0]
    out = []
    for i in idx:
        sgn = np.sign(r[i])
        if out and out[-1]["sign"] == sgn and (t[i] - out[-1]["_last"]) <= pd.Timedelta(minutes=5):
            o = out[-1]
            o["n_minutes"] += 1
            o["move_log"] += r[i]
            o["max_absL"] = max(o["max_absL"], abs(L[i]))
            o["_last"] = t[i]
        else:
            out.append(dict(start=t[i] - pd.Timedelta(minutes=1), sign=sgn, n_minutes=1, move_log=r[i], max_absL=abs(L[i]),
                            sigma1=sig[i], _last=t[i]))
    J = pd.DataFrame(out)
    if len(J):
        J["end"] = J.pop("_last")
        J["confirm"] = J["end"]          # a jump is visible at the close of its last flagged minute
    return J


@njit(cache=True)
def _dc(x, theta):
    """Directional change on series x with a per-point threshold theta (log units).
    Returns (start_index, end_index, confirm_start_index, confirm_end_index) of completed trends: a trend runs from one
    confirmed extreme to the next; it is confirmed when price has moved theta away from its starting extreme."""
    n = len(x)
    st = np.empty(n, np.int64); en = np.empty(n, np.int64); cs = np.empty(n, np.int64); ce = np.empty(n, np.int64)
    k = 0
    mode = 0
    ext_i = 0
    last_ext = 0
    conf_cur = 0
    lo_i = 0
    hi_i = 0
    for i in range(1, n):
        if mode == 0:
            if x[i] > x[hi_i]:
                hi_i = i
            if x[i] < x[lo_i]:
                lo_i = i
            if x[i] - x[lo_i] >= theta[i]:
                mode = 1; last_ext = lo_i; ext_i = i; conf_cur = i
            elif x[hi_i] - x[i] >= theta[i]:
                mode = -1; last_ext = hi_i; ext_i = i; conf_cur = i
        elif mode == 1:
            if x[i] > x[ext_i]:
                ext_i = i
            elif x[ext_i] - x[i] >= theta[i]:
                st[k] = last_ext; en[k] = ext_i; cs[k] = conf_cur; ce[k] = i; k += 1
                mode = -1; last_ext = ext_i; conf_cur = i; ext_i = i
        else:
            if x[i] < x[ext_i]:
                ext_i = i
            elif x[i] - x[ext_i] >= theta[i]:
                st[k] = last_ext; en[k] = ext_i; cs[k] = conf_cur; ce[k] = i; k += 1
                mode = 1; last_ext = ext_i; conf_cur = i; ext_i = i
    return st[:k], en[:k], cs[:k], ce[:k]


def daily_range_unit(v: pd.DataFrame) -> pd.Series:
    """R_d: median of the previous 20 FX days' high-minus-low range of log mid (causal), indexed by FX day."""
    lm = np.log(v["mid"])
    rng = lm.groupby(v["fxday"]).agg(lambda s: s.max() - s.min())
    return rng.rolling(20, min_periods=20).median().shift(1)


def _segments(x, times, theta, st, en, cs, ce, scale):
    rows = []
    for a, b, c, d in zip(st, en, cs, ce):
        seg = x[a:b + 1]
        up = x[b] > x[a]
        if up:
            retr = float(np.max(np.maximum.accumulate(seg) - seg))
        else:
            retr = float(np.max(seg - np.minimum.accumulate(seg)))
        steps = np.abs(np.diff(seg)) if len(seg) > 1 else np.array([0.0])
        rows.append(dict(scale=scale, start=times[a], end=times[b], confirm=times[c], confirm_end=times[d],
                         sign=1.0 if up else -1.0, move_log=float(x[b] - x[a]), theta_log=float(theta[a]),
                         max_retrace_log=retr, largest_step_share=float(steps.max() / abs(x[b] - x[a])) if x[b] != x[a] else np.nan))
    return pd.DataFrame(rows)


def detect_swings(v: pd.DataFrame, mult: float = S2_MULT) -> pd.DataFrame:
    Rd = daily_range_unit(v)
    theta = (v["fxday"].map(Rd) * mult).to_numpy()
    ok = np.isfinite(theta)
    vv, th = v[ok], theta[ok]
    x = np.log(vv["mid"].to_numpy())
    st, en, cs, ce = _dc(x, th)
    S = _segments(x, vv.index, th, st, en, cs, ce, "S2")
    if len(S):
        S = S[(S.end - S.start) <= pd.Timedelta(hours=24)]
    return S.reset_index(drop=True)


def detect_trends(v: pd.DataFrame, mult: float = S3_MULT) -> pd.DataFrame:
    Rd = daily_range_unit(v)
    close = v.groupby("fxday")["mid"].last()
    ctime = v.reset_index().groupby("fxday")[v.index.name or "index"].last()
    theta = (Rd.reindex(close.index) * mult).to_numpy()
    ok = np.isfinite(theta)
    x = np.log(close.to_numpy()[ok])
    times = pd.DatetimeIndex(ctime.to_numpy()[ok])
    st, en, cs, ce = _dc(x, theta[ok])
    S = _segments(x, times, theta[ok], st, en, cs, ce, "S3")
    if len(S):
        days = np.array([(close.index[ok][b] - close.index[ok][a]).days for a, b in zip(st, en)])
        S["duration_days"] = days
        S = S[(S.duration_days >= 3) & (S.duration_days <= 30)]
    return S.reset_index(drop=True)


def detect_all(bars: pd.DataFrame, pair: str, s1_threshold=LM_THRESHOLD, s2_mult=S2_MULT, s3_mult=S3_MULT) -> pd.DataFrame:
    b = prepare(bars)
    v = b[b["valid"]]
    v.index.name = "timestamp"
    out = []
    J = detect_jumps(v, s1_threshold)
    if len(J):
        J["scale"] = "S1"
        out.append(J)
    out += [detect_swings(v, s2_mult), detect_trends(v, s3_mult)]
    M = pd.concat([o for o in out if len(o)], ignore_index=True)
    M["pair"] = pair
    return M


# ---------------------------------------------------------------- v2, S1 only (reports/PREREG_MOVEMENT_DETECTOR_v2_S1.md)
PERIODICITY_DAYS = 60


def periodicity_factor(v: pd.DataFrame, r: np.ndarray) -> np.ndarray:
    """f(m) per minute: median |r| at New York minute-of-day m over the previous 60 FX days (causal), divided by the
    mean of the 1,440 medians. Returns one factor per row of v (NaN during the warm-up)."""
    ny = v.index.tz_convert(NY)
    mod = (ny.hour * 60 + ny.minute).to_numpy()
    day = v["fxday"].to_numpy()
    tab = pd.DataFrame({"day": day, "m": mod, "a": np.abs(r)}).pivot_table(index="day", columns="m", values="a", aggfunc="first")
    tab = tab.reindex(columns=range(1440))
    med = tab.rolling(PERIODICITY_DAYS, min_periods=PERIODICITY_DAYS).median().shift(1)
    f = med.div(med.mean(axis=1), axis=0)
    fs = f.stack(future_stack=True)
    return fs.reindex(pd.MultiIndex.from_arrays([day, mod])).to_numpy()


def detect_jumps_v2(v: pd.DataFrame, threshold: float = LM_THRESHOLD, factor: np.ndarray | None = None) -> pd.DataFrame:
    """As detect_jumps, but returns are divided by the intraday periodicity factor before the bipower scaling.
    `factor` can be given (tests); otherwise it is estimated causally from v."""
    lm = np.log(v["mid"].to_numpy())
    t = v.index
    contiguous = np.r_[False, (t[1:] - t[:-1]) == pd.Timedelta(minutes=1)]
    r = np.diff(lm, prepend=np.nan)
    r[~contiguous] = np.nan
    f = periodicity_factor(v, r) if factor is None else factor
    u = r / f
    sig = causal_sigma1(u)
    L = u / sig
    idx = np.where((np.abs(L) > threshold) & np.isfinite(L))[0]
    out = []
    for i in idx:
        sgn = np.sign(r[i])
        if out and out[-1]["sign"] == sgn and (t[i] - out[-1]["_last"]) <= pd.Timedelta(minutes=5):
            o = out[-1]; o["n_minutes"] += 1; o["move_log"] += r[i]; o["max_absL"] = max(o["max_absL"], abs(L[i])); o["_last"] = t[i]
        else:
            out.append(dict(start=t[i] - pd.Timedelta(minutes=1), sign=sgn, n_minutes=1, move_log=r[i], max_absL=abs(L[i]),
                            sigma1=sig[i] * f[i], _last=t[i]))
    J = pd.DataFrame(out)
    if len(J):
        J["end"] = J.pop("_last"); J["confirm"] = J["end"]; J["scale"] = "S1"
    return J
