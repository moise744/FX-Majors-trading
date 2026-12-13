"""FX_H34 -- EUR/USD: does the prior trading day's own DAX (German
equity index) change predict the following 1/3/5-trading-day direction
of EUR/USD?

Genuinely fresh mechanism and seventh new data source under RESEARCH_RULES.md
v1.3's own Sec 0.5 philosophy -- a cross-asset, EUROZONE-SPECIFIC equity
lead-lag test, distinct from every prior screen this program has run
(all of which used a USD-side proxy: COT, DXY, VIX, FOMC calendar, US
rates). EUR/USD only (GBP/USD has no analogous single-country equity
proxy readily available in this environment without a UK index, not
currently held by either project).

**Disclosed coverage limitation** (Sec 0.5.5): the read-only-reused DAX
series only covers 2020-01-02 through 2023-12-29 (`C:\\Users\\USER\\
Desktop\\MNQ-Futures-trading\\data\\intl_indices\\
gdaxi_daily_2020_2023.csv`) -- narrower than this program's own usual
2019-2022/2023-2025 convention. A narrower, honestly-labeled split is
used instead: development 2020-01-02..2021-12-31, validation
2022-01-01..2023-12-29 -- mirroring the sibling MNQ program's own
established precedent for other narrow-coverage series (e.g. its own
VIX9D and SMH screens).

**Causal-availability determination (Sec 0.5.6)**: the DAX closes at
17:30 CET (Xetra), well before EUR/USD's own UTC-calendar-day close --
merged via a backward as-of join on calendar date, with the tested
forward FX-return window beginning at the FOLLOWING FX trading day,
identical discipline to FX_H29/FX_H33.

**Contemporaneous/autocorrelation check applied PROACTIVELY before
trusting any lagged result** -- learned directly from FX_H33's own
ARTIFACT finding (a decisively significant lagged relationship there
was fully explained by the external series' own negative autocorrelation
combined with a real but purely same-day correlation): this script
prints DAX's own lag-1 sign autocorrelation and the same-day DAX
-vs-EUR/USD correlation ALONGSIDE the lagged test result, so the two can
be compared directly rather than requiring a separate follow-up
investigation only if the lagged result looks suspiciously clean.

Mechanism, both tested equally (Sec 45, name the loser): EUROZONE
-GROWTH-OPTIMISM/CONTINUATION (DAX strength reflects genuine, still
-unfolding optimism about Eurozone growth prospects that continues to be
priced into EUR with a short lag, favoring EUR/USD strength following a
DAX INCREASE) vs. ALREADY-PRICED-IN/CONTRARIAN (DAX and EUR/USD trade in
overlapping hours; a lagged relationship would only appear as an
overreaction now correcting).

Primary output: P(the forward N-trading-day EUR/USD return matches DAX's
own lagged change sign, i.e. the continuation account) tested against a
null of 0.5 via block-bootstrap on the centered binary match indicator.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h12_prior_week_level_breakout_probability import build_daily_ohlc

DEV_START, DEV_END = "2020-01-02", "2021-12-31"
VAL_START, VAL_END = "2022-01-01", "2023-12-29"
BLOCK_SIZE = 5
FORWARD_TRADING_DAYS = [1, 3, 5]
DAX_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\intl_indices\gdaxi_daily_2020_2023.csv")


def load_dax() -> pd.DataFrame:
    df = pd.read_csv(DAX_PATH, parse_dates=["date"])
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert(None).dt.normalize()
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["dax_ret"] = np.log(df["gdaxi_close"] / df["gdaxi_close"].shift(1))
    return df.dropna(subset=["dax_ret"])


def build_events(daily: pd.DataFrame, dax: pd.DataFrame) -> pd.DataFrame:
    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), dax[["date", "dax_ret"]].sort_values("date"),
        left_on="fx_date", right_on="date", direction="backward",
    ).set_index("fx_date")
    merged = merged.sort_index().dropna(subset=["dax_ret"])

    closes = daily["close"].to_numpy()
    n = len(daily)
    date_to_pos = {d: i for i, d in enumerate(daily.index)}

    rows = []
    for fx_date, r in merged.iterrows():
        pos = date_to_pos[fx_date]
        entry_pos = pos + 1
        if entry_pos >= n:
            continue
        rec = {
            "dax_date": fx_date, "entry_date": daily.index[entry_pos], "dax_ret": r["dax_ret"],
            "same_day_fx_ret": np.log(closes[pos] / daily["open"].to_numpy()[pos]) if pos < n else np.nan,
        }
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = entry_pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[entry_pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n days: {len(block):,}")
    if len(block) < 60:
        print("  too few obs, skipping")
        return

    # proactive contemporaneous/autocorrelation diagnostics (Sec 99, FX_H33 lesson)
    dax_sign = np.sign(block["dax_ret"]).to_numpy()
    autocorr_p_same_sign = (dax_sign[:-1] == dax_sign[1:]).mean() if len(dax_sign) > 1 else float("nan")
    same_day_corr = np.corrcoef(dax_sign, block["same_day_fx_ret"])[0, 1]
    print(f"  [diagnostic] DAX P(same sign next day)={autocorr_p_same_sign:.3f} "
          f"(0.5=no autocorr); same-day corr(sign(DAX ret), FX day_ret)={same_day_corr:+.4f}")

    for h in FORWARD_TRADING_DAYS:
        fwd = block[f"fwd_{h}d"].dropna()
        sub = block.loc[fwd.index]
        continuation_signed = fwd * np.sign(sub["dax_ret"])
        match = (continuation_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(continuation_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {h}d: n={len(fwd):,}, P(continuation wins)={p_continuation:.3f}, "
              f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed continuation return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main():
    print("Loading EURUSD 1-minute corpus (2019-2025)...")
    m1 = load_range("EURUSD", "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print("Loading DAX daily history (read-only, sibling project)...")
    dax = load_dax()
    print(f"  DAX rows with valid return: {len(dax):,} ({dax['date'].min().date()} .. {dax['date'].max().date()})")

    events = build_events(daily, dax)
    print(f"Total causal DAX-lagged entry events: {len(events):,}")

    run_block(events, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- EURUSD")
    run_block(events, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- EURUSD")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    main()
