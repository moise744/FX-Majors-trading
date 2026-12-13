"""
inspect_data.py
================
Data-quality report over the compiled 1-minute files.

Free data you did not generate yourself deserves scrutiny, so this
module answers the questions you should ask before trusting it in a
backtest:

  * How many bars are there per year, and does that look sane against
    the number of minutes the market is actually open?
  * Where are the gaps, and how large is the largest one?
  * Are timestamps strictly increasing and free of duplicates?
  * Do the OHLC invariants hold on every bar?
  * How many bars are flat (zero volume)?
  * What does the spread look like, if bid and ask were both downloaded?

Important context on "gaps"
----------------------------
A missing minute is **not automatically a defect**. The FX / spot-metals
market is closed from roughly Friday 21:00 UTC to Sunday 21:00 UTC, plus
major holidays, so a correct dataset *must* contain large weekend gaps.
This report therefore separates:

  * **Weekend/expected gaps** -- long gaps that begin on a Friday, which
    are the normal weekend closure.
  * **Intraday gaps** -- gaps inside an active trading session, which are
    the ones actually worth looking at.

A handful of short intraday gaps during thin overnight hours is normal
(no trades occurred that minute). Many long intraday gaps would suggest
an incomplete download, and re-running the downloader for that range is
the fix.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import pandas as pd

from config import Config
from utils import human_count

# A gap longer than this that starts on a Friday is treated as the normal
# weekend market closure rather than a data defect.
_WEEKEND_GAP_MIN_HOURS = 20
FRIDAY = 4  # Monday == 0


@dataclass
class YearQualityReport:
    """Data-quality findings for a single compiled year file."""

    year: int
    path: Path
    rows: int = 0
    first_timestamp: Optional[pd.Timestamp] = None
    last_timestamp: Optional[pd.Timestamp] = None
    duplicate_timestamps: int = 0
    out_of_order: int = 0
    ohlc_violations: int = 0
    flat_bars: int = 0
    total_gaps: int = 0
    weekend_gaps: int = 0
    intraday_gaps: int = 0
    largest_intraday_gap_minutes: float = 0.0
    largest_intraday_gap_at: Optional[pd.Timestamp] = None
    missing_minutes_est: int = 0
    mean_spread: Optional[float] = None
    negative_spreads: int = 0
    notes: List[str] = field(default_factory=list)


def inspect_year_file(path: Path, logger: logging.Logger) -> YearQualityReport:
    """
    Run every quality check against one compiled year file.

    Parameters
    ----------
    path:
        Path to a compiled `.csv` or `.parquet` file.
    logger:
        Logger for progress/errors.

    Returns
    -------
    YearQualityReport
    """
    year = _year_from_filename(path)
    report = YearQualityReport(year=year, path=path)

    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, parse_dates=["timestamp"])

    if df.empty:
        report.notes.append("File is empty.")
        return report

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    report.rows = len(df)
    report.first_timestamp = df["timestamp"].iloc[0]
    report.last_timestamp = df["timestamp"].iloc[-1]

    # --- Ordering and duplicates ---
    report.duplicate_timestamps = int(df["timestamp"].duplicated().sum())
    diffs = df["timestamp"].diff()
    report.out_of_order = int((diffs < pd.Timedelta(0)).sum())

    # --- OHLC invariants ---
    violations = (
        (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
        | (df["high"] < df["low"])
    )
    report.ohlc_violations = int(violations.sum())

    # --- Flat bars ---
    if "volume" in df.columns:
        report.flat_bars = int((df["volume"] == 0).sum())

    # --- Gap analysis ---
    gap_mask = diffs > pd.Timedelta(minutes=1)
    gap_positions = df.index[gap_mask.fillna(False)]
    report.total_gaps = len(gap_positions)

    largest_intraday = pd.Timedelta(0)
    largest_at: Optional[pd.Timestamp] = None
    missing_minutes = 0

    for pos in gap_positions:
        gap = diffs.loc[pos]
        gap_start = df["timestamp"].loc[pos - 1]
        missing_minutes += int(gap.total_seconds() // 60) - 1

        is_weekend = (
            gap_start.weekday() == FRIDAY
            and gap >= pd.Timedelta(hours=_WEEKEND_GAP_MIN_HOURS)
        )
        if is_weekend:
            report.weekend_gaps += 1
        else:
            report.intraday_gaps += 1
            if gap > largest_intraday:
                largest_intraday = gap
                largest_at = gap_start

    report.largest_intraday_gap_minutes = largest_intraday.total_seconds() / 60
    report.largest_intraday_gap_at = largest_at
    report.missing_minutes_est = missing_minutes

    # --- Spread (only when bid+ask were downloaded) ---
    if "spread" in df.columns:
        spread = df["spread"].dropna()
        if len(spread):
            report.mean_spread = float(spread.mean())
            report.negative_spreads = int((spread < 0).sum())

    return report


def _year_from_filename(path: Path) -> int:
    """Extract the year from a compiled filename like 'xauusd_m1_2020.csv'."""
    for token in path.stem.split("_"):
        if token.isdigit() and len(token) == 4:
            return int(token)
    return 0


def inspect_all(config: Config, logger: logging.Logger) -> List[YearQualityReport]:
    """
    Inspect every compiled file for the configured symbol and log a
    consolidated report.

    Returns
    -------
    list[YearQualityReport]
        One report per year file found, in chronological order.
    """
    pattern = f"{config.symbol.lower()}_m1_*"
    candidates = sorted(
        [
            p
            for p in config.processed_dir.glob(pattern)
            if p.suffix in (".csv", ".parquet")
        ]
    )
    # Prefer parquet when both exist for the same year (faster, typed).
    by_year: dict[int, Path] = {}
    for path in candidates:
        year = _year_from_filename(path)
        if year not in by_year or path.suffix == ".parquet":
            by_year[year] = path

    if not by_year:
        logger.warning(
            "No compiled files found in %s matching %s. "
            "Run the compile step first (python main.py compile).",
            config.processed_dir,
            pattern,
        )
        return []

    reports: List[YearQualityReport] = []
    logger.info("=" * 72)
    logger.info("DATA QUALITY REPORT -- %s 1-minute", config.symbol.upper())
    logger.info("=" * 72)
    logger.info(
        "%-6s %10s %8s %8s %9s %10s %12s",
        "Year",
        "Rows",
        "Dupes",
        "OHLC!",
        "Flat",
        "Intraday",
        "MaxGap(min)",
    )
    logger.info("-" * 72)

    for year in sorted(by_year):
        report = inspect_year_file(by_year[year], logger)
        reports.append(report)
        logger.info(
            "%-6d %10s %8s %8s %9s %10s %12.0f",
            report.year,
            human_count(report.rows),
            human_count(report.duplicate_timestamps),
            human_count(report.ohlc_violations),
            human_count(report.flat_bars),
            human_count(report.intraday_gaps),
            report.largest_intraday_gap_minutes,
        )

    logger.info("-" * 72)
    total_rows = sum(r.rows for r in reports)
    total_violations = sum(r.ohlc_violations for r in reports)
    total_dupes = sum(r.duplicate_timestamps for r in reports)
    logger.info(
        "TOTAL  %10s %8s %8s",
        human_count(total_rows),
        human_count(total_dupes),
        human_count(total_violations),
    )
    logger.info("=" * 72)

    # Interpretation notes so the numbers above are actionable.
    if total_violations == 0 and total_dupes == 0:
        logger.info(
            "No duplicate timestamps and no OHLC invariant violations -- "
            "the decode is structurally sound."
        )
    else:
        logger.warning(
            "Found %s duplicate timestamp(s) and %s OHLC violation(s). "
            "OHLC violations in particular should be zero; if they are "
            "not, treat the affected years with suspicion.",
            human_count(total_dupes),
            human_count(total_violations),
        )

    logger.info(
        "Reminder: weekend gaps are expected and are excluded from the "
        "'Intraday' column. Short intraday gaps during thin overnight "
        "hours are normal (no trades that minute). A very large "
        "MaxGap(min) inside a trading week suggests an incomplete "
        "download -- re-run the downloader for that year."
    )

    return reports
