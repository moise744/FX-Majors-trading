"""
compile_data.py
================
Turns the downloaded raw `.bi5` files into clean, analysis-ready
1-minute OHLCV data (CSV and/or Parquet), one output file per year.

Why this is a separate step from downloading
---------------------------------------------
Downloading and transforming are deliberately decoupled ("extract, then
transform"). The raw `.bi5` files on disk are the permanent source of
truth; this step is a pure function of them. If you later decide you
want a different output schema, different filtering, or a different
timeframe, you re-run *this* step only -- you never re-download a single
byte.

Bid / ask and the spread column
--------------------------------
If both `bid` and `ask` were downloaded, the compiler joins them on
timestamp and emits a `spread` column (ask close minus bid close). This
is the field most free FX datasets simply do not have, and it is exactly
what you need to charge realistic transaction costs in a backtest. With
only one side downloaded, the spread column is omitted.

Flat (zero-volume) bars
------------------------
Dukascopy emits a candle for some minutes in which nothing actually
traded; these appear with `volume == 0` and an open/high/low/close all
equal to the previous close. Whether to keep them is a genuine judgement
call, so it's exposed as an option (`--drop-flat`) rather than silently
decided:

  * **Keeping them** (default) gives you a continuous minute grid, which
    is convenient for indicator math that assumes regular spacing.
  * **Dropping them** gives you only minutes with real activity, which
    is more honest about when the market was actually trading.

Neither is "correct" in the abstract -- it depends on what you're doing,
which is why the compiler reports how many such bars exist either way.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd

from calendar_utils import group_days_by_year
from config import Config
from dukascopy import Candle, decode_candle_file
from instruments import Instrument, get_instrument
from progress import SimpleProgress
from utils import human_count, human_size

# Canonical output column order.
_COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]


@dataclass
class YearCompileResult:
    """Outcome of compiling one year's data."""

    year: int
    rows: int = 0
    days_with_data: int = 0
    flat_bars: int = 0
    first_timestamp: Optional[pd.Timestamp] = None
    last_timestamp: Optional[pd.Timestamp] = None
    outputs: List[Path] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


@dataclass
class CompileSummary:
    """Aggregate statistics for a compile run."""

    symbol: str
    total_rows: int = 0
    total_flat_bars: int = 0
    years: List[YearCompileResult] = field(default_factory=list)
    elapsed_seconds: float = 0.0


