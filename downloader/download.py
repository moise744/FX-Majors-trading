"""
download.py
============
Core downloader: fetches one `.bi5` file per calendar day from
Dukascopy's public feed, concurrently, with resume / retry / verification
built in.

Design decisions worth knowing
-------------------------------

**Raw files are the source of truth.** Downloaded `.bi5` files are stored
byte-for-byte as received, in a directory layout that mirrors Dukascopy's
URL structure. Nothing is transformed at download time. Compiling to CSV
is a completely separate step (compile.py) that reads those raw files.
This "extract, then transform" split means you can change how you
aggregate or filter the data later without re-downloading a single byte.

**Atomic writes.** Each file is written to a `.part` temp file and only
renamed to its final name once it has been fully downloaded *and*
successfully decoded. A file with the final name is therefore never
partial or corrupt, which is what makes resume safe.

**Empty is not an error.** Market holidays return a zero-byte body, and
some days return HTTP 404. Both are recorded as "empty" -- a normal
outcome -- and an empty marker file is written so the day isn't
re-requested on the next run.

**Concurrency is deliberately modest.** Dukascopy rate-limits per IP.
Pushing `max_workers` high causes HTTP 503 responses, which trigger
retries and make the overall download *slower*. Six workers is a good
default.
"""

from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import List, Optional

import requests

from calendar_utils import download_days
from config import Config
from dukascopy import build_candle_url, decode_candle_file
from instruments import Instrument, get_instrument
from progress import DownloadProgress
from utils import human_elapsed, human_size, retry

# Retryable network conditions. A 404 is NOT retryable -- it means the
# day genuinely has no file, which is normal for holidays.
_RETRYABLE_EXCEPTIONS = (
    requests.exceptions.RequestException,
    ConnectionError,
    TimeoutError,
    OSError,
)

# Marker written for days that are confirmed empty (holiday / no data),
# so a re-run skips them instead of re-requesting.
_EMPTY_MARKER_SUFFIX = ".empty"


@dataclass
class DayResult:
    """Outcome of attempting to download one day's file for one price type."""

    day: date
    price_type: str
    status: str  # "downloaded" | "skipped" | "empty" | "failed"
    path: Optional[Path] = None
    size_bytes: int = 0
    candle_count: int = 0
    error: Optional[str] = None


@dataclass
class DownloadSummary:
    """Aggregate statistics for a download run."""

    symbol: str
    start: date
    end: date
    total_tasks: int = 0
    downloaded: int = 0
    skipped_existing: int = 0
    empty: int = 0
    failed: int = 0
    total_bytes: int = 0
    total_candles: int = 0
    elapsed_seconds: float = 0.0
    failures: List[DayResult] = field(default_factory=list)


