"""
utils.py
========
Small, generic helpers shared across the project: human-readable
formatting and a lightweight retry decorator (so we avoid an extra
third-party dependency just for retries).
"""

from __future__ import annotations

import functools
import logging
import random
import time
from typing import Callable, Tuple, Type, TypeVar

T = TypeVar("T")


def human_size(num_bytes: float) -> str:
    """Convert a byte count into a human-readable string, e.g. '1.50 KB'."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0 or unit == "TB":
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"


def human_elapsed(seconds: float) -> str:
    """Convert a duration in seconds into an 'Hh Mm Ss' style string."""
    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes or hours:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


def human_count(n: int) -> str:
    """Format an integer with thousands separators, e.g. 1234567 -> '1,234,567'."""
    return f"{n:,}"


def retry(
    exceptions: Tuple[Type[BaseException], ...],
    max_attempts: int = 5,
    base_delay: float = 1.5,
    max_delay: float = 60.0,
    logger: logging.Logger | None = None,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Exponential-backoff-with-jitter retry decorator.

    Retries on the given exception types, logging each attempt, and
    re-raises the final exception if all attempts are exhausted.

    Jitter matters here specifically because this project downloads with
    several concurrent workers against a rate-limited host: without
    jitter, all workers that hit a 503 at the same moment would retry at
    exactly the same moment and trip the limit again.

    Parameters
    ----------
    exceptions:
        Exception classes that should trigger a retry.
    max_attempts:
        Maximum attempts (including the first try).
    base_delay:
        Base backoff delay in seconds; doubles each attempt.
    max_delay:
        Ceiling on the backoff delay.
    logger:
        Optional logger for recording retries.
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> T:
            attempt = 1
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt >= max_attempts:
                        if logger:
                            logger.error(
                                "Attempt %d/%d failed for %s: %s. No attempts remain.",
                                attempt,
                                max_attempts,
                                func.__name__,
                                exc,
                            )
                        raise
                    delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
                    delay *= 0.75 + 0.5 * random.random()  # jitter
                    if logger:
                        logger.warning(
                            "Attempt %d/%d failed for %s: %s. Retrying in %.1fs...",
                            attempt,
                            max_attempts,
                            func.__name__,
                            exc,
                            delay,
                        )
                    time.sleep(delay)
                    attempt += 1

        return wrapper

    return decorator
