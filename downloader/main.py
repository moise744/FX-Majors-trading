#!/usr/bin/env python3
"""
main.py
=======
Entry point for the XAU/USD (spot gold) Dukascopy 1-minute downloader.

No API key or account is required -- Dukascopy publishes this data
freely over plain HTTP.

Sub-commands
------------
    download   Fetch raw .bi5 files from Dukascopy
    compile    Turn downloaded raw files into clean CSV / Parquet
    inspect    Run a data-quality report over the compiled files
    all        download -> compile -> inspect, in one go

Examples
--------
Download one year (a good first run to confirm everything works)::

    python main.py download --year 2024

Download *everything* available (XAU/USD 1-minute starts 2003-05-05)::

    python main.py download --all

Download a custom range::

    python main.py download --start 2020-01-01 --end 2021-12-31

Download both sides of the market so the compiler can emit a real
per-bar spread column::

    python main.py download --year 2024 --price-type bid --price-type ask

Compile whatever has been downloaded into per-year CSVs::

    python main.py compile

Check the quality of the compiled data::

    python main.py inspect

Do the whole thing end-to-end for one year::

    python main.py all --year 2024

See README.md for the full walkthrough.
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date, datetime
from pathlib import Path

from calendar_utils import year_bounds
from compile_data import CompileSummary, DataCompiler
from config import load_config
from download import DownloadSummary, DukascopyDownloader
from inspect_data import inspect_all
from instruments import INSTRUMENTS, get_instrument
from logging_utils import log_summary, setup_logger
from utils import human_count, human_elapsed, human_size


def _parse_date(text: str) -> date:
    """Parse a YYYY-MM-DD string into a date, with a clear error message."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"Invalid date {text!r}; expected YYYY-MM-DD (e.g. 2020-01-15)."
        )


def _add_common_arguments(parser: argparse.ArgumentParser) -> None:
    """Add arguments shared by every sub-command."""
    parser.add_argument(
        "--symbol",
        type=str,
        default=None,
        help=f"Instrument code (default: XAUUSD). Known: {', '.join(sorted(INSTRUMENTS))}.",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=None,
        help="Directory for raw .bi5 files (default: data/raw).",
    )
    parser.add_argument(
        "--processed-dir",
        type=Path,
        default=None,
        help="Directory for compiled CSV/Parquet (default: data/processed).",
    )
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=None,
        help="Directory for log files (default: logs).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable DEBUG-level console logging (very chatty: one line per file).",
    )


