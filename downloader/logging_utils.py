"""
logging_utils.py
=================
Centralized logging configuration.

Every action (download, retry, error, verification, summary) is
timestamped and written both to the console and to a per-run log file
under logs/.
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logger(
    name: str,
    log_dir: Path,
    level: int = logging.DEBUG,
    console_level: int = logging.INFO,
) -> logging.Logger:
    """
    Create (or fetch) a logger writing to both a timestamped file under
    `log_dir` and the console.

    Calling this repeatedly with the same `name` is safe; handlers are
    attached only once.

    Parameters
    ----------
    name:
        Logger name, also used as the log filename prefix.
    log_dir:
        Directory for the log file. Created if missing.
    level:
        Minimum severity written to the log file.
    console_level:
        Minimum severity written to the console.

    Returns
    -------
    logging.Logger
    """
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(min(level, console_level))

    if logger.handlers:
        return logger

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_file = log_dir / f"{name}_{timestamp}.log"

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.propagate = False

    logger.info("Logging initialized. Log file: %s", log_file)
    return logger


def log_summary(logger: logging.Logger, title: str, summary: dict) -> None:
    """
    Emit a clearly formatted, timestamped summary block to the log.

    Parameters
    ----------
    logger:
        Logger to write to.
    title:
        Heading, e.g. "DOWNLOAD SUMMARY".
    summary:
        Dictionary of summary statistics.
    """
    logger.info("=" * 72)
    logger.info(title)
    logger.info("=" * 72)
    for key, value in summary.items():
        logger.info("%-28s: %s", key, value)
    logger.info("=" * 72)
