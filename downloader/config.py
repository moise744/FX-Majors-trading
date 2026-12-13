"""
config.py
=========
Central configuration for the XAU/USD Dukascopy downloader.

Unlike the Databento projects, **no API key is needed** -- Dukascopy
publishes this data freely over plain HTTP with no account or
authentication. There is therefore no `.env` file to set up.

All tunable parameters live here so the rest of the codebase never
hardcodes magic values. Anything here can be overridden from the CLI
(see main.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Tuple

PROJECT_ROOT = Path(__file__).resolve().parent


@dataclass
class Config:
    """
    Holds every configurable parameter for a download / compile run.

    Attributes
    ----------
    symbol:
        Dukascopy instrument code, e.g. "XAUUSD".
    price_types:
        Which side(s) of the market to download. ("bid",) by default.
        Downloading both ("bid", "ask") lets the compiler emit a real
        per-bar spread column, which matters for honest backtesting.
    raw_dir:
        Root directory for downloaded raw .bi5 files. The layout mirrors
        Dukascopy's own URL structure so any file on disk maps 1:1 to
        the URL it came from, which makes debugging trivial.
    processed_dir:
        Root directory for compiled CSV / Parquet output.
    log_dir:
        Root directory for log files.
    max_retries:
        Maximum attempts per file before giving up on it.
    retry_backoff_base_seconds:
        Base delay for exponential backoff between retries.
    retry_backoff_max_seconds:
        Ceiling on the backoff delay.
    request_timeout_seconds:
        Per-request HTTP timeout.
    max_workers:
        Number of concurrent download threads. Dukascopy rate-limits per
        IP, so this is deliberately modest. Raising it aggressively tends
        to *reduce* throughput because it triggers HTTP 503s and forces
        retries.
    delay_between_requests_seconds:
        Small politeness delay applied per worker between requests. Set
        to 0 to disable.
    user_agent:
        User-Agent header sent with each request.
    skip_weekends:
        Whether to skip Saturdays and Sundays entirely rather than
        requesting them. The FX/metals market is closed for most of the
        weekend, so these files are almost always empty; skipping them
        avoids ~28% of all requests. Sunday is NOT skipped by default
        because the market reopens Sunday evening UTC.
    output_format:
        "csv", "parquet", or "both" for the compile step.
    """

    symbol: str = "XAUUSD"
    price_types: Tuple[str, ...] = ("bid",)

    raw_dir: Path = PROJECT_ROOT / "data" / "raw"
    processed_dir: Path = PROJECT_ROOT / "data" / "processed"
    log_dir: Path = PROJECT_ROOT / "logs"

    max_retries: int = 5
    retry_backoff_base_seconds: float = 1.5
    retry_backoff_max_seconds: float = 60.0
    request_timeout_seconds: int = 60

    max_workers: int = 6
    delay_between_requests_seconds: float = 0.05

    user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )

    skip_weekends: bool = True

    output_format: str = "csv"

    def validate(self) -> None:
        """
        Validate the configuration, raising a clear error if anything is
        out of range.

        Raises
        ------
        ValueError
        """
        if not self.price_types:
            raise ValueError("At least one price_type ('bid'/'ask') is required.")
        for pt in self.price_types:
            if pt not in ("bid", "ask"):
                raise ValueError(f"price_type must be 'bid' or 'ask', got {pt!r}")
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.max_workers < 1:
            raise ValueError("max_workers must be >= 1")
        if self.max_workers > 20:
            raise ValueError(
                "max_workers above 20 is counter-productive: Dukascopy "
                "rate-limits per IP and will start returning HTTP 503, "
                "which makes the download slower overall, not faster."
            )
        if self.output_format not in ("csv", "parquet", "both"):
            raise ValueError(
                f"output_format must be 'csv', 'parquet', or 'both', "
                f"got {self.output_format!r}"
            )

    def ensure_directories(self) -> None:
        """Create the raw, processed, and log directories if missing."""
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def raw_path(self, day: date, price_type: str) -> Path:
        """
        Return the on-disk path for one day's raw .bi5 file.

        The layout intentionally mirrors Dukascopy's URL structure
        (including the 0-indexed month), so a file on disk maps directly
        to the URL it came from::

            data/raw/XAUUSD/2020/00/15/BID_candles_min_1.bi5
                        ^      ^   ^   ^
                     symbol  year  |  day
                                month (0-indexed, 00 = January)
        """
        zero_indexed_month = day.month - 1
        return (
            self.raw_dir
            / self.symbol.upper()
            / f"{day.year:04d}"
            / f"{zero_indexed_month:02d}"
            / f"{day.day:02d}"
            / f"{price_type.upper()}_candles_min_1.bi5"
        )


def load_config(**overrides) -> Config:
    """
    Build a Config, applying keyword overrides on top of the defaults.

    Parameters
    ----------
    **overrides:
        Any Config field to override. `None` values are ignored so CLI
        arguments that weren't supplied fall through to defaults.

    Returns
    -------
    Config
    """
    cfg = Config()
    for key, value in overrides.items():
        if value is None:
            continue
        if not hasattr(cfg, key):
            raise ValueError(f"Unknown configuration override: {key!r}")
        setattr(cfg, key, value)
    return cfg
