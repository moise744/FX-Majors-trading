"""Pytest shims for `downloader/test_e2e.py`, a script-style runner that passes temp dirs to its test functions by argument.

- fixture `tmp` -> pytest's tmp_path (the tests only use it as a Path).
- `test_inspect(cfg)` is a helper called from the __main__ runner (needs a Config built by an earlier test), not a stand-alone test: skipped under pytest.
The file can still be run as a script:  python downloader/test_e2e.py
"""
import pytest


@pytest.fixture
def tmp(tmp_path):
    return tmp_path


def pytest_collection_modifyitems(config, items):
    for it in items:
        if it.name == "test_inspect":
            it.add_marker(pytest.mark.skip(reason="helper needing a Config from a prior test; runs in the script's __main__"))
