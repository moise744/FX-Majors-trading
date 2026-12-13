"""
test_e2e.py
============
End-to-end test of the full pipeline against a mocked Dukascopy feed.

This does not touch the network. Instead it patches the downloader's HTTP
layer with a fake server that returns genuinely LZMA-compressed `.bi5`
payloads built by `dukascopy.encode_candles_for_test`, so the decoder,
downloader, compiler, and inspector are all exercised against real binary
data in the real format.

Run with:  python test_e2e.py
"""

from __future__ import annotations

import logging
import shutil
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from calendar_utils import download_days
from compile_data import DataCompiler
from config import Config
from download import DukascopyDownloader
from dukascopy import (
    build_candle_url,
    decode_candle_file,
    encode_candles_for_test,
)
from inspect_data import inspect_all

logging.basicConfig(level=logging.WARNING, format="%(message)s")
LOGGER = logging.getLogger("e2e")

PASSED = []
FAILED = []


def check(name: str, condition: bool, detail: str = "") -> None:
    """Record a named assertion result."""
    if condition:
        PASSED.append(name)
        print(f"  PASS  {name}")
    else:
        FAILED.append((name, detail))
        print(f"  FAIL  {name} {detail}")


class FakeDukascopy:
    """
    A stand-in for Dukascopy's HTTP feed.

    Serves synthetic but format-accurate 1-minute candle files for a set
    of days, and can be told to fail/404/return-empty for specific days
    so the downloader's error paths get exercised.
    """

    def __init__(self):
        self.days_with_data: set[date] = set()
        self.empty_days: set[date] = set()
        self.missing_days: set[date] = set()  # -> HTTP 404
        self.fail_days: set[date] = set()  # -> HTTP 503 (retryable)
        self.request_count = 0
        self.fail_counts: dict[date, int] = {}
        self.recover_after = 0  # 503 this many times, then succeed

    def make_payload(self, day: date, price_type: str) -> bytes:
        """
        Build one day of synthetic candles: 60 one-minute bars starting at
        00:00 UTC, with a deterministic gold-like price path.

        Ask prices are offset above bid by 0.30 so the compiled spread is
        a known, checkable value.
        """
        offset = 300 if price_type == "ask" else 0  # 0.30 at factor 1000
        base = 1800_000 + (day.toordinal() % 50) * 1000
        records = []
        for minute in range(60):
            o = base + minute * 10 + offset
            c = o + 5
            low = o - 8
            high = c + 8
            records.append((minute * 60, o, c, low, high, float(minute + 1)))
        return encode_candles_for_test(records)

    def get(self, url: str, timeout=None):
        """Mimic `requests.Session.get`."""
        self.request_count += 1
        day, price_type = self._parse_url(url)

        class Response:
            def __init__(self, status_code: int, content: bytes = b""):
                self.status_code = status_code
                self.content = content

        if day in self.missing_days:
            return Response(404)
        if day in self.fail_days:
            seen = self.fail_counts.get(day, 0)
            self.fail_counts[day] = seen + 1
            if seen < self.recover_after:
                return Response(503)
            return Response(200, self.make_payload(day, price_type))
        if day in self.empty_days:
            return Response(200, b"")
        if day in self.days_with_data:
            return Response(200, self.make_payload(day, price_type))
        return Response(404)

    @staticmethod
    def _parse_url(url: str) -> tuple[date, str]:
        """Recover (date, price_type) from a Dukascopy candle URL."""
        parts = url.rstrip("/").split("/")
        filename = parts[-1]
        day = int(parts[-2])
        zero_month = int(parts[-3])
        year = int(parts[-4])
        price_type = "ask" if filename.startswith("ASK") else "bid"
        return date(year, zero_month + 1, day), price_type


def make_config(tmp: Path, **kwargs) -> Config:
    """Build a Config rooted in a temp dir with fast retry settings."""
    cfg = Config(
        symbol="XAUUSD",
        raw_dir=tmp / "raw",
        processed_dir=tmp / "processed",
        log_dir=tmp / "logs",
        max_retries=3,
        retry_backoff_base_seconds=0.01,
        retry_backoff_max_seconds=0.02,
        max_workers=4,
        delay_between_requests_seconds=0.0,
    )
    for k, v in kwargs.items():
        setattr(cfg, k, v)
    return cfg