def _add_range_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the mutually-exclusive date-range selection arguments."""
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--year",
        type=int,
        help="Download/compile a single calendar year, e.g. 2024.",
    )
    group.add_argument(
        "--all",
        action="store_true",
        dest="all_history",
        help=(
            "Download/compile the instrument's entire available history "
            "(XAU/USD 1-minute data begins 2003-05-05)."
        ),
    )
    group.add_argument(
        "--start",
        type=_parse_date,
        help="Start date (YYYY-MM-DD). Use together with --end.",
    )
    parser.add_argument(
        "--end",
        type=_parse_date,
        default=None,
        help="End date (YYYY-MM-DD), inclusive. Defaults to today when --start is given.",
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Build and run the argument parser."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description=(
            "Download and compile XAU/USD (spot gold) 1-minute OHLCV history "
            "from Dukascopy's free public data feed. No API key required."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ---- download ----
    p_download = subparsers.add_parser(
        "download", help="Fetch raw .bi5 files from Dukascopy."
    )
    _add_common_arguments(p_download)
    _add_range_arguments(p_download)
    p_download.add_argument(
        "--price-type",
        dest="price_types",
        action="append",
        choices=["bid", "ask"],
        default=None,
        help=(
            "Which side of the market to download (repeatable). Default: bid. "
            "Pass both (--price-type bid --price-type ask) to enable a "
            "per-bar spread column at compile time."
        ),
    )
    p_download.add_argument(
        "--workers",
        type=int,
        default=None,
        dest="max_workers",
        help="Concurrent download threads (default: 6, max: 20).",
    )
    p_download.add_argument(
        "--max-retries",
        type=int,
        default=None,
        help="Max attempts per file (default: 5).",
    )
    p_download.add_argument(
        "--include-saturdays",
        action="store_true",
        help=(
            "Also request Saturdays. Off by default because the market is "
            "closed and these files are essentially always empty."
        ),
    )

    # ---- compile ----
    p_compile = subparsers.add_parser(
        "compile", help="Turn downloaded raw files into clean CSV / Parquet."
    )
    _add_common_arguments(p_compile)
    p_compile.add_argument(
        "--year", type=int, default=None, help="Compile only this year."
    )
    p_compile.add_argument(
        "--start", type=_parse_date, default=None, help="Start date (YYYY-MM-DD)."
    )
    p_compile.add_argument(
        "--end", type=_parse_date, default=None, help="End date (YYYY-MM-DD)."
    )
    p_compile.add_argument(
        "--price-type",
        dest="price_types",
        action="append",
        choices=["bid", "ask"],
        default=None,
        help="Price type(s) that were downloaded (default: bid).",
    )
    p_compile.add_argument(
        "--format",
        dest="output_format",
        choices=["csv", "parquet", "both"],
        default=None,
        help="Output format (default: csv).",
    )
    p_compile.add_argument(
        "--drop-flat",
        action="store_true",
        help=(
            "Drop zero-volume 'flat' bars (minutes where nothing traded). "
            "Off by default, which keeps a continuous minute grid."
        ),
    )

    # ---- inspect ----
    p_inspect = subparsers.add_parser(
        "inspect", help="Run a data-quality report over compiled files."
    )
    _add_common_arguments(p_inspect)

    # ---- all ----
    p_all = subparsers.add_parser(
        "all", help="download -> compile -> inspect, in one command."
    )
    _add_common_arguments(p_all)
    _add_range_arguments(p_all)
    p_all.add_argument(
        "--price-type",
        dest="price_types",
        action="append",
        choices=["bid", "ask"],
        default=None,
        help="Which side(s) to download (repeatable). Default: bid.",
    )
    p_all.add_argument(
        "--workers", type=int, default=None, dest="max_workers",
        help="Concurrent download threads (default: 6).",
    )
    p_all.add_argument(
        "--format",
        dest="output_format",
        choices=["csv", "parquet", "both"],
        default=None,
        help="Output format (default: csv).",
    )
    p_all.add_argument(
        "--drop-flat", action="store_true", help="Drop zero-volume flat bars."
    )
    p_all.add_argument(
        "--include-saturdays", action="store_true", help="Also request Saturdays."
    )

    return parser.parse_args(argv)


def _resolve_range(args: argparse.Namespace, symbol: str) -> tuple[date, date]:
    """
    Turn the CLI's --year / --all / --start+--end options into a concrete
    (start, end) pair.
    """
    instrument = get_instrument(symbol)

    if getattr(args, "all_history", False):
        return instrument.minute_candles_start, date.today()

    if getattr(args, "year", None) is not None:
        return year_bounds(args.year)

    start = args.start
    end = args.end or date.today()
    if start is None:
        # compile/inspect default: everything available
        return instrument.minute_candles_start, end
    return start, end


def _build_config(args: argparse.Namespace):
    """Assemble a Config from parsed CLI arguments."""
    overrides = {}
    if getattr(args, "symbol", None):
        overrides["symbol"] = args.symbol.upper()
    if getattr(args, "raw_dir", None):
        overrides["raw_dir"] = args.raw_dir
    if getattr(args, "processed_dir", None):
        overrides["processed_dir"] = args.processed_dir
    if getattr(args, "log_dir", None):
        overrides["log_dir"] = args.log_dir
    if getattr(args, "price_types", None):
        # Deduplicate while preserving order, so "bid" stays primary.
        seen = []
        for pt in args.price_types:
            if pt not in seen:
                seen.append(pt)
        overrides["price_types"] = tuple(seen)
    if getattr(args, "max_workers", None):
        overrides["max_workers"] = args.max_workers
    if getattr(args, "max_retries", None):
        overrides["max_retries"] = args.max_retries
    if getattr(args, "output_format", None):
        overrides["output_format"] = args.output_format
    if getattr(args, "include_saturdays", False):
        overrides["skip_weekends"] = False
    return load_config(**overrides)


def _run_download(config, logger, start: date, end: date) -> DownloadSummary:
    """Execute the download phase and log its summary."""
    downloader = DukascopyDownloader(config=config, logger=logger)
    summary = downloader.run(start, end)

    log_summary(
        logger,
        "DOWNLOAD SUMMARY",
        {
            "Symbol": f"{config.symbol} ({downloader.instrument.name})",
            "Requested range": f"{start} .. {end}",
            "Effective range": f"{summary.start} .. {summary.end}",
            "Price types": ", ".join(config.price_types),
            "Total files attempted": human_count(summary.total_tasks),
            "Downloaded this run": human_count(summary.downloaded),
            "Skipped (already had)": human_count(summary.skipped_existing),
            "Empty (holiday/closed)": human_count(summary.empty),
            "Failed": human_count(summary.failed),
            "Total downloaded size": human_size(summary.total_bytes),
            "Total candles seen": human_count(summary.total_candles),
            "Elapsed": human_elapsed(summary.elapsed_seconds),
            "Raw data directory": str(config.raw_dir),
        },
    )

    if summary.failures:
        logger.warning(
            "%s file(s) failed after all retries. First few:",
            human_count(len(summary.failures)),
        )
        for failure in summary.failures[:10]:
            logger.warning(
                "  - %s %s: %s", failure.day, failure.price_type, failure.error
            )
        if len(summary.failures) > 10:
            logger.warning("  ... and %d more (see the log file).", len(summary.failures) - 10)
        logger.warning(
            "Re-run the same command to retry only the failed/missing days "
            "-- everything already on disk is skipped automatically."
        )

    return summary


def _run_compile(config, logger, start: date, end: date, drop_flat: bool) -> CompileSummary:
    """Execute the compile phase and log its summary."""
    compiler = DataCompiler(config=config, logger=logger)
    summary = compiler.compile_range(start, end, drop_flat=drop_flat)

    outputs = [p for yr in summary.years for p in yr.outputs]
    log_summary(
        logger,
        "COMPILE SUMMARY",
        {
            "Symbol": config.symbol,
            "Years compiled": human_count(len(summary.years)),
            "Total 1-minute bars": human_count(summary.total_rows),
            "Zero-volume flat bars": human_count(summary.total_flat_bars),
            "Flat bars dropped": "yes" if drop_flat else "no (kept)",
            "Output files written": human_count(len(outputs)),
            "Elapsed": human_elapsed(summary.elapsed_seconds),
            "Output directory": str(config.processed_dir),
        },
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    """Run the requested sub-command. Returns a process exit code."""
    args = parse_args(argv)
    config = _build_config(args)

    console_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logger(
        name=f"{config.symbol.lower()}_dukascopy",
        log_dir=config.log_dir,
        console_level=console_level,
    )

    try:
        config.validate()
        instrument = get_instrument(config.symbol)
    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        return 1

    logger.info(
        "Instrument: %s (%s). 1-minute data available from %s. "
        "Price divisor: %d.",
        instrument.name,
        instrument.description,
        instrument.minute_candles_start,
        instrument.decimal_factor,
    )

    exit_code = 0

    try:
        if args.command == "download":
            start, end = _resolve_range(args, config.symbol)
            summary = _run_download(config, logger, start, end)
            if summary.failed:
                exit_code = 1

        elif args.command == "compile":
            start, end = _resolve_range(args, config.symbol)
            _run_compile(config, logger, start, end, drop_flat=args.drop_flat)

        elif args.command == "inspect":
            reports = inspect_all(config, logger)
            if not reports:
                exit_code = 1

        elif args.command == "all":
            start, end = _resolve_range(args, config.symbol)
            dl_summary = _run_download(config, logger, start, end)
            _run_compile(config, logger, start, end, drop_flat=args.drop_flat)
            inspect_all(config, logger)
            if dl_summary.failed:
                exit_code = 1

    except KeyboardInterrupt:
        logger.warning(
            "Interrupted by user (Ctrl+C). Everything already written to "
            "disk is intact -- re-run the same command to resume."
        )
        return 130
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected fatal error: %s", exc)
        return 1

    if exit_code == 0:
        logger.info("Done.")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
