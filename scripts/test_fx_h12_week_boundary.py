"""Permanent regression test for FX_H12's own prior-ISO-week level logic,
matching the established pattern of `test_fx_h4_boundary.py` and
`test_session_boundary.py` -- kept in the repo so this boundary-logic
class of bug (already caught 4 times across FX_H1/H10/H11/H12) cannot
silently reappear.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fx_h12_prior_week_level_breakout_probability import selftest


def test_prior_week_level_references_correct_week():
    selftest()