def run_download(cfg: Config, fake: FakeDukascopy, start: date, end: date):
    """Run the downloader with its HTTP session patched to the fake feed."""
    downloader = DukascopyDownloader(config=cfg, logger=LOGGER)
    with patch.object(DukascopyDownloader, "_session", lambda self: fake):
        return downloader.run(start, end)


# ======================================================================
# Tests
# ======================================================================


def test_url_format():
    print("\n[1] URL format (0-indexed month)")
    check(
        "January is month 00",
        build_candle_url("XAUUSD", date(2020, 1, 15))
        == "https://datafeed.dukascopy.com/datafeed/XAUUSD/2020/00/15/BID_candles_min_1.bi5",
    )
    check(
        "December is month 11",
        build_candle_url("XAUUSD", date(2020, 12, 31))
        == "https://datafeed.dukascopy.com/datafeed/XAUUSD/2020/11/31/BID_candles_min_1.bi5",
    )
    check(
        "ASK price type in filename",
        "ASK_candles_min_1.bi5" in build_candle_url("XAUUSD", date(2020, 6, 1), "ask"),
    )


def test_decoder_field_order():
    print("\n[2] Decoder: on-disk (open, close, low, high) -> OHLC")
    # Deliberately distinct values so a wrong mapping cannot pass.
    recs = [(0, 1800111, 1800222, 1800000, 1800999, 12.5)]
    candles = decode_candle_file(encode_candles_for_test(recs), date(2020, 1, 15), 1000)
    c = candles[0]
    check("open  correct", abs(c.open - 1800.111) < 1e-9, f"got {c.open}")
    check("close correct", abs(c.close - 1800.222) < 1e-9, f"got {c.close}")
    check("low   correct", abs(c.low - 1800.000) < 1e-9, f"got {c.low}")
    check("high  correct", abs(c.high - 1800.999) < 1e-9, f"got {c.high}")
    check(
        "timestamp is UTC day start",
        c.timestamp == datetime(2020, 1, 15, tzinfo=timezone.utc),
    )
    check("volume preserved", abs(c.volume - 12.5) < 1e-9)

    # Price scaling must follow the instrument's decimal factor.
    fx = decode_candle_file(
        encode_candles_for_test([(0, 110000, 110050, 109900, 110100, 1.0)]),
        date(2020, 1, 15),
        100000,
    )[0]
    check("FX divisor 100000 applied", abs(fx.open - 1.10000) < 1e-9, f"got {fx.open}")


def test_truncated_file_rejected():
    print("\n[3] Decoder rejects truncated data")
    raw = encode_candles_for_test(
        [(0, 1, 2, 3, 4, 5.0), (60, 1, 2, 3, 4, 5.0)], compress=False
    )
    truncated = raw[:-5]  # chop mid-record
    import lzma

    payload = lzma.compress(truncated, format=lzma.FORMAT_ALONE)
    try:
        decode_candle_file(payload, date(2020, 1, 15), 1000)
        check("truncated stream raises", False, "no exception raised")
    except ValueError:
        check("truncated stream raises ValueError", True)


def test_weekend_skipping():
    print("\n[4] Calendar: Saturdays skipped, Sundays kept")
    # 2024-01-06 is a Saturday, 2024-01-07 a Sunday.
    days = download_days(date(2024, 1, 1), date(2024, 1, 14), skip_weekends=True)
    check("no Saturdays present", all(d.weekday() != 5 for d in days))
    check("Sundays present", any(d.weekday() == 6 for d in days))
    check(
        "availability clamp applied",
        download_days(
            date(1999, 1, 1),
            date(2003, 5, 10),
            availability_start=date(2003, 5, 5),
        )[0]
        == date(2003, 5, 5),
    )