class DataCompiler:
    """
    Reads raw `.bi5` files from disk and writes clean per-year OHLCV
    files, with basic data-quality reporting.
    """

    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.instrument: Instrument = get_instrument(config.symbol)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compile_range(
        self, start: date, end: date, drop_flat: bool = False
    ) -> CompileSummary:
        """
        Compile every downloaded day between `start` and `end` into
        per-year output files.

        Parameters
        ----------
        start, end:
            Inclusive date bounds to compile.
        drop_flat:
            If True, drop zero-volume "flat" bars (see module docstring).

        Returns
        -------
        CompileSummary
        """
        self.config.ensure_directories()
        summary = CompileSummary(symbol=self.config.symbol)

        available_days = self._discover_downloaded_days(start, end)
        if not available_days:
            self.logger.warning(
                "No downloaded raw files found for %s between %s and %s. "
                "Run the downloader first (python main.py download ...).",
                self.config.symbol,
                start,
                end,
            )
            return summary

        by_year = group_days_by_year(available_days)
        self.logger.info(
            "Compiling %s day(s) of %s across %d year(s): %s",
            human_count(len(available_days)),
            self.config.symbol,
            len(by_year),
            ", ".join(str(y) for y in sorted(by_year)),
        )

        progress = SimpleProgress(
            total=len(available_days), desc="Compiling", unit="day"
        )
        try:
            for year in sorted(by_year):
                result = self._compile_year(
                    year, by_year[year], drop_flat=drop_flat, progress=progress
                )
                summary.years.append(result)
                summary.total_rows += result.rows
                summary.total_flat_bars += result.flat_bars
        finally:
            progress.close()
            summary.elapsed_seconds = progress.elapsed_seconds

        return summary

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _discover_downloaded_days(self, start: date, end: date) -> List[date]:
        """
        Find every day in [start, end] that has a raw file on disk for the
        *primary* price type (the first entry in config.price_types).

        Days recorded as empty (holidays) are intentionally excluded --
        they contain no candles to compile.
        """
        primary = self.config.price_types[0]
        symbol_root = self.config.raw_dir / self.config.symbol.upper()
        if not symbol_root.exists():
            return []

        found: List[date] = []
        pattern = f"{primary.upper()}_candles_min_1.bi5"
        for path in symbol_root.rglob(pattern):
            day = self._day_from_raw_path(path)
            if day is None:
                continue
            if start <= day <= end:
                found.append(day)
        return sorted(found)

    @staticmethod
    def _day_from_raw_path(path: Path) -> Optional[date]:
        """
        Recover the calendar date from a raw file's path.

        Path layout is ``.../{SYMBOL}/{YYYY}/{MM 0-indexed}/{DD}/FILE``,
        so the month must be converted back from 0-indexed to 1-indexed.
        """
        try:
            day_part = path.parent.name
            month_part = path.parent.parent.name
            year_part = path.parent.parent.parent.name
            return date(int(year_part), int(month_part) + 1, int(day_part))
        except (ValueError, IndexError):
            return None

    def _load_day(self, day: date, price_type: str) -> List[Candle]:
        """Decode one day's raw file into candles; empty list if absent."""
        path = self.config.raw_path(day, price_type)
        if not path.exists():
            return []
        try:
            return decode_candle_file(
                path.read_bytes(), day, self.instrument.decimal_factor
            )
        except Exception as exc:  # noqa: BLE001
            self.logger.error("Failed to decode %s: %s", path, exc)
            return []

    def _candles_to_frame(self, candles: List[Candle]) -> pd.DataFrame:
        """Convert decoded candles into a tidy DataFrame."""
        if not candles:
            return pd.DataFrame(columns=_COLUMNS)
        return pd.DataFrame(
            {
                "timestamp": [c.timestamp for c in candles],
                "open": [c.open for c in candles],
                "high": [c.high for c in candles],
                "low": [c.low for c in candles],
                "close": [c.close for c in candles],
                "volume": [c.volume for c in candles],
            }
        )

    def _compile_year(
        self,
        year: int,
        days: List[date],
        drop_flat: bool,
        progress: SimpleProgress,
    ) -> YearCompileResult:
        """Compile a single year's days into one output file per format."""
        result = YearCompileResult(year=year)
        primary = self.config.price_types[0]
        wants_spread = "bid" in self.config.price_types and "ask" in self.config.price_types

        frames: List[pd.DataFrame] = []

        for day in days:
            progress.update(1, label=f"Compiling {day}")

            primary_candles = self._load_day(day, primary)
            if not primary_candles:
                continue
            frame = self._candles_to_frame(primary_candles)

            if wants_spread:
                other = "ask" if primary == "bid" else "bid"
                other_candles = self._load_day(day, other)
                if other_candles:
                    other_frame = self._candles_to_frame(other_candles)[
                        ["timestamp", "close"]
                    ].rename(columns={"close": "_other_close"})
                    frame = frame.merge(other_frame, on="timestamp", how="left")
                    # Spread is always ask - bid, regardless of which side
                    # is the primary series.
                    if primary == "bid":
                        frame["spread"] = frame["_other_close"] - frame["close"]
                    else:
                        frame["spread"] = frame["close"] - frame["_other_close"]
                    frame = frame.drop(columns=["_other_close"])

            frames.append(frame)
            result.days_with_data += 1

        if not frames:
            result.warnings.append(f"No candles found for {year}.")
            self.logger.warning("Year %d produced no rows.", year)
            return result

        combined = pd.concat(frames, ignore_index=True)
        combined = combined.sort_values("timestamp").reset_index(drop=True)

        # --- Data quality: duplicates ---
        before = len(combined)
        combined = combined.drop_duplicates(subset=["timestamp"], keep="first")
        removed_dupes = before - len(combined)
        if removed_dupes:
            msg = f"Removed {human_count(removed_dupes)} duplicate timestamp(s)."
            result.warnings.append(msg)
            self.logger.warning("Year %d: %s", year, msg)

        # --- Data quality: flat (zero-volume) bars ---
        flat_mask = combined["volume"] == 0
        result.flat_bars = int(flat_mask.sum())
        if drop_flat and result.flat_bars:
            combined = combined.loc[~flat_mask].reset_index(drop=True)
            self.logger.info(
                "Year %d: dropped %s zero-volume flat bar(s) (--drop-flat).",
                year,
                human_count(result.flat_bars),
            )

        # --- Data quality: OHLC invariants ---
        invalid = combined[
            (combined["high"] < combined[["open", "close"]].max(axis=1))
            | (combined["low"] > combined[["open", "close"]].min(axis=1))
            | (combined["high"] < combined["low"])
        ]
        if len(invalid):
            msg = (
                f"{human_count(len(invalid))} bar(s) violate OHLC invariants "
                "(high < max(open,close), low > min(open,close), or high < low). "
                "This would indicate a decode problem -- please report it."
            )
            result.warnings.append(msg)
            self.logger.error("Year %d: %s", year, msg)

        result.rows = len(combined)
        if result.rows:
            result.first_timestamp = combined["timestamp"].iloc[0]
            result.last_timestamp = combined["timestamp"].iloc[-1]

        # --- Write outputs ---
        result.outputs = self._write_outputs(combined, year)
        self.logger.info(
            "Year %d compiled: %s rows from %d day(s), %s flat bar(s), "
            "range %s .. %s",
            year,
            human_count(result.rows),
            result.days_with_data,
            human_count(result.flat_bars),
            result.first_timestamp,
            result.last_timestamp,
        )
        return result

    def _write_outputs(self, frame: pd.DataFrame, year: int) -> List[Path]:
        """Write the compiled frame in the configured format(s)."""
        outputs: List[Path] = []
        stem = f"{self.config.symbol.lower()}_m1_{year}"
        fmt = self.config.output_format

        if fmt in ("csv", "both"):
            path = self.config.processed_dir / f"{stem}.csv"
            frame.to_csv(path, index=False)
            outputs.append(path)
            self.logger.info(
                "Wrote %s (%s).", path.name, human_size(path.stat().st_size)
            )

        if fmt in ("parquet", "both"):
            path = self.config.processed_dir / f"{stem}.parquet"
            frame.to_parquet(path, index=False)
            outputs.append(path)
            self.logger.info(
                "Wrote %s (%s).", path.name, human_size(path.stat().st_size)
            )

        return outputs
