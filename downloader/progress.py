"""
progress.py
===========
tqdm-based progress reporting.

Shows, at all times:
  * Overall progress (X / N days) with percentage bar and elapsed/ETA
  * The current day being processed
  * Counts of downloaded / skipped / empty / failed / remaining

"Empty" is tracked as its own category rather than lumped in with
failures, because on this feed an empty file is the *normal* result for
a market holiday and should never look like an error.
"""

from __future__ import annotations

import threading

from tqdm import tqdm


class DownloadProgress:
    """
    Thread-safe wrapper around a tqdm bar for the day-by-day download
    loop. Thread safety matters because this project downloads with
    several concurrent workers, all reporting into one bar.

    Usage
    -----
        progress = DownloadProgress(total=365, desc="XAUUSD 2020")
        ...
        progress.mark_done(downloaded=True, label="2020-01-15")
        progress.close()
    """

    def __init__(self, total: int, desc: str = "Downloading", unit: str = "day"):
        self._total = total
        self._downloaded = 0
        self._skipped = 0
        self._empty = 0
        self._failed = 0
        self._lock = threading.Lock()
        self._bar = tqdm(
            total=total,
            desc=desc,
            unit=unit,
            dynamic_ncols=True,
        )
        self._refresh_postfix()

    def mark_done(
        self,
        downloaded: bool = False,
        skipped: bool = False,
        empty: bool = False,
        failed: bool = False,
        label: str = "",
    ) -> None:
        """
        Record the outcome of one day and advance the bar by one.

        Exactly one of downloaded/skipped/empty/failed should be True.
        """
        with self._lock:
            if downloaded:
                self._downloaded += 1
            if skipped:
                self._skipped += 1
            if empty:
                self._empty += 1
            if failed:
                self._failed += 1
            if label:
                self._bar.set_description(f"Day {label}")
            self._bar.update(1)
            self._refresh_postfix()

    def _refresh_postfix(self) -> None:
        done = self._downloaded + self._skipped + self._empty + self._failed
        self._bar.set_postfix(
            got=self._downloaded,
            skip=self._skipped,
            empty=self._empty,
            fail=self._failed,
            left=self._total - done,
        )

    @property
    def elapsed_seconds(self) -> float:
        """Seconds elapsed since the bar was created."""
        return self._bar.format_dict.get("elapsed", 0.0)

    def close(self) -> None:
        """Close the underlying tqdm bar."""
        self._bar.close()


class SimpleProgress:
    """
    A plain tqdm bar for non-download phases (e.g. the compile step
    reading files off disk), where the download-specific counters would
    be meaningless.
    """

    def __init__(self, total: int, desc: str = "Working", unit: str = "file"):
        self._bar = tqdm(total=total, desc=desc, unit=unit, dynamic_ncols=True)

    def update(self, n: int = 1, label: str = "") -> None:
        """Advance the bar, optionally updating the description."""
        if label:
            self._bar.set_description(label)
        self._bar.update(n)

    @property
    def elapsed_seconds(self) -> float:
        return self._bar.format_dict.get("elapsed", 0.0)

    def close(self) -> None:
        self._bar.close()