def test_download_and_resume(tmp: Path):
    print("\n[5] Download: fetch, empty days, 404, retry, resume")
    fake = FakeDukascopy()
    start, end = date(2024, 1, 1), date(2024, 1, 10)
    all_days = download_days(start, end, skip_weekends=True)

    fake.days_with_data = set(all_days)
    # Carve out special cases.
    holiday = all_days[2]
    missing = all_days[3]
    flaky = all_days[4]
    fake.days_with_data -= {holiday, missing, flaky}
    fake.empty_days = {holiday}
    fake.missing_days = {missing}
    fake.fail_days = {flaky}
    fake.recover_after = 2  # 503 twice, then succeed

    cfg = make_config(tmp)
    summary = run_download(cfg, fake, start, end)

    expected_downloads = len(all_days) - 2  # holiday + 404 are "empty"
    check(
        "downloaded count",
        summary.downloaded == expected_downloads,
        f"got {summary.downloaded}, expected {expected_downloads}",
    )
    check("empty count (holiday + 404)", summary.empty == 2, f"got {summary.empty}")
    check("no failures", summary.failed == 0, f"got {summary.failed}")
    check("retry recovered the flaky day", fake.fail_counts.get(flaky, 0) >= 3)
    check("candles counted", summary.total_candles == expected_downloads * 60,
          f"got {summary.total_candles}")

    # Files landed where expected, with no leftover .part files.
    bi5 = list((cfg.raw_dir).rglob("*.bi5"))
    parts = list((cfg.raw_dir).rglob("*.part"))
    check("raw .bi5 files on disk", len(bi5) == expected_downloads, f"got {len(bi5)}")
    check("no leftover .part files", len(parts) == 0, f"got {len(parts)}")

    # Path layout mirrors the URL (0-indexed month).
    sample = cfg.raw_path(date(2024, 1, 2), "bid")
    check(
        "raw path uses 0-indexed month",
        sample.parent.parent.name == "00",
        f"got {sample.parent.parent.name}",
    )

    # ---- Resume: second run should re-request nothing ----
    requests_before = fake.request_count
    summary2 = run_download(cfg, fake, start, end)
    check(
        "resume: nothing re-downloaded",
        summary2.downloaded == 0,
        f"got {summary2.downloaded}",
    )
    check(
        "resume: all skipped",
        summary2.skipped_existing == len(all_days),
        f"got {summary2.skipped_existing} of {len(all_days)}",
    )
    check(
        "resume: no new HTTP requests",
        fake.request_count == requests_before,
        f"{fake.request_count - requests_before} extra requests",
    )
    return cfg, all_days


def test_permanent_failure(tmp: Path):
    print("\n[6] Download: permanent failure is isolated, not fatal")
    fake = FakeDukascopy()
    start, end = date(2024, 2, 1), date(2024, 2, 5)
    all_days = download_days(start, end, skip_weekends=True)
    fake.days_with_data = set(all_days)
    broken = all_days[1]
    fake.days_with_data -= {broken}
    fake.fail_days = {broken}
    fake.recover_after = 999  # never recovers

    cfg = make_config(tmp / "failcase")
    summary = run_download(cfg, fake, start, end)

    check("one failure recorded", summary.failed == 1, f"got {summary.failed}")
    check(
        "other days still downloaded",
        summary.downloaded == len(all_days) - 1,
        f"got {summary.downloaded}",
    )
    check("failure details captured", len(summary.failures) == 1)
    check(
        "failed day left no file",
        not cfg.raw_path(broken, "bid").exists(),
    )


