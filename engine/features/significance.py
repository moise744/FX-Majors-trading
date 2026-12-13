"""Statistical significance utilities for the FX Advanced Intraday Edge
Discovery Program. Built fresh for this project.

Block-bootstrap methods are used throughout rather than a naive t-test
on raw bar counts, per RESEARCH_RULES.md Sec 60's own "independent bets, not
every minute" discipline -- overlapping or serially-dependent
observations can dramatically inflate naive significance. The block
size should be chosen to exceed the dependence horizon of the underlying
series (e.g. at least the length of a typical event's own holding
period), stated explicitly per hypothesis, not left as a hidden default.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class BootstrapResult:
    point_estimate: float
    ci_low: float
    ci_high: float
    p_value: float
    n_observations: int
    block_size: int
    n_bootstrap: int


def _block_bootstrap_means(arr: np.ndarray, block_size: int, n_bootstrap: int, rng: np.random.Generator) -> np.ndarray:
    n = len(arr)
    n_blocks = int(np.ceil(n / block_size))
    means = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        starts = rng.integers(0, n - block_size + 1, size=n_blocks)
        sample = np.concatenate([arr[s:s + block_size] for s in starts])[:n]
        means[i] = sample.mean()
    return means


def block_bootstrap_mean(values: list[float], block_size: int, n_bootstrap: int = 3000,
                          confidence: float = 0.95, seed: int = 0) -> BootstrapResult:
    """Block-bootstrap test of whether the mean of `values` differs from
    zero, respecting serial dependence via overlapping blocks of
    `block_size` consecutive observations."""
    if block_size < 1:
        raise ValueError("block_size must be >= 1")
    arr = np.asarray(values, dtype=float)
    if len(arr) == 0:
        raise ValueError("values must be non-empty")
    point_estimate = float(arr.mean())

    rng = np.random.default_rng(seed)
    boot_means = _block_bootstrap_means(arr, min(block_size, len(arr)), n_bootstrap, rng)

    alpha = 1 - confidence
    ci_low, ci_high = np.percentile(boot_means, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    p_value = min(1.0, 2 * min(float(np.mean(boot_means <= 0)), float(np.mean(boot_means >= 0))))

    return BootstrapResult(point_estimate=point_estimate, ci_low=float(ci_low), ci_high=float(ci_high),
                            p_value=p_value, n_observations=len(arr),
                            block_size=min(block_size, len(arr)), n_bootstrap=n_bootstrap)


def block_bootstrap_difference(values_a: list[float], values_b: list[float], block_size_a: int,
                                block_size_b: int, n_bootstrap: int = 3000, confidence: float = 0.95,
                                seed: int = 0) -> BootstrapResult:
    """Block-bootstrap test of mean(a) - mean(b), each sample bootstrapped
    independently (unpaired observations)."""
    if block_size_a < 1 or block_size_b < 1:
        raise ValueError("block sizes must be >= 1")
    arr_a, arr_b = np.asarray(values_a, dtype=float), np.asarray(values_b, dtype=float)
    if len(arr_a) == 0 or len(arr_b) == 0:
        raise ValueError("both samples must be non-empty")
    point_estimate = float(arr_a.mean() - arr_b.mean())

    rng = np.random.default_rng(seed)
    boot_a = _block_bootstrap_means(arr_a, min(block_size_a, len(arr_a)), n_bootstrap, rng)
    boot_b = _block_bootstrap_means(arr_b, min(block_size_b, len(arr_b)), n_bootstrap, rng)
    boot_diff = boot_a - boot_b

    alpha = 1 - confidence
    ci_low, ci_high = np.percentile(boot_diff, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    p_value = min(1.0, 2 * min(float(np.mean(boot_diff <= 0)), float(np.mean(boot_diff >= 0))))

    return BootstrapResult(point_estimate=point_estimate, ci_low=float(ci_low), ci_high=float(ci_high),
                            p_value=p_value, n_observations=len(arr_a) + len(arr_b),
                            block_size=max(min(block_size_a, len(arr_a)), min(block_size_b, len(arr_b))),
                            n_bootstrap=n_bootstrap)