class DukascopyDownloader:
    """
    Downloads Dukascopy 1-minute candle files for a symbol over a date
    range, concurrently, storing raw `.bi5` files on disk.
    """

    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.instrument: Instrument = get_instrument(config.symbol)
        self._thread_local = threading.local()

    # ------------------------------------------------------------------
    # Session management (one requests.Session per worker thread)
    # ------------------------------------------------------------------

    def _session(self) -> requests.Session:
        """
        Return this thread's `requests.Session`, creating it on first use.

        A per-thread session gives us HTTP connection pooling/keep-alive
        (a large speedup across thousands of small files) without sharing
        a session across threads.
        """
        session = getattr(self._thread_local, "session", None)
        if session is None:
            session = requests.Session()
            session.headers.update({"User-Agent": self.config.user_agent})
            self._thread_local.session = session
        return session

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(self, start: date, end: date) -> DownloadSummary:
        """
        Download every applicable day between `start` and `end` inclusive.

        The range is automatically clamped to the instrument's actual
        data availability, and Saturdays are skipped when configured.

        Returns
        -------
        DownloadSummary
        """
        self.config.ensure_directories()

        days = download_days(
            start=start,
            end=end,
            skip_weekends=self.config.skip_weekends,
            availability_start=self.instrument.minute_candles_start,
            availability_end=date.today(),
        )

        if not days:
            self.logger.warning(
                "No days to download for the requested range %s..%s. "
                "Note that %s 1-minute data only begins on %s.",
                start,
                end,
                self.instrument.name,
                self.instrument.minute_candles_start,
            )
            return DownloadSummary(symbol=self.config.symbol, start=start, end=end)

        # One task per (day, price_type) pair.
        tasks = [(day, pt) for day in days for pt in self.config.price_types]

        summary = DownloadSummary(
            symbol=self.config.symbol,
            start=days[0],
            end=days[-1],
            total_tasks=len(tasks),
        )

        self.logger.info(
            "Starting download: %s (%s) 1-minute candles, %s..%s, "
            "price_types=%s, %d day(s), %d task(s), %d worker(s).",
            self.instrument.name,
            self.instrument.description,
            days[0],
            days[-1],
            list(self.config.price_types),
            len(days),
            len(tasks),
            self.config.max_workers,
        )

        progress = DownloadProgress(
            total=len(tasks),
            desc=f"{self.config.symbol} m1",
            unit="file",
        )
        run_start = time.monotonic()

        try:
            with ThreadPoolExecutor(max_workers=self.config.max_workers) as pool:
                futures = {
                    pool.submit(self._process_task, day, price_type): (day, price_type)
                    for day, price_type in tasks
                }
                for future in as_completed(futures):
                    day, price_type = futures[future]
                    try:
                        result = future.result()
                    except Exception as exc:  # noqa: BLE001 - defensive
                        self.logger.exception(
                            "Unexpected error processing %s %s: %s",
                            day,
                            price_type,
                            exc,
                        )
                        result = DayResult(
                            day=day,
                            price_type=price_type,
                            status="failed",
                            error=str(exc),
                        )

                    self._accumulate(summary, result)
                    progress.mark_done(
                        downloaded=(result.status == "downloaded"),
                        skipped=(result.status == "skipped"),
                        empty=(result.status == "empty"),
                        failed=(result.status == "failed"),
                        label=str(result.day),
                    )
        except KeyboardInterrupt:
            progress.close()
            self.logger.warning(
                "Interrupted by user. Completed files are safe on disk; "
                "re-run the same command to resume."
            )
            raise
        finally:
            progress.close()

        summary.elapsed_seconds = time.monotonic() - run_start
        return summary

    @staticmethod
    def _accumulate(summary: DownloadSummary, result: DayResult) -> None:
        """Fold one DayResult into the running summary."""
        if result.status == "downloaded":
            summary.downloaded += 1
        elif result.status == "skipped":
            summary.skipped_existing += 1
        elif result.status == "empty":
            summary.empty += 1
        else:
            summary.failed += 1
            summary.failures.append(result)
        summary.total_bytes += result.size_bytes
        summary.total_candles += result.candle_count

    # ------------------------------------------------------------------
    # Per-task processing
    # ------------------------------------------------------------------

    def _process_task(self, day: date, price_type: str) -> DayResult:
        """Handle one (day, price_type): skip / download / decode / verify."""
        final_path = self.config.raw_path(day, price_type)
        temp_path = final_path.with_suffix(final_path.suffix + ".part")
        empty_marker = final_path.with_suffix(final_path.suffix + _EMPTY_MARKER_SUFFIX)

        # ---- Resume: already have a confirmed-empty day ----
        if empty_marker.exists():
            return DayResult(
                day=day, price_type=price_type, status="skipped", path=empty_marker
            )

        # ---- Resume: already have a real file; verify it decodes ----
        if final_path.exists():
            try:
                payload = final_path.read_bytes()
                candles = decode_candle_file(
                    payload, day, self.instrument.decimal_factor
                )
                return DayResult(
                    day=day,
                    price_type=price_type,
                    status="skipped",
                    path=final_path,
                    size_bytes=final_path.stat().st_size,
                    candle_count=len(candles),
                )
            except Exception as exc:  # noqa: BLE001
                self.logger.warning(
                    "[%s %s] Existing file failed to decode (%s). Re-downloading.",
                    day,
                    price_type,
                    exc,
                )
                final_path.unlink(missing_ok=True)

        # ---- Clean any stale partial file ----
        temp_path.unlink(missing_ok=True)

        # ---- Download ----
        url = build_candle_url(self.config.symbol, day, price_type)  # type: ignore[arg-type]
        try:
            payload = self._fetch_with_retry(url)
        except Exception as exc:  # noqa: BLE001
            self.logger.error(
                "[%s %s] Download failed after all retries: %s", day, price_type, exc
            )
            return DayResult(
                day=day, price_type=price_type, status="failed", error=str(exc)
            )

        # ---- Empty day (holiday / no data) ----
        if payload is None or len(payload) == 0:
            empty_marker.parent.mkdir(parents=True, exist_ok=True)
            empty_marker.write_text(
                "No data published by Dukascopy for this day "
                "(market holiday or outside trading hours).\n"
            )
            self.logger.debug("[%s %s] No data (empty/holiday).", day, price_type)
            return DayResult(
                day=day, price_type=price_type, status="empty", path=empty_marker
            )

        # ---- Decode to verify integrity before committing the file ----
        try:
            candles = decode_candle_file(payload, day, self.instrument.decimal_factor)
        except Exception as exc:  # noqa: BLE001
            self.logger.error(
                "[%s %s] Downloaded file failed to decode (%s); discarding.",
                day,
                price_type,
                exc,
            )
            return DayResult(
                day=day,
                price_type=price_type,
                status="failed",
                error=f"decode failed: {exc}",
            )

        # ---- Atomic write ----
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path.write_bytes(payload)
        temp_path.replace(final_path)

        self.logger.debug(
            "[%s %s] Saved %s (%s, %d candles).",
            day,
            price_type,
            final_path.name,
            human_size(len(payload)),
            len(candles),
        )
        return DayResult(
            day=day,
            price_type=price_type,
            status="downloaded",
            path=final_path,
            size_bytes=len(payload),
            candle_count=len(candles),
        )

    def _fetch_with_retry(self, url: str) -> Optional[bytes]:
        """
        Fetch `url`, retrying transient failures with exponential backoff.

        Returns the response body, or None when the server reports the
        resource simply doesn't exist (HTTP 404 -- a normal "no data for
        this day" answer on this feed).

        Raises
        ------
        requests.exceptions.RequestException
            If all retry attempts are exhausted.
        """

        @retry(
            exceptions=_RETRYABLE_EXCEPTIONS,
            max_attempts=self.config.max_retries,
            base_delay=self.config.retry_backoff_base_seconds,
            max_delay=self.config.retry_backoff_max_seconds,
            logger=self.logger,
        )
        def _do_fetch() -> Optional[bytes]:
            if self.config.delay_between_requests_seconds > 0:
                time.sleep(self.config.delay_between_requests_seconds)

            response = self._session().get(
                url, timeout=self.config.request_timeout_seconds
            )

            if response.status_code == 404:
                # Normal: no file published for this day.
                return None
            if response.status_code == 200:
                return response.content

            # Everything else (notably 503 rate-limiting) is retryable.
            raise requests.exceptions.HTTPError(
                f"HTTP {response.status_code} for {url}"
            )

        return _do_fetch()