def test_compile_and_spread(tmp: Path):
    print("\n[7] Compile: CSV output, ordering, and bid/ask spread")
    fake = FakeDukascopy()
    start, end = date(2024, 3, 1), date(2024, 3, 8)
    all_days = download_days(start, end, skip_weekends=True)
    fake.days_with_data = set(all_days)

    cfg = make_config(tmp / "compile", price_types=("bid", "ask"))
    run_download(cfg, fake, start, end)

    compiler = DataCompiler(config=cfg, logger=LOGGER)
    summary = compiler.compile_range(start, end)

    check("one year compiled", len(summary.years) == 1, f"got {len(summary.years)}")
    year = summary.years[0]
    expected_rows = len(all_days) * 60
    check("row count", year.rows == expected_rows, f"got {year.rows}")

    csv_path = cfg.processed_dir / "xauusd_m1_2024.csv"
    check("csv written", csv_path.exists())

    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    check("all columns present",
          set(["timestamp", "open", "high", "low", "close", "volume", "spread"])
          <= set(df.columns), f"got {list(df.columns)}")
    check("timestamps sorted", df["timestamp"].is_monotonic_increasing)
    check("no duplicate timestamps", not df["timestamp"].duplicated().any())
    check(
        "OHLC invariants hold",
        bool(
            (df["high"] >= df[["open", "close"]].max(axis=1)).all()
            and (df["low"] <= df[["open", "close"]].min(axis=1)).all()
        ),
    )
    # Ask was built 0.30 above bid, so the spread must be 0.30 everywhere.
    check(
        "spread == 0.30 (ask - bid)",
        bool((df["spread"] - 0.30).abs().max() < 1e-6),
        f"max deviation {(df['spread'] - 0.30).abs().max()}",
    )
    check("no negative spreads", bool((df["spread"] >= 0).all()))
    return cfg


def test_inspect(cfg: Config):
    print("\n[8] Inspect: quality report runs and finds no defects")
    reports = inspect_all(cfg, LOGGER)
    check("report produced", len(reports) == 1, f"got {len(reports)}")
    if reports:
        r = reports[0]
        check("no duplicate timestamps", r.duplicate_timestamps == 0)
        check("no OHLC violations", r.ohlc_violations == 0)
        check("no out-of-order rows", r.out_of_order == 0)
        check("rows counted", r.rows > 0)


def test_drop_flat(tmp: Path):
    print("\n[9] Compile: --drop-flat removes zero-volume bars")

    class FlatFake(FakeDukascopy):
        def make_payload(self, day: date, price_type: str) -> bytes:
            # 10 bars, every other one has zero volume.
            records = []
            for minute in range(10):
                o = 1800000 + minute * 10
                vol = 0.0 if minute % 2 == 0 else 5.0
                records.append((minute * 60, o, o + 5, o - 5, o + 10, vol))
            return encode_candles_for_test(records)

    fake = FlatFake()
    start, end = date(2024, 4, 1), date(2024, 4, 3)
    days = download_days(start, end, skip_weekends=True)
    fake.days_with_data = set(days)

    cfg = make_config(tmp / "flat")
    run_download(cfg, fake, start, end)

    compiler = DataCompiler(config=cfg, logger=LOGGER)
    kept = compiler.compile_range(start, end, drop_flat=False)
    check("flat bars counted", kept.total_flat_bars == len(days) * 5,
          f"got {kept.total_flat_bars}")
    check("flat bars kept by default", kept.total_rows == len(days) * 10,
          f"got {kept.total_rows}")

    dropped = compiler.compile_range(start, end, drop_flat=True)
    check("flat bars dropped on request", dropped.total_rows == len(days) * 5,
          f"got {dropped.total_rows}")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="xauusd_e2e_"))
    print("=" * 70)
    print("XAU/USD Dukascopy downloader -- end-to-end test suite")
    print(f"temp dir: {tmp}")
    print("=" * 70)
    try:
        test_url_format()
        test_decoder_field_order()
        test_truncated_file_rejected()
        test_weekend_skipping()
        test_download_and_resume(tmp / "dl")
        test_permanent_failure(tmp)
        cfg = test_compile_and_spread(tmp)
        test_inspect(cfg)
        test_drop_flat(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n" + "=" * 70)
    print(f"PASSED: {len(PASSED)}   FAILED: {len(FAILED)}")
    if FAILED:
        print("\nFailures:")
        for name, detail in FAILED:
            print(f"  - {name} {detail}")
        print("=" * 70)
        return 1
    print("ALL TESTS PASSED")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
