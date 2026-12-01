"""Shared pytest configuration.

Tests marked ``@pytest.mark.wrds`` need a WRDS account and the pulled data.
They are skipped when ``WRDS_USERNAME`` is not set (for example in GitHub
Actions), so the rest of the suite still runs on every push.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "src"))


def pytest_configure(config):
    config.addinivalue_line("markers", "wrds: needs WRDS credentials and pulled data")


def pytest_collection_modifyitems(config, items):
    if os.environ.get("WRDS_USERNAME"):
        return
    skip = pytest.mark.skip(reason="WRDS_USERNAME not set; skipping WRDS-dependent test")
    for item in items:
        if "wrds" in item.keywords:
            item.add_marker(skip)
